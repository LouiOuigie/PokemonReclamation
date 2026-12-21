#include "global.h"
#include "battle.h"
#include "battle_setup.h"
#include "event_data.h"
#include "oak_ai.h"
#include "oak_battle.h"
#include "pokemon.h"
#include "random.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "constants/opponents.h"

// PokemonTBD, PROF. OAK's last battle (docs/oak-battle-plan.md): what sets him apart from other trainers.

#define OAK_FULL_RESTORES 5  // the project owner, 2026-12-20
#define OAK_REVIVES 2        // five at first; two since the owner's second look the same day, so the battle ends sooner

struct OakTraining
{
    u16 species;
    u8 nature;
    u8 abilityNum;
    u8 evs[NUM_STATS];      // HP, Attack, Defense, Speed, Sp. Atk, Sp. Def: 508 of the 510 any POKeMON can have
};

struct OakMewSet
{
    struct OakTraining training;
    u16 moves[MAX_MON_MOVES];
};

static const struct OakTraining sOakTraining[] = {
    {SPECIES_BLASTOISE, NATURE_CALM,    0, {252,   0, 128,   0,   0, 128}},
    {SPECIES_DRAGONITE, NATURE_MILD,    0, {252,   0,   0, 128, 128,   0}},
    {SPECIES_MAGNETON,  NATURE_MODEST,  0, {252,   0,   4,   0, 252,   0}}, // MAGNET PULL
    {SPECIES_METAGROSS, NATURE_ADAMANT, 0, {128, 252,   0, 128,   0,   0}},
    {SPECIES_SNORLAX,   NATURE_CAREFUL, 1, {128,   0, 252,   0,   0, 128}}, // THICK FAT
    {SPECIES_MEW,       NATURE_TIMID,   0, {252,   0,   0, 128, 128,   0}},
};

// In a rematch nobody can be sure what MEW knows. The first is the one of the first battle.
static const struct OakMewSet sMewSets[] = {
    {{SPECIES_MEW, NATURE_TIMID, 0, {252,   0, 0, 128, 128, 0}}, {MOVE_PSYCHIC, MOVE_THUNDERBOLT, MOVE_THUNDER_WAVE, MOVE_SOFT_BOILED}},
    {{SPECIES_MEW, NATURE_TIMID, 0, {252,   0, 0, 128, 128, 0}}, {MOVE_CALM_MIND, MOVE_PSYCHIC, MOVE_ICE_BEAM, MOVE_SOFT_BOILED}},
    {{SPECIES_MEW, NATURE_JOLLY, 0, {252, 128, 0, 128,   0, 0}}, {MOVE_SWORDS_DANCE, MOVE_EARTHQUAKE, MOVE_SHADOW_BALL, MOVE_SOFT_BOILED}},
};

bool8 IsOakLastBattle(void)
{
    return (gBattleTypeFlags & BATTLE_TYPE_TRAINER) && gTrainerBattleOpponent_A == TRAINER_PKMN_PROF_OAK_LAST;
}

// The same POKeMON with the nature, ability, EVs and moves given. Its nature and ability follow from its personality.
static void TrainMon(struct Pokemon *mon, const struct OakTraining *training, const u16 *moves)
{
    u32 i, personality = GetMonData(mon, MON_DATA_PERSONALITY);
    u16 item = GetMonData(mon, MON_DATA_HELD_ITEM);

    while (personality % NUM_NATURES != training->nature || (personality & 1) != training->abilityNum)
        personality++;
    CreateMon(mon, training->species, GetMonData(mon, MON_DATA_LEVEL), MAX_PER_STAT_IVS, TRUE, personality, OT_ID_RANDOM_NO_SHINY, 0);
    SetMonData(mon, MON_DATA_HELD_ITEM, &item);
    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, moves[i], i);
    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, MON_DATA_HP_EV + i, &training->evs[i]);
    CalculateMonStats(mon);
    i = GetMonData(mon, MON_DATA_MAX_HP);
    SetMonData(mon, MON_DATA_HP, &i);
}

void TrainOakParty(struct Pokemon *party, u16 trainerId)
{
    u32 i, j;
    u16 moves[MAX_MON_MOVES];
    const struct OakMewSet *set;

    if (trainerId != TRAINER_PKMN_PROF_OAK_LAST)
        return;
    OakForgetEverything();
    for (i = 0; i < ARRAY_COUNT(sOakTraining); i++)
    {
        for (j = 0; j < MAX_MON_MOVES; j++)
            moves[j] = GetMonData(&party[i], MON_DATA_MOVE1 + j);
        TrainMon(&party[i], &sOakTraining[i], moves);
    }
    if (FlagGet(FLAG_BEAT_OAK_LAST_BATTLE))
    {
        set = &sMewSets[Random() % ARRAY_COUNT(sMewSets)];
        TrainMon(&party[PARTY_SIZE - 1], &set->training, set->moves);
    }
}

// MEW, the last of his party, waits until no other can battle: its slot, or PARTY_SIZE when nothing is held back.
u8 OakHeldBackMon(void)
{
    u32 i;

    if (!IsOakLastBattle())
        return PARTY_SIZE;
    for (i = 0; i < PARTY_SIZE - 1; i++)
    {
        if (GetMonData(&gEnemyParty[i], MON_DATA_HP) != 0)
            return PARTY_SIZE - 1;
    }
    return PARTY_SIZE;
}

// How many of this item a trainer has: one of each listed, but for OAK.
u8 GetTrainerItemUses(u16 item)
{
    if (!IsOakLastBattle())
        return 1;
    return item == ITEM_REVIVE ? OAK_REVIVES : OAK_FULL_RESTORES;
}

// A REVIVE costs the turn: OAK waits until two have fallen and the one in battle is in no hurry. Never once MEW is
// out, which is his last whatever happens.
bool8 OakShouldRevive(void)
{
    u32 i, fainted = 0;

    for (i = 0; i < PARTY_SIZE; i++)
        fainted += GetMonData(&gEnemyParty[i], MON_DATA_HP) == 0;
    return fainted >= 2
        && gBattlerPartyIndexes[gActiveBattler] != PARTY_SIZE - 1
        && gBattleMons[gActiveBattler].hp > gBattleMons[gActiveBattler].maxHP / 2;
}
