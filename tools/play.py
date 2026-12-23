"""play: commands for playing a ROM by hand (or by agent) through the headless emulator.

    tools/reclamation.py py tools/play.py SESSION "look" "goto 5 7" "text" ...

Every command of `reclamation.py emu run` works here too (press, walk, mash, shot, state, frames, ...).
Added for play, reading the game's memory instead of screenshots where that is quicker:

  look                 where you are: a map of the tiles around you, people, doors, signs, the last text
  map                  the whole map
  goto X Y             walk to X Y by the shortest way (to the tile beside it, facing it, if X Y is solid
                       or a person); slides on ice, uses SURF and WATERFALL itself when the party knows
                       them; stops at a battle, a script or a door
  text [MAX]           press A through a conversation until you can move again, printing each message;
                       stops at a question (answer it: press A = YES / first choice, press B = NO)
  b                    the battle: both sides, your moves with PP and descriptions, your party
  fight N              choose FIGHT and move N (1-4), then run to your next choice; prints the battle text
  auto N [HP%]         repeat move N (1-4) against this foe until a decision, immunity, faint,
                       no PP, low HP (default 25%) or battle end. Play doubles by hand.
  switch N             send out party member N (from the action menu, or when the party screen asks)
  ball [KIND]          throw a ball at a wild POKeMON: POKE_BALL, or GREAT, ULTRA_BALL, ...
  use ITEM [WHO]       use a bag item, in battle or the field, on party member WHO (name or place)
  buy ITEM [N]         buy N of an item while facing a shop clerk
  teach TM WHO [MOVE]  teach a TM/HM from the TM CASE to WHO, forgetting MOVE if it knows four
  hold ITEM WHO        give WHO an item to hold (taken first from whoever holds it)
  take WHO             take back the item WHO holds
  pick N               on a party screen (item use, SWITCH, TM): cursor to party member N, then A
  travel X Y           goto, running from every wild battle on the way
  lead NAME            put NAME first in the party (from the overworld)
  slide DIR            one step; on ice (=) ride the slide to its end and say where you stopped
  save                 save the game (Start -> SAVE -> YES), waiting until it is written
  run                  choose RUN
  grind X1 Y1 X2 Y2 move MOVE [N] [HP%]   pace between two tiles using move MOVE in wild battles;
                       stop after N battles (default 10) or when auto stops (default 35% HP)
  bag                  the bag's contents

The session's state is saved after the commands (as `reclamation.py emu run SESSION`)."""
import collections, fcntl, functools, json, os, re, struct, sys

import reclamation
from reclamation import (MAIN_CALLBACK2, MAP_OFFSET, OBJECT_EVENT_COORDS, OBJECT_EVENT_SIZE, PLAYER_AVATAR_OBJECT_ID, SB2_ENCRYPTION_KEY,
                 decode_text, emu_run_line, game, map_name, open_target, session_dir, _names)

DIRS = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}
FACING = {1: 'DOWN', 2: 'UP', 3: 'LEFT', 4: 'RIGHT'}
LEDGE = {0x38: 'RIGHT', 0x39: 'LEFT', 0x3A: 'UP', 0x3B: 'DOWN'}
ARROW_WARP = {0x62: 'RIGHT', 0x63: 'LEFT', 0x64: 'UP', 0x65: 'DOWN',     # exit mats
              0x6C: 'RIGHT', 0x6D: 'LEFT', 0x6E: 'RIGHT', 0x6F: 'LEFT'}    # side staircases
STARTMENU_POKEMON, STARTMENU_BAG, STARTMENU_SAVE = 1, 2, 4
ICE = {0x23, 0x26, 0x27}
MB_WATERFALL = 0x13
MB_ICE = 0x23                             # the sliding kind
WATER = {0x10, 0x11, 0x12, 0x13, 0x15, 0x1A, 0x1B}
TYPES = ['NORMAL', 'FIGHT', 'FLYING', 'POISON', 'GROUND', 'ROCK', 'BUG', 'GHOST', 'STEEL', '???', 'FIRE', 'WATER', 'GRASS',
         'ELECTR', 'PSYCHC', 'ICE', 'DRAGON', 'DARK']
STATUS = [(7, 'SLP'), (8, 'PSN'), (16, 'BRN'), (32, 'FRZ'), (64, 'PAR'), (128, 'TOX')]
POCKETS = ['ITEMS', 'KEY ITEMS', 'POKE BALLS', 'TMs', 'BERRIES']


def charmap():
    """byte -> character, from the game's charmap.txt (single characters only)."""
    table = {}
    for line in reclamation.read(game('charmap.txt')).splitlines():
        m = re.match(r"^'(\\?.)'\s*=\s*([0-9A-F]{2})\s*(@.*)?$", line)
        if m:
            table.setdefault(int(m.group(2), 16), m.group(1)[-1])
    return table


CHARS = charmap() | {0x53: 'PK', 0x54: 'MN'}
CONTROL_ARGS = {1: 1, 2: 1, 3: 1, 4: 3, 5: 1, 6: 1, 8: 1, 11: 2, 12: 1, 13: 1, 14: 1, 16: 2, 17: 1, 18: 1, 19: 1, 20: 1}


def decode(b):
    """Game text as plain text: line breaks become spaces, a new page ' / '."""
    out, i = [], 0
    while i < len(b) and b[i] != 0xFF:
        c = b[i]
        i += 1
        if c == 0xFC:                               # a control code and its arguments
            i += 1 + CONTROL_ARGS.get(b[i] if i < len(b) else 0, 0)
        elif c == 0xFD:
            i += 1
        elif c == 0xFB:
            out.append(' / ')
        elif c in (0xFA, 0xFE):
            out.append(' ')
        else:
            out.append(CHARS.get(c, '?'))
    return ' '.join(''.join(out).split())


class Play:
    def __init__(self, emu, label):
        self.emu, self.label = emu, label
        self.species = _names('include/constants/species.h', 'SPECIES_')
        self.moves = _names('include/constants/moves.h', 'MOVE_')
        self.items = _names('include/constants/items.h', 'ITEM_')
        self.menu = {x | 1 for x in emu.addrs('HandleInputChooseAction')}
        self.move_menu = {x | 1 for x in emu.addrs('HandleInputChooseMove')}
        self.text_wait = {x | 1 for x in emu.addrs('CompleteOnInactiveTextPrinter2')}

    @functools.cached_property
    def hms(self):
        """Read the same TM/HM table as IsMoveHm. Dive is deliberately forgettable."""
        items = reclamation.defines('include/constants/items.h')
        count = items['NUM_HIDDEN_MACHINES']
        start = self.emu.addr('sTMHMMoves') + 2 * items['NUM_TECHNICAL_MACHINES']
        moves = struct.unpack(f'<{count}H', self.emu.read(start, 2 * count))
        return {self.moves[m]: f'HM{i:02}' for i, m in enumerate(moves, 1) if self.moves[m] != 'DIVE'}

    def move_label(self, name):
        return f'{name} ({self.hms[name]})' if name in self.hms else name

    # --- what the game is doing
    def battle(self):
        return bool(self.emu.r8(self.emu.addr('gMain') + 0x439) >> 1 & 1)

    def battle_screen(self):
        return self.emu.r32(self.emu.addr('gMain') + MAIN_CALLBACK2) == (self.emu.addr('BattleMainCB2') | 1)

    def scripted(self):
        return self.emu.r8('sGlobalScriptContextStatus') == 0 or self.emu.r8('sLockFieldControls') != 0

    def mode(self):
        if self.battle():
            return 'battle' if self.battle_screen() else 'battle (another screen: party, bag, summary)'
        if not self.emu.in_overworld():
            return 'a menu or scene, not the overworld (look at a shot)'
        return 'script or conversation running (use text)' if self.scripted() else 'free to move'

    def field_text(self):
        return decode(self.emu.read('gStringVar4', 600))

    def battle_text(self):
        return decode(self.emu.read('gDisplayedStringBattle', 300))

    def asking(self):
        """Is "Use next POKeMON?" or "Will you change POKeMON?" waiting for YES or NO? The text alone stays
        after the answer, until the next message; the battle script then has left its `yesnobox` (0x67)."""
        t = self.battle_text()
        return ('Use next' in t or 'change POK' in t) and self.emu.r8(self.emu.r32('gBattlescriptCurrInstr')) == 0x67

    # --- the map
    def grid(self):
        e = self.emu
        w, h, ptr = struct.unpack('<iiI', e.read('VMap', 12))
        blocks = struct.unpack(f'<{w * h}H', e.read(ptr, w * h * 2))
        layout = e.r32('gMapHeader')
        prim, sec = struct.unpack('<II', e.read(layout + 16, 8))
        attrs = []
        for ts, n in ((prim, 640), (sec, 384)):
            a = e.r32(ts + 20)
            attrs += struct.unpack(f'<{n}I', e.read(a, n * 4))
        return w, h, blocks, attrs

    def objects(self):
        """Live people and things: {(x, y): local id}, without the player."""
        e = self.emu
        base = e.addr('gObjectEvents')
        me = e.r8(e.addr('gPlayerAvatar') + PLAYER_AVATAR_OBJECT_ID)
        raw = e.read(base, OBJECT_EVENT_SIZE * 16)
        out = {}
        for i in range(16):
            o = raw[i * OBJECT_EVENT_SIZE:][:OBJECT_EVENT_SIZE]
            if o[0] & 1 and i != me:
                x, y = struct.unpack('<hh', o[OBJECT_EVENT_COORDS:OBJECT_EVENT_COORDS + 4])
                out[(x - MAP_OFFSET, y - MAP_OFFSET)] = o[8]
        # The game only spawns objects near the camera; the rest of the map's people and boulders are still
        # there, in SaveBlock1's object templates (24 bytes: localId, gfx, kind, x, y, ..., flagId at 20).
        live = set(out.values())
        count = e.r8(e.r32(e.addr('gMapHeader') + 4))
        tpl = e.read(e.r32('gSaveBlock1Ptr') + 0x8E0, 24 * count)
        for i in range(count):
            t = tpl[i * 24:][:24]
            x, y = struct.unpack('<hh', t[4:8])
            fid = struct.unpack('<H', t[20:22])[0]
            if t[0] not in live and t[2] == 0 and not (fid and e.flag(fid)):
                out.setdefault((x, y), t[0])
        return out

    def me(self):
        e = self.emu
        base = e.addr('gObjectEvents') + e.r8(e.addr('gPlayerAvatar') + PLAYER_AVATAR_OBJECT_ID) * OBJECT_EVENT_SIZE
        o = e.read(base, OBJECT_EVENT_SIZE)
        x, y = struct.unpack('<hh', o[OBJECT_EVENT_COORDS:OBJECT_EVENT_COORDS + 4])
        surfing = bool(e.r8('gPlayerAvatar') & 8)
        return x - MAP_OFFSET, y - MAP_OFFSET, o[11] & 15, FACING.get(o[24] & 15, '?'), surfing

    def map_json(self):
        g, n = self.emu.player()[:2]
        path = game('data', 'maps', map_name(g, n), 'map.json')
        return json.load(open(path)) if os.path.exists(path) else {}

    def cell(self, grid, x, y):
        w, h, blocks, attrs = grid
        gx, gy = x + MAP_OFFSET, y + MAP_OFFSET
        if not (0 <= gx < w and 0 <= gy < h):
            return None
        b = blocks[gx + gy * w]
        tile = b & 0x3FF
        return (b >> 10) & 3, b >> 12, attrs[tile] & 0x1FF if tile < len(attrs) else 0     # collision, elevation, behaviour

    def step(self, grid, people, warps, x, y, elev, d, surfing, goal=None):
        """Where one step in direction d from (x, y, elev) ends, or None if it can't be taken."""
        dx, dy = DIRS[d]
        there = self.cell(grid, x + dx, y + dy)
        if there is None:
            return None
        col, el, beh = there
        if LEDGE.get(beh) == d:
            land = self.cell(grid, x + 2 * dx, y + 2 * dy)
            if land and land[0] == 0 and (x + 2 * dx, y + 2 * dy) not in people:
                return x + 2 * dx, y + 2 * dy, land[1] if land[1] not in (0, 15) else elev
            return None
        if col or (x + dx, y + dy) in people:
            return None
        if beh in WATER and not surfing:
            return None
        if beh == MB_WATERFALL and (d in ('LEFT', 'RIGHT') or d == 'UP' and not self.knows('WATERFALL')):
            return None
        if elev and el not in (0, 1, 15) and elev != 1 and el != elev:      # 1: the water's level, joins any
            return None
        if (x + dx, y + dy) in warps and (x + dx, y + dy) != goal:
            return None
        return x + dx, y + dy, el if el not in (0, 15) else elev

    def knows(self, move):
        return any(str(self.moves.get(v)) == move for m in self.emu.party() if m['hp'] for v in m['moves'])

    def field_move(self, d):
        """Face d and press A: SURF onto the water ahead, or WATERFALL up the falls; answer YES, ride it out."""
        e = self.emu
        e.raw(f'press {d} 3 10')
        e.raw('press A 4 40')
        for _ in range(8):                      # "The water is calm. Would you like to use SURF?" YES ...
            if not self.scripted() and e.in_overworld():
                break
            e.raw('press A 4 40')
        self.wait_still()
        e.raw('frames 20')

    def live_warps(self, grid):
        """The warps that take you somewhere when stepped on. A warp on plain floor or ice is only where a
        fall lands you (the hole above leads to it): the game ignores it underfoot."""
        return {(w['x'], w['y']) for w in self.map_json().get('warp_events', [])
                if (self.cell(grid, w['x'], w['y']) or (0, 0, 0))[2] not in (0, MB_ICE)}

    def path(self, tx, ty):
        """(directions, exact): the shortest walk to (tx, ty), or to a tile beside it when it can't be stood on."""
        grid, people = self.grid(), self.objects()
        warps = self.live_warps(grid)
        x, y, elev, _, surfing = self.me()
        surfing = surfing or self.knows('SURF')  # goto starts SURF itself
        seen = {(x, y, elev): None}
        queue = collections.deque([(x, y, elev)])
        best = None
        beside = set()                          # where the goal can be talked to from: next to it, or across a counter
        for dx, dy in DIRS.values():
            beside.add((tx + dx, ty + dy))
            c = self.cell(grid, tx + dx, ty + dy)
            if c and c[2] == 0x80:
                beside.add((tx + 2 * dx, ty + 2 * dy))
        while queue:
            cur = queue.popleft()
            if cur[:2] == (tx, ty):
                best = cur
                break
            if best is None and cur[:2] in beside:
                best = cur                      # kept in case the goal itself can't be stood on
            for d in DIRS:
                nxt = self.step(grid, people, warps, *cur, d, surfing, (tx, ty))
                while nxt and self.cell(grid, *nxt[:2])[2] == MB_ICE:      # on ice you slide on till something stops you
                    further = self.step(grid, people, warps, *nxt, d, surfing, (tx, ty))
                    if not further:
                        break
                    nxt = further
                if nxt and nxt not in seen:
                    seen[nxt] = (cur, d)
                    queue.append(nxt)
        if best is None:
            return None, False
        dirs, cur = [], best
        while seen[cur]:
            cur, d = seen[cur]
            dirs.append(d)
        return dirs[::-1], best[:2] == (tx, ty)

    def take_step(self, d):
        """Hold d until the player has moved. Returns None, or why not."""
        e = self.emu
        g0 = e.player()
        e.raw(f'hold {d}+B')
        try:
            for _ in range(40):
                e.raw('frames 1')
                g = e.player()
                if g[:2] != g0[:2]:
                    return 'map'
                if g[2:] != g0[2:]:
                    return None
                if self.battle() or not e.in_overworld():
                    return 'stopped'
        finally:
            e.raw(f'release {d}+B')
        return 'stopped' if self.scripted() else 'blocked'

    def settle(self):
        """Let a step, door or battle start finish. Says what stopped the walk."""
        e = self.emu
        for _ in range(60):
            e.raw('frames 10')
            if self.battle() and self.battle_screen():
                return 'a battle started (b shows it)'
            if e.in_overworld() and not self.battle():
                break
        e.raw('frames 30')
        if self.battle():
            return 'a battle started (b shows it)'
        if self.scripted():
            return 'a script or conversation started (use text): ' + self.field_text()[:200]
        return None

    def goto(self, tx, ty):
        e = self.emu
        for _ in range(3):                      # a message left open (a nurse's goodbye, a sign): close it with B
            if self.mode() != 'script or conversation running (use text)':
                break
            e.raw('press B 4 30')
        if self.mode() != 'free to move':
            return 'cannot walk now: ' + self.mode() + ' (if a menu is still open, press B until it closes)'
        for attempt in range(12):
            dirs, exact = self.path(tx, ty)
            if dirs is None:
                return f'no way found from {self.me()[:2]} to ({tx},{ty}): walls, water (needs SURF), a ledge, or a person in a one-tile path. `map` shows the tiles. goto never plans THROUGH a door or gate: `goto` the D tile itself (look lists doors/warps), then go on from the other side'
            start_map = e.player()[:2]
            why = None
            for d in dirs:
                px, py, _, _, surf_now = self.me()
                ahead = self.cell(self.grid(), px + DIRS[d][0], py + DIRS[d][1])
                if ahead and (ahead[2] in WATER and not surf_now or ahead[2] == MB_WATERFALL and d == 'UP'
                              and self.cell(self.grid(), px, py)[2] != MB_WATERFALL):
                    self.field_move(d)          # SURF or WATERFALL, then plan again from where it left us
                    why = 'field move' if self.me()[:2] != (px, py) or self.me()[4] != surf_now else 'blocked'
                    break
                why = self.take_step(d)
                if why:
                    break
                if self.cell(self.grid(), *self.me()[:2])[2] == MB_ICE:
                    self.wait_still()           # ride the slide out before the next step
            if why == 'stopped':                # a warp's fade locks the controls before the map changes
                for _ in range(12):
                    if e.player()[:2] != start_map:
                        break
                    e.raw('frames 10')
            if why == 'map' or e.player()[:2] != start_map:
                self.settle()
                for _ in range(20):             # the new map's fade-in also locks the controls
                    if not self.scripted():
                        break
                    e.raw('frames 10')
                g, n, x, y = e.player()
                return f'went through a door or map edge: now in {map_name(g, n)} ({x},{y})'
            if why == 'stopped':
                return f'stopped at {self.me()[:2]}: ' + (self.settle() or 'something took control for a moment; look')
            if why in ('blocked', 'field move'):
                e.raw('frames 20')
                continue                           # somebody walked into the way, or SURF/WATERFALL: plan again
            e.raw('frames 16')
            stopped = self.settle() if (self.battle() or self.scripted() or not e.in_overworld()) else None
            if stopped and not self.battle():   # maybe a warp under the last step, still fading out
                for _ in range(12):
                    if e.player()[:2] != start_map:
                        break
                    e.raw('frames 10')
                if e.player()[:2] != start_map:
                    for _ in range(20):
                        if not self.scripted():
                            break
                        e.raw('frames 10')
                    g, n, x, y = e.player()
                    return f'went through a door or stairs: now in {map_name(g, n)} ({x},{y})'
            if stopped:
                return f'stopped at {self.me()[:2]}: {stopped}'
            x, y = self.me()[:2]
            if exact:
                if (x, y) in {(w['x'], w['y']) for w in self.map_json().get('warp_events', [])}:
                    # A warp that did not take you by itself: an exit mat or a staircase, which work when you
                    # walk on in their direction. Try the mat's own direction, then the way you came, then the rest.
                    beh = self.cell(self.grid(), x, y)[2]
                    for d in dict.fromkeys([ARROW_WARP.get(beh), dirs[-1] if dirs else None, 'RIGHT', 'LEFT', 'UP', 'DOWN']):
                        if d is None:
                            continue
                        e.raw(f'press {d} 24 10')
                        for _ in range(12):
                            if e.player()[:2] != start_map:
                                break
                            e.raw('frames 10')
                        self.settle()
                        if e.player()[:2] != start_map:
                            g, n, x, y = e.player()
                            return f'went through (walking {d}): now in {map_name(g, n)} ({x},{y})'
                        if e.player()[2:] != (x, y):
                            return f'at {self.me()[:2]}: stepped off the warp at ({x},{y}) without going through'
                    return f'at ({x},{y}), on a warp that did not take you anywhere'
                return f'at ({x},{y})'
            for d, (dx, dy) in DIRS.items():       # beside it (or across a counter): turn to face it
                if (x + dx, y + dy) == (tx, ty) or (x + 2 * dx, y + 2 * dy) == (tx, ty):
                    if (tx, ty) in {(w['x'], w['y']) for w in self.map_json().get('warp_events', [])} and (x + dx, y + dy) == (tx, ty):
                        e.raw(f'press {d} 24 10')      # a door drawn as solid: walking into it opens it
                        for _ in range(12):
                            if e.player()[:2] != start_map:
                                break
                            e.raw('frames 10')
                        self.settle()
                        if e.player()[:2] != start_map:
                            g, n, x, y = e.player()
                            return f'went through the door: now in {map_name(g, n)} ({x},{y})'
                    if self.me()[3] != d:
                        e.raw(f'press {d} 2 14')
                    return f'at ({x},{y}), facing {d} toward ({tx},{ty}) (press A to talk or read)'
            return f'at ({x},{y}), as near as the way goes'
        return f'blocked at {self.me()[:2]}: a person stands in the only way (a beaten trainer never moves: look for another way, such as a ladder from the floor below)'

    def draw(self, radius=None):
        grid, people = self.grid(), self.objects()
        mj = self.map_json()
        warps = self.live_warps(grid)
        signs = {(s['x'], s['y']) for s in mj.get('bg_events', [])}
        px, py = self.me()[:2]
        w, h = grid[0] - 15, grid[1] - 14
        x0, x1, y0, y1 = (-1, w, -1, h) if radius is None else (px - radius[0], px + radius[0], py - radius[1], py + radius[1])
        x0, y0, x1, y1 = max(x0, -1), max(y0, -1), min(x1, w), min(y1, h)
        rows = ['     ' + ''.join(str(x // 10 % 10) if x % 10 == 0 and x >= 0 else ' ' for x in range(x0, x1 + 1)),
                '     ' + ''.join(str(x % 10) if x >= 0 else ' ' for x in range(x0, x1 + 1))]
        for y in range(y0, y1 + 1):
            row = ''
            for x in range(x0, x1 + 1):
                c = self.cell(grid, x, y)
                if (x, y) == (px, py):
                    ch = '@'
                elif (x, y) in people:
                    ch = 'N'
                elif (x, y) in warps:
                    ch = 'D'
                elif (x, y) in signs:
                    ch = 'S'
                elif c is not None and c[2] == 0x83:                      # MB_PC: face it and press A
                    ch = 'P'
                elif c is None or not (0 <= x < w and 0 <= y < h):
                    ch = ' ' if c is None or c[0] else '+'       # + : open ground past the map's edge (a connection)
                elif c[2] in LEDGE:
                    ch = {'RIGHT': '>', 'LEFT': '<', 'UP': '^', 'DOWN': 'v'}[LEDGE[c[2]]]
                elif c[2] in WATER and not c[0]:
                    ch = '~'
                elif c[2] in ICE:
                    ch = '='
                elif c[0]:
                    ch = '#'
                else:
                    ch = ',' if c[2] == 2 else '.'
                row += ch
            rows.append(f'{y:4} ' + row)
        return '\n'.join(rows)

    def look(self, whole=False):
        e = self.emu
        g, n, x, y = e.player()
        _, _, elev, facing, surfing = self.me()
        mj = self.map_json()
        out = [f'{map_name(g, n)} ({x},{y}) facing {facing}{" SURFING" if surfing else ""}; {self.mode()}',
               self.draw(None if whole else (14, 9)),
               'legend: @ you  . floor  , tall grass  = ice (you slide until something stops you)  # solid  ~ water  N person/object  D door/warp  S sign  P PC  v<>^ ledge  + map edge you can cross']
        live = {lid: pos for pos, lid in self.objects().items()}
        ppl = []
        for i, o in enumerate(mj.get('object_events', []), 1):
            if i in live:
                gfx = o.get('graphics_id', '').replace('OBJ_EVENT_GFX_', '')
                trainer = '' if o.get('trainer_type') in (None, '0', 'TRAINER_TYPE_NONE') else f' TRAINER sight {o.get("trainer_sight_or_berry_tree_id")}'
                ppl.append(f'  {live[i]} {gfx}{trainer}')
        if ppl:
            out.append('people/objects:\n' + '\n'.join(ppl))
        if mj.get('warp_events'):
            live_w = self.live_warps(self.grid())
            out.append('doors/warps: ' + '; '.join(f"({w['x']},{w['y']})->{w['dest_map'].replace('MAP_', '')}" for w in mj['warp_events'] if (w['x'], w['y']) in live_w))
        if mj.get('bg_events'):
            out.append('signs/hidden: ' + ' '.join(f"({s['x']},{s['y']})" for s in mj['bg_events']))
        if mj.get('connections'):
            out.append('connections: ' + '; '.join(f"{c['direction']}->{c['map'].replace('MAP_', '')}" for c in mj['connections']))
        if self.scripted():
            out.append('text: ' + self.field_text()[:400])
        return '\n'.join(out)

    # --- conversations
    def choosing(self):
        """Is a YES/NO box or a list of choices waiting for an answer in the field?"""
        e = self.emu
        want = {e.addr(f) | 1 for f in ('Task_YesNoMenu_HandleInput', 'Task_MultichoiceMenu_HandleInput')}
        tasks = e.read(e.addr('gTasks'), 16 * 40)  # include/task.h
        return any(active and func in want for func, active in struct.iter_unpack('<IB35x', tasks))

    def text(self, limit=40):
        e = self.emu
        out, last, same = [], None, 0
        for i in range(limit):
            if self.battle():
                out.append('-> a battle started (b shows it)')
                break
            if not e.in_overworld():
                e.raw('frames 60')
                if not e.in_overworld() and not self.battle():
                    out.append('-> a menu or scene opened (look at a shot)')
                    break
                continue
            if not self.scripted():
                out.append('-> free to move')
                break
            t = self.field_text()
            if t != last:
                if t:
                    out.append('"' + t + '"')
                last, same = t, 0
                if t.rstrip().endswith('?') and i:
                    for _ in range(20):         # it is still printing: wait for its box, or the answer is lost
                        if self.choosing():
                            break
                        e.raw('frames 10')
                    e.raw('frames 12')
                    out.append('-> a question: press A for YES / the first choice, press B for NO (a shot shows the choices); then `text` again')
                    break
            else:
                same += 1
                if same >= 20:
                    out.append('-> still busy and the text has not changed: a menu or choice is probably open (look at a shot)')
                    break
            if self.choosing():                 # also when it was up already: an A here would answer it
                e.raw('frames 12')              # the box ignores its first frames, and would lose the answer
                out.append('-> a question: press A for YES / the first choice, press B for NO (a shot shows the choices); then `text` again')
                break
            e.raw('press A 4 36')
        else:
            out.append(f'-> still talking after {limit} presses; `text` again')
        return '\n'.join(out)

    # --- battles
    def battler(self, i):
        b = self.emu.read(self.emu.addr('gBattleMons') + i * 0x58, 0x58)
        species, = struct.unpack('<H', b[0:2])
        moves = struct.unpack('<4H', b[0x0C:0x14])
        hp, = struct.unpack('<H', b[0x28:0x2A])
        maxhp, = struct.unpack('<H', b[0x2C:0x2E])
        status, = struct.unpack('<I', b[0x4C:0x50])
        st = next((n for mask, n in STATUS if status & mask), '')
        return {'species': self.species.get(species, str(species)), 'level': b[0x2A], 'hp': hp, 'max': maxhp, 'status': st,
                'moves': moves, 'pp': b[0x24:0x28]}

    def opponent(self, foe):
        # The opponent's health bar is 48 pixels wide.
        bar = max(1, 48 * foe['hp'] // foe['max']) if foe['hp'] else 0
        return f"foe: {foe['species']} lv{foe['level']} HP bar {bar}/48 {foe['status']}"

    def b(self):
        if not self.battle():
            return 'not in a battle'
        flags = self.emu.r32('gBattleTypeFlags')
        me, foe = self.battler(0), self.battler(1)
        out = [('TRAINER battle' if flags & 8 else 'WILD battle') + (' (double)' if flags & 1 else '') + '; ' + self.mode()]
        out.append(f"  you: {me['species']} lv{me['level']} hp {me['hp']}/{me['max']} {me['status']}")
        out.append('  ' + self.opponent(foe))
        e = self.emu
        for slot, move in enumerate(me['moves']):
            if not move:
                continue
            _, power, kind, accuracy = e.read(e.addr('gBattleMoves') + move * 12, 4)
            description = decode(e.read(e.r32(e.addr('gMoveDescriptionPointers') + (move - 1) * 4), 160))
            out.append(f"    move {slot + 1}: {self.move_label(self.moves[move])} {TYPES[kind]} pp {me['pp'][slot]} "
                       f"power {power if power > 1 else '-'} accuracy {accuracy or '-'}  {description}")
        for i, m in enumerate(e.party()):
            status = e.r32(e.addr('gPlayerParty') + i * reclamation.MON_SIZE + 80)
            st = next((n for mask, n in STATUS if status & mask), '') if m['hp'] else 'FNT'
            out.append(f"  party {i + 1}: {self.species[m['species']]} lv{m['level']} {m['hp']}/{m['max_hp']} {st}")
        out.append('  last text: ' + self.battle_text()[:200])
        return '\n'.join(out)

    def bwait(self, limit=6000, decline=None):
        """Run the battle until the player must choose. Returns (why, [battle text])."""
        e = self.emu
        log, last, lastf, still, start = [], None, None, e.frame(), e.frame()
        while e.frame() - start < limit:
            if not self.battle():
                return self.after_battle(log)
            if not self.battle_screen():
                e.raw('frames 30')
                if self.battle() and not self.battle_screen():
                    return 'another screen is open. If it is the party screen (your POKeMON fainted): `switch N` sends out party member N (1-6). Otherwise look at a shot and use presses', log
                continue
            f = e.r32('gBattlerControllerFuncs')
            if f in self.menu:
                return 'menu', log
            t = self.battle_text()
            if t and t != last:
                log.append(t)
                last = t
                if 'make room' in t or 'Delete' in t:
                    return 'a new move, and four known: `learn no` keeps the old moves, `learn MOVE` forgets MOVE for it', log
            if t != decline and self.asking():
                return 'a question (use the next POKeMON / switch?): `switch NAME` for YES, or fight for NO', log
            if f != lastf:
                lastf, still = f, e.frame()
            if f in self.text_wait or e.frame() - still > 90:
                e.raw('press B 4 10')
                still = e.frame()
            else:
                e.raw('frames 10')
        return f'the battle did not reach a choice in {limit} frames (look at a shot)', log

    def after_battle(self, log):
        e = self.emu
        idle = 0
        for _ in range(400):
            if self.battle():                   # it was the fade INTO a battle, not out of one
                why, more = self.bwait()
                return why, log + more
            if e.in_overworld():
                e.raw('frames 30')
                return 'battle over' + ('; a script is running (use text): ' + self.field_text()[:150] if self.scripted() else ''), log
            e.raw('frames 20')
            idle += 1
            if idle % 12 == 0:                  # an evolution or a new move waits for A (B would stop the evolution)
                e.raw('press A 4 20')
        return 'battle over, but another scene is still showing (look at a shot)', log

    def fight(self, slot):
        e = self.emu
        why, log = self.bwait()
        if why.startswith('a question (use the next'):   # fighting on means NO
            why, more = self.bwait(decline=self.battle_text())
            log += more
        if why != 'menu':
            return '\n'.join(log + ['-> ' + why])
        e.raw(f'w8 {e.addr("gActionSelectionCursor")} 0')
        e.raw('press A 4 30')
        for _ in range(40):
            if e.r32('gBattlerControllerFuncs') in self.move_menu:
                break
            e.raw('frames 5')
        e.raw('frames 10')                      # the move menu sets its cursor as it opens: write after that
        for _ in range(3):                      # an A pressed while the menu is still drawing is lost
            e.raw(f'w8 {e.addr("gMoveSelectionCursor")} {slot - 1}')
            e.raw('frames 2')
            e.raw('press A 4 30')
            if e.r32('gBattlerControllerFuncs') not in self.move_menu:
                break
        why, log = self.bwait()
        me, foe = self.battler(0), self.battler(1)
        tail = f"-> {why}" + (f"; you {me['species']} {me['hp']}/{me['max']} {me['status']}, {self.opponent(foe)}" if why == 'menu' else '')
        return '\n'.join(log + [tail])

    @staticmethod
    def move_failed(turn):
        # Either side can move first. Only count messages following our attack.
        ours = False
        for line in turn.splitlines():
            if ' used ' in line:
                ours = not line.startswith(('Wild ', 'Foe '))
            elif ours and re.search(r"doesn.t affect|had no effect!|moves miss with|raised its FIRE power|ineffective|But it failed!|restored HP using", line):
                return True
        return False

    def auto(self, slot, floor=25):
        out = []
        e = self.emu
        for _ in range(60):                     # the battle may still be fading in
            if self.battle():
                break
            e.raw('frames 10')
        if not self.battle():
            return 'not in a battle'
        if e.r32('gBattleTypeFlags') & 1:
            return '-> stopped: choose moves and targets by hand in doubles'
        why, log = self.bwait()
        if why.startswith('a question (use the next'):   # as `fight`: NO, the same POKeMON fights on
            why, more = self.bwait(decline=self.battle_text())
            log += more
        if why != 'menu':
            return '\n'.join(log + ['-> ' + why])
        out.extend(log)
        pair = e.r32('gBattlerPartyIndexes')    # both party slots, even for two foes of the same species
        for _ in range(60):
            me = self.battler(0)
            if not me['hp']:
                out.append('-> stopped: your POKeMON fainted')
                break
            if me['hp'] * 100 <= floor * me['max']:
                out.append(f"-> stopped: {me['species']} is at {me['hp']}/{me['max']} (at or below {floor}%)")
                break
            if not me['moves'][slot - 1] or not me['pp'][slot - 1]:
                out.append(f'-> stopped: no move with PP in slot {slot}')
                break
            r = self.fight(slot)
            out.append(r)
            if '-> menu' not in r:
                break
            if e.r32('gBattlerPartyIndexes') != pair:
                out.append('-> stopped: a different POKeMON is out')
                break
            if self.move_failed(r):
                out.append('-> stopped: observed immunity or failed move')
                break
        else:
            out.append('-> stopped: 60 turns')
        return '\n'.join(out)

    def switch(self, n):
        """In the party screen (opened by a faint, or by POKeMON in the action menu): send out party member n."""
        e = self.emu
        why = None
        want = None                                          # by number: the POKeMON `b` lists at that place now
        if str(n).isdigit():
            before = e.party()
            if 1 <= int(n) <= len(before):
                want = before[int(n) - 1]['personality']
        if self.battle() and self.battle_screen():           # at the action menu: open POKeMON first
            if self.asking():                                # a question already reported: YES, a free switch
                why, log = 'use the next', []
            else:
                why, log = self.bwait()
            if why == 'menu':
                e.raw(f'w8 {e.addr("gActionSelectionCursor")} 2')
                e.raw('frames 2')
                e.raw('press A 4 90')
            elif 'use the next' in why:
                for _ in range(6):                           # "Use next POKeMON?" YES: opens the party screen
                    e.raw('press A 4 30')                    # (an A pressed before the question is ready is lost)
                    if self.wait_cb2('CB2_UpdatePartyMenu', 120):
                        break
            elif self.battle_screen() or not self.battle():
                return '\n'.join(log + ['-> ' + why])
            e.raw('frames 30')
        party = e.party()                                    # the party screen's own order, which the battle changes
        names = [str(self.species.get(m['species'], m['species'])) for m in party]
        found = [i for i, m in enumerate(party) if m['hp'] and (m['personality'] == want or names[i] == str(n).upper())]
        if not found:
            return (f'{n} cannot be sent out (fainted, or not in the party). The party screen shows: '
                    + ', '.join(f"{nm} {m['hp']}/{m['max_hp']}" for nm, m in zip(names, party)))
        n = found[0] + 1
        slot = e.addr('gPartyMenu') + 9
        for _ in range(12):
            cur = e.r8(slot)
            if cur == n - 1:
                break
            e.raw('press DOWN 4 12' if cur < n - 1 or cur > 5 else 'press UP 4 12')
        else:
            return 'the party cursor did not reach that slot (look at a shot)'
        e.raw('press A 4 40')                                # the POKeMON: opens SHIFT/SEND OUT, SUMMARY, CANCEL
        e.raw('press A 4 60')                                # SHIFT / SEND OUT
        if not self.battle():
            return 'chosen (not in a battle: look at a shot)'
        why, log = self.bwait()
        me = self.battler(0)
        return '\n'.join(log + [f"-> {why}; out now: {me['species']} {me['hp']}/{me['max']}"])

    def ball(self, name='POKE_BALL'):
        """Throw a ball (wild battles): POKE_BALL unless another is named."""
        return self.use(name if name.upper().endswith('BALL') else name + '_BALL')

    def find_item(self, name):
        """(pocket, place in its list) of an item in the bag's ITEMS, KEY ITEMS or POKE BALLS pocket."""
        e = self.emu
        for p in range(3):
            ptr, cap = struct.unpack('<IB', e.read(e.addr('gBagPockets') + p * 8, 5))
            raw = e.read(ptr, cap * 4)
            items = [struct.unpack('<H', raw[j * 4:j * 4 + 2])[0] for j in range(cap)]
            items = [str(self.items.get(i, i)) for i in items if i]
            if name in items:
                return p, items.index(name)
        return None, None

    def wait_cb2(self, func, frames=300):
        e = self.emu
        want = e.addr(func) | 1
        for _ in range(frames // 10):
            if e.r32(e.addr('gMain') + MAIN_CALLBACK2) | 1 == want:
                e.raw('frames 20')
                return True
            e.raw('frames 10')
        return False

    def teach(self, tm, who, forget=None):
        """Teach a TM or HM from the TM CASE (field only) to party member WHO, forgetting FORGET if it knows four."""
        e = self.emu
        tm = tm.upper()
        b = self.bag()
        held = re.findall(r'(HM\d\d|TM\d\d)', b.split('TMs:')[1].split('\n')[0]) if 'TMs:' in b else []
        if tm not in held:
            return f'no {tm} in the TM CASE: ' + ', '.join(held)
        order = sorted(h for h in held if h.startswith('HM')) + sorted(h for h in held if h.startswith('TM'))
        if self.mode() != 'free to move':
            return 'teach from the overworld only: ' + self.mode()
        party = e.party()
        names = [str(self.species.get(m['species'], m['species'])) for m in party]
        mon = party[int(who) - 1] if str(who).isdigit() else party[names.index(who.upper())] if who.upper() in names else None
        if mon is None:
            return f'no {who} in the party: ' + ', '.join(names)
        known = [str(self.moves.get(v, v)) for v in mon['moves']]
        if len(known) == 4 and (not forget or forget.upper() not in known):
            return f'{who} knows four moves ({", ".join(map(self.move_label, known))}): name the one to forget, as `teach {tm} {who} MOVE`'
        if len(known) == 4 and forget.upper() in self.hms:
            reason = decode(e.read('gText_PokeSum_HmMovesCantBeForgotten', 80))
            return f'error: {self.move_label(forget.upper())}: {reason} Choose another move or visit the Move Deleter.'
        self.start_menu(STARTMENU_BAG)
        if not self.wait_cb2('CB2_BagMenuRun'):
            return 'the bag did not open (look at a shot)'
        state = e.addr('gBagMenuState')
        for _ in range(4):
            if e.r16(state + 6) == 1:
                break
            e.raw('press RIGHT 4 40' if e.r16(state + 6) < 1 else 'press LEFT 4 40')
        _, idx = self.find_item('TM_CASE')
        for _ in range(30):
            cur = e.r16(state + 10) + e.r16(state + 16)
            if cur == idx:
                break
            e.raw('press DOWN 4 10' if cur < idx else 'press UP 4 10')
        e.raw('press A 4 40')                   # TM CASE: OPEN
        e.raw('press A 4 120')
        e.raw('frames 60')
        for _ in range(len(order) + 2):         # the case remembers its cursor: go to the top (the HMs)
            e.raw('press UP 4 8')
        for _ in range(order.index(tm)):
            e.raw('press DOWN 4 8')
        e.raw('press A 4 40')                   # the TM: USE
        e.raw('press A 4 60')
        if not self.wait_cb2('CB2_UpdatePartyMenu', 200):
            return f'{tm}: no party screen opened (look at a shot)'
        before = [m['moves'] for m in e.party()]
        r = self.pick(who)
        out = [r]
        # The party menu expands its rejection into gStringVar4 before closing.
        message = self.field_text()
        for _ in range(80):                     # "Booted up a TM", "Teach X to Y?", the forget question
            e.raw('frames 15')
            cb = e.r32(e.addr('gMain') + MAIN_CALLBACK2) | 1
            if cb == e.addr('CB2_RunPokemonSummaryScreen') | 1:
                if forget:                      # the forget screen: the cursor starts on the first move
                    e.raw('frames 60')
                    for _ in range(known.index(forget.upper())):
                        e.raw('press DOWN 4 20')
                    e.raw('press A 4 60')
                    forget = None
                continue                        # (still closing)
            if e.in_overworld() and not self.scripted():
                break
            if [m['moves'] for m in e.party()] != before or cb == e.addr('CB2_BagMenuRun') | 1:
                e.raw('press B 4 40')           # learned: B closes the messages, the TM CASE and the bag
            else:
                e.raw('press A 4 20')
        for _ in range(10):
            if e.in_overworld() and not self.scripted():
                break
            e.raw('press B 4 40')
        e.raw('frames 60')
        after = [m['moves'] for m in e.party()]
        changed = [i for i in range(len(after)) if after[i] != before[i]]
        if changed:
            m = e.party()[changed[0]]
            out.append(f"-> {self.species.get(m['species'])} now knows " + ', '.join(self.move_label(self.moves[v]) for v in m['moves']))
        else:
            reason = message if 'not compatible' in message or 'already knows' in message else 'Check the game screen.'
            out.append(f'error: no move changed. {reason}')
        return '\n'.join(out)

    def use(self, name, target=None, move=None):
        """Use an item from the bag, in battle or in the field: a ball, or a medicine on a party member (name or place).
        An ETHER or MAX_ETHER also takes the move to fill (default: the one with the fewest PP)."""
        e = self.emu
        name = name.upper().replace(' ', '_').replace('POKEBALL', 'POKE_BALL')
        pocket, idx = self.find_item(name)
        if pocket is None:
            return f'no {name} in the ITEMS, KEY ITEMS or POKE BALLS pockets (`bag` lists them)'
        in_battle = self.battle()
        if in_battle:
            why, log = self.bwait()
            if why != 'menu':
                return '\n'.join(log + ['-> ' + why])
            before = e.r8('gPlayerPartyCount')
            for _ in range(3):                  # an A pressed while the menu is still drawing is lost
                e.raw(f'w8 {e.addr("gActionSelectionCursor")} 1')
                e.raw('frames 2')
                e.raw('press A 4 30')
                if not self.battle_screen() or self.wait_cb2('CB2_BagMenuRun', 60):
                    break
        else:
            if pocket == 2:
                return 'balls are thrown in wild battles'
            if self.mode() != 'free to move':
                return 'cannot open the bag now: ' + self.mode()
            self.start_menu(STARTMENU_BAG)
        if not self.wait_cb2('CB2_BagMenuRun'):
            return 'the bag did not open (look at a shot)'
        state = e.addr('gBagMenuState')
        for _ in range(4):
            cur = e.r16(state + 6)
            if cur == pocket:
                break
            e.raw('press RIGHT 4 40' if cur < pocket else 'press LEFT 4 40')
        for _ in range(40):
            cur = e.r16(state + 8 + 2 * pocket) + e.r16(state + 14 + 2 * pocket)
            if cur == idx:
                break
            e.raw('press DOWN 4 10' if cur < idx else 'press UP 4 10')
        else:
            return 'the bag cursor did not reach the item (look at a shot)'
        e.raw('press A 4 40')                   # the item: USE / CANCEL (the field adds GIVE and TOSS)
        e.raw('press A 4 60')                   # USE
        if pocket == 2:
            why, log = self.bwait()
            caught = e.r8('gPlayerPartyCount') > before
            return '\n'.join(log + [f"-> {why}" + ('; CAUGHT (now in the party)' if caught else '')])
        if not self.wait_cb2('CB2_UpdatePartyMenu', 200):
            return f'{name}: no party screen opened (this item may not need a target; look at a shot)'
        look = lambda: [(m['hp'], m['status'], m['pp']) for m in e.party()]
        before_hp = look()
        r = self.pick(target or 1)
        if name in ('ETHER', 'MAX_ETHER'):      # a list of the four moves opens: pick one
            mon = e.party()[self.picked]
            names = [str(self.moves.get(v, v)) for v in mon['moves']]
            k = names.index(move.upper()) if move and move.upper() in names else mon['pp'].index(min(mon['pp']))
            e.raw('frames 30')
            for _ in range(k):
                e.raw('press DOWN 4 12')
            e.raw('press A 4 30')
            r += f' ({names[k]})'
        for _ in range(12):                     # the HP bar fills before the party screen closes
            e.raw('frames 20')
            if look() != before_hp:
                break
        changed = look() != before_hp
        if not changed and e.r32(e.addr('gMain') + MAIN_CALLBACK2) | 1 == e.addr('CB2_UpdatePartyMenu') | 1:
            for _ in range(6):                  # "It won't have any effect.": back out to where we came from
                if (self.battle_screen() if in_battle else e.in_overworld() and not self.scripted()):
                    break
                e.raw('press B 4 60')
            return r + f'\n-> {name} would have no effect: nothing used'
        if in_battle:
            for _ in range(12):                 # "...'s HP was restored": A closes it and the party screen
                if self.battle_screen():
                    break
                e.raw('press A 4 40')
            why, log = self.bwait()
            return '\n'.join([r] + log + ['-> ' + why])
        for _ in range(60):                     # the message (a FULL RESTORE's is two), then out of the bag and the Start menu
            if e.in_overworld() and not self.scripted():
                break
            # B would stop the evolution a RARE CANDY can bring; back in the bag, A would use another
            bag = e.r32(e.addr('gMain') + MAIN_CALLBACK2) | 1 == e.addr('CB2_BagMenuRun') | 1
            e.raw('press A 4 40' if name == 'RARE_CANDY' and not bag else 'press B 4 40')
            e.raw('frames 20')
        else:
            return r + '\n-> the item was used, but a menu is still open: press B until it closes (look at a shot)'
        e.raw('frames 60')
        m = e.party()[[str(self.species.get(x['species'], x['species'])) for x in e.party()].index(str(target).upper()) if target and not str(target).isdigit() else int(target or 1) - 1]
        return r + f"\n-> now {self.species.get(m['species'], m['species'])} {m['hp']}/{m['max_hp']}"

    def buy(self, name, n=1):
        """Facing a shop clerk: buy N of an item, and leave the shop."""
        e = self.emu
        name, n = name.upper().replace(' ', '_'), int(n)
        if not 1 <= n <= 99:
            return 'error: buy between 1 and 99 items'
        money = reclamation.game_state(e)['money']
        for _ in range(20):                     # a shop menu left open: close it, the A presses below start from the clerk
            if e.in_overworld() and not self.scripted():
                break
            e.raw('press B 4 50')
        e.raw('press A 4 30')
        listing = {e.addr(f) | 1 for f in ('CB2_InitBuyMenu', 'CB2_BuyMenu')}
        for _ in range(20):                     # the greeting, then BUY (the menu opens on it)
            e.raw('frames 30')
            if (e.r32(e.addr('gMain') + MAIN_CALLBACK2) | 1) in listing:
                if self.wait_cb2('CB2_BuyMenu', 300):
                    break
            e.raw('press A 4 30')
        else:
            return 'error: no shop list opened: stand facing the clerk (`goto` him) and try again'
        e.raw('frames 30')
        shop = e.addr('sShopData')
        ptr = e.r32(shop + 4)
        stock = []
        for j in range(40):
            it = e.r16(ptr + 2 * j)
            if it == 0 or it == 0xFFFF:
                break
            stock.append(str(self.items.get(it, it)))
        try:
            if name not in stock:
                return f'error: {name} is not sold here. This shop sells: ' + ', '.join(stock)
            k = stock.index(name)
            for _ in range(40):
                cur = e.r16(shop + 0xC) + e.r16(shop + 0xE)
                if cur == k:
                    break
                e.raw('press DOWN 4 12' if cur < k else 'press UP 4 12')
            else:
                return f'error: shop cursor did not reach {name}, purchase cancelled'
            before = self.bag_count(name)
            e.raw('press A 4 30')
            e.raw('frames 200')                 # "... How many would you like?" prints slowly, then the quantity box
            # Check the values shop.c will use for the confirmation. UP wraps at the affordable limit.
            handler = e.addr('Task_BuyHowManyDialogueHandleInput') | 1
            tasks = e.read(e.addr('gTasks'), 16 * 40)  # include/task.h
            for i in range(0, len(tasks), 40):
                func, active = struct.unpack_from('<IB', tasks, i)
                if active and func == handler:
                    break
            else:
                return 'error: no quantity prompt (not enough money?), purchase cancelled'
            task = e.addr('gTasks') + i
            item = e.r16(task + 18)  # tItemId = data[5]
            if item != self.items_id(name):
                return f'error: expected {name}, shop selected {self.items.get(item, item)}, purchase cancelled'
            limit = e.r16(shop + 0x14)
            if n > limit:
                return f'error: can only afford {limit} {name}, purchase cancelled'
            for _ in range(n - 1):
                e.raw('press UP 4 10')
            count = e.r16(task + 10)  # tItemCount = data[1]
            if count != n:
                return f'error: expected {name} x{n}, shop selected x{count}, purchase cancelled'
            e.raw('press A 4 30')               # "..., and you want N. That will be ... OK?"
            e.raw('frames 200')
            e.raw('press A 4 30')               # YES
            e.raw('frames 120')
            e.raw('press A 4 60')               # "Here you are!"
            spent = money - reclamation.game_state(e)['money']
            after = self.bag_count(name)
            if after - before != n:
                return f'error: expected {n} more {name}, bag went from {before} to {after}, spent {spent}'
            return f'bought {name} x{n}: spent {spent}, money now {money - spent}'
        finally:
            for _ in range(20):                     # out of the list, SEE YA, "Please come again"
                if e.in_overworld() and not self.scripted():
                    break
                e.raw('press B 4 30')
                e.raw('frames 20')

    def learn(self, choice):
        """At "Delete a move to make room for X?" in battle: `no` keeps the old moves, or MOVE is forgotten for X."""
        e = self.emu
        e.raw('frames 60')                      # the question finishes printing and the YES/NO box opens
        choice = choice.upper().replace(' ', '_')
        if choice == 'NO':
            for _ in range(12):                 # NO (B, also backs out of the move list) until "Stop learning X?"
                e.raw('press B 4 60')           # pressing A before then would answer YES to "Delete a move?"
                if 'Stop learning' in self.battle_text():
                    break
            else:
                return 'did not reach "Stop learning?" (look at a shot)'
            for _ in range(5):                  # YES, once its box is up ("X did not learn Y.")
                e.raw('frames 60')
                e.raw('press A 4 30')
                e.raw('frames 30')
                if 'did not learn' in self.battle_text() or 'Stop learning' not in self.battle_text():
                    break
        else:
            who = [m for m in e.party() if choice in [str(self.moves.get(v, v)) for v in m['moves']]]
            if not who:
                return f'no POKeMON in the party knows {choice}: name one of the four moves of the one learning, or `learn no`'
            k = [str(self.moves.get(v, v)) for v in who[0]['moves']].index(choice)
            e.raw('press A 4 60')               # YES: "Which move should be forgotten?"
            if not self.wait_cb2('CB2_RunPokemonSummaryScreen', 400):
                e.raw('press A 4 30')
                if not self.wait_cb2('CB2_RunPokemonSummaryScreen', 300):
                    return 'the move list did not open (look at a shot)'
            e.raw('frames 60')
            for _ in range(k):
                e.raw('press DOWN 4 20')
            e.raw('press A 4 60')
        why, log = self.bwait()
        return '\n'.join(log + ['-> ' + why])

    def items_id(self, name):
        return next(k for k, v in self.items.items() if v == name)

    def hold(self, name, target):
        """In the field: give a party member an item to hold (bag -> item -> GIVE -> the POKeMON)."""
        e = self.emu
        name = name.upper().replace(' ', '_').replace('.', '')
        pocket, idx = self.find_item(name)
        took = ''
        if pocket is None:
            if name.endswith('_BERRY') and self.bag_count(name):
                return f'error: hold cannot open the Berry Pouch. Use Bag → Key Items → Berry Pouch → {name} → Give.'
            holders = [m for m in e.party() if self.items.get(m['item']) == name]
            if not holders:
                return f'no {name} in the bag (`bag` lists it)'
            took = self.take(str(self.species.get(holders[0]['species'], holders[0]['species']))) + '\n'
            pocket, idx = self.find_item(name)
            if pocket is None:
                return took + f'could not take {name} back (look at a shot)'
        if self.mode() != 'free to move':
            return took + 'cannot open the bag now: ' + self.mode()
        self.start_menu(STARTMENU_BAG)
        if not self.wait_cb2('CB2_BagMenuRun'):
            return 'the bag did not open (look at a shot)'
        state = e.addr('gBagMenuState')
        for _ in range(4):
            cur = e.r16(state + 6)
            if cur == pocket:
                break
            e.raw('press RIGHT 4 40' if cur < pocket else 'press LEFT 4 40')
        for _ in range(40):
            cur = e.r16(state + 8 + 2 * pocket) + e.r16(state + 14 + 2 * pocket)
            if cur == idx:
                break
            e.raw('press DOWN 4 10' if cur < idx else 'press UP 4 10')
        e.raw('press A 4 40')                   # the item's menu: USE / GIVE / TOSS / CANCEL, or a shorter one
        ptr, n = e.r32('sContextMenuItemsPtr'), e.r8('sContextMenuNumItems')
        actions = list(e.read(ptr, n))
        if 3 not in actions:                    # ITEMMENUACTION_GIVE
            e.raw('press B 4 30'); e.raw('press B 4 30'); e.raw('press B 4 60')
            return f'{name} cannot be given to a POKeMON'
        for _ in range(actions.index(3)):
            e.raw('press DOWN 4 12')
        e.raw('press A 4 60')
        if not self.wait_cb2('CB2_UpdatePartyMenu', 200):
            return 'no party screen opened (look at a shot)'
        r = self.pick(target)
        want = self.items_id(name)
        for i in range(8):                      # "was given ... to hold"; or "switch the two items?": YES
            e.raw('frames 30')
            if e.party()[self.picked]['item'] == want:
                break
            if i == 3:
                e.raw('press A 4 30')
        for _ in range(20):                     # the message, the bag, the Start menu
            if e.in_overworld() and not self.scripted():
                break
            e.raw('press B 4 30')
            e.raw('frames 10')
        m = e.party()[self.picked]
        return took + r + f"\n-> {self.species.get(m['species'], m['species'])} holds {self.items.get(m['item'], m['item'])}"

    def take(self, name):
        """In the field: take a party member's held item back into the bag (Start -> POKeMON -> it -> ITEM -> TAKE)."""
        e = self.emu
        names = [str(self.species.get(m['species'], m['species'])) for m in e.party()]
        if name.upper() not in names:
            return f'no {name} in the party: ' + ', '.join(names)
        k = names.index(name.upper())
        item = e.party()[k]['item']
        if not item:
            return f'{name.upper()} holds nothing'
        if self.mode() != 'free to move':
            return 'take works from the overworld only: ' + self.mode()
        self.start_menu(STARTMENU_POKEMON)
        if e.in_overworld():
            return 'the party screen did not open (look at a shot)'
        self.pick(k + 1)                                    # its submenu: SUMMARY, field moves, SWITCH, ITEM, CANCEL
        for opt in (3, 5):                                  # CURSOR_OPTION_ITEM, then CURSOR_OPTION_TAKE_ITEM
            e.raw('frames 20')
            internal = e.r32('sPartyMenuInternal')
            actions = list(e.read(internal + 15, 9))
            if opt not in actions[:actions[8]]:
                e.raw('press B 4 30')
                return 'its menu has no ' + ('ITEM' if opt == 3 else 'TAKE') + ' (look at a shot)'
            for _ in range(actions.index(opt)):
                e.raw('press DOWN 4 12')
            e.raw('press A 4 30')
        for _ in range(10):                                 # "Received X from Y.", then out of the menus
            e.raw('frames 30')
            if not e.party()[k]['item']:
                break
        for _ in range(12):
            if e.in_overworld() and not self.scripted():
                break
            e.raw('press B 4 40')
        if e.party()[k]['item']:
            return f'{name.upper()} still holds {self.items.get(item, item)} (look at a shot)'
        return f'took {self.items.get(item, item)} from {name.upper()} into the bag'

    def pick(self, n):
        """On any party screen (using an item, SWITCH, a TM): move the cursor to party member n (a name, or its place on that screen) and press A."""
        e = self.emu
        party = e.party()
        names = [str(self.species.get(m['species'], m['species'])) for m in party]
        if str(n).isdigit():
            n = int(n)
        elif str(n).upper() in names:
            n = names.index(str(n).upper()) + 1
        else:
            return f'no {n} in the party: ' + ', '.join(names)
        moving = e.r8(e.addr('gPartyMenu') + 11) == 8      # PARTY_ACTION_SWITCH: "Move to where?"
        slot = e.addr('gPartyMenu') + (10 if moving else 9)
        for _ in range(12):
            cur = e.r8(slot)
            if cur == n - 1:
                break
            e.raw('press DOWN 4 12' if cur < n - 1 or cur > 5 else 'press UP 4 12')
        else:
            return 'the party cursor did not reach that slot (is a party screen open? look at a shot)'
        e.raw('press A 4 60')
        self.picked = n - 1
        m = e.party()[n - 1]
        return f"chose party member {n}: {self.species.get(m['species'], m['species'])} lv{m['level']}"

    def travel(self, tx, ty):
        """goto, running from wild battles on the way (trainers and scripts still stop it)."""
        out = []
        for _ in range(30):
            r = self.goto(tx, ty)
            if 'battle started' in r and self.battle() and not self.emu.r32('gBattleTypeFlags') & 8:
                foe = self.battler(1)
                last = self.run().splitlines()[-1]
                out.append(f"ran from {foe['species']} lv{foe['level']}: {last}")
                if 'battle over' not in last:
                    out.append('-> could not run; the battle is yours (b shows it)')
                    break
                continue
            out.append(r)
            break
        return '\n'.join(out)

    def lead(self, name):
        """Put a POKeMON first in the party (Start -> POKeMON -> it -> SWITCH -> the first slot)."""
        e = self.emu
        party = e.party()
        names = [str(self.species.get(m['species'], m['species'])) for m in party]
        if name.upper() not in names:
            return f'no {name} in the party: ' + ', '.join(names)
        if names.index(name.upper()) == 0:
            return f'{name.upper()} is already first'
        if self.mode() != 'free to move':
            return 'lead works from the overworld only: ' + self.mode()
        self.start_menu(STARTMENU_POKEMON)
        if e.in_overworld():
            return 'the party screen did not open (look at a shot)'
        self.pick(name)                                     # its submenu: SUMMARY, field moves, SWITCH, ITEM, CANCEL
        e.raw('frames 20')
        internal = e.r32('sPartyMenuInternal')
        actions = list(e.read(internal + 15, 9))
        if 1 not in actions[:actions[8]]:                   # CURSOR_OPTION_SWITCH
            e.raw('press B 4 30')
            return 'its menu has no SWITCH (look at a shot)'
        for _ in range(actions.index(1)):
            e.raw('press DOWN 4 12')
        e.raw('press A 4 30')
        if e.r8(e.addr('gPartyMenu') + 11) != 8:
            return 'could not choose SWITCH (look at a shot)'
        self.pick(1)
        e.raw('frames 60')
        for _ in range(8):                                  # out of the party screen and the Start menu
            if e.in_overworld() and not self.scripted():
                break
            e.raw('press B 4 40')
        names = [str(self.species.get(m['species'], m['species'])) for m in e.party()]
        return 'party now: ' + ', '.join(names)

    def wait_still(self):
        """Wait until the player has stopped moving (the end of a slide)."""
        e = self.emu
        last, still = None, 0
        for _ in range(120):
            e.raw('frames 4')
            pos = e.player()
            if pos == last and not self.scripted():
                still += 1
                if still >= 4:
                    return
            else:
                still = 0
            last = pos

    def slide(self, d):
        """One step in direction d; on ice, ride the slide to its end. Prints where you stop."""
        e = self.emu
        d = d.upper()
        if self.mode() != 'free to move':
            return 'cannot move now: ' + self.mode()
        g0 = e.player()[:2]
        x0, y0 = self.me()[:2]
        e.raw(f'hold {d}')                      # held until the step starts (a tap only turns you)
        for _ in range(24):
            e.raw('frames 1')
            if self.me()[:2] != (x0, y0) or e.player()[:2] != g0:
                break
        e.raw(f'release {d}')
        self.wait_still()
        e.raw('frames 10')
        if self.battle():
            return 'a battle started (b shows it)'
        g, n, x, y = e.player()
        if (g, n) != g0:
            return f'went through to {map_name(g, n)} ({x},{y})'
        return f'from ({x0},{y0}) slid {d} to ({x},{y})' + ('' if (x, y) != (x0, y0) else ' (did not move: blocked)')

    def start_menu(self, option):
        """Open the Start menu and choose an entry (STARTMENU_*), from wherever its cursor was left."""
        e = self.emu
        e.raw('press START 4 30')
        order = list(e.read('sStartMenuOrder', e.r8('sNumStartMenuItems')))
        want = order.index(option)
        for _ in range(8):
            cur = e.r8('sStartMenuCursorPos')
            if cur == want:
                break
            e.raw('press DOWN 4 10' if want > cur else 'press UP 4 10')
        e.raw('press A 4 90')

    def save(self):
        """Start -> SAVE -> YES (-> YES to overwrite), and wait for it to finish."""
        e = self.emu
        if self.mode() != 'free to move':
            return 'save from the overworld only: ' + self.mode()
        self.start_menu(STARTMENU_SAVE)
        for _ in range(12):
            e.raw('press A 4 50')
            if e.addr('SaveDialogCB_DoSave') | 1 == e.r32('sSaveDialogCB') | 1:
                break
        for _ in range(100):
            if e.r32('sSaveDialogCB') | 1 == e.addr('SaveDialogCB_ReturnSuccess') | 1 or e.in_overworld() and not self.scripted():
                break
            e.raw('frames 10')
        e.raw('frames 60')
        for _ in range(4):
            if not self.scripted():
                break
            e.raw('press B 4 20')
        return 'saved' if 'saved' in self.field_text() or not self.scripted() else 'the save did not finish (look at a shot)'

    def run(self):
        e = self.emu
        why, log = self.bwait()
        if why != 'menu':
            return '\n'.join(log + ['-> ' + why])
        e.raw(f'w8 {e.addr("gActionSelectionCursor")} 3')
        e.raw('frames 2')
        e.raw('press A 4 30')
        why, log = self.bwait()
        return '\n'.join(log + ['-> ' + why])

    def grind(self, a, b, slot, count=10, floor=35):
        out, fights = [], 0
        if self.emu.party()[0]['hp'] == 0:
            return 'the first POKeMON in the party has fainted: heal it or put a healthy one first (Start -> POKeMON -> SWITCH)'
        for lap in range(400):
            r = self.goto(*(a if lap % 2 == 0 else b))
            if 'battle' in r:
                why, log = self.bwait()
                if why != 'menu' or self.emu.r32('gBattleTypeFlags') & 8:
                    out.extend(log + ['-> ' + (why if why != 'menu' else 'trainer battle')])
                    break
                foe = self.battler(1)
                res = self.auto(slot, floor)
                last = res.splitlines()[-1]
                fights += 1
                me = self.emu.party()[0]
                out.append(f"{fights}. {foe['species']} lv{foe['level']}: {last}  (lead lv{me['level']} {me['hp']}/{me['max_hp']})")
                if 'battle over' not in last or 'script' in last:
                    out.append(res)
                    break
                if me['hp'] * 100 < floor * me['max_hp']:
                    out.append(f'-> stopped: the lead is below {floor}% HP')
                    break
                if fights >= count:
                    break
            elif not r.startswith('at ('):
                out.append('-> ' + r)
                break
        return '\n'.join(out) or 'no battles'

    def bag_pockets(self):
        e = self.emu
        key = e.r32(e.r32('gSaveBlock2Ptr') + SB2_ENCRYPTION_KEY) & 0xFFFF
        for i, name in enumerate(POCKETS):
            ptr, cap = struct.unpack('<IB', e.read(e.addr('gBagPockets') + i * 8, 5))
            raw = e.read(ptr, cap * 4)
            slots = [struct.unpack('<HH', raw[j * 4:j * 4 + 4]) for j in range(cap)]
            yield name, [(self.items.get(item, item), q ^ key) for item, q in slots if item]

    def bag_count(self, name):
        return sum(q for _, slots in self.bag_pockets() for item, q in slots if item == name)

    def bag(self):
        out = []
        for name, slots in self.bag_pockets():
            items = [f"{item} x{q}" for item, q in slots]
            out.append(f'{name}: ' + (', '.join(items) or '-'))
        return '\n'.join(out)

    def command(self, line):
        parts = line.split()
        c, a = parts[0].lower(), parts[1:]
        if c == 'shot':
            self.emu.raw('frames 2')                # a state just loaded has no picture until a frame is drawn
            if not a:                               # a name of its own, so no viewer shows an older picture
                import time
                line = 'shot ' + os.path.join(self.emu.shot_dir, f'{self.label}-{time.time_ns() // 1000000}.png')
        if c == 'state':
            state = reclamation.game_state(self.emu)
            for mon in state['party']:
                mon['moves'] = [self.move_label(name) for name in mon['moves']]
            return reclamation.format_state(state)
        if c == 'look':
            return self.look()
        if c == 'map':
            return self.look(whole=True)
        if c == 'goto':
            return self.goto(int(a[0]), int(a[1]))
        if c == 'text':
            return self.text(int(a[0]) if a else 40)
        if c == 'b':
            return self.b()
        if c == 'fight':
            if len(a) != 1 or a[0] not in ('1', '2', '3', '4'):
                raise ValueError('choose a move: fight N (N = 1-4)')
            return self.fight(int(a[0]))
        if c == 'auto':
            if not 1 <= len(a) <= 2 or a[0] not in ('1', '2', '3', '4'):
                raise ValueError('choose a move: auto N [HP%] (N = 1-4)')
            return self.auto(int(a[0]), int(a[1]) if len(a) > 1 else 25)
        if c == 'switch':
            return self.switch(a[0])
        if c == 'ball':
            return self.ball(*a[:1])
        if c == 'teach':
            return self.teach(a[0], a[1], a[2] if len(a) > 2 else None)
        if c == 'use':
            return self.use(a[0], a[1] if len(a) > 1 else None, a[2] if len(a) > 2 else None)
        if c == 'learn':
            return self.learn(a[0])
        if c == 'buy':
            return self.buy(a[0], a[1] if len(a) > 1 else 1)
        if c == 'hold':
            return self.hold(a[0], a[1])
        if c == 'take':
            return self.take(a[0])
        if c == 'pick':
            return self.pick(a[0])
        if c == 'travel':
            return self.travel(int(a[0]), int(a[1]))
        if c == 'lead':
            return self.lead(a[0])
        if c == 'slide':
            return self.slide(a[0])
        if c == 'save':
            return self.save()
        if c == 'run':
            return self.run()
        if c == 'grind':
            if not 6 <= len(a) <= 8 or a[4].lower() != 'move' or a[5] not in ('1', '2', '3', '4'):
                raise ValueError('choose a move: grind X1 Y1 X2 Y2 move MOVE [N] [HP%] (MOVE = 1-4)')
            return self.grind((int(a[0]), int(a[1])), (int(a[2]), int(a[3])), *map(int, a[5:]))
        if c == 'bag':
            return self.bag()
        if c == 'cells':          # debug: collision, elevation, behaviour of a row of cells
            g = self.grid()
            return ' '.join(f'{x}:{self.cell(g, x, int(a[1]))}' for x in range(int(a[0]), int(a[2]) + 1))
        return emu_run_line(self.emu, line, self.label)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    # One call at a time per session: each call loads the session's state and saves it at the end,
    # so two at once would lose one's play. (Held until this process ends.)
    if os.path.isdir(session_dir(argv[0])):
        lock = open(os.path.join(session_dir(argv[0]), 'play.lock'), 'w')
        fcntl.flock(lock, fcntl.LOCK_EX)
    emu, session = open_target(argv[0])
    assert session, f'{argv[0]} is not a session (make one with reclamation.py emu new)'
    emu.shot_dir = os.path.join(session_dir(session), 'shots')
    os.makedirs(emu.shot_dir, exist_ok=True)
    play = Play(emu, session)
    try:
        for line in argv[1:]:
            print(f'> {line}')
            try:
                out = play.command(line)
            except (reclamation.ToolError, AssertionError, IndexError, ValueError) as err:
                out = f'error: {err}'
            if out and 'went through a warp to' in str(out) and emu.in_overworld():
                px, py = play.me()[:2]
                here = play.cell(play.grid(), px, py)
                if here and here[2] in ARROW_WARP:   # a map edge left us on a gate's door mat
                    out = f'{out}\n(you stand on a door mat: `goto {px} {py}` goes through it, walking {ARROW_WARP[here[2]]})'
            if out:
                print('  ' + str(out).replace('\n', '\n  '))
            if re.match(r'error:|.*(cannot be sent out|did not reach|no way found|cannot open the bag|a menu is still open|^no \S+ in the)', str(out).split('\n')[-1]):
                print('  (that failed: the rest of this call is skipped)')
                break
        # A save the game is writing must finish in this process: a state stored part-way through a
        # flash write and loaded by the next call leaves the game stuck on "SAVING..." for good.
        writing = {emu.addr(f) | 1 for f in ('SaveDialogCB_PrintSavingDontTurnOffPower', 'SaveDialogCB_DoSave',
                                             'SaveDialogCB_PrintSaveResult')}
        for _ in range(100):
            if (emu.r32('sSaveDialogCB') | 1) not in writing or emu.r32('sStartMenuCallback') | 1 != emu.addr('StartCB_Save2') | 1:
                break
            emu.raw('frames 10')
        g, n, x, y = emu.player()
        print(f'[{map_name(g, n)} ({x},{y}) facing {play.me()[3]}; {play.mode()}]')
        emu.raw(f"savestate {os.path.join(session_dir(session), 'state.ss')}")
    finally:
        emu.close()
    return 0


sys.exit(main(sys.argv[1:]))
