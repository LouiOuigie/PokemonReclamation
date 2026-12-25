#ifndef GUARD_CONSTANTS_FLAGS_H
#define GUARD_CONSTANTS_FLAGS_H

#include "constants/trainers.h"

// Temporary Flags
// These temporary flags are are cleared every time a map is loaded. They are used
// for things like shortening an NPCs introduction text if the player already spoke
// to them once.
#define TEMP_FLAGS_START 0x0
#define FLAG_TEMP_1      (TEMP_FLAGS_START + 0x01)
#define FLAG_TEMP_2      (TEMP_FLAGS_START + 0x02)
#define FLAG_TEMP_3      (TEMP_FLAGS_START + 0x03)
#define FLAG_TEMP_4      (TEMP_FLAGS_START + 0x04)
#define FLAG_TEMP_5      (TEMP_FLAGS_START + 0x05)
#define FLAG_TEMP_6      (TEMP_FLAGS_START + 0x06)
#define FLAG_TEMP_7      (TEMP_FLAGS_START + 0x07)
#define FLAG_TEMP_8      (TEMP_FLAGS_START + 0x08)
#define FLAG_TEMP_9      (TEMP_FLAGS_START + 0x09)
#define FLAG_TEMP_A      (TEMP_FLAGS_START + 0x0A)
#define FLAG_TEMP_B      (TEMP_FLAGS_START + 0x0B)
#define FLAG_TEMP_C      (TEMP_FLAGS_START + 0x0C)
#define FLAG_TEMP_D      (TEMP_FLAGS_START + 0x0D)
#define FLAG_TEMP_E      (TEMP_FLAGS_START + 0x0E)
#define FLAG_TEMP_F      (TEMP_FLAGS_START + 0x0F)
#define FLAG_TEMP_10     (TEMP_FLAGS_START + 0x10)

// Used for obstacles (e.g. cut trees and rock smash rocks)
#define FLAG_TEMP_11     (TEMP_FLAGS_START + 0x11)
#define FLAG_TEMP_12     (TEMP_FLAGS_START + 0x12)
#define FLAG_TEMP_13     (TEMP_FLAGS_START + 0x13)
#define FLAG_TEMP_14     (TEMP_FLAGS_START + 0x14)
#define FLAG_TEMP_15     (TEMP_FLAGS_START + 0x15)
#define FLAG_TEMP_16     (TEMP_FLAGS_START + 0x16)
#define FLAG_TEMP_17     (TEMP_FLAGS_START + 0x17)
#define FLAG_TEMP_18     (TEMP_FLAGS_START + 0x18)
#define FLAG_TEMP_19     (TEMP_FLAGS_START + 0x19)
#define FLAG_TEMP_1A     (TEMP_FLAGS_START + 0x1A)
#define FLAG_TEMP_1B     (TEMP_FLAGS_START + 0x1B)
#define FLAG_TEMP_1C     (TEMP_FLAGS_START + 0x1C)
#define FLAG_TEMP_1D     (TEMP_FLAGS_START + 0x1D)
#define FLAG_TEMP_1E     (TEMP_FLAGS_START + 0x1E)
#define FLAG_TEMP_1F     (TEMP_FLAGS_START + 0x1F)
#define TEMP_FLAGS_END   FLAG_TEMP_1F

// Debug-start cheats (see src/cheats.c); unused in release builds.
#define FLAG_CHEAT_ONE_HIT_KO    0x020
#define FLAG_CHEAT_NO_DAMAGE     0x021
#define FLAG_CHEAT_MONEY         0x022
#define FLAG_CHEAT_REPEL         0x023
#define FLAG_HIDE_WHIRL_ISLANDS_LUGIA 0x024 // Pokémon Reclamation: caught, or beaten and flown away
#define FLAG_FOUGHT_SUICUNE 0x025 // Pokémon Reclamation: the Tin Tower battle (caught, beaten or run from: it is gone)
#define FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER 0x026 // Pokémon Reclamation: the Wise Trio let the player through
#define FLAG_DID_CHINCHOU_TRADE  0x027 // Pokémon Reclamation

// Hide/show flags
#define FLAG_HIDE_BULBASAUR_BALL                           0x028
#define FLAG_HIDE_SQUIRTLE_BALL                            0x029
#define FLAG_HIDE_CHARMANDER_BALL                          0x02A
#define FLAG_HIDE_OAK_IN_HIS_LAB                           0x02B
#define FLAG_HIDE_OAK_IN_PALLET_TOWN                       0x02C
#define FLAG_HIDE_RIVAL_IN_LAB                             0x02D
#define FLAG_HIDE_PEWTER_CITY_GYM_GUIDE                    0x02E
#define FLAG_HIDE_DOME_FOSSIL                              0x02F
#define FLAG_HIDE_HELIX_FOSSIL                             0x030
#define FLAG_HIDE_NUGGET_BRIDGE_ROCKET                     0x031
#define FLAG_HIDE_BILL_CLEFAIRY                            0x032
#define FLAG_HIDE_BILL_HUMAN_SEA_COTTAGE                   0x033
#define FLAG_HIDE_TOWER_FUJI                               0x034
#define FLAG_HIDE_POKEHOUSE_FUJI                           0x035
#define FLAG_HIDE_LIFT_KEY                                 0x036
#define FLAG_HIDE_SILPH_SCOPE                              0x037
#define FLAG_HIDE_HIDEOUT_GIOVANNI                         0x038
#define FLAG_HIDE_TOWN_MAP                                 0x039
#define FLAG_HIDE_POKEDEX                                  0x03A
#define FLAG_HIDE_CERULEAN_ROCKET                          0x03B
#define FLAG_HIDE_CERULEAN_RIVAL                           0x03C
#define FLAG_HIDE_SS_ANNE_RIVAL                            0x03D
#define FLAG_HIDE_SAFFRON_ROCKETS                          0x03E
#define FLAG_HIDE_SAFFRON_CIVILIANS                        0x03F
#define FLAG_HIDE_SEAFOAM_1F_BOULDER_1                     0x040
#define FLAG_HIDE_SEAFOAM_1F_BOULDER_2                     0x041
#define FLAG_HIDE_SEAFOAM_B1F_BOULDER_1                    0x042
#define FLAG_HIDE_SEAFOAM_B1F_BOULDER_2                    0x043
#define FLAG_HIDE_SEAFOAM_B2F_BOULDER_1                    0x044
#define FLAG_HIDE_SEAFOAM_B2F_BOULDER_2                    0x045
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_1                    0x046
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_2                    0x047
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_3                    0x048
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_4                    0x049
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_5                    0x04A
#define FLAG_HIDE_SEAFOAM_B3F_BOULDER_6                    0x04B
#define FLAG_HIDE_SEAFOAM_B4F_BOULDER_1                    0x04C
#define FLAG_HIDE_SEAFOAM_B4F_BOULDER_2                    0x04D
#define FLAG_HIDE_SILPH_RIVAL                              0x04E
#define FLAG_HIDE_ROUTE_22_RIVAL                           0x04F
#define FLAG_HIDE_PEWTER_MUSEUM_GUIDE                      0x050
#define FLAG_HIDE_TOWER_RIVAL                              0x051
#define FLAG_HIDE_MOLTRES                                  0x052
#define FLAG_HIDE_SILPH_ROCKETS                            0x053
#define FLAG_HIDE_ROUTE_12_SNORLAX                         0x054
#define FLAG_HIDE_VIRIDIAN_GIOVANNI                        0x055
#define FLAG_HIDE_OLD_AMBER                                0x056
#define FLAG_HIDE_EEVEE_BALL                               0x057
#define FLAG_HIDE_VICTORY_ROAD_2F_BOULDER                  0x058
#define FLAG_HIDE_VICTORY_ROAD_3F_BOULDER                  0x059
#define FLAG_HIDE_OAK_IN_CHAMP_ROOM                        0x05A
#define FLAG_HIDE_GAME_CORNER_ROCKET                       0x05B
#define FLAG_HIDE_CERULEAN_CAVE_GUARD                      0x05C
#define FLAG_HIDE_ZAPDOS                                   0x05D
#define FLAG_HIDE_TOWER_ROCKET_1                           0x05E
#define FLAG_HIDE_CELADON_ROCKETS                          0x05F
#define FLAG_HIDE_DOJO_HITMONLEE_BALL                      0x060
#define FLAG_HIDE_DOJO_HITMONCHAN_BALL                     0x061
#define FLAG_HIDE_CINNABAR_BILL                            0x062
#define FLAG_HIDE_UNION_ROOM_PLAYER_1                      0x063
#define FLAG_HIDE_UNION_ROOM_PLAYER_2                      0x064
#define FLAG_HIDE_UNION_ROOM_PLAYER_3                      0x065
#define FLAG_HIDE_UNION_ROOM_PLAYER_4                      0x066
#define FLAG_HIDE_UNION_ROOM_PLAYER_5                      0x067
#define FLAG_HIDE_UNION_ROOM_PLAYER_6                      0x068
#define FLAG_HIDE_UNION_ROOM_PLAYER_7                      0x069
#define FLAG_HIDE_UNION_ROOM_PLAYER_8                      0x06A
#define FLAG_HIDE_CINNABAR_SEAGALLOP                       0x06B
#define FLAG_HIDE_SAFFRON_FAN_CLUB_BLACK_BELT               0x06C
#define FLAG_HIDE_SAFFRON_FAN_CLUB_ROCKER                  0x06D
#define FLAG_HIDE_SAFFRON_FAN_CLUB_WOMAN                   0x06E
#define FLAG_HIDE_SAFFRON_FAN_CLUB_BEAUTY                  0x06F
#define FLAG_HIDE_MG_DELIVERYMEN                           0x070
#define FLAG_HIDE_ONE_ISLAND_BILL                          0x071
#define FLAG_HIDE_ONE_ISLAND_POKECENTER_BILL               0x072
#define FLAG_HIDE_ONE_ISLAND_POKECENTER_CELIO              0x073
#define FLAG_HIDE_TWO_ISLAND_GAME_CORNER_BIKER             0x074
#define FLAG_HIDE_TWO_ISLAND_GAME_CORNER_LOSTELLE          0x075
#define FLAG_HIDE_LOSTELLE_IN_HER_HOME                     0x076
#define FLAG_DID_MUSCLE_TRADE                              0x077 // Pokémon Reclamation
#define FLAG_GOT_UNOWN_PRIZE                               0x078 // Pokémon Reclamation: the Ruins of Alph's prize for all 26 UNOWN
#define FLAG_HIDE_THREE_ISLAND_BIKERS                      0x079
#define FLAG_HIDE_LOSTELLE_IN_BERRY_FOREST                 0x07A
#define FLAG_HIDE_TWO_ISLAND_WOMAN                         0x07B
#define FLAG_HIDE_TWO_ISLAND_BEAUTY                        0x07C
#define FLAG_HIDE_TWO_ISLAND_POKE_MANIAC                   0x07D
#define FLAG_HIDE_THREE_ISLAND_ANTIBIKERS                  0x07E
#define FLAG_0x07F                                         0x07F
#define FLAG_HIDE_ROUTE_16_SNORLAX                         0x080
#define FLAG_HIDE_MEWTWO                                   0x081
#define FLAG_HIDE_ARTICUNO                                 0x082
#define FLAG_HIDE_TOWER_ROCKET_2                           0x083
#define FLAG_HIDE_TOWER_ROCKET_3                           0x084
#define FLAG_HIDE_POWER_PLANT_ELECTRODE_1                  0x085
#define FLAG_HIDE_POWER_PLANT_ELECTRODE_2                  0x086
#define FLAG_HIDE_SS_ANNE                                  0x087
#define FLAG_HIDE_FIVE_ISLAND_ROCKETS                      0x088
#define FLAG_HIDE_MT_EMBER_EXTERIOR_ROCKETS                0x089
#define FLAG_HIDE_RUBY                                     0x08A
#define FLAG_HIDE_ICEFALL_CAVE_LORELEI                     0x08B
#define FLAG_HIDE_LORELEI_IN_HER_HOUSE                     0x08C
#define FLAG_HIDE_ICEFALL_CAVE_ROCKETS                     0x08D
#define FLAG_HIDE_RUIN_VALLEY_SCIENTIST                    0x08E
#define FLAG_HIDE_SAPPHIRE                                 0x08F
#define FLAG_HIDE_DOTTED_HOLE_SCIENTIST                    0x090
#define FLAG_HIDE_THREE_ISLAND_LONE_BIKER                  0x091
#define FLAG_HIDE_PEWTER_CITY_RUNNING_SHOES_GUY            0x092
#define FLAG_HIDE_LOST_CAVE_SELPHY                         0x093
#define FLAG_HIDE_RESORT_GORGEOUS_SELPHY                   0x094
#define FLAG_HIDE_RESORT_GORGEOUS_INSIDE_SELPHY            0x095
#define FLAG_HIDE_SELPHYS_BUTLER                           0x096
#define FLAG_HIDE_FOUR_ISLAND_RIVAL                        0x097
#define FLAG_HIDE_SIX_ISLAND_POKECENTER_RIVAL              0x098
#define FLAG_HIDE_DEOXYS                                   0x099
#define FLAG_HIDE_BIRTH_ISLAND_METEORITE                   0x09A
#define FLAG_HIDE_LUGIA                                    0x09B
#define FLAG_HIDE_HO_OH                                    0x09C
#define FLAG_HIDE_POSTGAME_GOSSIPERS                       0x09D
#define FLAG_HIDE_FAME_CHECKER_ERIKA_JOURNALS              0x09E
#define FLAG_HIDE_FAME_CHECKER_KOGA_JOURNAL                0x09F
#define FLAG_HIDE_FAME_CHECKER_LT_SURGE_JOURNAL            0x0A0
#define FLAG_HIDE_VERMILION_CITY_OAKS_AIDE                 0x0A1
#define FLAG_HIDE_CINNABAR_POKECENTER_BILL                 0x0A2
#define FLAG_HIDE_CREDITS_RIVAL                            0x0A3
#define FLAG_HIDE_CREDITS_OAK                              0x0A4
#define FLAG_HIDE_LORELEI_HOUSE_MEOWTH_DOLL                0x0A5
#define FLAG_HIDE_LORELEI_HOUSE_CHANSEY_DOLL               0x0A6
#define FLAG_HIDE_LORELEIS_HOUSE_NIDORAN_F_DOLL            0x0A7
#define FLAG_HIDE_LORELEI_HOUSE_JIGGLYPUFF_DOLL            0x0A8
#define FLAG_HIDE_LORELEIS_HOUSE_NIDORAN_M_DOLL            0x0A9
#define FLAG_HIDE_LORELEIS_HOUSE_FEAROW_DOLL               0x0AA
#define FLAG_HIDE_LORELEIS_HOUSE_PIDGEOT_DOLL              0x0AB
#define FLAG_HIDE_LORELEIS_HOUSE_LAPRAS_DOLL               0x0AC
#define FLAG_HIDE_MISC_KANTO_ROCKETS                       0x0AD
#define FLAG_HIDE_SAFFRON_CITY_POKECENTER_SABRINA_JOURNALS 0x0AE

// Unused?
#define FLAG_0x0AF               0x0AF
#define FLAG_ITEM_UNION_CAVE_1F_GREAT_BALL 0x0B0 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_1F_X_ATTACK 0x0B1 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_1F_POTION 0x0B2 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_1F_AWAKENING 0x0B3 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_B1F_TM39 0x0B4 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_B1F_X_DEFEND 0x0B5 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_B2F_ELIXIR 0x0B6 // Pokémon Reclamation
#define FLAG_ITEM_UNION_CAVE_B2F_HYPER_POTION 0x0B7 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_KABUTO_ITEM_ROOM_ORAN_BERRY 0x0B8 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_KABUTO_ITEM_ROOM_PECHA_BERRY 0x0B9 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_KABUTO_ITEM_ROOM_HEAL_POWDER 0x0BA // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_KABUTO_ITEM_ROOM_ENERGY_POWDER 0x0BB // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_OMANYTE_ITEM_ROOM_LEPPA_BERRY 0x0BC // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_OMANYTE_ITEM_ROOM_MYSTIC_WATER 0x0BD // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_OMANYTE_ITEM_ROOM_STARDUST 0x0BE // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_OMANYTE_ITEM_ROOM_STAR_PIECE 0x0BF // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_AERODACTYL_ITEM_ROOM_SITRUS_BERRY 0x0C0 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_AERODACTYL_ITEM_ROOM_MOON_STONE 0x0C1 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_AERODACTYL_ITEM_ROOM_HEAL_POWDER 0x0C2 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_AERODACTYL_ITEM_ROOM_ENERGY_ROOT 0x0C3 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_HO_OH_ITEM_ROOM_SITRUS_BERRY 0x0C4 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_HO_OH_ITEM_ROOM_LEPPA_BERRY 0x0C5 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_HO_OH_ITEM_ROOM_REVIVAL_HERB 0x0C6 // Pokémon Reclamation
#define FLAG_ITEM_RUINS_OF_ALPH_HO_OH_ITEM_ROOM_CHARCOAL 0x0C7 // Pokémon Reclamation
#define FLAG_SOLVED_KABUTO_PUZZLE 0x0C8 // Pokémon Reclamation
#define FLAG_SOLVED_OMANYTE_PUZZLE 0x0C9 // Pokémon Reclamation
#define FLAG_SOLVED_AERODACTYL_PUZZLE 0x0CA // Pokémon Reclamation
#define FLAG_SOLVED_HO_OH_PUZZLE 0x0CB // Pokémon Reclamation
#define FLAG_WALL_OPENED_IN_KABUTO_CHAMBER 0x0CC // Pokémon Reclamation
#define FLAG_WALL_OPENED_IN_OMANYTE_CHAMBER 0x0CD // Pokémon Reclamation
#define FLAG_WALL_OPENED_IN_AERODACTYL_CHAMBER 0x0CE // Pokémon Reclamation
#define FLAG_WALL_OPENED_IN_HO_OH_CHAMBER 0x0CF // Pokémon Reclamation
#define FLAG_HIDE_UNION_CAVE_B2F_LAPRAS 0x0D0 // Pokémon Reclamation
#define FLAG_SAW_WALL_OPEN_IN_KABUTO_CHAMBER 0x0D1 // Pokémon Reclamation: the opening was shown
#define FLAG_SAW_WALL_OPEN_IN_OMANYTE_CHAMBER 0x0D2 // Pokémon Reclamation: the opening was shown
#define FLAG_SAW_WALL_OPEN_IN_AERODACTYL_CHAMBER 0x0D3 // Pokémon Reclamation: the opening was shown
#define FLAG_SAW_WALL_OPEN_IN_HO_OH_CHAMBER 0x0D4 // Pokémon Reclamation: the opening was shown
#define FLAG_ITEM_ILEX_FOREST_REVIVE 0x0D5 // Pokémon Reclamation
#define FLAG_ITEM_ILEX_FOREST_X_ATTACK 0x0D6 // Pokémon Reclamation
#define FLAG_ITEM_ILEX_FOREST_ANTIDOTE 0x0D7 // Pokémon Reclamation
#define FLAG_ITEM_ILEX_FOREST_ETHER 0x0D8 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE34_NUGGET 0x0D9 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE35_TM04   0x0DA // Pokémon Reclamation
#define FLAG_GOT_KENYA           0x0DB // Randy gave Kenya (Route 35 gate)
#define FLAG_GAVE_KENYA          0x0DC // handed to the Route 31 man
#define FLAG_GOT_TM50_FROM_ROUTE31_MAN 0x0DD
#define FLAG_GOT_HP_UP_FROM_RANDY 0x0DE
#define FLAG_MET_FLORIA           0x0DF // Route 36: Floria at the odd tree
#define FLAG_TALKED_TO_FLORIA_AT_FLOWER_SHOP 0x0E0
#define FLAG_GOT_SQUIRTBOTTLE     0x0E1
#define FLAG_FOUGHT_SUDOWOODO     0x0E2 // also hides the odd tree
#define FLAG_HIDE_ROUTE36_FLORIA  0x0E3 // set on entering Route 36 (Route36_OnTransition)
#define FLAG_HIDE_FLOWER_SHOP_FLORIA 0x0E4 // set on entering the Flower Shop
#define FLAG_GOT_HM06_FROM_ROUTE36_MAN 0x0E5
#define FLAG_GOT_HARD_STONE_FROM_ARTHUR 0x0E6
#define FLAG_MET_ARTHUR           0x0E7
#define FLAG_ITEM_NATIONAL_PARK_TM28 0x0E8 // Pokémon Reclamation
#define FLAG_ITEM_NATIONAL_PARK_PARLYZ_HEAL 0x0E9 // Pokémon Reclamation
#define FLAG_GOT_QUICK_CLAW_FROM_PARK_TEACHER 0x0EA // Pokémon Reclamation
#define FLAG_GOT_MAGNET_FROM_SUNNY 0x0EB // Pokémon Reclamation
#define FLAG_MET_SUNNY            0x0EC // Pokémon Reclamation
#define FLAG_MET_BILL_IN_ECRUTEAK 0x0ED // Pokémon Reclamation
#define FLAG_GOT_EEVEE_FROM_BILL 0x0EE // Pokémon Reclamation
#define FLAG_HIDE_GOLDENROD_BILL 0x0EF // Pokémon Reclamation
#define FLAG_GOT_ITEMFINDER_IN_ECRUTEAK 0x0F0 // Pokémon Reclamation
#define FLAG_GOT_HM03_FROM_DANCE_THEATER 0x0F1 // Pokémon Reclamation
#define FLAG_GOT_TM30_FROM_MORTY 0x0F2 // Pokémon Reclamation
#define FLAG_BEAT_BURNED_TOWER_RIVAL 0x0F3 // Pokémon Reclamation
#define FLAG_RELEASED_THE_BEASTS 0x0F4 // Pokémon Reclamation
#define FLAG_ITEM_BURNED_TOWER_HP_UP 0x0F5 // Pokémon Reclamation
#define FLAG_ITEM_BURNED_TOWER_TM20 0x0F6 // Pokémon Reclamation
#define FLAG_HIDE_BURNED_TOWER_B1F_EUSINE 0x0F7 // Pokémon Reclamation
#define FLAG_RADIO_TOWER_TAKEOVER 0x0F8 // Pokémon Reclamation: set by the broadcast in Mahogany
#define FLAG_CLEARED_RADIO_TOWER 0x0F9 // Pokémon Reclamation
#define FLAG_USED_BASEMENT_KEY 0x0FA // Pokémon Reclamation
#define FLAG_USED_KEYCARD 0x0FB // Pokémon Reclamation
#define FLAG_RESCUED_RADIO_DIRECTOR 0x0FC // Pokémon Reclamation: he gave the KEYCARD
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_NUGGET 0x0FD // Pokémon Reclamation
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_SWITCH_ROOMS_SMOKE_BALL 0x0FE // Pokémon Reclamation
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_SWITCH_ROOMS_FULL_HEAL 0x0FF // Pokémon Reclamation
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_WAREHOUSE_MAX_ETHER 0x100 // Pokémon Reclamation
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_WAREHOUSE_TM35 0x101 // Pokémon Reclamation
#define FLAG_ITEM_GOLDENROD_UNDERGROUND_WAREHOUSE_ULTRA_BALL 0x102 // Pokémon Reclamation
#define FLAG_ITEM_RADIO_TOWER_5F_ULTRA_BALL 0x103 // Pokémon Reclamation
#define FLAG_GOT_TM11_FROM_RADIO_TOWER 0x104 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_NE_ULTRA_BALL 0x105 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_SW_ULTRA_BALL 0x106 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B1F_FULL_RESTORE 0x107 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B1F_CARBOS 0x108 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B1F_CALCIUM 0x109 // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B1F_NUGGET 0x10A // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B1F_ESCAPE_ROPE 0x10B // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B2F_FULL_RESTORE 0x10C // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B2F_MAX_REVIVE 0x10D // Pokémon Reclamation
#define FLAG_ITEM_WHIRL_ISLANDS_B2F_MAX_ELIXIR 0x10E // Pokémon Reclamation
#define FLAG_ITEM_ROUTE44_MAX_REVIVE 0x10F // Pokémon Reclamation
#define FLAG_ITEM_ROUTE44_ULTRA_BALL 0x110 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE44_MAX_REPEL 0x111 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_1F_HM07 0x112 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_1F_PP_UP 0x113 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_1F_PROTEIN 0x114 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_B1F_IRON 0x115 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_B2F_MAHOGANY_SIDE_FULL_HEAL 0x116 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_B2F_MAHOGANY_SIDE_MAX_POTION 0x117 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_B2F_BLACKTHORN_SIDE_TM44 0x118 // Pokémon Reclamation
#define FLAG_ITEM_ICE_PATH_B3F_NEVER_MELT_ICE 0x119 // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B2F_BOULDER_1 0x11A // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B2F_BOULDER_2 0x11B // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B2F_BOULDER_3 0x11C // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B2F_BOULDER_4 0x11D // Pokémon Reclamation
#define FLAG_ICE_PATH_BOULDERS_READY 0x11E // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B1F_BOULDER_1 0x11F // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B1F_BOULDER_2 0x120 // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B1F_BOULDER_3 0x121 // Pokémon Reclamation
#define FLAG_HIDE_ICE_PATH_B1F_BOULDER_4 0x122 // Pokémon Reclamation
#define FLAG_HIDE_BLACKTHORN_GYM_BOULDER_1 0x123 // Pokémon Reclamation
#define FLAG_HIDE_BLACKTHORN_GYM_BOULDER_2 0x124 // Pokémon Reclamation
#define FLAG_HIDE_BLACKTHORN_GYM_BOULDER_3 0x125 // Pokémon Reclamation
#define FLAG_GOT_TM02_FROM_CLAIR 0x126 // Pokémon Reclamation
#define FLAG_DID_DORIS_TRADE 0x127 // Pokémon Reclamation
#define FLAG_MET_SANTOS 0x128 // Pokémon Reclamation
#define FLAG_GOT_SPELL_TAG_FROM_SANTOS 0x129 // Pokémon Reclamation
#define FLAG_HIDE_BLACKTHORN_CITY_GRAMPS 0x12A // Pokémon Reclamation
#define FLAG_HIDE_DRAGON_SHRINE_CLAIR 0x12B // Pokémon Reclamation
#define FLAG_GOT_DRATINI_FROM_ELDER 0x12C // Pokémon Reclamation
#define FLAG_ANSWERED_DRAGON_QUIZ_WRONG 0x12D // Pokémon Reclamation
#define FLAG_ITEM_DRAGONS_DEN_B1F_DRAGON_FANG 0x12E // Pokémon Reclamation
#define FLAG_ITEM_DRAGONS_DEN_B1F_CALCIUM 0x12F // Pokémon Reclamation
#define FLAG_ITEM_DRAGONS_DEN_B1F_MAX_ELIXIR 0x130 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE45_NUGGET 0x131 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE45_REVIVE 0x132 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE45_ELIXIR 0x133 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE45_MAX_POTION 0x134 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE46_X_SPEED 0x135 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE27_TM22 0x136 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE27_RARE_CANDY 0x137 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE26_MAX_ELIXIR 0x138 // Pokémon Reclamation
#define FLAG_ITEM_TOHJOFALLS_MOON_STONE 0x139 // Pokémon Reclamation
#define FLAG_GOT_TM37_FROM_SANDSTORM_HOUSE 0x13A // Pokémon Reclamation
#define FLAG_HIDE_KANTO_BLOCKERS 0x13B // Pokémon Reclamation: set when the Reclamation is won (ADR 0011)
#define FLAG_ITEM_VICTORYROADJOHTO_TM26 0x13C // Pokémon Reclamation
#define FLAG_ITEM_VICTORYROADJOHTO_MAX_REVIVE 0x13D // Pokémon Reclamation
#define FLAG_ITEM_VICTORYROADJOHTO_FULL_RESTORE 0x13E // Pokémon Reclamation
#define FLAG_ITEM_VICTORYROADJOHTO_FULL_HEAL 0x13F // Pokémon Reclamation
#define FLAG_ITEM_VICTORYROADJOHTO_HP_UP 0x140 // Pokémon Reclamation
#define FLAG_HIDE_VICTORY_ROAD_GOLD 0x141 // Pokémon Reclamation
#define FLAG_HIDE_INDIGO_PLATEAU_GOLD 0x142 // Pokémon Reclamation
#define FLAG_HIDE_ROUTE23_CAVE_GUARD 0x143 // Pokémon Reclamation: cleared by Route 23 while the Lockout lasts
#define FLAG_BEAT_JOHTO_LEAGUE 0x144 // Pokémon Reclamation: the Johto team is in the Hall of Fame
#define FLAG_HIDE_INDIGO_PLATEAU_LANCE 0x145 // Pokémon Reclamation: shown from the Johto League's end to the Reclamation
#define FLAG_HIDE_RECLAMATION_GIOVANNI 0x146 // Pokémon Reclamation: always set; the Reclamation's scene adds him
#define FLAG_HIDE_MAHOGANY_HOMECOMING 0x147 // Pokémon Reclamation: OAK, LANCE and DRAGONITE outside the shop after the Reclamation
#define FLAG_HIDE_PALLET_TOWN_LANCE 0x148 // Pokémon Reclamation: shown only for the homecoming
#define FLAG_GOT_HM02_FROM_CHUCKS_WIFE 0x149 // Pokémon Reclamation: FLAG_GOT_HM02 is KANTO's, from Route 16
#define FLAG_HIDE_VIOLET_CITY_ELMS_AIDE 0x14A // Pokémon Reclamation: shown only while he brings ELM's EGG
#define FLAG_ITEM_MTMORTAR_ETHER 0x14B // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_REVIVE 0x14C // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_ESCAPE_ROPE 0x14D // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_HYPER_POTION 0x14E // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_NUGGET 0x14F // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_ULTRA_BALL 0x150 // Pokémon Reclamation
#define FLAG_MOVED_MT_MORTAR_BOULDER 0x151 // Pokémon Reclamation
#define FLAG_GOT_TYROGUE_FROM_KIYO 0x152 // Pokémon Reclamation
#define FLAG_GOT_TM29_FROM_POKE_SEER 0x153 // Pokémon Reclamation

// Item ball hide/show
#define FLAG_HIDE_ROUTE2_ETHER                                  0x154
#define FLAG_HIDE_ROUTE2_PARALYZE_HEAL                          0x155
#define FLAG_HIDE_VIRIDIAN_FOREST_POKE_BALL                     0x156
#define FLAG_HIDE_VIRIDIAN_FOREST_ANTIDOTE                      0x157
#define FLAG_HIDE_VIRIDIAN_FOREST_POTION                        0x158
#define FLAG_HIDE_MT_MOON_1F_PARALYZE_HEAL                      0x159
#define FLAG_HIDE_MT_MOON_1F_TM09                               0x15A
#define FLAG_HIDE_MT_MOON_1F_POTION                             0x15B
#define FLAG_HIDE_MT_MOON_1F_RARE_CANDY                         0x15C
#define FLAG_HIDE_MT_MOON_1F_ESCAPE_ROPE                        0x15D
#define FLAG_HIDE_MT_MOON_1F_MOON_STONE                         0x15E
#define FLAG_HIDE_MT_MOON_B2F_STAR_PIECE                        0x15F
#define FLAG_HIDE_MT_MOON_B2F_TM46                              0x160
#define FLAG_HIDE_ROUTE4_TM05                                   0x161
#define FLAG_HIDE_ROUTE24_TM45                                  0x162
#define FLAG_HIDE_ROUTE25_TM43                                  0x163
#define FLAG_HIDE_SSANNE_1F_ROOM2_TM31                          0x164
#define FLAG_HIDE_SSANNE_2F_ROOM2_STARDUST                      0x165
#define FLAG_HIDE_SSANNE_2F_ROOM4_X_ATTACK                      0x166
#define FLAG_HIDE_SSANNE_B1F_ROOM2_TM44                         0x167
#define FLAG_HIDE_SSANNE_B1F_ROOM3_ETHER                        0x168
#define FLAG_HIDE_SSANNE_B1F_ROOM5_SUPER_POTION                 0x169
#define FLAG_HIDE_SSANNE_KITCHEN_GREAT_BALL                     0x16A
#define FLAG_HIDE_ROUTE9_TM40                                   0x16B
#define FLAG_HIDE_ROCKET_HIDEOUT_B1F_ESCAPE_ROPE                0x16C
#define FLAG_HIDE_ROCKET_HIDEOUT_B1F_HYPER_POTION               0x16D
#define FLAG_HIDE_ROCKET_HIDEOUT_B2F_X_SPEED                    0x16E
#define FLAG_HIDE_ROCKET_HIDEOUT_B2F_MOON_STONE                 0x16F
#define FLAG_HIDE_ROCKET_HIDEOUT_B2F_TM12                       0x170
#define FLAG_HIDE_ROCKET_HIDEOUT_B2F_SUPER_POTION               0x171
#define FLAG_HIDE_ROCKET_HIDEOUT_B3F_RARE_CANDY                 0x172
#define FLAG_HIDE_ROCKET_HIDEOUT_B3F_TM21                       0x173
#define FLAG_HIDE_ROCKET_HIDEOUT_B4F_TM49                       0x174
#define FLAG_HIDE_ROCKET_HIDEOUT_B4F_MAX_ETHER                  0x175
#define FLAG_HIDE_ROCKET_HIDEOUT_B4F_CALCIUM                    0x176
#define FLAG_HIDE_POKEMON_TOWER_3F_ESCAPE_ROPE                  0x177
#define FLAG_HIDE_POKEMON_TOWER_4F_ELIXIR                       0x178
#define FLAG_HIDE_POKEMON_TOWER_4F_AWAKENING                    0x179
#define FLAG_HIDE_POKEMON_TOWER_4F_GREAT_BALL                   0x17A
#define FLAG_HIDE_POKEMON_TOWER_5F_NUGGET                       0x17B
#define FLAG_HIDE_POKEMON_TOWER_6F_RARE_CANDY                   0x17C
#define FLAG_HIDE_POKEMON_TOWER_6F_X_ACCURACY                   0x17D
#define FLAG_HIDE_ROUTE12_TM48                                  0x17E
#define FLAG_HIDE_ROUTE12_IRON                                  0x17F
#define FLAG_HIDE_ROUTE15_TM18                                  0x180
#define FLAG_HIDE_SAFARI_ZONE_CENTER_NUGGET                     0x181
#define FLAG_HIDE_SAFARI_ZONE_EAST_MAX_POTION                   0x182
#define FLAG_HIDE_SAFARI_ZONE_EAST_FULL_RESTORE                 0x183
#define FLAG_HIDE_SAFARI_ZONE_EAST_TM11                         0x184
#define FLAG_HIDE_SAFARI_ZONE_EAST_LEAF_STONE                   0x185
#define FLAG_HIDE_SAFARI_ZONE_NORTH_PROTEIN                     0x186
#define FLAG_HIDE_SAFARI_ZONE_NORTH_TM47                        0x187
#define FLAG_HIDE_SAFARI_ZONE_WEST_TM32                         0x188
#define FLAG_HIDE_SAFARI_ZONE_WEST_GOLD_TEETH                   0x189
#define FLAG_HIDE_SAFARI_ZONE_WEST_MAX_POTION                   0x18A
#define FLAG_HIDE_SAFARI_ZONE_WEST_MAX_REVIVE                   0x18B
#define FLAG_HIDE_SILPH_CO_3F_HYPER_POTION                      0x18C
#define FLAG_HIDE_SILPH_CO_4F_MAX_REVIVE                        0x18D
#define FLAG_HIDE_SILPH_CO_4F_ESCAPE_ROPE                       0x18E
#define FLAG_HIDE_SILPH_CO_4F_FULL_HEAL                         0x18F
#define FLAG_HIDE_SILPH_CO_5F_PROTEIN                           0x190
#define FLAG_HIDE_SILPH_CO_5F_TM01                              0x191
#define FLAG_HIDE_SILPH_CO_5F_CARD_KEY                          0x192
#define FLAG_HIDE_SILPH_CO_6F_HP_UP                             0x193
#define FLAG_HIDE_SILPH_CO_6F_X_SPECIAL                         0x194
#define FLAG_HIDE_SILPH_CO_7F_CALCIUM                           0x195
#define FLAG_HIDE_SILPH_CO_7F_TM08                              0x196
#define FLAG_HIDE_SILPH_CO_10F_CARBOS                           0x197
#define FLAG_HIDE_SILPH_CO_10F_ULTRA_BALL                       0x198
#define FLAG_HIDE_SILPH_CO_10F_RARE_CANDY                       0x199
#define FLAG_HIDE_POWER_PLANT_MAX_POTION                        0x19A
#define FLAG_HIDE_POWER_PLANT_TM17                              0x19B
#define FLAG_HIDE_POWER_PLANT_TM25                              0x19C
#define FLAG_HIDE_POWER_PLANT_THUNDER_STONE                     0x19D
#define FLAG_HIDE_POWER_PLANT_ELIXIR                            0x19E
#define FLAG_HIDE_POKEMON_MANSION_1F_CARBOS                     0x19F
#define FLAG_HIDE_POKEMON_MANSION_1F_ESCAPE_ROPE                0x1A0
#define FLAG_HIDE_POKEMON_MANSION_2F_CALCIUM                    0x1A1
#define FLAG_HIDE_POKEMON_MANSION_3F_MAX_POTION                 0x1A2
#define FLAG_HIDE_POKEMON_MANSION_3F_IRON                       0x1A3
#define FLAG_HIDE_POKEMON_MANSION_B1F_TM14                      0x1A4
#define FLAG_HIDE_POKEMON_MANSION_B1F_FULL_RESTORE              0x1A5
#define FLAG_0x1A6                                              0x1A6
#define FLAG_HIDE_POKEMON_MANSION_B1F_TM22                      0x1A7
#define FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY                0x1A8
#define FLAG_HIDE_VICTORY_ROAD_1F_RARE_CANDY                    0x1A9
#define FLAG_HIDE_VICTORY_ROAD_1F_TM02                          0x1AA
#define FLAG_HIDE_VICTORY_ROAD_2F_GUARD_SPEC                    0x1AB
#define FLAG_HIDE_VICTORY_ROAD_2F_TM07                          0x1AC
#define FLAG_HIDE_VICTORY_ROAD_2F_FULL_HEAL                     0x1AD
#define FLAG_HIDE_VICTORY_ROAD_2F_TM37                          0x1AE
#define FLAG_HIDE_VICTORY_ROAD_3F_MAX_REVIVE                    0x1AF
#define FLAG_HIDE_VICTORY_ROAD_3F_TM50                          0x1B0
#define FLAG_HIDE_CERULEAN_CAVE_1F_MAX_ELIXIR                   0x1B1
#define FLAG_HIDE_CERULEAN_CAVE_1F_NUGGET                       0x1B2
#define FLAG_HIDE_CERULEAN_CAVE_1F_FULL_RESTORE                 0x1B3
#define FLAG_HIDE_CERULEAN_CAVE_2F_FULL_RESTORE                 0x1B4
#define FLAG_HIDE_CERULEAN_CAVE_2F_PP_UP                        0x1B5
#define FLAG_HIDE_CERULEAN_CAVE_2F_ULTRA_BALL                   0x1B6
#define FLAG_HIDE_CERULEAN_CAVE_B1F_MAX_REVIVE                  0x1B7
#define FLAG_HIDE_CERULEAN_CAVE_B1F_ULTRA_BALL                  0x1B8
#define FLAG_HIDE_FUCHSIA_CITY_WARDENS_HOUSE_RARE_CANDY         0x1B9
#define FLAG_HIDE_TWO_ISLAND_REVIVE                             0x1BA
#define FLAG_HIDE_THREE_ISLAND_ZINC                             0x1BB
#define FLAG_0x1BC                                              0x1BC
#define FLAG_0x1BD                                              0x1BD
#define FLAG_HIDE_VIRIDIAN_FOREST_POTION_2                      0x1BE
#define FLAG_HIDE_MT_MOON_B2F_REVIVE                            0x1BF
#define FLAG_HIDE_MT_MOON_B2F_ANTIDOTE                          0x1C0
#define FLAG_HIDE_ROUTE11_X_DEFEND                              0x1C1
#define FLAG_HIDE_ROUTE9_BURN_HEAL                              0x1C2
#define FLAG_HIDE_ROCK_TUNNEL_1F_REPEL                          0x1C3
#define FLAG_HIDE_ROCK_TUNNEL_1F_PEARL                          0x1C4
#define FLAG_HIDE_ROCK_TUNNEL_1F_ESCAPE_ROPE                    0x1C5
#define FLAG_HIDE_ROCK_TUNNEL_B1F_REVIVE                        0x1C6
#define FLAG_HIDE_ROCK_TUNNEL_B1F_MAX_ETHER                     0x1C7
#define FLAG_HIDE_SILPH_CO_8F_IRON                              0x1C8
#define FLAG_HIDE_SILPH_CO_11F_ZINC                             0x1C9
#define FLAG_HIDE_POKEMON_MANSION_1F_PROTEIN                    0x1CA
#define FLAG_HIDE_POKEMON_MANSION_2F_ZINC                       0x1CB
#define FLAG_HIDE_POKEMON_MANSION_2F_HP_UP                      0x1CC
#define FLAG_HIDE_VIRIDIAN_CITY_POTION                          0x1CD
#define FLAG_HIDE_ROUTE11_GREAT_BALL                            0x1CE
#define FLAG_HIDE_ROUTE11_AWAKENING                             0x1CF
#define FLAG_HIDE_POKEMON_TOWER_5F_CLEANSE_TAG                  0x1D0
#define FLAG_HIDE_CELADON_CITY_ETHER                            0x1D1
#define FLAG_HIDE_ROCKET_HIDEOUT_B3F_BLACK_GLASSES              0x1D2
#define FLAG_HIDE_SAFARI_ZONE_NORTH_QUICK_CLAW                  0x1D3
#define FLAG_HIDE_SEAFOAM_ISLANDS_1F_ICE_HEAL                   0x1D4
#define FLAG_HIDE_SEAFOAM_ISLANDS_B1F_WATER_STONE               0x1D5
#define FLAG_HIDE_SEAFOAM_ISLANDS_B1F_REVIVE                    0x1D6
#define FLAG_HIDE_SEAFOAM_ISLANDS_B2F_BIG_PEARL                 0x1D7
#define FLAG_HIDE_SEAFOAM_ISLANDS_B4F_ULTRA_BALL                0x1D8
#define FLAG_HIDE_FOUR_ISLAND_STAR_PIECE                        0x1D9
#define FLAG_HIDE_FOUR_ISLAND_STARDUST                          0x1DA
#define FLAG_HIDE_ONE_ISLAND_KINDLE_ROAD_ETHER                  0x1DB
#define FLAG_HIDE_ONE_ISLAND_KINDLE_ROAD_MAX_REPEL              0x1DC
#define FLAG_HIDE_ONE_ISLAND_KINDLE_ROAD_CARBOS                 0x1DD
#define FLAG_HIDE_FIVE_ISLAND_MEADOW_MAX_POTION                 0x1DE
#define FLAG_HIDE_FIVE_ISLAND_MEADOW_PP_UP                      0x1DF
#define FLAG_HIDE_FIVE_ISLAND_MEMORIAL_PILLAR_METAL_COAT        0x1E0
#define FLAG_HIDE_SIX_ISLAND_OUTCAST_ISLAND_PP_UP               0x1E1
#define FLAG_HIDE_SIX_ISLAND_WATER_PATH_ELIXIR                  0x1E2
#define FLAG_HIDE_SIX_ISLAND_WATER_PATH_DRAGON_SCALE            0x1E3
#define FLAG_HIDE_SIX_ISLAND_RUIN_VALLEY_FULL_RESTORE           0x1E4
#define FLAG_HIDE_SIX_ISLAND_RUIN_VALLEY_HP_UP                  0x1E5
#define FLAG_HIDE_SIX_ISLAND_RUIN_VALLEY_SUN_STONE              0x1E6
#define FLAG_HIDE_SEVEN_ISLAND_SEVAULT_CANYON_KINGS_ROCK        0x1E7
#define FLAG_HIDE_SEVEN_ISLAND_SEVAULT_CANYON_MAX_ELIXIR        0x1E8
#define FLAG_HIDE_SEVEN_ISLAND_SEVAULT_CANYON_NUGGET            0x1E9
#define FLAG_HIDE_THREE_ISLAND_BERRY_FOREST_MAX_ETHER           0x1EA
#define FLAG_HIDE_THREE_ISLAND_BERRY_FOREST_FULL_HEAL           0x1EB
#define FLAG_HIDE_THREE_ISLAND_BERRY_FOREST_MAX_ELIXIR          0x1EC
#define FLAG_HIDE_MT_EMBER_EXTERIOR_ULTRA_BALL                  0x1ED
#define FLAG_HIDE_MT_EMBER_EXTERIOR_FIRE_STONE                  0x1EE
#define FLAG_HIDE_MT_EMBER_EXTERIOR_DIRE_HIT                    0x1EF
#define FLAG_HIDE_FOUR_ISLAND_ICEFALL_CAVE_1F_ULTRA_BALL        0x1F0
#define FLAG_HIDE_FOUR_ISLAND_ICEFALL_CAVE_1F_HM07              0x1F1
#define FLAG_HIDE_FOUR_ISLAND_ICEFALL_CAVE_B1F_FULL_RESTORE     0x1F2
#define FLAG_HIDE_FOUR_ISLAND_ICEFALL_CAVE_B1F_NEVER_MELT_ICE   0x1F3
#define FLAG_HIDE_FIVE_ISLAND_ROCKET_WAREHOUSE_BIG_PEARL        0x1F4
#define FLAG_HIDE_FIVE_ISLAND_ROCKET_WAREHOUSE_TM36             0x1F5
#define FLAG_HIDE_FIVE_ISLAND_ROCKET_WAREHOUSE_PEARL            0x1F6
#define FLAG_HIDE_FIVE_ISLAND_ROCKET_WAREHOUSE_UP_GRADE         0x1F7
#define FLAG_HIDE_FIVE_ISLAND_LOST_CAVE_ROOM10_SILK_SCARF       0x1F8
#define FLAG_HIDE_FIVE_ISLAND_LOST_CAVE_ROOM11_LAX_INCENSE      0x1F9
#define FLAG_HIDE_FIVE_ISLAND_LOST_CAVE_ROOM12_SEA_INCENSE      0x1FA
#define FLAG_HIDE_FIVE_ISLAND_LOST_CAVE_ROOM13_MAX_REVIVE       0x1FB
#define FLAG_HIDE_FIVE_ISLAND_LOST_CAVE_ROOM14_RARE_CANDY       0x1FC
#define FLAG_HIDE_SEVEN_ISLAND_SEVAULT_CANYON_HOUSE_LUCKY_PUNCH 0x1FD
#define FLAG_HIDE_SILPH_CO_4F_TM41                              0x1FE

// Unused?
#define FLAG_CAUGHT_MEW          0x1FF // Pokémon Reclamation: until it is set, MEW comes back to the CINNABAR mansion
#define FLAG_ITEM_DARKCAVE_POTION 0x200 // Pokémon Reclamation
#define FLAG_ITEM_DARKCAVE_FULL_HEAL 0x201 // Pokémon Reclamation
#define FLAG_ITEM_DARKCAVE_HYPER_POTION 0x202 // Pokémon Reclamation
#define FLAG_ITEM_DARKCAVE_DIRE_HIT 0x203 // Pokémon Reclamation
#define FLAG_ITEM_DARKCAVE_REVIVE 0x204 // Pokémon Reclamation
#define FLAG_ITEM_DARKCAVE_TM42 0x205 // Pokémon Reclamation
#define FLAG_GOT_BLACKGLASSES 0x206 // Pokémon Reclamation
#define FLAG_RECEIVED_RAINBOW_WING 0x207 // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_FULL_HEAL 0x208 // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_ULTRA_BALL 0x209 // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_PP_UP 0x20A // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_ESCAPE_ROPE 0x20B // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_RARE_CANDY 0x20C // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_MAX_POTION 0x20D // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_MAX_REVIVE 0x20E // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_NUGGET 0x20F // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_MAX_ELIXIR 0x210 // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_FULL_RESTORE 0x211 // Pokémon Reclamation
#define FLAG_ITEM_TINTOWER_HP_UP 0x212 // Pokémon Reclamation
#define FLAG_CAUGHT_CELEBI 0x213 // Pokémon Reclamation
#define FLAG_CELEBI_FLEW_AWAY 0x214 // Pokémon Reclamation: knocked out; a win at either LEAGUE clears it
#define FLAG_MET_ERIKA_IN_ILEX_FOREST 0x215 // Pokémon Reclamation
#define FLAG_GOT_FOSSIL_FROM_BROCK 0x216 // Pokémon Reclamation: his Masters League prize
#define FLAG_GOT_TM13_FROM_MISTY 0x217 // Pokémon Reclamation: her Masters League prize
#define FLAG_GOT_TM24_FROM_SURGE 0x218 // Pokémon Reclamation: his Masters League prize
#define FLAG_GOT_MASTERS_TM19_FROM_ERIKA 0x219 // Pokémon Reclamation: her Masters League prize, a second GIGA DRAIN
#define FLAG_GOT_TM36_FROM_KOGA  0x21A // Pokémon Reclamation: his Masters League prize
#define FLAG_GOT_TM29_FROM_SABRINA    0x21B // Pokémon Reclamation: her Masters League prize
#define FLAG_GOT_TM35_FROM_BLAINE     0x21C // Pokémon Reclamation: his Masters League prize
#define FLAG_GOT_MASTERS_TM26_FROM_GIOVANNI 0x21D // Pokémon Reclamation: his Masters League prize, a second EARTHQUAKE
#define FLAG_ITEM_MTSILVER_MAX_ELIXIR 0x21E // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_PROTEIN 0x21F // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_ESCAPE_ROPE 0x220 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_ULTRA_BALL 0x221 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_CALCIUM 0x222 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_2F_ULTRA_BALL 0x223 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_PP_UP 0x224 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_MAX_REVIVE 0x225 // Pokémon Reclamation
#define FLAG_ITEM_MTSILVER_FULL_RESTORE 0x226 // Pokémon Reclamation
#define FLAG_GOT_TM15_FROM_CELEBRITY 0x227 // Pokémon Reclamation: Route 28's house
#define FLAG_LANCE_TOLD_OF_MT_SILVER 0x228 // Pokémon Reclamation: where BLUE is, at the Plateau
#define FLAG_OAK_ASKED_FOR_LAST_BATTLE 0x229 // Pokémon Reclamation: OAK has invited the POKeMON MASTER to battle him
#define FLAG_BEAT_OAK_LAST_BATTLE 0x22A
#define FLAG_GOT_JIRACHI_FROM_OAK 0x22B
#define FLAG_ITEM_MTMORTAR_MAX_REVIVE 0x22C // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_MAX_POTION 0x22D // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR_IRON 0x22E // Pokémon Reclamation
#define FLAG_ITEM_MTMORTAR2F_MAX_POTION 0x22F // Pokémon Reclamation

// Story flags
#define STORY_FLAGS_START 0x230
#define FLAG_GOT_POTION_ON_ROUTE_1                       0x230
#define FLAG_GOT_TM34_FROM_SURGE                         0x231
#define FLAG_GOT_FOSSIL_FROM_MT_MOON                     0x232
#define FLAG_HELPED_BILL_IN_SEA_COTTAGE                  0x233
#define FLAG_GOT_SS_TICKET                               0x234
#define FLAG_GOT_SS_TICKET_DUP                           0x235
#define FLAG_GOT_TM42_AT_MEMORIAL_PILLAR                 0x236
#define FLAG_GOT_HM01                                    0x237
#define FLAG_GOT_HM02                                    0x238
#define FLAG_GOT_HM03                                    0x239
#define FLAG_GOT_HM04                                    0x23A
#define FLAG_GOT_HM05                                    0x23B
#define FLAG_RESCUED_MR_FUJI                             0x23C
#define FLAG_GOT_POKE_FLUTE                              0x23D
#define FLAG_ITEM_MTMORTAR2F_RARE_CANDY 0x23E // Pokémon Reclamation
#define FLAG_GOT_TM28_FROM_ROCKET                        0x23F
#define FLAG_GOT_OLD_ROD                                 0x240
#define FLAG_GOT_BIKE_VOUCHER                            0x241
#define FLAG_ITEM_MTMORTAR2F_TM19 0x242 // Pokémon Reclamation
#define FLAG_GOT_COIN_CASE                               0x243
#define FLAG_GOT_GOOD_ROD                                0x244
#define FLAG_GOT_TM29_FROM_MR_PSYCHIC                    0x245
#define FLAG_GOT_LAPRAS_FROM_SILPH                       0x246
#define FLAG_GOT_POKEBALLS_FROM_OAK_AFTER_22_RIVAL       0x247
#define FLAG_DID_MIMIEN_TRADE                            0x248
#define FLAG_BOUGHT_MAGIKARP                             0x249
#define FLAG_DID_ZYNX_TRADE                              0x24A
#define FLAG_DID_MS_NIDO_TRADE                           0x24B
#define FLAG_ITEM_MTMORTAR2F_DRAGON_SCALE 0x24C // Pokémon Reclamation
#define FLAG_DID_CH_DING_TRADE                           0x24D
#define FLAG_GOT_TM38_FROM_BLAINE                        0x24E
#define FLAG_OAK_SKIP_22_RIVAL_CHECK                     0x24F
#define FLAG_GOT_MASTER_BALL_FROM_SILPH                  0x250
#define FLAG_DID_NINA_TRADE                              0x251
#define FLAG_GOT_ITEMFINDER                              0x252
#define FLAG_WOKE_UP_ROUTE_12_SNORLAX                    0x253
#define FLAG_GOT_TM39_FROM_BROCK                         0x254
#define FLAG_GOT_SUPER_ROD                               0x255
#define FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE                0x256
#define FLAG_DID_MARC_TRADE                              0x257
#define FLAG_BEAT_RIVAL_IN_OAKS_LAB                      0x258
#define FLAG_GOT_TM06_FROM_KOGA                          0x259
#define FLAG_ITEM_MTMORTAR2F_ELIXIR 0x25A // Pokémon Reclamation
#define FLAG_GOT_TM27                                    0x25B
#define FLAG_ITEM_MTMORTAR2F_ESCAPE_ROPE 0x25C // Pokémon Reclamation
#define FLAG_ITEM_MTMORTARB1F_HYPER_POTION 0x25D // Pokémon Reclamation
#define FLAG_GOT_OLD_AMBER                               0x25E
#define FLAG_ITEM_MTMORTARB1F_CARBOS 0x25F // Pokémon Reclamation
#define FLAG_ITEM_MTMORTARB1F_FULL_RESTORE 0x260 // Pokémon Reclamation
#define FLAG_ITEM_MTMORTARB1F_MAX_ETHER 0x261 // Pokémon Reclamation
#define FLAG_ITEM_MTMORTARB1F_PP_UP 0x262 // Pokémon Reclamation
#define FLAG_GOT_EEVEE                                   0x263
#define FLAG_FOUND_BOTH_VERMILION_GYM_SWITCHES           0x264
#define FLAG_CINNABAR_GYM_QUIZ_1                         0x265
#define FLAG_PENDING_DAYCARE_EGG                         0x266
#define FLAG_CINNABAR_GYM_QUIZ_2                         0x267
#define FLAG_CINNABAR_GYM_QUIZ_3                         0x268
#define FLAG_CINNABAR_GYM_QUIZ_4                         0x269
#define FLAG_CINNABAR_GYM_QUIZ_5                         0x26A
#define FLAG_CINNABAR_GYM_QUIZ_6                         0x26B
#define FLAG_POKEMON_MANSION_SWITCH_STATE                0x26C
#define FLAG_OPENED_ROCKET_HIDEOUT                       0x26D
#define FLAG_GOT_10_COINS_FROM_GAMBLER                   0x26E
#define FLAG_GOT_20_COINS_FROM_GAMBLER                   0x26F
#define FLAG_GOT_20_COINS_FROM_GAMBLER_2                 0x270
#define FLAG_GOT_BICYCLE                                 0x271
#define FLAG_GOT_DOME_FOSSIL                             0x272
#define FLAG_GOT_HELIX_FOSSIL                            0x273
#define FLAG_DID_ESPHERE_TRADE                           0x274
#define FLAG_DID_TANGENY_TRADE                           0x275
#define FLAG_DID_SEELOR_TRADE                            0x276
#define FLAG_HEARD_KANTO_LEAGUE_OPENS 0x277 // Pokémon Reclamation: the Plateau's attendant has said that all eight Leaders are beaten
#define FLAG_GOT_HITMON_FROM_DOJO                        0x278
#define FLAG_GOT_ABSOL_FROM_SIDNEY 0x279 // Pokémon Reclamation: SIDNEY's prize
#define FLAG_SILPH_2F_DOOR_1                             0x27A
#define FLAG_SILPH_2F_DOOR_2                             0x27B
#define FLAG_SILPH_3F_DOOR_1                             0x27C
#define FLAG_SILPH_3F_DOOR_2                             0x27D
#define FLAG_SILPH_4F_DOOR_1                             0x27E
#define FLAG_SILPH_4F_DOOR_2                             0x27F
#define FLAG_SILPH_5F_DOOR_1                             0x280
#define FLAG_SILPH_5F_DOOR_2                             0x281
#define FLAG_SILPH_5F_DOOR_3                             0x282
#define FLAG_SILPH_6F_DOOR                               0x283
#define FLAG_SILPH_7F_DOOR_1                             0x284
#define FLAG_SILPH_7F_DOOR_2                             0x285
#define FLAG_SILPH_7F_DOOR_3                             0x286
#define FLAG_SILPH_8F_DOOR                               0x287
#define FLAG_SILPH_9F_DOOR_1                             0x288
#define FLAG_SILPH_9F_DOOR_2                             0x289
#define FLAG_SILPH_9F_DOOR_3                             0x28A
#define FLAG_SILPH_9F_DOOR_4                             0x28B
#define FLAG_SILPH_10F_DOOR                              0x28C
#define FLAG_SILPH_11F_DOOR                              0x28D
#define FLAG_GOT_DUSKULL_FROM_PHOEBE 0x28E // Pokémon Reclamation: PHOEBE's prize
#define FLAG_GOT_SPHEAL_FROM_GLACIA 0x28F // Pokémon Reclamation: GLACIA's prize
#define FLAG_MET_STICKER_MAN                             0x290
#define FLAG_PALLET_LADY_NOT_BLOCKING_SIGN               0x291
#define FLAG_GOT_VS_SEEKER                               0x292
#define FLAG_GOT_TM19_FROM_ERIKA                         0x293
#define FLAG_GOT_TM33_FROM_THIRSTY_GIRL                  0x294
#define FLAG_GOT_TM20_FROM_THIRSTY_GIRL                  0x295
#define FLAG_GOT_TM16_FROM_THIRSTY_GIRL                  0x296
#define FLAG_GOT_TM03_FROM_MISTY                         0x297
#define FLAG_GOT_TM26_FROM_GIOVANNI                      0x298
#define FLAG_GOT_TRAPINCH_FROM_DRAKE 0x299 // Pokémon Reclamation: DRAKE's prize
#define FLAG_GOT_TM04_FROM_SABRINA                       0x29A
#define FLAG_GOT_FAME_CHECKER                            0x29B
#define FLAG_GOT_RECORD_SETTING_MAGIKARP                 0x29C
#define FLAG_TWO_ISLAND_SHOP_INTRODUCED                  0x29D
#define FLAG_TWO_ISLAND_SHOP_EXPANDED_1                  0x29E
#define FLAG_TWO_ISLAND_SHOP_EXPANDED_2                  0x29F
#define FLAG_TWO_ISLAND_SHOP_EXPANDED_3                  0x2A0
#define FLAG_SEVII_DETOUR_FINISHED                       0x2A1
#define FLAG_VISITED_TWO_ISLAND                          0x2A2
#define FLAG_RESCUED_LOSTELLE                            0x2A3
#define FLAG_GOT_FOSSIL_MON_FROM_STEVEN 0x2A4 // Pokémon Reclamation: STEVEN's prize, LILEEP or ANORITH
#define FLAG_CAN_USE_ROCKET_HIDEOUT_LIFT                 0x2A5
#define FLAG_GOT_TEA                                     0x2A6
#define FLAG_RECEIVED_AURORA_TICKET                      0x2A7
#define FLAG_RECEIVED_MYSTIC_TICKET                      0x2A8
#define FLAG_RECEIVED_OLD_SEA_MAP                        0x2A9
#define FLAG_WONDER_CARD_UNUSED_1                        0x2AA
#define FLAG_WONDER_CARD_UNUSED_2                        0x2AB
#define FLAG_WONDER_CARD_UNUSED_3                        0x2AC
#define FLAG_WONDER_CARD_UNUSED_4                        0x2AD
#define FLAG_WONDER_CARD_UNUSED_5                        0x2AE
#define FLAG_WONDER_CARD_UNUSED_6                        0x2AF
#define FLAG_WONDER_CARD_UNUSED_7                        0x2B0
#define FLAG_WONDER_CARD_UNUSED_8                        0x2B1
#define FLAG_WONDER_CARD_UNUSED_9                        0x2B2
#define FLAG_WONDER_CARD_UNUSED_10                       0x2B3
#define FLAG_WONDER_CARD_UNUSED_11                       0x2B4
#define FLAG_WONDER_CARD_UNUSED_12                       0x2B5
#define FLAG_WONDER_CARD_UNUSED_13                       0x2B6
#define FLAG_WONDER_CARD_UNUSED_14                       0x2B7
#define FLAG_WONDER_CARD_UNUSED_15                       0x2B8
#define FLAG_WONDER_CARD_UNUSED_16                       0x2B9
#define FLAG_WONDER_CARD_UNUSED_17                       0x2BA
#define NUM_WONDER_CARD_FLAGS                            (1 + FLAG_WONDER_CARD_UNUSED_17 - FLAG_RECEIVED_AURORA_TICKET)

#define FLAG_GOT_POWDER_JAR                              0x2BB
#define FLAG_FOUGHT_MEWTWO                               0x2BC
#define FLAG_FOUGHT_MOLTRES                              0x2BD
#define FLAG_FOUGHT_ARTICUNO                             0x2BE
#define FLAG_FOUGHT_ZAPDOS                               0x2BF
#define FLAG_TUTOR_DOUBLE_EDGE                           0x2C0
#define FLAG_TUTOR_THUNDER_WAVE                          0x2C1
#define FLAG_TUTOR_ROCK_SLIDE                            0x2C2
#define FLAG_TUTOR_EXPLOSION                             0x2C3
#define FLAG_TUTOR_MEGA_PUNCH                            0x2C4
#define FLAG_TUTOR_MEGA_KICK                             0x2C5
#define FLAG_TUTOR_DREAM_EATER                           0x2C6
#define FLAG_TUTOR_SOFT_BOILED                           0x2C7
#define FLAG_TUTOR_SUBSTITUTE                            0x2C8
#define FLAG_TUTOR_SWORDS_DANCE                          0x2C9
#define FLAG_TUTOR_SEISMIC_TOSS                          0x2CA
#define FLAG_TUTOR_COUNTER                               0x2CB
#define FLAG_TUTOR_METRONOME                             0x2CC
#define FLAG_TUTOR_MIMIC                                 0x2CD
#define FLAG_TUTOR_BODY_SLAM                             0x2CE
#define FLAG_VISITED_OAKS_LAB                            0x2CF
#define FLAG_FOUGHT_POWER_PLANT_ELECTRODE_1              0x2D0
#define FLAG_FOUGHT_POWER_PLANT_ELECTRODE_2              0x2D1
#define FLAG_STOPPED_SEAFOAM_B3F_CURRENT                 0x2D2
#define FLAG_STOPPED_SEAFOAM_B4F_CURRENT                 0x2D3
#define FLAG_TALKED_TO_LORELEI_AFTER_WAREHOUSE           0x2D4
#define FLAG_DEFEATED_ROCKETS_IN_WAREHOUSE               0x2D5
#define FLAG_UNLOCKED_ROCKET_WAREHOUSE                   0x2D6
#define FLAG_NO_ROOM_FOR_TM42_AT_MEMORIAL_PILLAR         0x2D7
#define FLAG_LEARNED_YES_NAH_CHANSEY                     0x2D8
#define FLAG_GOT_NEST_BALL_FROM_WATER_PATH_HOUSE_1       0x2D9
#define FLAG_GOT_TOGEPI_EGG                              0x2DA
#define FLAG_NO_ROOM_FOR_TOGEPI_EGG                      0x2DB
#define FLAG_RECOVERED_SAPPHIRE                          0x2DC
#define FLAG_GOT_RUBY                                    0x2DD
#define FLAG_TUTOR_FRENZY_PLANT                          0x2DE
#define FLAG_TUTOR_BLAST_BURN                            0x2DF
#define FLAG_TUTOR_HYDRO_CANNON                          0x2E0
#define FLAG_LEARNED_ALL_MOVES_AT_CAPE_BRINK             0x2E1
#define FLAG_GOT_NUGGET_FROM_DUNSPARCE_TUNNEL            0x2E2
#define FLAG_USED_CUT_ON_RUIN_VALLEY_BRAILLE             0x2E3
#define FLAG_FOUGHT_DEOXYS                               0x2E4
#define FLAG_BEAT_ELITE_FOUR_REMATCH                     0x2E5
#define FLAG_RECEIVED_JOHTO_SUMMONS                      0x2E6
#define FLAG_HIDE_VERMILION_CITY_PROF_OAK                0x2E7
#define FLAG_LOCKOUT_ACTIVE                              0x2E8 // set by the Theft, cleared by the Reclamation
#define FLAG_HIDE_THEFT_SHIP_ROCKETS                     0x2E9
#define FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL                0x2EA
#define FLAG_HIDE_ELMS_LAB_TOTODILE_BALL                 0x2EB
#define FLAG_REVIVED_DOME                                0x2EC
#define FLAG_REVIVED_HELIX                               0x2ED
#define FLAG_REVIVED_AMBER                               0x2EE
#define FLAG_GOT_HM06                                    0x2EF
#define FLAG_SHOWN_MYSTIC_TICKET                         0x2F0
#define FLAG_SHOWN_AURORA_TICKET                         0x2F1
#define FLAG_FOUGHT_LUGIA                                0x2F2
#define FLAG_FOUGHT_HO_OH                                0x2F3
#define FLAG_OAK_SAW_DEX_COMPLETION                      0x2F4
#define FLAG_LUGIA_FLEW_AWAY                             0x2F5
#define FLAG_HO_OH_FLEW_AWAY                             0x2F6
#define FLAG_DEOXYS_FLEW_AWAY                            0x2F7
#define FLAG_TALKED_TO_TEA_LADY_AFTER_HOF                0x2F8
#define FLAG_TALKED_TO_OAKS_AIDE_IN_VERMILION            0x2F9
#define FLAG_GOT_EVERSTONE_FROM_OAKS_AIDE                0x2FA
#define FLAG_GOT_MOON_STONE_FROM_JOYFUL_GAME_CORNER      0x2FB
#define FLAG_GOT_FULL_RESTORE_FROM_THREE_ISLAND_DEFENDER 0x2FC
#define FLAG_GOT_AMULET_COIN_FROM_OAKS_AIDE              0x2FD
#define FLAG_NO_ROOM_FOR_JOYFUL_GAME_CORNER_MOON_STONE   0x2FE
#define FLAG_OAKS_RATING_IS_VIA_PC                       0x2FF

// Unused?
#define FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL 0x300
#define FLAG_HIDE_ELMS_LAB_GOLD  0x301
#define FLAG_HIDE_GOLD_AT_HOME   0x302
#define FLAG_HIDE_NEW_BARK_TOWN_SILVER 0x303
#define FLAG_GOT_MYSTERY_EGG     0x304
#define FLAG_HIDE_ELMS_LAB_OFFICER 0x305
#define FLAG_HIDE_CHERRYGROVE_CITY_SILVER 0x306
#define FLAG_JOHTO_BADGE01_GET 0x307 // Zephyr
#define FLAG_JOHTO_BADGE02_GET 0x308 // Hive
#define FLAG_JOHTO_BADGE03_GET 0x309 // Plain
#define FLAG_JOHTO_BADGE04_GET 0x30A // Fog
#define FLAG_JOHTO_BADGE05_GET 0x30B // Storm
#define FLAG_JOHTO_BADGE06_GET 0x30C // Mineral
#define FLAG_JOHTO_BADGE07_GET 0x30D // Glacier
#define FLAG_JOHTO_BADGE08_GET 0x30E // Rising
#define FLAG_HIDE_SPROUT_TOWER_SILVER 0x30F
#define FLAG_GOT_HM05_FROM_ELDER 0x310
#define FLAG_HIDE_VIOLET_CITY_GOLD 0x311
#define FLAG_GOT_TM_FROM_FALKNER 0x312
#define FLAG_HIDE_SLOWPOKE_WELL_ROCKETS 0x313
#define FLAG_HIDE_SLOWPOKE_WELL_KURT 0x314
#define FLAG_HIDE_AZALEA_TOWN_WELL_GUARD 0x315
#define FLAG_HIDE_AZALEA_TOWN_ROCKETS 0x316
#define FLAG_HIDE_AZALEA_TOWN_SILVER 0x317
#define FLAG_HIDE_KURTS_HOUSE_KURT 0x318
#define FLAG_HIDE_KURTS_HOUSE_SLOWPOKE 0x319
#define FLAG_GOT_TM_FROM_BUGSY 0x31A
#define FLAG_GOT_BALL_FROM_KURT 0x31B
#define FLAG_HIDE_SLOWPOKE_WELL_GOLD 0x31C
#define FLAG_GOT_MIRACLE_SEED_ROUTE32 0x31D
#define FLAG_DID_TRUNKS_TRADE 0x31E
#define FLAG_HIDE_ILEX_FOREST_FARFETCHD 0x31F
#define FLAG_HIDE_ILEX_FOREST_APPRENTICE 0x320
#define FLAG_HIDE_ILEX_FOREST_CHARCOAL_MASTER 0x321
#define FLAG_HIDE_ROUTE34_DAY_CARE_MAN 0x322 // outside only while an Egg waits (was the Ilex gate's guard)
#define FLAG_GOT_HM01_FROM_CHARCOAL_MASTER 0x323
#define FLAG_GOT_CHARCOAL_IN_KILN 0x324
#define FLAG_TAUGHT_HEADBUTT_IN_ILEX_FOREST 0x325
#define FLAG_HERDED_FARFETCHD 0x326
#define FLAG_HIDE_CHARCOAL_KILN_BOSS 0x327
#define FLAG_HIDE_CHARCOAL_KILN_APPRENTICE 0x328
#define FLAG_HIDE_CHARCOAL_KILN_FARFETCHD 0x329
#define FLAG_GOT_TM12_IN_ROUTE34_ILEX_FOREST_GATE 0x32A
#define FLAG_HIDE_DAY_CARE_MAN_INSIDE 0x32B
#define FLAG_GOT_SOFT_SAND_FROM_KATE 0x32C
#define FLAG_GOT_TM45_FROM_WHITNEY 0x32D
#define FLAG_GOT_TM_FROM_GOLDENROD_RECEPTIONIST 0x32E
#define FLAG_HIDE_OLIVINE_CITY_SILVER 0x32F // Pokémon Reclamation
#define FLAG_HIDE_OLIVINE_CITY_GOLD 0x330 // Pokémon Reclamation
#define FLAG_TALKED_TO_FARMER_ABOUT_MOOMOO 0x331 // Pokémon Reclamation
#define FLAG_HEALED_MOOMOO 0x332 // Pokémon Reclamation
#define FLAG_GOT_TM44_FROM_MOOMOO_FARM 0x333 // Pokémon Reclamation
#define FLAG_GOT_HM04_IN_OLIVINE_CAFE 0x334 // Pokémon Reclamation
#define FLAG_GOT_GOOD_ROD_IN_OLIVINE 0x335 // Pokémon Reclamation
#define FLAG_DID_VOLTY_TRADE 0x336 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE38_ORAN_BERRY 0x337 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE39_ORAN_BERRY 0x338 // Pokémon Reclamation
#define FLAG_ITEM_OLIVINE_LIGHTHOUSE_3F_ETHER 0x339 // Pokémon Reclamation
#define FLAG_ITEM_OLIVINE_LIGHTHOUSE_5F_RARE_CANDY 0x33A // Pokémon Reclamation
#define FLAG_ITEM_OLIVINE_LIGHTHOUSE_5F_SUPER_REPEL 0x33B // Pokémon Reclamation
#define FLAG_ITEM_OLIVINE_LIGHTHOUSE_5F_TM34 0x33C // Pokémon Reclamation
#define FLAG_ITEM_OLIVINE_LIGHTHOUSE_6F_SUPER_POTION 0x33D // Pokémon Reclamation
#define FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS 0x33E // Pokémon Reclamation
#define FLAG_HIDE_CIANWOOD_CITY_SUICUNE 0x33F // Pokémon Reclamation
#define FLAG_HIDE_CIANWOOD_CITY_EUSINE 0x340 // Pokémon Reclamation
#define FLAG_GOT_SECRETPOTION 0x341 // Pokémon Reclamation
#define FLAG_HEALED_AMPHY 0x342 // Pokémon Reclamation
#define FLAG_HIDE_OLIVINE_LIGHTHOUSE_JASMINE 0x343 // Pokémon Reclamation
#define FLAG_HIDE_OLIVINE_GYM_JASMINE 0x344 // Pokémon Reclamation
#define FLAG_GOT_TM01_FROM_CHUCK 0x345 // Pokémon Reclamation
#define FLAG_GOT_SHUCKLE_FROM_MANIA 0x346 // Pokémon Reclamation
#define FLAG_GOT_SHARP_BEAK_FROM_MONICA 0x347 // Pokémon Reclamation
#define FLAG_MET_MONICA 0x348 // Pokémon Reclamation
#define FLAG_HIDE_CIANWOOD_GYM_BOULDER 0x349 // Pokémon Reclamation
#define FLAG_GOT_TM23_FROM_JASMINE 0x34A // Pokémon Reclamation
#define FLAG_HIDE_ROUTE42_SUICUNE 0x34B // Pokémon Reclamation
#define FLAG_CLEARED_ROCKET_HIDEOUT 0x34C // Pokémon Reclamation
#define FLAG_HIDE_LAKE_OF_RAGE_CIVILIANS 0x34D // Pokémon Reclamation
#define FLAG_HIDE_LAKE_OF_RAGE_LANCE 0x34E // Pokémon Reclamation
#define FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS 0x34F // Pokémon Reclamation
#define FLAG_DECIDED_TO_HELP_LANCE 0x350 // Pokémon Reclamation
#define FLAG_REFUSED_TO_HELP_LANCE 0x351 // Pokémon Reclamation
#define FLAG_HIDE_ROUTE43_GATE_ROCKETS 0x352 // Pokémon Reclamation
#define FLAG_HIDE_MAHOGANY_TOWN_FISHER 0x353 // Pokémon Reclamation
#define FLAG_GOT_TM10_FROM_HIDDEN_POWER_HOUSE 0x354 // Pokémon Reclamation
#define FLAG_MET_WESLEY 0x355 // Pokémon Reclamation
#define FLAG_GOT_BLACK_BELT_FROM_WESLEY 0x356 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE42_ULTRA_BALL 0x357 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE42_SUPER_POTION 0x358 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE43_MAX_ETHER 0x359 // Pokémon Reclamation
#define FLAG_ITEM_ROUTE43_PERSIM_BERRY 0x35A // Pokémon Reclamation
#define FLAG_ITEM_LAKE_OF_RAGE_ELIXIR 0x35B // Pokémon Reclamation
#define FLAG_ITEM_LAKE_OF_RAGE_TM17 0x35C // Pokémon Reclamation
#define FLAG_SAW_RED_GYARADOS 0x35D // Pokémon Reclamation
#define FLAG_GOT_HM09 0x35E // Pokémon Reclamation
#define FLAG_HIDE_MAHOGANY_MART_LANCE 0x35F // Pokémon Reclamation
#define FLAG_UNCOVERED_MAHOGANY_MART_STAIRS 0x360 // Pokémon Reclamation
#define FLAG_HIDE_MAHOGANY_MART_GRANNY 0x361 // Pokémon Reclamation
#define FLAG_TURNED_OFF_SECURITY_CAMERAS 0x362 // Pokémon Reclamation
#define FLAG_SECURITY_CAMERA_1 0x363 // Pokémon Reclamation
#define FLAG_SECURITY_CAMERA_2 0x364 // Pokémon Reclamation
#define FLAG_SECURITY_CAMERA_3 0x365 // Pokémon Reclamation
#define FLAG_SECURITY_CAMERA_4 0x366 // Pokémon Reclamation
#define FLAG_SECURITY_CAMERA_5 0x367 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_1 0x368 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_2 0x369 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_3 0x36A // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_4 0x36B // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_5 0x36C // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_6 0x36D // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_7 0x36E // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_8 0x36F // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_9 0x370 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_10 0x371 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_11 0x372 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_12 0x373 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_13 0x374 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_14 0x375 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_15 0x376 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_16 0x377 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_17 0x378 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_18 0x379 // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_19 0x37A // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_20 0x37B // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_21 0x37C // Pokémon Reclamation
#define FLAG_EXPLODING_TRAP_22 0x37D // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_B2F_EXECUTIVE 0x37E // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE 0x37F // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_B2F_DRAGONITE 0x380 // Pokémon Reclamation
#define FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_1 0x381 // Pokémon Reclamation
#define FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_2 0x382 // Pokémon Reclamation
#define FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_3 0x383 // Pokémon Reclamation
#define FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER 0x384 // Pokémon Reclamation
#define FLAG_LEARNED_HAIL_GIOVANNI 0x385 // Pokémon Reclamation
#define FLAG_LEARNED_SLOWPOKETAIL 0x386 // Pokémon Reclamation
#define FLAG_LEARNED_RATICATE_TAIL 0x387 // Pokémon Reclamation
#define FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE 0x388 // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE 0x389 // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE 0x38A // Pokémon Reclamation
#define FLAG_HIDE_TEAM_ROCKET_BASE_SILVER 0x38B // Pokémon Reclamation
#define FLAG_GOT_TM13_FROM_PRYCE 0x38C // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B1F_HYPER_POTION 0x38D // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B1F_NUGGET 0x38E // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B1F_GUARD_SPEC 0x38F // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B2F_TM46 0x390 // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B3F_PROTEIN 0x391 // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B3F_X_SPECIAL 0x392 // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B3F_FULL_HEAL 0x393 // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B3F_ICE_HEAL 0x394 // Pokémon Reclamation
#define FLAG_ITEM_TEAM_ROCKET_BASE_B3F_ULTRA_BALL 0x395 // Pokémon Reclamation
#define FLAG_GOT_TM36_FROM_ROUTE43_GATE_OFFICER 0x396 // Pokémon Reclamation
#define FLAG_0x397               0x397
#define FLAG_0x398               0x398
#define FLAG_0x399               0x399
#define FLAG_0x39A               0x39A
#define FLAG_0x39B               0x39B
#define FLAG_0x39C               0x39C
#define FLAG_0x39D               0x39D
#define FLAG_0x39E               0x39E
#define FLAG_0x39F               0x39F
#define FLAG_0x3A0               0x3A0
#define FLAG_0x3A1               0x3A1
#define FLAG_0x3A2               0x3A2
#define FLAG_0x3A3               0x3A3
#define FLAG_0x3A4               0x3A4
#define FLAG_0x3A5               0x3A5
#define FLAG_0x3A6               0x3A6
#define FLAG_0x3A7               0x3A7
#define FLAG_0x3A8               0x3A8
#define FLAG_0x3A9               0x3A9
#define FLAG_0x3AA               0x3AA
#define FLAG_0x3AB               0x3AB
#define FLAG_0x3AC               0x3AC
#define FLAG_0x3AD               0x3AD
#define FLAG_0x3AE               0x3AE
#define FLAG_0x3AF               0x3AF
#define FLAG_0x3B0               0x3B0
#define FLAG_0x3B1               0x3B1
#define FLAG_0x3B2               0x3B2
#define FLAG_0x3B3               0x3B3
#define FLAG_0x3B4               0x3B4
#define FLAG_0x3B5               0x3B5
#define FLAG_0x3B6               0x3B6
#define FLAG_0x3B7               0x3B7
#define FLAG_0x3B8               0x3B8
#define FLAG_0x3B9               0x3B9
#define FLAG_0x3BA               0x3BA
#define FLAG_0x3BB               0x3BB
#define FLAG_0x3BC               0x3BC
#define FLAG_0x3BD               0x3BD
#define FLAG_0x3BE               0x3BE
#define FLAG_0x3BF               0x3BF
#define FLAG_0x3C0               0x3C0
#define FLAG_0x3C1               0x3C1
#define FLAG_0x3C2               0x3C2
#define FLAG_0x3C3               0x3C3
#define FLAG_0x3C4               0x3C4
#define FLAG_0x3C5               0x3C5
#define FLAG_0x3C6               0x3C6
#define FLAG_0x3C7               0x3C7
#define FLAG_0x3C8               0x3C8
#define FLAG_0x3C9               0x3C9
#define FLAG_0x3CA               0x3CA
#define FLAG_0x3CB               0x3CB
#define FLAG_0x3CC               0x3CC
#define FLAG_0x3CD               0x3CD
#define FLAG_0x3CE               0x3CE
#define FLAG_0x3CF               0x3CF
#define FLAG_HIDE_RECLAMATION_MAX 0x3D0 // MAX in GIOVANNI's office (TeamRocketBase_B3F) for the Reclamation
#define FLAG_0x3D1               0x3D1
#define FLAG_0x3D2               0x3D2
#define FLAG_0x3D3               0x3D3
#define FLAG_0x3D4               0x3D4
#define FLAG_0x3D5               0x3D5
#define FLAG_0x3D6               0x3D6
#define FLAG_0x3D7               0x3D7
#define FLAG_MYSTERY_GIFT_DONE   0x3D8
#define FLAG_MYSTERY_GIFT_1      0x3D9
#define FLAG_MYSTERY_GIFT_2      0x3DA
#define FLAG_MYSTERY_GIFT_3      0x3DB
#define FLAG_MYSTERY_GIFT_4      0x3DC
#define FLAG_MYSTERY_GIFT_5      0x3DD
#define FLAG_MYSTERY_GIFT_6      0x3DE
#define FLAG_MYSTERY_GIFT_7      0x3DF
#define FLAG_MYSTERY_GIFT_8      0x3E0
#define FLAG_MYSTERY_GIFT_9      0x3E1
#define FLAG_MYSTERY_GIFT_10     0x3E2
#define FLAG_MYSTERY_GIFT_11     0x3E3
#define FLAG_MYSTERY_GIFT_12     0x3E4
#define FLAG_MYSTERY_GIFT_13     0x3E5
#define FLAG_MYSTERY_GIFT_14     0x3E6
#define FLAG_MYSTERY_GIFT_15     0x3E7

#define FLAG_HIDDEN_ITEMS_START 1000 // 0x3E8

#define FLAG_HIDDEN_ITEM_VIRIDIAN_FOREST_POTION                            (FLAG_HIDDEN_ITEMS_START +   0)
#define FLAG_HIDDEN_ITEM_VIRIDIAN_FOREST_ANTIDOTE                          (FLAG_HIDDEN_ITEMS_START +   1)
#define FLAG_HIDDEN_ITEM_MT_MOON_B2F_MOON_STONE                            (FLAG_HIDDEN_ITEMS_START +   2)
#define FLAG_HIDDEN_ITEM_MT_MOON_B2F_ETHER                                 (FLAG_HIDDEN_ITEMS_START +   3)
#define FLAG_HIDDEN_ITEM_ROUTE25_ELIXIR                                    (FLAG_HIDDEN_ITEMS_START +   4)
#define FLAG_HIDDEN_ITEM_ROUTE25_ETHER                                     (FLAG_HIDDEN_ITEMS_START +   5)
#define FLAG_HIDDEN_ITEM_ROUTE9_ETHER                                      (FLAG_HIDDEN_ITEMS_START +   6)
#define FLAG_HIDDEN_ITEM_ILEX_FOREST_ETHER                                       (FLAG_HIDDEN_ITEMS_START +   7)
#define FLAG_HIDDEN_ITEM_SSANNE_B1F_CORRIDOR_HYPER_POTION                  (FLAG_HIDDEN_ITEMS_START +   8)
#define FLAG_HIDDEN_ITEM_ROUTE10_SUPER_POTION                              (FLAG_HIDDEN_ITEMS_START +   9)
#define FLAG_HIDDEN_ITEM_ROUTE10_MAX_ETHER                                 (FLAG_HIDDEN_ITEMS_START +  10)
#define FLAG_HIDDEN_ITEM_ROCKET_HIDEOUT_B1F_PP_UP                          (FLAG_HIDDEN_ITEMS_START +  11)
#define FLAG_HIDDEN_ITEM_ROCKET_HIDEOUT_B3F_NUGGET                         (FLAG_HIDDEN_ITEMS_START +  12)
#define FLAG_HIDDEN_ITEM_ROCKET_HIDEOUT_B4F_NEST_BALL                      (FLAG_HIDDEN_ITEMS_START +  13)
#define FLAG_HIDDEN_ITEM_POKEMON_TOWER_5F_BIG_MUSHROOM                     (FLAG_HIDDEN_ITEMS_START +  14)
#define FLAG_HIDDEN_ITEM_ROUTE13_PP_UP                                     (FLAG_HIDDEN_ITEMS_START +  15)
#define FLAG_HIDDEN_ITEM_ILEX_FOREST_SUPER_POTION                                       (FLAG_HIDDEN_ITEMS_START +  16)
#define FLAG_HIDDEN_ITEM_ROUTE17_RARE_CANDY                                (FLAG_HIDDEN_ITEMS_START +  17)
#define FLAG_HIDDEN_ITEM_ROUTE17_FULL_RESTORE                              (FLAG_HIDDEN_ITEMS_START +  18)
#define FLAG_HIDDEN_ITEM_ROUTE17_PP_UP                                     (FLAG_HIDDEN_ITEMS_START +  19)
#define FLAG_HIDDEN_ITEM_ROUTE17_MAX_REVIVE                                (FLAG_HIDDEN_ITEMS_START +  20)
#define FLAG_HIDDEN_ITEM_ROUTE17_MAX_ELIXIR                                (FLAG_HIDDEN_ITEMS_START +  21)
#define FLAG_HIDDEN_ITEM_SAFARI_ZONE_CENTER_LEAF_STONE                     (FLAG_HIDDEN_ITEMS_START +  22)
#define FLAG_HIDDEN_ITEM_SAFARI_ZONE_WEST_REVIVE                           (FLAG_HIDDEN_ITEMS_START +  23)
#define FLAG_HIDDEN_ITEM_SILPH_CO_5F_ELIXIR                                (FLAG_HIDDEN_ITEMS_START +  24)
#define FLAG_HIDDEN_ITEM_SILPH_CO_9F_MAX_POTION                            (FLAG_HIDDEN_ITEMS_START +  25)
#define FLAG_HIDDEN_ITEM_SAFFRON_CITY_COPYCATS_HOUSE_2F_NUGGET             (FLAG_HIDDEN_ITEMS_START +  26)
#define FLAG_HIDDEN_ITEM_POWER_PLANT_MAX_ELIXIR                            (FLAG_HIDDEN_ITEMS_START +  27)
#define FLAG_HIDDEN_ITEM_POWER_PLANT_THUNDER_STONE                         (FLAG_HIDDEN_ITEMS_START +  28)
#define FLAG_HIDDEN_ITEM_SEAFOAM_ISLANDS_B3F_NUGGET                        (FLAG_HIDDEN_ITEMS_START +  29)
#define FLAG_HIDDEN_ITEM_SEAFOAM_ISLANDS_B4F_WATER_STONE                   (FLAG_HIDDEN_ITEMS_START +  30)
#define FLAG_HIDDEN_ITEM_POKEMON_MANSION_1F_MOON_STONE                     (FLAG_HIDDEN_ITEMS_START +  31)
#define FLAG_HIDDEN_ITEM_POKEMON_MANSION_3F_RARE_CANDY                     (FLAG_HIDDEN_ITEMS_START +  32)
#define FLAG_HIDDEN_ITEM_POKEMON_MANSION_B1F_ELIXIR                        (FLAG_HIDDEN_ITEMS_START +  33)
#define FLAG_HIDDEN_ITEM_ROUTE23_FULL_RESTORE                              (FLAG_HIDDEN_ITEMS_START +  34)
#define FLAG_HIDDEN_ITEM_ROUTE23_ULTRA_BALL                                (FLAG_HIDDEN_ITEMS_START +  35)
#define FLAG_HIDDEN_ITEM_ROUTE23_MAX_ETHER                                 (FLAG_HIDDEN_ITEMS_START +  36)
#define FLAG_HIDDEN_ITEM_VICTORY_ROAD_1F_ULTRA_BALL                        (FLAG_HIDDEN_ITEMS_START +  37)
#define FLAG_HIDDEN_ITEM_VICTORY_ROAD_1F_FULL_RESTORE                      (FLAG_HIDDEN_ITEMS_START +  38)
#define FLAG_HIDDEN_ITEM_CERULEAN_CAVE_1F_ULTRA_BALL                       (FLAG_HIDDEN_ITEMS_START +  39)
#define FLAG_HIDDEN_ITEM_ILEX_FOREST_FULL_HEAL                                       (FLAG_HIDDEN_ITEMS_START +  40)
#define FLAG_HIDDEN_ITEM_ROUTE11_ESCAPE_ROPE                               (FLAG_HIDDEN_ITEMS_START +  41)
#define FLAG_HIDDEN_ITEM_ROUTE12_HYPER_POTION                              (FLAG_HIDDEN_ITEMS_START +  42)
#define FLAG_HIDDEN_ITEM_ROUTE34_RARE_CANDY                                       (FLAG_HIDDEN_ITEMS_START +  43)
#define FLAG_HIDDEN_ITEM_ROUTE34_SUPER_POTION                                       (FLAG_HIDDEN_ITEMS_START +  44)
#define FLAG_HIDDEN_ITEM_NATIONAL_PARK_FULL_HEAL                                 (FLAG_HIDDEN_ITEMS_START +  45)
#define FLAG_HIDDEN_ITEM_ROUTE37_ETHER                                     (FLAG_HIDDEN_ITEMS_START +  46)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_PP_UP                                (FLAG_HIDDEN_ITEMS_START +  47)
#define FLAG_HIDDEN_ITEM_VERMILION_CITY_MAX_ETHER                          (FLAG_HIDDEN_ITEMS_START +  48)
#define FLAG_HIDDEN_ITEM_CERULEAN_CITY_RARE_CANDY                          (FLAG_HIDDEN_ITEMS_START +  49)
#define FLAG_HIDDEN_ITEM_ROUTE4_GREAT_BALL                                 (FLAG_HIDDEN_ITEMS_START +  50)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS                    (FLAG_HIDDEN_ITEMS_START +  51)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_2                  (FLAG_HIDDEN_ITEMS_START +  52)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_3                  (FLAG_HIDDEN_ITEMS_START +  53)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_4                  (FLAG_HIDDEN_ITEMS_START +  54)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_5                  (FLAG_HIDDEN_ITEMS_START +  55)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_6                  (FLAG_HIDDEN_ITEMS_START +  56)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_7                  (FLAG_HIDDEN_ITEMS_START +  57)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_8                  (FLAG_HIDDEN_ITEMS_START +  58)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_9                  (FLAG_HIDDEN_ITEMS_START +  59)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_10                 (FLAG_HIDDEN_ITEMS_START +  60)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_11                 (FLAG_HIDDEN_ITEMS_START +  61)
#define FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_12                 (FLAG_HIDDEN_ITEMS_START +  62)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_SEVAULT_CANYON_CHERI_BERRY           (FLAG_HIDDEN_ITEMS_START +  63)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_4           (FLAG_HIDDEN_ITEMS_START +  64)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE             (FLAG_HIDDEN_ITEMS_START +  65)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_2           (FLAG_HIDDEN_ITEMS_START +  66)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_3           (FLAG_HIDDEN_ITEMS_START +  67)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_ROCKET_WAREHOUSE_NEST_BALL            (FLAG_HIDDEN_ITEMS_START +  68)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_ROCKET_WAREHOUSE_NET_BALL             (FLAG_HIDDEN_ITEMS_START +  69)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_POTION        (FLAG_HIDDEN_ITEMS_START +  70)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ANTIDOTE      (FLAG_HIDDEN_ITEMS_START +  71)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_PARALYZE_HEAL (FLAG_HIDDEN_ITEMS_START +  72)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_AWAKENING     (FLAG_HIDDEN_ITEMS_START +  73)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_BURN_HEAL     (FLAG_HIDDEN_ITEMS_START +  74)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ICE_HEAL      (FLAG_HIDDEN_ITEMS_START +  75)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ETHER         (FLAG_HIDDEN_ITEMS_START +  76)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_POTION          (FLAG_HIDDEN_ITEMS_START +  77)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_ANTIDOTE        (FLAG_HIDDEN_ITEMS_START +  78)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_PARALYZE_HEAL   (FLAG_HIDDEN_ITEMS_START +  79)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_AWAKENING       (FLAG_HIDDEN_ITEMS_START +  80)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_BURN_HEAL       (FLAG_HIDDEN_ITEMS_START +  81)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_ICE_HEAL        (FLAG_HIDDEN_ITEMS_START +  82)
#define FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_EAST_WEST_TUNNEL_ETHER           (FLAG_HIDDEN_ITEMS_START +  83)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM                         (FLAG_HIDDEN_ITEMS_START +  84)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_2                       (FLAG_HIDDEN_ITEMS_START +  85)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_3                       (FLAG_HIDDEN_ITEMS_START +  86)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM                          (FLAG_HIDDEN_ITEMS_START +  87)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_2                        (FLAG_HIDDEN_ITEMS_START +  88)
#define FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_3                        (FLAG_HIDDEN_ITEMS_START +  89)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_RAZZ_BERRY              (FLAG_HIDDEN_ITEMS_START +  90)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_BLUK_BERRY              (FLAG_HIDDEN_ITEMS_START +  91)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_NANAB_BERRY             (FLAG_HIDDEN_ITEMS_START +  92)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_WEPEAR_BERRY            (FLAG_HIDDEN_ITEMS_START +  93)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_ORAN_BERRY              (FLAG_HIDDEN_ITEMS_START +  94)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_CHERI_BERRY             (FLAG_HIDDEN_ITEMS_START +  95)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_CHESTO_BERRY            (FLAG_HIDDEN_ITEMS_START +  96)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_PECHA_BERRY             (FLAG_HIDDEN_ITEMS_START +  97)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_RAWST_BERRY             (FLAG_HIDDEN_ITEMS_START +  98)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_ASPEAR_BERRY            (FLAG_HIDDEN_ITEMS_START +  99)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_PERSIM_BERRY            (FLAG_HIDDEN_ITEMS_START + 100)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_PINAP_BERRY             (FLAG_HIDDEN_ITEMS_START + 101)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BERRY_FOREST_LUM_BERRY               (FLAG_HIDDEN_ITEMS_START + 102)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_STARDUST                (FLAG_HIDDEN_ITEMS_START + 103)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_STARDUST_2              (FLAG_HIDDEN_ITEMS_START + 104)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_PEARL                   (FLAG_HIDDEN_ITEMS_START + 105)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_PEARL_2                 (FLAG_HIDDEN_ITEMS_START + 106)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_ULTRA_BALL              (FLAG_HIDDEN_ITEMS_START + 107)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_ULTRA_BALL_2            (FLAG_HIDDEN_ITEMS_START + 108)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_STAR_PIECE              (FLAG_HIDDEN_ITEMS_START + 109)
#define FLAG_HIDDEN_ITEM_ONE_ISLAND_TREASURE_BEACH_BIG_PEARL               (FLAG_HIDDEN_ITEMS_START + 110)
#define FLAG_HIDDEN_ITEM_TWO_ISLAND_CAPE_BRINK_RARE_CANDY                  (FLAG_HIDDEN_ITEMS_START + 111)
#define FLAG_HIDDEN_ITEM_PEWTER_CITY_POKE_BALL                             (FLAG_HIDDEN_ITEMS_START + 112)
#define FLAG_HIDDEN_ITEM_ROUTE3_ORAN_BERRY                                 (FLAG_HIDDEN_ITEMS_START + 113)
#define FLAG_HIDDEN_ITEM_ROUTE4_PERSIM_BERRY                               (FLAG_HIDDEN_ITEMS_START + 114)
#define FLAG_HIDDEN_ITEM_ROUTE24_PECHA_BERRY                               (FLAG_HIDDEN_ITEMS_START + 115)
#define FLAG_HIDDEN_ITEM_ROUTE25_ORAN_BERRY                                (FLAG_HIDDEN_ITEMS_START + 116)
#define FLAG_HIDDEN_ITEM_ROUTE25_BLUK_BERRY                                (FLAG_HIDDEN_ITEMS_START + 117)
#define FLAG_HIDDEN_ITEM_ROUTE6_SITRUS_BERRY                               (FLAG_HIDDEN_ITEMS_START + 118)
#define FLAG_HIDDEN_ITEM_ROUTE6_RARE_CANDY                                 (FLAG_HIDDEN_ITEMS_START + 119)
#define FLAG_HIDDEN_ITEM_SSANNE_KITCHEN_PECHA_BERRY                        (FLAG_HIDDEN_ITEMS_START + 120)
#define FLAG_HIDDEN_ITEM_SSANNE_KITCHEN_CHERI_BERRY                        (FLAG_HIDDEN_ITEMS_START + 121)
#define FLAG_HIDDEN_ITEM_SSANNE_KITCHEN_CHESTO_BERRY                       (FLAG_HIDDEN_ITEMS_START + 122)
#define FLAG_HIDDEN_ITEM_ROUTE9_RARE_CANDY                                 (FLAG_HIDDEN_ITEMS_START + 123)
#define FLAG_HIDDEN_ITEM_ECRUTEAK_CITY_HYPER_POTION                        (FLAG_HIDDEN_ITEMS_START + 124)
#define FLAG_HIDDEN_ITEM_ROUTE10_PERSIM_BERRY                              (FLAG_HIDDEN_ITEMS_START + 125)
#define FLAG_HIDDEN_ITEM_ROUTE10_CHERI_BERRY                               (FLAG_HIDDEN_ITEMS_START + 126)
#define FLAG_HIDDEN_ITEM_ROUTE8_RAWST_BERRY                                (FLAG_HIDDEN_ITEMS_START + 127)
#define FLAG_HIDDEN_ITEM_ROUTE8_LUM_BERRY                                  (FLAG_HIDDEN_ITEMS_START + 128)
#define FLAG_HIDDEN_ITEM_ROUTE8_LEPPA_BERRY                                (FLAG_HIDDEN_ITEMS_START + 129)
#define FLAG_HIDDEN_ITEM_ROUTE12_RARE_CANDY                                (FLAG_HIDDEN_ITEMS_START + 130)
#define FLAG_HIDDEN_ITEM_ROUTE12_LEFTOVERS                                 (FLAG_HIDDEN_ITEMS_START + 131)
#define FLAG_HIDDEN_ITEM_ROUTE16_LEFTOVERS                                 (FLAG_HIDDEN_ITEMS_START + 132)
#define FLAG_HIDDEN_ITEM_FUCHSIA_CITY_MAX_REVIVE                           (FLAG_HIDDEN_ITEMS_START + 133)
#define FLAG_HIDDEN_ITEM_ROCKET_HIDEOUT_B4F_NET_BALL                       (FLAG_HIDDEN_ITEMS_START + 134)
#define FLAG_HIDDEN_ITEM_SILPH_CO_2F_ULTRA_BALL                            (FLAG_HIDDEN_ITEMS_START + 135)
#define FLAG_HIDDEN_ITEM_SILPH_CO_3F_PROTEIN                               (FLAG_HIDDEN_ITEMS_START + 136)
#define FLAG_HIDDEN_ITEM_SILPH_CO_4F_IRON                                  (FLAG_HIDDEN_ITEMS_START + 137)
#define FLAG_HIDDEN_ITEM_SILPH_CO_5F_PP_UP                                 (FLAG_HIDDEN_ITEMS_START + 138)
#define FLAG_HIDDEN_ITEM_SILPH_CO_6F_CARBOS                                (FLAG_HIDDEN_ITEMS_START + 139)
#define FLAG_HIDDEN_ITEM_SILPH_CO_7F_ZINC                                  (FLAG_HIDDEN_ITEMS_START + 140)
#define FLAG_HIDDEN_ITEM_SILPH_CO_8F_NUGGET                                (FLAG_HIDDEN_ITEMS_START + 141)
#define FLAG_HIDDEN_ITEM_SILPH_CO_9F_CALCIUM                               (FLAG_HIDDEN_ITEMS_START + 142)
#define FLAG_HIDDEN_ITEM_SILPH_CO_10F_HP_UP                                (FLAG_HIDDEN_ITEMS_START + 143)
#define FLAG_HIDDEN_ITEM_SILPH_CO_11F_REVIVE                               (FLAG_HIDDEN_ITEMS_START + 144)
#define FLAG_HIDDEN_ITEM_ROUTE23_LUM_BERRY                                 (FLAG_HIDDEN_ITEMS_START + 145)
#define FLAG_HIDDEN_ITEM_ROUTE23_SITRUS_BERRY                              (FLAG_HIDDEN_ITEMS_START + 146)
#define FLAG_HIDDEN_ITEM_ROUTE23_ASPEAR_BERRY                              (FLAG_HIDDEN_ITEMS_START + 147)
#define FLAG_HIDDEN_ITEM_ROUTE23_LEPPA_BERRY                               (FLAG_HIDDEN_ITEMS_START + 148)
#define FLAG_HIDDEN_ITEM_ROUTE14_ZINC                                      (FLAG_HIDDEN_ITEMS_START + 149)
#define FLAG_HIDDEN_ITEM_ROUTE9_CHESTO_BERRY                               (FLAG_HIDDEN_ITEMS_START + 150)
#define FLAG_HIDDEN_ITEM_ROUTE10_NANAB_BERRY                               (FLAG_HIDDEN_ITEMS_START + 151)
#define FLAG_HIDDEN_ITEM_ROUTE7_WEPEAR_BERRY                               (FLAG_HIDDEN_ITEMS_START + 152)
#define FLAG_HIDDEN_ITEM_ROUTE20_STARDUST                                  (FLAG_HIDDEN_ITEMS_START + 153)
#define FLAG_HIDDEN_ITEM_ROUTE21_NORTH_PEARL                               (FLAG_HIDDEN_ITEMS_START + 154)
#define FLAG_HIDDEN_ITEM_ROUTE23_MAX_ELIXIR                                (FLAG_HIDDEN_ITEMS_START + 155)
#define FLAG_HIDDEN_ITEM_ROUTE4_RAZZ_BERRY                                 (FLAG_HIDDEN_ITEMS_START + 156)
#define FLAG_HIDDEN_ITEM_ROUTE14_PINAP_BERRY                               (FLAG_HIDDEN_ITEMS_START + 157)
#define FLAG_HIDDEN_ITEM_MT_EMBER_EXTERIOR_FIRE_STONE                      (FLAG_HIDDEN_ITEMS_START + 158)
#define FLAG_HIDDEN_ITEM_POKEMON_TOWER_7F_SOOTHE_BELL                      (FLAG_HIDDEN_ITEMS_START + 159)
#define FLAG_HIDDEN_ITEM_NAVEL_ROCK_SUMMIT_SACRED_ASH                      (FLAG_HIDDEN_ITEMS_START + 160)
#define FLAG_HIDDEN_ITEM_TWO_ISLAND_CAPE_BRINK_PP_MAX                      (FLAG_HIDDEN_ITEMS_START + 161)
#define FLAG_HIDDEN_ITEM_MT_EMBER_EXTERIOR_ULTRA_BALL                      (FLAG_HIDDEN_ITEMS_START + 162)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_DUNSPARCE_TUNNEL_NUGGET              (FLAG_HIDDEN_ITEMS_START + 163)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_PP_UP                                (FLAG_HIDDEN_ITEMS_START + 164)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BOND_BRIDGE_MAX_REPEL                (FLAG_HIDDEN_ITEMS_START + 165)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BOND_BRIDGE_PEARL                    (FLAG_HIDDEN_ITEMS_START + 166)
#define FLAG_HIDDEN_ITEM_THREE_ISLAND_BOND_BRIDGE_STARDUST                 (FLAG_HIDDEN_ITEMS_START + 167)
#define FLAG_HIDDEN_ITEM_FOUR_ISLAND_PEARL                                 (FLAG_HIDDEN_ITEMS_START + 168)
#define FLAG_HIDDEN_ITEM_FOUR_ISLAND_ULTRA_BALL                            (FLAG_HIDDEN_ITEMS_START + 169)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_MEMORIAL_PILLAR_BIG_PEARL             (FLAG_HIDDEN_ITEMS_START + 170)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_MEMORIAL_PILLAR_RAZZ_BERRY            (FLAG_HIDDEN_ITEMS_START + 171)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_MEMORIAL_PILLAR_SITRUS_BERRY          (FLAG_HIDDEN_ITEMS_START + 172)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_MEMORIAL_PILLAR_BLUK_BERRY            (FLAG_HIDDEN_ITEMS_START + 173)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_RESORT_GORGEOUS_NEST_BALL             (FLAG_HIDDEN_ITEMS_START + 174)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_RESORT_GORGEOUS_STARDUST              (FLAG_HIDDEN_ITEMS_START + 175)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_RESORT_GORGEOUS_STAR_PIECE            (FLAG_HIDDEN_ITEMS_START + 176)
#define FLAG_HIDDEN_ITEM_FIVE_ISLAND_RESORT_GORGEOUS_STARDUST_2            (FLAG_HIDDEN_ITEMS_START + 177)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_OUTCAST_ISLAND_STAR_PIECE              (FLAG_HIDDEN_ITEMS_START + 178)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_OUTCAST_ISLAND_NET_BALL                (FLAG_HIDDEN_ITEMS_START + 179)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_GREEN_PATH_ULTRA_BALL                  (FLAG_HIDDEN_ITEMS_START + 180)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_WATER_PATH_ASPEAR_BERRY                (FLAG_HIDDEN_ITEMS_START + 181)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_WATER_PATH_ORAN_BERRY                  (FLAG_HIDDEN_ITEMS_START + 182)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_WATER_PATH_PINAP_BERRY                 (FLAG_HIDDEN_ITEMS_START + 183)
#define FLAG_HIDDEN_ITEM_SIX_ISLAND_LEPPA_BERRY                            (FLAG_HIDDEN_ITEMS_START + 184)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TRAINER_TOWER_BIG_PEARL              (FLAG_HIDDEN_ITEMS_START + 185)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TRAINER_TOWER_PEARL                  (FLAG_HIDDEN_ITEMS_START + 186)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_TRAINER_TOWER_NANAB_BERRY            (FLAG_HIDDEN_ITEMS_START + 187)
#define FLAG_HIDDEN_ITEM_SEVEN_ISLAND_SEVAULT_CANYON_ENTRANCE_RAWST_BERRY  (FLAG_HIDDEN_ITEMS_START + 188)
#define FLAG_HIDDEN_ITEM_VIRIDIAN_CITY_GYM_MACHO_BRACE                     (FLAG_HIDDEN_ITEMS_START + 189)
#define FLAG_HIDDEN_ITEM_SSANNE_EXTERIOR_LAVA_COOKIE                       (FLAG_HIDDEN_ITEMS_START + 190)

// Unused hidden item flags
#define FLAG_HIDDEN_ITEM_BURNED_TOWER_1F_ETHER (FLAG_HIDDEN_ITEMS_START + 191) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_BURNED_TOWER_1F_ULTRA_BALL (FLAG_HIDDEN_ITEMS_START + 192) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_ROUTE39_NUGGET (FLAG_HIDDEN_ITEMS_START + 193) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_OLIVINE_LIGHTHOUSE_5F_HYPER_POTION (FLAG_HIDDEN_ITEMS_START + 194) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_ROUTE40_HYPER_POTION (FLAG_HIDDEN_ITEMS_START + 195) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_CIANWOOD_CITY_REVIVE (FLAG_HIDDEN_ITEMS_START + 196) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_CIANWOOD_CITY_MAX_ETHER (FLAG_HIDDEN_ITEMS_START + 197) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_LAKE_OF_RAGE_FULL_RESTORE (FLAG_HIDDEN_ITEMS_START + 198) // Pokémon Reclamation
#define FLAG_HIDDEN_ITEM_LAKE_OF_RAGE_RARE_CANDY (FLAG_HIDDEN_ITEMS_START + 199) // Pokémon Reclamation: the last slot before FLAG_DEFEATED_BROCK (0x4B0)
#define FLAG_GOT_MASTER_BALL_FROM_ELM    0x4AB // Pokémon Reclamation: ELM's thanks, once CLAIR's badge is won
#define FLAG_GOT_TOGEPI_EGG_FROM_ELM    0x4AC // Pokémon Reclamation: his aide brings it outside FALKNER's Gym
#define FLAG_GOT_EXP_SHARE_IN_AZALEA    0x4AD // Pokémon Reclamation: from the aide in AZALEA's POKeMON CENTER
#define FLAG_BEAT_MAX_IN_SLOWPOKE_WELL  0x4AE // Pokémon Reclamation: the battle the player is meant to lose (his trainer flag is set either way)
#define FLAG_GOT_LUXURY_BALLS_FROM_KURT 0x4AF // Pokémon Reclamation: his gift for that win

// Boss clear flags, 1200
#define FLAG_DEFEATED_BROCK           0x4B0
#define FLAG_DEFEATED_MISTY           0x4B1
#define FLAG_DEFEATED_LT_SURGE        0x4B2
#define FLAG_DEFEATED_ERIKA           0x4B3
#define FLAG_DEFEATED_KOGA            0x4B4
#define FLAG_DEFEATED_SABRINA         0x4B5
#define FLAG_DEFEATED_BLAINE          0x4B6
#define FLAG_DEFEATED_LEADER_GIOVANNI 0x4B7
#define FLAG_DEFEATED_LORELEI         0x4B8
#define FLAG_DEFEATED_BRUNO           0x4B9
#define FLAG_DEFEATED_AGATHA          0x4BA
#define FLAG_DEFEATED_LANCE           0x4BB
#define FLAG_DEFEATED_CHAMP           0x4BC

// Unused?
#define FLAG_HIDDEN_ITEM_ROUTE44_ELIXIR (FLAG_HIDDEN_ITEMS_START + 213) // Pokémon Reclamation (0x4BD): hidden-item flags are stored as an 8-bit offset from FLAG_HIDDEN_ITEMS_START, so free flags up to 0x4E7 work
#define FLAG_HIDDEN_ITEM_ICE_PATH_B1F_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 214) // Pokémon Reclamation (0x4BE): hidden-item flags are stored as an 8-bit offset from FLAG_HIDDEN_ITEMS_START, so free flags up to 0x4E7 work
#define FLAG_HIDDEN_ITEM_ICE_PATH_B2F_MAHOGANY_SIDE_CARBOS (FLAG_HIDDEN_ITEMS_START + 215) // Pokémon Reclamation (0x4BF): hidden-item flags are stored as an 8-bit offset from FLAG_HIDDEN_ITEMS_START, so free flags up to 0x4E7 work
#define FLAG_HIDDEN_ITEM_ICE_PATH_B2F_BLACKTHORN_SIDE_ICE_HEAL (FLAG_HIDDEN_ITEMS_START + 216) // Pokémon Reclamation (0x4C0): hidden-item flags are stored as an 8-bit offset from FLAG_HIDDEN_ITEMS_START, so free flags up to 0x4E7 work
#define FLAG_HIDDEN_ITEM_DRAGONS_DEN_B1F_REVIVE (FLAG_HIDDEN_ITEMS_START + 217) // Pokémon Reclamation (0x4C1)
#define FLAG_HIDDEN_ITEM_DRAGONS_DEN_B1F_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 218) // Pokémon Reclamation (0x4C2)
#define FLAG_HIDDEN_ITEM_DRAGONS_DEN_B1F_MAX_ELIXIR (FLAG_HIDDEN_ITEMS_START + 219) // Pokémon Reclamation (0x4C3)
#define FLAG_HIDDEN_ITEM_ROUTE45_PP_UP (FLAG_HIDDEN_ITEMS_START + 220) // Pokémon Reclamation (0x4C4)
#define FLAG_HIDDEN_ITEM_VICTORY_ROAD_JOHTO_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 221) // Pokémon Reclamation (0x4C5)
#define FLAG_HIDDEN_ITEM_VICTORY_ROAD_JOHTO_FULL_HEAL (FLAG_HIDDEN_ITEMS_START + 222) // Pokémon Reclamation (0x4C6)
#define FLAG_HIDDEN_ITEM_MT_MORTAR_HYPER_POTION (FLAG_HIDDEN_ITEMS_START + 223) // Pokémon Reclamation (0x4C7)
#define FLAG_HIDDEN_ITEM_DARK_CAVE_ELIXIR (FLAG_HIDDEN_ITEMS_START + 224) // Pokémon Reclamation (0x4C8)
#define FLAG_HIDDEN_ITEM_TIN_TOWER_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 225) // Pokémon Reclamation (0x4C9)
#define FLAG_HIDDEN_ITEM_TIN_TOWER_FULL_RESTORE (FLAG_HIDDEN_ITEMS_START + 226) // Pokémon Reclamation (0x4CA)
#define FLAG_HIDDEN_ITEM_TIN_TOWER_CARBOS (FLAG_HIDDEN_ITEMS_START + 227) // Pokémon Reclamation (0x4CB)
#define FLAG_HIDDEN_ITEM_ROUTE28_RARE_CANDY (FLAG_HIDDEN_ITEMS_START + 228) // Pokémon Reclamation (0x4CC)
#define FLAG_HIDDEN_ITEM_MT_SILVER_FULL_RESTORE (FLAG_HIDDEN_ITEMS_START + 229) // Pokémon Reclamation (0x4CD)
#define FLAG_HIDDEN_ITEM_MT_SILVER_DIRE_HIT (FLAG_HIDDEN_ITEMS_START + 230) // Pokémon Reclamation (0x4CE)
#define FLAG_HIDDEN_ITEM_MT_SILVER_ULTRA_BALL (FLAG_HIDDEN_ITEMS_START + 231) // Pokémon Reclamation (0x4CF)
#define FLAG_HIDDEN_ITEM_MT_SILVER_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 232) // Pokémon Reclamation (0x4D0)
#define FLAG_HIDDEN_ITEM_ROUTE30_POTION (FLAG_HIDDEN_ITEMS_START + 233) // Pokémon Reclamation (0x4D1)
#define FLAG_HIDDEN_ITEM_VIOLET_CITY_HYPER_POTION (FLAG_HIDDEN_ITEMS_START + 234) // Pokémon Reclamation (0x4D2)
#define FLAG_HIDDEN_ITEM_ROUTE32_SUPER_POTION (FLAG_HIDDEN_ITEMS_START + 235) // Pokémon Reclamation (0x4D3)
#define FLAG_HIDDEN_ITEM_ROUTE32_GREAT_BALL (FLAG_HIDDEN_ITEMS_START + 236) // Pokémon Reclamation (0x4D4)
#define FLAG_HIDDEN_ITEM_AZALEA_TOWN_FULL_HEAL (FLAG_HIDDEN_ITEMS_START + 237) // Pokémon Reclamation (0x4D5)
#define FLAG_HIDDEN_ITEM_GOLDENROD_UNDERGROUND_PARALYZE_HEAL (FLAG_HIDDEN_ITEMS_START + 238) // Pokémon Reclamation (0x4D6)
#define FLAG_HIDDEN_ITEM_GOLDENROD_UNDERGROUND_SUPER_POTION (FLAG_HIDDEN_ITEMS_START + 239) // Pokémon Reclamation (0x4D7)
#define FLAG_HIDDEN_ITEM_GOLDENROD_UNDERGROUND_ANTIDOTE (FLAG_HIDDEN_ITEMS_START + 240) // Pokémon Reclamation (0x4D8)
#define FLAG_HIDDEN_ITEM_GOLDENROD_UNDERGROUND_SWITCH_ROOMS_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 241) // Pokémon Reclamation (0x4D9)
#define FLAG_HIDDEN_ITEM_GOLDENROD_UNDERGROUND_SWITCH_ROOMS_REVIVE (FLAG_HIDDEN_ITEMS_START + 242) // Pokémon Reclamation (0x4DA)
#define FLAG_HIDDEN_ITEM_ROUTE41_MAX_ETHER (FLAG_HIDDEN_ITEMS_START + 243) // Pokémon Reclamation (0x4DB)
#define FLAG_HIDDEN_ITEM_WHIRL_ISLANDS_B1F_RARE_CANDY (FLAG_HIDDEN_ITEMS_START + 244) // Pokémon Reclamation (0x4DC)
#define FLAG_HIDDEN_ITEM_WHIRL_ISLANDS_B1F_ULTRA_BALL (FLAG_HIDDEN_ITEMS_START + 245) // Pokémon Reclamation (0x4DD)
#define FLAG_HIDDEN_ITEM_WHIRL_ISLANDS_B1F_FULL_RESTORE (FLAG_HIDDEN_ITEMS_START + 246) // Pokémon Reclamation (0x4DE)
#define FLAG_HIDDEN_ITEM_MT_MORTAR_1F_INSIDE_MAX_REPEL (FLAG_HIDDEN_ITEMS_START + 247) // Pokémon Reclamation (0x4DF)
#define FLAG_HIDDEN_ITEM_ROUTE42_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 248) // Pokémon Reclamation (0x4E0)
#define FLAG_HIDDEN_ITEM_LAKE_OF_RAGE_MAX_POTION (FLAG_HIDDEN_ITEMS_START + 249) // Pokémon Reclamation (0x4E1)
#define FLAG_HIDDEN_ITEM_TEAM_ROCKET_BASE_B1F_REVIVE (FLAG_HIDDEN_ITEMS_START + 250) // Pokémon Reclamation (0x4E2)
#define FLAG_HIDDEN_ITEM_TEAM_ROCKET_BASE_B2F_FULL_HEAL (FLAG_HIDDEN_ITEMS_START + 251) // Pokémon Reclamation (0x4E3)
#define FLAG_HIDDEN_ITEM_MT_MORTAR_2F_FULL_RESTORE (FLAG_HIDDEN_ITEMS_START + 252) // Pokémon Reclamation (0x4E4)
#define FLAG_HIDDEN_ITEM_MT_MORTAR_B1F_MAX_REVIVE (FLAG_HIDDEN_ITEMS_START + 253) // Pokémon Reclamation (0x4E5)
#define FLAG_0x4E6               0x4E6
#define FLAG_0x4E7               0x4E7
#define FLAG_0x4E8               0x4E8
#define FLAG_0x4E9               0x4E9
#define FLAG_0x4EA               0x4EA
#define FLAG_0x4EB               0x4EB
#define FLAG_0x4EC               0x4EC
#define FLAG_0x4ED               0x4ED
#define FLAG_0x4EE               0x4EE
#define FLAG_0x4EF               0x4EF
#define FLAG_0x4F0               0x4F0
#define FLAG_0x4F1               0x4F1
#define FLAG_0x4F2               0x4F2
#define FLAG_0x4F3               0x4F3
#define FLAG_0x4F4               0x4F4
#define FLAG_0x4F5               0x4F5
#define FLAG_0x4F6               0x4F6
#define FLAG_0x4F7               0x4F7
#define FLAG_0x4F8               0x4F8
#define FLAG_0x4F9               0x4F9
#define FLAG_0x4FA               0x4FA
#define FLAG_0x4FB               0x4FB
#define FLAG_0x4FC               0x4FC
#define FLAG_0x4FD               0x4FD
#define FLAG_0x4FE               0x4FE
#define FLAG_0x4FF               0x4FF

#define TRAINER_FLAGS_START      (FLAG_0x4FF + 1)
#define TRAINER_FLAGS_END        (TRAINER_FLAGS_START + MAX_TRAINERS_COUNT - 1) // 0x7FF

// SYSTEM FLAGS

#define SYS_FLAGS (TRAINER_FLAGS_END + 1) // 0x800

// Temporary system flags
#define FLAG_SYS_SAFARI_MODE                                        (SYS_FLAGS + 0x0)
#define FLAG_SYS_VS_SEEKER_CHARGING                                 (SYS_FLAGS + 0x1)
#define FLAG_SYS_CRUISE_MODE                                        (SYS_FLAGS + 0x2)
#define FLAG_SYS_WHITE_FLUTE_ACTIVE                                 (SYS_FLAGS + 0x3)
#define FLAG_SYS_BLACK_FLUTE_ACTIVE                                 (SYS_FLAGS + 0x4)
#define FLAG_SYS_USE_STRENGTH                                       (SYS_FLAGS + 0x5)
#define FLAG_SYS_FLASH_ACTIVE                                       (SYS_FLAGS + 0x6)
#define FLAG_SYS_SPECIAL_WILD_BATTLE                                (SYS_FLAGS + 0x7)

#define FLAG_SYS_QL_DEPARTED                                        (SYS_FLAGS + 0x8)
#define FLAG_0x809                                                  (SYS_FLAGS + 0x9)
#define FLAG_0x80A                                                  (SYS_FLAGS + 0xA)
#define FLAG_0x80B                                                  (SYS_FLAGS + 0xB)
#define FLAG_0x80C                                                  (SYS_FLAGS + 0xC)
#define FLAG_0x80D                                                  (SYS_FLAGS + 0xD)
#define FLAG_0x80E                                                  (SYS_FLAGS + 0xE)
#define FLAG_0x80F                                                  (SYS_FLAGS + 0xF)
#define FLAG_0x810                                                  (SYS_FLAGS + 0x10)
#define FLAG_0x811                                                  (SYS_FLAGS + 0x11)
#define FLAG_0x812                                                  (SYS_FLAGS + 0x12)
#define FLAG_0x813                                                  (SYS_FLAGS + 0x13)
#define FLAG_0x814                                                  (SYS_FLAGS + 0x14)
#define FLAG_0x815                                                  (SYS_FLAGS + 0x15)
#define FLAG_0x816                                                  (SYS_FLAGS + 0x16)
#define FLAG_0x817                                                  (SYS_FLAGS + 0x17)
#define FLAG_0x818                                                  (SYS_FLAGS + 0x18)
#define FLAG_0x819                                                  (SYS_FLAGS + 0x19)
#define FLAG_0x81A                                                  (SYS_FLAGS + 0x1A)
#define FLAG_0x81B                                                  (SYS_FLAGS + 0x1B)
#define FLAG_0x81C                                                  (SYS_FLAGS + 0x1C)
#define FLAG_0x81D                                                  (SYS_FLAGS + 0x1D)
#define FLAG_0x81E                                                  (SYS_FLAGS + 0x1E)
#define FLAG_0x81F                                                  (SYS_FLAGS + 0x1F)

// Permanent system flags
#define PERMA_SYS_FLAGS_START                                       (FLAG_0x81F + 1)

#define FLAG_BADGE01_GET                                            (SYS_FLAGS + 0x20)
#define FLAG_BADGE02_GET                                            (SYS_FLAGS + 0x21)
#define FLAG_BADGE03_GET                                            (SYS_FLAGS + 0x22)
#define FLAG_BADGE04_GET                                            (SYS_FLAGS + 0x23)
#define FLAG_BADGE05_GET                                            (SYS_FLAGS + 0x24)
#define FLAG_BADGE06_GET                                            (SYS_FLAGS + 0x25)
#define FLAG_BADGE07_GET                                            (SYS_FLAGS + 0x26)
#define FLAG_BADGE08_GET                                            (SYS_FLAGS + 0x27)
#define NUM_BADGES                                                  (1 + FLAG_BADGE08_GET - FLAG_BADGE01_GET)

#define FLAG_SYS_POKEMON_GET                                        (SYS_FLAGS + 0x28)
#define FLAG_SYS_POKEDEX_GET                                        (SYS_FLAGS + 0x29)
#define FLAG_0x82A                                                  (SYS_FLAGS + 0x2A)
#define FLAG_0x82B                                                  (SYS_FLAGS + 0x2B)
#define FLAG_SYS_GAME_CLEAR                                         (SYS_FLAGS + 0x2C)
#define FLAG_SYS_SET_TRAINER_CARD_PROFILE                           (SYS_FLAGS + 0x2D)
#define FLAG_0x82E                                                  (SYS_FLAGS + 0x2E)
#define FLAG_SYS_B_DASH                                             (SYS_FLAGS + 0x2F)
#define FLAG_SYS_ON_CYCLING_ROAD                                    (SYS_FLAGS + 0x30)
#define FLAG_0x831                                                  (SYS_FLAGS + 0x31)
#define FLAG_0x832                                                  (SYS_FLAGS + 0x32)
#define FLAG_0x833                                                  (SYS_FLAGS + 0x33)
#define FLAG_SYS_NOT_SOMEONES_PC                                    (SYS_FLAGS + 0x34)
#define FLAG_0x835                                                  (SYS_FLAGS + 0x35)
#define FLAG_0x836                                                  (SYS_FLAGS + 0x36)
#define FLAG_SYS_RESET_RTC_ENABLE                                   (SYS_FLAGS + 0x37)
#define FLAG_0x838                                                  (SYS_FLAGS + 0x38) // Set, never read
#define FLAG_SYS_MYSTERY_GIFT_ENABLED                               (SYS_FLAGS + 0x39)
#define FLAG_0x83A                                                  (SYS_FLAGS + 0x3A)
#define FLAG_SYS_RIBBON_GET                                         (SYS_FLAGS + 0x3B)
#define FLAG_SYS_SAW_HELP_SYSTEM_INTRO                              (SYS_FLAGS + 0x3C)
#define FLAG_0x83D                                                  (SYS_FLAGS + 0x3D)
#define FLAG_OPENED_START_MENU                                      (SYS_FLAGS + 0x3E)
#define FLAG_0x83F                                                  (SYS_FLAGS + 0x3F)
#define FLAG_SYS_NATIONAL_DEX                                       (SYS_FLAGS + 0x40)
#define FLAG_SYS_PC_STORAGE_DISABLED                                (SYS_FLAGS + 0x41)
#define FLAG_SYS_INFORMED_OF_LOCAL_WIRELESS_PLAYER                  (SYS_FLAGS + 0x42)
#define FLAG_SHOWN_BOX_WAS_FULL_MESSAGE                             (SYS_FLAGS + 0x43)
#define FLAG_SYS_CAN_LINK_WITH_RS                                   (SYS_FLAGS + 0x44)
#define FLAG_SYS_SEVII_MAP_123                                      (SYS_FLAGS + 0x45)
#define FLAG_SYS_SEVII_MAP_4567                                     (SYS_FLAGS + 0x46)
#define FLAG_SYS_GOT_BERRY_POUCH                                    (SYS_FLAGS + 0x47)
#define FLAG_SYS_DEOXYS_AWAKENED                                    (SYS_FLAGS + 0x48)
#define FLAG_SYS_UNLOCKED_TANOBY_RUINS                              (SYS_FLAGS + 0x49)
#define FLAG_ENABLE_SHIP_NAVEL_ROCK                                 (SYS_FLAGS + 0x4A)
#define FLAG_ENABLE_SHIP_BIRTH_ISLAND                               (SYS_FLAGS + 0x4B)

// World Map Flags
#define FLAG_WORLD_MAP_PALLET_TOWN                                  (SYS_FLAGS + 0x90)
#define FLAG_WORLD_MAP_VIRIDIAN_CITY                                (SYS_FLAGS + 0x91)
#define FLAG_WORLD_MAP_PEWTER_CITY                                  (SYS_FLAGS + 0x92)
#define FLAG_WORLD_MAP_CERULEAN_CITY                                (SYS_FLAGS + 0x93)
#define FLAG_WORLD_MAP_LAVENDER_TOWN                                (SYS_FLAGS + 0x94)
#define FLAG_WORLD_MAP_VERMILION_CITY                               (SYS_FLAGS + 0x95)
#define FLAG_WORLD_MAP_CELADON_CITY                                 (SYS_FLAGS + 0x96)
#define FLAG_WORLD_MAP_FUCHSIA_CITY                                 (SYS_FLAGS + 0x97)
#define FLAG_WORLD_MAP_CINNABAR_ISLAND                              (SYS_FLAGS + 0x98)
#define FLAG_WORLD_MAP_INDIGO_PLATEAU_EXTERIOR                      (SYS_FLAGS + 0x99)
#define FLAG_WORLD_MAP_SAFFRON_CITY                                 (SYS_FLAGS + 0x9A)
#define FLAG_WORLD_MAP_ONE_ISLAND                                   (SYS_FLAGS + 0x9B)
#define FLAG_WORLD_MAP_TWO_ISLAND                                   (SYS_FLAGS + 0x9C)
#define FLAG_WORLD_MAP_THREE_ISLAND                                 (SYS_FLAGS + 0x9D)
#define FLAG_WORLD_MAP_FOUR_ISLAND                                  (SYS_FLAGS + 0x9E)
#define FLAG_WORLD_MAP_FIVE_ISLAND                                  (SYS_FLAGS + 0x9F)
#define FLAG_WORLD_MAP_SEVEN_ISLAND                                 (SYS_FLAGS + 0xA0)
#define FLAG_WORLD_MAP_SIX_ISLAND                                   (SYS_FLAGS + 0xA1)
#define FLAG_WORLD_MAP_ROUTE4_POKEMON_CENTER_1F                     (SYS_FLAGS + 0xA2)
#define FLAG_WORLD_MAP_ROUTE10_POKEMON_CENTER_1F                    (SYS_FLAGS + 0xA3)
#define FLAG_WORLD_MAP_VIRIDIAN_FOREST                              (SYS_FLAGS + 0xA4)
#define FLAG_WORLD_MAP_MT_MOON_1F                                   (SYS_FLAGS + 0xA5)
#define FLAG_WORLD_MAP_SSANNE_EXTERIOR                              (SYS_FLAGS + 0xA6)
#define FLAG_WORLD_MAP_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL          (SYS_FLAGS + 0xA7)
#define FLAG_WORLD_MAP_UNDERGROUND_PATH_EAST_WEST_TUNNEL            (SYS_FLAGS + 0xA8)
#define FLAG_WORLD_MAP_DIGLETTS_CAVE_B1F                            (SYS_FLAGS + 0xA9)
#define FLAG_WORLD_MAP_VICTORY_ROAD_1F                              (SYS_FLAGS + 0xAA)
#define FLAG_WORLD_MAP_ROCKET_HIDEOUT_B1F                           (SYS_FLAGS + 0xAB)
#define FLAG_WORLD_MAP_SILPH_CO_1F                                  (SYS_FLAGS + 0xAC)
#define FLAG_WORLD_MAP_POKEMON_MANSION_1F                           (SYS_FLAGS + 0xAD)
#define FLAG_WORLD_MAP_SAFARI_ZONE_CENTER                           (SYS_FLAGS + 0xAE)
#define FLAG_WORLD_MAP_POKEMON_LEAGUE_LORELEIS_ROOM                 (SYS_FLAGS + 0xAF)
#define FLAG_WORLD_MAP_ROCK_TUNNEL_1F                               (SYS_FLAGS + 0xB0)
#define FLAG_WORLD_MAP_SEAFOAM_ISLANDS_1F                           (SYS_FLAGS + 0xB1)
#define FLAG_WORLD_MAP_POKEMON_TOWER_1F                             (SYS_FLAGS + 0xB2)
#define FLAG_WORLD_MAP_CERULEAN_CAVE_1F                             (SYS_FLAGS + 0xB3)
#define FLAG_WORLD_MAP_POWER_PLANT                                  (SYS_FLAGS + 0xB4)
#define FLAG_WORLD_MAP_NAVEL_ROCK_EXTERIOR                          (SYS_FLAGS + 0xB5)
#define FLAG_WORLD_MAP_MT_EMBER_EXTERIOR                            (SYS_FLAGS + 0xB6)
#define FLAG_WORLD_MAP_THREE_ISLAND_BERRY_FOREST                    (SYS_FLAGS + 0xB7)
#define FLAG_WORLD_MAP_FOUR_ISLAND_ICEFALL_CAVE_ENTRANCE            (SYS_FLAGS + 0xB8)
#define FLAG_WORLD_MAP_FIVE_ISLAND_ROCKET_WAREHOUSE                 (SYS_FLAGS + 0xB9)
#define FLAG_WORLD_MAP_TRAINER_TOWER_LOBBY                          (SYS_FLAGS + 0xBA)
#define FLAG_WORLD_MAP_SIX_ISLAND_DOTTED_HOLE_1F                    (SYS_FLAGS + 0xBB)
#define FLAG_WORLD_MAP_FIVE_ISLAND_LOST_CAVE_ENTRANCE               (SYS_FLAGS + 0xBC)
#define FLAG_WORLD_MAP_SIX_ISLAND_PATTERN_BUSH                      (SYS_FLAGS + 0xBD)
#define FLAG_WORLD_MAP_SIX_ISLAND_ALTERING_CAVE                     (SYS_FLAGS + 0xBE)
#define FLAG_WORLD_MAP_SEVEN_ISLAND_TANOBY_RUINS_MONEAN_CHAMBER     (SYS_FLAGS + 0xBF)
#define FLAG_WORLD_MAP_THREE_ISLAND_DUNSPARCE_TUNNEL                (SYS_FLAGS + 0xC0)
#define FLAG_WORLD_MAP_SEVEN_ISLAND_SEVAULT_CANYON_TANOBY_KEY       (SYS_FLAGS + 0xC1)
#define FLAG_WORLD_MAP_BIRTH_ISLAND_EXTERIOR                        (SYS_FLAGS + 0xC2)

#define FLAG_WORLD_MAP_NEW_BARK_TOWN                                (SYS_FLAGS + 0xC3) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_CHERRYGROVE_CITY                             (SYS_FLAGS + 0xC4) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_VIOLET_CITY                                  (SYS_FLAGS + 0xC5) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_AZALEA_TOWN                                  (SYS_FLAGS + 0xC6) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_GOLDENROD_CITY                               (SYS_FLAGS + 0xC7) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_ECRUTEAK_CITY                                (SYS_FLAGS + 0xC8) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_OLIVINE_CITY                                 (SYS_FLAGS + 0xC9) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_CIANWOOD_CITY                                (SYS_FLAGS + 0xCA) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_MAHOGANY_TOWN                                (SYS_FLAGS + 0xCB) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_BLACKTHORN_CITY                              (SYS_FLAGS + 0xCC) // Pokémon Reclamation: Johto FLY
#define FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO                         (SYS_FLAGS + 0xCD) // Pokémon Reclamation: reached from Johto during the Lockout; a FLY point on Johto's map
#define FLAG_WORLD_MAP_MT_SILVER                                    (SYS_FLAGS + 0xCE) // Pokémon Reclamation: the POKeMON CENTER at the foot of the mountain
#define FLAG_0x8CF                                                  (SYS_FLAGS + 0xCF)
#define FLAG_0x8D0                                                  (SYS_FLAGS + 0xD0)
#define FLAG_0x8D1                                                  (SYS_FLAGS + 0xD1)
#define FLAG_0x8D2                                                  (SYS_FLAGS + 0xD2)
#define FLAG_0x8D3                                                  (SYS_FLAGS + 0xD3)
#define FLAG_0x8D4                                                  (SYS_FLAGS + 0xD4)
#define FLAG_0x8D5                                                  (SYS_FLAGS + 0xD5)
#define FLAG_0x8D6                                                  (SYS_FLAGS + 0xD6)
#define FLAG_0x8D7                                                  (SYS_FLAGS + 0xD7)
#define FLAG_0x8D8                                                  (SYS_FLAGS + 0xD8)
#define FLAG_0x8D9                                                  (SYS_FLAGS + 0xD9)
#define FLAG_0x8DA                                                  (SYS_FLAGS + 0xDA)
#define FLAG_0x8DB                                                  (SYS_FLAGS + 0xDB)
#define FLAG_0x8DC                                                  (SYS_FLAGS + 0xDC)
#define FLAG_0x8DD                                                  (SYS_FLAGS + 0xDD)
#define FLAG_0x8DE                                                  (SYS_FLAGS + 0xDE)
#define FLAG_0x8DF                                                  (SYS_FLAGS + 0xDF)
#define FLAG_0x8E0                                                  (SYS_FLAGS + 0xE0)
#define FLAG_0x8E1                                                  (SYS_FLAGS + 0xE1)
#define FLAG_0x8E2                                                  (SYS_FLAGS + 0xE2)
#define FLAG_0x8E3                                                  (SYS_FLAGS + 0xE3)
#define FLAG_0x8E4                                                  (SYS_FLAGS + 0xE4)
#define FLAG_0x8E5                                                  (SYS_FLAGS + 0xE5)
#define FLAG_0x8E6                                                  (SYS_FLAGS + 0xE6)
#define FLAG_0x8E7                                                  (SYS_FLAGS + 0xE7)
#define FLAG_0x8E8                                                  (SYS_FLAGS + 0xE8)
#define FLAG_0x8E9                                                  (SYS_FLAGS + 0xE9)
#define FLAG_0x8EA                                                  (SYS_FLAGS + 0xEA)
#define FLAG_0x8EB                                                  (SYS_FLAGS + 0xEB)
#define FLAG_0x8EC                                                  (SYS_FLAGS + 0xEC)
#define FLAG_0x8ED                                                  (SYS_FLAGS + 0xED)
#define FLAG_0x8EE                                                  (SYS_FLAGS + 0xEE)
#define FLAG_0x8EF                                                  (SYS_FLAGS + 0xEF)
#define FLAG_0x8F0                                                  (SYS_FLAGS + 0xF0)
#define FLAG_0x8F1                                                  (SYS_FLAGS + 0xF1)
#define FLAG_0x8F2                                                  (SYS_FLAGS + 0xF2)
#define FLAG_0x8F3                                                  (SYS_FLAGS + 0xF3)
#define FLAG_0x8F4                                                  (SYS_FLAGS + 0xF4)
#define FLAG_0x8F5                                                  (SYS_FLAGS + 0xF5)
#define FLAG_0x8F6                                                  (SYS_FLAGS + 0xF6)
#define FLAG_0x8F7                                                  (SYS_FLAGS + 0xF7)
#define FLAG_0x8F8                                                  (SYS_FLAGS + 0xF8)
#define FLAG_0x8F9                                                  (SYS_FLAGS + 0xF9)
#define FLAG_0x8FA                                                  (SYS_FLAGS + 0xFA)
#define FLAG_0x8FB                                                  (SYS_FLAGS + 0xFB)
#define FLAG_0x8FC                                                  (SYS_FLAGS + 0xFC)
#define FLAG_0x8FD                                                  (SYS_FLAGS + 0xFD)
#define FLAG_0x8FE                                                  (SYS_FLAGS + 0xFE)
#define FLAG_0x8FF                                                  (SYS_FLAGS + 0xFF)

#define FLAGS_COUNT (FLAG_0x8FF + 1)

// Special Flags (Stored in EWRAM (sSpecialFlags, not in the SaveBlock)
#define SPECIAL_FLAGS_START           0x4000
#define FLAG_DONT_SHOW_MAP_NAME_POPUP (SPECIAL_FLAGS_START + 0x0)
#define FLAG_DONT_TRANSITION_MUSIC    (SPECIAL_FLAGS_START + 0x1)
// FLAG_SPECIAL_FLAG_0x4002 - 0x407F also exist and are unused
#define SPECIAL_FLAGS_END             (SPECIAL_FLAGS_START + 0x7F)

#endif // GUARD_CONSTANTS_FLAGS_H
