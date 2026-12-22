"""Crystal's hidden items that were left out while FireRed's hidden-item flags seemed used up.

A hidden item's flag is stored as an 8-bit offset from FLAG_HIDDEN_ITEMS_START, so offsets 233-255
(flags 0x4D1-0x4E7, unused by FireRed) serve with no code change. This pass adds the items
to maps that other generators draw, so it runs after each of them (`cmd_gen`), like `tree_edges`.
"""
import json
import os
import re
from reclamation import GAME

# map: (x, y, item) in our cells. Where a map is Crystal's cell for cell these are Crystal's own cells
# (Route 30's two columns to the right); the others were placed by eye at the matching spot:
# AZALEA beside the WELL, VIOLET's east edge, ROUTE 32 at the foot of the pier and above the south
# trees, the UNDERGROUND's two floor cells and one below the locked door.
HIDDEN = {
    'Route30': [(16, 9, 'POTION')],
    'VioletCity': [(39, 18, 'HYPER_POTION')],
    'Route32': [(10, 39, 'SUPER_POTION'), (12, 52, 'GREAT_BALL')],
    'AzaleaTown': [(37, 6, 'FULL_HEAL')],
    'GoldenrodUnderground': [(5, 13, 'PARALYZE_HEAL'), (3, 18, 'SUPER_POTION'), (12, 10, 'ANTIDOTE')],
    'GoldenrodUnderground_SwitchRooms': [(8, 9, 'MAX_POTION'), (1, 8, 'REVIVE')],
    'Route41': [(9, 35, 'MAX_ETHER')],
    'WhirlIslands_B1F': [(30, 4, 'RARE_CANDY'), (36, 18, 'ULTRA_BALL'), (2, 23, 'FULL_RESTORE')],
    'MtMortar_1F_Inside': [(30, 11, 'MAX_REPEL')],
    'Route42': [(16, 11, 'MAX_POTION')],
    'LakeOfRage': [(35, 5, 'MAX_POTION')],
    'TeamRocketBase_B1F': [(3, 11, 'REVIVE')],
    'TeamRocketBase_B2F': [(26, 7, 'FULL_HEAL')],
    'MtMortar_2F': [(24, 8, 'FULL_RESTORE')],          # with the mountain's second part
    'MtMortar_B1F': [(4, 6, 'MAX_REVIVE')],
}
FIRST_OFFSET = 233


def flag_name(name: str, item: str) -> str:
    """'MtMortar_1F_Inside' -> FLAG_HIDDEN_ITEM_MT_MORTAR_1F_INSIDE_...: the map's constant without MAP_."""
    return f'FLAG_HIDDEN_ITEM_{re.sub("(?<=[a-z])(?=[A-Z])", "_", name).upper()}_{item}'


def entries() -> list[tuple[str, int, int, str, str]]:
    return [(name, x, y, item, flag_name(name, item)) for name, items in HIDDEN.items() for x, y, item in items]


def gen_hidden_items(argv: list[str]) -> int:
    """Add Crystal's left-out hidden items to the maps other generators draw (and their flags)."""
    flags = os.path.join(GAME, 'include/constants/flags.h')
    text = open(flags).read()
    for i, (_, _, _, _, flag) in enumerate(entries()):
        n = 0x3E8 + FIRST_OFFSET + i
        new = f'#define {flag} (FLAG_HIDDEN_ITEMS_START + {FIRST_OFFSET + i}) // Pokémon Reclamation ({n:#X})\n'.replace('0X', '0x')
        old = f'#define FLAG_{n:#X}               {n:#X}\n'.replace('0X', '0x')
        if new not in text:
            assert text.count(old) == 1, old          # the slot is FireRed's unused flag, not yet renamed
            text = text.replace(old, new)
    open(flags, 'w').write(text)
    for name, items in HIDDEN.items():
        path = os.path.join(GAME, 'data/maps', name, 'map.json')
        d = json.load(open(path))
        mine = {flag_name(name, item) for _, _, item in items}
        d['bg_events'] = [b for b in d['bg_events'] if b.get('flag') not in mine] + [
            {"type": "hidden_item", "x": x, "y": y, "elevation": 0, "item": 'ITEM_' + item,
             "flag": flag_name(name, item), "quantity": 1, "underfoot": False} for x, y, item in items]
        with open(path, 'w') as f:
            f.write(json.dumps(d, indent=2) + '\n')
    print(f'hidden items: {len(entries())} on {len(HIDDEN)} map(s)')
    return 0
