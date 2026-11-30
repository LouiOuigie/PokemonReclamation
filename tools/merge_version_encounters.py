#!/usr/bin/env python3
"""Merge FireRed and LeafGreen wild encounter tables into one.

Reads the pristine table from git (pret's commit the hack is based on) and
writes src/data/wild_encounters.json with every _FireRed and _LeafGreen
table replaced by the same merged table, so the species of both versions
appear whichever version is built.

Slot rates are fixed by the engine, so each table is refitted: a species'
target rate is the average of its rates in the two versions, every species
gets at least one slot, and the remaining slots go to whichever species is
furthest below its target. Fishing is refitted per rod. Where a table has
more species than slots, the rarest are dropped and reported.
"""
import json, subprocess, sys, os

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pokefirered")
PATH = "src/data/wild_encounters.json"
BASE_COMMIT = "ce6406d8c"  # pret/pokefirered commit the hack branched from
KINDS = ["land_mons", "water_mons", "rock_smash_mons", "fishing_mons"]
FISHING_GROUPS = [range(0, 2), range(2, 5), range(5, 10)]  # old, good, super rod


def merge_slots(a, b, rates, idxs, out, protected):
    """Refit one group of slots. Returns the species that could not be placed."""
    if all(a[i] == b[i] for i in idxs):
        for i in idxs:
            out[i] = a[i]
        return set()
    total = sum(rates[i] for i in idxs)
    target, levels = {}, {}
    for table in (a, b):
        for i in idxs:
            sp = table[i]["species"]
            target[sp] = target.get(sp, 0) + rates[i] / 2
            levels.setdefault(sp, []).append((rates[i], table[i]["min_level"], table[i]["max_level"]))
    dropped = set()
    while len(target) > len(idxs):  # more species than slots: drop the rarest
        sp = min(target, key=lambda s: (s in protected, target[s], s))
        dropped.add(sp); del target[sp]
    given = {sp: 0 for sp in target}
    count = {sp: 0 for sp in target}
    order = sorted(idxs, key=lambda i: (-rates[i], i))
    for n, i in enumerate(order):
        uncovered = [sp for sp in target if count[sp] == 0]
        pool = uncovered if len(uncovered) >= len(order) - n else list(target)
        sp = max(pool, key=lambda s: (target[s] - given[s], target[s], s))
        opts = sorted(set(levels[sp]), key=lambda t: (-t[0], t[1], t[2]))
        _, lo, hi = opts[count[sp] % len(opts)]
        out[i] = {"min_level": lo, "max_level": hi, "species": sp}
        given[sp] += rates[i]; count[sp] += 1
    return dropped


def merge_table(a, b, rates, kind, protected):
    if a is None or b is None:
        return a or b, set()
    ma, mb = a["mons"], b["mons"]
    out = [None] * len(ma)
    groups = FISHING_GROUPS if kind == "fishing_mons" else [range(len(ma))]
    missing = set()
    for g in groups:
        missing |= merge_slots(ma, mb, rates, list(g), out, protected)
    return {"encounter_rate": max(a["encounter_rate"], b["encounter_rate"]), "mons": out}, missing


def species_of(encounters):
    return {m["species"] for e in encounters for k in KINDS if k in e for m in e[k]["mons"]}


def merge_all(raw, protected, report):
    data = json.loads(raw)
    group = data["wild_encounter_groups"][0]
    rates = {f["type"]: f["encounter_rates"] for f in group["fields"]}
    by = {e["base_label"]: e for e in group["encounters"]}
    problems = 0
    for label, fr in by.items():
        if not label.endswith("_FireRed"):
            continue
        lg = by[label[:-len("_FireRed")] + "_LeafGreen"]
        for kind in KINDS:
            if kind not in fr and kind not in lg:
                continue
            merged, missing = merge_table(fr.get(kind), lg.get(kind), rates[kind], kind, protected)
            if missing:
                problems += 1
                if report:
                    print(f"dropped from {label[:-8]} {kind}: {sorted(missing)}", file=sys.stderr)
            fr[kind] = merged
            lg[kind] = json.loads(json.dumps(merged))
    return data, problems


def main():
    raw = subprocess.check_output(["git", "-C", REPO, "show", BASE_COMMIT + ":" + PATH])
    before = species_of(json.loads(raw)["wild_encounter_groups"][0]["encounters"])
    protected = set()
    while True:  # species that would vanish from the game are protected from dropping
        data, _ = merge_all(raw, protected, False)
        lost = before - species_of(data["wild_encounter_groups"][0]["encounters"])
        if not lost:
            break
        protected |= lost
    data, problems = merge_all(raw, protected, "-v" in sys.argv)
    # Keep entries added since (the Johto maps), which the base commit lacks.
    merged = data["wild_encounter_groups"][0]["encounters"]
    known = {e["base_label"] for e in merged}
    current = json.load(open(os.path.join(REPO, PATH)))["wild_encounter_groups"][0]["encounters"]
    merged.extend(e for e in current if e["base_label"] not in known)
    with open(os.path.join(REPO, PATH), "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"merged; {problems} table(s) dropped a species that is still found elsewhere; protected: {sorted(protected)}")


if __name__ == "__main__":
    main()
