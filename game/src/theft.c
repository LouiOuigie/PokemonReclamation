#include "global.h"
#include "battle.h"
#include "data.h"
#include "event_data.h"
#include "item.h"
#include "money.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "string_util.h"
#include "constants/battle_string_ids.h"
#include "random.h"
#include "theft.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/items.h"

// Money the player is left with after the Theft.
#define THEFT_MONEY_LEFT 3000

// The stolen data reuses space the original game left unused. These fail the
// build if it ever grows past that space and shifts the save layout.
STATIC_ASSERT(sizeof(struct SaveBlock2) == 0xF24, StolenGoodsFitsInSaveBlock2);
STATIC_ASSERT(sizeof(struct SaveBlock1) == 0x3D68, StolenBagFitsInSaveBlock1);

void ClearStolenGoods(void)
{
    memset(&gSaveBlock2Ptr->stolen, 0, sizeof(gSaveBlock2Ptr->stolen));
    memset(&gSaveBlock1Ptr->stolenBag, 0, sizeof(gSaveBlock1Ptr->stolenBag));
}

static void TakePocket(struct ItemSlot *dest, struct ItemSlot *pocket, u32 count)
{
    u32 i;

    for (i = 0; i < count; i++)
    {
        dest[i].itemId = pocket[i].itemId;
        dest[i].quantity = (pocket[i].itemId != ITEM_NONE) ? GetBagItemQuantity(&pocket[i].quantity) : 0;
        pocket[i].itemId = ITEM_NONE;
        SetBagItemQuantity(&pocket[i].quantity, 0);
    }
}

// Moves every stored Pokemon to the front of the PC and returns how many
// boxes they fill.
static u8 CompactBoxes(void)
{
    u32 read, write = 0;
    struct BoxPokemon *boxes = &gPokemonStoragePtr->boxes[0][0];

    for (read = 0; read < TOTAL_BOXES_COUNT * IN_BOX_COUNT; read++)
    {
        if (GetBoxMonData(&boxes[read], MON_DATA_SANITY_HAS_SPECIES))
        {
            if (read != write)
            {
                boxes[write] = boxes[read];
                ZeroBoxMonData(&boxes[read]);
            }
            write++;
        }
    }
    return (write + IN_BOX_COUNT - 1) / IN_BOX_COUNT;
}

// The Theft: Team Rocket takes the party, the bag's items (key items stay)
// and most of the player's money, and the pre-Theft PC boxes are sealed.
void TheftTakeEverything(void)
{
    struct StolenGoods *stolen = &gSaveBlock2Ptr->stolen;
    struct StolenBag *bag = &gSaveBlock1Ptr->stolenBag;
    struct ItemSlot *tmHm = gSaveBlock1Ptr->bagPocket_TMHM;
    u32 i, money, left;

    ClearStolenGoods();

    stolen->partyCount = CalculatePlayerPartyCount();
    for (i = 0; i < PARTY_SIZE; i++)
        stolen->party[i] = gPlayerParty[i].box;
    ZeroPlayerPartyMons();
    gPlayerPartyCount = 0;

    TakePocket(bag->items, gSaveBlock1Ptr->bagPocket_Items, BAG_ITEMS_COUNT);
    TakePocket(bag->pokeBalls, gSaveBlock1Ptr->bagPocket_PokeBalls, BAG_POKEBALLS_COUNT);
    TakePocket(bag->berries, gSaveBlock1Ptr->bagPocket_Berries, BAG_BERRIES_COUNT);
    for (i = 0; i < BAG_TMHM_COUNT; i++) // TM quantities never exceed 99
    {
        stolen->tmHmIds[i] = tmHm[i].itemId;
        stolen->tmHmQuantities[i] = (tmHm[i].itemId != ITEM_NONE) ? GetBagItemQuantity(&tmHm[i].quantity) : 0;
        tmHm[i].itemId = ITEM_NONE;
        SetBagItemQuantity(&tmHm[i].quantity, 0);
    }

    money = GetMoney(&gSaveBlock1Ptr->money);
    left = (money < THEFT_MONEY_LEFT) ? money : THEFT_MONEY_LEFT;
    stolen->money = money - left;
    SetMoney(&gSaveBlock1Ptr->money, left);

    stolen->sealedBoxCount = CompactBoxes();
    if (stolen->sealedBoxCount < TOTAL_BOXES_COUNT)
        gPokemonStoragePtr->currentBox = stolen->sealedBoxCount;

    FlagSet(FLAG_LOCKOUT_ACTIVE);
    // No Pokemon until the player receives a Johto starter.
    FlagClear(FLAG_SYS_POKEMON_GET);
    // The sealed boxes are hidden by the PC (StorageIsBoxSealed); it is only
    // switched off when there is no open box left.
    if (stolen->sealedBoxCount >= TOTAL_BOXES_COUNT)
        FlagSet(FLAG_SYS_PC_STORAGE_DISABLED);
}

// Executive Max fights with the Stolen Party itself before the Reclamation,
// at full strength and fully healed. The trainer's own party in trainers.h is
// only a stand-in for when nothing was stolen (debug starts).
bool8 TrainerUsesStolenParty(u16 trainerNum)
{
    if (gSaveBlock2Ptr->stolen.partyCount == 0)
        return FALSE;
    switch (trainerNum)
    {
    case TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL:
    case TRAINER_EXECUTIVE_MAX_RECLAMATION:
        return TRUE;
    }
    return FALSE;
}

// The ace: the highest-level Pokemon (ties: the earlier slot).
static u32 StolenPartyAce(void)
{
    u32 i, ace = 0, bestLevel = 0;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct BoxPokemon *box = &gSaveBlock2Ptr->stolen.party[i];
        if (GetBoxMonData(box, MON_DATA_SPECIES, NULL) != SPECIES_NONE
         && GetLevelFromBoxMonExp(box) > bestLevel)
        {
            bestLevel = GetLevelFromBoxMonExp(box);
            ace = i;
        }
    }
    return ace;
}

static void AddStolenMon(struct Pokemon *party, u8 *count, u32 slot)
{
    struct BoxPokemon *box = &gSaveBlock2Ptr->stolen.party[slot];

    if (GetBoxMonData(box, MON_DATA_SPECIES, NULL) == SPECIES_NONE
     || GetBoxMonData(box, MON_DATA_IS_EGG, NULL))
        return;
    BoxMonToMon(box, &party[*count]); // full HP, no status
    MonRestorePP(&party[*count]);
    (*count)++;
}

// At the Reclamation Max keeps the ace for last.
u8 CreateStolenPartyForBattle(struct Pokemon *party, u16 trainerNum)
{
    u32 i, ace = PARTY_SIZE;
    u8 count = 0;

    ZeroEnemyPartyMons();
    if (trainerNum == TRAINER_EXECUTIVE_MAX_RECLAMATION)
        ace = StolenPartyAce();
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (i != ace)
            AddStolenMon(party, &count, i);
    }
    if (ace != PARTY_SIZE)
        AddStolenMon(party, &count, ace);
    return count;
}

// The AI's switch-in choice skips the party slot this returns: at the
// Reclamation Max keeps the ace (last in his party) until every other Pokemon
// has fainted. PARTY_SIZE when nothing is held back.
u8 StolenPartyHeldBackMon(void)
{
    s32 i, last = -1;

    if (gTrainerBattleOpponent_A != TRAINER_EXECUTIVE_MAX_RECLAMATION)
        return PARTY_SIZE;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gEnemyParty[i], MON_DATA_SPECIES) != SPECIES_NONE)
            last = i;
    }
    for (i = 0; i < last; i++)
    {
        if (GetMonData(&gEnemyParty[i], MON_DATA_HP) != 0)
            return last;
    }
    return PARTY_SIZE;
}

// The Stolen Party resists Max (ADR 0006): each time one of its Pokemon is
// ordered to move it may refuse, more often the more of Max's Pokemon are
// already down, and the ace (sent out last) most of all. Tuned (#29) with
// tools/reclamation_trials.py and set by the project owner (ADR 0006).
#define REFUSAL_PERCENT_FIRST   10 // Max's first Pokemon
#define REFUSAL_PERCENT_PER_KO  5  // added for each of Max's fainted Pokemon
#define REFUSAL_PERCENT_ACE     80

// STOLEN_MON_REFUSES (or STOLEN_ACE_WITHDRAWN) if the attacking Pokemon refuses;
// MULTISTRING_CHOOSER then picks its line, which moves from doubt to pride as the battle goes on.
u8 StolenMonRefusesMax(void)
{
    u32 i, fainted = 0, last = 0, percent;
    bool8 isAce;

    if (gTrainerBattleOpponent_A != TRAINER_EXECUTIVE_MAX_RECLAMATION)
        return STOLEN_MON_OBEYS;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gEnemyParty[i], MON_DATA_SPECIES) == SPECIES_NONE)
            continue;
        if (GetMonData(&gEnemyParty[i], MON_DATA_HP) == 0)
            fainted++;
        last = i;
    }
    // The ace is last in Max's party (CreateStolenPartyForBattle).
    isAce = (gBattlerPartyIndexes[gBattlerAttacker] == last);
    percent = isAce ? REFUSAL_PERCENT_ACE : REFUSAL_PERCENT_FIRST + REFUSAL_PERCENT_PER_KO * fainted;
    if (Random() % 100 >= percent)
        return STOLEN_MON_OBEYS;

    if (isAce)
    {
        gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_STOLEN_ACE_FIGHTS_FOR_PLAYER;
        // The ace is meant to come last. If it is out while another of Max's Pokemon can still
        // fight (his AI switched it in, or he revived one), its refusal makes him call it back.
        for (i = 0; i < PARTY_SIZE; i++)
        {
            if (i != last && GetMonData(&gEnemyParty[i], MON_DATA_SPECIES) != SPECIES_NONE
             && GetMonData(&gEnemyParty[i], MON_DATA_HP) != 0)
                return STOLEN_ACE_WITHDRAWN;
        }
    }
    else if (fainted < 2)
        gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_STOLEN_LOOKS_AT_PLAYER;
    else if (fainted < 4)
        gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_STOLEN_WONT_ATTACK_PLAYER;
    else
        gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_STOLEN_IGNORES_MAX;
    return STOLEN_MON_REFUSES;
}

// Back to the bag; what the bag has no room for goes to the player's item PC
// (issue 112: a full Items pocket used to lose it). Returns TRUE if it went
// to the PC.
static bool32 ReturnItem(u16 itemId, u16 quantity)
{
    bool32 stored;

    if (itemId == ITEM_NONE || AddBagItem(itemId, quantity))
        return FALSE;
    stored = AddPCItem(itemId, quantity);
    // The PC's 30 slots would have to be full as well as the bag's 42: more
    // kinds of ordinary item than a player carries through two regions.
    AGB_ASSERT(stored);
    return TRUE;
}

static bool32 ReturnPocket(struct ItemSlot *pocket, u32 count)
{
    u32 i;
    bool32 toPC = FALSE;

    for (i = 0; i < count; i++)
        toPC |= ReturnItem(pocket[i].itemId, pocket[i].quantity);
    return toPC;
}

// Moves the Stolen Party to the first free PC slots, and returns how many did
// not fit. Those stay in the stolen data until there is room (issue 113).
static u32 ReturnStolenParty(void)
{
    struct BoxPokemon *party = gSaveBlock2Ptr->stolen.party;
    struct BoxPokemon *boxes = &gPokemonStoragePtr->boxes[0][0];
    u32 i, slot = 0, left = 0;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetBoxMonData(&party[i], MON_DATA_SPECIES, NULL) == SPECIES_NONE)
            continue;
        while (slot < TOTAL_BOXES_COUNT * IN_BOX_COUNT && GetBoxMonData(&boxes[slot], MON_DATA_SANITY_HAS_SPECIES))
            slot++;
        if (slot == TOTAL_BOXES_COUNT * IN_BOX_COUNT)
        {
            left++;
            continue;
        }
        boxes[slot] = party[i];
        BoxMonRestorePP(&boxes[slot]);
        ZeroBoxMonData(&party[i]);
    }
    return left;
}

// Whenever the PC's storage is opened: anyone the full PC kept waiting.
void TheftReturnLatecomers(void)
{
    if (!FlagGet(FLAG_LOCKOUT_ACTIVE))
        ReturnStolenParty();
}

// Special, the Reclamation: the Stolen Party goes to the PC (the first free
// slots, beside the Kanto Pokemon in the boxes that were sealed), the bag and
// the money come back, and the sealed boxes open. VAR_RESULT: TRUE if some
// items had to go to the item PC. VAR_0x8004: how many POKeMON the PC had no
// room for; they come when it is next opened with room.
void TheftReturnEverything(void)
{
    struct StolenGoods *stolen = &gSaveBlock2Ptr->stolen;
    struct StolenBag *bag = &gSaveBlock1Ptr->stolenBag;
    u32 i;
    bool32 toPC;

    FlagClear(FLAG_LOCKOUT_ACTIVE);
    FlagClear(FLAG_SYS_PC_STORAGE_DISABLED);

    gSpecialVar_0x8004 = ReturnStolenParty();

    toPC = ReturnPocket(bag->items, BAG_ITEMS_COUNT);
    toPC |= ReturnPocket(bag->pokeBalls, BAG_POKEBALLS_COUNT);
    toPC |= ReturnPocket(bag->berries, BAG_BERRIES_COUNT);
    for (i = 0; i < BAG_TMHM_COUNT; i++)
        toPC |= ReturnItem(stolen->tmHmIds[i], stolen->tmHmQuantities[i]);
    gSpecialVar_Result = toPC;
    AddMoney(&gSaveBlock1Ptr->money, stolen->money);
    gPokemonStoragePtr->currentBox = 0; // the PC opens on the returned team

    // All but the party, whose returned members are already cleared.
    memset(stolen->tmHmIds, 0, sizeof(*stolen) - offsetof(struct StolenGoods, tmHmIds));
    memset(bag, 0, sizeof(*bag));
}

// Special: puts the species name of the Stolen Party's lead in gStringVar1.
void BufferStolenPartyLead(void)
{
    u32 i;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct BoxPokemon *box = &gSaveBlock2Ptr->stolen.party[i];
        u16 species = GetBoxMonData(box, MON_DATA_SPECIES, NULL);
        if (species != SPECIES_NONE && !GetBoxMonData(box, MON_DATA_IS_EGG, NULL))
        {
            StringCopy(gStringVar1, gSpeciesNames[species]);
            return;
        }
    }
    StringCopy(gStringVar1, gSpeciesNames[SPECIES_DRAGONITE]);
}
