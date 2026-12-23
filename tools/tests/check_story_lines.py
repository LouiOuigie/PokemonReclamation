"""Townspeople stop saying what the story has made untrue (Crystal's second lines).

Run: tools/reclamation.py build-playtest reclamation, then
  tools/reclamation.py py tools/tests/check_story_lines.py [ROM]
Each is spoken to in the game before and after the event that changes what they say. AZALEA's old man still missed the
SLOWPOKE after they were back (a blind playtest, 2026-12-23); the next four were found by comparing with
Crystal; GOLD by the League's door still wished the Champion luck (a playtest, 2026-12-23).
"""
import sys
from reclamation import Grid, decode_text, emu_run_line, find_map, open_target

WELL, HIDEOUT, TREE, LEAGUE = ('setvar VAR_MAP_SCENE_AZALEA_TOWN', 'flag FLAG_CLEARED_ROCKET_HIDEOUT',
                                'flag FLAG_FOUGHT_SUDOWOODO', 'flag FLAG_BEAT_JOHTO_LEAGUE')
PEOPLE = [('AzaleaTown', 'Gramps', WELL, 'have disappeared', 'have returned'),
          ('LakeOfRage', 'Gramps', HIDEOUT, 'bad omen', 'are biting'),
          ('LakeOfRage_MagikarpHouse', 'FishingGuru', HIDEOUT, 'actually a crater', 'back to normal'),
          ('Route43_MahoganyGate', 'Officer', HIDEOUT, 'Only people headed', 'Nobody goes up'),
          ('Route35_GoldenrodGate', 'PokefanF', TREE, 'strange tree', 'Lullaby'),
          ('IndigoPlateau_PokemonCenter_1F', 'Gold', LEAGUE, 'Everything since', 'CHAMPION of JOHTO')]
FACE = {(0, 1): 'UP', (0, -1): 'DOWN', (1, 0): 'LEFT', (-1, 0): 'RIGHT'}
bad = 0
emu, _ = open_target(sys.argv[1] if len(sys.argv) > 1 else 'playtest')
with emu:
    def run(*lines: str) -> None:
        for line in lines:
            emu_run_line(emu, line, 'story-lines')

    run('frames 300', 'setflag FLAG_CHEAT_REPEL', 'setvar VAR_MAP_SCENE_VICTORY_ROAD_JOHTO 1', 'setvar VAR_RECLAMATION_SCENE 0')
    for name, who, event, before, after in PEOPLE:
        rec = find_map(name)
        person = next(o for o in rec.json['object_events'] if o.get('script') == f'{name}_EventScript_{who}')
        free, x, y = Grid.of(rec).free, person['x'], person['y']
        stand = next((d for d in FACE if free.get((x + d[0], y + d[1]))), None)
        for done, words in ((False, before), (True, after)):
            if event is WELL:
                run(f'{WELL} {3 if done else 0}')
            else:
                run(('set' if done else 'clear') + event)
            said = ''
            for _ in range(4):                  # some walk about: try again from the start
                run(f'warp {name} {x + stand[0]} {y + stand[1]}', 'frames 40', f'press {FACE[stand]} 4 12', 'press A 4 40')
                said = ' '.join(decode_text(emu.read('gStringVar4', 200)).split())
                while emu.r8('sLockFieldControls'):
                    run('press B 4 16')
                if words in said:
                    break
            ok = words in said
            bad += not ok
            print('ok    ' if ok else 'FAILED', f'{name} {who}, {"after" if done else "before"}: {said[:60]}')
sys.exit(bool(bad))
