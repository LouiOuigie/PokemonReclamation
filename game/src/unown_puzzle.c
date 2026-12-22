// Ruins of Alph sliding-panel puzzle, after Crystal's
// engine/games/unown_puzzle.asm.
//
// A 6x6 board of 24x24 squares. The picture is the centre 4x4; its 16 pieces
// start shuffled over the 16 outer-ring squares that are not the hint plate
// (the bottom-middle 4 squares, Crystal's START/CANCEL box). The player moves
// a cursor, picks pieces up and drops them into empty squares; when every
// piece sits in its own centre square the puzzle is solved.
//
// Rendering: BG1 holds the wall, frame, empty squares and the placed pieces
// (each piece is 3x3 tiles copied straight from the 96x96 picture); BG0 holds
// the hint text. The cursor and the held piece are 32x32 sprites.
//
// The board logic (the "Puzzle_" functions) uses no GBA hardware so that
// tools/tests/test_unown_puzzle.c can compile it on the host with
// UNOWN_PUZZLE_LOGIC_ONLY defined.

#ifndef UNOWN_PUZZLE_LOGIC_ONLY
#include "global.h"
#include "gflib.h"
#include "event_data.h"
#include "field_weather.h"
#include "menu.h"
#include "overworld.h"
#include "quest_log.h"
#include "random.h"
#include "scanline_effect.h"
#include "script.h"
#include "task.h"
#include "unown_puzzle.h"
#include "constants/songs.h"
#endif
#include "constants/unown_puzzle.h"

// ---------------------------------------------------------------------------
// Board logic
// ---------------------------------------------------------------------------

#define PUZZLE_SIDE     6
#define PUZZLE_SQUARES  (PUZZLE_SIDE * PUZZLE_SIDE)
#define PUZZLE_PIECES   16
#define NO_PIECE        0   // pieces are numbered 1..16, reading order

#define SQUARE(row, col) ((row) * PUZZLE_SIDE + (col))

enum {
    PUZZLE_DIR_UP,
    PUZZLE_DIR_DOWN,
    PUZZLE_DIR_LEFT,
    PUZZLE_DIR_RIGHT,
};

enum {
    PUZZLE_A_INVALID,
    PUZZLE_A_PICKED_UP,
    PUZZLE_A_PLACED,
};

// Crystal's .PuzzlePieceInitialPositions: the ring squares minus the
// bottom-middle four. Crystal draws Random() & 15 into this table until it
// hits an unused entry, so each piece lands on one of these 16 squares in a
// random order; Puzzle_InitBoard does the same from a given permutation.
static const u8 sPuzzleStartSquares[PUZZLE_PIECES] = {
    SQUARE(0, 0), SQUARE(0, 1), SQUARE(0, 2), SQUARE(0, 3), SQUARE(0, 4), SQUARE(0, 5),
    SQUARE(1, 0),                                                         SQUARE(1, 5),
    SQUARE(2, 0),                                                         SQUARE(2, 5),
    SQUARE(3, 0),                                                         SQUARE(3, 5),
    SQUARE(4, 0),                                                         SQUARE(4, 5),
    SQUARE(5, 0),                                                         SQUARE(5, 5),
};

// The bottom-middle squares hold the hint plate; nothing can go there.
static bool8 Puzzle_IsPlateSquare(u8 square)
{
    return square > SQUARE(5, 0) && square < SQUARE(5, 5);
}

static bool8 Puzzle_IsCentreSquare(u8 square)
{
    u8 row = square / PUZZLE_SIDE;
    u8 col = square % PUZZLE_SIDE;
    return row >= 1 && row <= 4 && col >= 1 && col <= 4;
}

// The piece that belongs on this square when solved, or NO_PIECE.
static u8 Puzzle_SolvedPieceAt(u8 square)
{
    if (!Puzzle_IsCentreSquare(square))
        return NO_PIECE;
    return (square / PUZZLE_SIDE - 1) * 4 + (square % PUZZLE_SIDE - 1) + 1;
}

// order[i] (a permutation of 0..15) is the start square index for piece i+1.
static void Puzzle_InitBoard(u8 *board, const u8 *order)
{
    u32 i;

    for (i = 0; i < PUZZLE_SQUARES; i++)
        board[i] = NO_PIECE;
    for (i = 0; i < PUZZLE_PIECES; i++)
        board[sPuzzleStartSquares[order[i]]] = i + 1;
}

static bool8 Puzzle_IsSolved(const u8 *board)
{
    u32 i;

    for (i = 0; i < PUZZLE_SQUARES; i++)
    {
        if (board[i] != Puzzle_SolvedPieceAt(i))
            return FALSE;
    }
    return TRUE;
}

// Crystal's cursor rules: no wrapping, the plate squares are skipped, and
// left/right along the bottom row jumps across the plate.
static u8 Puzzle_MoveCursor(u8 square, u8 dir)
{
    u8 row = square / PUZZLE_SIDE;
    u8 col = square % PUZZLE_SIDE;

    switch (dir)
    {
    case PUZZLE_DIR_UP:
        if (row > 0)
            return square - PUZZLE_SIDE;
        break;
    case PUZZLE_DIR_DOWN:
        if (row < PUZZLE_SIDE - 1 && !Puzzle_IsPlateSquare(square + PUZZLE_SIDE))
            return square + PUZZLE_SIDE;
        break;
    case PUZZLE_DIR_LEFT:
        if (square == SQUARE(5, 5))
            return SQUARE(5, 0);
        if (col > 0)
            return square - 1;
        break;
    case PUZZLE_DIR_RIGHT:
        if (square == SQUARE(5, 0))
            return SQUARE(5, 5);
        if (col < PUZZLE_SIDE - 1)
            return square + 1;
        break;
    }
    return square;
}

// A: pick up the piece under the cursor, or drop the held one into an empty
// square. *held is NO_PIECE when the hand is empty.
static u8 Puzzle_PressA(u8 *board, u8 square, u8 *held)
{
    if (Puzzle_IsPlateSquare(square))
        return PUZZLE_A_INVALID;
    if (*held == NO_PIECE)
    {
        if (board[square] == NO_PIECE)
            return PUZZLE_A_INVALID;
        *held = board[square];
        board[square] = NO_PIECE;
        return PUZZLE_A_PICKED_UP;
    }
    if (board[square] != NO_PIECE)
        return PUZZLE_A_INVALID;
    board[square] = *held;
    *held = NO_PIECE;
    return PUZZLE_A_PLACED;
}

#ifndef UNOWN_PUZZLE_LOGIC_ONLY

// ---------------------------------------------------------------------------
// Screen
// ---------------------------------------------------------------------------

enum {
    BG_TEXT,
    BG_BOARD,
};

enum {
    WIN_HINT,
};

// BG_BOARD tiles. Keep in step with `tools/reclamation.py gen unown_puzzle_ui`.
#define UI_TILE_BLANK   0
#define UI_TILE_WALL    1   // 2x2 repeat
#define UI_TILE_FRAME   5   // TL, T, TR, L, R, BL, B, BR
#define UI_TILE_RING    13  // 3x3
#define UI_TILE_VOID    22  // 3x3
#define UI_TILE_PLATE   31  // TL, T, TR, L, M, R, BL, B, BR
#define PICTURE_TILE_BASE 64

#define PICTURE_TILES_WIDE 12
#define PICTURE_NUM_TILES  (PICTURE_TILES_WIDE * PICTURE_TILES_WIDE)

#define PAL_UI      0
#define PAL_PICTURE 1

// The board's top-left corner, in tiles; it is 18x18 tiles, framed by one
// more tile on each side.
#define BOARD_TILE_X 6
#define BOARD_TILE_Y 1

#define TAG_CURSOR 0x5550
#define TAG_PIECE  0x5551

#define SOLVED_PAUSE_FRAMES 60

enum {
    STATE_FADE_IN,
    STATE_INPUT,
    STATE_SOLVED_SOUND,
    STATE_SOLVED_PAUSE,
    STATE_FADE_OUT,
};

struct UnownPuzzleScreen
{
    u16 tilemap[32 * 32];
    u8 heldTiles[16 * TILE_SIZE_4BPP];  // 4x4-tile sprite sheet for the held piece
    u8 board[PUZZLE_SQUARES];
    u8 puzzleId;
    u8 cursor;
    u8 held;
    u8 state;
    u8 cursorSpriteId;
    u8 heldSpriteId;
    u8 blinkTimer;
    u8 timer;
    bool8 solved;
};

static EWRAM_DATA struct UnownPuzzleScreen *sPuzzle = NULL;

static void Task_OpenUnownPuzzle(u8 taskId);
static void CB2_InitUnownPuzzle(void);
static void CB2_UnownPuzzle(void);
static void VBlankCB_UnownPuzzle(void);
static void Task_UnownPuzzle(u8 taskId);

static const u32 sUiTiles[] = INCBIN_U32("graphics/unown_puzzle/ui.4bpp");
static const u16 sUiPal[] = INCBIN_U16("graphics/unown_puzzle/ui.gbapal");
static const u32 sCursorGfx[] = INCBIN_U32("graphics/unown_puzzle/cursor.4bpp");

static const u32 sKabutoTiles[] = INCBIN_U32("graphics/unown_puzzle/kabuto.4bpp");
static const u16 sKabutoPal[] = INCBIN_U16("graphics/unown_puzzle/kabuto.gbapal");
static const u32 sOmanyteTiles[] = INCBIN_U32("graphics/unown_puzzle/omanyte.4bpp");
static const u16 sOmanytePal[] = INCBIN_U16("graphics/unown_puzzle/omanyte.gbapal");
static const u32 sAerodactylTiles[] = INCBIN_U32("graphics/unown_puzzle/aerodactyl.4bpp");
static const u16 sAerodactylPal[] = INCBIN_U16("graphics/unown_puzzle/aerodactyl.gbapal");
static const u32 sHoOhTiles[] = INCBIN_U32("graphics/unown_puzzle/ho_oh.4bpp");
static const u16 sHoOhPal[] = INCBIN_U16("graphics/unown_puzzle/ho_oh.gbapal");

static const struct {
    const u32 *tiles;
    const u16 *pal;
} sPictures[NUM_UNOWN_PUZZLES] = {
    [UNOWN_PUZZLE_KABUTO]     = {sKabutoTiles, sKabutoPal},
    [UNOWN_PUZZLE_OMANYTE]    = {sOmanyteTiles, sOmanytePal},
    [UNOWN_PUZZLE_AERODACTYL] = {sAerodactylTiles, sAerodactylPal},
    [UNOWN_PUZZLE_HO_OH]      = {sHoOhTiles, sHoOhPal},
};

static const u8 sText_Hint[] = _("{A_BUTTON}MOVE  {B_BUTTON}QUIT");
static const u8 sHintColors[3] = {0, 2, 3};

static const struct BgTemplate sBgTemplates[] = {
    {
        .bg = BG_TEXT,
        .charBaseIndex = 0,
        .mapBaseIndex = 31,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 0,
        .baseTile = 0,
    }, {
        .bg = BG_BOARD,
        .charBaseIndex = 2,
        .mapBaseIndex = 30,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 1,
        .baseTile = 0,
    },
};

// Over the plate: the bottom-middle 4 squares (12x3 tiles).
static const struct WindowTemplate sWindowTemplates[] = {
    [WIN_HINT] = {
        .bg = BG_TEXT,
        .tilemapLeft = BOARD_TILE_X + 3,
        .tilemapTop = BOARD_TILE_Y + 15,
        .width = 12,
        .height = 3,
        .paletteNum = PAL_UI,
        .baseBlock = 1,
    },
    DUMMY_WIN_TEMPLATE
};

static const struct OamData sOam_32x32 = {
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 0,
};

static const struct SpriteTemplate sCursorSpriteTemplate = {
    .tileTag = TAG_CURSOR,
    .paletteTag = TAG_CURSOR,
    .oam = &sOam_32x32,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static const struct SpriteTemplate sPieceSpriteTemplate = {
    .tileTag = TAG_PIECE,
    .paletteTag = TAG_PIECE,
    .oam = &sOam_32x32,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

// ---------------------------------------------------------------------------
// Entry and exit
// ---------------------------------------------------------------------------

void UnownPuzzle(void)
{
    gSpecialVar_Result = FALSE;
    QuestLog_CutRecording();
    LockPlayerFieldControls();
    FadeScreen(FADE_TO_BLACK, 0);
    CreateTask(Task_OpenUnownPuzzle, 10);
}

static void Task_OpenUnownPuzzle(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        DestroyTask(taskId);
        SetMainCallback2(CB2_InitUnownPuzzle);
        gMain.state = 0;
    }
}

static void ExitUnownPuzzle(void)
{
    gSpecialVar_Result = sPuzzle->solved;
    SetVBlankCallback(NULL);
    FreeAllWindowBuffers();
    UnsetBgTilemapBuffer(BG_BOARD);
    FREE_AND_SET_NULL(sPuzzle);
    SetMainCallback2(CB2_ReturnToFieldContinueScript);
}

// ---------------------------------------------------------------------------
// Drawing
// ---------------------------------------------------------------------------

static void PutTile(u8 x, u8 y, u16 tile, u8 pal)
{
    sPuzzle->tilemap[y * 32 + x] = tile | (pal << 12);
}

static u16 PieceTile(u8 piece, u8 tx, u8 ty)
{
    u8 idx = piece - 1;
    return ((idx / 4) * 3 + ty) * PICTURE_TILES_WIDE + (idx % 4) * 3 + tx;
}

static void DrawSquare(u8 square)
{
    u8 x = BOARD_TILE_X + (square % PUZZLE_SIDE) * 3;
    u8 y = BOARD_TILE_Y + (square / PUZZLE_SIDE) * 3;
    u8 piece = sPuzzle->board[square];
    u8 tx, ty;

    for (ty = 0; ty < 3; ty++)
    {
        for (tx = 0; tx < 3; tx++)
        {
            if (piece != NO_PIECE)
                PutTile(x + tx, y + ty, PICTURE_TILE_BASE + PieceTile(piece, tx, ty), PAL_PICTURE);
            else if (Puzzle_IsCentreSquare(square))
                PutTile(x + tx, y + ty, UI_TILE_VOID + ty * 3 + tx, PAL_UI);
            else
                PutTile(x + tx, y + ty, UI_TILE_RING + ty * 3 + tx, PAL_UI);
        }
    }
}

static void DrawBoard(void)
{
    u8 x, y, i;

    for (y = 0; y < 20; y++)
        for (x = 0; x < 30; x++)
            PutTile(x, y, UI_TILE_WALL + (y & 1) * 2 + (x & 1), PAL_UI);

    for (x = BOARD_TILE_X; x < BOARD_TILE_X + 18; x++)
    {
        PutTile(x, BOARD_TILE_Y - 1, UI_TILE_FRAME + 1, PAL_UI);
        PutTile(x, BOARD_TILE_Y + 18, UI_TILE_FRAME + 6, PAL_UI);
    }
    for (y = BOARD_TILE_Y; y < BOARD_TILE_Y + 18; y++)
    {
        PutTile(BOARD_TILE_X - 1, y, UI_TILE_FRAME + 3, PAL_UI);
        PutTile(BOARD_TILE_X + 18, y, UI_TILE_FRAME + 4, PAL_UI);
    }
    PutTile(BOARD_TILE_X - 1, BOARD_TILE_Y - 1, UI_TILE_FRAME + 0, PAL_UI);
    PutTile(BOARD_TILE_X + 18, BOARD_TILE_Y - 1, UI_TILE_FRAME + 2, PAL_UI);
    PutTile(BOARD_TILE_X - 1, BOARD_TILE_Y + 18, UI_TILE_FRAME + 5, PAL_UI);
    PutTile(BOARD_TILE_X + 18, BOARD_TILE_Y + 18, UI_TILE_FRAME + 7, PAL_UI);

    for (i = 0; i < PUZZLE_SQUARES; i++)
    {
        if (!Puzzle_IsPlateSquare(i))
            DrawSquare(i);
    }

    // Plate over the bottom-middle 4 squares
    for (y = 0; y < 3; y++)
    {
        for (x = 0; x < 12; x++)
        {
            u8 col = (x == 0) ? 0 : (x == 11 ? 2 : 1);
            PutTile(BOARD_TILE_X + 3 + x, BOARD_TILE_Y + 15 + y, UI_TILE_PLATE + y * 3 + col, PAL_UI);
        }
    }
}

static void PrintHint(void)
{
    s32 width = GetStringWidth(FONT_SMALL, sText_Hint, 0);
    u8 x = (width < 12 * 8) ? (12 * 8 - width) / 2 : 0;

    FillWindowPixelBuffer(WIN_HINT, PIXEL_FILL(0));
    AddTextPrinterParameterized3(WIN_HINT, FONT_SMALL, x, 5, sHintColors, TEXT_SKIP_DRAW, sText_Hint);
    PutWindowTilemap(WIN_HINT);
    CopyWindowToVram(WIN_HINT, COPYWIN_FULL);
}

static void UpdateSprites(void)
{
    s16 left = BOARD_TILE_X * 8 + (sPuzzle->cursor % PUZZLE_SIDE) * 24;
    s16 top = BOARD_TILE_Y * 8 + (sPuzzle->cursor / PUZZLE_SIDE) * 24;
    struct Sprite *cursor = &gSprites[sPuzzle->cursorSpriteId];
    struct Sprite *held = &gSprites[sPuzzle->heldSpriteId];

    // 32x32 sprites are positioned by their centre. The cursor brackets
    // surround the square; the held piece is drawn lifted 3px up-left.
    cursor->x = left + 12;
    cursor->y = top + 12;
    held->x = left - 3 + 16;
    held->y = top - 3 + 16;
    held->invisible = (sPuzzle->held == NO_PIECE);
    // Like Crystal, the empty-handed cursor blinks.
    cursor->invisible = (sPuzzle->held == NO_PIECE && (sPuzzle->blinkTimer & 0x10));
}

static void LoadHeldPieceTiles(void)
{
    const u8 *src = (const u8 *)sPictures[sPuzzle->puzzleId].tiles;
    u8 tx, ty;

    for (ty = 0; ty < 3; ty++)
        for (tx = 0; tx < 3; tx++)
            CpuCopy16(src + PieceTile(sPuzzle->held, tx, ty) * TILE_SIZE_4BPP,
                      &sPuzzle->heldTiles[(ty * 4 + tx) * TILE_SIZE_4BPP], TILE_SIZE_4BPP);
    CpuCopy16(sPuzzle->heldTiles, (u8 *)OBJ_VRAM0 + GetSpriteTileStartByTag(TAG_PIECE) * TILE_SIZE_4BPP, sizeof(sPuzzle->heldTiles));
}

static void ShuffleBoard(void)
{
    u8 order[PUZZLE_PIECES];
    u8 i, j, tmp;

    for (i = 0; i < PUZZLE_PIECES; i++)
        order[i] = i;
    for (i = PUZZLE_PIECES - 1; i > 0; i--)
    {
        j = Random() % (i + 1);
        tmp = order[i];
        order[i] = order[j];
        order[j] = tmp;
    }
    Puzzle_InitBoard(sPuzzle->board, order);
}

// ---------------------------------------------------------------------------
// Setup
// ---------------------------------------------------------------------------

static void CB2_InitUnownPuzzle(void)
{
    switch (gMain.state)
    {
    case 0:
        SetVBlankCallback(NULL);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        DmaClearLarge16(3, (void *)VRAM, VRAM_SIZE, 0x1000);
        DmaClear32(3, (void *)OAM, OAM_SIZE);
        DmaClear16(3, (void *)PLTT, PLTT_SIZE);
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        ResetPaletteFade();
        FreeAllSpritePalettes();
        sPuzzle = AllocZeroed(sizeof(*sPuzzle));
        sPuzzle->puzzleId = gSpecialVar_0x8004 < NUM_UNOWN_PUZZLES ? gSpecialVar_0x8004 : UNOWN_PUZZLE_KABUTO;
        gMain.state++;
        break;
    case 1:
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
        ChangeBgX(BG_TEXT, 0, BG_COORD_SET);
        ChangeBgY(BG_TEXT, 0, BG_COORD_SET);
        ChangeBgX(BG_BOARD, 0, BG_COORD_SET);
        ChangeBgY(BG_BOARD, 0, BG_COORD_SET);
        SetBgTilemapBuffer(BG_BOARD, sPuzzle->tilemap);
        InitWindows(sWindowTemplates);
        DeactivateAllTextPrinters();
        gMain.state++;
        break;
    case 2:
    {
        struct SpriteSheet sheet;
        struct SpritePalette pal;
        const u16 *picPal = sPictures[sPuzzle->puzzleId].pal;

        LoadBgTiles(BG_BOARD, sUiTiles, sizeof(sUiTiles), 0);
        LoadBgTiles(BG_BOARD, sPictures[sPuzzle->puzzleId].tiles, PICTURE_NUM_TILES * TILE_SIZE_4BPP, PICTURE_TILE_BASE);
        LoadPalette(sUiPal, BG_PLTT_ID(PAL_UI), PLTT_SIZE_4BPP);
        LoadPalette(picPal, BG_PLTT_ID(PAL_PICTURE), PLTT_SIZE_4BPP);

        sheet.data = sCursorGfx;
        sheet.size = 16 * TILE_SIZE_4BPP;
        sheet.tag = TAG_CURSOR;
        LoadSpriteSheet(&sheet);
        sheet.data = sPuzzle->heldTiles;
        sheet.tag = TAG_PIECE;
        LoadSpriteSheet(&sheet);

        pal.data = sUiPal;
        pal.tag = TAG_CURSOR;
        LoadSpritePalette(&pal);
        pal.data = picPal;
        pal.tag = TAG_PIECE;
        LoadSpritePalette(&pal);
        gMain.state++;
        break;
    }
    case 3:
        ShuffleBoard();
        DrawBoard();
        PrintHint();
        CopyBgTilemapBufferToVram(BG_BOARD);
        CopyBgTilemapBufferToVram(BG_TEXT);
        sPuzzle->cursorSpriteId = CreateSprite(&sCursorSpriteTemplate, 0, 0, 0);
        sPuzzle->heldSpriteId = CreateSprite(&sPieceSpriteTemplate, 0, 0, 1);
        sPuzzle->cursor = SQUARE(0, 0);
        sPuzzle->held = NO_PIECE;
        UpdateSprites();
        gMain.state++;
        break;
    case 4:
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
        ShowBg(BG_TEXT);
        ShowBg(BG_BOARD);
        SetVBlankCallback(VBlankCB_UnownPuzzle);
        sPuzzle->state = STATE_FADE_IN;
        CreateTask(Task_UnownPuzzle, 0);
        SetMainCallback2(CB2_UnownPuzzle);
        break;
    }
}

static void CB2_UnownPuzzle(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void VBlankCB_UnownPuzzle(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

// ---------------------------------------------------------------------------
// Input
// ---------------------------------------------------------------------------

static void HandleInput(void)
{
    u8 dir;

    sPuzzle->blinkTimer++;

    if (JOY_NEW(B_BUTTON | START_BUTTON))
    {
        PlaySE(SE_SELECT);
        sPuzzle->solved = FALSE;
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
        sPuzzle->state = STATE_FADE_OUT;
        return;
    }

    if (JOY_NEW(A_BUTTON))
    {
        switch (Puzzle_PressA(sPuzzle->board, sPuzzle->cursor, &sPuzzle->held))
        {
        case PUZZLE_A_INVALID:
            PlaySE(SE_FAILURE);
            break;
        case PUZZLE_A_PICKED_UP:
            PlaySE(SE_CLICK);
            LoadHeldPieceTiles();
            DrawSquare(sPuzzle->cursor);
            CopyBgTilemapBufferToVram(BG_BOARD);
            break;
        case PUZZLE_A_PLACED:
            PlaySE(SE_BALL_TRAY_BALL);
            DrawSquare(sPuzzle->cursor);
            CopyBgTilemapBufferToVram(BG_BOARD);
            if (Puzzle_IsSolved(sPuzzle->board))
            {
                sPuzzle->solved = TRUE;
                sPuzzle->state = STATE_SOLVED_SOUND;
            }
            break;
        }
        sPuzzle->blinkTimer = 0;
        UpdateSprites();
        return;
    }

    if (JOY_REPT(DPAD_UP))
        dir = PUZZLE_DIR_UP;
    else if (JOY_REPT(DPAD_DOWN))
        dir = PUZZLE_DIR_DOWN;
    else if (JOY_REPT(DPAD_LEFT))
        dir = PUZZLE_DIR_LEFT;
    else if (JOY_REPT(DPAD_RIGHT))
        dir = PUZZLE_DIR_RIGHT;
    else
    {
        UpdateSprites();
        return;
    }

    {
        u8 next = Puzzle_MoveCursor(sPuzzle->cursor, dir);
        if (next != sPuzzle->cursor)
        {
            sPuzzle->cursor = next;
            sPuzzle->blinkTimer = 0;
            PlaySE(SE_SELECT);
        }
    }
    UpdateSprites();
}

static void Task_UnownPuzzle(u8 taskId)
{
    switch (sPuzzle->state)
    {
    case STATE_FADE_IN:
        if (!gPaletteFade.active)
            sPuzzle->state = STATE_INPUT;
        break;
    case STATE_INPUT:
        HandleInput();
        break;
    case STATE_SOLVED_SOUND:
        // The picture is whole: hide the cursor and the hint, play a chime.
        gSprites[sPuzzle->cursorSpriteId].invisible = TRUE;
        gSprites[sPuzzle->heldSpriteId].invisible = TRUE;
        ClearWindowTilemap(WIN_HINT);
        CopyBgTilemapBufferToVram(BG_TEXT);
        if (!IsSEPlaying())
        {
            PlaySE(SE_SUCCESS);
            sPuzzle->timer = 0;
            sPuzzle->state = STATE_SOLVED_PAUSE;
        }
        break;
    case STATE_SOLVED_PAUSE:
        if (!IsSEPlaying() && ++sPuzzle->timer >= SOLVED_PAUSE_FRAMES)
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
            sPuzzle->state = STATE_FADE_OUT;
        }
        break;
    case STATE_FADE_OUT:
        if (!gPaletteFade.active)
        {
            DestroyTask(taskId);
            ExitUnownPuzzle();
        }
        break;
    }
}

#endif // UNOWN_PUZZLE_LOGIC_ONLY
