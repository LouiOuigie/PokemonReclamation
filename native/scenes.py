"""The checklist of PokemonTBD's own story scenes on the native game.

Each scene original to PokemonTBD (or substantially rewritten from Crystal, HeartGold or FireRed)
with the driver that replays it: `tools/native.py scenes` prints the list, `tools/native.py scenes
NAME` replays one. `status`: 'passes' (the driver ran green and its screenshots were looked at),
'partial' (see `notes`), 'todo'. `start`: 'scenario NAME' when the driver begins from a scenario
start (native/mod/parts/scenarios.lua, the ROM hack's debug starts), 'progression' when it gets
there by playing from an earlier scene. Order is the campaign's.
"""

SCENES = [
    dict(name='summons', what="Oak's Summons: the walk-up in Pallet Town and the invitation in his lab",
         driver='scene_summons', start='scenario summons', status='passes',
         notes='79 and 80 species owned, the lab, the reminder, save and CONTINUE; not the rematches that lead to it'),
    dict(name='sendoff', what="Oak's Send-off at Vermilion harbour: the battle, a loss and retry, boarding",
         driver='scene_sendoff', start='scenario sendoff', status='passes',
         notes="NO, a free loss, all three of Oak's teams, a win, boarding; the sailor points to Oak"),
    dict(name='theft', what='The Theft in the ship cabin and the start of the Lockout',
         driver='scene_theft', start='progression from sendoff', status='passes',
         notes='plain and with a changed party (--variant changed); the Lockout survives CONTINUE'),
    dict(name='elms-lab', what="Coming round in Elm's lab, the starter, Gold's first battle, the errand, the break-in",
         driver='scene_elms_lab', start='scenario elmslab', status='passes',
         notes='three starters, NO, nickname, Gold won and lost, the errand, the break-in, three saves; later lines by set flags'),
    dict(name='newbark-doors', what="New Bark's four houses, Route 29, the Route 46 gate, Cherrygrove, the east shore",
         driver='scene_newbark_doors', start='scenario elmslab, then the lab scene set to 5', status='passes',
         notes='every door walked both ways'),
    dict(name='silver-cherrygrove', what="Silver's ambush at Cherrygrove with the stolen starter",
         driver='scene_silver_cherrygrove', start='scenario elmslab, advanced to the errand', status='partial',
         notes='a win passes; a loss leaves the player stuck off the map in the lab, in the ROM hack too'),
    dict(name='gold-rival', what='Gold at Violet, the Lighthouse and Victory Road; Gold at the Plateau',
         driver='scene_gold', start='scenarios violetcity, route38, victoryroad', status='todo'),
    dict(name='max-slowpoke-well', what='Executive Max at the Slowpoke Well with the Stolen Party; waking in Azalea',
         driver='scene_slowpoke_well', start='scenario azaleatown', status='todo'),
    dict(name='radio-tower', what="Mahogany's broadcast and the Radio Tower: the executives, Max leaves, the Director",
         driver='scene_radio_tower', start='scenario radiotower', status='todo'),
    dict(name='sabrina', what='Sabrina in the Whirl Islands', driver='scene_sabrina', start='scenario whirlislands', status='todo'),
    dict(name='lance-lake', what='Lance at the Lake of Rage and the shiny Red Gyarados; the hideout with Jessie and James',
         driver='scene_lake_hideout', start='scenarios route42, mahogany', status='todo'),
    dict(name='kanto-blockers', what='Kanto stays closed: the gate officer, the Route 23 guard, FLY',
         driver='scene_kanto_blockers', start='scenarios route27, victoryroad', status='todo'),
    dict(name='route27-fisher', what="The Route 27 fisherman's welcome", driver='scene_route27', start='scenario route27', status='todo'),
    dict(name='johto-league', what='The Johto League: Will, Dori, Andrew, Karen, Champion Silver, Oak, the Hall of Fame',
         driver='scene_johto_league', start='scenario league', status='todo'),
    dict(name='lance-lead', what="Lance's lead-in at the Plateau and the flight to Mahogany",
         driver='scene_lance_lead', start='progression from johto-league', status='todo'),
    dict(name='reclamation', what="The Reclamation: Max with the Stolen Party, refusals, loss and retry, Giovanni, everything returned once",
         driver='scene_reclamation', start='scenario reclamation (and from the Theft with a changed party)', status='todo'),
    dict(name='way-home', what='The way home: Mahogany, Pallet Town, the credits, Mom', driver='scene_way_home',
         start='progression from reclamation', status='todo'),
    dict(name='magnet-train', what='The Magnet Train between Goldenrod and Saffron', driver='scene_magnet_train',
         start='scenario magnettrain', status='todo'),
    dict(name='league-door', what="The League door attendant's choice of Johto or Kanto, and the rematch teams",
         driver='scene_league_door', start='scenario magnettrain', status='todo'),
    dict(name='side-scene', what='A side scene in Celadon (docs/surprise-spoilers.md)', driver='scene_side',
         start='scenario magnettrain', status='todo'),
]
