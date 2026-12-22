#include "global.h"
#include "script_pokemon_util.h"
#include "event_data.h"
#include "credits.h"
#include "overworld.h"
#include "hall_of_fame.h"
#include "load_save.h"
#include "save.h"
#include "item.h"
#include "constants/heal_locations.h"
#include "constants/items.h"
#include "constants/maps.h"

// Pokémon Reclamation: the Johto League and the Masters League leave the player at the Plateau, not at home.
// BLUE beaten on MT. SILVER (FLAG_TEMP_6, set in the Hall of Fame): the credits, then home.
bool8 HallOfFameEndsAtPlateau(void)
{
    if (FlagGet(FLAG_TEMP_6))
        return FALSE;
    return VarGet(VAR_MASTERS_LEAGUE) >= 2
        || (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_LEAGUE_HALL_OF_FAME)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_LEAGUE_HALL_OF_FAME));
}

bool8 EnterHallOfFame(void)
{
    bool8 ribbonState;
    bool8 *r7;
    int i;
    bool8 gaveAtLeastOneRibbon;
    HealPlayerParty();
    if (FlagGet(FLAG_SYS_GAME_CLEAR) == TRUE)
    {
        gHasHallOfFameRecords = TRUE;
    }
    else
    {
        gHasHallOfFameRecords = FALSE;
        FlagSet(FLAG_SYS_GAME_CLEAR);
    }
    if (GetGameStat(GAME_STAT_FIRST_HOF_PLAY_TIME) == 0)
    {
        SetGameStat(GAME_STAT_FIRST_HOF_PLAY_TIME, (gSaveBlock2Ptr->playTimeHours << 16) | (gSaveBlock2Ptr->playTimeMinutes << 8) | gSaveBlock2Ptr->playTimeSeconds);
    }
    SetContinueGameWarpStatus();
    SetContinueGameWarpToHealLocation(HallOfFameEndsAtPlateau() ? HEAL_LOCATION_INDIGO_PLATEAU : HEAL_LOCATION_PALLET_TOWN);
    gaveAtLeastOneRibbon = FALSE;
    for (i = 0, r7 = &ribbonState; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gPlayerParty[i], MON_DATA_SANITY_HAS_SPECIES) && !GetMonData(&gPlayerParty[i], MON_DATA_SANITY_IS_EGG))
        {
            if (!GetMonData(&gPlayerParty[i], MON_DATA_CHAMPION_RIBBON))
            {
                *r7 = TRUE;
                SetMonData(&gPlayerParty[i], MON_DATA_CHAMPION_RIBBON, &ribbonState);
                gaveAtLeastOneRibbon = TRUE;
            }
        }
    }
    if (gaveAtLeastOneRibbon == TRUE)
    {
        IncrementGameStat(GAME_STAT_RECEIVED_RIBBONS);
        FlagSet(FLAG_SYS_RIBBON_GET);
#if REVISION >= 0xA
        // The player has entered the Hall of Fame for the first time.
        // (At least, this is probably what was intended, except giving at least one Champion Ribbon does not imply first Hall of Fame entry)
        // Give the event ticket, and the flags for obtaining it, if required.
        // Pokémon Reclamation: not the AURORA TICKET, which is BLUE's prize on MT. SILVER; and the tickets are with the stolen bag in the Lockout
        if (!CheckBagHasItem(ITEM_MYSTIC_TICKET, 1) && !FlagGet(FLAG_LOCKOUT_ACTIVE))
        {
             AddBagItem(ITEM_MYSTIC_TICKET, 1);
             FlagSet(FLAG_ENABLE_SHIP_NAVEL_ROCK);
             FlagSet(FLAG_RECEIVED_MYSTIC_TICKET);
        }
#endif
    }
    SetMainCallback2(CB2_DoHallOfFameScreen);
    return FALSE;
}

// Pokémon Reclamation, special: the homecoming's credits end in a reset, as FireRed's do, so the game is
// saved first (the Hall of Fame does the same) with CONTINUE set to start in front of the
// player's house in PALLET TOWN.
void HomecomingSave(void)
{
    SetContinueGameWarpStatus();
    SetContinueGameWarpToHealLocation(HEAL_LOCATION_PALLET_TOWN);
    TrySavingData(SAVE_NORMAL);
}

bool8 SetCB2WhiteOut(void)
{
    SetMainCallback2(CB2_WhiteOut);
    return FALSE;
}
