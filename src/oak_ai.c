#include "global.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_interface.h"
#include "battle_main.h"
#include "event_data.h"
#include "oak_ai.h"
#include "oak_battle.h"
#include "pokemon.h"
#include "constants/abilities.h"
#include "constants/moves.h"

// PokemonTBD, how PROF. OAK thinks in his last battle (docs/oak-battle-plan.md, section 4). Every other trainer keeps
// FireRed's AI.
//
// What he may use is what a person across the table has: the species, level, HP bar, status and raised or lowered
// stats of the POKeMON in front of him, and the moves he has watched it use. Never its real stats, its other moves,
// its held item or ability, the player's other POKeMON, or what the player chose this turn. His own POKeMON he knows.
// Values are in hundredths of a full HP bar, so that an attack, a switch and a heal can be compared.

#define GUESSED_POWER 80        // an unseen move: a usual attack of the POKeMON's own type...
#define GUESS_ODDS 60           // ...counted at these odds, in percent
#define HP_BAR_PIXELS 48
#define KNOCKOUT_BONUS 50

// One side of a matchup, as far as OAK knows it.
struct OakView
{
    u16 species;
    u8 level;
    u8 types[2];
    u8 ability;                 // ABILITY_NONE: not known
    u16 stats[NUM_STATS];       // with their stages; stats[STAT_HP] is the full HP
    u16 hp;
    u16 moves[MAX_MON_MOVES];
    u8 unseenMoves;
    u32 status;
};

// The moves each of the player's POKeMON has shown, by its place in the party.
static EWRAM_DATA u16 sShownMoves[PARTY_SIZE][MAX_MON_MOVES] = {0};

void OakForgetEverything(void)
{
    memset(sShownMoves, 0, sizeof(sShownMoves));
}

// The game has just said "<battler> used <move>!".
void OakSawMove(u8 battler, u16 move)
{
    u32 i;
    u16 *shown;

    if (!IsOakLastBattle() || GetBattlerSide(battler) != B_SIDE_PLAYER || move == MOVE_STRUGGLE)
        return;
    shown = sShownMoves[gBattlerPartyIndexes[battler]];
    for (i = 0; i < MAX_MON_MOVES && shown[i] != move; i++)
    {
        if (shown[i] == MOVE_NONE)
        {
            shown[i] = move;    // a fifth (METRONOME's, say) finds no room and is dropped
            return;
        }
    }
}

static u16 Staged(u32 stat, u8 stage)
{
    return stat * gStatStageRatios[stage][0] / gStatStageRatios[stage][1];
}

// The player's POKeMON in battle, as OAK sees it. Its stats are the species' at that level, raised like a trainer's
// own (IVs 15, no EVs), with the tenth the BADGES give.
static void SeePlayerMon(struct OakView *view, u8 battler)
{
    u32 i;
    const struct BattlePokemon *mon = &gBattleMons[battler];
    const struct SpeciesInfo *info = &gSpeciesInfo[mon->species];
    const u8 base[NUM_STATS] = {info->baseHP, info->baseAttack, info->baseDefense, info->baseSpeed, info->baseSpAttack, info->baseSpDefense};

    memset(view, 0, sizeof(*view));
    view->species = mon->species;
    view->level = mon->level;
    view->types[0] = mon->type1;
    view->types[1] = mon->type2;
    view->status = mon->status1;
    view->stats[STAT_HP] = (2 * base[STAT_HP] + 15) * mon->level / 100 + mon->level + 10;
    for (i = STAT_ATK; i < NUM_STATS; i++)
        view->stats[i] = Staged(((2 * base[i] + 15) * mon->level / 100 + 5) * 110 / 100, mon->statStages[i]);
    // the HP bar, to the pixel
    view->hp = view->stats[STAT_HP] * GetScaledHPFraction(mon->hp, mon->maxHP, HP_BAR_PIXELS) / HP_BAR_PIXELS;
    if (view->hp == 0)
        view->hp = 1;
    view->unseenMoves = MAX_MON_MOVES;
    for (i = 0; i < MAX_MON_MOVES && sShownMoves[gBattlerPartyIndexes[battler]][i] != MOVE_NONE; i++)
    {
        view->moves[i] = sShownMoves[gBattlerPartyIndexes[battler]][i];
        view->unseenMoves--;
    }
}

// One of OAK's own, waiting in its BALL.
static void SeeOwnMon(struct OakView *view, struct Pokemon *mon)
{
    u32 i;

    memset(view, 0, sizeof(*view));
    view->species = GetMonData(mon, MON_DATA_SPECIES);
    view->level = GetMonData(mon, MON_DATA_LEVEL);
    view->types[0] = gSpeciesInfo[view->species].types[0];
    view->types[1] = gSpeciesInfo[view->species].types[1];
    view->ability = GetMonAbility(mon);
    view->status = GetMonData(mon, MON_DATA_STATUS);
    view->hp = GetMonData(mon, MON_DATA_HP);
    view->stats[STAT_HP] = GetMonData(mon, MON_DATA_MAX_HP);
    for (i = STAT_ATK; i < NUM_STATS; i++)
        view->stats[i] = GetMonData(mon, MON_DATA_ATK + i - STAT_ATK);
    for (i = 0; i < MAX_MON_MOVES; i++)
        view->moves[i] = GetMonData(mon, MON_DATA_MOVE1 + i);
}

// What an attack of this type and power does on average, in HP.
static u32 Damage(const struct OakView *attacker, const struct OakView *defender, u8 type, u8 power, u8 accuracy)
{
    u32 i, damage;
    bool32 physical = type < TYPE_MYSTERY;
    u32 attack = attacker->stats[physical ? STAT_ATK : STAT_SPATK];

    if (power <= 1)             // no attack, or one whose damage follows its own rule
        return 0;
    if (physical && (attacker->status & STATUS1_BURN))
        attack /= 2;
    damage = (2 * attacker->level / 5 + 2) * power * attack / defender->stats[physical ? STAT_DEF : STAT_SPDEF] / 50 + 2;
    if (type == attacker->types[0] || type == attacker->types[1])
        damage = damage * 15 / 10;
    for (i = 0; TYPE_EFFECT_ATK_TYPE(i) != TYPE_ENDTABLE; i += 3)
    {
        if (TYPE_EFFECT_ATK_TYPE(i) == TYPE_FORESIGHT)
            continue;           // the rows after it are the Ghost immunities, which hold without FORESIGHT
        if (TYPE_EFFECT_ATK_TYPE(i) != type)
            continue;
        if (TYPE_EFFECT_DEF_TYPE(i) == defender->types[0]
         || (TYPE_EFFECT_DEF_TYPE(i) == defender->types[1] && defender->types[0] != defender->types[1]))
            damage = damage * TYPE_EFFECT_MULTIPLIER(i) / 10;
    }
    if (defender->ability == ABILITY_THICK_FAT && (type == TYPE_FIRE || type == TYPE_ICE))
        damage /= 2;
    if (defender->ability == ABILITY_LEVITATE && type == TYPE_GROUND)
        damage = 0;
    if (accuracy == 0)
        accuracy = 100;         // it cannot miss
    return damage * 37 / 40 * accuracy / 100;   // the middle of the random spread
}

// The most the attacker is likely to take off the defender in one turn, in hundredths of the defender's full HP and
// no more than it has left. Moves not yet seen count as attacks of the attacker's own types, at lower odds.
static u32 Threat(const struct OakView *attacker, const struct OakView *defender)
{
    u32 i, damage, best = 0;

    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        const struct BattleMove *move = &gBattleMoves[attacker->moves[i]];

        if (attacker->moves[i] != MOVE_NONE)
            best = max(best, Damage(attacker, defender, move->type, move->power, move->accuracy));
    }
    if (attacker->unseenMoves != 0)
    {
        for (i = 0; i < 2; i++)
        {
            damage = Damage(attacker, defender, attacker->types[i], GUESSED_POWER, 100) * GUESS_ODDS / 100;
            best = max(best, damage);
        }
    }
    if (attacker->status & STATUS1_SLEEP)
        best /= 3;
    else if (attacker->status & STATUS1_PARALYSIS)
        best = best * 3 / 4;
    return min(best, defender->hp) * 100 / defender->stats[STAT_HP];
}

static u32 Speed(const struct OakView *view)
{
    return (view->status & STATUS1_PARALYSIS) ? view->stats[STAT_SPEED] / 4 : view->stats[STAT_SPEED];
}

// How the two stand for a turn: what mine does minus what it takes. A knockout counts extra, and the faster one's
// comes first.
static s32 Stand(const struct OakView *mine, const struct OakView *theirs)
{
    s32 dealt = Threat(mine, theirs), taken = Threat(theirs, mine);
    bool32 knocksOut = dealt >= theirs->hp * 95 / theirs->stats[STAT_HP];
    bool32 isKnockedOut = taken >= mine->hp * 95 / mine->stats[STAT_HP];
    bool32 first = Speed(mine) > Speed(theirs);

    if (knocksOut && (!isKnockedOut || first))
        return dealt + KNOCKOUT_BONUS;
    if (isKnockedOut)
        return (first ? dealt : 0) - taken - KNOCKOUT_BONUS;
    return dealt - taken;
}

// Who comes in: the one that stands best against the player's POKeMON. MEW waits (OakHeldBackMon). PARTY_SIZE when
// nobody else can battle; the game then sends whoever is left.
u8 OakChooseReplacement(void)
{
    u32 i;
    s32 value, bestValue = 0;
    u8 best = PARTY_SIZE;
    struct OakView mine, theirs;

    SeePlayerMon(&theirs, GetBattlerAtPosition(B_POSITION_PLAYER_LEFT));
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gEnemyParty[i], MON_DATA_SPECIES) == SPECIES_NONE
         || GetMonData(&gEnemyParty[i], MON_DATA_HP) == 0
         || i == gBattlerPartyIndexes[gActiveBattler]
         || i == OakHeldBackMon())
            continue;
        SeeOwnMon(&mine, &gEnemyParty[i]);
        value = Stand(&mine, &theirs);
        if (best == PARTY_SIZE || value > bestValue)
        {
            best = i;
            bestValue = value;
        }
    }
    return best;
}
