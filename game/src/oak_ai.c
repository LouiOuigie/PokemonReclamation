#include "global.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_interface.h"
#include "battle_main.h"
#include "battle_util.h"
#include "event_data.h"
#include "oak_ai.h"
#include "oak_battle.h"
#include "pokemon.h"
#include "random.h"
#include "constants/abilities.h"
#include "constants/battle_move_effects.h"
#include "constants/moves.h"

// Pokémon Reclamation, how PROF. OAK thinks in his last battle (docs/oak-battle-plan.md, section 4). Every other trainer keeps
// FireRed's AI.
//
// What he may use is what a person across the table has: the species, level, HP bar, status and raised or lowered
// stats of the POKeMON in front of him, and the moves he has watched it use. Never its real stats, its other moves,
// its held item, an ability its species need not have, the player's other POKeMON, or what the player chose this turn. His own POKeMON he knows.
// Values are in hundredths of a full HP bar, so that an attack, a switch and a heal can be compared.

#define GUESSED_POWER 80        // an unseen move: a usual attack of the POKeMON's own type...
#define GUESS_ODDS 60           // ...counted at these odds, in percent
#define HP_BAR_PIXELS 48
#define KNOCKOUT_BONUS 50
#define STATUS_TRIES 2          // after this many that did nothing, he takes it that the POKeMON cannot get it
#define TWO_HITS 85             // two hits "knock out" from this share of what is left, in percent
#define SWITCH_MARGIN 20        // how much better another must stand before he gives up the turn to bring it
#define SWITCH_ODDS 65          // a switch that is only just worth it he makes this often, in percent; a point more for each point it is better
#define STALL_TURNS 4           // this many turns without a new low on the player's HP bar: what he is doing is not working
#define MOVE_MARGIN 8           // moves this close to his best are as good to him...
#define BEST_MOVE_ODDS 70       // ...and he still takes the best this often, in percent
#define TRUST_AT_FIRST 90       // before he knows the player: the feared attack comes this often, in percent...
#define FLEE_AT_FIRST 30        // ...and a POKeMON he is about to knock out is called back this often
#define FLEE_BELIEVED 50        // from these odds on he plays for the switch
#define FREE_TURN 60            // what a boost is worth on a turn the player spends switching; a status move, two thirds of it
#define HIT_ON_NEWCOMER 20      // what an attack does to whatever comes in, which the player chose to take it
#define SWITCH_REST 2           // for this many turns after a switch...
#define SWITCH_AGAIN_COST 40    // ...another one must be worth this much more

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

static EWRAM_DATA u8 sTurnsSinceSwitch = 0;
// How often in a row he has tried to poison or paralyse each of the player's POKeMON and seen nothing come of it.
static EWRAM_DATA u8 sStatusTries[PARTY_SIZE] = {0};

// What he reads in the player, from what the player did on the turns before. Never this turn's choice: he has chosen
// before the player's menu opens.
static EWRAM_DATA struct
{
    u16 fearedMove;             // last turn: the attack he feared most (MOVE_NONE: one he only guessed at)
    u16 playerMove;             // the move the player's POKeMON has used since
    u8 turn;                    // the turn he last took stock in
    u8 playerSlot;              // whom he faced then
    u8 threatened:1;            // his POKeMON was losing
    u8 threatening:1;           // the player's was about to fall
    u8 tookStock:1;
    u8 carried, dodged;         // while he was threatened: the feared attack came / the player did something else
    u8 fled, stood;             // while the player's was about to fall: it was called back / it stayed
    u8 stallTurns, lowestBar;   // turns since the player's HP bar was last at a new low, and that low in pixels
} sRead = {0};

void OakForgetEverything(void)
{
    sTurnsSinceSwitch = 0xFF;
    memset(&sRead, 0, sizeof(sRead));
    memset(sStatusTries, 0, sizeof(sStatusTries));
    memset(sShownMoves, 0, sizeof(sShownMoves));
}

// The game has just said "<battler> used <move>!".
void OakSawMove(u8 battler, u16 move)
{
    u32 i;
    u16 *shown;

    if (!IsOakLastBattle() || GetBattlerSide(battler) != B_SIDE_PLAYER)
        return;
    sRead.playerMove = move;
    if (move == MOVE_STRUGGLE)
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
    if (info->abilities[1] == ABILITY_NONE || info->abilities[1] == info->abilities[0])
        view->ability = info->abilities[0];     // the species has only one: anybody knows it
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
    if ((defender->ability == ABILITY_LEVITATE && type == TYPE_GROUND)
     || (defender->ability == ABILITY_VOLT_ABSORB && type == TYPE_ELECTRIC)
     || (defender->ability == ABILITY_WATER_ABSORB && type == TYPE_WATER)
     || (defender->ability == ABILITY_FLASH_FIRE && type == TYPE_FIRE))
        damage = 0;
    if (accuracy == 0)
        accuracy = 100;         // it cannot miss
    return damage * 37 / 40 * accuracy / 100;   // the middle of the random spread
}

// The attacks the attacker may have: its moves, then, while some are unseen, one of each of its own types at lower
// odds. Each one's average damage on the defender, in HP, with those odds counted in.
#define NUM_ATTACKS (MAX_MON_MOVES + 2)

static u32 AttackDamage(const struct OakView *attacker, const struct OakView *defender, u32 attack)
{
    u32 damage;

    if (attack < MAX_MON_MOVES)
    {
        const struct BattleMove *move = &gBattleMoves[attacker->moves[attack]];

        damage = attacker->moves[attack] == MOVE_NONE ? 0 : Damage(attacker, defender, move->type, move->power, move->accuracy);
    }
    else
    {
        damage = attacker->unseenMoves == 0 ? 0 : Damage(attacker, defender, attacker->types[attack - MAX_MON_MOVES], GUESSED_POWER, 100) * GUESS_ODDS / 100;
    }
    if (attacker->status & STATUS1_SLEEP)
        damage /= 3;
    else if (attacker->status & STATUS1_PARALYSIS)
        damage = damage * 3 / 4;
    return damage;
}

static u32 BestAttack(const struct OakView *attacker, const struct OakView *defender)
{
    u32 i, best = 0;

    for (i = 1; i < NUM_ATTACKS; i++)
    {
        if (AttackDamage(attacker, defender, i) > AttackDamage(attacker, defender, best))
            best = i;
    }
    return best;
}

// The most the attacker is likely to take off the defender in one turn, in hundredths of the defender's full HP and
// no more than it has left.
static u32 Threat(const struct OakView *attacker, const struct OakView *defender)
{
    u32 damage = AttackDamage(attacker, defender, BestAttack(attacker, defender));

    return min(damage, defender->hp) * 100 / defender->stats[STAT_HP];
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
    // Neither falls this turn. One that a second such hit would bring down (or nearly: the damage varies) is half
    // lost already; if both are, the slower one is.
    knocksOut = dealt * 2 >= theirs->hp * TWO_HITS / theirs->stats[STAT_HP];
    isKnockedOut = taken * 2 >= mine->hp * TWO_HITS / mine->stats[STAT_HP];
    if (isKnockedOut && !(knocksOut && first))
        taken += KNOCKOUT_BONUS / 2;
    if (knocksOut && !(isKnockedOut && !first))
        dealt += KNOCKOUT_BONUS / 2;
    return dealt - taken;
}

// His POKeMON in battle, with its raised and lowered stats.
static void SeeOwnActive(struct OakView *view, u8 battler)
{
    u32 i;
    const struct BattlePokemon *mon = &gBattleMons[battler];

    memset(view, 0, sizeof(*view));
    view->species = mon->species;
    view->level = mon->level;
    view->types[0] = mon->type1;
    view->types[1] = mon->type2;
    view->ability = mon->ability;
    view->status = mon->status1;
    view->hp = mon->hp;
    view->stats[STAT_HP] = mon->maxHP;
    view->stats[STAT_ATK] = Staged(mon->attack, mon->statStages[STAT_ATK]);
    view->stats[STAT_DEF] = Staged(mon->defense, mon->statStages[STAT_DEF]);
    view->stats[STAT_SPEED] = Staged(mon->speed, mon->statStages[STAT_SPEED]);
    view->stats[STAT_SPATK] = Staged(mon->spAttack, mon->statStages[STAT_SPATK]);
    view->stats[STAT_SPDEF] = Staged(mon->spDefense, mon->statStages[STAT_SPDEF]);
    for (i = 0; i < MAX_MON_MOVES; i++)
        view->moves[i] = mon->pp[i] ? mon->moves[i] : MOVE_NONE;
}

// How often, in percent, something has happened in `times` of `times + others` chances; `atFirst` counts as two more.
static u32 Odds(u32 times, u32 others, u32 atFirst)
{
    return (times * 100 + atFirst * 2) / (times + others + 2);
}

// Once a turn, before he chooses: what did the player do last turn, and how do the two stand now?
// - Trust: when his POKeMON was losing, did the attack he feared come? A player who expects him to switch uses
//   another move, or switches too; against that player he stays more.
// - Flight: when the player's POKeMON was about to fall, was it called back?
// - Stall: has the player's HP bar reached a new low lately?
static void TakeStock(const struct OakView *active, const struct OakView *theirs)
{
    u8 turn = gBattleResults.battleTurnCounter;     // stops at 255; his reading stops with it, which no battle that long needs
    u8 slot = gBattlerPartyIndexes[GetBattlerAtPosition(B_POSITION_PLAYER_LEFT)];
    u8 bar = theirs->hp * HP_BAR_PIXELS / theirs->stats[STAT_HP];
    u32 attack;
    s32 stand;

    if (sRead.tookStock && sRead.turn == turn)
        return;
    if (sRead.tookStock && sRead.turn + 1 == turn && GetMonData(&gPlayerParty[sRead.playerSlot], MON_DATA_HP) != 0
     && gLastMoves[gActiveBattler] != MOVE_ROAR)    // a POKeMON he blew away did not choose to leave
    {
        bool32 switched = slot != sRead.playerSlot;

        if (sRead.threatened && (switched || sRead.playerMove != MOVE_NONE))
        {
            if (!switched && (sRead.playerMove == sRead.fearedMove || (sRead.fearedMove == MOVE_NONE && gBattleMoves[sRead.playerMove].power > 1)))
                sRead.carried++;
            else
                sRead.dodged++;
        }
        if (sRead.threatening && switched)
            sRead.fled++;
        else if (sRead.threatening && sRead.playerMove != MOVE_NONE)
            sRead.stood++;
    }
    if (!sRead.tookStock || slot != sRead.playerSlot || bar < sRead.lowestBar)
    {
        sRead.lowestBar = bar;
        sRead.stallTurns = 0;
    }
    else if (sRead.stallTurns < 0xFF)
    {
        sRead.stallTurns++;
    }
    stand = Stand(active, theirs);
    attack = BestAttack(theirs, active);
    sRead.fearedMove = attack < MAX_MON_MOVES ? theirs->moves[attack] : MOVE_NONE;
    sRead.playerMove = MOVE_NONE;
    sRead.threatened = stand < 0;
    sRead.threatening = stand >= KNOCKOUT_BONUS;
    sRead.playerSlot = slot;
    sRead.turn = turn;
    sRead.tookStock = TRUE;
}

// Whether to call back the POKeMON in battle, and for whom (PARTY_SIZE: stay). He leaves when it is losing and
// another stands clearly better against the player's POKeMON even after taking, on its way in, the attack meant for
// the one that leaves. Leaving costs the turn, and more so right after a switch, so that he does not go back and forth.
// Against a player who has not used the attack he feared (who expected him to leave), staying looks better.
// He also leaves, without losing, when nothing he does has brought the player's HP bar down for some turns.
// A switch that is clearly right he always makes; one that is only just worth it, two times in three.
u8 OakChooseSwitch(void)
{
    u32 i, attack;
    s32 value, bestValue, need;
    u8 best = PARTY_SIZE;
    bool32 stalled;
    struct OakView active, mine, theirs;

    if (sTurnsSinceSwitch < 0xFF)
        sTurnsSinceSwitch++;
    SeePlayerMon(&theirs, GetBattlerAtPosition(B_POSITION_PLAYER_LEFT));
    SeeOwnActive(&active, gActiveBattler);
    TakeStock(&active, &theirs);
    stalled = sRead.stallTurns >= STALL_TURNS;
    bestValue = Stand(&active, &theirs);
    if (bestValue >= 0 && !stalled)
        return PARTY_SIZE;      // he is not losing here: no chasing a better matchup, which the player can undo by switching too
    if (bestValue < 0)
    {
        // staying is as bad as it looks only if the attack he fears comes; if not, he has his own for nothing
        s32 trust = Odds(sRead.carried, sRead.dodged, TRUST_AT_FIRST);

        bestValue = (bestValue * trust + (s32)Threat(&active, &theirs) * (100 - trust)) / 100 + SWITCH_MARGIN;
    }
    if (sTurnsSinceSwitch <= SWITCH_REST)
        bestValue += SWITCH_AGAIN_COST;
    need = bestValue;
    attack = BestAttack(&theirs, &active);
    for (i = 0; i < PARTY_SIZE; i++)
    {
        u32 hit;

        if (GetMonData(&gEnemyParty[i], MON_DATA_SPECIES) == SPECIES_NONE
         || GetMonData(&gEnemyParty[i], MON_DATA_HP) == 0
         || i == gBattlerPartyIndexes[gActiveBattler]
         || i == OakHeldBackMon())
            continue;
        SeeOwnMon(&mine, &gEnemyParty[i]);
        hit = AttackDamage(&theirs, &mine, attack);
        if (hit >= mine.hp)
            continue;           // it would not survive coming in
        mine.hp -= hit;
        value = Stand(&mine, &theirs) - (s32)(hit * 100 / mine.stats[STAT_HP]);
        if (value > bestValue)
        {
            best = i;
            bestValue = value;
        }
    }
    if (best != PARTY_SIZE && !stalled && Random() % 100 >= SWITCH_ODDS + bestValue - need)
        best = PARTY_SIZE;
    if (best != PARTY_SIZE)
    {
        sTurnsSinceSwitch = 0;
        sRead.stallTurns = 0;   // the next one gets its turns too
    }
    return best;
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

static bool32 HasType(const struct OakView *view, u8 type)
{
    return view->types[0] == type || view->types[1] == type;
}

// What a move that does no damage is worth this turn, in the same hundredths of an HP bar as an attack's damage.
// `attack` is the best his attacks do, `threat` what he expects to take.
static s32 SupportValue(u16 move, const struct OakView *mine, const struct OakView *theirs, s32 attack, s32 threat)
{
    s32 hp = mine->hp * 100 / mine->stats[STAT_HP];
    bool32 survives = threat < hp * 95 / 100;
    u32 i, raised = 0;
    u8 opponent = GetBattlerAtPosition(B_POSITION_PLAYER_LEFT);

    switch (gBattleMoves[move].effect)
    {
    case EFFECT_TOXIC:          // worth most against what his attacks hardly scratch
        if (theirs->status || sStatusTries[gBattlerPartyIndexes[opponent]] >= STATUS_TRIES || HasType(theirs, TYPE_POISON) || HasType(theirs, TYPE_STEEL))
            return 0;
        return attack < 25 ? 45 : 25;
    case EFFECT_PARALYZE:       // THUNDER WAVE: worth most against what outruns him
        if (theirs->status || sStatusTries[gBattlerPartyIndexes[opponent]] >= STATUS_TRIES || HasType(theirs, TYPE_GROUND) || theirs->ability == ABILITY_LIMBER || theirs->ability == ABILITY_VOLT_ABSORB)
            return 0;
        return Speed(theirs) > Speed(mine) ? 45 : 20;
    case EFFECT_PROTECT:        // a turn of poison for nothing; never twice running, when it mostly fails
        if (gDisableStructs[gActiveBattler].protectUses != 0)
            return 0;
        return (theirs->status & (STATUS1_POISON | STATUS1_TOXIC_POISON)) ? 30 : 5;
    case EFFECT_ROAR:           // undoes raised stats; it moves last, so only if he lives through the turn
        for (i = STAT_ATK; i < NUM_STATS; i++)
        {
            if (gBattleMons[opponent].statStages[i] > DEFAULT_STAT_STAGE)
                raised += gBattleMons[opponent].statStages[i] - DEFAULT_STAT_STAGE;
        }
        if (!survives)
            return 0;
        for (i = 0; i < PARTY_SIZE; i++)    // somebody to drag out? The row of BALLs shows it.
        {
            if (i != gBattlerPartyIndexes[opponent]
             && GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) != SPECIES_NONE
             && GetMonData(&gPlayerParty[i], MON_DATA_HP) != 0)
                return raised * 25;
        }
        return 0;
    case EFFECT_REFLECT:        // halves the physical hits for five turns
        if ((gSideStatuses[B_SIDE_OPPONENT] & SIDE_STATUS_REFLECT) || !survives)
            return 0;
        i = BestAttack(theirs, mine);
        if ((i < MAX_MON_MOVES ? gBattleMoves[theirs->moves[i]].type : theirs->types[i - MAX_MON_MOVES]) >= TYPE_MYSTERY)
            return 0;
        return min(threat, 40);
    case EFFECT_SPEED_UP_2:     // AGILITY, when it turns "second" into "first" and he has the time
        if (Speed(theirs) <= Speed(mine) || Speed(theirs) >= Speed(mine) * 2 || threat * 2 >= hp)
            return 0;
        return 35;
    case EFFECT_ATTACK_UP_2:
    case EFFECT_CALM_MIND:      // MEW: raise once or twice while the hits are light
        i = gBattleMoves[move].effect == EFFECT_CALM_MIND ? STAT_SPATK : STAT_ATK;
        if (gBattleMons[gActiveBattler].statStages[i] >= DEFAULT_STAT_STAGE + 2 || threat * 2 >= hp)
            return 0;
        return 40;
    case EFFECT_SOFTBOILED:
    case EFFECT_RESTORE_HP:     // half his HP back, unless the player takes more than that each turn
        if (hp > 55 || threat >= 50 || !survives)
            return 0;
        return min(50, 100 - hp) * 8 / 10;
    case EFFECT_REST:           // all of it, for two turns asleep (SNORLAX has SLEEP TALK for those)
        if (hp > 45 || threat >= 50 || !survives)
            return 0;
        return (100 - hp) * 7 / 10;
    case EFFECT_SLEEP_TALK:
        return (mine->status & STATUS1_SLEEP) ? 40 : 0;
    }
    return 0;
}

// What a move is worth on a turn the player spends calling its POKeMON back, in percent of FREE_TURN: a boost not
// yet had, or a status move, which lands on whoever comes in.
static u32 FreeTurnUse(u16 move)
{
    const s8 *stages = gBattleMons[gActiveBattler].statStages;

    switch (gBattleMoves[move].effect)
    {
    case EFFECT_SPEED_UP_2:
        return stages[STAT_SPEED] < DEFAULT_STAT_STAGE + 2 ? 100 : 0;
    case EFFECT_ATTACK_UP_2:
        return stages[STAT_ATK] < DEFAULT_STAT_STAGE + 2 ? 100 : 0;
    case EFFECT_CALM_MIND:
        return stages[STAT_SPATK] < DEFAULT_STAT_STAGE + 2 ? 100 : 0;
    case EFFECT_TOXIC:
    case EFFECT_PARALYZE:
        return 67;
    }
    return 0;
}

// Which of his POKeMON's moves to use: the place of the move worth most. Attacks are worth the share of the
// player's POKeMON they take, and a knockout more; the rest by SupportValue. Asleep, only SLEEP TALK is worth
// anything. Against a player who calls back what is about to fall, the knockout counts for less and a boost or a
// status move for more. Between moves worth about the same he varies.
u8 OakChooseMove(void)
{
    u32 i, close = 0;
    s32 value, attack = 0, threat, bestValue = -1;
    u8 best = 0;
    u8 unusable = CheckMoveLimitations(gActiveBattler, 0, MOVE_LIMITATIONS_ALL);
    u32 flight = 0;
    struct OakView mine, theirs;
    s32 damage[MAX_MON_MOVES], values[MAX_MON_MOVES];

    SeePlayerMon(&theirs, GetBattlerAtPosition(B_POSITION_PLAYER_LEFT));
    SeeOwnActive(&mine, gActiveBattler);
    threat = Threat(&theirs, &mine);
    TakeStock(&mine, &theirs);
    if (sRead.threatening && !(mine.status & STATUS1_SLEEP))
    {
        for (i = 0; i < PARTY_SIZE; i++)        // somebody to call it back for? The row of BALLs shows it.
        {
            if (i != sRead.playerSlot && GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) != SPECIES_NONE && GetMonData(&gPlayerParty[i], MON_DATA_HP) != 0)
                flight = Odds(sRead.fled, sRead.stood, FLEE_AT_FIRST);
        }
        if (flight < FLEE_BELIEVED)
            flight = 0;
    }
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        damage[i] = min(AttackDamage(&mine, &theirs, i), theirs.hp) * 100 / theirs.stats[STAT_HP];
        attack = max(attack, damage[i]);
    }
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        u16 move = gBattleMons[gActiveBattler].moves[i];

        values[i] = -1;
        if (move == MOVE_NONE || (unusable & (1 << i)))
            continue;
        if (gBattleMoves[move].power > 1)
        {
            value = damage[i];
            if (value >= theirs.hp * 95 / theirs.stats[STAT_HP])
                value += KNOCKOUT_BONUS;
            if (mine.status & STATUS1_SLEEP)
                value = 0;
            value = (value * (100 - flight) + HIT_ON_NEWCOMER * flight) / 100;
        }
        else
        {
            value = SupportValue(move, &mine, &theirs, attack, threat);
            value = max(value, (s32)(FREE_TURN * FreeTurnUse(move) / 100 * flight / 100));
        }
        values[i] = value;
        if (value > bestValue)
        {
            best = i;
            bestValue = value;
        }
    }
    // moves about as good as the best: now and then one of those
    for (i = 0; i < MAX_MON_MOVES; i++)
        close += i != best && values[i] > 0 && values[i] + MOVE_MARGIN >= bestValue;
    if (close != 0 && Random() % 100 >= BEST_MOVE_ODDS)
    {
        close = Random() % close;
        for (i = 0; i < MAX_MON_MOVES; i++)
        {
            if (i != best && values[i] > 0 && values[i] + MOVE_MARGIN >= bestValue && close-- == 0)
            {
                best = i;
                break;
            }
        }
    }
    i = gBattlerPartyIndexes[GetBattlerAtPosition(B_POSITION_PLAYER_LEFT)];
    if (theirs.status)
        sStatusTries[i] = 0;
    else if (gBattleMoves[gBattleMons[gActiveBattler].moves[best]].effect == EFFECT_TOXIC
          || gBattleMoves[gBattleMons[gActiveBattler].moves[best]].effect == EFFECT_PARALYZE)
        sStatusTries[i]++;
    return best;
}
