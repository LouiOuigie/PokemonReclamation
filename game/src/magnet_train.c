#include "global.h"
#include "gflib.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_fadetransition.h"
#include "field_player_avatar.h"
#include "help_system.h"
#include "overworld.h"
#include "scanline_effect.h"
#include "task.h"
#include "constants/event_objects.h"
#include "constants/maps.h"
#include "constants/songs.h"

// Pokémon Reclamation: the Magnet Train's ride between GOLDENROD and SAFFRON, Crystal's scene
// (engine/events/magnet_train.asm). The train comes in from the side it left, keeps pace with the
// screen while trees and fences run past and the player looks out of its window, then pulls ahead.
// SAFFRON is to the east: the train runs right on the way there, left on the way back.
// The pictures are drawn by tools/reclamation.py gen magnet_train_ride (tools/gen/magnettrain.py).

#define TRAIN_WIDTH   160
#define TRAIN_MIDDLE  ((DISPLAY_WIDTH - TRAIN_WIDTH) / 2)
#define TRAIN_TRAVEL  (TRAIN_MIDDLE + TRAIN_WIDTH)  // from off the screen to its middle, or out again
#define PLAYER_Y      77                            // head and shoulders in the window
#define SCENERY_SPEED 4

// In frames. The jingle (MUS_MAGNET_TRAIN) is 412 long; its last chord is at 330.
#define TIME_ARRIVED  140
#define TIME_LEAVES   290
#define TIME_FADE_OUT 372

enum { BG_CABIN = 1, BG_TRAIN, BG_SCENERY };

#define tTimer         data[0]
#define tEastbound     data[1]
#define tPlayerSprite  data[2]

static void CB2_SetUpScene(void);
static void CB2_Scene(void);
static void VBlankCB_Scene(void);
static void Task_Ride(u8 taskId);
static void Task_Arrive(u8 taskId);

static const u32 sTiles[] = INCBIN_U32("graphics/magnet_train/tiles.4bpp");
static const u16 sTreesPal[] = INCBIN_U16("graphics/magnet_train/trees.gbapal");
static const u16 sTrainPal[] = INCBIN_U16("graphics/magnet_train/train.gbapal");
static const u16 sSceneryTilemap[] = INCBIN_U16("graphics/magnet_train/scenery.bin");
static const u16 sTrainTilemap[] = INCBIN_U16("graphics/magnet_train/train.bin");
static const u16 sCabinTilemap[] = INCBIN_U16("graphics/magnet_train/cabin.bin");

// The player's sprite (priority 2) is in front of the cabin and behind the train.
static const struct BgTemplate sBgTemplates[] = {
    {.bg = BG_SCENERY, .charBaseIndex = 0, .mapBaseIndex = 25, .screenSize = 0, .priority = 3},
    {.bg = BG_TRAIN,   .charBaseIndex = 0, .mapBaseIndex = 26, .screenSize = 1, .priority = 1},
    {.bg = BG_CABIN,   .charBaseIndex = 0, .mapBaseIndex = 28, .screenSize = 1, .priority = 2},
};

// Special: the ride, then the other city's station. The screen is already dark.
void DoMagnetTrainScene(void)
{
    SetVBlankCallback(NULL);
    HelpSystem_Disable();
    SetMainCallback2(CB2_SetUpScene);
}

static void DrawTrain(struct Task *task)
{
    s32 x, t = task->tTimer;

    if (t < TIME_ARRIVED)       // slows down to the middle
        x = -(TRAIN_TRAVEL * (TIME_ARRIVED - t) * (TIME_ARRIVED - t) / (TIME_ARRIVED * TIME_ARRIVED));
    else if (t < TIME_LEAVES)
        x = 0;
    else                        // and speeds up out of sight
        x = min((t - TIME_LEAVES) * (t - TIME_LEAVES) / 16, TRAIN_TRAVEL);

    if (!task->tEastbound)
        x = -x;
    x += TRAIN_MIDDLE;
    ChangeBgX(BG_TRAIN, -x * 256, BG_COORD_SET);
    ChangeBgX(BG_CABIN, -x * 256, BG_COORD_SET);
    ChangeBgX(BG_SCENERY, SCENERY_SPEED * 256, task->tEastbound ? BG_COORD_ADD : BG_COORD_SUB);
    gSprites[task->tPlayerSprite].x = x + TRAIN_WIDTH / 2;
}

static void CB2_SetUpScene(void)
{
    u8 i, taskId;
    struct Task *task;

    switch (gMain.state)
    {
    case 0:
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        DmaClearLarge16(3, (void *)VRAM, VRAM_SIZE, 0x1000);
        DmaClear32(3, (void *)OAM, OAM_SIZE);
        DmaClear16(3, (void *)PLTT, PLTT_SIZE);
        SetGpuReg(REG_OFFSET_WININ, 0);
        SetGpuReg(REG_OFFSET_WINOUT, 0);
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        ResetPaletteFade();
        FreeAllSpritePalettes();
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sBgTemplates, NELEMS(sBgTemplates));
        for (i = 0; i < NELEMS(sBgTemplates); i++)      // the station's scroll is still set
        {
            ChangeBgX(sBgTemplates[i].bg, 0, BG_COORD_SET);
            ChangeBgY(sBgTemplates[i].bg, 0, BG_COORD_SET);
        }
        gMain.state++;
        break;
    case 1:
        LoadBgTiles(BG_SCENERY, sTiles, sizeof(sTiles), 0);
        LoadBgTilemap(BG_SCENERY, sSceneryTilemap, sizeof(sSceneryTilemap), 0);
        LoadBgTilemap(BG_TRAIN, sTrainTilemap, sizeof(sTrainTilemap), 0);
        LoadBgTilemap(BG_CABIN, sCabinTilemap, sizeof(sCabinTilemap), 0);
        LoadPalette(sTreesPal, BG_PLTT_ID(0), sizeof(sTreesPal));
        LoadPalette(sTrainPal, BG_PLTT_ID(1), sizeof(sTrainPal));
        gMain.state++;
        break;
    case 2:
        if (IsDma3ManagerBusyWithBgCopy())
            break;
        taskId = CreateTask(Task_Ride, 8);
        task = &gTasks[taskId];
        task->tEastbound = (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_GOLDENROD_CITY_MAGNET_TRAIN_STATION)
                         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_GOLDENROD_CITY_MAGNET_TRAIN_STATION));
        task->tPlayerSprite = CreateObjectGraphicsSprite(GetPlayerAvatarGraphicsIdByStateId(PLAYER_AVATAR_GFX_NORMAL),
                                                         SpriteCallbackDummy, 0, PLAYER_Y, 0);
        gSprites[task->tPlayerSprite].oam.priority = 2;
        DrawTrain(task);
        BlendPalettes(PALETTES_ALL, 16, RGB_BLACK);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP | DISPCNT_OBJ_ON);
        ShowBg(BG_SCENERY);
        ShowBg(BG_TRAIN);
        ShowBg(BG_CABIN);
        PlayNewMapMusic(MUS_MAGNET_TRAIN);
        SetVBlankCallback(VBlankCB_Scene);
        SetMainCallback2(CB2_Scene);
        gMain.state = 0;
        break;
    }
}

static void VBlankCB_Scene(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_Scene(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void Task_Ride(u8 taskId)
{
    struct Task *task = &gTasks[taskId];

    task->tTimer++;
    DrawTrain(task);
    if (task->tTimer == TIME_FADE_OUT)
    {
        Overworld_FadeOutMapMusic();
        BeginNormalPaletteFade(PALETTES_ALL, 1, 0, 16, RGB_BLACK);
        task->func = Task_Arrive;
    }
}

static void Task_Arrive(u8 taskId)
{
    struct Task *task = &gTasks[taskId];

    task->tTimer++;
    DrawTrain(task);
    if (gPaletteFade.active || !BGMusicStopped())
        return;

    // beside the train's door (11,5) in the other station; its map script walks the player off
    if (task->tEastbound)
        SetWarpDestination(MAP_GROUP(MAP_SAFFRON_CITY_MAGNET_TRAIN_STATION), MAP_NUM(MAP_SAFFRON_CITY_MAGNET_TRAIN_STATION), WARP_ID_NONE, 11, 6);
    else
        SetWarpDestination(MAP_GROUP(MAP_GOLDENROD_CITY_MAGNET_TRAIN_STATION), MAP_NUM(MAP_GOLDENROD_CITY_MAGNET_TRAIN_STATION), WARP_ID_NONE, 11, 6);
    PlaySE(SE_DING_DONG);
    gFieldCallback = FieldCB_DefaultWarpExit;
    WarpIntoMap();
    SetMainCallback2(CB2_LoadMap);
    ResetInitialPlayerAvatarState();
    HelpSystem_Enable();
    DestroyTask(taskId);
}
