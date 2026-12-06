#include "global.h"
#include "gflib.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_message.h"
#include "cheats.h"
#include "event_data.h"
#include "event_object_lock.h"
#include "field_player_avatar.h"
#include "menu.h"
#include "money.h"
#include "new_menu_helpers.h"
#include "script.h"
#include "constants/songs.h"

#ifdef DEBUG_START

#define CHEATS_COUNT 4
#define VALUE_X 88

static const u16 sCheatFlags[CHEATS_COUNT] = {
    FLAG_CHEAT_ONE_HIT_KO,
    FLAG_CHEAT_NO_DAMAGE,
    FLAG_CHEAT_MONEY,
    FLAG_CHEAT_REPEL,
};

static const u8 sText_OneHitKo[] = _("1-HIT KO");
static const u8 sText_NoDamage[] = _("NO DAMAGE");
static const u8 sText_MaxMoney[] = _("MAX MONEY");
static const u8 sText_Repel[] = _("REPEL");

static const u8 *const sCheatNames[CHEATS_COUNT] = {
    sText_OneHitKo,
    sText_NoDamage,
    sText_MaxMoney,
    sText_Repel,
};

static const u8 sText_On[] = _("ON");
static const u8 sText_Off[] = _("OFF");

static const struct WindowTemplate sCheatsWindowTemplate = {
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 1,
    .width = 14,
    .height = CHEATS_COUNT * 2,
    .paletteNum = 15,
    .baseBlock = 0x038,
};

static void PrintCheatValue(u8 windowId, u8 i)
{
    FillWindowPixelRect(windowId, PIXEL_FILL(1), VALUE_X, i * 16 + 2, 24, 14);
    AddTextPrinterParameterized(windowId, FONT_NORMAL, FlagGet(sCheatFlags[i]) ? sText_On : sText_Off, VALUE_X, i * 16 + 2, TEXT_SKIP_DRAW, NULL);
}

static void Task_CheatsMenu(u8 taskId)
{
    u8 windowId = gTasks[taskId].data[0];
    s8 input = Menu_ProcessInput();

    if (input == MENU_B_PRESSED)
    {
        PlaySE(SE_SELECT);
        ClearStdWindowAndFrameToTransparent(windowId, TRUE);
        RemoveWindow(windowId);
        ClearPlayerHeldMovementAndUnfreezeObjectEvents();
        UnlockPlayerFieldControls();
        DestroyTask(taskId);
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

// Opened from the START menu, which leaves the player's controls locked; the
// menu unlocks them when B closes it.
void OpenCheatsMenu(void)
{
    u8 i;
    u8 windowId = AddWindow(&sCheatsWindowTemplate);

    DrawStdWindowFrame(windowId, FALSE);
    for (i = 0; i < CHEATS_COUNT; i++)
    {
        AddTextPrinterParameterized(windowId, FONT_NORMAL, sCheatNames[i], 8, i * 16 + 2, TEXT_SKIP_DRAW, NULL);
        PrintCheatValue(windowId, i);
    }
    Menu_InitCursor(windowId, FONT_NORMAL, 0, 2, 16, CHEATS_COUNT, 0);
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
