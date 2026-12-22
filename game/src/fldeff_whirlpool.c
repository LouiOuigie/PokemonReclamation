// Pokémon Reclamation: HM09 Whirlpool's field use (ADR 0008), after Crystal's TryWhirlpoolOW.
//
// Surfing and facing a whirlpool (a metatile with MB_WHIRLPOOL, e.g. Route 41's), the move calms
// it: the cell becomes open sea. Only the loaded map changes, so reloading the map brings the
// whirlpool back, as in Crystal. Pressing A at it runs EventScript_Whirlpool
// (data/scripts/field_moves.inc); the party menu's WHIRLPOOL runs EventScript_FldEffWhirlpool.

#include "global.h"
#include "gflib.h"
#include "event_scripts.h"
#include "field_camera.h"
#include "field_effect.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "fldeff.h"
#include "metatile_behavior.h"
#include "overworld.h"
#include "party_menu.h"
#include "script.h"
#include "constants/field_effects.h"
#include "constants/metatile_labels.h"
#include "constants/songs.h"

static void FieldCallback_UseWhirlpool(void);
static void CalmWhirlpool(void);

bool8 SetUpFieldMove_Whirlpool(void)
{
    s16 x, y;

    GetXYCoordsOneStepInFrontOfPlayer(&x, &y);
    if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING)
     && MetatileBehavior_IsWhirlpool(MapGridGetMetatileBehaviorAt(x, y)))
    {
        gFieldCallback2 = FieldCallback_PrepareFadeInFromMenu;
        gPostMenuFieldCallback = FieldCallback_UseWhirlpool;
        return TRUE;
    }
    return FALSE;
}

static void FieldCallback_UseWhirlpool(void)
{
    gFieldEffectArguments[0] = GetCursorSelectionMonId();
    ScriptContext_SetupScript(EventScript_FldEffWhirlpool);
}

// The Pokemon's picture flashes up (as for Rock Smash), then CalmWhirlpool.
bool8 FldEff_UseWhirlpool(void)
{
    u8 taskId = CreateFieldEffectShowMon();

    FLDEFF_SET_FUNC_TO_DATA(CalmWhirlpool);
    return FALSE;
}

// The whirlpool in front (gPlayerFacingPosition, set by CreateFieldEffectShowMon) becomes open
// sea, passable, at the surfing player's elevation.
static void CalmWhirlpool(void)
{
    s16 x = gPlayerFacingPosition.x, y = gPlayerFacingPosition.y;
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    PlaySE(SE_M_WHIRLPOOL);
    MapGridSetMetatileEntryAt(x, y, METATILE_General_CalmWater
                              | MapGridGetElevationAt(player->currentCoords.x, player->currentCoords.y) << MAPGRID_ELEVATION_SHIFT);
    CurrentMapDrawMetatileAt(x, y);
    FieldEffectActiveListRemove(FLDEFF_USE_WHIRLPOOL);
    ScriptContext_Enable();
}
