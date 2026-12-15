"""Galar's Wild Area wild Pokemon, part by part and weather by weather, from Pokemon Shield's own tables (12-06, batch 2).

galar_geo.json's WILD_AREA_SOUTH (kanto_handoff/galar_rom_tools/galar_import.py + swcontent.py) carries "zone_rows" (one
character a tile: the index of its part in "zones", "-" none) and "wild" per part: "hidden" = the tall grass's random
encounters and fishing, a table per weather ("Normal", "Overcast", "Raining", "Thunderstorm", "Intense Sun", "Snowing",
"Snowstorm", "Sandstorm", "Heavy Fog", "Fishing"). This writes into assets/data/galar_area_data.json's WILD_AREA:
    "wild_parts": {"rows": zone_rows, "names": {char: part name},
                   "tables": {char: {weather: {"grass": [[species, form, chance, lo, hi], ...], "fish": [...]}}}}
(dungeon._part_tables: the tile you stand on picks the part, today's weather its table - weather_fx.today RAIN / SUN /
SAND / SNOW; NONE = Shield's Normal), and GALAR_WILD_AREA_PERCENTAGES: every part's Normal grass together (the Pokedex's
area list, and the map's "anything wild here" test). The roaming Pokemon you see in the grass ("walking") come later.

    python dev/builders/galar_wild.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
AREA = os.path.join(GAME, "assets", "data", "galar_area_data.json")
WEATHER = {"NONE": "Normal", "RAIN": "Raining", "SUN": "Intense Sun", "SAND": "Sandstorm", "SNOW": "Snowing"}
FORMS = {("Shellos", 1): 422, ("Basculin", 1): 5010}   # (East Sea Shellos is our plain id; Blue-Striped Basculin 5010)
ODD = {"mr. mime": 122, "mime jr.": 439, "farfetch'd": 83, "sirfetch'd": 865, "type: null": 772, "flabebe": 669}


def _ids():
    names = json.load(open(os.path.join(GAME, "assets", "data", "pokemon_names.json"), encoding="utf-8"))
    out = {v.replace("-", " ").lower(): int(k) for k, v in names.items()}
    for k, v in names.items():   # (a form-named entry by its species alone: wishiwashi-solo, basculin-red-striped)
        out.setdefault(v.split("-")[0].lower(), int(k))
    return out


def our_id(name, form, ids):
    if (name, form) in FORMS:
        return FORMS[(name, form)]
    n = name.lower().replace("’", "'").replace("é", "e")
    if n in ODD:
        return ODD[n]
    return ids.get(n) or ids[n.replace(" ", "-")]


def sword_file():
    """Pokemon Sword's own tables (galar_rom_tools/swsword.py, G6 12-14): {"hidden": {zone: ...}, "species": ...}."""
    return json.load(open(os.path.join(HERE, "town_maps", "galar_sword_wild.json"), encoding="utf-8"))


def build(sword=False):
    """Shield's parts (galar_geo.json's tables), or with sword=True Sword's own from the same file (galar_sword_wild.json)."""
    geo = json.load(open(os.path.join(HERE, "town_maps", "galar_geo.json"), encoding="utf-8"))["WILD_AREA_SOUTH"]
    sw = sword_file()["hidden"] if sword else None
    ids = _ids()
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    names = {p["label"]: p["name"].replace("�", "'").replace("’", "'") for p in geo["places"]}
    tables, part_names, pct = {}, {}, {}
    for i, z in enumerate(geo["zones"]):
        c = chars[i]
        part_names[c] = names.get(z, z)
        hid = (sw.get(z) or {}) if sword else ((geo["wild"].get(z) or {}).get("hidden") or {})
        if not hid:
            continue

        def slots(t):
            lo, hi = t["lv"]
            return [[our_id(n, f, ids), int(f or 0), int(ch), int(lo), int(hi)] for ch, n, f in t["slots"]]
        fish = slots(hid["Fishing"]) if hid.get("Fishing") else []
        own = {}
        for ours, theirs in WEATHER.items():
            t = hid.get(theirs) or hid.get("Normal")
            if t:
                own[ours] = {"grass": slots(t)}
                if fish:
                    own[ours]["fish"] = fish
        tables[c] = own
        for sp, _f, ch, _lo, _hi in own.get("NONE", {}).get("grass", []):
            pct[str(sp)] = pct.get(str(sp), 0) + ch
    tot = sum(pct.values()) or 1
    pct = {k: max(1, round(v * 100 / tot)) for k, v in sorted(pct.items(), key=lambda kv: -kv[1])}
    return {"rows": geo["zone_rows"], "names": part_names, "tables": tables}, pct


def main():
    """Written into the file's own layout (hand-kept): WILD_AREA's "wild_parts" block after its "weather" line (a row a
    line, a part's tables a line), and the GALAR_WILD_AREA_PERCENTAGES line; run again, it replaces its own block."""
    parts, pct = build()
    raw = open(AREA, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"   # (the file's own line endings, kept: git may check it out either way)
    lines = raw.replace("\r\n", "\n").split("\n")
    a = next(i for i, s in enumerate(lines) if s.strip() == '"WILD_AREA": {')
    if any('"wild_parts": {' in s for s in lines[a:a + 60]):
        b = next(i for i in range(a, len(lines)) if '"wild_parts": {' in lines[i])
        e = next(i for i in range(b, len(lines)) if lines[i] == "      ]},")
        del lines[b:e + 1]
    w = next(i for i in range(a, len(lines)) if lines[i].strip().startswith('"weather":'))
    d = lambda v: json.dumps(v, ensure_ascii=False)   # noqa: E731
    block = ['      "wild_parts": {"names": %s,' % d(parts["names"]), '       "tables": {']
    keys = list(parts["tables"])
    block += ['        %s: %s%s' % (d(k), d(parts["tables"][k]), "," if i < len(keys) - 1 else "") for i, k in enumerate(keys)]
    block += ['       },', '       "rows": [']
    block += ['        %s%s' % (d(r), "," if i < len(parts["rows"]) - 1 else "") for i, r in enumerate(parts["rows"])]
    block += ['      ]},']
    lines[w + 1:w + 1] = block
    p = next(i for i, s in enumerate(lines) if s.strip().startswith('"GALAR_WILD_AREA_PERCENTAGES":'))
    lines[p] = '  "GALAR_WILD_AREA_PERCENTAGES": %s%s' % (d(pct), "," if lines[p].rstrip().endswith(",") else "")
    out = "\n".join(lines)
    json.loads(out)
    open(AREA, "w", encoding="utf-8", newline="").write(out.replace("\n", nl))
    print("WILD_AREA: %d parts with tables, %d species in the grass" % (len(parts["tables"]), len(pct)))


if __name__ == "__main__":
    main()
