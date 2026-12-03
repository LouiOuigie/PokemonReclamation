// PokemonTBD: Headbutt trees, after Crystal (engine/events/treemons.asm).
//
// Facing a tree on a map listed in sHeadbuttMaps and pressing A runs EventScript_HeadbuttTree
// (data/scripts/field_moves.inc), which asks to use Headbutt if a party Pokemon knows it.
// HeadbuttTreeEncounter then rates the tree from its position and the player's Trainer ID, as
// Crystal does: the same tree is "rare" (80% chance of a Pokemon, rare list), "good" (50%,
// common list) or "poor" (10%, common list) for one player, and different for another.
// Levels are Crystal's (10 everywhere) plus the map's wild level bonus (tools/tbd.py LEVEL_BONUS).

#include "global.h"
#include "event_data.h"
#include "fieldmap.h"
#include "field_player_avatar.h"
#include "headbutt_tree.h"
#include "random.h"
#include "script_pokemon_util.h"
#include "constants/items.h"
#include "constants/maps.h"
#include "constants/species.h"

struct TreeMon
{
    u8 rate;            // percent; a list's rates add up to 100
    u16 species;
    u8 level;
};

struct HeadbuttMap
{
    u16 map;            // MAP_* (group << 8 | num)
    const u16 *trees;   // metatile ids that are headbuttable trees, ended by 0
    const struct TreeMon *common;
    const struct TreeMon *rare;
};

#define TREE_MON_COUNT 6

// Viridian Forest's tall trees as Ilex Forest draws them (tools/tbd.py gen_ilex_forest)
static const u16 sForestTrees[] = {0x290, 0x292, 0x298, 0x29A, 0x2A0, 0x2A2, 0x2A3, 0x2A5, 0};

// Crystal's TreeMonSet_Forest, level 10 + 8 (Ilex Forest's bonus)
static const struct TreeMon sForestCommon[TREE_MON_COUNT] = {
    {50, SPECIES_HOOTHOOT, 18},
    {15, SPECIES_PINECO, 18},
    {15, SPECIES_PINECO, 18},
    {10, SPECIES_NOCTOWL, 18},
    {5, SPECIES_BUTTERFREE, 18},
    {5, SPECIES_BEEDRILL, 18},
};
static const struct TreeMon sForestRare[TREE_MON_COUNT] = {
    {50, SPECIES_HOOTHOOT, 18},
    {15, SPECIES_CATERPIE, 18},
    {15, SPECIES_WEEDLE, 18},
    {10, SPECIES_HOOTHOOT, 18},
    {5, SPECIES_METAPOD, 18},
    {5, SPECIES_KAKUNA, 18},
};

static const struct HeadbuttMap sHeadbuttMaps[] = {
    {MAP_ILEX_FOREST, sForestTrees, sForestCommon, sForestRare},
};

enum { TREE_POOR, TREE_GOOD, TREE_RARE };

static const struct HeadbuttMap *GetHeadbuttMap(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sHeadbuttMaps); i++)
    {
        if (sHeadbuttMaps[i].map == map)
            return &sHeadbuttMaps[i];
    }
    return NULL;
}

// x, y as the field code keeps them (with MAP_OFFSET)
bool8 IsHeadbuttTreeAt(s16 x, s16 y)
{
    const struct HeadbuttMap *hm = GetHeadbuttMap();
    u16 metatile;
    const u16 *t;

    if (hm == NULL)
        return FALSE;
    metatile = MapGridGetMetatileIdAt(x, y);
    for (t = hm->trees; *t != 0; t++)
    {
        if (*t == metatile)
            return TRUE;
    }
    return FALSE;
}

// Crystal's GetTreeScore: ((x * y + x + y) / 5) % 10 against the Trainer ID % 10
static u8 GetTreeScore(s16 x, s16 y)
{
    u16 coordScore = ((x * y + x + y) / 5) % 10;
    u16 idScore = (gSaveBlock2Ptr->playerTrainerId[0] | (gSaveBlock2Ptr->playerTrainerId[1] << 8)) % 10;
    s16 diff = coordScore - idScore;

    if (diff == 0)
        return TREE_RARE;
    if (diff < 0)
        diff += 10;
    return diff < 5 ? TREE_GOOD : TREE_POOR;
}

static const struct TreeMon *SelectTreeMon(const struct TreeMon *list)
{
    s16 roll = Random() % 100;
    u32 i;

    for (i = 0; i < TREE_MON_COUNT; i++)
    {
        roll -= list[i].rate;
        if (roll < 0)
            return &list[i];
    }
    return NULL;
}

// Special: sets VAR_RESULT to TRUE and prepares the wild Pokemon (for dowildbattle) if one falls
// out of the tree in front of the player, else FALSE.
void HeadbuttTreeEncounter(void)
{
    const struct HeadbuttMap *hm = GetHeadbuttMap();
    const struct TreeMon *mon = NULL;
    s16 x, y;
    u8 score, chance;

    gSpecialVar_Result = FALSE;
    if (hm == NULL)
        return;
    GetXYCoordsOneStepInFrontOfPlayer(&x, &y);
    score = GetTreeScore(x - MAP_OFFSET, y - MAP_OFFSET);
    chance = score == TREE_RARE ? 8 : score == TREE_GOOD ? 5 : 1;
    if (Random() % 10 >= chance)
        return;
    mon = SelectTreeMon(score == TREE_RARE ? hm->rare : hm->common);
    if (mon == NULL)
        return;
    CreateScriptedWildMon(mon->species, mon->level, ITEM_NONE);
    gSpecialVar_Result = TRUE;
}
