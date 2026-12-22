#ifndef GUARD_CONFIG_H
#define GUARD_CONFIG_H

#include "global.h"

// Development only: debug starts. With one of these defined, New Game skips
// Oak's speech and naming and begins with the Kanto campaign complete (badges,
// National Dex with 80 owned, Elite Four rematch beaten, a strong party).
// Both must stay commented out for releases.
//
// Skip the title screen for a distributed playtest ROM. Select a scenario start below.
//#define DEBUG_AUTO_START_SCENARIO

// DEBUG_START_AT_SUMMONS: the whole journey for play-testing: Kanto done (as below), start outside the
//   player's house as after the rematch's credits; OAK walks up for the Summons, then the Send-off, the Theft and all of Johto that is
//   built, with no story step skipped.
//#define DEBUG_START_AT_SUMMONS
// DEBUG_START_AT_SENDOFF: Summons already received; start at Vermilion harbour
//   facing Oak, with the test team (ADR 0006), items, money and a few boxed
//   Pokemon, so the Send-off and the Theft can be tested.
//#define DEBUG_START_AT_SENDOFF
// DEBUG_START_AT_VIOLET_CITY: the egg delivered and Silver met; start outside
//   Violet City's Pokemon Center with a level-12 Cyndaquil and a Pidgey, to
//   play Sprout Tower, the Gym and Gold's second battle.
//#define DEBUG_START_AT_VIOLET_CITY
// DEBUG_START_AT_AZALEA_TOWN: Falkner and Gold beaten; start outside the Azalea
// Pokemon Center with the Rockets still at the well.
//#define DEBUG_START_AT_AZALEA_TOWN
// DEBUG_START_AT_ILEX_FOREST: Slowpoke Well cleared, Bugsy and Silver beaten;
// start at Azalea's west exit, a few steps from the Ilex Forest gate.
//#define DEBUG_START_AT_ILEX_FOREST
// DEBUG_START_AT_ROUTE_34: as DEBUG_START_AT_ILEX_FOREST, but start on Route 34 just
// north of the Ilex Forest gate (Quilava and Flaaffy can breed at the Day Care).
//#define DEBUG_START_AT_ROUTE_34
// DEBUG_START_AT_ROUTE_37: as DEBUG_START_AT_ROUTE_34, plus Whitney beaten and the Sudowoodo
// cleared with the SQUIRTBOTTLE; start at the bottom of Route 37, team a few levels higher.
//#define DEBUG_START_AT_ROUTE_37
// DEBUG_START_AT_ECRUTEAK_GYM: as DEBUG_START_AT_ROUTE_37, plus Silver beaten in the Burned
// Tower and the beasts released (Morty's Gym is open); start at the Gym door, team at about
// Morty's levels. Morty, his trainers, Bill, the Itemfinder and the Dance Theater are untouched.
//#define DEBUG_START_AT_ECRUTEAK_GYM
// DEBUG_START_AT_ROUTE_38: as DEBUG_START_AT_ECRUTEAK_GYM, plus Morty beaten (FOGBADGE, TM30);
// start on Route 38 just west of the Ecruteak gate, team a few levels higher.
//#define DEBUG_START_AT_ROUTE_38
// DEBUG_START_AT_MT_MORTAR: as DEBUG_START_AT_ROUTE_38, but on Route 42 outside Mt. Mortar's left mouth.
//#define DEBUG_START_AT_MT_MORTAR
// DEBUG_START_AT_ROUTE_40: as DEBUG_START_AT_ROUTE_38, plus Olivine done up to the SECRETPOTION
// errand (Silver and Gold met, Jasmine has explained AMPHY's sickness, HM03 and HM04); start at
// Olivine's west edge with a POLIWHIRL that knows SURF and STRENGTH, team at about Route 40's levels.
//#define DEBUG_START_AT_ROUTE_40
// DEBUG_START_AT_DARK_CAVE: as DEBUG_START_AT_ROUTE_40 (SURF, the POLIWHIRL also knows ROCK SMASH), but on
// Route 31 in front of the Dark Cave.
//#define DEBUG_START_AT_DARK_CAVE
// DEBUG_START_AT_OLIVINE_GYM: as DEBUG_START_AT_ROUTE_40, plus Cianwood done (Suicune seen, Chuck
// beaten: STORMBADGE, TM01, HM02) and AMPHY healed, so Jasmine is in her Gym; start outside its
// door, team at about Jasmine's levels.
//#define DEBUG_START_AT_OLIVINE_GYM
// DEBUG_START_AT_ROUTE_42: as DEBUG_START_AT_OLIVINE_GYM, plus Jasmine beaten (MINERALBADGE, TM23)
// and HM01; start at Ecruteak's east edge, team at about Route 42's and the Lake of Rage's levels
// (TYPHLOSION knows CUT).
//#define DEBUG_START_AT_ROUTE_42
// DEBUG_START_AT_RECLAMATION: the test team stolen (with items, money and boxed Pokemon), the
// Johto test team (TYPHLOSION, the RED GYARADOS) and eight Johto badges; start facing Executive
// Max in GIOVANNI's office in the hideout, the player below its door.
//#define DEBUG_START_AT_RECLAMATION
// DEBUG_START_AT_MAGNET_TRAIN: as DEBUG_START_AT_RECLAMATION with the story done (the Reclamation won,
// the credits rolled, MOM seen): the old team in the PC, KANTO open; start outside GOLDENROD's station.
//#define DEBUG_START_AT_MAGNET_TRAIN
// DEBUG_START_AT_RAINBOW_WING: as DEBUG_START_AT_MAGNET_TRAIN, but in front of OAK in his LAB, who gives
// the RAINBOW WING.
//#define DEBUG_START_AT_RAINBOW_WING
// DEBUG_START_AT_HO_OH: as DEBUG_START_AT_RAINBOW_WING with the WING given (and SUICUNE's scene done);
// start at the Tin Tower's door, with ULTRA BALLs.
//#define DEBUG_START_AT_HO_OH
// DEBUG_START_AT_CELEBI: as DEBUG_START_AT_HO_OH, but outside GOLDENROD's POKéMON CENTER, where the GS BALL waits.
//#define DEBUG_START_AT_CELEBI
// DEBUG_START_AT_MASTERS_LEAGUE: as DEBUG_START_AT_HO_OH, but in the player's house with MOM's welcome over: GOLD waits outside.
//#define DEBUG_START_AT_MASTERS_LEAGUE
// DEBUG_START_AT_MASTERS_ELITE_FOUR: as DEBUG_START_AT_MASTERS_LEAGUE with the eight Leaders beaten and the team at level 85; at the League's door.
//#define DEBUG_START_AT_MASTERS_ELITE_FOUR
// DEBUG_START_AT_MT_SILVER: as DEBUG_START_AT_MASTERS_ELITE_FOUR with GOLD beaten too and the team at level 95; in the gate by the door to ROUTE 28.
//#define DEBUG_START_AT_MT_SILVER
// DEBUG_START_AT_OAK: as DEBUG_START_AT_MT_SILVER with BLUE beaten and the credits seen; in front of PROF. OAK in his LAB.
//#define DEBUG_START_AT_OAK

// DEBUG_START_AT_MAHOGANY: as DEBUG_START_AT_ROUTE_42, plus the Lake of Rage done (RED GYARADOS,
// RED SCALE, Lance asked for help); start in Mahogany outside the souvenir shop, where Lance waits,
// team at about the hideout's and Pryce's levels.
//#define DEBUG_START_AT_MAHOGANY

// DEBUG_START_AT_MAHOGANY_GYM: as DEBUG_START_AT_MAHOGANY, plus the Rocket hideout cleared (HM09), so
// the man in front of the Gym is gone; start in Mahogany outside the Gym's door, Pryce not yet fought.
//#define DEBUG_START_AT_MAHOGANY_GYM

// DEBUG_START_AT_RADIO_TOWER: as DEBUG_START_AT_MAHOGANY_GYM, plus
// Pryce beaten (GLACIERBADGE); the Rockets' broadcast has played. Start in Goldenrod outside the
// Radio Tower, team at about the Radio Tower's levels.
//#define DEBUG_START_AT_RADIO_TOWER

// DEBUG_START_AT_WHIRL_ISLANDS: as DEBUG_START_AT_RADIO_TOWER, but POLIWRATH also knows WHIRLPOOL, the
// bag holds the SILVER WING, and the start is outside Cianwood's Pokemon Center, near the Whirl Islands.
//#define DEBUG_START_AT_WHIRL_ISLANDS

// DEBUG_START_AT_TIN_TOWER: as DEBUG_START_AT_RADIO_TOWER plus the Radio Tower cleared (CLEAR BELL,
// SILVER WING); start in Ecruteak outside the Tin Tower's entrance building, POLIWRATH with WHIRLPOOL.
//#define DEBUG_START_AT_TIN_TOWER

// DEBUG_START_AT_ICE_PATH: as DEBUG_START_AT_TIN_TOWER, but at Mahogany's east edge for Route 44
// and the Ice Path; PILOSWINE also knows ROCK SMASH.
//#define DEBUG_START_AT_ICE_PATH

// DEBUG_START_AT_BLACKTHORN: as DEBUG_START_AT_ICE_PATH, team four levels higher (about Route 44's and
// the Ice Path's end) with HM07; start in Blackthorn City outside the Pokemon Center, for Clair's Gym.
//#define DEBUG_START_AT_BLACKTHORN

// DEBUG_START_AT_ROUTE_45: as DEBUG_START_AT_BLACKTHORN, plus Clair beaten and the elder's test passed
// (RISINGBADGE, TM02); start at Blackthorn's south edge, where Route 45 begins.
//#define DEBUG_START_AT_ROUTE_45

// DEBUG_START_AT_ROUTE_27: as DEBUG_START_AT_ROUTE_45, the team two levels higher and POLIWRATH
// knowing WATERFALL; start in New Bark Town beside the pond that leads east onto Route 27.
//#define DEBUG_START_AT_ROUTE_27

// DEBUG_START_AT_VICTORY_ROAD: as DEBUG_START_AT_ROUTE_27, the team two levels higher again; start at
// the top of Route 26, below the League's reception gate.
//#define DEBUG_START_AT_VICTORY_ROAD

// DEBUG_START_AT_LEAGUE: as DEBUG_START_AT_VICTORY_ROAD, the team two levels higher again, GOLD beaten
// in Victory Road; start in the Indigo Plateau's POKeMON CENTER, below the League's door.
//#define DEBUG_START_AT_LEAGUE

#ifdef DEBUG_START_AT_LEAGUE
#define DEBUG_START_AT_VICTORY_ROAD // the same story state; new_game.c changes the levels and the place
#endif

#ifdef DEBUG_START_AT_VICTORY_ROAD
#define DEBUG_START_AT_ROUTE_27 // the same story state; new_game.c changes the levels and the place
#endif

#ifdef DEBUG_START_AT_ROUTE_27
#define DEBUG_START_AT_ROUTE_45 // the same story state; new_game.c changes the levels and the place
#endif

#ifdef DEBUG_START_AT_ROUTE_45
#define DEBUG_START_AT_BLACKTHORN // the same team and story state; new_game.c adds Clair and the place
#endif

#ifdef DEBUG_START_AT_BLACKTHORN
#define DEBUG_START_AT_ICE_PATH // the same story state; new_game.c changes the levels and the place
#endif

#ifdef DEBUG_START_AT_ICE_PATH
#define DEBUG_START_AT_TIN_TOWER // the same story state; new_game.c changes the place
#endif

#ifdef DEBUG_START_AT_TIN_TOWER
#define DEBUG_START_AT_WHIRL_ISLANDS // the same team and story state; new_game.c adds the Radio Tower and the place
#endif

#ifdef DEBUG_START_AT_WHIRL_ISLANDS
#define DEBUG_START_AT_RADIO_TOWER // the same story state; new_game.c changes the team and the place
#endif

#ifdef DEBUG_START_AT_RADIO_TOWER
#define DEBUG_START_AT_MAHOGANY_GYM // the story up to Pryce's Gym; new_game.c adds Pryce on top
#endif

#ifdef DEBUG_START_AT_MAHOGANY_GYM
#define DEBUG_START_AT_MAHOGANY // the story up to the hideout; new_game.c adds the hideout on top
#endif

#ifdef DEBUG_START_AT_MAHOGANY
#define DEBUG_START_AT_ROUTE_42 // the story up to Route 42; new_game.c adds the Lake of Rage on top
#endif

#ifdef DEBUG_START_AT_ROUTE_42
#define DEBUG_START_AT_OLIVINE_GYM // the story up to Jasmine's Gym; new_game.c adds Jasmine on top
#endif

#ifdef DEBUG_START_AT_OLIVINE_GYM
#define DEBUG_START_AT_ROUTE_40 // the story up to Route 40; new_game.c adds Cianwood on top
#endif

#ifdef DEBUG_START_AT_DARK_CAVE
#define DEBUG_START_AT_ROUTE_40 // the same team and story state; new_game.c changes the place
#endif

#ifdef DEBUG_START_AT_ROUTE_40
#define DEBUG_START_AT_MT_MORTAR // the story up to Morty; new_game.c adds Olivine on top
#endif

#ifdef DEBUG_START_AT_MT_MORTAR
#define DEBUG_START_AT_ROUTE_38 // the same team and story state; new_game.c changes the place
#endif

#ifdef DEBUG_START_AT_ROUTE_38
#define DEBUG_START_AT_ECRUTEAK_GYM // the story up to Morty's Gym; new_game.c adds Morty on top
#endif

#ifdef DEBUG_START_AT_ECRUTEAK_GYM
#define DEBUG_START_AT_ROUTE_37 // the story up to Route 37; new_game.c adds Ecruteak on top
#endif

#if defined(DEBUG_START_AT_SUMMONS) || defined(DEBUG_START_AT_SENDOFF) || defined(DEBUG_START_AT_RECLAMATION) || defined(DEBUG_START_AT_MAGNET_TRAIN) || defined(DEBUG_START_AT_RAINBOW_WING) || defined(DEBUG_START_AT_HO_OH) || defined(DEBUG_START_AT_CELEBI) || defined(DEBUG_START_AT_MASTERS_LEAGUE) || defined(DEBUG_START_AT_MASTERS_ELITE_FOUR) || defined(DEBUG_START_AT_MT_SILVER) || defined(DEBUG_START_AT_OAK) || defined(DEBUG_START_AT_VIOLET_CITY) || defined(DEBUG_START_AT_AZALEA_TOWN) || defined(DEBUG_START_AT_ILEX_FOREST) || defined(DEBUG_START_AT_ROUTE_34) || defined(DEBUG_START_AT_ROUTE_37)
#define DEBUG_START
#endif

// In the Generation 3 games, Asserts were used in various debug builds.
// Ruby/Sapphire and Emerald do not have these asserts while Fire Red
// still has them in the ROM. This is because the developers forgot
// to define NDEBUG before release, however this has been changed as
// Ruby's actual debug build does not use the AGBPrint features.

// Revision 10 disabled asserts in some other way, comment out NDEBUG there to bring them back.
#if REVISION >= 0xA
#define NDEBUG
#endif

// Fire Red likely forgot to define NDEBUG/NOAGBPRN before release, leading
// to the inclusion of asserts in the retail ROM.
// Revision 10 disabled asserts in some other way, but isagbprint/etc is still present there.

#if !defined(NDEBUG) || REVISION >= 0xA
#define PRETTY_PRINT_OFF (0)
#define PRETTY_PRINT_MINI_PRINTF (1)
#define PRETTY_PRINT_LIBC (2)

#define LOG_HANDLER_AGB_PRINT (0)
#define LOG_HANDLER_NOCASH_PRINT (1)
#define LOG_HANDLER_MGBA_PRINT (2)

// Use this switch to choose a handler for pretty printing.
// NOTE: mini_printf supports a custom pretty printing formatter to display preproc encoded strings. (%S)
//       some libc distributions (especially dkp arm-libc) will fail to link pretty printing.
#define PRETTY_PRINT_HANDLER (PRETTY_PRINT_OFF)

// Use this switch to choose a handler for printf output.
// NOTE: These will only work on the respective emulators and should not be used in a productive environment.
//       Some emulators or real hardware might (and is allowed to) crash if they are used.
//       AGB_PRINT is supported on respective debug units.

#define LOG_HANDLER (LOG_HANDLER_AGB_PRINT)
#endif // NDEBUG

// Define the game version for use elsewhere
#if defined(FIRERED)
#define GAME_VERSION VERSION_FIRE_RED
#else // Default version seems to be LeafGreen
#define GAME_VERSION VERSION_LEAF_GREEN
#endif // GAME_VERSION

// rev1 renamed the source folder for reasons
#if REVISION == 0
#define CODE_ROOT "C:/WORK/POKeFRLG/src/pm_lgfr_ose/source/"
#else
#define CODE_ROOT "C:/WORK/POKeFRLG/Src/pm_lgfr_ose/source/"
#endif // REVISION

#define ABSPATH(x) (CODE_ROOT x)

#ifdef ENGLISH
#define UNITS_IMPERIAL
#else
#define UNITS_METRIC
#endif // ENGLISH

// Crashes may occur due to section reordering in the modern build,
// so we force BUGFIX here.
#if MODERN
#ifndef BUGFIX
#define BUGFIX
#endif // BUGFIX
#ifndef UBFIX
#define UBFIX
#endif // UBFIX
#endif // MODERN

#endif // GUARD_CONFIG_H
