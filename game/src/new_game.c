#include "global.h"
#include "gflib.h"
#include "new_game.h"
#include "random.h"
#include "overworld.h"
#include "constants/maps.h"
#include "load_save.h"
#include "item_menu.h"
#include "tm_case.h"
#include "berry_pouch.h"
#include "quest_log.h"
#include "wild_encounter.h"
#include "event_data.h"
#include "mail_data.h"
#include "play_time.h"
#include "money.h"
#include "battle_records.h"
#include "pokemon_size_record.h"
#include "pokemon_storage_system.h"
#include "roamer.h"
#include "item.h"
#include "player_pc.h"
#include "berry.h"
#include "easy_chat.h"
#include "union_room_chat.h"
#include "mystery_gift.h"
#include "renewable_hidden_items.h"
#include "trainer_tower.h"
#include "script.h"
#include "berry_powder.h"
#include "pokemon_jump.h"
#include "event_scripts.h"
#include "theft.h"
#include "battle_setup.h"
#include "constants/opponents.h"
#ifdef DEBUG_START
#include "pokemon.h"
#include "script_pokemon_util.h"
#include "pokedex.h"
#include "constants/species.h"
#include "constants/moves.h"
#include "constants/flags.h"
#include "constants/vars.h"
#include "constants/items.h"
#include "money.h"
#include "pokemon_storage_system.h"
#include "constants/heal_locations.h"
#endif

// this file's functions
static void ResetMiniGamesResults(void);

// EWRAM vars
EWRAM_DATA bool8 gDifferentSaveFile = FALSE;

void SetTrainerId(u32 trainerId, u8 *dst)
{
    dst[0] = trainerId;
    dst[1] = trainerId >> 8;
    dst[2] = trainerId >> 16;
    dst[3] = trainerId >> 24;
}

void CopyTrainerId(u8 *dst, u8 *src)
{
    s32 i;
    for (i = 0; i < 4; i++)
        dst[i] = src[i];
}

static void InitPlayerTrainerId(void)
{
    u32 trainerId = (Random() << 0x10) | GetGeneratedTrainerIdLower();
    SetTrainerId(trainerId, gSaveBlock2Ptr->playerTrainerId);
}

static void SetDefaultOptions(void)
{
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_MID;
    gSaveBlock2Ptr->optionsWindowFrameType = 0;
    gSaveBlock2Ptr->optionsSound = OPTIONS_SOUND_MONO;
    gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SHIFT;
    gSaveBlock2Ptr->optionsBattleSceneOff = FALSE;
    gSaveBlock2Ptr->regionMapZoom = FALSE;
    gSaveBlock2Ptr->optionsButtonMode = OPTIONS_BUTTON_MODE_HELP;
}

static void ClearPokedexFlags(void)
{
    memset(&gSaveBlock2Ptr->pokedex.owned, 0, sizeof(gSaveBlock2Ptr->pokedex.owned));
    memset(&gSaveBlock2Ptr->pokedex.seen, 0, sizeof(gSaveBlock2Ptr->pokedex.seen));
}

static void ClearBattleTower(void)
{
    CpuFill32(0, &gSaveBlock2Ptr->battleTower, sizeof(gSaveBlock2Ptr->battleTower));
}

static void WarpToPlayersRoom(void)
{
    SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), MAP_NUM(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), -1, 6, 6);
    WarpIntoMap();
}

void Sav2_ClearSetDefault(void)
{
    ClearSav2();
    SetDefaultOptions();
}

void ResetMenuAndMonGlobals(void)
{
    gDifferentSaveFile = FALSE;
    ZeroPlayerPartyMons();
    ZeroEnemyPartyMons();
    ResetBagCursorPositions();
    ResetTMCaseCursorPos();
    BerryPouch_CursorResetToTop();
    ResetQuestLog();
    SeedWildEncounterRng(Random());
    ResetSpecialVars();
}

#ifdef DEBUG_START
#define DEBUG_OWNED_COUNT 80

static EWRAM_DATA enum DebugScenario sNextScenario = DEBUG_SCENARIO_DEFAULT;

void DebugQueueScenario(enum DebugScenario scenario)
{
    sNextScenario = scenario;
}

// The Send-off's test team (ADR 0006): the party the Theft takes in every debug
// start. A real playthrough uses the player's own team; nothing may assume this one.
// One nickname (BLAZE) is enough to show that nicknames survive the Theft.
struct DebugMon
{
    u16 species;
    u8 level;
    u8 nickname[POKEMON_NAME_LENGTH + 1];
    u16 moves[MAX_MON_MOVES];
};

static const struct DebugMon sDebugParty[PARTY_SIZE] = {
    {SPECIES_CHARIZARD, 74, _("BLAZE"),  {MOVE_FLAMETHROWER, MOVE_DRAGON_CLAW, MOVE_EARTHQUAKE, MOVE_AERIAL_ACE}},
    {SPECIES_LAPRAS,    70, _(""), {MOVE_SURF, MOVE_ICE_BEAM, MOVE_THUNDERBOLT, MOVE_CONFUSE_RAY}},
    {SPECIES_SNORLAX,   69, _(""),  {MOVE_BODY_SLAM, MOVE_HYPER_BEAM, MOVE_SHADOW_BALL, MOVE_REST}},
    {SPECIES_JOLTEON,   68, _(""), {MOVE_THUNDERBOLT, MOVE_PIN_MISSILE, MOVE_DOUBLE_KICK, MOVE_QUICK_ATTACK}},
    {SPECIES_NIDOKING,  68, _(""),    {MOVE_MEGAHORN, MOVE_ICE_BEAM, MOVE_THUNDERBOLT, MOVE_DOUBLE_KICK}},
    {SPECIES_DRAGONITE, 66, _(""),    {MOVE_OUTRAGE, MOVE_FLY, MOVE_ICE_BEAM, MOVE_THUNDER_WAVE}},
};

static void DebugGiveMon(u16 species, u8 level, const u8 *nickname, const u16 *moves, bool8 shiny)
{
    struct Pokemon mon;
    u32 i;
    u8 ev = 85;
    // Shiny when the personality's halves XOR to the trainer ID's.
    u32 otId = T1_READ_32(gSaveBlock2Ptr->playerTrainerId);
    u32 personality = (otId >> 16) ^ (otId & 0xFFFF);

    CreateMon(&mon, species, level, 31, shiny, personality, OT_ID_PLAYER_ID, 0);
    if (nickname != NULL)
        SetMonData(&mon, MON_DATA_NICKNAME, nickname);
    for (i = 0; moves != NULL && i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(&mon, moves[i], i);
    // Trained like a team that was played with: by these levels a POKeMON has long reached the
    // 510-EV cap, spread over what it happened to fight (85 in each stat here).
    for (i = 0; i < NUM_STATS; i++)
        SetMonData(&mon, MON_DATA_HP_EV + i, &ev);
    CalculateMonStats(&mon);
    GiveMonToPlayer(&mon);
}

static void DebugSetUpKantoChampion(void)
{
    u16 i;

    // Story progress
    FlagSet(FLAG_SYS_POKEMON_GET);
    FlagSet(FLAG_SYS_POKEDEX_GET);
    FlagSet(FLAG_SYS_B_DASH);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    FlagSet(FLAG_SYS_CAN_LINK_WITH_RS);
    FlagSet(FLAG_BEAT_ELITE_FOUR_REMATCH);
    EnableNationalPokedex();
    for (i = FLAG_BADGE01_GET; i <= FLAG_BADGE08_GET; i++)
        FlagSet(i);
    // what a player with these badges has done: the roads and the two locked Gyms are open
    FlagSet(FLAG_BEAT_RIVAL_IN_OAKS_LAB);   // or MOM says OAK is looking for the player
    VarSet(VAR_MAP_SCENE_VIRIDIAN_CITY_OLD_MAN, 2);
    FlagSet(FLAG_FOUND_BOTH_VERMILION_GYM_SWITCHES);
    FlagSet(FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY);
    for (i = FLAG_WORLD_MAP_PALLET_TOWN; i <= FLAG_WORLD_MAP_SAFFRON_CITY; i++)
        FlagSet(i);

    // Saffron City as it is once Silph Co is freed: its people back, the Rockets gone
    FlagSet(FLAG_HIDE_SAFFRON_ROCKETS);
    FlagClear(FLAG_HIDE_SAFFRON_CIVILIANS);

    // MT. MOON's two fossils taken (the player has the DOME FOSSIL), MR. FUJI and the Rockets gone from the tower
    FlagSet(FLAG_GOT_DOME_FOSSIL);
    FlagSet(FLAG_GOT_FOSSIL_FROM_MT_MOON);
    FlagSet(FLAG_HIDE_DOME_FOSSIL);
    FlagSet(FLAG_HIDE_HELIX_FOSSIL);
    FlagSet(FLAG_HIDE_TOWER_FUJI);
    FlagSet(FLAG_HIDE_TOWER_ROCKET_1);
    FlagSet(FLAG_HIDE_TOWER_ROCKET_2);
    FlagSet(FLAG_HIDE_TOWER_ROCKET_3);

    // The S.S. ANNE has sailed, as in every finished KANTO: nobody at VERMILION's pier speaks of her as in port
    VarSet(VAR_MAP_SCENE_VERMILION_CITY, 3);

    // Pallet Town and Oak's lab as they are after the National Dex scene
    VarSet(VAR_MAP_SCENE_PALLET_TOWN_OAK, 3);
    VarSet(VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 9);
    FlagClear(FLAG_HIDE_OAK_IN_HIS_LAB);
    FlagSet(FLAG_HIDE_OAK_IN_PALLET_TOWN);
    FlagSet(FLAG_HIDE_RIVAL_IN_LAB);
    FlagSet(FLAG_HIDE_BULBASAUR_BALL);
    FlagSet(FLAG_HIDE_SQUIRTLE_BALL);
    FlagSet(FLAG_HIDE_CHARMANDER_BALL);
    FlagSet(FLAG_HIDE_POKEDEX);

    for (i = 1; i <= DEBUG_OWNED_COUNT; i++)
    {
        GetSetPokedexFlag(i, FLAG_SET_SEEN);
        GetSetPokedexFlag(i, FLAG_SET_CAUGHT);
    }

    for (i = 0; i < PARTY_SIZE; i++)
        DebugGiveMon(sDebugParty[i].species, sDebugParty[i].level,
                     sDebugParty[i].nickname[0] != EOS ? sDebugParty[i].nickname : NULL, sDebugParty[i].moves, FALSE);
}

static void DebugSetUpSummons(bool8 sendOff)
{
    u16 i;
    struct Pokemon mon;

    // Things for the Theft to take: items, money, and boxed Pokemon
    // scattered across boxes so that compaction can be checked.
    static const u16 sBoxed[][3] = { // species, box, slot
        {SPECIES_PIDGEY, 0, 4}, {SPECIES_RATTATA, 2, 7}, {SPECIES_ZUBAT, 5, 29},
    };
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    if (sendOff)
    {
        FlagSet(FLAG_RECEIVED_JOHTO_SUMMONS);
        FlagClear(FLAG_HIDE_VERMILION_CITY_PROF_OAK);
        // Options that let a test get through the battle by pressing A only.
        gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;
        gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
    }
    AddBagItem(ITEM_POTION, 5);
    AddBagItem(ITEM_ULTRA_BALL, 10);
    AddBagItem(ITEM_BICYCLE, 1);
    SetMoney(&gSaveBlock1Ptr->money, 50000);
    for (i = 0; i < ARRAY_COUNT(sBoxed); i++)
    {
        CreateMon(&mon, sBoxed[i][0], 5, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        gPokemonStoragePtr->boxes[sBoxed[i][1]][sBoxed[i][2]] = mon.box;
    }
    if (sendOff)
        SetWarpDestination(MAP_GROUP(MAP_VERMILION_CITY), MAP_NUM(MAP_VERMILION_CITY), WARP_ID_NONE, 24, 30);
    else
    {
        // As when the game is continued after the rematch's credits: outside the player's house,
        // OAK about to walk up (the Champion's room sets this once the rematch is won).
        VarSet(VAR_MAP_SCENE_PALLET_TOWN_OAK, 4);
        SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN), MAP_NUM(MAP_PALLET_TOWN), WARP_ID_NONE, 6, 8);
    }
    WarpIntoMap();
}

static void DebugFinishAzaleaTown(void)
{
    // Slowpoke Well cleared (as SlowpokeWell_B1F's ending does)
    FlagSet(FLAG_HIDE_SLOWPOKE_WELL_ROCKETS);
    FlagSet(FLAG_HIDE_SLOWPOKE_WELL_KURT);
    FlagSet(FLAG_HIDE_SLOWPOKE_WELL_GOLD);
    FlagSet(FLAG_HIDE_AZALEA_TOWN_WELL_GUARD);
    FlagSet(FLAG_HIDE_AZALEA_TOWN_ROCKETS);
    FlagClear(FLAG_HIDE_KURTS_HOUSE_KURT);
    FlagClear(FLAG_HIDE_KURTS_HOUSE_SLOWPOKE);
    FlagSet(FLAG_GOT_BALL_FROM_KURT);
    VarSet(VAR_MAP_SCENE_SLOWPOKE_WELL_B1F, 1);
    SetTrainerFlag(TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL);
    // Bugsy and his Gym
    FlagSet(FLAG_JOHTO_BADGE02_GET);
    FlagSet(FLAG_GOT_TM_FROM_BUGSY);
    SetTrainerFlag(TRAINER_LEADER_BUGSY);
    SetTrainerFlag(TRAINER_TWINS_AMY_AND_MAY);
    SetTrainerFlag(TRAINER_BUG_CATCHER_BENNY);
    SetTrainerFlag(TRAINER_BUG_CATCHER_AL);
    SetTrainerFlag(TRAINER_BUG_CATCHER_JOSH);
    // Silver fought at the west exit
    VarSet(VAR_MAP_SCENE_AZALEA_TOWN, 4);
}

// SCENARIO: RECLAMATION, or a later start with the story finished (MAGNET TRAIN, RAINBOW WING, HO-OH, CELEBI, MASTERS).
static void DebugSetUpReclamation(enum DebugScenario scenario)
{
    u16 i;
    struct Pokemon mon;

    // As just before the Reclamation (ADR 0006): the test team stolen with a
    // bag, money and boxed Pokemon to return, the Johto test team, eight
    // Johto badges, the Johto League won and LANCE's lead heard. Max waits in
    // GIOVANNI's office in the hideout; the player stands below its door.
    static const u16 sBoxed[] = {SPECIES_PIDGEY, SPECIES_RATTATA, SPECIES_ZUBAT};
    static const u16 sTyphlosionMoves[] = {MOVE_FLAMETHROWER, MOVE_EARTHQUAKE, MOVE_QUICK_ATTACK, MOVE_CUT};
    static const u16 sAmpharosMoves[] = {MOVE_THUNDERBOLT, MOVE_FLASH, MOVE_LIGHT_SCREEN, MOVE_THUNDER_WAVE};
    static const u16 sGyaradosMoves[] = {MOVE_WATERFALL, MOVE_ICE_BEAM, MOVE_SURF, MOVE_WHIRLPOOL};
    static const u16 sPiloswineMoves[] = {MOVE_EARTHQUAKE, MOVE_ICE_BEAM, MOVE_TAKE_DOWN, MOVE_MIST};
    static const u16 sSudowoodoMoves[] = {MOVE_ROCK_SLIDE, MOVE_STRENGTH, MOVE_LOW_KICK, MOVE_ROCK_SMASH};
    static const u16 sNoctowlMoves[] = {MOVE_PSYCHIC, MOVE_HYPNOSIS, MOVE_FLY, MOVE_AERIAL_ACE};

    FlagSet(FLAG_RECEIVED_JOHTO_SUMMONS);
    AddBagItem(ITEM_POTION, 5);
    AddBagItem(ITEM_ULTRA_BALL, 10);
    AddBagItem(ITEM_ORAN_BERRY, 3);
    AddBagItem(ITEM_TM26, 1);
    AddBagItem(ITEM_BICYCLE, 1); // a key item: the Theft leaves it
    SetMoney(&gSaveBlock1Ptr->money, 50000);
    for (i = 0; i < ARRAY_COUNT(sBoxed); i++)
    {
        CreateMon(&mon, sBoxed[i], 5, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        gPokemonStoragePtr->boxes[0][i] = mon.box;
    }
    TheftTakeEverything();

    DebugGiveMon(SPECIES_TYPHLOSION, 64, NULL, sTyphlosionMoves, FALSE);
    DebugGiveMon(SPECIES_AMPHAROS, 61, NULL, sAmpharosMoves, FALSE);
    DebugGiveMon(SPECIES_GYARADOS, 60, NULL, sGyaradosMoves, TRUE); // the RED GYARADOS
    DebugGiveMon(SPECIES_PILOSWINE, 59, NULL, sPiloswineMoves, FALSE);
    DebugGiveMon(SPECIES_SUDOWOODO, 58, NULL, sSudowoodoMoves, FALSE);
    DebugGiveMon(SPECIES_NOCTOWL, 57, NULL, sNoctowlMoves, FALSE);
    FlagSet(FLAG_SYS_POKEMON_GET);
    AddBagItem(ITEM_HYPER_POTION, 10);
    AddBagItem(ITEM_FULL_RESTORE, 5);
    AddBagItem(ITEM_REVIVE, 5);
    for (i = FLAG_JOHTO_BADGE01_GET; i <= FLAG_JOHTO_BADGE08_GET; i++)
        FlagSet(i);
    // These late checkpoints are for testing the whole Johto map.
    for (i = ITEM_HM01; i <= ITEM_HM09; i++)
        AddBagItem(i, 1);
    for (i = FLAG_WORLD_MAP_NEW_BARK_TOWN; i <= FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO; i++)
        FlagSet(i);
    SetLastHealLocationWarp(HEAL_LOCATION_MAHOGANY_TOWN);
    FlagSet(FLAG_BEAT_JOHTO_LEAGUE);
    VarSet(VAR_RECLAMATION_SCENE, 2);
    FlagSet(FLAG_UNCOVERED_MAHOGANY_MART_STAIRS);
    VarSet(VAR_MAP_SCENE_MAHOGANY_MART, 2);
    FlagSet(FLAG_HIDE_MAHOGANY_MART_LANCE);
    VarSet(VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F, 3);
    VarSet(VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 3);
    FlagSet(FLAG_CLEARED_ROCKET_HIDEOUT);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_DRAGONITE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_EXECUTIVE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE);
    FlagSet(FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE);
    FlagSet(FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER);
    SetWarpDestination(MAP_GROUP(MAP_TEAM_ROCKET_BASE_B3F), MAP_NUM(MAP_TEAM_ROCKET_BASE_B3F), WARP_ID_NONE, 10, 10);
    if (scenario != DEBUG_SCENARIO_RECLAMATION)
    {
        // The Reclamation won, home by DRAGONITE, the credits rolled, MOM seen: outside GOLDENROD's station
        TheftReturnEverything();
        FlagSet(FLAG_HIDE_KANTO_BLOCKERS);
        VarSet(VAR_KANTO_OPEN, 1);
        VarSet(VAR_RECLAMATION_SCENE, 7);
        SetLastHealLocationWarp(HEAL_LOCATION_GOLDENROD_CITY);
        SetWarpDestination(MAP_GROUP(MAP_GOLDENROD_CITY), MAP_NUM(MAP_GOLDENROD_CITY), WARP_ID_NONE, 11, 16);
    }
    if (scenario == DEBUG_SCENARIO_RAINBOW_WING)
    {
        VarSet(VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 9);
        FlagClear(FLAG_HIDE_OAK_IN_HIS_LAB);
        SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
        SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB), MAP_NUM(MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB), WARP_ID_NONE, 6, 5);
    }
    if (scenario >= DEBUG_SCENARIO_RAINBOW_WING)
    {
        AddBagItem(ITEM_CLEAR_BELL, 1);
        AddBagItem(ITEM_ULTRA_BALL, 30);
        FlagSet(FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER);
        FlagSet(FLAG_FOUGHT_SUICUNE);
        VarSet(VAR_MAP_SCENE_TIN_TOWER_1F, 1);
    }
    if (scenario >= DEBUG_SCENARIO_HO_OH)
    {
        AddBagItem(ITEM_RAINBOW_WING, 1);
        FlagSet(FLAG_RECEIVED_RAINBOW_WING);
        SetLastHealLocationWarp(HEAL_LOCATION_ECRUTEAK_CITY);
        SetWarpDestination(MAP_GROUP(MAP_ECRUTEAK_CITY), MAP_NUM(MAP_ECRUTEAK_CITY), WARP_ID_NONE, 36, 7);
    }
    if (scenario == DEBUG_SCENARIO_CELEBI)
    {
        DebugFinishAzaleaTown();
        FlagSet(FLAG_HERDED_FARFETCHD);
        FlagSet(FLAG_GOT_HM01_FROM_CHARCOAL_MASTER);
        FlagSet(FLAG_MET_ERIKA_IN_ILEX_FOREST);
        SetLastHealLocationWarp(HEAL_LOCATION_GOLDENROD_CITY);
        SetWarpDestination(MAP_GROUP(MAP_GOLDENROD_CITY), MAP_NUM(MAP_GOLDENROD_CITY), WARP_ID_NONE, 15, 31);
    }
    if (scenario >= DEBUG_SCENARIO_MASTERS_LEAGUE)
    {
        // JOHTO's Leaders beaten and their TMs given, as in every real game by now: they offer battles again
        static const u16 sJohtoLeaders[][2] = {
            {TRAINER_LEADER_FALKNER, FLAG_GOT_TM_FROM_FALKNER},
            {TRAINER_LEADER_BUGSY, FLAG_GOT_TM_FROM_BUGSY},
            {TRAINER_LEADER_WHITNEY, FLAG_GOT_TM45_FROM_WHITNEY},
            {TRAINER_LEADER_MORTY, FLAG_GOT_TM30_FROM_MORTY},
            {TRAINER_LEADER_CHUCK, FLAG_GOT_TM01_FROM_CHUCK},
            {TRAINER_LEADER_JASMINE, FLAG_GOT_TM23_FROM_JASMINE},
            {TRAINER_LEADER_PRYCE, FLAG_GOT_TM13_FROM_PRYCE},
            {TRAINER_LEADER_CLAIR, FLAG_GOT_TM02_FROM_CLAIR},
        };

        for (i = 0; i < ARRAY_COUNT(sJohtoLeaders); i++)
        {
            SetTrainerFlag(sJohtoLeaders[i][0]);
            FlagSet(sJohtoLeaders[i][1]);
        }
        VarSet(VAR_MAP_SCENE_GOLDENROD_GYM, 2);
        FlagSet(FLAG_HIDE_CIANWOOD_GYM_BOULDER);
        FlagClear(FLAG_HIDE_OLIVINE_GYM_JASMINE);
        FlagSet(FLAG_HIDE_OLIVINE_LIGHTHOUSE_JASMINE);
    }
    if (scenario == DEBUG_SCENARIO_MASTERS_LEAGUE)
    {
        SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
        SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PLAYERS_HOUSE_1F), MAP_NUM(MAP_PALLET_TOWN_PLAYERS_HOUSE_1F), WARP_ID_NONE, 4, 7);
    }
    if (scenario >= DEBUG_SCENARIO_MASTERS_ELITE_FOUR)
    {
        // All eight Leaders beaten, the team at level 85, beside the League's attendant.
        for (i = TRAINER_LEADER_BROCK_MASTERS; i <= TRAINER_LEADER_GIOVANNI_MASTERS; i++)
            SetTrainerFlag(i);
        for (i = 0; i < gPlayerPartyCount; i++)
        {
            u32 exp = gExperienceTables[gSpeciesInfo[GetMonData(&gPlayerParty[i], MON_DATA_SPECIES)].growthRate][scenario >= DEBUG_SCENARIO_MT_SILVER ? 95 : 85];
            SetMonData(&gPlayerParty[i], MON_DATA_EXP, &exp);
            CalculateMonStats(&gPlayerParty[i]);
        }
        HealPlayerParty();
        VarSet(VAR_MASTERS_LEAGUE, 3);
        SetLastHealLocationWarp(HEAL_LOCATION_INDIGO_PLATEAU);
        SetWarpDestination(MAP_GROUP(MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F), MAP_NUM(MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F), WARP_ID_NONE, 4, 6);
    }
    if (scenario == DEBUG_SCENARIO_MT_SILVER)
    {
        // GOLD beaten as CHAMPION, the team at level 95, in the League's gate by the door to MT. SILVER
        VarSet(VAR_MASTERS_LEAGUE, 4);
        VarSet(VAR_MAP_SCENE_VICTORY_ROAD_GATE, 1);
        SetWarpDestination(MAP_GROUP(MAP_VICTORY_ROAD_GATE), MAP_NUM(MAP_VICTORY_ROAD_GATE), WARP_ID_NONE, 3, 6);
    }
    if (scenario == DEBUG_SCENARIO_OAK)
    {
        // POKeMON MASTER, in front of OAK
        VarSet(VAR_MASTERS_LEAGUE, 6);
        VarSet(VAR_MAP_SCENE_MT_SILVER, 4);
        VarSet(VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 9);
        FlagClear(FLAG_HIDE_OAK_IN_HIS_LAB);
        SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
        SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB), MAP_NUM(MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB), WARP_ID_NONE, 6, 4);
    }
    WarpIntoMap();
}

// Starts are ordered by story progress for DebugSetUpJohtoStory.
enum DebugJohtoStart
{
    DEBUG_JOHTO_AZALEA_TOWN,
    DEBUG_JOHTO_ILEX_FOREST,
    DEBUG_JOHTO_ROUTE_34,
    DEBUG_JOHTO_ROUTE_37,
    DEBUG_JOHTO_ECRUTEAK_GYM,
    DEBUG_JOHTO_ROUTE_38,
    DEBUG_JOHTO_MT_MORTAR,
    DEBUG_JOHTO_ROUTE_40,
    DEBUG_JOHTO_DARK_CAVE,
    DEBUG_JOHTO_OLIVINE_GYM,
    DEBUG_JOHTO_ROUTE_42,
    DEBUG_JOHTO_MAHOGANY,
    DEBUG_JOHTO_MAHOGANY_GYM,
    DEBUG_JOHTO_RADIO_TOWER,
    DEBUG_JOHTO_WHIRL_ISLANDS,
    DEBUG_JOHTO_TIN_TOWER,
    DEBUG_JOHTO_ICE_PATH,
    DEBUG_JOHTO_BLACKTHORN,
    DEBUG_JOHTO_ROUTE_45,
    DEBUG_JOHTO_ROUTE_27,
    DEBUG_JOHTO_VICTORY_ROAD,
    DEBUG_JOHTO_LEAGUE,
};

static void DebugSetUpJohtoParty(enum DebugJohtoStart start)
{
    struct Pokemon mon;
    u8 bonus;

    switch (start)
    {
    case DEBUG_JOHTO_LEAGUE:
    case DEBUG_JOHTO_VICTORY_ROAD:
    case DEBUG_JOHTO_ROUTE_27:
    case DEBUG_JOHTO_ROUTE_45:
    case DEBUG_JOHTO_BLACKTHORN:
    case DEBUG_JOHTO_ICE_PATH:
    case DEBUG_JOHTO_TIN_TOWER:
    case DEBUG_JOHTO_WHIRL_ISLANDS:
    case DEBUG_JOHTO_RADIO_TOWER:
        // As after Pryce: about the Radio Tower's Rockets (Crystal +16, 37-43), its executives (44-48)
        // and Silver (44-47). TYPHLOSION cuts, POLIWRATH surfs. Blackthorn's team is four levels higher:
        // after Route 44 (46-50) and the Ice Path, ready for Clair (50-53). Route 27's is six higher:
        // after Clair, for the road to the League (49-55), and POLIWRATH climbs waterfalls.
        // Victory Road's is eight higher (54-57), for its trainers (54-56) and GOLD (54-57).
        // The League's is ten higher (56-59), for Will (54-57) to Champion SILVER (59-63).
        bonus = (start >= DEBUG_JOHTO_LEAGUE) ? 10 : (start >= DEBUG_JOHTO_VICTORY_ROAD) ? 8 : (start >= DEBUG_JOHTO_ROUTE_27) ? 6 : (start >= DEBUG_JOHTO_BLACKTHORN) ? 4 : 0;
        CreateMon(&mon, SPECIES_TYPHLOSION, 49 + bonus, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_CUT, 3);
        if (start >= DEBUG_JOHTO_ROUTE_27)
        {
            u8 friendship = MAX_FRIENDSHIP;    // the Sandstorm house on Route 27 gives its TM for a trusting lead
            SetMonData(&mon, MON_DATA_FRIENDSHIP, &friendship);
        }
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOT, 47 + bonus, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_FLY, 3); // HM02 is Chuck's wife's
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_AMPHAROS, 47 + bonus, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_POLIWRATH, 46 + bonus, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_SURF, 2);
        SetMonMoveSlot(&mon, MOVE_STRENGTH, 3);
        if (start >= DEBUG_JOHTO_WHIRL_ISLANDS)
            SetMonMoveSlot(&mon, MOVE_WHIRLPOOL, 1);
        if (start >= DEBUG_JOHTO_ROUTE_27)
            SetMonMoveSlot(&mon, MOVE_WATERFALL, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PILOSWINE, 46 + bonus, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        if (start >= DEBUG_JOHTO_ICE_PATH)
            SetMonMoveSlot(&mon, MOVE_ROCK_SMASH, 3);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_MAHOGANY_GYM:
    case DEBUG_JOHTO_MAHOGANY:
        // As after the Lake of Rage: about the hideout's Rockets (Crystal +15, 31-38), its executives
        // (40-44) and Pryce (42-45). POLIWRATH surfs and is the Water-type for HM09.
        CreateMon(&mon, SPECIES_TYPHLOSION, 46, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_CUT, 3);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOT, 44, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_FLY, 3); // HM02 is Chuck's wife's
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_AMPHAROS, 44, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_POLIWRATH, 43, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_SURF, 2);
        SetMonMoveSlot(&mon, MOVE_STRENGTH, 3);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_ROUTE_42:
        // As after Jasmine: about Route 42's and 43's trainers (Crystal +15, 38-42) and the RED
        // GYARADOS (42). TYPHLOSION cuts, POLIWRATH surfs.
        CreateMon(&mon, SPECIES_TYPHLOSION, 44, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_CUT, 3);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOT, 42, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_FLY, 3); // HM02 is Chuck's wife's
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_AMPHAROS, 42, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_POLIWRATH, 41, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_SURF, 2);
        SetMonMoveSlot(&mon, MOVE_STRENGTH, 3);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_OLIVINE_GYM:
        // As after Cianwood and Chuck: about Jasmine's levels (39-42).
        CreateMon(&mon, SPECIES_TYPHLOSION, 40, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOT, 38, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_FLY, 3); // HM02 is Chuck's wife's
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_AMPHAROS, 38, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_POLIWHIRL, 37, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_SURF, 2);
        SetMonMoveSlot(&mon, MOVE_STRENGTH, 3);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_ROUTE_40:
    case DEBUG_JOHTO_DARK_CAVE:
        // As after Olivine: about Route 40's swimmers (Crystal +14, 34-36); POLIWHIRL surfs.
        CreateMon(&mon, SPECIES_QUILAVA, 35, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 34, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_FLAAFFY, 33, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_POLIWHIRL, 32, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        SetMonMoveSlot(&mon, MOVE_SURF, 2);
        SetMonMoveSlot(&mon, MOVE_STRENGTH, 3);
        if (start == DEBUG_JOHTO_DARK_CAVE)
            SetMonMoveSlot(&mon, MOVE_ROCK_SMASH, 1);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_MT_MORTAR:
    case DEBUG_JOHTO_ROUTE_38:
        // As after Morty: about the Lighthouse trainers' levels (Crystal +10) and Gold's (30-33).
        CreateMon(&mon, SPECIES_QUILAVA, 33, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 31, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_FLAAFFY, 30, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_ECRUTEAK_GYM:
        // As after the Burned Tower: a few levels from Route 37, Silver and its wild POKEMON.
        CreateMon(&mon, SPECIES_QUILAVA, 30, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 28, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_FLAAFFY, 27, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_ROUTE_37:
        // As after Goldenrod and Route 36: Whitney beaten, the Sudowoodo cleared.
        CreateMon(&mon, SPECIES_QUILAVA, 27, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 26, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_FLAAFFY, 25, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_ROUTE_34:
    case DEBUG_JOHTO_ILEX_FOREST:
        // As after Azalea: the well cleared, Bugsy and Silver beaten.
        CreateMon(&mon, SPECIES_QUILAVA, 22, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 21, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_FLAAFFY, 20, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        break;
    case DEBUG_JOHTO_AZALEA_TOWN:
        // As on arriving from Route 33: Cyndaquil chosen, Falkner and Gold beaten.
        CreateMon(&mon, SPECIES_QUILAVA, 18, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_PIDGEOTTO, 18, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        CreateMon(&mon, SPECIES_MAREEP, 16, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        GiveMonToPlayer(&mon);
        break;
    }
}

static void DebugSetUpJohtoStory(enum DebugJohtoStart start)
{
    FlagSet(FLAG_SYS_POKEMON_GET);
    AddBagItem(ITEM_POKE_BALL, 10);
    AddBagItem(ITEM_POTION, 5);
    AddBagItem(ITEM_SUPER_POTION, 5);
    VarSet(VAR_JOHTO_STARTER, 0);
    FlagSet(FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL);
    FlagSet(FLAG_HIDE_ELMS_LAB_TOTODILE_BALL);
    FlagSet(FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL);
    FlagSet(FLAG_HIDE_GOLD_AT_HOME);
    FlagSet(FLAG_HIDE_NEW_BARK_TOWN_SILVER);
    VarSet(VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 5);
    VarSet(VAR_MAP_SCENE_CHERRYGROVE_CITY, 2);
    FlagSet(FLAG_JOHTO_BADGE01_GET);
    FlagSet(FLAG_GOT_TM_FROM_FALKNER);
    AddBagItem(ITEM_EXP_SHARE, 1);                 // both of ELM's gifts count as given: no EGG in these teams
    FlagSet(FLAG_GOT_TOGEPI_EGG_FROM_ELM);
    FlagSet(FLAG_GOT_EXP_SHARE_IN_AZALEA);
    VarSet(VAR_MAP_SCENE_VIOLET_CITY, 3);
    FlagSet(FLAG_HIDE_SPROUT_TOWER_SILVER);
    VarSet(VAR_MAP_SCENE_SPROUT_TOWER_3F, 1);
    FlagSet(FLAG_WORLD_MAP_NEW_BARK_TOWN);
    FlagSet(FLAG_WORLD_MAP_CHERRYGROVE_CITY);
    FlagSet(FLAG_WORLD_MAP_VIOLET_CITY);
    FlagSet(FLAG_WORLD_MAP_AZALEA_TOWN);

    if (start < DEBUG_JOHTO_ILEX_FOREST)
        return;

    DebugFinishAzaleaTown();

    if (start < DEBUG_JOHTO_ROUTE_37)
        return;

    // Whitney and her Gym, Floria and the SQUIRTBOTTLE, the Sudowoodo
    FlagSet(FLAG_WORLD_MAP_GOLDENROD_CITY);
    FlagSet(FLAG_JOHTO_BADGE03_GET);
    FlagSet(FLAG_GOT_TM45_FROM_WHITNEY);
    SetTrainerFlag(TRAINER_LEADER_WHITNEY);
    FlagSet(FLAG_MET_FLORIA);
    FlagSet(FLAG_TALKED_TO_FLORIA_AT_FLOWER_SHOP);
    FlagSet(FLAG_GOT_SQUIRTBOTTLE);
    AddBagItem(ITEM_SQUIRTBOTTLE, 1);
    FlagSet(FLAG_FOUGHT_SUDOWOODO);

    if (start < DEBUG_JOHTO_ECRUTEAK_GYM)
        return;

    // The Burned Tower: Silver beaten (he has Chikorita: VAR_JOHTO_STARTER 0), the beasts gone,
    // so the Gym's old man has left
    FlagSet(FLAG_BEAT_BURNED_TOWER_RIVAL);
    SetTrainerFlag(TRAINER_SILVER_BURNED_TOWER_CHIKORITA);
    FlagSet(FLAG_RELEASED_THE_BEASTS);
    InitRoamer();                    // RAIKOU and ENTEI roam, as after the Burned Tower
    AddBagItem(ITEM_SUPER_POTION, 5);
    AddBagItem(ITEM_AWAKENING, 3);
    FlagSet(FLAG_WORLD_MAP_ECRUTEAK_CITY);

    if (start < DEBUG_JOHTO_ROUTE_38)
        return;

    // Morty beaten: the FOGBADGE and TM30.
    FlagSet(FLAG_JOHTO_BADGE04_GET);
    SetTrainerFlag(TRAINER_LEADER_MORTY);
    FlagSet(FLAG_GOT_TM30_FROM_MORTY);
    AddBagItem(ITEM_TM30, 1);
    AddBagItem(ITEM_ORAN_BERRY, 1); // with Route 38's and 39's, the three for Moomoo

    if (start < DEBUG_JOHTO_ROUTE_40)
        return;

    // Olivine: Silver and Gold met, the HMs, Jasmine waiting for medicine for AMPHY.
    FlagSet(FLAG_GOT_HM03_FROM_DANCE_THEATER);
    AddBagItem(ITEM_HM03, 1);
    FlagSet(FLAG_GOT_HM04_IN_OLIVINE_CAFE);
    AddBagItem(ITEM_HM04, 1);
    FlagSet(FLAG_HIDE_OLIVINE_CITY_SILVER);
    VarSet(VAR_MAP_SCENE_OLIVINE_CITY, 1);
    FlagSet(FLAG_HIDE_OLIVINE_CITY_GOLD);
    VarSet(VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD, 1);
    FlagSet(FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS);
    AddBagItem(ITEM_SUPER_POTION, 5);
    FlagSet(FLAG_WORLD_MAP_OLIVINE_CITY);

    if (start < DEBUG_JOHTO_OLIVINE_GYM)
        return;

    // Cianwood: Suicune and Eusine seen, the SECRETPOTION used on AMPHY, Chuck beaten.
    FlagSet(FLAG_WORLD_MAP_CIANWOOD_CITY);
    VarSet(VAR_MAP_SCENE_CIANWOOD_CITY, 1);
    FlagSet(FLAG_HIDE_CIANWOOD_CITY_SUICUNE);
    FlagSet(FLAG_HIDE_CIANWOOD_CITY_EUSINE);
    FlagSet(FLAG_GOT_SECRETPOTION);
    FlagSet(FLAG_HEALED_AMPHY);
    FlagSet(FLAG_HIDE_OLIVINE_LIGHTHOUSE_JASMINE);
    FlagClear(FLAG_HIDE_OLIVINE_GYM_JASMINE);
    FlagSet(FLAG_JOHTO_BADGE05_GET);
    SetTrainerFlag(TRAINER_LEADER_CHUCK);
    FlagSet(FLAG_HIDE_CIANWOOD_GYM_BOULDER);
    FlagSet(FLAG_GOT_TM01_FROM_CHUCK);
    AddBagItem(ITEM_TM01, 1);
    FlagSet(FLAG_GOT_HM02_FROM_CHUCKS_WIFE);
    AddBagItem(ITEM_HM02, 1);
    AddBagItem(ITEM_HYPER_POTION, 5);
    AddBagItem(ITEM_FULL_HEAL, 3);

    if (start < DEBUG_JOHTO_ROUTE_42)
        return;

    // Jasmine beaten: the MINERALBADGE and TM23; HM01 (from Ilex Forest) for Route 42's Cut tree.
    FlagSet(FLAG_JOHTO_BADGE06_GET);
    SetTrainerFlag(TRAINER_LEADER_JASMINE);
    FlagSet(FLAG_GOT_TM23_FROM_JASMINE);
    AddBagItem(ITEM_TM23, 1);
    FlagSet(FLAG_GOT_HM01_FROM_CHARCOAL_MASTER);
    AddBagItem(ITEM_HM01, 1);
    AddBagItem(ITEM_ULTRA_BALL, 10);
    SetMoney(&gSaveBlock1Ptr->money, 5000); // enough for Team Rocket's toll, five times over

    if (start < DEBUG_JOHTO_MAHOGANY)
        return;

    // The Lake of Rage: Suicune ran off Route 42, the RED GYARADOS beaten, Lance waits in the shop.
    FlagSet(FLAG_WORLD_MAP_MAHOGANY_TOWN);
    VarSet(VAR_MAP_SCENE_ROUTE42, 1);
    FlagSet(FLAG_HIDE_ROUTE42_SUICUNE);
    FlagSet(FLAG_SAW_RED_GYARADOS);
    FlagSet(FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS);
    AddBagItem(ITEM_RED_SCALE, 1);
    FlagSet(FLAG_DECIDED_TO_HELP_LANCE);
    FlagSet(FLAG_HIDE_LAKE_OF_RAGE_LANCE);
    VarSet(VAR_MAP_SCENE_MAHOGANY_MART, 1);
    AddBagItem(ITEM_FULL_RESTORE, 3);

    if (start < DEBUG_JOHTO_MAHOGANY_GYM)
        return;

    // The hideout cleared (Lance gone, HM09): the way into Pryce's Gym is free.
    FlagSet(FLAG_UNCOVERED_MAHOGANY_MART_STAIRS);
    VarSet(VAR_MAP_SCENE_MAHOGANY_MART, 2);
    FlagSet(FLAG_HIDE_MAHOGANY_MART_LANCE);
    VarSet(VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F, 3);
    VarSet(VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 3);
    FlagSet(FLAG_HIDE_ROUTE43_GATE_ROCKETS);
    FlagSet(FLAG_CLEARED_ROCKET_HIDEOUT);
    FlagSet(FLAG_HIDE_MAHOGANY_TOWN_FISHER);   // he stood in front of the Gym door, sending the player to the lake
    // the hideout as the player leaves it: nobody left inside, the cameras off, the doors open
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_DRAGONITE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B2F_EXECUTIVE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE);
    FlagSet(FLAG_HIDE_TEAM_ROCKET_BASE_SILVER);
    FlagSet(FLAG_TURNED_OFF_SECURITY_CAMERAS);
    FlagSet(FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE);
    FlagSet(FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER);
    FlagSet(FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_1);
    FlagSet(FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_2);
    FlagSet(FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_3);
    FlagSet(FLAG_GOT_HM09);
    AddBagItem(ITEM_HM09, 1);

    if (start < DEBUG_JOHTO_RADIO_TOWER)
        return;

    // Pryce beaten (GLACIERBADGE, TM13), the broadcast heard.
    FlagSet(FLAG_JOHTO_BADGE07_GET);
    SetTrainerFlag(TRAINER_LEADER_PRYCE);
    FlagSet(FLAG_GOT_TM13_FROM_PRYCE);
    AddBagItem(ITEM_TM13, 1);
    VarSet(VAR_MAP_SCENE_MAHOGANY_TOWN, 2);
    FlagSet(FLAG_RADIO_TOWER_TAKEOVER);
    AddBagItem(ITEM_HYPER_POTION, 5);
    AddBagItem(ITEM_REVIVE, 3);
    SetMoney(&gSaveBlock1Ptr->money, 20000);

    if (start >= DEBUG_JOHTO_TIN_TOWER)
    {
        // The Radio Tower cleared: the Director's Clear Bell and Silver Wing.
        FlagSet(FLAG_CLEARED_RADIO_TOWER);
        VarSet(VAR_MAP_SCENE_RADIO_TOWER_5F, 2);
        AddBagItem(ITEM_CLEAR_BELL, 1);
    }
    if (start >= DEBUG_JOHTO_WHIRL_ISLANDS)
        AddBagItem(ITEM_SILVER_WING, 1);
    if (start >= DEBUG_JOHTO_BLACKTHORN)
        AddBagItem(ITEM_HM07, 1);              // the Ice Path's

    if (start < DEBUG_JOHTO_ROUTE_45)
        return;

    // Clair beaten (her Gym's trainers with her, the old man gone from the Den's door), the elder's
    // test passed: the RISINGBADGE, then TM02 from Clair. The elder's DRATINI is still to collect.
    SetTrainerFlag(TRAINER_LEADER_CLAIR);
    SetTrainerFlag(TRAINER_COOLTRAINER_PAUL_BLACKTHORN);
    SetTrainerFlag(TRAINER_COOLTRAINER_MIKE);
    SetTrainerFlag(TRAINER_COOLTRAINER_CODY);
    SetTrainerFlag(TRAINER_COOLTRAINER_LOLA);
    SetTrainerFlag(TRAINER_COOLTRAINER_FRAN);
    FlagSet(FLAG_HIDE_BLACKTHORN_CITY_GRAMPS);
    VarSet(VAR_MAP_SCENE_DRAGON_SHRINE, 1);
    FlagSet(FLAG_JOHTO_BADGE08_GET);
    FlagSet(FLAG_GOT_TM02_FROM_CLAIR);
    AddBagItem(ITEM_TM02, 1);
}

static void DebugSetUpJohtoStart(enum DebugJohtoStart start)
{
    static const struct
    {
        u16 map;
        s8 x;
        s8 y;
        u8 healLocation;
    } sStarts[] = {
        [DEBUG_JOHTO_AZALEA_TOWN] = { MAP_AZALEA_TOWN, 18, 19, HEAL_LOCATION_AZALEA_TOWN },
        [DEBUG_JOHTO_ILEX_FOREST] = { MAP_AZALEA_TOWN, 6, 12, HEAL_LOCATION_AZALEA_TOWN },
        [DEBUG_JOHTO_ROUTE_34] = { MAP_ROUTE34, 14, 41, HEAL_LOCATION_AZALEA_TOWN },
        [DEBUG_JOHTO_ROUTE_37] = { MAP_ROUTE37, 8, 16, HEAL_LOCATION_GOLDENROD_CITY },
        [DEBUG_JOHTO_ECRUTEAK_GYM] = { MAP_ECRUTEAK_CITY, 7, 28, HEAL_LOCATION_ECRUTEAK_CITY },
        [DEBUG_JOHTO_ROUTE_38] = { MAP_ROUTE38, 31, 8, HEAL_LOCATION_ECRUTEAK_CITY },
        [DEBUG_JOHTO_MT_MORTAR] = { MAP_ROUTE42, 10, 7, HEAL_LOCATION_ECRUTEAK_CITY },
        [DEBUG_JOHTO_ROUTE_40] = { MAP_OLIVINE_CITY, 1, 23, HEAL_LOCATION_OLIVINE_CITY },
        [DEBUG_JOHTO_DARK_CAVE] = { MAP_ROUTE31, 36, 6, HEAL_LOCATION_VIOLET_CITY },
        [DEBUG_JOHTO_OLIVINE_GYM] = { MAP_OLIVINE_CITY, 10, 12, HEAL_LOCATION_OLIVINE_CITY },
        [DEBUG_JOHTO_ROUTE_42] = { MAP_ECRUTEAK_CITY, 38, 26, HEAL_LOCATION_OLIVINE_CITY },
        [DEBUG_JOHTO_MAHOGANY] = { MAP_MAHOGANY_TOWN, 11, 8, HEAL_LOCATION_OLIVINE_CITY },
        [DEBUG_JOHTO_MAHOGANY_GYM] = { MAP_MAHOGANY_TOWN, 6, 14, HEAL_LOCATION_MAHOGANY_TOWN },
        [DEBUG_JOHTO_RADIO_TOWER] = { MAP_GOLDENROD_CITY, 5, 16, HEAL_LOCATION_GOLDENROD_CITY },
        [DEBUG_JOHTO_WHIRL_ISLANDS] = { MAP_CIANWOOD_CITY, 23, 44, HEAL_LOCATION_CIANWOOD_CITY },
        [DEBUG_JOHTO_TIN_TOWER] = { MAP_ECRUTEAK_CITY, 18, 12, HEAL_LOCATION_ECRUTEAK_CITY },
        [DEBUG_JOHTO_ICE_PATH] = { MAP_MAHOGANY_TOWN, 18, 8, HEAL_LOCATION_MAHOGANY_TOWN },
        [DEBUG_JOHTO_BLACKTHORN] = { MAP_BLACKTHORN_CITY, 21, 30, HEAL_LOCATION_BLACKTHORN_CITY },
        [DEBUG_JOHTO_ROUTE_45] = { MAP_BLACKTHORN_CITY, 10, 33, HEAL_LOCATION_BLACKTHORN_CITY },
        [DEBUG_JOHTO_ROUTE_27] = { MAP_NEW_BARK_TOWN, 19, 9, HEAL_LOCATION_NEW_BARK_TOWN },
        [DEBUG_JOHTO_VICTORY_ROAD] = { MAP_ROUTE26, 7, 7, HEAL_LOCATION_NEW_BARK_TOWN },
        [DEBUG_JOHTO_LEAGUE] = { MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F, 4, 4, HEAL_LOCATION_INDIGO_PLATEAU },
    };
    u16 map = sStarts[start].map;

    SetMoney(&gSaveBlock1Ptr->money, 50000);
    FlagSet(FLAG_RECEIVED_JOHTO_SUMMONS);
    TheftTakeEverything();
    DebugSetUpJohtoParty(start);
    DebugSetUpJohtoStory(start);
    if (start == DEBUG_JOHTO_LEAGUE)
    {
        // Through the gate and Victory Road: the badges checked, GOLD beaten (he has TOTODILE), the Plateau reached
        VarSet(VAR_MAP_SCENE_VICTORY_ROAD_GATE, 1);
        VarSet(VAR_MAP_SCENE_VICTORY_ROAD_JOHTO, 1);
        SetTrainerFlag(TRAINER_GOLD_VICTORY_ROAD_TOTODILE);
        FlagSet(FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO);
        AddBagItem(ITEM_FULL_RESTORE, 10);
        AddBagItem(ITEM_REVIVE, 5);
    }
    SetLastHealLocationWarp(sStarts[start].healLocation);
    SetWarpDestination(MAP_GROUP(map), MAP_NUM(map), WARP_ID_NONE, sStarts[start].x, sStarts[start].y);
    WarpIntoMap();
}

// As after Silver's theft was reported: Cyndaquil chosen, Gold has Totodile, Silver has Chikorita,
// the egg is with Elm.
static void DebugSetUpVioletCity(void)
{
    struct Pokemon mon;

    SetMoney(&gSaveBlock1Ptr->money, 50000);
    FlagSet(FLAG_RECEIVED_JOHTO_SUMMONS);
    TheftTakeEverything();
    CreateMon(&mon, SPECIES_CYNDAQUIL, 12, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    GiveMonToPlayer(&mon);
    CreateMon(&mon, SPECIES_PIDGEY, 9, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    GiveMonToPlayer(&mon);
    FlagSet(FLAG_SYS_POKEMON_GET);
    AddBagItem(ITEM_POKE_BALL, 10);
    AddBagItem(ITEM_POTION, 5);
    VarSet(VAR_JOHTO_STARTER, 0);
    FlagSet(FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL);
    FlagSet(FLAG_HIDE_ELMS_LAB_TOTODILE_BALL);
    FlagSet(FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL);
    FlagSet(FLAG_HIDE_GOLD_AT_HOME);
    FlagSet(FLAG_HIDE_NEW_BARK_TOWN_SILVER);
    VarSet(VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 5);
    VarSet(VAR_MAP_SCENE_CHERRYGROVE_CITY, 2);
    SetLastHealLocationWarp(HEAL_LOCATION_VIOLET_CITY);
    SetWarpDestination(MAP_GROUP(MAP_VIOLET_CITY), MAP_NUM(MAP_VIOLET_CITY), WARP_ID_NONE, 31, 31);
    WarpIntoMap();
}

static void DebugResetScenarioData(void)
{
    u8 playerName[PLAYER_NAME_LENGTH + 1];
    u8 gender = gSaveBlock2Ptr->playerGender;

    // Clear the playthrough while keeping the trainer's display name and sprite.
    StringCopy(playerName, gSaveBlock2Ptr->playerName);
    ResetMenuAndMonGlobals();
    Sav2_ClearSetDefault();
    StringCopy(gSaveBlock2Ptr->playerName, playerName);
    gSaveBlock2Ptr->playerGender = gender;
}

// The scenario a debug build opens with: its DEBUG_START_AT_* switch. config.h switches on every
// earlier start along with a later one (BLACKTHORN turns on ICE_PATH, which turns on TIN_TOWER, ...),
// so the latest is tested first.
static enum DebugScenario DebugDefaultScenario(void)
{
#if defined(DEBUG_START_AT_LEAGUE)
    return DEBUG_SCENARIO_LEAGUE;
#elif defined(DEBUG_START_AT_VICTORY_ROAD)
    return DEBUG_SCENARIO_VICTORY_ROAD;
#elif defined(DEBUG_START_AT_ROUTE_27)
    return DEBUG_SCENARIO_ROUTE_27;
#elif defined(DEBUG_START_AT_ROUTE_45)
    return DEBUG_SCENARIO_ROUTE_45;
#elif defined(DEBUG_START_AT_BLACKTHORN)
    return DEBUG_SCENARIO_BLACKTHORN;
#elif defined(DEBUG_START_AT_ICE_PATH)
    return DEBUG_SCENARIO_ICE_PATH;
#elif defined(DEBUG_START_AT_TIN_TOWER)
    return DEBUG_SCENARIO_TIN_TOWER;
#elif defined(DEBUG_START_AT_WHIRL_ISLANDS)
    return DEBUG_SCENARIO_WHIRL_ISLANDS;
#elif defined(DEBUG_START_AT_RADIO_TOWER)
    return DEBUG_SCENARIO_RADIO_TOWER;
#elif defined(DEBUG_START_AT_MAHOGANY_GYM)
    return DEBUG_SCENARIO_MAHOGANY_GYM;
#elif defined(DEBUG_START_AT_MAHOGANY)
    return DEBUG_SCENARIO_MAHOGANY;
#elif defined(DEBUG_START_AT_ROUTE_42)
    return DEBUG_SCENARIO_ROUTE_42;
#elif defined(DEBUG_START_AT_OLIVINE_GYM)
    return DEBUG_SCENARIO_OLIVINE_GYM;
#elif defined(DEBUG_START_AT_DARK_CAVE)
    return DEBUG_SCENARIO_DARK_CAVE;
#elif defined(DEBUG_START_AT_ROUTE_40)
    return DEBUG_SCENARIO_ROUTE_40;
#elif defined(DEBUG_START_AT_MT_MORTAR)
    return DEBUG_SCENARIO_MT_MORTAR;
#elif defined(DEBUG_START_AT_ROUTE_38)
    return DEBUG_SCENARIO_ROUTE_38;
#elif defined(DEBUG_START_AT_ECRUTEAK_GYM)
    return DEBUG_SCENARIO_ECRUTEAK_GYM;
#elif defined(DEBUG_START_AT_ROUTE_37)
    return DEBUG_SCENARIO_ROUTE_37;
#elif defined(DEBUG_START_AT_ROUTE_34)
    return DEBUG_SCENARIO_ROUTE_34;
#elif defined(DEBUG_START_AT_ILEX_FOREST)
    return DEBUG_SCENARIO_ILEX_FOREST;
#elif defined(DEBUG_START_AT_AZALEA_TOWN)
    return DEBUG_SCENARIO_AZALEA_TOWN;
#elif defined(DEBUG_START_AT_VIOLET_CITY)
    return DEBUG_SCENARIO_VIOLET_CITY;
#elif defined(DEBUG_START_AT_SENDOFF)
    return DEBUG_SCENARIO_SENDOFF;
#elif defined(DEBUG_START_AT_OAK)
    return DEBUG_SCENARIO_OAK;
#elif defined(DEBUG_START_AT_MT_SILVER)
    return DEBUG_SCENARIO_MT_SILVER;
#elif defined(DEBUG_START_AT_MASTERS_ELITE_FOUR)
    return DEBUG_SCENARIO_MASTERS_ELITE_FOUR;
#elif defined(DEBUG_START_AT_MASTERS_LEAGUE)
    return DEBUG_SCENARIO_MASTERS_LEAGUE;
#elif defined(DEBUG_START_AT_CELEBI)
    return DEBUG_SCENARIO_CELEBI;
#elif defined(DEBUG_START_AT_HO_OH)
    return DEBUG_SCENARIO_HO_OH;
#elif defined(DEBUG_START_AT_RAINBOW_WING)
    return DEBUG_SCENARIO_RAINBOW_WING;
#elif defined(DEBUG_START_AT_MAGNET_TRAIN)
    return DEBUG_SCENARIO_MAGNET_TRAIN;
#elif defined(DEBUG_START_AT_RECLAMATION)
    return DEBUG_SCENARIO_RECLAMATION;
#else
    return DEBUG_SCENARIO_SUMMONS;
#endif
}

static void DebugSetUpStart(void)
{
    // The Johto starts from Azalea to Blackthorn, in the same order as enum DebugJohtoStart.
    static const u8 sJohtoStarts[DEBUG_SCENARIO_COUNT] = {
        [DEBUG_SCENARIO_AZALEA_TOWN] = DEBUG_JOHTO_AZALEA_TOWN,
        [DEBUG_SCENARIO_ILEX_FOREST] = DEBUG_JOHTO_ILEX_FOREST,
        [DEBUG_SCENARIO_ROUTE_34] = DEBUG_JOHTO_ROUTE_34,
        [DEBUG_SCENARIO_ROUTE_37] = DEBUG_JOHTO_ROUTE_37,
        [DEBUG_SCENARIO_ECRUTEAK_GYM] = DEBUG_JOHTO_ECRUTEAK_GYM,
        [DEBUG_SCENARIO_ROUTE_38] = DEBUG_JOHTO_ROUTE_38,
        [DEBUG_SCENARIO_MT_MORTAR] = DEBUG_JOHTO_MT_MORTAR,
        [DEBUG_SCENARIO_ROUTE_40] = DEBUG_JOHTO_ROUTE_40,
        [DEBUG_SCENARIO_DARK_CAVE] = DEBUG_JOHTO_DARK_CAVE,
        [DEBUG_SCENARIO_OLIVINE_GYM] = DEBUG_JOHTO_OLIVINE_GYM,
        [DEBUG_SCENARIO_ROUTE_42] = DEBUG_JOHTO_ROUTE_42,
        [DEBUG_SCENARIO_MAHOGANY] = DEBUG_JOHTO_MAHOGANY,
        [DEBUG_SCENARIO_MAHOGANY_GYM] = DEBUG_JOHTO_MAHOGANY_GYM,
        [DEBUG_SCENARIO_RADIO_TOWER] = DEBUG_JOHTO_RADIO_TOWER,
        [DEBUG_SCENARIO_WHIRL_ISLANDS] = DEBUG_JOHTO_WHIRL_ISLANDS,
        [DEBUG_SCENARIO_TIN_TOWER] = DEBUG_JOHTO_TIN_TOWER,
        [DEBUG_SCENARIO_ICE_PATH] = DEBUG_JOHTO_ICE_PATH,
        [DEBUG_SCENARIO_BLACKTHORN] = DEBUG_JOHTO_BLACKTHORN,
        [DEBUG_SCENARIO_ROUTE_45] = DEBUG_JOHTO_ROUTE_45,
        [DEBUG_SCENARIO_ROUTE_27] = DEBUG_JOHTO_ROUTE_27,
        [DEBUG_SCENARIO_VICTORY_ROAD] = DEBUG_JOHTO_VICTORY_ROAD,
        [DEBUG_SCENARIO_LEAGUE] = DEBUG_JOHTO_LEAGUE,
    };
    enum DebugScenario scenario = sNextScenario;

    sNextScenario = DEBUG_SCENARIO_DEFAULT;
    if (scenario == DEBUG_SCENARIO_DEFAULT)
        scenario = DebugDefaultScenario();

    DebugSetUpKantoChampion();
    switch (scenario)
    {
    case DEBUG_SCENARIO_SUMMONS:
        DebugSetUpSummons(FALSE);
        break;
    case DEBUG_SCENARIO_SENDOFF:
        DebugSetUpSummons(TRUE);
        break;
    case DEBUG_SCENARIO_VIOLET_CITY:
        DebugSetUpVioletCity();
        break;
    case DEBUG_SCENARIO_RECLAMATION:
    case DEBUG_SCENARIO_MAGNET_TRAIN:
    case DEBUG_SCENARIO_RAINBOW_WING:
    case DEBUG_SCENARIO_HO_OH:
    case DEBUG_SCENARIO_CELEBI:
    case DEBUG_SCENARIO_MASTERS_LEAGUE:
    case DEBUG_SCENARIO_MASTERS_ELITE_FOUR:
    case DEBUG_SCENARIO_MT_SILVER:
    case DEBUG_SCENARIO_OAK:
        DebugSetUpReclamation(scenario);
        break;
    default:
        DebugSetUpJohtoStart(sJohtoStarts[scenario]);
        break;
    }
}
#endif // DEBUG_START

void NewGameInitData(void)
{
    u8 rivalName[PLAYER_NAME_LENGTH + 1];

    StringCopy(rivalName, gSaveBlock1Ptr->rivalName);
#ifdef DEBUG_START
    if (sNextScenario != DEBUG_SCENARIO_DEFAULT)
        DebugResetScenarioData();
#endif
    gDifferentSaveFile = TRUE;
    gSaveBlock2Ptr->encryptionKey = 0;
    ZeroPlayerPartyMons();
    ZeroEnemyPartyMons();
    ClearBattleTower();
    ClearSav1();
    ClearMailData();
    gSaveBlock2Ptr->specialSaveWarpFlags = 0;
    gSaveBlock2Ptr->gcnLinkFlags = 0;
    gSaveBlock2Ptr->unkFlag1 = TRUE;
    gSaveBlock2Ptr->unkFlag2 = FALSE;
    InitPlayerTrainerId();
    PlayTimeCounter_Reset();
    ClearPokedexFlags();
    InitEventData();
    ResetFameChecker();
    SetMoney(&gSaveBlock1Ptr->money, 3000);
    ResetGameStats();
    ClearPlayerLinkBattleRecords();
    InitHeracrossSizeRecord();
    InitMagikarpSizeRecord();
    EnableNationalPokedex_RSE();
    gPlayerPartyCount = 0;
    ZeroPlayerPartyMons();
    ResetPokemonStorageSystem();
    ClearStolenGoods();
    ClearRoamerData();
    gSaveBlock1Ptr->registeredItem = 0;
    ClearBag();
    NewGameInitPCItems();
    ClearEnigmaBerries();
    InitEasyChatPhrases();
    ResetTrainerFanClub();
    UnionRoomChat_InitializeRegisteredTexts();
    ResetMiniGamesResults();
    ClearMysteryGift();
    SetAllRenewableItemFlags();
    WarpToPlayersRoom();
    RunScriptImmediately(EventScript_ResetAllMapFlags);
    StringCopy(gSaveBlock1Ptr->rivalName, rivalName);
    ResetTrainerTowerResults();
#ifdef DEBUG_START
    DebugSetUpStart();
#endif
}

static void ResetMiniGamesResults(void)
{
    CpuFill16(0, &gSaveBlock2Ptr->berryCrush, sizeof(struct BerryCrush));
    SetBerryPowder(&gSaveBlock2Ptr->berryCrush.berryPowderAmount, 0);
    ResetPokemonJumpRecords();
    CpuFill16(0, &gSaveBlock2Ptr->berryPick, sizeof(struct BerryPickingResults));
}
