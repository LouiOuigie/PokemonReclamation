-- The team's history: an experiment the GBA has no room for (its save is full).
-- Every Pokemon keeps a record of its own life with the player, inside the Pokemon
-- itself, so that it goes through the Theft, the PC and the save with it:
--   mon.life = { foes = N, won = { { who, rank, last }, ... }, away = minutes }
-- foes: opponents it knocked out; won: Leaders, Elite Four, Champions and Bosses it
-- knocked a Pokemon out against in a battle that was won (last: it struck the last blow).
-- Where it was met is FireRed's own field.
-- Shown twice, both at the Reclamation:
--   the refusals     the first time each stolen Pokemon refuses Max, one line more says
--                    what it remembers (theft.lua asks refusalLine);
--   the homecoming   before "POKeMON came home!", each comes back in turn with its life.
-- No authored line is changed; exports.history.enabled = false gives the ROM's scene.
return function(mod, ctx)
  local Pokemon = require("src.core.game3.pokemon")
  local Trainers = require("src.core.game3.scripting.trainers")
  local Sections = require("src.import.gba.map_sections_extract")
  local Font = require("src.ui.game3.frlg_font")
  local Stack = require("src.ui.game3.stack")
  local Audio = require("src.core.game3.audio")

  local History = { enabled = true, active = false }
  ctx.exports.history = History

  local function name(mon)
    return mon.nickname and mon.nickname ~= "" and mon.nickname or Pokemon.name(mon.species)
  end
  local function same(a, b) return a.personality == b.personality and a.otId == b.otId and a.species == b.species end
  local function find(party, mon)
    for _, own in ipairs(party) do if same(own, mon) then return own end end
  end
  local function life(mon)
    mon.life = mon.life or { foes = 0, won = {} }
    return mon.life
  end

  ---------------------------------------------------------------- what is recorded

  local RANKS = { { "CHAMPION", 4 }, { "ELITE FOUR", 3 }, { "BOSS", 2 }, { "LEADER", 1 } }
  local function rankOf(class)
    for _, entry in ipairs(RANKS) do if class and class:find(entry[1], 1, true) then return entry[2] end end
  end

  local battle -- the battle under way: { id, blows = { mon, ... } }
  mod.events:on("battle.started", function(e) battle = { id = e.trainerId, blows = {} } end)
  mod.events:on("battle.fainted", function(e)
    if not battle or e.sideName ~= "enemy" then return end
    local own = find(ctx.session().party, e.battle.player.mon)
    if own then battle.blows[#battle.blows + 1] = own end
  end)
  mod.events:on("battle.ended", function(e)
    local fought = battle
    battle = nil
    if not fought or e.result ~= "win" then return end
    local trainer = fought.id and Trainers.get(fought.id)
    local rank = trainer and rankOf(trainer.className)
    local who = rank and (e.battle and e.battle.trainerName or trainer.name)
    local told = {}
    for i, mon in ipairs(fought.blows) do
      local record = life(mon)
      record.foes = record.foes + 1
      if rank and not told[mon] then
        told[mon] = { who = who, rank = rank }
        record.won[#record.won + 1] = told[mon]
      end
      if rank and i == #fought.blows then told[mon].last = true end
    end
  end)

  ---------------------------------------------------------------- how it is told

  local function placeMet(mon)
    local section = tonumber(mon.metLocation)
    local info = section and Sections.getInfo(section, ctx.session().map, 0)
    return info and info.resolved and (info.rawName or info.name) or nil
  end
  -- The greatest win: by rank, then the last blow, then the latest.
  local function greatest(mon)
    local best
    for _, w in ipairs(mon.life and mon.life.won or {}) do
      local worth = w.rank * 2 + (w.last and 1 or 0)
      if not best or worth >= best.worth then best = { worth = worth, who = w.who, last = w.last } end
    end
    return best
  end

  local remembered = {}
  mod.events:on("battle.started", function() remembered = {} end)
  -- One line for the first refusal of each Pokemon in a battle, or nil.
  function History.refusalLine(battleMon)
    if not History.enabled then return nil end
    local stolen = ctx.state().stolen
    local mon = stolen and find(stolen.party, battleMon)
    if not mon or remembered[mon] then return nil end
    remembered[mon] = true
    local win, place = greatest(mon), placeMet(mon)
    if win then return ("It remembers beating\n%s with you."):format(win.who) end
    return place and ("It remembers %s,\nwhere you met."):format(place) or nil
  end

  local function minutesPlayed()
    local t = ctx.session().playtime
    return t.hours * 60 + t.minutes
  end
  function History.taken(party)
    for _, mon in ipairs(party) do life(mon).away = minutesPlayed() end
  end

  -- What the homecoming says of one Pokemon, up to four lines.
  function History.lines(mon)
    local out, record = {}, mon.life or { foes = 0, won = {} }
    local place, win = placeMet(mon), greatest(mon)
    if place then out[#out + 1] = ("Met at %s, Lv%d."):format(place, tonumber(mon.metLevel) or mon.level) end
    if win then out[#out + 1] = (win.last and "Won the last round against %s." or "Helped to beat %s."):format(win.who) end
    if record.foes > 0 then out[#out + 1] = ("Won against %d POKéMON."):format(record.foes) end
    if record.away then
      local minutes = minutesPlayed() - record.away
      local hours = math.floor(minutes / 60)
      if minutes > 0 then
        out[#out + 1] = hours > 0 and ("Away for %d hour%s."):format(hours, hours == 1 and "" or "s")
          or ("Away for %d minute%s."):format(minutes, minutes == 1 and "" or "s")
      end
    end
    return out
  end

  ---------------------------------------------------------------- the homecoming

  local ENTER, STAY, LEAVE = 40, 200, 24 -- frames for each Pokemon
  local EACH = ENTER + STAY + LEAVE
  local TOGETHER, FADE = 300, 24
  local WHITE = { fg = Font.STDPAL[1], shadow = { 0.22, 0.10, 0.18, 1 }, bg = Font.STDPAL[0] }
  local function clamp(x) return math.max(0, math.min(1, x)) end
  local function smooth(x) x = clamp(x) return x * x * (3 - 2 * x) end

  local glow = love.graphics.newShader([[
    extern number white;
    vec4 effect(vec4 colour, Image tex, vec2 at, vec2 screen) {
      vec4 c = Texel(tex, at);
      return vec4(mix(c.rgb, vec3(1.0, 0.97, 0.88), white), c.a) * colour;
    }]])
  -- An evening sky, smooth where the GBA would have bands.
  local sky = love.graphics.newMesh({
    { 0, 0, 0, 0, 0.10, 0.10, 0.26, 1 }, { 240, 0, 0, 0, 0.10, 0.10, 0.26, 1 },
    { 0, 110, 0, 0, 0.62, 0.32, 0.38, 1 }, { 240, 110, 0, 0, 0.62, 0.32, 0.38, 1 },
    { 0, 160, 0, 0, 0.98, 0.70, 0.42, 1 }, { 240, 160, 0, 0, 0.98, 0.70, 0.42, 1 },
  }, "strip", "static")
  local halo
  local function haloImage()
    if halo then return halo end
    local data = love.image.newImageData(128, 128)
    data:mapPixel(function(x, y)
      local d = math.sqrt((x - 63.5) ^ 2 + (y - 63.5) ^ 2) / 64
      return 1, 0.93, 0.75, clamp(1 - d) ^ 2
    end)
    halo = love.graphics.newImage(data)
    return halo
  end

  local function drawMon(mon, x, y, alpha, white, scale)
    local pic = Pokemon.monFrontPic(mon, nil, "hof")
    if not (pic and pic.image) then return end
    love.graphics.setColor(1, 1, 1, alpha * 0.55)
    love.graphics.draw(haloImage(), x, y, 0, scale, scale, 64, 64)
    love.graphics.setColor(1, 1, 1, alpha)
    glow:send("white", white)
    love.graphics.setShader(glow)
    love.graphics.draw(pic.image, x, y, 0, scale, scale, 32, 32)
    love.graphics.setShader()
  end

  local function centred(text, y) Font.draw(text, math.floor((240 - Font.measure(text)) / 2), y, { colors = WHITE }) end

  function History.draw()
    local t = History.timer
    love.graphics.setColor(1, 1, 1, 1)
    love.graphics.draw(sky)
    local n = #History.team
    local index = math.floor(t / EACH) + 1
    if index <= n then
      local mon, f = History.team[index], t % EACH
      local out = smooth((f - ENTER - STAY) / LEAVE)
      drawMon(mon, 120, 50, 1 - out, 1 - smooth((f - 10) / 26), smooth(f / 18))
      if f > ENTER and out == 0 then
        centred(name(mon) .. "  Lv" .. mon.level, 88)
        for i, line in ipairs(History.told[index]) do
          if f > ENTER + 14 * i then centred(line, 90 + 15 * i) end
        end
      end
    else -- all of them together
      local f = t - n * EACH
      for i, mon in ipairs(History.team) do
        local row, inRow = i <= 3 and 0 or 1, math.min(3, n - (i <= 3 and 0 or 3))
        local column = (i - 1) % 3
        local x = 120 + (column - (inRow - 1) / 2) * 72
        local own = clamp((f - (i - 1) * 8) / 20)
        drawMon(mon, x, (n <= 3 and 84 or 48) + row * 68, own, 1 - own, 1)
      end
    end
    local total = n * EACH + TOGETHER
    local dark = math.max(1 - t / FADE, (t - total + FADE) / FADE)
    if dark > 0 then
      love.graphics.setColor(0, 0, 0, clamp(dark))
      love.graphics.rectangle("fill", 0, 0, 240, 160)
    end
    love.graphics.setColor(1, 1, 1, 1)
  end

  -- A goes on to the next Pokemon.
  function History.handleInput(input)
    if not (input and input:wasPressed("a")) then return end
    local n = #History.team
    local index, f = math.floor(History.timer / EACH), History.timer % EACH
    if index < n and f > ENTER and f < ENTER + STAY then
      History.timer = index * EACH + ENTER + STAY
    elseif index >= n and History.timer < n * EACH + TOGETHER - FADE and History.timer > n * EACH + 60 then
      History.timer = n * EACH + TOGETHER - FADE
    end
  end

  -- Plays before the script's own "came home!"; `script` waits for it.
  function History.homecoming(script, team)
    if not History.enabled or #team == 0 then return end
    History.team, History.told = team, {}
    for i, mon in ipairs(team) do History.told[i] = History.lines(mon) end
    History.timer, History.active = 0, true
    script.stateWait = function() return not History.active end
    Audio.playSong(ctx.C.songs.MUS_PALLET, { restart = true })
    Stack.push("homecoming", History, { fullscreen = true })
  end

  ctx.onFrame(function()
    if not History.active then return end
    History.timer = History.timer + 1
    local n = #History.team
    if History.timer % EACH == 12 and History.timer < n * EACH then
      Audio.playCry(History.team[math.floor(History.timer / EACH) + 1].species)
    end
    if History.timer == n * EACH + TOGETHER - FADE then Audio.fadeOutBgm(2) end
    if History.timer >= n * EACH + TOGETHER then
      History.active = false
      Stack.pop("homecoming")
    end
  end)

  ---------------------------------------------------------------- the test team's life

  -- The scenario starts make the Kanto Champion's team in one stroke, so it has no
  -- life of its own. This is a sample one, for those starts only.
  local SAMPLE = {
    { "MAPSEC_PALLET_TOWN", 5, 214, { { "BROCK", 1 }, { "BLUE", 4, true } } },
    { "MAPSEC_SILPH_CO", 25, 96, { { "LANCE", 3, true } } },
    { "MAPSEC_ROUTE_12", 30, 81, { { "SABRINA", 1, true } } },
    { "MAPSEC_CELADON_CITY", 25, 103, { { "LORELEI", 3, true } } },
    { "MAPSEC_ROUTE_22", 4, 122, { { "LT. SURGE", 1, true } } },
    { "MAPSEC_KANTO_SAFARI_ZONE", 15, 57, { { "GIOVANNI", 2 } } },
  }
  function History.sample(party)
    for i, s in ipairs(SAMPLE) do
      local mon = assert(party[i], "the test team has six Pokemon")
      for id, section in pairs(require("src.import.gba.map_sections_extract").SECTIONS) do
        if section.id == s[1] then mon.metLocation = id end
      end
      mon.metLevel, mon.life = s[2], { foes = s[3], won = {} }
      for _, w in ipairs(s[4]) do table.insert(mon.life.won, { who = w[1], rank = w[2], last = w[3] }) end
    end
  end
end
