#include "global.h"
#include "gflib.h"
#include "clock.h"
#include "field_tint.h"
#include "fieldmap.h"
#include "overworld.h"
#include "quest_log.h"
#include "constants/layouts.h"

// Pokémon Reclamation (the project owner, 2026-12-23, #56): evening and night colors outdoors.
// The colors are changed only on their way to the screen, after fades, weather and everything else that reads or
// writes the palette buffers, so none of those has to know about it. Windows (background palettes 13 to 15) keep
// their colors. The field and the battle transitions, which start from its picture, use it.

struct Tint
{
    u8 r, g, b;     // out of 32; 32 leaves a color as it is
};

struct TintPoint
{
    u16 minute;     // of the clock's day
    struct Tint tint;
};

// Between two points the tint moves evenly. Night is complete when TIME_NIGHT begins.
static const struct TintPoint sTintPoints[] =
{
    { 0 * 60, {18, 20, 27}},
    { 4 * 60, {18, 20, 27}},
    { 5 * 60, {28, 26, 28}},    // dawn
    { 6 * 60, {32, 32, 32}},
    {17 * 60, {32, 32, 32}},
    {18 * 60, {32, 26, 22}},    // evening
    {19 * 60, {30, 23, 22}},
    {20 * 60, {18, 20, 27}},
    {24 * 60, {18, 20, 27}},
};

static EWRAM_DATA struct Tint sTint = {0};
static EWRAM_DATA bool8 sTintOn = FALSE;

static u8 Between(u8 a, u8 b, u32 passed, u32 length)
{
    return a + (s32)((b - a) * (s32)passed) / (s32)length;
}

void UpdateFieldTint(void)
{
    const struct TintPoint *point = sTintPoints;
    u32 minutes, passed, length;

    // the quest log's scenes have their own gray tint
    // MT. SILVER's summit is under the sky, though its map type is a cave's (so that ESCAPE ROPE leads to the foot)
    sTintOn = (IsMapTypeOutdoors(gMapHeader.mapType) || gMapHeader.mapLayoutId == LAYOUT_MT_SILVER_3F) && gGlobalFieldTintMode == QL_TINT_NONE;
    if (!sTintOn)
        return;
    minutes = GetClockMinutes();
    while (minutes >= point[1].minute)
        point++;
    passed = minutes - point[0].minute;
    length = point[1].minute - point[0].minute;
    sTint.r = Between(point[0].tint.r, point[1].tint.r, passed, length);
    sTint.g = Between(point[0].tint.g, point[1].tint.g, passed, length);
    sTint.b = Between(point[0].tint.b, point[1].tint.b, passed, length);
    sTintOn = sTint.r + sTint.g + sTint.b < 3 * 32;
}

// Two colors at a time: the products of one channel in both halves of a word cannot reach each other.
static void CopyTinted(u32 palette, u32 count)
{
    const u32 *src = (const u32 *)&gPlttBufferFaded[PLTT_ID(palette)];
    vu32 *dest = (vu32 *)(PLTT + palette * PLTT_SIZE_4BPP);
    const u32 *end = src + count * (PLTT_SIZE_4BPP / sizeof(u32));
    u32 r = sTint.r, g = sTint.g, b = sTint.b;

    while (src < end)
    {
        u32 colors = *src++;

        *dest++ = (((colors & 0x001F001F) * r >> 5) & 0x001F001F)
                | (((colors >> 5 & 0x001F001F) * g) & 0x03E003E0)
                | ((((colors >> 10 & 0x001F001F) * b) & 0x03E003E0) << 5);
    }
}

// In place of TransferPlttBuffer, in VBlank.
void TransferFieldPlttBuffer(void)
{
    TransferPlttBuffer();
    if (sTintOn && !gPaletteFade.bufferTransferDisabled)
    {
        CopyTinted(0, NUM_PALS_TOTAL);
        CopyTinted(16, 16);
    }
}
