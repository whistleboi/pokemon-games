"""Alola's wild Pokemon from the games' own tables (11-30, the pilot; ROADMAP_ALOLA checklist step 4 "Wild").

Reads the four files' exported tables (kanto_handoff/alola_rom_tools/content/<um|us|moon|sun>.json, smcontent.py
"json": every field set's EA pack, day and night tables of 10 slots with their rates) and writes each walked place's
pools into assets/data/alola_area_data.json, one line per pool (the file's own layout is kept):
    <KEY>_DAY_PERCENTAGES / <KEY>_NIGHT_PERCENTAGES   (routes: the area's day_ / night_pool_percentages)
    <KEY>_PERCENTAGES                                 (day + night together: a route's wild_pool_percentages, or a
                                                       town's grass_pool_percentages - towns have no day / night)
Each place names its field set and EA parts (PLACES). Ultra Sun and Ultra Moon are added slot by slot (rate x version), so both
sides' species are in one table - the engine has no per-version wild tables yet (Jordan 11-30
chose per side, questions/ALOLA.md 1: main card clean-main-alola-version-wild). Form 1 is the Alolan form (our id from
species_data.json's form_of).

    python dev/builders/alola_wild.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
CONTENT = None
for _up in range(8):
    _d = os.path.join(GAME, *([".."] * _up), "kanto_handoff", "alola_rom_tools", "content")
    if os.path.isdir(_d):
        CONTENT = os.path.normpath(_d)
        break
VERSIONS = ("um", "us")   # (Sun / Moon number their EA parts differently: their places are added as their batches need them)
# key -> (field set, [EA parts]); parts read off the file and Bulbapedia's USUM walkthrough part 2 (11-30)
PLACES = {
    "ALOLA_ROUTE_1": (0, [1]),          # (the fields nearest Iki Town and the western path: Caterpie, Yungoos / Alolan Rattata, Buneary)
    "HAUOLI_OUTSKIRTS": (0, [0, 13]),   # (the fields east of your house and the one overlooking the bay)
    # batch 2 (alola-ahead, 11-30): the grass / cave tables (kind 0 grass, 1 flowers, 2 cave; 4 surf and 6 fishing left out)
    "ALOLA_ROUTE_2": (5, [0, 3, 4, 5, 7]),   # (south fields: Spinda, Ekans, Furfrou...; north: Mankey, Cutiefly, Spearow)
    "ALOLA_ROUTE_3": (4, [0, 9, 13]),        # (Cutiefly, Spearow, Mankey, Hawlucha)
    "KALAE_BAY": (4, [1]),                   # (the shore: Yungoos, Wingull, Slowpoke, Bagon)
    "HAUOLI_CEMETERY": (22, [0, 1]),         # (Gastly, Misdreavus, Zubat)
    "MELEMELE_MEADOW": (23, [0]),            # (the flowers: Cutiefly, Petilil / Cottonee, Flabebe, Oricorio)
    "SEAWARD_CAVE": (24, [0]),               # (Psyduck, Delibird, Smoochum, Zubat)
    "VERDANT_CAVERN": (27, [0]),             # (Zubat, Alolan Diglett, Noibat)
    # batch 3 (alola-ahead, 11-30)
    "TEN_CARAT_HILL": (20, [0]),             # (Carbink, Mawile, Psyduck, Roggenrola, Zubat)
    "FARTHEST_HOLLOW": (21, [0]),            # (Machop, Spinda, Rockruff, Roggenrola, Carbink)
    "SANDY_CAVE": (26, [0]),                 # (Psyduck, Zubat)
    # batch 4 (11-30, main): the grass tables (Brooklet's surf / fishing and the den's left out with the others')
    "ALOLA_ROUTE_4": (66, [0]),          # (Eevee, Igglybuff, Lillipup, Pikipek, Yungoos, Gumshoos, Mudbray; 6 the Berry pile)
    "PANIOLA_RANCH": (121, [0]),         # (Tauros, Mareep, Miltank, Lillipup, Mudbray)
    "ALOLA_ROUTE_5": (68, [4]),          # (the south fields: the Caterpie line, Lillipup, Pikipek, Gumshoos, Fomantis)
    "BROOKLET_HILL": (85, [0]),          # (Paras, Psyduck, Poliwag, Wingull, Dewpider / Surskit)
    # batch 5 (11-30, alola-ahead)
    "ALOLA_ROUTE_6": (69, [0, 1, 2]),    # (Eevee, Igglybuff, Mudbray, Pikipek, Yungoos, Grubbin, Oricorio...)
    "ALOLA_ROUTE_7": (70, [7, 8]),       # (the beach's dirt clouds: Alolan Diglett - the sea's wait for the Lapras Paddle)
    "ALOLA_WELA_VOLCANO": (83, [0, 1, 2, 3, 4]),   # (Wela Volcano Park: Cubone, Kangaskhan, Magby, Fletchling, Salandit)
    # batch 6 (11-30, main): grass / cave / sand (Route 9 and Heahea Beach: only the sea and fishing - left out)
    "DIGLETTS_TUNNEL": (82, [1]),        # (Zubat, Alolan Diglett, Larvitar)
    "MEMORIAL_HILL": (81, [0]),          # (Zubat, Gastly, Phantump)
    "AKALA_OUTSKIRTS": (81, [2]),        # (Natu / Xatu, Wingull, Nosepass, Gumshoos, Stufful)
    "HANO_BEACH": (73, [0]),             # (Staryu, Sandygast: the sand)
    "DIVIDING_PEAK_TUNNEL": (77, [0, 1, 2]),        # (Kecleon's shadows, Wimpod)
    "ALOLA_ROUTE_8": (71, [7, 8, 9, 10, 11]),       # (the fields: Fletchling, Alolan Rattata, Yungoos, Salandit, Stufful)
    "ALOLA_LUSH_JUNGLE": (87, [0, 1]),              # (Metapod, Paras, Pinsir, Hoothoot, Bonsly, Trumbeak, Fomantis, Morelull...)
    "ALOLA_MT_LANAKILA": (163, [0, 1]),             # (batch 13: the Upper Reaches' fields - the area's own pool)
    "HAINA_DESERT": (145, list(range(10))),         # (batch 14a: the sandstorm's sand - Krokorok, Alolan Dugtrio, Trapinch, Gabite)
    "RESOLUTION_CAVE": (245, [0]),                  # (batch 14b: Golbat, Alolan Dugtrio, Noivern, Druddigon)
    # batch 14e (12-01, alola-ahead): Poni's post-game north (the fields; the Gauntlet's / Meadow's fishing left out)
    "PONI_GROVE": (226, [0, 1, 2, 3, 4, 5]),        # (Buneary, Trumbeak, Heracross, Pinsir...)
    "PONI_PLAINS": (227, list(range(23))),          # (Gumshoos, Pelipper, Primeape, Emolga, Fearow, Mandibuzz, Pyroar...)
    "PONI_COAST": (228, [0]),                       # (the sand: Alolan Dugtrio)
    "PONI_GAUNTLET": (229, [0, 4, 5, 6]),           # (Lickitung, Pelipper, Inkay...)
    "PONI_MEADOW": (231, [0, 3, 4, 5]),             # (Ribombee, Petilil, Floette...)
    # batch 8a (11-30, main): Malie City's Outer Cape grass (a town: its grass pool), Route 10, the garden, Hokulani
    "MALIE_CITY": (135, [0]),            # (Magnemite, Alolan Grimer, Trubbish, Minccino)
    "ALOLA_ROUTE_10": (136, [0]),        # (Spearow, Ledyba line, Skarmory, Pancham, Gumshoos)
    "MALIE_GARDEN": (148, [0]),          # (Alolan Meowth, Psyduck, Horsea, Ledian, Petilil, Araquanid)
    "MOUNT_HOKULANI": (149, [1]),        # (Spearow, Ditto, Skarmory, Elekid, Beldum, Elgyem, Minior)
    # batch 8b (11-30, main): Routes 13 / 14 and Ula'ula Beach have only the sea, fishing and a Berry pile - left out
    "ALOLA_ROUTE_11": (142, [0]),        # (Paras line, Ledian, Pancham, Trumbeak, Bounsweet)
    "ALOLA_ROUTE_12": (137, [0]),        # (Alolan Graveler, Manectric, Torkoal, Mudbray)
    "TAPU_VILLAGE": (139, [0]),          # (Alolan Sandshrew, Pelipper, Absol, Snorunt, Gumshoos: the village's grass)
    "ALOLA_ROUTE_15": (140, [0, 5]),     # (Pelipper, Gumshoos: the grass by the Aether House and the islands' - batch 9)
    "BLUSH_MOUNTAIN": (150, [0]),        # (Alolan Graveler, Elekid, Torkoal, Dedenne, Charjabug, Mudbray, Togedemaru)
    # batch 9 (11-30, main): Ula'ula's north
    "ALOLA_ROUTE_16": (140, [6, 7]),     # (Gumshoos, Scraggy, Pelipper, Alolan Grimer...)
    "ALOLA_ROUTE_17": (141, [0, 2, 3, 4, 5, 6, 7, 8]),  # (Fearow, Scraggy, Gumshoos, Alolan Raticate... the grass by Po Town)
    "ULAULA_MEADOW": (147, [0, 1, 2, 3]),  # (Ribombee, Petilil, Floette, Cottonee...)
    # batch 11a (12-01, main): Poni's west (Breaker Coast: only the sea and fishing - left out)
    "PONI_WILDS": (224, [0, 4, 5, 6, 7, 8, 9, 10]),   # (Granbull, Pelipper, Gastrodon, Furfrou, Inkay)
    "ANCIENT_PONI_PATH": (225, [8, 9, 10]),          # (the same grass as the wilds)
    "EXEGGUTOR_ISLAND": (248, [0, 1]),               # (Exeggcute, Alolan Exeggutor, Pinsir, Pelipper, Tropius, Gastrodon)
    "VAST_PONI_CANYON": (232, [0, 1, 2, 3]),         # (batch 11b: Machoke, Skarmory, Boldore, Mienfoo, Carbink, Lycanroc, Jangmo-o)
}


ORICORIO_STYLES = {1: 7041, 2: 7042, 3: 7043}   # (the file's Oricorio forms: 1 Pom-Pom, 2 Pa'u, 3 Sensu - Alola batch 17)
LYCANROC_FORMS = {1: 7044, 2: 7007}   # (the file's Lycanroc forms: 1 Midnight, 2 Dusk - Alola batch 19)


def _form_pid(alolan, slot):
    """Our id for a table slot: Oricorio's style by its form; else form 1 is the Alolan form."""
    if slot["species"] == 741 and slot["form"] in ORICORIO_STYLES:
        return ORICORIO_STYLES[slot["form"]]
    if slot["species"] == 745 and slot["form"] in LYCANROC_FORMS:
        return LYCANROC_FORMS[slot["form"]]
    return alolan.get(slot["species"], slot["species"]) if slot["form"] == 1 else slot["species"]


def _ids():
    sd = json.load(open(os.path.join(GAME, "assets", "data", "species_data.json"), encoding="utf-8"))
    out = {}
    for k, v in sorted(sd.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0, reverse=True):
        if k.isdigit() and int(k) >= 2000 and isinstance(v, dict) and v.get("form_of"):
            out[int(v["form_of"])] = int(k)   # (the lowest id of a species' forms wins: 2001 Alolan Rattata, not a later form)
    return out


# The sides (main card clean-main-alola-version-wild, 11-30; Jordan: per side, questions/ALOLA.md 1): each place's table on
# the Sun side from Ultra Sun alone, on the Moon side from Ultra Moon alone (<KEY>_SUN_..., <KEY>_MOON_...); the shared
# table (both) stays for a save with no side yet. Each area naming these pools gets "version_pools" {side: {shared name:
# the side's name}} (src/world/version_pools.py swaps them where pools are looked up).
SIDES = {"SUN": ("us",), "MOON": ("um",)}


def _table(fset, parts, versions, alolan):
    acc = {"day": {}, "night": {}}
    for ver in versions:
        path = os.path.join(CONTENT, ver + ".json")
        if not os.path.exists(path):
            continue
        wild = json.load(open(path, encoding="utf-8"))["wild"].get(str(fset)) or []
        for item in wild:
            if item["part"] not in parts:
                continue
            for half in ("day", "night"):
                t = item.get(half) or {}
                for slot, rate in zip((t.get("rows") or {}).get("normal") or [], t.get("rates") or []):
                    if not slot or not rate:
                        continue
                    pid = _form_pid(alolan, slot)
                    acc[half][pid] = acc[half].get(pid, 0) + rate
    res = {}
    for half in ("day", "night"):
        tot = sum(acc[half].values()) or 1
        res[half] = {str(k): max(1, round(100 * v / tot)) for k, v in sorted(acc[half].items(), key=lambda kv: -kv[1])}
    both = {}
    for half in ("day", "night"):
        for k, v in res[half].items():
            both[k] = both.get(k, 0) + v
    tot = sum(both.values()) or 1
    res["all"] = {k: max(1, round(100 * v / tot)) for k, v in sorted(both.items(), key=lambda kv: -kv[1])}
    return res


def pools():
    """{name stem: table} - each place's shared table, and <KEY>_SUN / <KEY>_MOON its sides'."""
    alolan = _ids()
    out = {}
    for key, (fset, parts) in PLACES.items():
        out[key] = _table(fset, parts, VERSIONS, alolan)
        for side, vers in SIDES.items():
            out[key + "_" + side] = _table(fset, parts, vers, alolan)
    return out


def version_map(key):
    """{side: {shared pool name: the side's}} for place key."""
    return {side: {key + suf: key + "_" + side + suf for suf in ("_DAY_PERCENTAGES", "_NIGHT_PERCENTAGES", "_PERCENTAGES")}
            for side in SIDES}


def write_versions():
    """Each area of STORY_PROGRESSION whose pools are a place's here: its "version_pools" line (after its "region" line)."""
    path = os.path.join(GAME, "assets", "data", "alola_area_data.json")
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    data = json.loads(s)["STORY_PROGRESSION"]
    keys = ("wild_pool_percentages", "day_pool_percentages", "night_pool_percentages")
    for area, a in data.items():
        if not isinstance(a, dict):
            continue
        used = {a.get(k) for k in keys} - {None}
        place = next((k for k in PLACES if any(n in (k + "_PERCENTAGES", k + "_DAY_PERCENTAGES", k + "_NIGHT_PERCENTAGES")
                                                  for n in used)), None)
        if not place:
            continue
        m = re.search(r'\n    "%s": \{' % re.escape(area), s)
        nxt = re.compile(r'\n    "[A-Z0-9_]+": \{').search(s, m.end())
        end = nxt.start() if nxt else len(s)
        line = '"version_pools": ' + json.dumps(version_map(place)) + ","
        old = re.compile(r'\n([ \t]*)"version_pools": \{[^\n]*').search(s, m.end(), end)
        if old:
            s = s[:old.start()] + "\n" + old.group(1) + line + ("\r" if nl == "\r\n" else "") + s[old.end():]
            continue
        reg = re.compile(r'\n([ \t]*)"region": "ALOLA",\r?').search(s, m.end(), end)
        if not reg:
            continue
        s = s[:reg.end()] + "\n" + reg.group(1) + line + ("\r" if nl == "\r\n" else "") + s[reg.end():]
    json.loads(s)
    open(path, "w", encoding="utf-8", newline="").write(s)


def write(p):
    path = os.path.join(GAME, "assets", "data", "alola_area_data.json")
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    for key, res in p.items():
        for suffix, pool in (("_DAY_PERCENTAGES", res["day"]), ("_NIGHT_PERCENTAGES", res["night"]), ("_PERCENTAGES", res["all"])):
            name = key + suffix
            line = '  "%s": %s,' % (name, json.dumps(pool))
            pat = re.compile(r'^  "%s": \{[^\n]*\},?\r?$' % re.escape(name), re.M)
            hit = pat.search(s)
            if hit:   # (the last line of the file's object has no comma: keep it so, alola-ahead 11-30)
                ln = line if hit.group(0).rstrip("\r").endswith(",") else line[:-1]
                s = s[:hit.start()] + ln + ("\r" if hit.group(0).endswith("\r") else "") + s[hit.end():]
            else:   # (a new pool: in front of the first pool line)
                at = re.search(r'^  "[A-Z0-9_]+_PERCENTAGES": \{', s, re.M).start()
                s = s[:at] + line + nl + s[at:]
    json.loads(s)
    open(path, "w", encoding="utf-8", newline="").write(s)


def fish_tables():
    """{area: table} - each walked Alola place's fishing from its own field set (12-01, the encyclopedia's Alola card: the
    region's shared Old / Good / Super rod pools were all it had, and Alola has one rod). The field set is the place's
    walked map's (its picture's geo, alola_geo.json "world"); its fishing parts are the EA parts of kind 6, the plain spots
    (the bubbling spots - the parts with the higher top level - left out). Both versions summed, as the grass tables."""
    alolan = _ids()
    tm = json.load(open(os.path.join(GAME, "assets", "data", "town_maps.json"), encoding="utf-8"))
    geo = json.load(open(os.path.join(GAME, "dev", "builders", "town_maps", "alola_geo.json"), encoding="utf-8"))
    areas = json.load(open(os.path.join(GAME, "assets", "data", "alola_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
    out = {}
    for area in areas:
        m = tm.get(area)
        if not m:
            continue
        pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
        g = geo.get(os.path.splitext(os.path.basename(pic))[0][2:])
        if not g:
            continue
        fset = g["world"]
        parts = []
        for ver in VERSIONS:
            for item in json.load(open(os.path.join(CONTENT, ver + ".json"), encoding="utf-8"))["wild"].get(str(fset)) or []:
                d = item.get("day") or {}
                fished = {x["species"] for x in (d.get("rows") or {}).get("normal") or [] if x}
                if d.get("kind") == 6 and 129 in fished:   # (kind 6 is also the trees' Pikipek: a rod's parts have Magikarp)
                    parts.append((item["part"], d.get("max", 0)))
        if not parts:
            continue
        low = min(mx for _p, mx in parts)
        t = _table(fset, sorted({p for p, mx in parts if mx == low}), VERSIONS, alolan)["all"]
        if t:
            out[area] = t
    return out


def write_fish(ft):
    path = os.path.join(GAME, "assets", "data", "alola_area_data.json")
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    # (Alola has one rod - Lana's Super Rod - so only its table; Old / Good rows and places with no rod parts go)
    s = re.sub(r'^  "[A-Z0-9_]+_(?:OLD|GOOD)_ROD_PERCENTAGES": \{[^\n]*\},?\r?\n', "", s, flags=re.M)
    s = re.sub(r'^  "([A-Z0-9_]+)_SUPER_ROD_PERCENTAGES": \{[^\n]*\},?\r?\n',
               lambda m: m.group(0) if m.group(1) in ft else "", s, flags=re.M)
    for area, pool in ft.items():
        for rod in ("SUPER_ROD",):
            name = "%s_%s_PERCENTAGES" % (area, rod)
            line = '  "%s": %s,' % (name, json.dumps(pool))
            pat = re.compile(r'^  "%s": \{[^\n]*\},?\r?$' % re.escape(name), re.M)
            hit = pat.search(s)
            if hit:
                ln = line if hit.group(0).rstrip("\r").endswith(",") else line[:-1]
                s = s[:hit.start()] + ln + ("\r" if hit.group(0).endswith("\r") else "") + s[hit.end():]
            else:
                at = re.search(r'^  "[A-Z0-9_]+_PERCENTAGES": \{', s, re.M).start()
                s = s[:at] + line + nl + s[at:]
    json.loads(s)
    open(path, "w", encoding="utf-8", newline="").write(s)

# A room of a walked map with its own wild Pokemon (dungeon.py: a room's "wild_tables", src/world/wild_tables.py's shape),
# Jordan 11-30: Lush Jungle's side areas from their own field sets (106 / 107 / 109: sets 88 / 89 / 91; 108 - set 90 - has no
# table of its own in the file: the jungle's). Written to dev/builders/town_maps/alola_room_wild.json for alola.py.
ROOMS = {"LUSH_JUNGLE_NW": (88, [0]), "LUSH_JUNGLE_N": (89, [0, 1]), "LUSH_JUNGLE_E": (87, [0, 1]), "LUSH_JUNGLE_CAVE": (91, [0]),
         # (batch 13: Mount Lanakila's parts - its rooms - each from its own field set; the Crater has no table)
         "LANAKILA_BASE": (162, [0]), "LANAKILA_REACHES": (163, [0, 1]), "LANAKILA_MIDDLE": (164, [0]),
         "LANAKILA_ICY_RIGHT": (166, [0]), "LANAKILA_ICY_LEFT": (167, [0]), "LANAKILA_CAVE_206": (168, [0]),
         # (batch 14a: Haina Desert's maze rooms - the first is the walked map, the area's pool)
         "HAINA_178": (145, list(range(10))), "HAINA_179": (145, list(range(10))), "HAINA_180": (145, list(range(10))),
         "HAINA_181": (146, list(range(8))), "HAINA_182": (146, list(range(8))), "HAINA_183": (146, list(range(8))),
         "HAINA_184": (146, list(range(8))), "RESOLUTION_INNER": (246, [0]),
         # (batch 11b, main: Vast Poni Canyon's caves - rooms of the canyon)
         "PONI_CAVE_276": (234, [0]), "PONI_CAVE_275": (233, [0, 1]), "PONI_CAVE_277": (235, [0]), "PONI_CAVE_278": (236, [0, 1, 2, 6])}


def room_tables():
    alolan = _ids()
    out = {}
    for key, (fset, parts) in ROOMS.items():
        acc = {}
        for ver in VERSIONS:
            path = os.path.join(CONTENT, ver + ".json")
            if not os.path.exists(path):
                continue
            for item in json.load(open(path, encoding="utf-8"))["wild"].get(str(fset)) or []:
                if item["part"] not in parts:
                    continue
                for half in ("day", "night"):
                    t = item.get(half) or {}
                    lo, hi = int(t.get("min") or 2), int(t.get("max") or t.get("min") or 2)
                    for slot, rate in zip((t.get("rows") or {}).get("normal") or [], t.get("rates") or []):
                        if not slot or not rate:
                            continue
                        pid = _form_pid(alolan, slot)
                        a = acc.setdefault(pid, [0, lo, hi])
                        a[0] += rate
                        a[1], a[2] = min(a[1], lo), max(a[2], hi)
        out[key] = {"ALL": {"grass": [[pid, 0, c, lo, hi] for pid, (c, lo, hi) in sorted(acc.items(), key=lambda kv: -kv[1][0])]}}
    path = os.path.join(HERE, "town_maps", "alola_room_wild.json")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
    return out



def write_sos():
    """Alola gap G9 a (12-14): each area with an S.O.S. table ("sos_pool") gets "sos": the helper joins the field at once
    (two out: the caller and its helper, as Sun / Moon), with Ultra Sun / Ultra Moon's chain rewards (perfect IVs, a
    Hidden Ability chance, more Shiny rolls) - S10's src/states/battle_many.py SosBattleState. One line after "sos_pool"."""
    path = os.path.join(GAME, "assets", "data", "alola_area_data.json")
    s = open(path, encoding="utf-8", newline="").read()
    s = re.sub(r'\n[ \t]*"sos": \{[^\n]*\},\r?(?=\n)', "", s)   # (rerun: replaced, never twice)
    s = re.sub(r'\n([ \t]*)("sos_pool": "[A-Z0-9_]+")', lambda m: "\n%s\"sos\": %s,%s\n%s%s" % (
        m.group(1), json.dumps(SOS), "\r" if "\r\n" in s else "", m.group(1), m.group(2)), s)
    s = re.sub(r'(?<=[{,] )"sos": \{[^}]*\}, (?="sos_pool")', "", s)   # (an area on one line: inline, before "sos_pool")
    s = re.sub(r'(?<=[{,] )("sos_pool": "[A-Z0-9_]+")', lambda m: '"sos": %s, %s' % (json.dumps(SOS), m.group(1)), s)
    json.loads(s)
    open(path, "w", encoding="utf-8", newline="").write(s)


SOS = {"join": True, "max": 2, "bonus": True}

if __name__ == "__main__":
    room_tables()
    p = pools()
    write(p)
    write_versions()
    write_sos()
    ft = fish_tables()
    write_fish(ft)
    print(len(ft), "places with their own fishing:", sorted(ft))
    for k, v in p.items():
        print(k, "day", v["day"], "night", v["night"])
