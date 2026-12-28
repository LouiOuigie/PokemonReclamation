#include "global.h"
#include "battle.h"
#include "battle_setup.h"
#include "characters.h"
#include "event_data.h"
#include "masters_league.h"
#include "pokemon.h"
#include "string_util.h"
#include "vs_seeker.h"
#include "constants/opponents.h"
#include "constants/trainers.h"
#include "data/masters_league_levels.h"

extern const struct Evolution gEvolutionTable[][EVOS_PER_MON];

// Pokémon Reclamation, the Masters League (docs/masters-league-plan.md): from the summit on, every ordinary
// Kanto trainer fights with the team they always had, grown up, and every Leader's POKeMON is trained. Johto's
// ordinary trainers want another battle too, at the levels their VS SEEKER rematches have (vs_seeker.c).

#define KANTO_TRAINER_IV     10
#define KANTO_LEVEL_SPREAD   3                       // the weakest of a team is at most this far below its strongest
#define MASTERS_EV           (MAX_TOTAL_EVS / NUM_STATS) // the same in every stat

// The Leaders and everyone after them; Hoenn's Leaders in Kanto's gyms have none.
static const u16 sFullEvTrainers[] = {
    TRAINER_LEADER_BROCK_MASTERS,
    TRAINER_LEADER_MISTY_MASTERS,
    TRAINER_LEADER_LT_SURGE_MASTERS,
    TRAINER_LEADER_ERIKA_MASTERS,
    TRAINER_LEADER_KOGA_MASTERS,
    TRAINER_LEADER_SABRINA_MASTERS,
    TRAINER_LEADER_BLAINE_MASTERS,
    TRAINER_LEADER_GIOVANNI_MASTERS,
    TRAINER_GOLD_MASTERS_TOTODILE,
    TRAINER_GOLD_MASTERS_CHIKORITA,
    TRAINER_GOLD_MASTERS_CYNDAQUIL,
    TRAINER_BRENDAN_MASTERS_BULBASAUR,
    TRAINER_BRENDAN_MASTERS_SQUIRTLE,
    TRAINER_BRENDAN_MASTERS_CHARMANDER,
    TRAINER_MAY_MASTERS_BULBASAUR,
    TRAINER_MAY_MASTERS_SQUIRTLE,
    TRAINER_MAY_MASTERS_CHARMANDER,
    TRAINER_LEAF_MT_MOON,
    TRAINER_LEAF_VICTORY_ROAD,
    TRAINER_ELITE_FOUR_SIDNEY_MASTERS,
    TRAINER_ELITE_FOUR_PHOEBE_MASTERS,
    TRAINER_ELITE_FOUR_GLACIA_MASTERS,
    TRAINER_ELITE_FOUR_DRAKE_MASTERS,
    TRAINER_CHAMPION_STEVEN_MASTERS,
    TRAINER_LEADER_FALKNER_MASTERS,
    TRAINER_LEADER_BUGSY_MASTERS,
    TRAINER_LEADER_WHITNEY_MASTERS,
    TRAINER_LEADER_MORTY_MASTERS,
    TRAINER_LEADER_CHUCK_MASTERS,
    TRAINER_LEADER_JASMINE_MASTERS,
    TRAINER_LEADER_PRYCE_MASTERS,
    TRAINER_LEADER_CLAIR_MASTERS,
    TRAINER_ELITE_FOUR_LORELEI_MASTERS,
    TRAINER_ELITE_FOUR_BRUNO_MASTERS,
    TRAINER_ELITE_FOUR_AGATHA_MASTERS,
    TRAINER_ELITE_FOUR_LANCE_MASTERS,
    TRAINER_CHAMPION_GOLD,
    TRAINER_BRENDAN_MT_SILVER_BULBASAUR,
    TRAINER_BRENDAN_MT_SILVER_SQUIRTLE,
    TRAINER_BRENDAN_MT_SILVER_CHARMANDER,
    TRAINER_MAY_MT_SILVER_BULBASAUR,
    TRAINER_MAY_MT_SILVER_SQUIRTLE,
    TRAINER_MAY_MT_SILVER_CHARMANDER,
    TRAINER_SILVER_MT_SILVER_SWAMPERT,
    TRAINER_SILVER_MT_SILVER_SCEPTILE,
    TRAINER_SILVER_MT_SILVER_BLAZIKEN,
    TRAINER_BLUE_MT_SILVER_BULBASAUR,
    TRAINER_BLUE_MT_SILVER_SQUIRTLE,
    TRAINER_BLUE_MT_SILVER_CHARMANDER,
    TRAINER_ASH_MT_SILVER,
};

// BRENDAN, MAY and SILVER on MT. SILVER battle as often as asked; once BLUE is beaten they have trained, to just under his level.
#define MT_SILVER_REMATCH_BOOST 5

static bool8 IsStrongerMtSilverRival(u16 trainerId)
{
    return trainerId >= TRAINER_BRENDAN_MT_SILVER_BULBASAUR && trainerId <= TRAINER_SILVER_MT_SILVER_BLAZIKEN
        && VarGet(VAR_MAP_SCENE_MT_SILVER) >= 4;
}

static bool8 HasFullEvs(u16 trainerId)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sFullEvTrainers); i++)
    {
        if (sFullEvTrainers[i] == trainerId)
            return TRUE;
    }
    return FALSE;
}

// KAZ and TORU, on MT. SILVER, carry BLUE's teams as the player met them: which depends on the starter of the
// first journey. Only the party is taken from the trainer returned. (One trainer each in the script, because the
// VS SEEKER and a trainer's sight read the trainer from the script's first command.)
u16 GetPartyTrainer(u16 trainerId)
{
    static const u16 sKaz[] = {TRAINER_COOLTRAINER_KAZ, TRAINER_COOLTRAINER_KAZ_SQUIRTLE, TRAINER_COOLTRAINER_KAZ_CHARMANDER};
    static const u16 sToru[] = {TRAINER_COOLTRAINER_TORU, TRAINER_COOLTRAINER_TORU_SQUIRTLE, TRAINER_COOLTRAINER_TORU_CHARMANDER};

    if (trainerId == TRAINER_COOLTRAINER_KAZ)
        return sKaz[VarGet(VAR_STARTER_MON)];
    if (trainerId == TRAINER_COOLTRAINER_TORU)
        return sToru[VarGet(VAR_STARTER_MON)];
    return trainerId;
}

bool8 IsPoweredUpKantoTrainer(u16 trainerId)
{
    return VarGet(VAR_MASTERS_LEAGUE) >= 2 && trainerId < MAX_TRAINERS_COUNT && sKantoTrainerLevels[trainerId] != 0;
}

// The strongest POKeMON's level right after the summit; 0 for anyone but JOHTO's ordinary trainers.
u8 GetJohtoTrainerLevel(u16 trainerId)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sJohtoTrainers); i++)
    {
        if (sJohtoTrainers[i].trainerId == trainerId)
            return sJohtoTrainers[i].level;
    }
    return 0;
}

// One of those who want another battle since the summit, whether or not they have had it.
bool8 IsReturningJohtoTrainer(u16 trainerId)
{
    return VarGet(VAR_MASTERS_JOHTO) != 0 && GetJohtoTrainerLevel(trainerId) != 0;
}

// The same, and their VS SEEKER teams.
bool8 IsGrownUpJohtoTrainer(u16 trainerId)
{
    return IsReturningJohtoTrainer(trainerId) || (VarGet(VAR_MASTERS_JOHTO) != 0 && IsJohtoRematchTrainer(trainerId));
}

// When a map loads: JOHTO's trainers all want another battle, once, from the summit on. Not part of OpenMastersLeague,
// so that a saved game whose summit was before this existed gets it too.
void TryBringBackJohtoTrainers(void)
{
    u32 i;

    if (VarGet(VAR_MASTERS_LEAGUE) < 2 || VarGet(VAR_MASTERS_JOHTO) != 0)
        return;
    for (i = 0; i < ARRAY_COUNT(sJohtoTrainers); i++)
        ClearTrainerFlag(sJohtoTrainers[i].trainerId);
    VarSet(VAR_MASTERS_JOHTO, 1);
}

// The last stage of a POKeMON, however it evolves. Of several ways to grow (EEVEE) each trainer's took one.
u16 GetLastStage(u16 species, u32 personality)
{
    u32 i, count;

    while (TRUE)
    {
        for (count = 0; count < EVOS_PER_MON && gEvolutionTable[species][count].targetSpecies != SPECIES_NONE; count++)
            ;
        if (count == 0)
            return species;
        i = (personality >> 8) % count;
        species = gEvolutionTable[species][i].targetSpecies;
    }
}

// LANCE's RAYQUAZA is shiny: the same POKeMON again, with an OT ID that makes its personality a shiny one.
static void MakeTrainerMonShiny(struct Pokemon *mon)
{
    u32 i, personality = GetMonData(mon, MON_DATA_PERSONALITY);
    u16 item = GetMonData(mon, MON_DATA_HELD_ITEM);
    u16 moves[MAX_MON_MOVES];

    for (i = 0; i < MAX_MON_MOVES; i++)
        moves[i] = GetMonData(mon, MON_DATA_MOVE1 + i);
    CreateMon(mon, GetMonData(mon, MON_DATA_SPECIES), GetMonData(mon, MON_DATA_LEVEL), MAX_PER_STAT_IVS, TRUE, personality,
              OT_ID_PRESET, HIHALF(personality) ^ LOHALF(personality));
    SetMonData(mon, MON_DATA_HELD_ITEM, &item);
    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, moves[i], i);
}

void StrengthenMastersLeagueParty(struct Pokemon *party, u16 trainerId, u8 count)
{
    u32 i, j, personality, exp;
    u8 ev = MASTERS_EV, top = 0, behind;

    if (HasFullEvs(trainerId))
    {
        for (i = 0; i < count; i++)
        {
            if (trainerId == TRAINER_ELITE_FOUR_LANCE_MASTERS && GetMonData(&party[i], MON_DATA_SPECIES) == SPECIES_RAYQUAZA)
                MakeTrainerMonShiny(&party[i]);
            if (IsStrongerMtSilverRival(trainerId))
            {
                exp = gExperienceTables[gSpeciesInfo[GetMonData(&party[i], MON_DATA_SPECIES)].growthRate]
                                       [GetMonData(&party[i], MON_DATA_LEVEL) + MT_SILVER_REMATCH_BOOST];
                SetMonData(&party[i], MON_DATA_EXP, &exp);  // CalculateMonStats, below, takes the level from it
            }
            for (j = 0; j < NUM_STATS; j++)
                SetMonData(&party[i], MON_DATA_HP_EV + j, &ev);
            CalculateMonStats(&party[i]);
        }
        return;
    }
    if (!IsPoweredUpKantoTrainer(trainerId))
        return;
    for (i = 0; i < count; i++)
        top = max(top, GetMonData(&party[i], MON_DATA_LEVEL));
    for (i = 0; i < count; i++)
    {
        personality = GetMonData(&party[i], MON_DATA_PERSONALITY);
        behind = min(top - GetMonData(&party[i], MON_DATA_LEVEL), KANTO_LEVEL_SPREAD);
        CreateMon(&party[i], GetLastStage(GetMonData(&party[i], MON_DATA_SPECIES), personality), sKantoTrainerLevels[trainerId] - behind,
                  KANTO_TRAINER_IV, TRUE, personality, OT_ID_RANDOM_NO_SHINY, 0);
    }
}

// Special, at the end of the summit: Kanto's trainers all want another battle.
void OpenMastersLeague(void)
{
    u32 i;

    for (i = 0; i < MAX_TRAINERS_COUNT; i++)
    {
        if (sKantoTrainerLevels[i] != 0)
            ClearTrainerFlag(i);
    }
    VarSet(VAR_MASTERS_LEAGUE, 2);
}

// Special, in an OnTransition script: the player arrives at (VAR_0x8004, VAR_0x8005) instead. It runs
// before the player is placed, so there is no jump on screen.
void SetPlayerArrivalPos(void)
{
    gSaveBlock1Ptr->pos.x = gSpecialVar_0x8004;
    gSaveBlock1Ptr->pos.y = gSpecialVar_0x8005;
}

// Special: whether the trainer about to battle is the first one met since the summit: 1 in KANTO, 2 in JOHTO.
u16 TrainerShouldExplainMastersLeague(void)
{
    if (VarGet(VAR_MASTERS_LEAGUE) == 2 && IsPoweredUpKantoTrainer(gTrainerBattleOpponent_A))
        return 1;
    if (VarGet(VAR_MASTERS_JOHTO) == 1 && IsReturningJohtoTrainer(gTrainerBattleOpponent_A))
        return 2;
    return 0;
}

// The eight Leaders. GIOVANNI comes last, once the other seven are beaten.
static const u16 sMastersLeaders[] = {
    TRAINER_LEADER_BROCK_MASTERS,
    TRAINER_LEADER_MISTY_MASTERS,
    TRAINER_LEADER_LT_SURGE_MASTERS,
    TRAINER_LEADER_ERIKA_MASTERS,
    TRAINER_LEADER_KOGA_MASTERS,
    TRAINER_LEADER_SABRINA_MASTERS,
    TRAINER_LEADER_BLAINE_MASTERS,
    TRAINER_LEADER_GIOVANNI_MASTERS,
};

// Special: how many of them the player has beaten.
u16 CountBeatenMastersLeaders(void)
{
    u32 i, count = 0;

    for (i = 0; i < ARRAY_COUNT(sMastersLeaders); i++)
        count += HasTrainerBeenFought(sMastersLeaders[i]);
    return count;
}

// Special, for LANCE: the names of those still to beat, three to a line, in gStringVar4; GIOVANNI only when he is
// the last. Returns how many.
u16 BufferMastersLeadersLeft(void)
{
    static const u8 sText_Comma[] = _(", ");
    static const u8 sText_CommaNewLine[] = _(",\n");
    static const u8 sText_CommaScroll[] = _(",\l");  // the box holds two lines: the third scrolls in
    static const u8 sText_End[] = _(".");
    u32 i, count = 0;

    gStringVar4[0] = EOS;
    for (i = 0; i < ARRAY_COUNT(sMastersLeaders); i++)
    {
        if (HasTrainerBeenFought(sMastersLeaders[i]) || (sMastersLeaders[i] == TRAINER_LEADER_GIOVANNI_MASTERS && count != 0))
            continue;
        if (count != 0)
            StringAppend(gStringVar4, count == 3 ? sText_CommaNewLine : count == 6 ? sText_CommaScroll : sText_Comma);
        StringAppend(gStringVar4, gTrainers[sMastersLeaders[i]].trainerName);
        count++;
    }
    StringAppend(gStringVar4, sText_End);
    return count;
}
