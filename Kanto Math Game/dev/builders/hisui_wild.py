"""Hisui's wild Pokemon from Legends: Arceus's own spawners (12-01, the pilot; ROADMAP_HISUI).

Reads kanto_handoff/hisui_rom_tools/content/areas/<area>.json (placontent.py: the area's wild tables and its spawners -
position, radius, counts, the tables each draws from, water / sky / outbreak flags) and, for each walked place, takes
the spawners standing inside its crop (hisui_geo.json origin / w / h, 2 m tiles = 2 game units). Land spawners only
(water and sky ones wait for the rides; mass outbreaks and alphas - a spawner with a ParentLink - are their own batch).
Each table's slots add their BaseProbability x the spawner's mean count. Form 1 = the Hisuian form (our id from
species_data.json's form_of). Writes into assets/hisui_area_data.json:
    <KEY>_PERCENTAGES   {species id: percent}
and assets/area_levels.json <KEY>: the tables' middle level (PLA's own levels, canon_levels rule).

    python dev/builders/hisui_wild.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
CONTENT = None
for _up in range(8):
    _d = os.path.join(GAME, *([".."] * _up), "kanto_handoff", "hisui_rom_tools", "content", "areas")
    if os.path.isdir(_d):
        CONTENT = os.path.normpath(_d)
        break
GEO = json.load(open(os.path.join(HERE, "town_maps", "hisui_geo.json"), encoding="utf-8"))
# walked key -> its geo key (the walked key differs where an older region already uses the name)
PLACES = {"ASPIRATION_HILL": "ASPIRATION_HILL", "HORSESHOE_PLAINS": "HORSESHOE_PLAINS"}


def _forms():
    sd = json.load(open(os.path.join(GAME, "assets", "species_data.json"), encoding="utf-8"))
    names = json.load(open(os.path.join(GAME, "assets", "pokemon_area_data.json"), encoding="utf-8")).get("FORM_MAP", {})
    out = {}
    for k, v in names.items():
        if str(v.get("form", "")).lower() == "hisuian" and int(v["id"]) not in FORM_IDS_BY_NUMBER:
            out[int(v["id"])] = int(k)
    return out


# (species, the file's form number) -> our id, where form 1 isn't the Hisuian one: Basculin's 1 is Blue-Striped (Unova's
#  5010), 2 White-Striped (FORM_MAP 2059, Jordan 12-02 - it evolves into Basculegion)
FORM_IDS_BY_NUMBER = {550: {1: 5010, 2: 2059}}


def our_id(sp, form, hisuian=None):
    """Our id for the file's species + form number (form 1 = the Hisuian form, bar FORM_IDS_BY_NUMBER's)."""
    sp, form = int(sp), int(form or 0)
    if sp in FORM_IDS_BY_NUMBER:
        return FORM_IDS_BY_NUMBER[sp].get(form, sp)
    return (hisuian if hisuian is not None else _forms()).get(sp, sp) if form == 1 else sp


OUTSIDE = {"SEASIDE_HOLLOW": "CASTAWAY_SHORE",
           # (Snowpoint Temple's floors: no spawners of their own in our dumps - the Glacier Terrace beside it, batch 5)
           "SNOWPOINT_TEMPLE_1F": "GLACIER_TERRACE", "SNOWPOINT_TEMPLE_2F": "GLACIER_TERRACE",
           "SNOWPOINT_TEMPLE_TOP": "GLACIER_TERRACE"}   # (a hollow with no spawners of its own in the file: the shore's Pokemon)


LEGENDS = {480, 481, 482, 483, 484, 485, 486, 487, 488, 489, 490, 491, 492, 493, 641, 642, 645, 905}


def pool(key, geo_key, water=False):
    """The map's wild Pokemon from the file's spawners on its crop (land ones; water ones only for a map that is all
    sea - Lunker's Lair - met on Basculegion)."""
    geo_key = OUTSIDE.get(geo_key, geo_key)
    g = GEO[geo_key]
    data = json.load(open(os.path.join(CONTENT, g["area"] + ".json"), encoding="utf-8"))
    tables = {t["TableID"]: t for t in data["wild_tables"]["Table"]}
    if not tables and "_s" in g["area"]:   # (a sub-area's spawners draw on its parent's tables: Wayward Cave, batch 4)
        tables = {t["TableID"]: t for t in json.load(open(os.path.join(CONTENT, g["area"].split("_s")[0] + ".json"),
                                                          encoding="utf-8"))["wild_tables"]["Table"]}
    (ox, oz), w, h = g["origin"], g["w"], g["h"]
    hisuian = _forms()
    weights, levels = {}, []
    for s in data["spawners"]["Table"]:
        if (s.get("IsWater") and not water) or (water == "only" and not s.get("IsWater")) or s.get("IsSky")                 or s.get("IsMassOutbreak") or int(s.get("ParentLink") or 0):
            continue
        c = s["Field_02"][0]["Coordinates"]
        tx, tz = c["X"] / 2.0 - ox, c["Z"] / 2.0 - oz
        if not (0 <= tx < w and 0 <= tz < h):
            continue
        count = (int(s.get("MinSpawnCount", 1)) + int(s.get("MaxSpawnCount", 1))) / 2.0
        for ref in s.get("Field_20") or []:
            t = tables.get(ref.get("EncounterTableID"))
            if not t:
                continue
            levels += [int(t["MinLevel"]), int(t["MaxLevel"])]
            for slot in t["Table"]:
                sp = int(slot["Species"])
                sid = our_id(sp, slot.get("Form"), hisuian)
                weights[sid] = weights.get(sid, 0) + float(slot["BaseProbability"]) * count
    if not weights and not water:
        return pool(key, geo_key, water=True)
    for _l in LEGENDS:   # (a legend or mythical: met as its boss / request, never in the wild table - 12-02)
        weights.pop(_l, None)
    if not weights and water == "only":
        return {}, 5
    total = sum(weights.values()) or 1
    pct = {str(k): max(1, round(100 * v / total)) for k, v in sorted(weights.items(), key=lambda kv: -kv[1])}
    lvl = round(sum(levels) / len(levels)) if levels else 5
    return pct, lvl


def dump_area_data(data, p):
    """hisui_area_data.json as it's kept: indent 1, the Journal lane's JOURNAL_MISSIONS one mission a line at the end (its
    own layout - rewritten the same way so a rebuild doesn't reflow it; 12-02)."""
    rest = {k: v for k, v in data.items() if k != "JOURNAL_MISSIONS"}
    s = json.dumps(rest, ensure_ascii=False, indent=1)
    jm = data.get("JOURNAL_MISSIONS")
    if jm is not None:
        nl = chr(10)
        s = s[:-2] + "," + nl + '  "JOURNAL_MISSIONS": [' + nl + ("," + nl).join("    " + json.dumps(m, ensure_ascii=False)
                                                                              for m in jm) + nl + "  ]" + nl + "}"
    open(p, "w", encoding="utf-8").write(s + chr(10))


WATER_SKIP = {480, 481, 482, 483, 484, 485, 486, 487, 488, 489, 490, 491, 492, 493, 641, 642, 645, 905}


def main():
    p = os.path.join(GAME, "assets", "hisui_area_data.json")
    data = json.load(open(p, encoding="utf-8"))
    lp = os.path.join(GAME, "assets", "area_levels.json")
    lv = json.load(open(lp, encoding="utf-8"))
    empty = []
    for key, gk in PLACES.items():
        pct, lvl = pool(key, gk)
        data[key + "_PERCENTAGES"] = pct
        lv[key] = lvl
        if not pct:
            empty.append((key, gk))
        print(key, "Lv", lvl, pct)
        # (hisui-2, 12-02: the water spawners - Magikarp, Basculin, Finneon... - met while riding Basculegion on the water:
        #  the dungeon's "surf_pool_percentages" on sea tiles)
        wpct, _wl = pool(key, gk, water="only")
        wpct = {k: v for k, v in wpct.items() if int(k) not in WATER_SKIP}   # (a legend's spawner is its boss, not a wild slot)
        if wpct and key in data.get("STORY_PROGRESSION", {}):
            data[key + "_SURF_PERCENTAGES"] = wpct
            data["STORY_PROGRESSION"][key]["surf_pool_percentages"] = key + "_SURF_PERCENTAGES"
        else:
            data.pop(key + "_SURF_PERCENTAGES", None)
    for key, gk in empty:   # (no wild Pokemon of its own: its area's middle level - a cave, a temple floor; 12-02)
        area = GEO[gk]["area"].split("_s")[0]
        same = sorted(lv[k] for k, g2 in PLACES.items() if GEO[g2]["area"].split("_s")[0] == area and data.get(k + "_PERCENTAGES"))
        if same:
            lv[key] = same[len(same) // 2]
    dump_area_data(data, p)
    json.dump(lv, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
