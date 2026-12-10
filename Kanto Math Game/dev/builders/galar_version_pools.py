"""Galar's wild Pokemon by version (12-06, Jordan: "a Sword/Shield choice at the start of a new Galar game, like the other
regions" - src/world/galar_version.py).

Galar's pools were built from Pokemon Shield's file, with some of Sword's exclusives mixed in (the 12-03 plan: Shield with
Sword extras). This writes each side its own: every pool in assets/data/galar_area_data.json that holds a version exclusive
gets a _SWORD_ and a _SHIELD_ copy (GALAR_ROUTE_2_PERCENTAGES -> GALAR_ROUTE_2_SWORD_PERCENTAGES / _SHIELD_), in which each
of the other side's exclusives becomes its counterpart here - the pairs the two games swap slot for slot (Bulbapedia,
"Version-exclusive Pokemon": Deino for Larvitar, Seedot for Lotad, Galarian Farfetch'd for Galarian Ponyta...) - and every
Galar area that uses one gets "version_pools" {side: {pool: that side's pool}} (src/world/version_pools.py: its wild,
grass and fishing pools). The Wild Area's parts (WILD_AREA "wild_parts", Shield's tables) get a "wild_parts_sword" of
Sword's tables made the same way (dungeon._part_tables).

    python dev/builders/galar_version_pools.py        (run again after galar_wild.py or a pool change: it rewrites its own)
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
AREA = os.path.join(HERE, "..", "..", "assets", "data", "galar_area_data.json")

# Shield's exclusive -> Sword's (our ids; Galarian forms by FORM_MAP id, Blue-Striped Basculin 5010).
SHIELD_TO_SWORD = {2020: 2024, 2021: 865, 2031: 2034, 864: 2035, 246: 633, 247: 634, 248: 635, 270: 273, 271: 274,
                   272: 275, 302: 303, 337: 338, 453: 559, 454: 560, 5010: 550, 577: 574, 578: 575, 579: 576, 629: 627,
                   630: 628, 682: 684, 683: 685, 704: 782, 705: 783, 706: 784, 765: 766, 780: 776, 842: 841, 875: 874,
                   889: 888}
SWAP = {"SWORD": SHIELD_TO_SWORD, "SHIELD": {v: k for k, v in SHIELD_TO_SWORD.items()}}
# (a wild_parts slot names the species and the file's form: our id for a Galarian form or the blue Basculin)
FORM_OF = {2020: (77, 1), 2021: (78, 1), 2024: (83, 1), 2031: (222, 1), 2034: (554, 1), 2035: (555, 1), 5010: (550, 1)}
OURS = {v: k for k, v in FORM_OF.items()}
SIDES = ("SWORD", "SHIELD")


def side_pool(pool, side):
    """{species: weight} with the other side's exclusives turned into this side's (weights merged)."""
    out = {}
    for sp, w in pool.items():
        to = str(SWAP[side].get(int(sp), int(sp)))
        out[to] = out.get(to, 0) + w
    return out


def side_slots(slots, side):
    out = []
    for sp, form, ch, lo, hi in slots:
        ours = OURS.get((int(sp), int(form or 0)), int(sp))
        to = SWAP[side].get(ours, ours)
        nsp, nform = FORM_OF.get(to, (to, 0)) if to != ours else (sp, form)
        out.append([nsp, nform, ch, lo, hi])
    return out


def side_name(name, side):
    return re.sub(r"_PERCENTAGES$", "_%s_PERCENTAGES" % side, name)


def main():
    path = os.path.normpath(AREA)
    raw = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    # (its own lines from a run before: gone first)
    lines = [s for s in lines if not re.match(r'\s*"[A-Z0-9_]+_(SWORD|SHIELD)_PERCENTAGES": ', s)
             and not s.lstrip().startswith('"version_pools": ') and not s.lstrip().startswith('"wild_parts_sword": ')]
    end = max(n for n, s in enumerate(lines) if s.strip() == "}")
    lines[end - 1] = lines[end - 1].rstrip().rstrip(",")   # (the file's last entry: no comma after it)
    data = json.loads(nl.join(lines))
    excl = set(SHIELD_TO_SWORD) | set(SHIELD_TO_SWORD.values())
    split = [k for k, v in data.items() if k.endswith("_PERCENTAGES") and isinstance(v, dict)
             and any(int(sp) in excl for sp in v if str(sp).isdigit())]
    d = lambda v: json.dumps(v, ensure_ascii=False)   # noqa: E731
    for k in split:
        i = next(n for n, s in enumerate(lines) if s.startswith('  "%s": ' % k))
        last = not lines[i].rstrip().endswith(",")
        lines[i] = lines[i].rstrip(",") + ","
        new = ['  "%s": %s,' % (side_name(k, s), d(side_pool(data[k], s))) for s in SIDES]
        if last:
            new[-1] = new[-1][:-1]
        lines[i + 1:i + 1] = new
    # Each Galar area: its pools (wild, grass, by time of day, its own rods', the region's rods') that have sides.
    prog = data["STORY_PROGRESSION"]
    n_areas = 0
    for key, area in prog.items():
        if not isinstance(area, dict) or str(area.get("region") or "").upper() != "GALAR":
            continue
        used = [area.get(f) for f in ("wild_pool_percentages", "grass_pool_percentages", "day_pool_percentages",
                                       "night_pool_percentages", "morning_pool_percentages")]
        used += ["%s_%s_PERCENTAGES" % (key, r) for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD")]
        used += ["GALAR_%s_POOL_PERCENTAGES" % r for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD")]
        mine = [u for u in dict.fromkeys(used) if u in split]
        if not mine:
            continue
        vp = {s: {u: side_name(u, s) for u in mine} for s in SIDES}
        a = next(n for n, s in enumerate(lines) if s.startswith('    "%s": {' % key))
        if lines[a].rstrip().endswith("{"):
            lines[a + 1:a + 1] = ['      "version_pools": %s,' % d(vp)]
        else:   # (an area written on one line)
            lines[a] = lines[a].replace('"%s": {' % key, '"%s": {"version_pools": %s, ' % (key, d(vp)), 1)
        n_areas += 1
    # The Wild Area's parts: Sword's tables (Shield's are "wild_parts").
    parts = prog["WILD_AREA"].get("wild_parts") or {}
    sw = {c: {w: {kind: side_slots(sl, "SWORD") for kind, sl in t.items()} for w, t in own.items()}
          for c, own in (parts.get("tables") or {}).items()}
    a = next(n for n, s in enumerate(lines) if s.strip() == '"WILD_AREA": {' and s.startswith("    \""))
    lines[a + 1:a + 1] = ['      "wild_parts_sword": {"tables": %s},' % d(sw)]
    out = nl.join(lines)
    json.loads(out)
    open(path, "w", encoding="utf-8", newline="").write(out)
    print("%d pools split by version, %d areas with version_pools, Wild Area: %d parts' Sword tables"
          % (len(split), n_areas, len(sw)))


if __name__ == "__main__":
    main()
