-- The Theft and the Reclamation: what is taken, how Max fields it, what comes back.
-- A port of game/src/theft.c as pure functions over the session and the mod's
-- saved state (`state`, a table kept inside the save file), so tests can call them
-- without the scenes. Flags, specials and the battle are in parts/theft.lua.
--
-- state.stolen (gSaveBlock2Ptr->stolen and gSaveBlock1Ptr->stolenBag), nil when
-- nothing is stolen:
--   party          the Stolen Party, the Pokemon themselves in party order
--   bag            { ITEMS = { { id, qty }, ... }, POKE_BALLS, BERRY_POUCH, TM_CASE }
--   money          what was taken (everything above 3000)
--   sealed         the Pokemon that were in the PC, in box order (see below)
--   sealedBoxCount the boxes they fill
--
-- Sealed boxes. theft.c moves every stored Pokemon to the front of the PC and the
-- PC hides the boxes they fill until the Reclamation. The engine cannot hide a
-- box, so here the same Pokemon leave the PC for `sealed` and come back to the
-- front boxes at the Reclamation; what was stored during the Lockout moves behind
-- them, keeping its slot, which is where the ROM has it.

local Bag = require("src.core.game3.bag")
local Storage = require("src.core.game3.storage")
local Pokemon = require("src.core.game3.pokemon")
local Rng = require("src.core.game3.rng")

local Theft = {}

Theft.MONEY_LEFT = 3000 -- THEFT_MONEY_LEFT
Theft.MAX_MONEY = 999999
-- Key items stay; TMs and HMs go (GLOSSARY, Theft).
local TAKEN_POCKETS = { "ITEMS", "POKE_BALLS", "BERRY_POUCH", "TM_CASE" }

-- ADR 0006: 10% + 5% per knocked-out Pokemon, the ace 80%.
Theft.REFUSAL_PERCENT_FIRST = 10
Theft.REFUSAL_PERCENT_PER_KO = 5
Theft.REFUSAL_PERCENT_ACE = 80

local function deepCopy(value)
  if type(value) ~= "table" then return value end
  local out = {}
  for k, v in pairs(value) do out[k] = deepCopy(v) end
  return out
end
Theft.deepCopy = deepCopy

local function isEgg(mon) return Pokemon.isEgg(mon) end

-- Every stored Pokemon in box order (CompactBoxes).
local function storedMons(storage)
  local out = {}
  for b = 1, Storage.TOTAL_BOXES_COUNT do
    local mons = storage.boxes[b].mons
    for s = 1, Storage.IN_BOX_COUNT do
      if mons[s] then out[#out + 1] = { box = b, slot = s, mon = mons[s] } end
    end
  end
  return out
end

local function emptyBoxes(storage)
  for b = 1, Storage.TOTAL_BOXES_COUNT do storage.boxes[b].mons = {} end
end

local function firstFreeSlot(storage)
  for b = 1, Storage.TOTAL_BOXES_COUNT do
    for s = 1, Storage.IN_BOX_COUNT do
      if not storage.boxes[b].mons[s] then return b, s end
    end
  end
end

-- ReturnStolenParty, TheftReturnLatecomers: whoever waits in state.latecomers goes to
-- the first free PC slots. Returns how many still had no room (issue 113).
function Theft.returnLatecomers(session, state)
  local waiting, left = state.latecomers or {}, {}
  local storage = Storage.ensure(session)
  for _, mon in ipairs(waiting) do
    local b, s = firstFreeSlot(storage)
    if b then storage.boxes[b].mons[s] = mon else left[#left + 1] = mon end
  end
  state.latecomers = #left > 0 and left or nil
  return #left
end

-- TrainerUsesStolenParty's first test: stolen.partyCount != 0.
function Theft.active(state) return state.stolen ~= nil and #state.stolen.party > 0 end

-- TheftTakeEverything: the party, the bag (key items stay), most of the money,
-- and the boxes that hold Pokemon are sealed.
function Theft.takeEverything(session, state)
  -- theft.c would overwrite what it holds. Only TheftShip_Cabin's script and the
  -- scenario starts (which clear the state first) call this, once each.
  assert(not state.stolen, "the Theft already happened")
  local stolen = { party = session.party, bag = {}, sealed = {} }
  session.party = {}

  for _, pocket in ipairs(TAKEN_POCKETS) do
    local taken = {}
    for _, slot in ipairs(Bag.listPocket(session.bag, pocket)) do
      taken[#taken + 1] = { id = slot.id, qty = slot.qty }
    end
    for _, slot in ipairs(taken) do Bag.remove(session.bag, slot.id, slot.qty) end
    stolen.bag[pocket] = taken
  end

  local money = tonumber(session.money) or 0
  local left = math.min(money, Theft.MONEY_LEFT)
  stolen.money = money - left
  session.money = left

  -- Sealed boxes: theft.c moves every stored Pokemon to the front and hides the
  -- boxes they fill. Here the same compacted Pokemon leave the PC for the save's
  -- mod data, and return to the front boxes at the Reclamation.
  local storage = Storage.ensure(session)
  for _, entry in ipairs(storedMons(storage)) do stolen.sealed[#stolen.sealed + 1] = entry.mon end
  stolen.sealedBoxCount = math.ceil(#stolen.sealed / Storage.IN_BOX_COUNT)
  emptyBoxes(storage)
  storage.currentBox = 1

  state.stolen = stolen
end

-- StolenPartyAce: the highest level, ties to the earlier slot. Returns a slot of
-- the Stolen Party, or nil.
function Theft.aceSlot(state)
  local ace, best = nil, 0
  for i, mon in ipairs(state.stolen.party) do
    if (tonumber(mon.level) or 0) > best then ace, best = i, tonumber(mon.level) end
  end
  return ace
end

-- A healed copy for Max to field: full HP, no status, full PP (BoxMonToMon +
-- MonRestorePP). Everything else is the Pokemon itself.
local function healedCopy(mon)
  local copy = deepCopy(mon)
  Pokemon.applyStats(copy)
  copy.hp = copy.maxHp
  copy.status, copy.sleep, copy.statusNum = nil, nil, nil
  if type(copy.maxPp) == "table" then copy.pp = deepCopy(copy.maxPp) end
  copy.isShiny = Pokemon.isShiny(mon) -- read before the battle drops the trainer id
  return copy
end

-- CreateStolenPartyForBattle: party order, eggs left out; with `aceLast` (the
-- Reclamation) the ace comes last.
function Theft.partyForMax(state, aceLast)
  local ace = aceLast and Theft.aceSlot(state) or nil
  local out = {}
  for i, mon in ipairs(state.stolen.party) do
    if i ~= ace and not isEgg(mon) then out[#out + 1] = healedCopy(mon) end
  end
  if ace and not isEgg(state.stolen.party[ace]) then
    out[#out + 1] = healedCopy(state.stolen.party[ace])
  end
  return out
end

-- StolenMonRefusesMax. `foeParty` is Max's party in battle, `index` the acting
-- Pokemon's place in it. Returns nil (obeys), or "looks", "wont", "ignores",
-- "ace", and whether Max calls the ace back.
function Theft.refusal(foeParty, index, forced)
  local fainted, last = 0, #foeParty
  for _, mon in ipairs(foeParty) do
    if (tonumber(mon.hp) or 0) == 0 then fainted = fainted + 1 end
  end
  local isAce = index == last
  local percent = isAce and Theft.REFUSAL_PERCENT_ACE
    or Theft.REFUSAL_PERCENT_FIRST + Theft.REFUSAL_PERCENT_PER_KO * fainted
  if forced == false then return nil end
  if forced ~= true and Rng.Random() % 100 >= percent then return nil end
  if isAce then
    for i, mon in ipairs(foeParty) do
      if i ~= last and (tonumber(mon.hp) or 0) > 0 then return "ace", true end
    end
    return "ace", false
  elseif fainted < 2 then
    return "looks"
  elseif fainted < 4 then
    return "wont"
  end
  return "ignores"
end

-- ReturnItem: back to the bag; what the bag has no room for goes to the player's
-- item PC. Returns true if it went to the PC.
local function returnItem(session, id, qty)
  if Bag.add(session.bag, id, qty) then return false end
  -- The PC's 30 slots would have to be full as well as the bag's 42: more kinds
  -- of ordinary item than a player carries through two regions (theft.c).
  assert(Storage.addPcItem(session, id, qty), "no room in the bag or the item PC")
  return true
end

-- TheftReturnEverything: the Stolen Party to the first free PC slots, the sealed
-- boxes open, the bag and the money back. The Johto party stays in hand.
-- Returns false when nothing is held (theft.c then adds zeros: a second call
-- gives nothing twice), then whether some items went to the item PC, then how
-- many Pokemon the PC had no room for (returnLatecomers brings them later).
function Theft.returnEverything(session, state)
  local stolen = state.stolen
  if not stolen then return false, false, 0 end
  local storage = Storage.ensure(session)

  -- The sealed boxes come back at the front; what was stored during the Lockout
  -- moves behind them, keeping its slot (in the ROM it was already there).
  local lockoutMons = storedMons(storage)
  emptyBoxes(storage)
  for i, mon in ipairs(stolen.sealed) do
    local b = math.floor((i - 1) / Storage.IN_BOX_COUNT) + 1
    storage.boxes[b].mons[(i - 1) % Storage.IN_BOX_COUNT + 1] = mon
  end
  local waiting = {} -- in the ROM nothing stored has to move: what does here goes first
  for _, entry in ipairs(lockoutMons) do
    local b = entry.box + stolen.sealedBoxCount
    if b <= Storage.TOTAL_BOXES_COUNT then
      storage.boxes[b].mons[entry.slot] = entry.mon
    else
      waiting[#waiting + 1] = entry.mon
    end
  end
  for _, mon in ipairs(stolen.party) do
    if type(mon.maxPp) == "table" then mon.pp = deepCopy(mon.maxPp) end -- BoxMonRestorePP
    waiting[#waiting + 1] = mon
  end
  state.latecomers = waiting
  local late = Theft.returnLatecomers(session, state)
  storage.currentBox = 1 -- the PC opens on the returned team

  local toPC = false
  for _, pocket in ipairs(TAKEN_POCKETS) do
    for _, slot in ipairs(stolen.bag[pocket] or {}) do
      if returnItem(session, slot.id, slot.qty) then toPC = true end
    end
  end
  session.money = math.min(Theft.MAX_MONEY, (tonumber(session.money) or 0) + stolen.money)

  state.stolen = nil
  return true, toPC, late
end

-- BufferStolenPartyLead: the species of the first Pokemon of the Stolen Party
-- that is not an egg, or nil.
function Theft.leadSpecies(state)
  for _, mon in ipairs(state.stolen and state.stolen.party or {}) do
    if not isEgg(mon) then return mon.species end
  end
end

return Theft
