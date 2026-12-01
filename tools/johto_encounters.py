#!/usr/bin/env python3
"""Build a Johto map's wild encounter table from Gold, Silver and Crystal.

Usage: tools/johto_encounters.py <GSC_MAP_NAME> <FR_MAP_CONSTANT> <label>
  e.g. tools/johto_encounters.py ROUTE_29 MAP_ROUTE29 sRoute29

Grass only for now. Each species' target rate is its average rate across the
three games and the three times of day (there is no clock yet), every species
gets at least one slot (when there are more species than slots the rarest
are dropped and reported), and the table is written into
pokefirered/src/data/wild_encounters.json for both builds, replacing any
existing entry for the same map.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GSC_GRASS_RATES = [30, 30, 20, 10, 5, 4, 1]
FR_LAND_RATES = [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1]
SPECIES_FIXES = {"NIDORAN_F": "NIDORAN_F", "NIDORAN_M": "NIDORAN_M", "FARFETCH_D": "FARFETCHD", "MR__MIME": "MR_MIME", "HO_OH": "HO_OH"}


def variant_lines(path, defines):
    """Yield the file's lines with IF DEF(_X)/ELIF/ELSE/ENDC resolved."""
    stack = []  # [taken_already, active]
    for raw in open(path):
        line = raw.split(";")[0].strip()
        m = re.match(r"(IF|ELIF)\s+DEF\((\w+)\)", line)
        if m:
            cond = m.group(2) in defines
            if m.group(1) == "IF":
                stack.append([cond, cond])
            else:
                stack[-1][1] = cond and not stack[-1][0]
                stack[-1][0] = stack[-1][0] or cond
            continue
        if line == "ELSE":
            stack[-1][1] = not stack[-1][0]
            continue
        if line == "ENDC":
            stack.pop()
            continue
        if all(s[1] for s in stack):
            yield line


def grass_table(path, defines, gsc_map):
    """Return (percent, [[(level, species) x7] x3]) or None."""
    lines = list(variant_lines(path, defines))
    for i, line in enumerate(lines):
        if line == f"def_grass_wildmons {gsc_map}":
            percent = int(re.match(r"db (\d+) percent", lines[i + 1]).group(1))
            mons = []
            for l in lines[i + 2:]:
                if l.startswith("end_grass_wildmons"):
                    break
                m = re.match(r"db (\d+), (\w+)", l)
                if m:
                    mons.append((int(m.group(1)), m.group(2)))
            assert len(mons) == 21, (path, gsc_map, len(mons))
            return percent, [mons[0:7], mons[7:14], mons[14:21]]
    return None


def fit(target, levels, rates):
    given = {s: 0 for s in target}
    count = {s: 0 for s in target}
    out = [None] * len(rates)
    order = sorted(range(len(rates)), key=lambda i: (-rates[i], i))
    for n, i in enumerate(order):
        uncovered = [s for s in target if count[s] == 0]
        pool = uncovered if len(uncovered) >= len(order) - n else list(target)
        s = max(pool, key=lambda x: (target[x] - given[x], target[x], x))
        lo, hi = levels[s]
        out[i] = {"min_level": lo, "max_level": hi, "species": "SPECIES_" + SPECIES_FIXES.get(s, s)}
        given[s] += rates[i]
        count[s] += 1
    return out


# Levels added to Crystal's wild levels so the Johto campaign follows FireRed's
# level curve (docs/adr/0004). Maps not listed keep Crystal's levels.
LEVEL_BONUS = {
    "MAP_ROUTE30": 1,
    "MAP_ROUTE31": 2,
    "MAP_VIOLET_CITY_SPROUT_TOWER_2F": 2,
    "MAP_VIOLET_CITY_SPROUT_TOWER_3F": 2,
}


def main():
    gsc_map, fr_map, label = sys.argv[1:4]
    sources = [("pokecrystal", {"_CRYSTAL"}), ("pokegold", {"_GOLD"}), ("pokegold", {"_SILVER"})]
    tables = []
    for repo, defines in sources:
        t = grass_table(os.path.join(ROOT, repo, "data/wild/johto_grass.asm"), defines, gsc_map)
        if t:
            tables.append(t)
    if not tables:
        sys.exit(f"no grass table for {gsc_map}")
    target, levels = {}, {}
    n = len(tables) * 3
    for percent, times in tables:
        for mons in times:
            for rate, (lvl, sp) in zip(GSC_GRASS_RATES, mons):
                target[sp] = target.get(sp, 0) + rate / n
                lo, hi = levels.get(sp, (lvl, lvl))
                levels[sp] = (min(lo, lvl), max(hi, lvl))
    bonus = LEVEL_BONUS.get(fr_map, 0)  # steeper level curve, see docs/adr/0004
    levels = {sp: (lo + bonus, hi + bonus) for sp, (lo, hi) in levels.items()}
    dropped = []
    while len(target) > len(FR_LAND_RATES):  # more species than slots: drop the rarest
        sp = min(target, key=lambda x: (target[x], x))
        dropped.append((sp, round(target.pop(sp), 2)))
    if dropped:
        print(f"{fr_map}: no slot for {dropped} (rarest species; check they appear on a nearby map)")
    percent = max(p for p, _ in tables)
    land = {"encounter_rate": round(percent * 2.1), "mons": fit(target, levels, FR_LAND_RATES)}

    path = os.path.join(ROOT, "pokefirered/src/data/wild_encounters.json")
    data = json.load(open(path))
    enc = data["wild_encounter_groups"][0]["encounters"]
    enc[:] = [e for e in enc if e["map"] != fr_map]
    for version in ("FireRed", "LeafGreen"):
        enc.append({"map": fr_map, "base_label": f"{label}_{version}", "land_mons": json.loads(json.dumps(land))})
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    shown = {s: round(t, 1) for s, t in sorted(target.items(), key=lambda kv: -kv[1])}
    print(f"{fr_map}: rate {land['encounter_rate']}, target % {shown}")
    print("  slots:", [(m["species"][8:], m["min_level"], m["max_level"]) for m in land["mons"]])


if __name__ == "__main__":
    main()
