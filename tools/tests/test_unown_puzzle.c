// Host-side test of the Unown puzzle board logic in pokefirered/src/unown_puzzle.c.
// Build and run:
//   cc -Wall -I pokefirered/include -o /tmp/t tools/tests/test_unown_puzzle.c && /tmp/t
// (run from the PokemonTBD folder)
#include <stdio.h>
#include <stdint.h>
#include <string.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint8_t bool8;
#define TRUE 1
#define FALSE 0
#define UNOWN_PUZZLE_LOGIC_ONLY
#include "../../pokefirered/src/unown_puzzle.c"

static int sFailures;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); sFailures++; } } while (0)

static int CountPieces(const u8 *board, u8 held)
{
    int i, n = 0;
    for (i = 0; i < PUZZLE_SQUARES; i++)
        n += board[i] != NO_PIECE;
    return n + (held != NO_PIECE);
}

// Walk the cursor from `from` to `to` using only D-pad moves (greedy, rows
// first via the left column, which is always open).
static u8 Walk(u8 from, u8 to)
{
    u8 pos = from;
    int guard = 0;
    while (pos % 6 != 0 && guard++ < 50) pos = Puzzle_MoveCursor(pos, PUZZLE_DIR_LEFT);
    while (pos / 6 < to / 6 && guard++ < 50) pos = Puzzle_MoveCursor(pos, PUZZLE_DIR_DOWN);
    while (pos / 6 > to / 6 && guard++ < 50) pos = Puzzle_MoveCursor(pos, PUZZLE_DIR_UP);
    if (to == SQUARE(5, 5)) return Puzzle_MoveCursor(pos, PUZZLE_DIR_RIGHT);
    while (pos % 6 < to % 6 && guard++ < 50) pos = Puzzle_MoveCursor(pos, PUZZLE_DIR_RIGHT);
    return pos;
}

static void SolveFrom(const u8 *order)
{
    u8 board[PUZZLE_SQUARES], held = NO_PIECE, cursor = 0, piece, sq;
    int i;

    Puzzle_InitBoard(board, order);
    CHECK(CountPieces(board, held) == 16);
    CHECK(!Puzzle_IsSolved(board));
    // Start layout: pieces only on the 16 start squares, never centre/plate
    for (i = 0; i < PUZZLE_SQUARES; i++)
    {
        if (board[i] != NO_PIECE)
        {
            CHECK(!Puzzle_IsCentreSquare(i));
            CHECK(!Puzzle_IsPlateSquare(i));
        }
    }

    for (piece = 1; piece <= 16; piece++)
    {
        for (sq = 0; sq < PUZZLE_SQUARES && board[sq] != piece; sq++)
            ;
        CHECK(sq < PUZZLE_SQUARES);
        cursor = Walk(cursor, sq);
        CHECK(cursor == sq);
        // dropping with an empty hand on an empty square is invalid
        CHECK(Puzzle_PressA(board, cursor, &held) == PUZZLE_A_PICKED_UP);
        CHECK(held == piece && board[sq] == NO_PIECE);
        CHECK(CountPieces(board, held) == 16);
        CHECK(!Puzzle_IsSolved(board));
        for (sq = 0; sq < PUZZLE_SQUARES && Puzzle_SolvedPieceAt(sq) != piece; sq++)
            ;
        cursor = Walk(cursor, sq);
        CHECK(cursor == sq);
        if (board[sq] != NO_PIECE)
        {
            // cannot drop onto an occupied square
            CHECK(Puzzle_PressA(board, cursor, &held) == PUZZLE_A_INVALID);
        }
        CHECK(Puzzle_PressA(board, cursor, &held) == PUZZLE_A_PLACED);
        CHECK(held == NO_PIECE);
        CHECK(Puzzle_IsSolved(board) == (piece == 16));
    }
}

int main(void)
{
    u8 board[PUZZLE_SQUARES], held = NO_PIECE;
    u8 order[16], rev[16];
    int i, r, c, reach[PUZZLE_SQUARES] = {0}, changed;

    // Solved-position table matches Crystal's .SolvedPuzzleConfiguration
    for (r = 0; r < 6; r++)
        for (c = 0; c < 6; c++)
            CHECK(Puzzle_SolvedPieceAt(SQUARE(r, c)) == ((r >= 1 && r <= 4 && c >= 1 && c <= 4) ? (r - 1) * 4 + c : 0));

    // Cursor rules from Crystal
    CHECK(Puzzle_MoveCursor(SQUARE(0, 0), PUZZLE_DIR_UP) == SQUARE(0, 0));
    CHECK(Puzzle_MoveCursor(SQUARE(0, 0), PUZZLE_DIR_LEFT) == SQUARE(0, 0));
    CHECK(Puzzle_MoveCursor(SQUARE(0, 5), PUZZLE_DIR_RIGHT) == SQUARE(0, 5));
    CHECK(Puzzle_MoveCursor(SQUARE(4, 1), PUZZLE_DIR_DOWN) == SQUARE(4, 1));
    CHECK(Puzzle_MoveCursor(SQUARE(4, 4), PUZZLE_DIR_DOWN) == SQUARE(4, 4));
    CHECK(Puzzle_MoveCursor(SQUARE(4, 0), PUZZLE_DIR_DOWN) == SQUARE(5, 0));
    CHECK(Puzzle_MoveCursor(SQUARE(5, 0), PUZZLE_DIR_DOWN) == SQUARE(5, 0));
    CHECK(Puzzle_MoveCursor(SQUARE(5, 0), PUZZLE_DIR_RIGHT) == SQUARE(5, 5));
    CHECK(Puzzle_MoveCursor(SQUARE(5, 5), PUZZLE_DIR_LEFT) == SQUARE(5, 0));
    CHECK(Puzzle_MoveCursor(SQUARE(5, 5), PUZZLE_DIR_UP) == SQUARE(4, 5));
    CHECK(Puzzle_MoveCursor(SQUARE(2, 3), PUZZLE_DIR_UP) == SQUARE(1, 3));

    // Every non-plate square is reachable from 0; plate squares never are
    reach[0] = 1;
    do {
        changed = 0;
        for (i = 0; i < PUZZLE_SQUARES; i++)
            if (reach[i])
                for (r = 0; r < 4; r++)
                {
                    u8 n = Puzzle_MoveCursor(i, r);
                    if (!reach[n]) { reach[n] = 1; changed = 1; }
                }
    } while (changed);
    for (i = 0; i < PUZZLE_SQUARES; i++)
        CHECK(reach[i] == !Puzzle_IsPlateSquare(i));

    // A on an empty square with nothing held is invalid; A on the plate too
    for (i = 0; i < 16; i++) order[i] = i, rev[i] = 15 - i;
    Puzzle_InitBoard(board, order);
    CHECK(Puzzle_PressA(board, SQUARE(2, 2), &held) == PUZZLE_A_INVALID);
    CHECK(Puzzle_PressA(board, SQUARE(5, 2), &held) == PUZZLE_A_INVALID);
    CHECK(held == NO_PIECE && CountPieces(board, held) == 16);
    // Identity order: piece 1 at (0,0) ... piece 16 at (5,5)
    CHECK(board[SQUARE(0, 0)] == 1 && board[SQUARE(5, 5)] == 16 && board[SQUARE(1, 5)] == 8);

    // Pick up and put back on its own square
    CHECK(Puzzle_PressA(board, SQUARE(0, 0), &held) == PUZZLE_A_PICKED_UP);
    CHECK(Puzzle_PressA(board, SQUARE(0, 0), &held) == PUZZLE_A_PLACED);
    CHECK(board[SQUARE(0, 0)] == 1);

    // Full solves from several start orders
    SolveFrom(order);
    SolveFrom(rev);
    for (i = 0; i < 16; i++) order[i] = (i * 7) % 16;
    SolveFrom(order);

    if (sFailures)
    {
        printf("%d check(s) failed\n", sFailures);
        return 1;
    }
    printf("unown puzzle logic: all checks passed\n");
    return 0;
}
