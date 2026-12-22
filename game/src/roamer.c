#include "global.h"
#include "random.h"
#include "overworld.h"
#include "field_specials.h"
#include "roamer.h"
#include "event_data.h"
#include "pokedex.h"
#include "pokemon.h"
#include "constants/maps.h"
#include "constants/region_map_sections.h"
#include "constants/species.h"

// Pokémon Reclamation: Crystal's roaming beasts. Once the beasts are released in the Burned Tower, RAIKOU and
// ENTEI roam Johto's routes (Crystal's RoamMaps, the routes that are built), each on its own: on a
// route the player walks, a quarter of the wild grass encounters are that beast. They flee on the
// first turn and keep their HP and status between meetings; caught or knocked out, a beast is gone.
// FireRed's own roamer (one Kanto beast, by starter) is replaced; its special InitRoamer starts ours.
// The roamers live in SaveBlock1 (roamer, roamer2); where each roams is not saved, as in FireRed: on
// loading a save each goes to a random route.

#define ROAMER_LEVEL 50     // as Suicune at the Tin Tower; Crystal has all three at 40 (ADR 0004)

static const u16 sRoamerSpecies[NUM_ROAMERS] = {SPECIES_RAIKOU, SPECIES_ENTEI};
static const u16 sRoamerStartMaps[NUM_ROAMERS] = {MAP_ROUTE42, MAP_ROUTE37};   // Crystal's

EWRAM_DATA static u16 sLocationHistory[3] = {};       // the player's last three maps
EWRAM_DATA static u16 sRoamerMap[NUM_ROAMERS] = {};    // MAP_GROUP << 8 | MAP_NUM, as in constants/maps.h
EWRAM_DATA static u8 sEncounterRoamer = 0;             // the roamer in the current or last battle

// Each row: a route, then the routes next to it (Crystal's RoamMaps). Routes 44 and 45 are not built
// yet; Routes 40 and 41 are sea. Every route must have a row of its own, and each row at least two
// neighbours (RoamerMove picks one that is not the route before).
#define ___ 0xFFFF
static const u16 sRoamerLocations[][5] = {
    {MAP_ROUTE29, MAP_ROUTE30, MAP_ROUTE46, ___, ___},
    {MAP_ROUTE30, MAP_ROUTE29, MAP_ROUTE31, ___, ___},
    {MAP_ROUTE31, MAP_ROUTE30, MAP_ROUTE32, MAP_ROUTE36, ___},
    {MAP_ROUTE32, MAP_ROUTE36, MAP_ROUTE31, MAP_ROUTE33, ___},
    {MAP_ROUTE33, MAP_ROUTE32, MAP_ROUTE34, ___, ___},
    {MAP_ROUTE34, MAP_ROUTE33, MAP_ROUTE35, ___, ___},
    {MAP_ROUTE35, MAP_ROUTE34, MAP_ROUTE36, ___, ___},
    {MAP_ROUTE36, MAP_ROUTE35, MAP_ROUTE31, MAP_ROUTE32, MAP_ROUTE37},
    {MAP_ROUTE37, MAP_ROUTE36, MAP_ROUTE38, MAP_ROUTE42, ___},
    {MAP_ROUTE38, MAP_ROUTE37, MAP_ROUTE39, MAP_ROUTE42, ___},
    {MAP_ROUTE39, MAP_ROUTE38, MAP_ROUTE38, ___, ___},
    {MAP_ROUTE42, MAP_ROUTE43, MAP_ROUTE37, MAP_ROUTE38, ___},
    {MAP_ROUTE43, MAP_ROUTE42, MAP_ROUTE42, ___, ___},
    {MAP_ROUTE46, MAP_ROUTE29, MAP_ROUTE29, ___, ___},
};
#undef ___

static struct Roamer *GetRoamer(u32 i)
{
    return i == ROAMER_RAIKOU ? &gSaveBlock1Ptr->roamer : &gSaveBlock1Ptr->roamer2;
}

struct Roamer *GetEncounterRoamer(void)
{
    return GetRoamer(sEncounterRoamer);
}

void ClearRoamerData(void)
{
    u32 i;

    for (i = 0; i < NUM_ROAMERS; i++)
    {
        *GetRoamer(i) = (struct Roamer){};
        sRoamerMap[i] = 0;
    }
    for (i = 0; i < ARRAY_COUNT(sLocationHistory); i++)
        sLocationHistory[i] = 0;
}

// Special InitRoamer: the Burned Tower lets the beasts loose (once; FireRed's One Island script also
// calls it, which does nothing after that).
void InitRoamer(void)
{
    u32 i;
    struct Pokemon *mon = &gEnemyParty[0];

    if (GetRoamer(ROAMER_RAIKOU)->species != SPECIES_NONE)
        return;
    for (i = 0; i < NUM_ROAMERS; i++)
    {
        struct Roamer *r = GetRoamer(i);

        CreateMon(mon, sRoamerSpecies[i], ROAMER_LEVEL, USE_RANDOM_IVS, FALSE, 0, OT_ID_PLAYER_ID, 0);
        *r = (struct Roamer){};
        r->species = sRoamerSpecies[i];
        r->level = ROAMER_LEVEL;
        r->active = TRUE;
        r->ivs = GetMonData(mon, MON_DATA_IVS);
        r->personality = GetMonData(mon, MON_DATA_PERSONALITY);
        r->hp = GetMonData(mon, MON_DATA_MAX_HP);
        sRoamerMap[i] = sRoamerStartMaps[i];
    }
    ZeroEnemyPartyMons();
}

void UpdateLocationHistoryForRoamer(void)
{
    sLocationHistory[2] = sLocationHistory[1];
    sLocationHistory[1] = sLocationHistory[0];
    sLocationHistory[0] = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
}

static void MoveToOtherLocationSet(u32 i)
{
    u16 map;

    if (!GetRoamer(i)->active)
        return;
    do
        map = sRoamerLocations[Random() % ARRAY_COUNT(sRoamerLocations)][0];
    while (map == sRoamerMap[i]);
    sRoamerMap[i] = map;
}

void RoamerMoveToOtherLocationSet(void)
{
    u32 i;

    for (i = 0; i < NUM_ROAMERS; i++)
        MoveToOtherLocationSet(i);
}

// On every map change each beast runs to a neighbouring route (not the one the player came from two
// maps ago), and now and then to a random route anywhere.
void RoamerMove(void)
{
    u32 i, set;

    for (i = 0; i < NUM_ROAMERS; i++)
    {
        if (!GetRoamer(i)->active)
            continue;
        if (Random() % 16 == 0)
        {
            MoveToOtherLocationSet(i);
            continue;
        }
        for (set = 0; set < ARRAY_COUNT(sRoamerLocations); set++)
        {
            if (sRoamerLocations[set][0] == sRoamerMap[i])
            {
                // Draw among the neighbours the player was not on two maps ago. Routes 39, 43 and 46
                // have one neighbour: when that is the one to avoid, the beast goes there all the
                // same. (Drawing again until a neighbour fitted never ended in that case, and the
                // game hung in the middle of the map change.)
                u16 choices[ARRAY_COUNT(sRoamerLocations[0]) - 1];
                u32 k, n = 0;

                for (k = 1; k < ARRAY_COUNT(sRoamerLocations[0]); k++)
                {
                    if (sRoamerLocations[set][k] != 0xFFFF && sRoamerLocations[set][k] != sLocationHistory[2])
                        choices[n++] = sRoamerLocations[set][k];
                }
                // Every route has a neighbour: the table's rows each name at least one.
                sRoamerMap[i] = n != 0 ? choices[Random() % n] : sRoamerLocations[set][1];
                break;
            }
        }
        if (set == ARRAY_COUNT(sRoamerLocations))  // not on a route yet (a save just loaded)
            MoveToOtherLocationSet(i);
    }
}

bool8 IsRoamerAt(u8 mapGroup, u8 mapNum)
{
    u32 i;

    for (i = 0; i < NUM_ROAMERS; i++)
    {
        if (GetRoamer(i)->active && sRoamerMap[i] == ((mapGroup << 8) | mapNum))
            return TRUE;
    }
    return FALSE;
}

void CreateRoamerMonInstance(void)
{
    u32 status;
    struct Roamer *r = GetEncounterRoamer();
    struct Pokemon *mon = &gEnemyParty[0];

    ZeroEnemyPartyMons();
    CreateMonWithIVsPersonality(mon, r->species, r->level, r->ivs, r->personality);
    status = r->status;
    SetMonData(mon, MON_DATA_STATUS, &status);
    SetMonData(mon, MON_DATA_HP, &r->hp);
}

// A quarter of the grass encounters on a route where a beast is (if both are, either one).
bool8 TryStartRoamerEncounter(void)
{
    u32 i, start = Random() % NUM_ROAMERS;
    u16 here = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;

    if (Random() % 4 != 0)
        return FALSE;
    for (i = 0; i < NUM_ROAMERS; i++)
    {
        u32 r = (start + i) % NUM_ROAMERS;

        if (GetRoamer(r)->active && sRoamerMap[r] == here)
        {
            sEncounterRoamer = r;
            CreateRoamerMonInstance();
            return TRUE;
        }
    }
    return FALSE;
}

void UpdateRoamerHPStatus(struct Pokemon *mon)
{
    struct Roamer *r = GetEncounterRoamer();

    r->hp = GetMonData(mon, MON_DATA_HP);
    r->status = GetMonData(mon, MON_DATA_STATUS);
    MoveToOtherLocationSet(sEncounterRoamer);
}

void SetRoamerInactive(void)
{
    GetEncounterRoamer()->active = FALSE;
}

void GetRoamerLocation(u8 *mapGroup, u8 *mapNum)
{
    *mapGroup = sRoamerMap[ROAMER_RAIKOU] >> 8;
    *mapNum = sRoamerMap[ROAMER_RAIKOU] & 0xFF;
}

// The Pokedex's area page: the route where a beast of this species is now, or MAPSEC_NONE.
u16 GetRoamerLocationMapSectionId(u16 species)
{
    u32 i;

    for (i = 0; i < NUM_ROAMERS; i++)
    {
        struct Roamer *r = GetRoamer(i);
        if (r->active && r->species == species && sRoamerMap[i] != 0)
            return Overworld_GetMapHeaderByGroupAndId(sRoamerMap[i] >> 8, sRoamerMap[i] & 0xFF)->regionMapSectionId;
    }
    return MAPSEC_NONE;
}

// Special IsRoamerActive: VAR_0x8004 is ROAMER_RAIKOU or ROAMER_ENTEI. FALSE once caught or knocked
// out (the Tin Tower: a beast the player has caught no longer comes to watch).
bool8 IsRoamerActive(void)
{
    return GetRoamer(gSpecialVar_0x8004)->active;
}

// Special: whether the player has caught RAIKOU, ENTEI and SUICUNE (the Tin Tower's sage).
bool8 HasCaughtLegendaryBeasts(void)
{
    return GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_RAIKOU), FLAG_GET_CAUGHT)
        && GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_ENTEI), FLAG_GET_CAUGHT)
        && GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_SUICUNE), FLAG_GET_CAUGHT);
}
