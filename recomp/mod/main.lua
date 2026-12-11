-- PokemonTBD on the native FireRed runtime: the Theft, the Lockout, the Reclamation.
-- theft.lua holds the rules (a port of pokeTBD/src/theft.c); this file wires them
-- into the engine: the test room, the scenes, and Max's battle.

return function(mod)
  local Theft = require("mods.pokemontbd.theft")
  local Compat = require("src.mods.Gen3Compat")
  local Constants = require("src.core.game3.constants").of("firered")
  local Party = require("src.core.game3.party")
  local Pokemon = require("src.core.game3.pokemon")
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local State = require("src.core.game3.battle.state")
  local Engine = require("src.core.game3.battle.engine")
  local AiItems = require("src.core.game3.battle.ai_items")

  local MAX_TRAINER = 985 -- TRAINER_EXECUTIVE_MAX_RECLAMATION
  -- The test room: a Pokemon Center, for its PC and its nurse. In the game the
  -- Theft happens on the ship and the Reclamation after the Johto League.
  local ROOM = "FR_VIRIDIAN_CITY_POKEMON_CENTER_1F"
  local START = { map = ROOM, x = 7, y = 6, facing = "up" }
  local MAX_SPOT = { x = 4, y = 5 }
  local STATUS = "TBD_STOLEN"

  local out = mod.exports
  out.Theft, out.MAX_TRAINER, out.ROOM = Theft, MAX_TRAINER, ROOM
  -- Tests set this: true forces every refusal roll, false forbids them, nil plays
  -- the source odds.
  out.forceRefusal = nil

  local game
  local function session() return game and game.session end
  local world = require("src.mods.UnifiedWorld").new(function() return game end, 3, "firered", "pokemontbd", require)

  local function item(name) return Constants:require("items", "ITEM_" .. name) end
  local function species(name) return Constants:require("species", "SPECIES_" .. name) end
  local function move(name) return Constants:require("moves", "MOVE_" .. name) end
  local function song(name) return Constants:require("songs", name) end
  out.species, out.item, out.move = species, item, move

  -- The mod's saved state: one table inside the save file (session.modData), so
  -- it is written and read back together with the party, the PC and the bag.
  local function state()
    local s = mod.save:get("state")
    if not s then
      s = {}
      mod.save:set("state", s)
    end
    return s
  end
  out.state = state

  ---------------------------------------------------------------- test teams

  -- DebugGiveMon: IVs 31, 85 EVs in each stat, the listed moves.
  local function giveMon(spec, sess)
    sess = sess or session()
    local opts = { heldItem = spec.item and item(spec.item) or nil }
    if spec.shiny then
      -- Shiny when the personality's halves XOR to the trainer ids.
      opts.fixedPersonality = bit.bxor(sess.trainerId, Pokemon.playerSecretId(sess)) * 65536
    end
    local ok, _, mon = Party.giveMon(sess, species(spec[1]), spec[2], spec.nickname, opts)
    assert(ok, "could not give " .. spec[1])
    mon.ivs = { hp = 31, atk = 31, def = 31, spe = 31, spa = 31, spd = 31 }
    mon.evs = { hp = 85, atk = 85, def = 85, spe = 85, spa = 85, spd = 85 }
    mon.moves, mon.pp, mon.maxPp = {}, {}, {}
    for i, name in ipairs(spec.moves) do
      mon.moves[i] = move(name)
      mon.pp[i] = Pokemon.battleMove(mon.moves[i]).pp
      mon.maxPp[i] = mon.pp[i]
    end
    Pokemon.applyStats(mon)
    mon.hp = mon.maxHp
    return mon
  end

  -- sDebugParty (ADR 0006): the Champion team of the first play-test.
  local KANTO_TEAM = {
    { "CHARIZARD", 74, nickname = "BLAZE", moves = { "FLAMETHROWER", "DRAGON_CLAW", "EARTHQUAKE", "AERIAL_ACE" } },
    { "LAPRAS", 70, moves = { "SURF", "ICE_BEAM", "THUNDERBOLT", "CONFUSE_RAY" } },
    { "SNORLAX", 69, moves = { "BODY_SLAM", "HYPER_BEAM", "SHADOW_BALL", "REST" } },
    { "JOLTEON", 68, moves = { "THUNDERBOLT", "PIN_MISSILE", "DOUBLE_KICK", "QUICK_ATTACK" } },
    { "NIDOKING", 68, moves = { "MEGAHORN", "ICE_BEAM", "THUNDERBOLT", "DOUBLE_KICK" } },
    { "DRAGONITE", 66, moves = { "OUTRAGE", "FLY", "ICE_BEAM", "THUNDER_WAVE" } },
  }
  -- The Johto test team of the `reclamation` debug start.
  local JOHTO_TEAM = {
    { "TYPHLOSION", 64, moves = { "FLAMETHROWER", "EARTHQUAKE", "QUICK_ATTACK", "SWIFT" } },
    { "AMPHAROS", 61, moves = { "THUNDERBOLT", "THUNDER_PUNCH", "LIGHT_SCREEN", "THUNDER_WAVE" } },
    { "GYARADOS", 60, shiny = true, moves = { "WATERFALL", "ICE_BEAM", "DRAGON_RAGE", "THRASH" } },
    { "PILOSWINE", 59, moves = { "EARTHQUAKE", "ICE_BEAM", "TAKE_DOWN", "MIST" } },
    { "SUDOWOODO", 58, moves = { "ROCK_SLIDE", "ROCK_THROW", "LOW_KICK", "MIMIC" } },
    { "NOCTOWL", 57, moves = { "PSYCHIC", "HYPNOSIS", "PECK", "AERIAL_ACE" } },
  }
  out.KANTO_TEAM, out.JOHTO_TEAM = KANTO_TEAM, JOHTO_TEAM

  local function giveTeam(team, sess)
    sess = sess or session()
    sess.party = {}
    for _, spec in ipairs(team) do giveMon(spec, sess) end
  end
  out.giveTeam = giveTeam

  -- The `sendoff` debug start: the Champion with things for the Theft to take.
  -- Story progress of a Champion. The flags live in the script engine's store,
  -- which exists only once the field runs, so they are set on the first frame
  -- there (startingFlags, below), not while the save is being made.
  local function startingFlags()
    if state().flagsSet or not state().testRoom then return end
    local Space = require("src.core.game3.scripting.space")
    if not Space.store then return end
    local Rse = require("src.core.game3.rse.init")
    for _, flag in ipairs({ "FLAG_SYS_POKEMON_GET", "FLAG_SYS_POKEDEX_GET", "FLAG_SYS_B_DASH", "FLAG_SYS_GAME_CLEAR" }) do
      Rse.setFlag(flag, true, session())
    end
    for i = 1, 8 do Rse.setFlag(("FLAG_BADGE%02d_GET"):format(i), true, session()) end
    state().flagsSet = true
  end

  local function setUpChampion(sess)
    -- Boxed Pokemon scattered across boxes, so that compaction can be checked.
    local storage = Storage.ensure(sess)
    sess.party = {}
    for _, boxed in ipairs({ { "PIDGEY", 1, 5 }, { "RATTATA", 3, 8 }, { "ZUBAT", 6, 30 } }) do
      local mon = giveMon({ boxed[1], 5, moves = { "TACKLE" } }, sess)
      table.remove(sess.party)
      storage.boxes[boxed[2]].mons[boxed[3]] = mon
    end
    giveTeam(KANTO_TEAM, sess)
    for _, stack in ipairs({ { "POTION", 5 }, { "ULTRA_BALL", 10 }, { "ORAN_BERRY", 3 }, { "TM26", 1 }, { "BICYCLE", 1 } }) do
      Bag.add(sess.bag, item(stack[1]), stack[2])
    end
    sess.money = 50000
  end

  -- The shortcut across Johto: the team and the bag of the `reclamation` debug start.
  local function johtoShortcut()
    giveTeam(JOHTO_TEAM)
    for _, stack in ipairs({ { "HYPER_POTION", 10 }, { "FULL_RESTORE", 5 }, { "REVIVE", 5 } }) do
      Bag.add(session().bag, item(stack[1]), stack[2])
    end
  end
  out.johtoShortcut = johtoShortcut

  ---------------------------------------------------------------- Johto's maps

  -- johto_maps.lua is written by recomp/export_maps.py from the ROM hack's files.
  local Johto = require("mods.pokemontbd.johto_maps")
  -- A debug way in until the houses are built: the test room's exit leads to
  -- New Bark Town, and the door of Gold's house leads back.
  Johto.maps.FR_NEW_BARK_TOWN.warps = { { x = 14, y = 7, destMap = "FR_VIRIDIAN_CITY_POKEMON_CENTER_1F", destWarp = 2 } }
  mod.content.maps:patch("FR_VIRIDIAN_CITY_POKEMON_CENTER_1F", { warps = {
    { x = 6, y = 8, destMap = "FR_NEW_BARK_TOWN", destWarp = 1 },
    { x = 7, y = 8, destMap = "FR_NEW_BARK_TOWN", destWarp = 1 },
    { x = 8, y = 8, destMap = "FR_NEW_BARK_TOWN", destWarp = 1 },
    { x = 1, y = 6, destMap = "FR_VIRIDIAN_CITY_POKEMON_CENTER_2F", destWarp = 1 },
  } })
  for id, record in pairs(Johto.maps) do
    record.id = id
    mod.content.maps:register(id, record)
  end
  for _, landmark in ipairs(Johto.landmarks) do -- the names shown on entering a map
    mod.content.landmarks:register(landmark.id, { name = landmark.name, index = landmark.index })
  end
  for key, line in pairs(Johto.text) do mod.content.text:register(key, line) end
  for key, rows in pairs(Johto.scripts) do mod.content.map_scripts:register(key, rows) end
  -- Their songs, in two arrangements made by recomp/export_music.py, each a part
  -- played once and then a loop: "TBD" is PokemonTBD's (Crystal's notes on
  -- FireRed's instruments), recorded from the ROM hack; "HGSS" is HeartGold's
  -- own, rendered from the pokeheartgold reference. START > MUSIC switches.
  local SONGS = { FR_NEW_BARK_TOWN = "new_bark_town", FR_ROUTE29 = "route29" }
  local PREFIX = { TBD = "", HGSS = "hgss_" }
  for id, song in pairs(SONGS) do
    for style, prefix in pairs(PREFIX) do
      mod.content.music:register(style .. "_" .. song:upper(), {
        file = ("mods/pokemontbd/music/%s%s_intro.wav"):format(prefix, song),
        loopFile = ("mods/pokemontbd/music/%s%s_loop.wav"):format(prefix, song),
      })
    end
    mod.content.map_songs:register(id, "TBD_" .. song:upper())
  end
  local musicStyle = "TBD"
  local function setMusic(style)
    local ModAudio = require("src.core.game3.mod_audio")
    if not (PREFIX[style] and ModAudio.data) then return end
    for id, song in pairs(SONGS) do ModAudio.data.audio.mapSongs[id] = style .. "_" .. song:upper() end
    musicStyle = style
    local Audio = require("src.core.game3.audio")
    local here = game and game.session and SONGS[game.session.map]
    if here then Audio.playMapSong(style .. "_" .. here:upper()) end -- the map's song, as Map.load starts it
  end
  out.setMusic = setMusic
  mod.hooks:wrap("ui.start_menu.items", function(next, g, items)
    items = next(g, items)
    table.insert(items, #items, {
      id = "tbd_music", label = musicStyle == "TBD" and "BGM:GBA" or "BGM:DS",
      onSelect = function()
        setMusic(musicStyle == "TBD" and "HGSS" or "TBD")
        mod.save:set("music", musicStyle)
        require("src.ui.game3.start_menu").close()
      end,
    })
    return items
  end)
  -- A probe of the engine's own script machine (recomp/drivers/scriptprobe.lua):
  -- flags and a jump to another script by its name, written as the ROM hack's
  -- scripts are, not as the mod's staged rows.
  mod.content.text:register("TBD_Probe_Text_First", "The first reading.")
  mod.content.text:register("TBD_Probe_Text_Again", "Read before: the flag was set.")
  mod.content.map_scripts:register("TBD_Probe_Sign", {
    { op = "checkflag", flag = 0x2F0 },
    { op = "goto_if", cond = 1, target = "TBD_Probe_Again" },
    { op = "setflag", flag = 0x2F0 },
    { op = "loadword", dest = 0, value = "TBD_Probe_Text_First" },
    { op = "callstd", std = 3 },
    { op = "end" },
  })
  mod.content.map_scripts:register("TBD_Probe_Again", {
    { op = "loadword", dest = 0, value = "TBD_Probe_Text_Again" },
    { op = "callstd", std = 3 },
    { op = "end" },
  })
  out.Johto = Johto

  -- Day and night on the maps that have a table for each time of day.
  local DayNight = require("mods.pokemontbd.daynight")
  DayNight.install(mod, Johto.encounters, function() return game and game.session and game.session.map end)
  out.DayNight = DayNight

  ---------------------------------------------------------------- Max, the trainer

  -- src/data/trainers.h. His listed party is the stand-in for when nothing was stolen.
  mod.content.trainers:register(tostring(MAX_TRAINER), {
    name = "MAX",
    class = Constants:require("trainer_classes", "TRAINER_CLASS_TEAM_ROCKET"),
    className = "TEAM ROCKET",
    pic = "mods/pokemontbd/portraits/max_64.png",
    aiFlags = 7, -- CHECK_BAD_MOVE | TRY_TO_FAINT | CHECK_VIABILITY
    items = { item("FULL_RESTORE"), item("FULL_RESTORE"), item("REVIVE"), 0 },
    party = {
      { species = "SNORLAX", level = 62 },
      { species = "LAPRAS", level = 62 },
      { species = "CHARIZARD", level = 64 },
    },
  })

  -- His overworld sprite (graphics/object_events/pics/people/executive_max.png,
  -- rearranged by `recomp/clip.py sprites`).
  mod.content.sprites:register("TBD_EXECUTIVE_MAX", {
    image = "mods/pokemontbd/max_overworld.png", frames = 6, frameWidth = 16, frameHeight = 32,
  })
  -- Crystal's own rival sprite at twice its size, for the same comparison.
  mod.content.sprites:register("TBD_SILVER_CRYSTAL", {
    image = "mods/pokemontbd/silver_crystal_2x.png", frames = 6, frameWidth = 32, frameHeight = 32,
  })
  mod.content.sprites:register("TBD_SILVER", {
    image = "mods/pokemontbd/silver_overworld.png", frames = 6, frameWidth = 16, frameHeight = 32,
  })

  -- Dori and Andrew of the Johto League (src/data/trainers.h, ids 1069 and 1070),
  -- here so that their portraits can be seen; the League itself is not ported.
  local ELITE_FOUR = Constants:require("trainer_classes", "TRAINER_CLASS_ELITE_FOUR")
  mod.content.trainers:register("1069", {
    name = "DORI", class = ELITE_FOUR, className = "ELITE FOUR", gender = 1, aiFlags = 7,
    pic = "mods/pokemontbd/portraits/dori_64.png",
    items = { item("FULL_RESTORE"), item("FULL_RESTORE"), 0, 0 },
    party = {
      { species = "VICTREEBEL", level = 55, heldItem = "LEFTOVERS", moves = { "RAZOR_LEAF", "SLUDGE_BOMB", "TOXIC", "GROWTH" } },
      { species = "VENOMOTH", level = 55, heldItem = "SILVER_POWDER", moves = { "SLEEP_POWDER", "PSYCHIC", "SILVER_WIND", "SLUDGE_BOMB" } },
      { species = "JUMPLUFF", level = 56, heldItem = "BRIGHT_POWDER", moves = { "STUN_SPORE", "LEECH_SEED", "GIGA_DRAIN", "COTTON_SPORE" } },
      { species = "VILEPLUME", level = 57, heldItem = "SITRUS_BERRY", moves = { "PETAL_DANCE", "SLUDGE_BOMB", "POISON_POWDER", "MOONLIGHT" } },
      { species = "VENUSAUR", level = 58, heldItem = "MIRACLE_SEED", moves = { "GIGA_DRAIN", "SLEEP_POWDER", "LEECH_SEED", "SLUDGE_BOMB" } },
    },
  })
  mod.content.trainers:register("1070", {
    name = "ANDREW", class = ELITE_FOUR, className = "ELITE FOUR", aiFlags = 7,
    pic = "mods/pokemontbd/portraits/andrew_64.png",
    items = { item("FULL_RESTORE"), item("FULL_RESTORE"), 0, 0 },
    party = {
      { species = "FEAROW", level = 56, heldItem = "SHARP_BEAK", moves = { "DRILL_PECK", "DOUBLE_EDGE", "STEEL_WING", "AGILITY" } },
      { species = "TAUROS", level = 56, heldItem = "QUICK_CLAW", moves = { "DOUBLE_EDGE", "EARTHQUAKE", "IRON_TAIL", "SCARY_FACE" } },
      { species = "KANGASKHAN", level = 57, heldItem = "SHELL_BELL", moves = { "DOUBLE_EDGE", "EARTHQUAKE", "SHADOW_BALL", "FAKE_OUT" } },
      { species = "GRANBULL", level = 58, heldItem = "SILK_SCARF", moves = { "BODY_SLAM", "EARTHQUAKE", "SHADOW_BALL", "BULK_UP" } },
      { species = "URSARING", level = 59, heldItem = "KINGS_ROCK", moves = { "SLASH", "EARTHQUAKE", "ROCK_SLIDE", "FACADE" } },
    },
  })

  -- The project owner's pictures at full resolution over the 64x64 portraits.
  local Portraits = require("mods.pokemontbd.portraits")
  -- Chuck, for one comparison of sources (recomp/drivers/art.lua): the ROM shrinks
  -- his HeartGold portrait into 64x64; here it can be shown at its own 80x80.
  mod.content.trainers:register("1002", {
    name = "CHUCK", class = Constants:require("trainer_classes", "TRAINER_CLASS_LEADER"), className = "LEADER",
    pic = "mods/pokemontbd/portraits/chuck_64.png", aiFlags = 7,
    party = { { species = "PRIMEAPE", level = 37 }, { species = "HITMONTOP", level = 38 } },
  })
  Portraits.install(mod, { [MAX_TRAINER] = "max", [1069] = "dori", [1070] = "andrew", [1002] = { "chuck_80", pixels = 80 } })
  out.Portraits = Portraits

  -- TrainerUsesStolenParty: Max fights with the Stolen Party itself.
  mod.hooks:wrap("trainer.party", function(next, class, trainerId, party)
    if tonumber(trainerId) == MAX_TRAINER and Theft.active(state()) then
      return Compat.partyNames(Theft.partyForMax(state()))
    end
    return next(class, trainerId, party)
  end)

  ---------------------------------------------------------------- Max's battle

  local function reclamation(st) return st and st.tbdReclamation end
  local function standing(mon) return (tonumber(mon.hp) or 0) > 0 end

  local function markStolen(battler)
    if battler and battler.side == "enemy" then battler.modStatus, battler.modStatusState = STATUS, {} end
  end

  mod.events:on("battle.started", function(e)
    local st = e.battle
    if tonumber(e.trainerId) ~= MAX_TRAINER or not Theft.active(state()) then return end
    st.tbdReclamation = true
    -- The engine builds the lead from a short list of fields (battle_bridge.lua,
    -- LEAD_FIELDS) and so loses its original trainer, which shininess is read
    -- from. The rest of Max's party keeps them; give the lead the same.
    local lead, row = st.enemy.mon, st.foeParty[1]
    for _, key in ipairs({ "otId", "otSecretId", "otName", "friendship", "ability", "abilityId", "gender" }) do
      lead[key] = row[key]
    end
    markStolen(st.enemy)
  end)
  mod.events:on("battle.battler_switched", function(e)
    if reclamation(e.battle) then markStolen(e.battler) end
  end)
  mod.events:on("battle.turn_started", function(e)
    if reclamation(e.battle) then markStolen(e.battle.enemy) end
  end)

  -- StolenPartyHeldBackMon: Max keeps the ace (last in his party) until every
  -- other Pokemon has fainted. The engine has no hook for the choice of the next
  -- Pokemon, so its function is wrapped here.
  local mostSuitableMon = Engine.mostSuitableMon
  Engine.mostSuitableMon = function(st, adapter, side)
    local isEnemy = side == "enemy" or side == State.idOf("enemy")
    if not (reclamation(st) and isEnemy) then return mostSuitableMon(st, adapter, side) end
    local ace = st.foeParty[#st.foeParty]
    local others = false
    for i = 1, #st.foeParty - 1 do others = others or standing(st.foeParty[i]) end
    if not (others and standing(ace)) then return mostSuitableMon(st, adapter, side) end
    local hp = ace.hp
    ace.hp = 0 -- out of the running while the choice is made
    local ok, pick = pcall(mostSuitableMon, st, adapter, side)
    ace.hp = hp
    if not ok then error(pick, 0) end
    if pick == #st.foeParty or not pick or not standing(st.foeParty[pick]) then
      for i = 1, #st.foeParty - 1 do
        if standing(st.foeParty[i]) and st.foeParty[i] ~= st.enemy.mon then return i end
      end
    end
    return pick
  end

  -- AI_ITEM_REVIVE (FireRed's trainers cannot revive): Max's third item brings
  -- the highest-level fainted Pokemon back with half its HP. Like FireRed's
  -- other late items it is held until two or fewer of his Pokemon stand.
  local function reviveTarget(st)
    local history = AiItems.history(st)
    local slot
    for i = 1, 4 do if history.items[i] == item("REVIVE") then slot = i end end
    if not slot then return nil end
    local valid, best = 0, nil
    for i, mon in ipairs(st.foeParty) do
      if standing(mon) then
        valid = valid + 1
      elseif not best or mon.level > st.foeParty[best].level then
        best = i
      end
    end
    if slot > 1 and valid > (history.itemsNo - (slot - 1)) + 1 then return nil end
    return best
  end

  mod.hooks:wrap("battle.enemy_switch_or_item", function(next, st)
    if not reclamation(st) then return next(st) end
    -- The engine's own item logic would spend the REVIVE as a healing item.
    local history = AiItems.history(st)
    local hidden
    for i = 1, 4 do
      if history.items[i] == item("REVIVE") then hidden, history.items[i] = i, 0 end
    end
    local native = next(st)
    if hidden then history.items[hidden] = item("REVIVE") end
    if native then return native end
    st.tbdReviveTarget = reviveTarget(st)
    if st.tbdReviveTarget then return { kind = "item", item = item("REVIVE") } end
    return native
  end)

  -- The engine carries out a trainer's item on the Pokemon in battle; the REVIVE
  -- goes to one in the party instead (BattleScript_AIUseRevive).
  local BattleItems = require("src.core.game3.battle.items")
  local enemyUse = BattleItems.enemyUse
  BattleItems.enemyUse = function(st, adapter, act)
    if not (reclamation(st) and act and act.item == item("REVIVE") and st.tbdReviveTarget) then
      return enemyUse(st, adapter, act)
    end
    local mon = st.foeParty[st.tbdReviveTarget]
    st.tbdReviveTarget = nil
    mon.hp = math.floor(mon.maxHp / 2)
    mon.status, mon.sleep = nil, nil
    adapter:pushEvent({ kind = "item_use", battler = 1, side = "enemy", item = act.item, se = "SE_USE_ITEM" })
    adapter:sayText("STRINGID_TRAINER1USEDITEM", { scrActive = st.enemy, atk = st.enemy, lastItem = act.item })
    local name = (mon.nickname and mon.nickname ~= "") and mon.nickname or Pokemon.name(mon.species)
    adapter:say(("%s is back\non its feet!"):format(name))
    return true
  end

  local REFUSAL_TEXT = {
    looks = "%s looked over\nat %s…",
    wont = "%s hesitated.\nIt won't attack %s!",
    ignores = "%s ignored\nMAX's order!",
    ace = "%s remembers\nwho it fights for!",
  }

  -- BattleScript_StolenAceWithdrawn: Max calls the ace back and his AI sends
  -- another Pokemon, switching as BATON PASS does (without passing anything on).
  local function withdrawAce(st, adapter)
    local pick = Engine.mostSuitableMon(st, adapter, "enemy")
    local candidates = Engine.switchCandidates(st, "enemy")
    local slot = candidates[1]
    for _, c in ipairs(candidates) do if c == pick then slot = pick end end
    local nb = Engine.performSwitch(st, adapter, "enemy", slot, { reason = "baton_pass" })
    if not nb then return end
    adapter:say(("TEAM ROCKET MAX sent\nout %s!"):format(State.displayName(nb)))
    Engine.switchInEffects(st, adapter, nb, { spikes = true })
  end

  -- IsMonDisobedient, for Max's side: each time a Stolen Party Pokemon is
  -- ordered to move it may refuse (StolenMonRefusesMax). A refusal spends the turn.
  mod.content.statuses:register(STATUS, {
    label = " ",
    hudLabel = "",
    beforeMove = function(battler, _, st)
      if not reclamation(st) or battler.side ~= "enemy" then return true end
      -- No roll while a move that takes several turns is under way.
      if battler.expLockedMove then return true end
      local kind, withdrawn = Theft.refusal(st.foeParty, battler.partyIndex, out.forceRefusal)
      if not kind then return true end
      out.lastRefusal = kind
      local name = State.displayName(battler)
      local adapter = require("src.core.game3.battle")._adapter
      adapter:say(REFUSAL_TEXT[kind]:format(name, st.playerName or session().name))
      if withdrawn then
        adapter:say(("MAX: Useless!\nGet back here, %s!"):format(name))
        withdrawAce(st, adapter)
      end
      return false
    end,
  })

  ---------------------------------------------------------------- the scenes

  local function text(s) return (s:gsub("{PLAYER}", session().name or "PLAYER")) end
  local function say(rows, lines)
    for _, line in ipairs(lines) do rows[#rows + 1] = { "show_text", text(line) } end
    return rows
  end
  -- Scripts run one after another. A script asked for while the world is still
  -- busy (a battle closing, a fade) waits in line and starts when it can.
  local waiting = {}
  local function start(rows, onDone)
    local ok, why = world:queueScript(rows, { onDone = function(done, reason)
      if not done then print("[pokemontbd] script stopped: " .. tostring(reason)) end
      if onDone then onDone() end
    end })
    if ok then return true end
    if why ~= "world is busy" then print("[pokemontbd] script refused: " .. tostring(why)) return true end
    return false
  end
  local function run(rows, onDone)
    if #waiting > 0 or not start(rows, onDone) then waiting[#waiting + 1] = { rows, onDone } end
  end
  local function startWaiting()
    if waiting[1] and start(waiting[1][1], waiting[1][2]) then table.remove(waiting, 1) end
  end

  local maxNpc -- the id of the spawned NPC, while it stands in the room

  local theftBody
  -- data/maps/TheftShip_Cabin: the Theft, then the marked shortcut across Johto.
  local function theftScene()
    run({
      { "show_text", "[TEST ROOM] TEAM ROCKET will take\nthe party you carry right now." },
      { "ask", "Begin the THEFT?" },
      { "jump_if_false", "no" },
      { "set_field", "mod:theftAgreed", true },
      { "label", "no" },
    }, function()
      if not mod.save:get("theftAgreed") then return end
      mod.save:set("theftAgreed", nil)
      theftBody()
    end)
  end

  -- Text is never shown while the screen is faded out: the engine draws the fade
  -- over the text box, so the player would see only black.
  theftBody = function()
    run(say({}, {
      "The ship left VERMILION HARBOR\nand sailed west through the night.",
      "{PLAYER} was resting in the cabin\nwhen the engines went quiet…",
    }), function()
      run(say({ { "play_music", song("MUS_ENCOUNTER_ROCKET") } }, {
        "So this is the CHAMPION of KANTO.",
        "I am MAX, an EXECUTIVE of\nTEAM ROCKET.",
        "This ship is ours now. And so,\nI think, is everything you carry.",
        "Don't reach for those POKé BALLS.\nThere are far more of us aboard\nthan there are of you.",
        "We already have your Trainer ID.\nYour PC BOXES are locked. Every\nPOKéMON you ever caught is ours.",
        "Take it. All of it.",
      }), function()
        Theft.takeEverything(session(), state())
        run(say({ { "play_sound", Constants:require("songs", "SE_M_TAKE_DOWN") } }, {
          "The GRUNTS took {PLAYER}'s\nPOKéMON, items and money!",
          "MAX: A CHAMPION with no POKéMON\nis just a kid on a boat.",
          "Put this one over the side.\nWe are close enough to shore.",
        }), function()
          run({ { "fade", "out" } }, function()
            johtoShortcut()
            run(say({ { "play_default_music" }, { "fade", "in" } }, {
              "[DEBUG SHORTCUT ACROSS JOHTO]\nEight badges and a LEAGUE later…",
              "{PLAYER} has the prepared JOHTO\nteam, a new BAG and ¥3000.",
              "The KANTO POKéMON are sealed away.\nMAX is waiting. Save, use the PC,\nthen talk to him.",
            }), function() state().sceneDone = "theft" end)
          end)
        end)
      end)
    end)
  end

  local function afterReclamation(result)
    if result ~= "win" then
      run(say({}, { "MAX: Come back when you're\nready to lose again." }), function() out.lostScenes = (out.lostScenes or 0) + 1 end)
      return
    end
    run(say({}, {
      "MAX: …They never stopped being\nyours, did they?",
      "Take them. Team Rocket is\nfinished with you.",
    }), function()
      run({ { "fade", "out" } }, function()
        Theft.returnEverything(session(), state()) -- Max leaves the room: ensureMax
        run(say({ { "fade", "in" }, { "play_once", song("MUS_OBTAIN_KEY_ITEM") } }, {
          "{PLAYER}'s POKéMON came home!",
          "They were sent to the PC.\nThe sealed BOXES are open again,\nand the BAG and money are back.",
        }), function() run({ { "play_default_music" } }, function() state().sceneDone = "reclamation" end) end)
      end)
    end)
  end

  -- data/maps/ReclamationRoom: a loss costs nothing; the party is healed and Max waits.
  local function reclamationScene()
    run(say({ { "play_music", song("MUS_ENCOUNTER_ROCKET") } }, {
      "MAX: So you came all this way.",
      "Look at them, CHAMPION. Your old\nteam. They answer to me now.",
      "Let's see you beat the POKéMON\nthat made you!",
    }), function()
      local Trainers = require("src.core.game3.scripting.trainers")
      local Bridge = require("src.core.game3.battle_bridge")
      local ok, why = Bridge.start(nil, game, Trainers.foeFromId(MAX_TRAINER), {
        wild = false, trainerId = MAX_TRAINER,
        earlyRival = true, rivalFlags = 1, noWhiteout = true, -- RIVAL_BATTLE_HEAL_AFTER
        defeatText = "No… They held back.\nFor you.",
        victoryText = "Still not enough!",
        done = afterReclamation,
      })
      if not ok then
        out.battleRefused = true
        print("[pokemontbd] battle refused: " .. tostring(why))
      end
    end)
  end

  ---------------------------------------------------------------- Johto's people and step triggers

  -- From johto_maps.lua: people the mod puts on a map itself (a new sprite, a
  -- script with staging) and the tiles that start a script when stepped on.
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local function flagSet(id) return id ~= 0 and Flags.getFlag(Space.store, nil, id) == true end
  local function var(id) return tonumber(Flags.getVar(Space.store, nil, id)) or 0 end
  local actorOf = {} -- npc id -> actor, on the map the player is on

  local function ensureActors()
    local sess = session()
    for _, actor in ipairs(sess and Johto.actors[sess.map] or {}) do
      local hidden = flagSet(actor.hideFlag)
      if not actor.npc and not hidden then
        actor.npc = world:spawnNpc(sess.map, { x = actor.x, y = actor.y, facing = actor.facing, sprite = actor.sprite })
        if actor.npc then actorOf[actor.npc] = actor end
      elseif actor.npc and hidden and world:removeNpc(actor.npc) then
        actorOf[actor.npc], actor.npc = nil, nil
      end
    end
  end
  local function forgetActors()
    actorOf = {}
    for _, actors in pairs(Johto.actors) do
      for _, actor in ipairs(actors) do actor.npc = nil end
    end
  end

  local stagedRunning = false
  local function runStaged(label, npc)
    if stagedRunning then return end
    stagedRunning = true
    local overworld = world:overworld()
    overworld.talkNpc = npc -- lets "face_player" and "face" find the person spoken to
    run(Theft.deepCopy(Johto.staged[label]), function()
      overworld.talkNpc = nil
      stagedRunning = false
    end)
  end

  mod.events:on("world.stepped", function()
    local sess = session()
    local Player = require("src.core.game3.player")
    for _, trigger in ipairs(sess and Johto.triggers[sess.map] or {}) do
      if Player.cellX == trigger.x and Player.cellY == trigger.y and var(trigger.var) == trigger.value then
        runStaged(trigger.script)
      end
    end
  end)

  mod.hooks:wrap("world.talk", function(next, g, eo)
    local actor = eo and (actorOf[eo.id] or actorOf[eo.publicId])
    if actor then return runStaged(actor.script, eo) end
    if not (maxNpc and eo and (eo.id == maxNpc or eo.publicId == maxNpc)) then return next(g, eo) end
    local Player = require("src.core.game3.player")
    local dx, dy = Player.cellX - MAX_SPOT.x, Player.cellY - MAX_SPOT.y
    local npc = world:npc(ROOM, maxNpc)
    if npc then npc:face(dx > 0 and "right" or dx < 0 and "left" or dy > 0 and "down" or "up") end
    if Theft.active(state()) then
      reclamationScene()
    else
      theftScene()
    end
  end)

  -- Runtime NPCs are not saved: Max is put back whenever the room is entered.
  -- He stands there from the start of the test room until he is beaten.
  local function ensureMax()
    local sess = session()
    if not sess or sess.map ~= ROOM then return end
    local wanted = state().testRoom and not state().reclaimed
    if wanted and not maxNpc then
      maxNpc = world:spawnNpc(ROOM, {
        x = MAX_SPOT.x, y = MAX_SPOT.y, facing = "down", name = "tbd_max",
        sprite = "TBD_EXECUTIVE_MAX",
      })
    elseif maxNpc and not wanted then
      if world:removeNpc(maxNpc) then maxNpc = nil end -- refused while the world is busy: tried again
    end
  end
  out.ensureMax = ensureMax
  out.world = world
  mod.events:on("map.entered", function()
    maxNpc = nil
    forgetActors()
  end)
  mod.events:on("world.stepped", ensureMax)
  mod.hooks:wrap("input.step", function(next, g, dt)
    startWaiting()
    startingFlags()
    local saved = mod.save:get("music")
    if saved and saved ~= musicStyle then setMusic(saved) end -- the arrangement chosen in this save
    ensureMax()
    ensureActors()
    return next(g, dt)
  end)

  ---------------------------------------------------------------- starting the game

  -- A new game on this mod is the test room, not Pallet Town.
  mod.hooks:wrap("save.new_game", function(next, sess)
    sess = next(sess)
    sess.map, sess.x, sess.y, sess.facing = START.map, START.x, START.y, START.facing
    sess.healMap, sess.healX, sess.healY = START.map, START.x, START.y
    return sess
  end)
  mod.events:on("save.created", function(e)
    state().testRoom = true
    setUpChampion(e.save)
  end)
  -- With no save yet the title screen and the intro are skipped, as a ROM debug
  -- start skips them. With a save the title screen offers CONTINUE and NEW GAME.
  mod.events:on("game.ready", function(e)
    game = e.game
    if not game:_hasContinueSave() then
      game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
    end
  end)
end
