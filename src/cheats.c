#include "global.h"
#include "gflib.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_message.h"
#include "cheats.h"
#include "event_data.h"
#include "event_object_lock.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "list_menu.h"
#include "menu.h"
#include "menu_indicators.h"
#include "new_game.h"
#include "money.h"
#include "new_menu_helpers.h"
#include "overworld.h"
#include "script.h"
#include "constants/songs.h"

#ifdef DEBUG_START

#define VALUE_X 88

static const u16 sCheatFlags[] = {
    FLAG_CHEAT_ONE_HIT_KO,
    FLAG_CHEAT_NO_DAMAGE,
    FLAG_CHEAT_MONEY,
    FLAG_CHEAT_REPEL,
};

static const u8 sText_OneHitKo[] = _("1-HIT KO");
static const u8 sText_NoDamage[] = _("NO DAMAGE");
static const u8 sText_MaxMoney[] = _("MAX MONEY");
static const u8 sText_Repel[] = _("REPEL");
static const u8 sText_Scenarios[] = _("SCENARIOS");
static const u8 *const sCheatNames[] = {
    sText_OneHitKo,
    sText_NoDamage,
    sText_MaxMoney,
    sText_Repel,
    sText_Scenarios,
};

// Every scenario, in story order (enum DebugScenario), as a scrolling list: SCENARIO_ROWS show at once.
#define SCENARIO_ROWS 7
#define SCENARIO_WIDTH 15   // tiles
#define TAG_SCENARIO_ARROWS 110

static const u8 sText_ScenarioSummons[] = _("OAK'S SUMMONS");
static const u8 sText_ScenarioSendoff[] = _("SEND-OFF");
static const u8 sText_ScenarioVioletCity[] = _("VIOLET CITY");
static const u8 sText_ScenarioAzaleaTown[] = _("AZALEA TOWN");
static const u8 sText_ScenarioIlexForest[] = _("ILEX FOREST");
static const u8 sText_ScenarioRoute34[] = _("ROUTE 34");
static const u8 sText_ScenarioRoute37[] = _("ROUTE 37");
static const u8 sText_ScenarioEcruteakGym[] = _("ECRUTEAK GYM");
static const u8 sText_ScenarioRoute38[] = _("ROUTE 38");
static const u8 sText_ScenarioMtMortar[] = _("MT.MORTAR");
static const u8 sText_ScenarioRoute40[] = _("ROUTE 40");
static const u8 sText_ScenarioDarkCave[] = _("DARK CAVE");
static const u8 sText_ScenarioOlivineGym[] = _("OLIVINE GYM");
static const u8 sText_ScenarioRoute42[] = _("ROUTE 42");
static const u8 sText_ScenarioMahogany[] = _("MAHOGANY TOWN");
static const u8 sText_ScenarioMahoganyGym[] = _("PRYCE'S GYM");
static const u8 sText_ScenarioRadioTower[] = _("RADIO TOWER");
static const u8 sText_ScenarioWhirlIslands[] = _("WHIRL ISLANDS");
static const u8 sText_ScenarioTinTower[] = _("TIN TOWER");
static const u8 sText_ScenarioIcePath[] = _("ICE PATH");
static const u8 sText_ScenarioBlackthorn[] = _("BLACKTHORN CITY");
static const u8 sText_ScenarioRoute45[] = _("ROUTE 45");
static const u8 sText_ScenarioRoute27[] = _("ROUTE 27");
static const u8 sText_ScenarioVictoryRoad[] = _("VICTORY RD");
static const u8 sText_ScenarioLeague[] = _("JOHTO LEAGUE");
static const u8 sText_ScenarioReclamation[] = _("RECLAMATION");
static const u8 sText_ScenarioMagnetTrain[] = _("MAGNET TRAIN");
static const u8 sText_ScenarioRainbowWing[] = _("RAINBOW WING");
static const u8 sText_ScenarioHoOh[] = _("HO-OH");
static const u8 sText_ScenarioCelebi[] = _("CELEBI");
static const u8 sText_ScenarioMastersLeague[] = _("MASTERS");
static const u8 sText_ScenarioMastersEliteFour[] = _("MASTERS ELITE4");
static const u8 sText_ScenarioMtSilver[] = _("MT. SILVER");
static const u8 sText_ScenarioOak[] = _("PROF. OAK");

static const struct ListMenuItem sScenarioItems[DEBUG_SCENARIO_COUNT - 1] = {
    {sText_ScenarioSummons, DEBUG_SCENARIO_SUMMONS},
    {sText_ScenarioSendoff, DEBUG_SCENARIO_SENDOFF},
    {sText_ScenarioVioletCity, DEBUG_SCENARIO_VIOLET_CITY},
    {sText_ScenarioAzaleaTown, DEBUG_SCENARIO_AZALEA_TOWN},
    {sText_ScenarioIlexForest, DEBUG_SCENARIO_ILEX_FOREST},
    {sText_ScenarioRoute34, DEBUG_SCENARIO_ROUTE_34},
    {sText_ScenarioRoute37, DEBUG_SCENARIO_ROUTE_37},
    {sText_ScenarioEcruteakGym, DEBUG_SCENARIO_ECRUTEAK_GYM},
    {sText_ScenarioRoute38, DEBUG_SCENARIO_ROUTE_38},
    {sText_ScenarioMtMortar, DEBUG_SCENARIO_MT_MORTAR},
    {sText_ScenarioRoute40, DEBUG_SCENARIO_ROUTE_40},
    {sText_ScenarioDarkCave, DEBUG_SCENARIO_DARK_CAVE},
    {sText_ScenarioOlivineGym, DEBUG_SCENARIO_OLIVINE_GYM},
    {sText_ScenarioRoute42, DEBUG_SCENARIO_ROUTE_42},
    {sText_ScenarioMahogany, DEBUG_SCENARIO_MAHOGANY},
    {sText_ScenarioMahoganyGym, DEBUG_SCENARIO_MAHOGANY_GYM},
    {sText_ScenarioRadioTower, DEBUG_SCENARIO_RADIO_TOWER},
    {sText_ScenarioWhirlIslands, DEBUG_SCENARIO_WHIRL_ISLANDS},
    {sText_ScenarioTinTower, DEBUG_SCENARIO_TIN_TOWER},
    {sText_ScenarioIcePath, DEBUG_SCENARIO_ICE_PATH},
    {sText_ScenarioBlackthorn, DEBUG_SCENARIO_BLACKTHORN},
    {sText_ScenarioRoute45, DEBUG_SCENARIO_ROUTE_45},
    {sText_ScenarioRoute27, DEBUG_SCENARIO_ROUTE_27},
    {sText_ScenarioVictoryRoad, DEBUG_SCENARIO_VICTORY_ROAD},
    {sText_ScenarioLeague, DEBUG_SCENARIO_LEAGUE},
    {sText_ScenarioReclamation, DEBUG_SCENARIO_RECLAMATION},
    {sText_ScenarioMagnetTrain, DEBUG_SCENARIO_MAGNET_TRAIN},
    {sText_ScenarioRainbowWing, DEBUG_SCENARIO_RAINBOW_WING},
    {sText_ScenarioHoOh, DEBUG_SCENARIO_HO_OH},
    {sText_ScenarioCelebi, DEBUG_SCENARIO_CELEBI},
    {sText_ScenarioMastersLeague, DEBUG_SCENARIO_MASTERS_LEAGUE},
    {sText_ScenarioMastersEliteFour, DEBUG_SCENARIO_MASTERS_ELITE_FOUR},
    {sText_ScenarioMtSilver, DEBUG_SCENARIO_MT_SILVER},
    {sText_ScenarioOak, DEBUG_SCENARIO_OAK},
};

static const struct ListMenuTemplate sScenarioListTemplate = {
    .items = sScenarioItems,
    .moveCursorFunc = ListMenuDefaultCursorMoveFunc,
    .itemPrintFunc = NULL,
    .totalItems = ARRAY_COUNT(sScenarioItems),
    .maxShowed = SCENARIO_ROWS,
    .windowId = 0,
    .header_X = 0,
    .item_X = 8,
    .cursor_X = 0,
    .upText_Y = 2,
    .cursorPal = 2,
    .fillValue = 1,
    .cursorShadowPal = 3,
    .lettersSpacing = 0,
    .itemVerticalPadding = 2,
    .scrollMultiple = LIST_NO_MULTIPLE_SCROLL,
    .fontId = FONT_NORMAL,
    .cursorKind = 0,
};

// The list's place, which the scroll arrows read. The menu always opens at the top.
static EWRAM_DATA u16 sScenarioScroll = 0;
static EWRAM_DATA u16 sScenarioRow = 0;

static void Task_ScenarioMenu(u8 taskId);
static void Task_ScenarioMenuOpened(u8 taskId);

static const u8 sText_On[] = _("ON");
static const u8 sText_Off[] = _("OFF");

static const struct WindowTemplate sCheatsWindowTemplate = {
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 1,
    .width = 14,
    .paletteNum = 15,
    .baseBlock = 0x038,
};

static void PrintCheatValue(u8 windowId, u8 i)
{
    FillWindowPixelRect(windowId, PIXEL_FILL(1), VALUE_X, i * 16 + 2, 24, 14);
    AddTextPrinterParameterized(windowId, FONT_NORMAL, FlagGet(sCheatFlags[i]) ? sText_On : sText_Off, VALUE_X, i * 16 + 2, TEXT_SKIP_DRAW, NULL);
}

static u8 OpenMenuWindow(const u8 *const *names, u8 count)
{
    struct WindowTemplate template = sCheatsWindowTemplate;
    u8 windowId;
    u8 i;

    template.height = count * 2;
    windowId = AddWindow(&template);
    DrawStdWindowFrame(windowId, FALSE);
    for (i = 0; i < count; i++)
        AddTextPrinterParameterized(windowId, FONT_NORMAL, names[i], 8, i * 16 + 2, TEXT_SKIP_DRAW, NULL);
    Menu_InitCursor(windowId, FONT_NORMAL, 0, 2, 16, count, 0);
    return windowId;
}

#define tWindowId data[0]
#define tListTaskId data[1]
#define tArrowsId data[2]

static void OpenScenarioMenu(void)
{
    struct WindowTemplate window = sCheatsWindowTemplate;
    struct ListMenuTemplate list = sScenarioListTemplate;
    u8 taskId;

    window.width = SCENARIO_WIDTH;
    window.height = SCENARIO_ROWS * 2;
    sScenarioScroll = sScenarioRow = 0;
    list.windowId = AddWindow(&window);
    DrawStdWindowFrame(list.windowId, FALSE);
    taskId = CreateTask(Task_ScenarioMenuOpened, 80);
    gTasks[taskId].tWindowId = list.windowId;
    gTasks[taskId].tListTaskId = ListMenuInit(&list, sScenarioScroll, sScenarioRow);
    // arrows above and below the window while there is more of the list that way
    gTasks[taskId].tArrowsId = AddScrollIndicatorArrowPairParameterized(SCROLL_ARROW_UP, (window.tilemapLeft + SCENARIO_WIDTH / 2) * 8,
        window.tilemapTop * 8 - 4, (window.tilemapTop + window.height) * 8 + 4,
        ARRAY_COUNT(sScenarioItems) - SCENARIO_ROWS, TAG_SCENARIO_ARROWS, TAG_SCENARIO_ARROWS, &sScenarioScroll);
    CopyWindowToVram(list.windowId, COPYWIN_FULL);
}

static void CloseScenarioList(u8 taskId)
{
    RemoveScrollIndicatorArrowPair(gTasks[taskId].tArrowsId);
    DestroyListMenuTask(gTasks[taskId].tListTaskId, &sScenarioScroll, &sScenarioRow);
}

static void CloseCheatsWindow(u8 taskId)
{
    u8 windowId = gTasks[taskId].data[0];

    ClearStdWindowAndFrameToTransparent(windowId, TRUE);
    RemoveWindow(windowId);
    DestroyTask(taskId);
}

static void Task_StartScenario(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CloseCheatsWindow(taskId);
        CleanupOverworldWindowsAndTilemaps();
        SetMainCallback1(NULL);
        SetMainCallback2(CB2_NewGame);
    }
}

// The new task runs in the frame that created it, when the A press that opened the menu is still
// new: reading input then would pick the first scenario at once.
static void Task_ScenarioMenuOpened(u8 taskId)
{
    gTasks[taskId].func = Task_ScenarioMenu;
}

static void Task_ScenarioMenu(u8 taskId)
{
    s32 input = ListMenu_ProcessInput(gTasks[taskId].tListTaskId);

    ListMenuGetScrollAndRow(gTasks[taskId].tListTaskId, &sScenarioScroll, &sScenarioRow);
    if (input == LIST_CANCEL)
    {
        PlaySE(SE_SELECT);
        CloseScenarioList(taskId);
        CloseCheatsWindow(taskId);
        OpenCheatsMenu();
    }
    else if (input != LIST_NOTHING_CHOSEN)
    {
        PlaySE(SE_SELECT);
        CloseScenarioList(taskId);
        DebugQueueScenario(input);
        FadeScreen(FADE_TO_BLACK, 0);
        gTasks[taskId].func = Task_StartScenario;
    }
}

static void Task_CheatsMenu(u8 taskId)
{
    u8 windowId = gTasks[taskId].data[0];
    s8 input = Menu_ProcessInput();

    if (input == MENU_B_PRESSED)
    {
        PlaySE(SE_SELECT);
        CloseCheatsWindow(taskId);
        ClearPlayerHeldMovementAndUnfreezeObjectEvents();
        UnlockPlayerFieldControls();
    }
    else if (input == ARRAY_COUNT(sCheatFlags))
    {
        CloseCheatsWindow(taskId);
        OpenScenarioMenu();
    }
    else if (input >= 0)
    {
        u16 flag = sCheatFlags[input];
        if (FlagGet(flag))
            FlagClear(flag);
        else
            FlagSet(flag);
        if (flag == FLAG_CHEAT_MONEY && FlagGet(flag))
            SetMoney(&gSaveBlock1Ptr->money, 999999); // MAX_MONEY in money.c
        PrintCheatValue(windowId, input);
        CopyWindowToVram(windowId, COPYWIN_GFX);
    }
}

// Opened from the START menu, which leaves the player's controls locked;
// closing both menus returns control to the player.
void OpenCheatsMenu(void)
{
    u8 i;
    u8 windowId = OpenMenuWindow(sCheatNames, ARRAY_COUNT(sCheatNames));

    for (i = 0; i < ARRAY_COUNT(sCheatFlags); i++)
        PrintCheatValue(windowId, i);
    CopyWindowToVram(windowId, COPYWIN_FULL);
    gTasks[CreateTask(Task_CheatsMenu, 80)].data[0] = windowId;
}

// Called by the battle script commands that change HP, before the HP bar moves
// and before the HP changes, so the bar and the HP agree. Healing is untouched.
void CheatAdjustDamage(u8 battler)
{
    if (gBattleMoveDamage <= 0)
        return;
    if (GetBattlerSide(battler) == B_SIDE_PLAYER)
    {
        if (FlagGet(FLAG_CHEAT_NO_DAMAGE))
            gBattleMoveDamage = 0;
    }
    else if (FlagGet(FLAG_CHEAT_ONE_HIT_KO) && GetBattlerSide(gBattlerAttacker) == B_SIDE_PLAYER)
    {
        gBattleMoveDamage = gBattleMons[battler].hp;
    }
}

static const u8 sText_OneHitKoOn[] = _("1-HIT KO: ON");
static const u8 sText_OneHitKoOff[] = _("1-HIT KO: OFF");

// L or R while the player picks FIGHT, BAG, POKeMON or RUN flips 1-HIT KO and says which way in
// the prompt box. Returns TRUE if it took the press. (In the L=A button mode, L does this rather
// than act as A here; the help system gives up L and R in battle, see help_system_util.c.)
bool8 CheatToggleOneHitKoInBattle(void)
{
    if (!JOY_NEW(L_BUTTON | R_BUTTON))
        return FALSE;
    if (FlagGet(FLAG_CHEAT_ONE_HIT_KO))
    {
        FlagClear(FLAG_CHEAT_ONE_HIT_KO);
        PlaySE(SE_FAILURE);
        BattlePutTextOnWindow(sText_OneHitKoOff, B_WIN_ACTION_PROMPT);
    }
    else
    {
        FlagSet(FLAG_CHEAT_ONE_HIT_KO);
        PlaySE(SE_SUCCESS);
        BattlePutTextOnWindow(sText_OneHitKoOn, B_WIN_ACTION_PROMPT);
    }
    return TRUE;
}

#endif // DEBUG_START
