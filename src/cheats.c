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
#include "menu.h"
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
static const u8 sText_OakSummons[] = _("OAK'S SUMMONS");
static const u8 sText_Reclamation[] = _("RECLAMATION");
static const u8 sText_RadioTower[] = _("RADIO TOWER");
static const u8 sText_Route34[] = _("ROUTE 34");

static const u8 *const sCheatNames[] = {
    sText_OneHitKo,
    sText_NoDamage,
    sText_MaxMoney,
    sText_Repel,
    sText_Scenarios,
};

static const u8 *const sScenarioNames[] = {
    sText_OakSummons,
    sText_Route34,
    sText_RadioTower,
    sText_Reclamation,
};

static const enum DebugScenario sScenarios[] = {
    DEBUG_SCENARIO_SUMMONS,
    DEBUG_SCENARIO_ROUTE_34,
    DEBUG_SCENARIO_RADIO_TOWER,
    DEBUG_SCENARIO_RECLAMATION,
};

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

static void Task_ScenarioMenu(u8 taskId)
{
    s8 input = Menu_ProcessInput();

    if (input == MENU_B_PRESSED)
    {
        PlaySE(SE_SELECT);
        CloseCheatsWindow(taskId);
        OpenCheatsMenu();
    }
    else if (input >= 0)
    {
        DebugQueueScenario(sScenarios[input]);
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
        windowId = OpenMenuWindow(sScenarioNames, ARRAY_COUNT(sScenarioNames));
        CopyWindowToVram(windowId, COPYWIN_FULL);
        gTasks[CreateTask(Task_ScenarioMenu, 80)].data[0] = windowId;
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
