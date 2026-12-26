#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "script.h"
#include "sound.h"
#include "task.h"
#include "trig.h"
#include "constants/castaway.h"
#include "constants/event_objects.h"
#include "constants/songs.h"

// After the Theft: the player drifts to NEW BARK TOWN's shore and wakes up in GOLD's bed. The player
// stands where they will land all along; adrift, only the sprite is drawn further east.

#define ADRIFT_START 88 // pixels east of the landing place
#define SHORE_EDGE   16 // the last wave takes the player from here

static struct Sprite *PlayerSprite(void)
{
    return &gSprites[gPlayerAvatar.spriteId];
}

// Special. VAR_0x8004: how the player lies (CASTAWAY_*).
void SetPlayerCastaway(void)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    if (gSpecialVar_0x8004 == CASTAWAY_UP)
    {
        ObjectEventSetGraphicsId(player, GetPlayerAvatarGraphicsIdByStateId(PLAYER_AVATAR_GFX_NORMAL));
        ObjectEventTurn(player, DIR_SOUTH);
        player->fixedPriority = FALSE;
        return;
    }
    ObjectEventSetGraphicsId(player, gPlayerAvatar.gender == MALE ? OBJ_EVENT_GFX_RED_CASTAWAY : OBJ_EVENT_GFX_GREEN_CASTAWAY);
    StartSpriteAnim(PlayerSprite(), gSpecialVar_0x8004);
    if (gSpecialVar_0x8004 == CASTAWAY_ADRIFT)
        PlayerSprite()->x2 = ADRIFT_START;
    if (gSpecialVar_0x8004 == CASTAWAY_ASLEEP) // the bed is drawn over whoever stands on it
    {
        player->fixedPriority = TRUE;
        PlayerSprite()->oam.priority = 1;
    }
}

#define tTimer data[0]

static void Task_DriftAshore(u8 taskId)
{
    struct Sprite *sprite = PlayerSprite();
    s16 timer = gTasks[taskId].tTimer++;

    if (sprite->x2 > SHORE_EDGE)
    {
        if (timer % 3 == 0)
            sprite->x2--;
        sprite->y2 = gSineTable[(timer * 4) & 0xFF] >> 7;
        if (sprite->x2 == SHORE_EDGE)
        {
            PlaySE(SE_M_SURF);
            StartSpriteAnim(sprite, CASTAWAY_ASHORE);
            sprite->y2 = 0;
        }
    }
    else if (sprite->x2 != 0)
    {
        sprite->x2--;
    }
    else
    {
        DestroyTask(taskId);
        ScriptContext_Enable();
    }
}

// Special, with waitstate: from ADRIFT_START to the shore.
void DriftAshore(void)
{
    CreateTask(Task_DriftAshore, 80);
}
