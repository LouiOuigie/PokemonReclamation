// The Bug-Catching Contest in the National Park, after Crystal's engine/events/bug_contest/.
//
// The player enters with only their first POKéMON (the rest are held here), gets 20 PARK BALLS
// (FireRed's Safari ball counter, gNumSafariBalls, which battles already know how to spend) and
// 20 minutes of play time, catches in NationalPark_BugContest and keeps one catch. Judging uses
// Crystal's score formula against five of Crystal's ten contestants.
//
// All of this lives in EWRAM and is never saved: as in Crystal, the START menu has no SAVE while
// the contest runs, so a save always holds the party from before it (VAR_BUG_CONTEST is
// BUG_CONTEST_OFF in every save).
#include "global.h"
#include "bug_contest.h"
#include "data.h"
#include "event_data.h"
#include "event_scripts.h"
#include "overworld.h"
#include "pokemon.h"
#include "random.h"
#include "safari_zone.h"
#include "script.h"
#include "string_util.h"
#include "constants/bug_contest.h"
#include "constants/items.h"
#include "constants/species.h"

struct Contestant
{
    const u8 *name;
    struct { u16 species; u16 score; } catches[3];   // Crystal's 1st, 2nd, 3rd choice
};

struct Place
{
    u8 who;          // 0 = the player, else contestant index + 1
    u16 species;
    u16 score;
};

static EWRAM_DATA struct {
    struct Pokemon held[PARTY_SIZE - 1];   // the party except the first POKéMON
    struct Pokemon caught;
    struct Pokemon pending;                // the last battle's catch, until kept or let go
    u32 endTime;                           // play time in seconds when time is up
    u16 contestants;                       // bit i: contestant i takes part
    u8 heldCount;
    bool8 hasCaught;
    bool8 hasPending;
    struct Place places[3];                // 1st, 2nd, 3rd
} sContest = {0};

static const u8 sName_Don[] = _("BUG CATCHER DON");
static const u8 sName_Ed[] = _("BUG CATCHER ED");
static const u8 sName_Nick[] = _("COOLTRAINER NICK");
static const u8 sName_William[] = _("POKéFAN WILLIAM");
static const u8 sName_Benny[] = _("BUG CATCHER BENNY");
static const u8 sName_Barry[] = _("CAMPER BARRY");
static const u8 sName_Cindy[] = _("PICNICKER CINDY");
static const u8 sName_Josh[] = _("BUG CATCHER JOSH");
static const u8 sName_Samuel[] = _("YOUNGSTER SAMUEL");
static const u8 sName_Kipp[] = _("SCHOOL KID KIPP");

// Crystal's data/events/bug_contest_winners.asm. The scores are Crystal's, for its contest
// POKéMON's levels; ours are 8 higher (docs/adr/0004), which raises an average catch's score by
// about 45% (Crystal's formula over the contest table), so ScaledScore scales them by 29/20.
static const struct Contestant sContestants[NUM_BUG_CONTESTANTS] = {
    {sName_Don,     {{SPECIES_KAKUNA, 300},     {SPECIES_METAPOD, 285},    {SPECIES_CATERPIE, 226}}},
    {sName_Ed,      {{SPECIES_BUTTERFREE, 286}, {SPECIES_BUTTERFREE, 251}, {SPECIES_CATERPIE, 237}}},
    {sName_Nick,    {{SPECIES_SCYTHER, 357},    {SPECIES_BUTTERFREE, 349}, {SPECIES_PINSIR, 368}}},
    {sName_William, {{SPECIES_PINSIR, 332},     {SPECIES_BUTTERFREE, 324}, {SPECIES_VENONAT, 321}}},
    {sName_Benny,   {{SPECIES_BUTTERFREE, 318}, {SPECIES_WEEDLE, 295},     {SPECIES_CATERPIE, 285}}},
    {sName_Barry,   {{SPECIES_PINSIR, 366},     {SPECIES_VENONAT, 329},    {SPECIES_KAKUNA, 314}}},
    {sName_Cindy,   {{SPECIES_BUTTERFREE, 341}, {SPECIES_METAPOD, 301},    {SPECIES_CATERPIE, 264}}},
    {sName_Josh,    {{SPECIES_SCYTHER, 326},    {SPECIES_BUTTERFREE, 292}, {SPECIES_METAPOD, 282}}},
    {sName_Samuel,  {{SPECIES_WEEDLE, 270},     {SPECIES_PINSIR, 282},     {SPECIES_CATERPIE, 251}}},
    {sName_Kipp,    {{SPECIES_VENONAT, 267},    {SPECIES_PARAS, 254},      {SPECIES_KAKUNA, 259}}},
};

static const u8 sText_Stats[] = _("{STR_VAR_1} MIN. LEFT\nBALLS  {STR_VAR_2}");

static u32 PlayTimeSeconds(void)
{
    return gSaveBlock2Ptr->playTimeHours * 3600 + gSaveBlock2Ptr->playTimeMinutes * 60 + gSaveBlock2Ptr->playTimeSeconds;
}

bool8 BugContest_IsRunning(void)
{
    return VarGet(VAR_BUG_CONTEST) == BUG_CONTEST_RUNNING;
}

static u16 MinutesLeft(void)
{
    u32 now = PlayTimeSeconds();
    return now >= sContest.endTime ? 0 : (sContest.endTime - now + 59) / 60;
}

// special: start the contest with the first party POKéMON. VAR_RESULT: BUG_CONTEST_ENTER_*.
void BugContest_Enter(void)
{
    s32 i;

    if (GetMonData(&gPlayerParty[0], MON_DATA_IS_EGG))
    {
        gSpecialVar_Result = BUG_CONTEST_ENTER_EGG;
        return;
    }
    if (GetMonData(&gPlayerParty[0], MON_DATA_HP) == 0)
    {
        gSpecialVar_Result = BUG_CONTEST_ENTER_FAINTED;
        return;
    }
    // Returning the held POKéMON and the catch needs a PC box with room if the party was full;
    // with 14 boxes that is not worth checking.
    sContest.heldCount = gPlayerPartyCount - 1;
    for (i = 0; i < sContest.heldCount; i++)
    {
        sContest.held[i] = gPlayerParty[i + 1];
        ZeroMonData(&gPlayerParty[i + 1]);
    }
    gPlayerPartyCount = 1;
    sContest.hasCaught = FALSE;
    sContest.hasPending = FALSE;
    gNumSafariBalls = BUG_CONTEST_BALLS;
    sContest.endTime = PlayTimeSeconds() + BUG_CONTEST_MINUTES * 60;
    sContest.contestants = 0;
    for (i = 0; i < 5; )
    {
        u16 c = Random() % NUM_BUG_CONTESTANTS;
        if (!(sContest.contestants & (1 << c)))
        {
            sContest.contestants |= 1 << c;
            i++;
        }
    }
    VarSet(VAR_BUG_CONTEST, BUG_CONTEST_RUNNING);
    gSpecialVar_Result = BUG_CONTEST_ENTER_OK;
}

// special: the number of POKéMON the player brought (VAR_RESULT), for the gate's messages.
void BugContest_GetPartyCount(void)
{
    gSpecialVar_Result = gPlayerPartyCount;
}

// special: STR_VAR_1 = the minutes left (rounded up), as the gates ask "finish now?".
void BugContest_BufferMinutesLeft(void)
{
    ConvertIntToDecimalStringN(gStringVar1, MinutesLeft(), STR_CONV_MODE_LEFT_ALIGN, 2);
}

// special: VAR_RESULT = PARK BALLS left.
void BugContest_GetBallsLeft(void)
{
    gSpecialVar_Result = gNumSafariBalls;
}

// The START menu's box: minutes and balls left.
void BugContest_StatsText(u8 *dest)
{
    ConvertIntToDecimalStringN(gStringVar1, MinutesLeft(), STR_CONV_MODE_RIGHT_ALIGN, 2);
    ConvertIntToDecimalStringN(gStringVar2, gNumSafariBalls, STR_CONV_MODE_RIGHT_ALIGN, 2);
    StringExpandPlaceholders(dest, sText_Stats);
}

// Called on every step: time's up?
bool8 BugContest_TakeStep(void)
{
    if (!BugContest_IsRunning() || PlayTimeSeconds() < sContest.endTime)
        return FALSE;
    ScriptContext_SetupScript(BugContest_EventScript_TimesUp);
    return TRUE;
}

// The battle's givecaughtmon, in a contest battle: hold the catch until the script asks.
void BugContest_SetPendingCatch(struct Pokemon *mon)
{
    sContest.pending = *mon;
    sContest.hasPending = TRUE;
}

// special: after a contest battle. VAR_RESULT: BUG_CONTEST_*_CATCH. STR_VAR_1 = the new catch;
// on a second catch STR_VAR_2 and STR_VAR_3 = the one already kept and its level.
void BugContest_TakeCatch(void)
{
    if (!sContest.hasPending)
    {
        gSpecialVar_Result = BUG_CONTEST_NO_CATCH;
        return;
    }
    sContest.hasPending = FALSE;
    StringCopy(gStringVar1, gSpeciesNames[GetMonData(&sContest.pending, MON_DATA_SPECIES)]);
    if (!sContest.hasCaught)
    {
        sContest.caught = sContest.pending;
        sContest.hasCaught = TRUE;
        gSpecialVar_Result = BUG_CONTEST_FIRST_CATCH;
        return;
    }
    StringCopy(gStringVar2, gSpeciesNames[GetMonData(&sContest.caught, MON_DATA_SPECIES)]);
    ConvertIntToDecimalStringN(gStringVar3, GetMonData(&sContest.caught, MON_DATA_LEVEL), STR_CONV_MODE_LEFT_ALIGN, 3);
    gSpecialVar_Result = BUG_CONTEST_SECOND_CATCH;
}

// special: keep the new catch instead of the old one.
void BugContest_SwitchCatch(void)
{
    sContest.caught = sContest.pending;
}

// special: hide the contestants not taking part (FLAG_TEMP_1 + i hides contestant i). They show
// only while VAR_BUG_CONTEST equals VAR_0x8004 (BUG_CONTEST_RUNNING in the park, _JUDGING in
// the gate). Call from an ON_TRANSITION script: temp flags are cleared on every map load.
void BugContest_HideContestants(void)
{
    s32 i;
    bool8 on = VarGet(VAR_BUG_CONTEST) == gSpecialVar_0x8004;

    for (i = 0; i < NUM_BUG_CONTESTANTS; i++)
        if (!on || !(sContest.contestants & (1 << i)))
            FlagSet(FLAG_TEMP_1 + i);
}

// Crystal's ContestScore: max HP x 4, the other five stats, a bonus from bit 1 of four IVs (as
// Crystal's from its DVs, 0-29), remaining HP / 8, and 1 for a held item.
static u16 PlayerScore(void)
{
    struct Pokemon *mon = &sContest.caught;
    u16 score;

    if (!sContest.hasCaught)
        return 0;
    score = GetMonData(mon, MON_DATA_MAX_HP) * 4
          + GetMonData(mon, MON_DATA_ATK) + GetMonData(mon, MON_DATA_DEF) + GetMonData(mon, MON_DATA_SPEED)
          + GetMonData(mon, MON_DATA_SPATK) + GetMonData(mon, MON_DATA_SPDEF)
          + ((GetMonData(mon, MON_DATA_DEF_IV) >> 1) & 1) * 16 + ((GetMonData(mon, MON_DATA_ATK_IV) >> 1) & 1) * 8
          + ((GetMonData(mon, MON_DATA_SPATK_IV) >> 1) & 1) * 4 + ((GetMonData(mon, MON_DATA_SPEED_IV) >> 1) & 1)
          + GetMonData(mon, MON_DATA_HP) / 8
          + (GetMonData(mon, MON_DATA_HELD_ITEM) != ITEM_NONE);
    return score;
}

// Crystal's DetermineContestWinners: a score at least a place's takes it and pushes the rest down.
static void Rank(u8 who, u16 species, u16 score)
{
    s32 i, j;

    for (i = 0; i < 3; i++)
    {
        if (score >= sContest.places[i].score)
        {
            for (j = 2; j > i; j--)
                sContest.places[j] = sContest.places[j - 1];
            sContest.places[i].who = who;
            sContest.places[i].species = species;
            sContest.places[i].score = score;
            return;
        }
    }
}

// special: judge. VAR_RESULT = the player's place (1-3), or 0.
void BugContest_Judge(void)
{
    s32 i;

    for (i = 0; i < 3; i++)
    {
        sContest.places[i].who = 0xFF;
        sContest.places[i].species = SPECIES_NONE;
        sContest.places[i].score = 0;
    }
    for (i = 0; i < NUM_BUG_CONTESTANTS; i++)
    {
        if (sContest.contestants & (1 << i))
        {
            u16 pick;
            do
                pick = Random() & 3;
            while (pick == 3);
            Rank(i + 1, sContestants[i].catches[pick].species,
                 sContestants[i].catches[pick].score * 29 / 20 + (Random() & 7));
        }
    }
    if (sContest.hasCaught)
        Rank(0, GetMonData(&sContest.caught, MON_DATA_SPECIES), PlayerScore());
    gSpecialVar_Result = 0;
    for (i = 0; i < 3; i++)
        if (sContest.places[i].who == 0)
            gSpecialVar_Result = i + 1;
}

// special: VAR_0x8004 = a place (1-3) -> STR_VAR_1 who, STR_VAR_2 the POKéMON, STR_VAR_3 score.
void BugContest_BufferPlace(void)
{
    struct Place *p = &sContest.places[gSpecialVar_0x8004 - 1];

    StringCopy(gStringVar1, p->who == 0 ? gSaveBlock2Ptr->playerName : sContestants[p->who - 1].name);
    StringCopy(gStringVar2, gSpeciesNames[p->species]);
    ConvertIntToDecimalStringN(gStringVar3, p->score, STR_CONV_MODE_LEFT_ALIGN, 3);
}

// special: end the contest: the held POKéMON back into the party, then the catch (party or PC).
// VAR_RESULT: BUG_CONTEST_CATCH_*; STR_VAR_1 = the catch's name; VAR_0x8005 = how many were held.
void BugContest_ReturnMons(void)
{
    s32 i;

    for (i = 0; i < sContest.heldCount; i++)
        gPlayerParty[i + 1] = sContest.held[i];
    CalculatePlayerPartyCount();
    gSpecialVar_0x8005 = sContest.heldCount;
    sContest.heldCount = 0;
    gSpecialVar_Result = BUG_CONTEST_CATCH_NONE;
    if (sContest.hasCaught)
    {
        StringCopy(gStringVar1, gSpeciesNames[GetMonData(&sContest.caught, MON_DATA_SPECIES)]);
        gSpecialVar_Result = GiveMonToPlayer(&sContest.caught) == MON_GIVEN_TO_PARTY ? BUG_CONTEST_CATCH_PARTY : BUG_CONTEST_CATCH_PC;
        sContest.hasCaught = FALSE;
    }
    gNumSafariBalls = 0;
    VarSet(VAR_BUG_CONTEST, BUG_CONTEST_OFF);
}
