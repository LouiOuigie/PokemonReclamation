#include "global.h"
#include "gflib.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "pokemon.h"
#include "script.h"
#include "trig.h"
#include "constants/event_objects.h"
#include "constants/moves.h"
#include "constants/region_map_sections.h"
#include "celebi.h"

// Pokémon Reclamation: CELEBI at the Ilex Forest shrine (data/maps/IlexForest/scripts.inc).

#define FLIGHT_TIME  260
#define HOVER_TIME   40                     // above the ground before the script goes on
#define START_Y      (-16)
#define SWAY         60                     // pixels to each side at the top, none at the end
#define HOVER_X      (DISPLAY_WIDTH / 2)    // between the shrine and the player, who is at the screen's middle
#define HOVER_Y      62

#define sTimer data[0]

// Crystal's flight (engine/events/celebi.asm): down from above the trees, swaying from side to side
// less and less. After HOVER_TIME the waiting script goes on and CELEBI hovers until the battle.
static void SpriteCB_Celebi(struct Sprite *sprite)
{
    s16 t = ++sprite->sTimer;

    if (t <= FLIGHT_TIME)
    {
        s16 left = FLIGHT_TIME - t;
        s16 x = HOVER_X + Sin((t * 3) & 0xFF, SWAY * left / FLIGHT_TIME);

        if (x != sprite->x)
            sprite->hFlip = x > sprite->x;
        sprite->x = x;
        sprite->y = START_Y + (HOVER_Y - START_Y) * t / FLIGHT_TIME;
    }
    sprite->y2 = Sin((t * 6) & 0xFF, 3);
    if (t == FLIGHT_TIME + HOVER_TIME)
        ScriptContext_Enable();
    if (t == FLIGHT_TIME + HOVER_TIME + 128)
        sprite->sTimer -= 128;  // three whole bobs
}

void DoCelebiFlight(void)
{
    u8 spriteId = CreateObjectGraphicsSprite(OBJ_EVENT_GFX_CELEBI, SpriteCB_Celebi, HOVER_X, START_Y, 0);

    gSprites[spriteId].oam.priority = 1;    // in front of the treetops
}

// Its moves at level 70 would include PERISH SONG, which can faint it before it is caught.
void SetCelebiMoves(void)
{
    static const u16 sMoves[MAX_MON_MOVES] = { MOVE_RECOVER, MOVE_ANCIENT_POWER, MOVE_FUTURE_SIGHT, MOVE_HEAL_BELL };
    u8 i;

    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(&gEnemyParty[0], sMoves[i], i);
}

// KURT checks the GS BALL until the player has been out of Azalea Town (there is no clock for Crystal's day).
void TryFinishKurtsCheck(void)
{
    if (VarGet(VAR_CELEBI_SCENE) == 2 && gMapHeader.regionMapSectionId != MAPSEC_AZALEA_TOWN)
        VarSet(VAR_CELEBI_SCENE, 3);
}
