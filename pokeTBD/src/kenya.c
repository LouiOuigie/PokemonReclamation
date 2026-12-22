#include "global.h"
#include "event_data.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "string_util.h"
#include "constants/species.h"

// Randy's Spearow, "Kenya" (Crystal's Route 35 gate errand). Randy gives it in the Route 35
// gate; the sleepy man on Route 31 takes it. Kenya is known by species, nickname and OT, as
// Crystal's mail check effectively did. There is no letter: Kenya carries it in the story only.

#define KENYA_LEVEL  18      // Crystal's 10, +8 like Route 35 (docs/adr/0004)
#define RANDY_OT_ID  10305   // not the player's, so Kenya counts as traded (boosted EXP)

static const u8 sKenyaName[] = _("KENYA");
static const u8 sRandyName[] = _("RANDY");

// VAR_RESULT: MON_GIVEN_TO_PARTY, or MON_CANT_GIVE if the party is full (the script checks
// that first, as Crystal does, so Kenya never goes to the PC). Not GiveMonToPlayer: that makes
// the player the OT, and changing the OT ID after CreateMon garbles the Pokemon (a Bad Egg).
void GiveKenya(void)
{
    struct Pokemon mon;
    u8 male = MALE;
    u8 i;

    for (i = 0; i < PARTY_SIZE && GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) != SPECIES_NONE; i++)
        ;
    if (i == PARTY_SIZE)
    {
        gSpecialVar_Result = MON_CANT_GIVE;
        return;
    }
    CreateMon(&mon, SPECIES_SPEAROW, KENYA_LEVEL, USE_RANDOM_IVS, FALSE, 0, OT_ID_PRESET, RANDY_OT_ID);
    SetMonData(&mon, MON_DATA_NICKNAME, sKenyaName);
    SetMonData(&mon, MON_DATA_OT_NAME, sRandyName);
    SetMonData(&mon, MON_DATA_OT_GENDER, &male);
    gPlayerParty[i] = mon;
    gPlayerPartyCount = i + 1;
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_SPEAROW), FLAG_SET_SEEN);
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_SPEAROW), FLAG_SET_CAUGHT);
    gSpecialVar_Result = MON_GIVEN_TO_PARTY;
}

static bool8 IsKenya(struct Pokemon *mon)
{
    u8 name[POKEMON_NAME_LENGTH + 1];
    u8 ot[PLAYER_NAME_LENGTH + 1];

    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_SPEAROW || GetMonData(mon, MON_DATA_IS_EGG))
        return FALSE;
    GetMonData(mon, MON_DATA_NICKNAME, name);
    GetMonData(mon, MON_DATA_OT_NAME, ot);
    return StringCompare(name, sKenyaName) == 0 && StringCompare(ot, sRandyName) == 0;
}

// VAR_RESULT: 0 Kenya is not in the party, 1 Kenya is the only Pokemon (kept), 2 taken.
void TakeKenya(void)
{
    u8 i;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (!IsKenya(&gPlayerParty[i]))
            continue;
        if (CalculatePlayerPartyCount() == 1)
        {
            gSpecialVar_Result = 1;
            return;
        }
        ZeroMonData(&gPlayerParty[i]);
        CompactPartySlots();
        CalculatePlayerPartyCount();
        gSpecialVar_Result = 2;
        return;
    }
    gSpecialVar_Result = 0;
}
