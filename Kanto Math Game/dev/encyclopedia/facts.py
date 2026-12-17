"""The walkthrough / encyclopedia's facts, read straight from the game's own data (region/encyclopedia, 11-24).

    python dev/encyclopedia/facts.py KANTO OUT_DIR

Writes OUT_DIR/facts.json (every place: wild tables, items, trainers, people, signs, scenes, rooms, Journal missions)
and OUT_DIR/sheets/<AREA>.txt (the same, readable, for writing each place's sections). Nothing here is guessed: the
wild rates and levels follow the game's own code -
- land: the area's pool (Safari Zone / Seafoam / Tower: each zone's own pool), its alt_forms weights (route.py /
  loader.py); levels = levels.wild_level (area level -2..+1, at least 2) or the area's "wild_levels": a land band, one
  species' own, or its own game's slot levels by how it's met ("kinds": Kanto, Sevii, Hoenn - 12-13);
- water: surf_pool_percentages / <AREA>_SURF_PERCENTAGES (dungeon.py, walk_town._surf_table);
- fishing: route_actions._fishing_pool's chain, levels max(wild level, rod minimum 5/10/15), and
  evolution.suited_to_level (a hooked Gyarados below Lv 20 comes up as a Magikarp);
- Headbutt: the area's tree_pool (else KANTO_ROUTE_TREE_PERCENTAGES) when it has trees; needs the Rocky Helmet.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
A = os.path.join(ROOT, "assets")


def load(name):
    with open(os.path.join(A, "data", name), encoding="utf-8") as f:
        return json.load(f)


# Hoenn's two stories (src/world/hoenn.py VERSIONS): Omega Ruby first, then Alpha Sapphire, as the game's own neutral words do.
VERSION_WORDS = {"team": "Team Magma/Aqua", "team_short": "Magma/Aqua", "leader": "Maxie/Archie", "legend": "Groudon/Kyogre",
                 "other_legend": "Kyogre/Groudon", "orb": "Red/Blue Orb", "other_orb": "Blue/Red Orb", "eon": "Latios/Latias",
                 "goal": "expand the land/sea", "admin": "Tabitha/Shelly", "other_team": "Team Aqua/Magma",
                 "other_team_short": "Aqua/Magma", "other_leader": "Archie/Maxie", "other_admin": "Shelly/Tabitha"}
PALDEA_WORDS = {"legend": "Koraidon/Miraidon", "other_legend": "Miraidon/Koraidon", "version": "Scarlet/Violet",
                "academy": "Naranja/Uva Academy", "professor": "Professor Sada/Turo", "paradox": "ancient/future"}   # (src/world/paldea_version.py)
UNOVA_WORDS = {"other_legend": "Reshiram/Zekrom", "legend": "Zekrom/Reshiram", "kyurem": "Black/White Kyurem",
               "version": "Black 2/White 2", "other_city": "White Forest/Black City", "city": "Black City/White Forest"}
CUR = {"region": None}   # (the region of the place being read: place() sets it, fix() uses it)
VILLAIN_NAMES = {"grunt": "Team Magma/Aqua Grunt", "admin_a": "Magma/Aqua Admin Tabitha/Shelly",
                 "admin_b": "Magma/Aqua Admin Courtney/Matt", "leader": "Magma/Aqua Leader Maxie/Archie"}
VERSION_SWAP = {318: 322, 319: 323, 322: 318, 323: 319}   # (Carvanha / Sharpedo for Aqua, Numel / Camerupt for Magma)


def fix(s):
    """The data's text, readable: the broken e-acute and the plain 'Pokemon' words with their accent."""
    if not isinstance(s, str):
        return s
    s = s.replace("Ã©", "é").replace("�", "é")
    for t, w in (UNOVA_WORDS if CUR["region"] == "UNOVA" else {}).items():   # (Black 2 first, src/world/unova_version.py)
        s = s.replace("{" + t + "}", w)
    for t, w in (PALDEA_WORDS if CUR["region"] == "PALDEA" else {}).items():
        s = s.replace("{" + t + "}", w)
    for t, w in VERSION_WORDS.items():   # (Hoenn's text names both versions: src/world/hoenn.py fills one in when you choose)
        s = s.replace("{" + t + "}", w)
    s = re.sub(r"\bPoke(?=mon|\s?Ball|dex|\s?Mart|\s?Doll|\s?Flute|\s?Center|$|\b)", "Poké", s)
    s = re.sub(r"\bPOKE(?=MON|\s?BALL|DEX|\s?MART)", "POKÉ", s)
    return s


def deep_fix(o):
    if isinstance(o, str):
        return fix(o)
    if isinstance(o, list):
        return [deep_fix(v) for v in o]
    if isinstance(o, dict):
        return {k: deep_fix(v) for k, v in o.items()}
    return o


AREA = load("pokemon_area_data.json")
SEVII = load("sevii_area_data.json")
DATA = dict(AREA)
for k, v in SEVII.items():
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(AREA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    else:
        DATA[k] = v
JOHTO = load("johto_area_data.json")
for k, v in JOHTO.items():   # (Johto's own file: its places, pools and missions; shared tables merged, Kanto's kept)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
ORANGE = load("orange_area_data.json")
for k, v in ORANGE.items():   # (the Orange Islands' own file, merged the same way)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
HOENN = load("hoenn_area_data.json")
for k, v in HOENN.items():   # (Hoenn's own file, merged the same way)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
SINNOH = load("sinnoh_area_data.json")
for k, v in SINNOH.items():   # (Sinnoh's own file, merged the same way)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
UNOVA = load("unova_area_data.json")
for k, v in UNOVA.items():   # (Unova's own file, merged the same way)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
KALOS = load("kalos_area_data.json")
ALOLA = load("alola_area_data.json") if os.path.exists(os.path.join(A, "data", "alola_area_data.json")) else {"STORY_PROGRESSION": {}}
ALOLA_READY = any(m.get("id") == "alola_rr" for m in ALOLA.get("JOURNAL_MISSIONS", []))   # (the walkthrough shows Alola once its last batch is on the branch)
HISUI = load("hisui_area_data.json") if os.path.exists(os.path.join(A, "data", "hisui_area_data.json")) else {"STORY_PROGRESSION": {}}   # (12-02)
GALAR = load("galar_area_data.json") if os.path.exists(os.path.join(A, "data", "galar_area_data.json")) else {"STORY_PROGRESSION": {}}   # (12-06: the walked Galar)
PALDEA = load("paldea_area_data.json") if os.path.exists(os.path.join(A, "data", "paldea_area_data.json")) else {"STORY_PROGRESSION": {}}   # (12-08: the walked Paldea)
if os.path.exists(os.path.join(A, "data", "dlc_area_data.json")):   # (12-10: The Indigo Disk's own file - the Terarium, the Underdepths - all region PALDEA; read as Paldea's)
    for k, v in load("dlc_area_data.json").items():
        if k == "STORY_PROGRESSION":
            PALDEA[k] = dict(v, **PALDEA.get(k, {}))
        elif k == "JOURNAL_MISSIONS":
            PALDEA[k] = PALDEA.get(k, []) + [m for m in v if m.get("id") not in {x.get("id") for x in PALDEA.get(k, [])}]
        elif k not in PALDEA:
            PALDEA[k] = v
for k, v in list(KALOS.items()) + list(ALOLA.items()) + list(HISUI.items()) + list(GALAR.items()) + list(PALDEA.items()):   # (Kalos's, Alola's and Hisui's own files, merged the same way; Alola only once it's on the branch)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
ORRE = load("orre_area_data.json")
for k, v in ORRE.items():   # (Orre's own file, merged the same way)
    if k == "STORY_PROGRESSION":
        DATA[k] = dict(DATA[k], **v)
    elif k == "JOURNAL_MISSIONS":
        continue
    elif isinstance(v, dict) and isinstance(DATA.get(k), dict):
        DATA[k] = dict(v, **DATA[k])
    elif k not in DATA:
        DATA[k] = v
# The game's overlays (src/core/game.py _apply_overlays: Hoenn's ORAS trainers, canon teams, items and gifts), applied the
# same way the game does at load: the function and its file list are read from the game's own code.
_G = open(os.path.join(ROOT, "src", "core", "game.py"), encoding="utf-8").read()
_ns = {"os": os, "json": json}
exec(re.search(r"^OVERLAYS = .*$", _G, re.M).group(0), _ns)
exec(re.search(r"^def _apply_overlays\(.*?(?=^\S)", _G, re.M | re.S).group(0), _ns)
_ns["_apply_overlays"](A, DATA)
PLACES = DATA["STORY_PROGRESSION"]
MISSIONS = (AREA["GAME_CONFIG"]["JOURNAL_MISSIONS"] + SEVII.get("JOURNAL_MISSIONS", []) + JOHTO.get("JOURNAL_MISSIONS", [])
            + ORANGE.get("JOURNAL_MISSIONS", []) + HOENN.get("JOURNAL_MISSIONS", []) + SINNOH.get("JOURNAL_MISSIONS", [])
            + UNOVA.get("JOURNAL_MISSIONS", []) + ORRE.get("JOURNAL_MISSIONS", []) + KALOS.get("JOURNAL_MISSIONS", []) + ALOLA.get("JOURNAL_MISSIONS", [])
            + HISUI.get("JOURNAL_MISSIONS", []) + GALAR.get("JOURNAL_MISSIONS", []) + PALDEA.get("JOURNAL_MISSIONS", []))


def region_of(key):
    if key in SEVII["STORY_PROGRESSION"]:
        return "SEVII"
    if key in JOHTO["STORY_PROGRESSION"]:
        return "JOHTO"
    if key in ORANGE["STORY_PROGRESSION"]:
        return "ORANGE"
    if key in HOENN["STORY_PROGRESSION"]:
        return "HOENN"
    if key in SINNOH["STORY_PROGRESSION"]:
        return "SINNOH"
    if key in UNOVA["STORY_PROGRESSION"]:
        return "UNOVA"
    if key in ORRE["STORY_PROGRESSION"]:
        return "ORRE"
    if key in KALOS["STORY_PROGRESSION"]:
        return "KALOS"
    if key in ALOLA["STORY_PROGRESSION"]:
        return "ALOLA"
    if key in HISUI["STORY_PROGRESSION"]:
        return "HISUI"
    if key in GALAR["STORY_PROGRESSION"]:
        return "GALAR"
    if key in PALDEA["STORY_PROGRESSION"]:
        return "PALDEA"
    return "KANTO"
MAPS = load("town_maps.json")
LEVELS = load("area_levels.json")
EVO = load("pokemon_levels.json")
NAMES = load("pokemon_names.json")
FORMS = DATA.get("FORM_MAP", {})   # (every region's forms: Kanto's regional ones, Orange's pink Pinkan Pokemon...)
TMS = load("tms.json")

SPECIAL = {"mr-mime": "Mr. Mime", "nidoran-f": "Nidoran♀", "nidoran-m": "Nidoran♂", "farfetchd": "Farfetch'd",
           "ho-oh": "Ho-Oh", "mime-jr": "Mime Jr.", "porygon-z": "Porygon-Z", "porygon2": "Porygon2",
           "zygarde-50": "Zygarde"}   # (718 is the 50% Forme; its 10% and Complete Formes are FORM_MAP entries)


def form_id(pid, form):
    """A battle's "forms" slot (src/pokemon/forms.py _apply_forms: "ten_percent", "alolan"...) as its FORM_MAP number, so the
    box names and draws that form; the species itself when the form has no entry."""
    if not form or form == "normal":
        return pid
    return next((int(k) for k, v in FORMS.items() if str(v.get("id")) == str(pid) and str(v.get("form")) == str(form)), pid)
FORM_WORD = {"alolan": "Alolan", "galarian": "Galarian", "hisuian": "Hisuian", "paldean": "Paldean"}


# The rival's stand-ins (loader.py: 10100-10105), set by your badges: stage +1 from 3 badges, +2 from 6.
PLACEHOLDER = {"10100": ("his starter", 4), "10101": ("Pidgey / Pidgeotto (3 badges) / Pidgeot (6)", 16),
               "10102": ("Rattata / Raticate (3 badges), Rhyhorn from 6", 19), "10103": ("Abra / Kadabra (3 badges) / Alakazam (6)", 63),
               "10104": ("Growlithe / Magikarp / Exeggcute line, by his starter", 58),
               "10105": ("Magikarp / Exeggcute / Growlithe line, by his starter", 129), "10500": ("Ghost (Marowak)", 105)}


def mon_name(pid):
    pid = str(pid)
    if pid in PLACEHOLDER:
        return PLACEHOLDER[pid][0]
    if pid in FORMS:
        nm = FORMS[pid].get("name")
        form = str(FORMS[pid].get("form") or "")
        if form == "pinkan":
            return "Pink " + mon_name(FORMS[pid]["id"])   # (Pinkan Island's pink Pokemon: "Pinkan butterfree" in the data)
        if nm and nm == nm.lower() or (nm and nm.split(" ", 1)[-1].islower()):   # ("Valencia butterfree": the form, then the name)
            return f"{form.title()} {mon_name(FORMS[pid]['id'])}"
        return nm or mon_name(FORMS[pid]["id"])
    n = NAMES.get(pid)
    if not n:
        return f"#{pid}"
    return SPECIAL.get(n, n.replace("-", " ").title())


def base_id(pid):
    pid = str(pid)
    if pid in PLACEHOLDER:
        return PLACEHOLDER[pid][1]
    return int(FORMS[pid]["id"]) if pid in FORMS else int(pid)


def item_name(key):
    key = str(key)
    if key == "balls":
        return "Poké Ball"
    if re.match(r"^TM\d+$", key):
        move = (TMS.get(key) or {}).get("move")
        return f"{key} {move.replace('-', ' ').title()}" if move else key
    if key.startswith("HM_"):
        return "HM " + key[3:].replace("_", " ").title()
    named = {"POKE_BALL": "Poké Ball", "POKE_BALLS": "Poké Ball", "POKE_DOLL": "Poké Doll", "PP_UP": "PP Up",
             "PP_MAX": "PP Max", "HP_UP": "HP Up", "X_SP_ATK": "X Sp. Atk", "OAKS_PARCEL": "Oak's Parcel",
             "KINGS_ROCK": "King's Rock", "UPGRADE": "Up-Grade", "GUARD_SPEC": "Guard Spec.", "TM_CASE": "TM Case",
             "DNA_SPLICERS": "DNA Splicers", "XY_ELEVATOR_KEY": "Elevator Key", "lp": "League Points",
             "C_GEAR": "C-Gear", "POKEGEAR": "Pokégear", "POKE_FLUTE": "Poké Flute", "VS_RECORDER": "VS Recorder"}
    if re.match(r"^BATTLE_CD_\d+$", key):
        return "Battle CD " + key.rsplit("_", 1)[1]   # (Orre's Battle CDs)
    return named.get(key, key.replace("_", " ").title())


def item_sprite(key):
    key = str(key)
    if key in ("balls", "POKE_BALLS"):
        return "poke-ball.png"
    if re.match(r"^TM\d+$", key):
        return f"tm-{(TMS.get(key) or {}).get('type', 'normal').lower()}.png"
    if key.startswith("HM_"):
        f = "hm-" + key[3:].lower().replace("_", "-") + ".png"
        return f if os.path.exists(os.path.join(A, "graphics", "sprites", "items", f)) else "hm-disc.png"
    f = key.lower().replace("_", "-") + ".png"
    alias = {"kings-rock.png": "kings-rock.png", "upgrade.png": "up-grade.png", "oaks-parcel.png": "oaks-parcel.png"}
    f = alias.get(f, f)
    return f if os.path.exists(os.path.join(A, "graphics", "sprites", "items", f)) else None


# ---------------------------------------------------------------- levels

def area_level(key):
    p = PLACES.get(key) or {}
    if p.get("level"):
        return int(p["level"])
    return int(LEVELS.get(key, 7))   # (levels.START_LEVEL + 2 when the area has none)


def land_band(key):
    p = PLACES.get(key) or {}
    band = (p.get("wild_levels") or {}).get("land")
    if band:
        return int(band[0]), int(band[1])
    L = area_level(key)
    return max(2, L - 2), max(2, L + 1)


def water_band(key):
    L = area_level(key)
    return max(2, L - 2), max(2, L + 1)


def min_level(pid):
    return max(5, int(EVO.get("min_level", {}).get(str(pid), 5)))


def suited(pid, level):
    pid = int(pid)
    pairs = EVO.get("pairs", {})
    for _ in range(3):
        if pid >= 2000 or min_level(pid) <= level:
            break
        pre = next((int(k.split(">")[0]) for k in pairs if int(k.split(">")[1]) == pid), None)
        if pre is None:
            break
        pid = pre
    return pid


# ---------------------------------------------------------------- wild tables

def pct(pool):
    tot = sum(float(v) for v in pool.values()) or 1
    return {str(k): float(v) * 100.0 / tot for k, v in pool.items()}


def with_forms(rows, place):
    """alt_forms weights ({"19_alolan": 0.01}): that share of the species comes as the form (loader.py)."""
    w = ((place.get("alt_forms") or {}).get("weights") or {}) if (place.get("alt_forms") or {}).get("enabled", True) else {}
    out = []
    for r in rows:
        forms = {k.split("_", 1)[1]: c for k, c in w.items() if k.split("_", 1)[0] == str(r["id"]) and not k.endswith("_a")}
        left = r["rate"] - sum(r["rate"] * float(c) for c in forms.values())
        out.append(dict(r, rate=left))
        for form, c in forms.items():
            sid = next((s for s, m in FORMS.items() if m.get("id") == r["id"] and m.get("form") == form), None)
            share = r["rate"] * float(c)
            if sid:
                out.append(dict(r, id=int(sid), rate=share))   # (the same as the pool's own form entry: merged below)
            else:
                out.append(dict(r, rate=share, form=form))
    merged = {}
    for r in out:
        k = (r["id"], r.get("form"), r["how"])
        if k in merged:
            merged[k]["rate"] += r["rate"]
        else:
            merged[k] = dict(r)
    return sorted(merged.values(), key=lambda r: -r["rate"])


REGION_OF_DEX = [(151, "KANTO"), (251, "JOHTO"), (386, "HOENN"), (493, "SINNOH"), (649, "UNOVA"), (721, "KALOS"),
                 (809, "ALOLA"), (905, "GALAR"), (1025, "PALDEA")]
FORM_HOME = {"alolan": "ALOLA", "galarian": "GALAR", "hisuian": "HISUI", "paldean": "PALDEA"}   # (as src/world/regional_forms.py: Hisuian forms are at home in Hisui, 12-03)


def later(r, region):
    """Kanto keeps later regions' Pokemon and other regions' forms out until you've played there (regional_forms.py:
    species_allowed / form_allowed); the Sevii Islands open Johto's. Returns the region it waits for, or None."""
    pid = str(r["id"])
    if pid in FORMS:
        home = FORM_HOME.get(FORMS[pid].get("form"))
        if home and home != (region if region not in ("SEVII", "KANTO") else "KANTO") and region != "PALDEA":
            return home   # (form_allowed: another region's forms wait for that region; its own home and Paldea have them)
        pid = str(FORMS[pid]["id"])
    if r.get("form") in FORM_HOME and FORM_HOME[r["form"]] != region:
        return FORM_HOME[r["form"]]
    if region not in ("KANTO", "SEVII", "JOHTO", "ORANGE"):
        return None   # (species_allowed: only Kanto, Johto and the Orange Islands keep later regions' Pokemon out)
    n = int(pid)
    native = next((reg for top, reg in REGION_OF_DEX if n <= top), None)
    if native in (None, "KANTO") or (native == "JOHTO" and region in ("SEVII", "JOHTO", "ORANGE", "HOENN")) or (native == "HOENN" and region in ("HOENN", "SINNOH")) or (native == "SINNOH" and region == "SINNOH"):
        return None
    return native


def rows_of(pool, how, band, note=None):
    return [{"id": int(k), "how": how, "lv": list(band), "rate": v, **({"note": note} if note else {})}
            for k, v in sorted(pct(pool).items(), key=lambda kv: -kv[1])]


def has_grass(key):
    """The walked map has tall grass ('"' in its art or its floors' art): wild Pokemon sit there most of the time."""
    m = MAPS.get(key) or {}
    rows = list(m.get("art") or []) if isinstance(m.get("art"), list) else []
    for fl in m.get("floors") or []:
        if isinstance(fl, dict) and isinstance(fl.get("art"), list):
            rows += fl["art"]
    return any('"' in r for r in rows if isinstance(r, str))


def land_kind(place, key=None):
    if key and has_grass(key):
        return "Grass"
    bt = (place.get("battle_type") or "").lower()
    return "Cave" if bt in ("cave", "mountain", "volcano") else "Walking"


def surf_pool(key, town):
    p = PLACES.get(key) or {}
    names = [p.get("surf_pool_percentages")] + ([f"{key}_SURF_PERCENTAGES"] if town else [])
    for n in names:
        if n and isinstance(DATA.get(n), dict) and DATA[n]:
            return n, DATA[n]
    return None, None


def fish_pool(key, rod):
    rods = ["SUPER_ROD", "GOOD_ROD", "OLD_ROD"]
    tried = rods[rods.index(rod):]
    for n in [f"{key}_{r}_PERCENTAGES" for r in tried] + [f"{region_of(key)}_{r}_POOL_PERCENTAGES" for r in tried] + [f"{rod}_POOL_PERCENTAGES"]:
        if DATA.get(n):
            return n, DATA[n]
    return None, {}


def fishable(key):
    p = PLACES.get(key) or {}
    return bool(p.get("can_fish")) or any(f"{key}_{r}_PERCENTAGES" in DATA for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD"))


SLOT_KINDS = {"grass": None, "dark": "Dark grass", "rustle": "Rustling grass", "surf": "Surfing", "ripple": "Rippling water",
              "fish": "Fishing", "fish_ripple": "Fishing (ripples)",
              "yellow": "Yellow flowers", "purple": "Purple flowers", "red": "Red flowers", "rough": "Rough terrain",
              "rock_smash": "Rock Smash"}   # (X / Y's flower patches and rough ground: Kalos, src/world/wild_tables.py KINDS)
SEASON_WORDS = {"SPRING": "Spring", "SUMMER": "Summer", "AUTUMN": "Autumn", "WINTER": "Winter"}


def slot_tables(p, key, out):
    """B2W2-style slot tables (src/world/wild_tables.py): the walked map takes them first, on land, on the water and on a
    rod (route_actions.py: their own levels whatever rod), each slot with its own levels; by season where they change."""
    t = p["wild_tables"]
    seasons = [s for s in ("SPRING", "SUMMER", "AUTUMN", "WINTER") if s in t] or ["ALL"]
    land, water = {}, {}
    phen = ("Dust clouds" if p.get("phenomena") == "dust" else
            "Flying shadows" if not has_grass(key) and land_kind(p, key) != "Cave" else "Rustling grass")   # (phenomena.py)
    for kind, label in SLOT_KINDS.items():
        label = phen if kind == "rustle" else (label or land_kind(p, key))
        rows = {}
        for sn in seasons:
            for sp, form, chance, lo, hi in (t.get(sn) or t.get("ALL") or {}).get(kind) or []:
                e = rows.setdefault(int(sp), {"id": int(sp), "how": label, "lv": [lo, hi], "rate": 0.0, "times": {},
                                              "kind": list(SLOT_KINDS).index(kind)})
                e["lv"] = [min(e["lv"][0], lo), max(e["lv"][1], hi)]
                w = SEASON_WORDS.get(sn, "Rate")
                e["times"][w] = e["times"].get(w, 0.0) + chance
        for e in rows.values():
            e["rate"] = max(e["times"].values())
            if seasons == ["ALL"] or len(set(e["times"].values())) == 1 and len(e["times"]) == len(seasons):
                e.pop("times")   # (the same all year: one Rate column)
        (water if kind in ("surf", "ripple", "fish", "fish_ripple") else land).update({(kind, k): v for k, v in rows.items()})
    out["land"] = sorted(land.values(), key=lambda r: (r["kind"], -r["rate"]))
    out["water"] = sorted(water.values(), key=lambda r: (list(SLOT_KINDS).index(next(k for k, v in SLOT_KINDS.items() if v == r["how"])), -r["rate"]))
    out["zones"] = []
    out["slot_seasons"] = seasons


SIDE_WORDS = {"SUN": "Sun", "MOON": "Moon", "X": "X", "Y": "Y"}


def wild(key):
    """The area's wild Pokemon; an area with "version_pools" (src/world/version_pools.py: Alola's Sun / Moon side) is read
    once per side with that side's pools in place, and a row only one side has is marked with it."""
    out = _wild_sides(key)
    if str((PLACES.get(key) or {}).get("region", "")).upper() == "PALDEA":
        for f in ("land", "water"):
            out[f] = _night_rows(out.get(f) or [])
    return out


def _night_rows(rows):
    """Paldea's day and night tables differ by a Pokemon or two (Drifloon and Misdreavus, at night only: 12-15), which nudges every
    other rate a little: those rows get one rate, and the one met only by night (or day) says so. Any bigger change: kept."""
    res = []
    for r in rows:
        ts = r.get("times") or {}
        if not ts or set(ts) - {"Morning", "Day", "Night"}:
            return rows
        when = "" if "Night" in ts and len(ts) > 1 else ", at night" if "Night" in ts else ", by day"
        if min(ts.values()) < 0.7 * max(ts.values()):
            return rows
        how = r.get("how", "")
        at = how.find(" (")
        how = how + when if at < 0 else how[:at] + when + how[at:]
        res.append({**{k: v for k, v in r.items() if k != "times"}, "how": how, "rate": sum(ts.values()) / len(ts)})
    return res


def _wild_sides(key):
    vp = (PLACES.get(key) or {}).get("version_pools")
    if not vp:
        return _wild(key)
    global _SIDE
    outs = {}
    for side, names in vp.items():
        _SIDE = side
        saved = {a: DATA.get(a) for a, b in names.items() if b in DATA}
        for a in saved:
            DATA[a] = DATA[names[a]]
        try:
            outs[side] = _wild(key)
        finally:
            _SIDE = None
            for a, v in saved.items():
                if v is None:
                    DATA.pop(a, None)
                else:
                    DATA[a] = v
    sides = list(outs)
    out = outs[sides[0]]
    def sig(r):
        return json.dumps({k: v for k, v in r.items() if k not in ("pool",)}, sort_keys=True, default=str)
    def merge(lists):
        seen = {}
        for side, rows in lists:
            for r in rows:
                seen.setdefault(sig(r), (r, []))[1].append(side)
        res = []
        if str((PLACES.get(key) or {}).get("region", "")).upper() == "PALDEA":   # (12-15: a side's own one or two nudge every other
            near = {}                                                            # rate a little: the same Pokemon, one row)
            for r, ss in seen.values():
                near.setdefault(sig({k: v for k, v in r.items() if k not in ("rate", "times")}), []).append((r, ss))
            seen = {}
            for n, rs in enumerate(near.values()):
                got = [dict(r.get("times") or {}, _=r.get("rate") or 0) for r, _ss in rs]   # ("_": its one rate)
                if len(rs) == len(sides) and all(g.keys() == got[0].keys() for g in got) \
                        and all(min(g[t] for g in got) >= 0.7 * max(g[t] for g in got) for t in got[0]):
                    mean = {t: sum(g[t] for g in got) / len(got) for t in got[0]}
                    one = dict(rs[0][0], rate=mean.pop("_"))
                    if mean:
                        one["times"] = mean
                    seen[n] = (one, [x for _r, ss in rs for x in ss])
                else:
                    seen.update({(n, i): x for i, x in enumerate(rs)})
        for r, ss in seen.values():
            if len(set(ss)) < len(sides):
                r = dict(r, how=f"{r.get('how', '')} ({' / '.join(SIDE_WORDS.get(x, x.title()) for x in dict.fromkeys(ss))} side)".strip())
            res.append(r)
        return res
    for f in ("land", "water", "trees", "hordes", "dexnav"):
        out[f] = merge([(s, outs[s].get(f) or []) for s in sides])
    zs = {}
    for s in sides:
        for z in outs[s].get("zones") or []:
            zs.setdefault(z["zone"], []).append((s, z))
    out["zones"] = [dict(v[0][1], rows=merge([(s, z["rows"]) for s, z in v])) for v in zs.values()]
    out["notes"].append("wild Pokemon by side (version_pools): rows only one side has are marked with it")
    return out


_SIDE = None
WEATHER_WORDS = {"NONE": "clear", "RAIN": "rain", "SUN": "sun", "SAND": "sandstorm", "SNOW": "snow"}


def part_zones(p):
    """Galar's Wild Area (dungeon.py _part_tables): one map of named parts, each with its own grass and fishing slots
    [species, form, rate, min, max] per weather ("NONE" = clear); the version's "wild_parts_<side>" tables come first."""
    parts = p.get("wild_parts") or {}
    alt = (p.get("wild_parts_" + _SIDE.lower()) or {}) if _SIDE else {}
    tables = alt.get("tables") or parts.get("tables") or {}
    names = parts.get("names") or {}
    zones = []
    for c, by_w in tables.items():
        rows = {}
        for w, kinds in by_w.items():
            for kind, slots in kinds.items():
                for sl in slots:
                    pid, form, rate, lo, hi = (list(sl) + [0, 0, 0, 0])[:5]
                    e = rows.setdefault((pid, kind, lo, hi), {"id": int(pid), "kind": kind, "lv": [lo, hi], "w": {}})
                    e["w"][w] = e["w"].get(w, 0) + rate
        out = []
        for e in rows.values():
            ws = [WEATHER_WORDS.get(w, w.lower()) for w in by_w if w in e["w"]]
            how = ("Fishing" if e["kind"] == "fish" else "Grass") + ", " + ("any weather" if len(ws) == len(by_w) else " / ".join(ws))
            out.append({"id": e["id"], "how": how, "lv": e["lv"], "rate": max(e["w"].values())})
        out.sort(key=lambda r: (r["how"].startswith("Fishing"), -r["rate"]))
        zones.append({"zone": fix(names.get(c, c).replace("�", "'")), "pool": "wild_parts " + c, "rows": out})
    return zones


# A walked floor with its own land Pokemon (dungeon._wild_for_pool: the floor's "pool" or the area's "floor_pools", at
# "floor_levels"): what that floor is called here (12-15).
FLOOR_NAMES = {"DARK_CAVE": {0: "the Violet City side", 1: "the Blackthorn City side"}, "HOENN_SHOAL_CAVE": {4: "the ice room"},
               **{f"HOENN_ROUTE_{n}": {1: "the seabed"} for n in (107, 124, 126, 127, 128, 129, 130)},
               "ORANGE_ROUTE_58": {1: "the seabed"}, "ORANGE_ROUTE_60": {1: "the seabed"}}


def floor_tables(p, key, out, band):
    floors = (MAPS.get(key) or {}).get("floors") or []
    own = {i: f.get("pool") for i, f in enumerate(floors) if isinstance(f, dict) and DATA.get(f.get("pool") or "")}
    own.update({int(i): n for i, n in (p.get("floor_pools") or {}).items() if DATA.get(n)})
    for i, name in sorted((FLOOR_NAMES.get(key) or {}).items()):
        if i in own:
            lv = (p.get("floor_levels") or {}).get(str(i)) or band
            out["zones"].append({"zone": name, "pool": own[i], "rows": with_forms(rows_of(DATA[own[i]], land_kind(p, key), lv), p)})
    if own and all(i in own for i in range(len(floors))) and out["zones"]:
        out["land"] = []   # (every floor has its own: the area's usual pool is never met)


# How a Pokemon is met -> its game's slots in the area's "wild_levels" {"kinds"} (levels.slot_level, 12-13): FireRed's for Kanto
# and Sevii, Omega Ruby's for Hoenn. Each slot has its own levels, so each row does too.
HOW_KIND = {"Surfing": "surf", "Old Rod": "old", "Good Rod": "good", "Super Rod": "super", "Rock Smash": "smash",
            "Grass": "land", "Cave": "land", "Walking": "land"}


def johto_safari(p, out):
    """The Johto Safari's own slots by area and time of day (src/world/johto_safari.py: SoulSilver's), before any object is
    placed - the area's older pools are not used any more (12-14)."""
    d = json.load(open(os.path.join(A, "data", "johto_safari_blocks.json"), encoding="utf-8"))
    names = {z["key"]: fix(z.get("name", z["key"])) for z in p.get("zones") or []}
    out["zones"], out["water"], out["land"] = [], [], []
    water = {}
    for area, kinds in d["areas"].items():
        for kind, label in (("grass", "Grass"), ("surf", "Surfing"), ("old_rod", "Old Rod"), ("good_rod", "Good Rod"), ("super_rod", "Super Rod")):
            rows = {}
            for ti, tname in enumerate(("Morning", "Day", "Night")):
                for sp, lv in (kinds.get(kind) or {"slots": [[], [], []]})["slots"][ti]:
                    if not sp:
                        continue
                    e = rows.setdefault(sp, {"id": int(sp), "how": label, "lv": [lv, lv], "rate": 0.0, "times": {}})
                    e["lv"] = [min(e["lv"][0], lv), max(e["lv"][1], lv)]
                    e["times"][tname] = e["times"].get(tname, 0) + 10
            for e in rows.values():
                e["rate"] = max(e["times"].values())
            if kind == "grass":
                out["zones"].append({"zone": names.get(area, area.replace("_", " ").title()), "pool": "johto_safari_blocks " + area,
                                     "rows": sorted(rows.values(), key=lambda r: -sum(r["times"].values()))})
            else:
                for sp, e in rows.items():   # (the water: every area's together, each at its best rate)
                    w = water.setdefault((label, sp), {k: v for k, v in e.items() if k != "times"})
                    w["lv"] = [min(w["lv"][0], e["lv"][0]), max(w["lv"][1], e["lv"][1])]
                    w["rate"] = max(w["rate"], e["rate"])
    order = ["Surfing", "Old Rod", "Good Rod", "Super Rod"]
    out["water"] = sorted(water.values(), key=lambda r: (order.index(r["how"]), -r["rate"]))


def hisui_spawns(key, out):
    """Hisui's wild Pokemon from Legends: Arceus's own spawners (src/world/hisui_spawns.py): each spot's group, its slots'
    weights by time of day in clear weather, at the slots' levels. A row's rate is its share of those walking (or swimming,
    or flying) about at that time; alphas that always live in one spot get their own table (12-15)."""
    spawners = HISUI_SPAWNS.get(key)
    if not spawners:
        return
    out["land"], out["water"], out["zones"] = [], [], []
    tods = ("Morning", "Day", "Evening", "Night")
    alphas, rows, totals = {}, {}, {}
    for s in spawners:
        n = (s["n"][0] + s["n"][1]) / 2.0
        if all(x[4] for x in s["slots"]):
            for x in s["slots"]:
                e = alphas.setdefault(int(x[0]), {"id": int(x[0]), "how": "Alpha", "lv": [x[2], x[3]], "rate": 100.0})
                e["lv"] = [min(e["lv"][0], x[2]), max(e["lv"][1], x[3])]
            continue
        for ti, tname in enumerate(tods):
            ws = [(x, float(x[1]) * (float(x[5][ti]) if x[5] else 1) * (float(x[6][0]) if x[6] else 1)) for x in s["slots"]]
            tot = sum(w for _x, w in ws)
            if tot <= 0:
                continue
            totals[(s["kind"], tname)] = totals.get((s["kind"], tname), 0) + n
            for x, w in ws:
                if w <= 0:
                    continue
                e = rows.setdefault((s["kind"], int(x[0])), {"id": int(x[0]), "lv": [x[2], x[3]], "times": {}, "rate": 0.0})
                e["lv"] = [min(e["lv"][0], x[2]), max(e["lv"][1], x[3])]
                e["times"][tname] = e["times"].get(tname, 0) + n * w / tot
    words = {"land": "Walking about", "water": "In the water", "sky": "In the air"}
    for (kind, _sp), e in rows.items():
        e["how"] = words.get(kind, kind)
        e["times"] = {t: v * 100.0 / totals[(kind, t)] for t, v in e["times"].items()}
        e["rate"] = max(e["times"].values())
        out["water" if kind == "water" else "land"].append(e)
    for k in ("land", "water"):
        out[k].sort(key=lambda r: (r["how"] != words["land"], -sum(r["times"].values())))
    if alphas:
        out["zones"].append({"zone": "alphas that always live here", "pool": "hisui_spawners", "alpha": True,
                             "rows": sorted(alphas.values(), key=lambda r: r["lv"][0])})


HISUI_SPAWNS = load("hisui_spawners.json") if os.path.exists(os.path.join(A, "data", "hisui_spawners.json")) else {}


def slot_levels(p, key, out):
    kinds = (p.get("wild_levels") or {}).get("kinds")
    if not kinds:
        return
    if "land" not in kinds and "surf" in kinds and out["land"] and p.get("battle_type") == "ocean":   # (its only tall grass is on the seabed)
        if not any(r["how"] == "Surfing" for r in out["water"]):   # (open sea: the usual pool is met while surfing)
            out["water"] = [dict(r, how="Surfing") for r in out["land"]] + out["water"]
        out["land"] = []
    for r in out["land"] + out["water"] + out["trees"]:
        bands = (kinds.get(HOW_KIND.get(r["how"])) or {}).get(str(r["id"]))
        if bands:
            r["lv"] = [int(min(b[0] for b in bands)), int(max(max(b[0], b[1]) for b in bands))]
    for r in out["dexnav"]:   # (dexnav.make: the DexNav's own slot if it has one, else as met in the grass)
        bands = (kinds.get("dexnav") or {}).get(str(r["id"])) or (kinds.get("land") or {}).get(str(r["id"]))
        if bands:
            r["lv"] = [int(min(b[0] for b in bands)), int(max(max(b[0], b[1]) for b in bands))]


def _wild(key):
    p = PLACES.get(key) or {}
    town = p.get("area_type") in ("town", "city") or key.endswith(("_TOWN", "_CITY", "_ISLAND"))
    out = {"land": [], "zones": [], "water": [], "trees": [], "notes": []}
    if p.get("wild_tables"):
        out["notes"].append("wild Pokemon from the area's wild_tables (slot data, src/world/wild_tables.py)")
    band = land_band(key)
    if p.get("wild_levels"):
        out["notes"].append("levels slot by slot from its own game (wild_levels kinds)" if p["wild_levels"].get("kinds")
                            else f"land levels fixed by the area's wild_levels {band}")
    if p.get("wild_parts"):
        out["zones"] += part_zones(p)
        out["notes"].append("the map's parts each have their own wild Pokemon by weather (wild_parts); the area's usual pool is for the rest")
    zp = p.get("zone_pools") or {}
    zones = p.get("zones") or []
    if zp:
        for z in zones:
            n = zp.get(z["key"])
            if n and DATA.get(n):
                out["zones"].append({"zone": fix(z.get("name", z["key"])), "pool": n,
                                     "rows": with_forms(rows_of(DATA[n], land_kind(p, key), band), p)})
    base = p.get("wild_pool_percentages")
    same_as_sea = base and p.get("surf_pool_percentages") and DATA.get(base) == DATA.get(p["surf_pool_percentages"]) and not has_grass(key)
    if same_as_sea:
        out["notes"].append("land pool is the same as the Surf pool on a map with no grass: shown once, as Surfing")
    times = {t: DATA.get(p.get(f"{t.lower()}_pool_percentages")) for t in ("Morning", "Day", "Night")}
    if any(times.values()) and not zp:
        # HGSS's morning (4:00-9:59), day and night (20:00-5:59) tables (route_encounters._base_wild_pool): one row per
        # Pokemon with its rate at each time; a missing time falls back to the area's usual table
        fallback = DATA.get(base) or {}
        times = {t: (pool or (times["Day"] if t == "Morning" else None) or fallback) for t, pool in times.items()}
        rows = {}
        for t, pool in times.items():
            for r in with_forms(rows_of(pool, land_kind(p, key), band), p):
                e = rows.setdefault((r["id"], r.get("form")), dict(r, times={}))
                e["times"][t] = r["rate"]
        out["land"] = sorted(rows.values(), key=lambda r: -sum(r["times"].values()))
        for r in out["land"]:
            r["rate"] = max(r["times"].values())
        out["land_pool"] = base
    elif base and DATA.get(base) and not zp and not same_as_sea:
        out["land"] = with_forms(rows_of(DATA[base], land_kind(p, key), band), p)
        out["land_pool"] = base
        if zones:
            out["notes"].append("zones (floors) share one pool: " + ", ".join(fix(z.get("name", "")) for z in zones))
    sos = DATA.get(p.get("sos_pool") or "")
    if sos:   # (Alola: an ally a wild Pokemon calls for help, src/states/battle.py _sos_pool)
        out["trees"] += rows_of(sos, "S.O.S. call", band)
    rs = DATA.get(p.get("rock_smash_pool_percentages"))
    if rs:
        out["trees"] += rows_of(rs, "Rock Smash", band)
    gp = p.get("grass_pool_percentages")
    if gp and DATA.get(gp) and not (gp == base and out["land"]):   # (the same table again - Paldea, Galar's first routes: shown once)
        out["land"] += with_forms(rows_of(DATA[gp], "Grass", band), p)
    sn, sp = surf_pool(key, town)
    if sp:
        out["water"] += rows_of(sp, "Surfing", water_band(key))
        out["surf_pool"] = sn
    elif town and (MAPS.get(key) or {}).get("surf"):
        out["notes"].append("town water: no Surf table of its own (walk_town borrows the nearest place's, else Tentacool)")
    if fishable(key):
        lo, hi = water_band(key)
        for rod, need, label in (("OLD_ROD", 5, "Old Rod"), ("GOOD_ROD", 10, "Good Rod"), ("SUPER_ROD", 15, "Super Rod")):
            if region_of(key) == "ALOLA" and rod != "SUPER_ROD":
                continue   # (Alola's one rod is Lana's Super Rod: its places keep only a SUPER_ROD table, 12-01)
            n, pool = fish_pool(key, rod)
            if not pool:
                continue
            flo, fhi = max(lo, need), max(hi, need)
            merged = {}
            for k, v in pct(pool).items():
                own_slot = (((p.get("wild_levels") or {}).get("kinds") or {}).get(rod.split("_")[0].lower()) or {}).get(str(k))
                for lv in range(flo, fhi + 1):
                    s = int(k) if own_slot else suited(k, lv)   # (its game's own slot: no stepping back a stage, 12-13)
                    e = merged.setdefault(s, {"rate": 0.0, "lv": [lv, lv]})
                    e["rate"] += v / (fhi - flo + 1)
                    e["lv"] = [min(e["lv"][0], lv), max(e["lv"][1], lv)]
            for s, e in sorted(merged.items(), key=lambda kv: -kv[1]["rate"]):
                out["water"].append({"id": s, "how": label, "lv": e["lv"], "rate": e["rate"], "pool": n})
    if p.get("has_trees") and any(isinstance(e, dict) and e.get("action") == "HEADBUTT" for e in p.get("route_menu") or []):
        # (dungeon.py: a tree gives HEADBUTT only when the area has that button; Route 29 has trees but no button)
        tp = p.get("tree_pool") or "KANTO_ROUTE_TREE_PERCENTAGES"
        for n in (tp if isinstance(tp, list) else [tp]):
            pool = DATA.get(n) or DATA.get("KANTO_ROUTE_TREE_PERCENTAGES")
            share = 1.0 / (len(tp) if isinstance(tp, list) else 1)
            for r in rows_of(pool, "Headbutt", band):
                r["rate"] *= share
                r["ours"] = region_of(key) == "SEVII"   # (Orange: unknown whether the fan game has them, so no tag)   # (HGSS has Headbutt trees, in Johto and Kanto; not on the Sevii Islands)
                out["trees"].append(r)
        out["tree_pool"] = tp
    if p.get("wild_tables"):
        rods = [r for r in out["water"] if r["how"] in ("Old Rod", "Good Rod", "Super Rod")]
        slot_tables(p, key, out)
        if not any(t.get("fish") for t in p["wild_tables"].values()):   # (route_actions._fish_bite: no fishing slots, so the rods' tables)
            out["water"] += rods
    out["shadows"] = []
    for e in p.get("shadow_pool") or []:   # (Orre: Shadow Pokemon snagged from a trainer's team, src/world/shadow.py)
        if isinstance(e, dict) and e.get("id"):
            sd = (DATA.get("SHADOW_DATA") or {}).get(str(e["id"])) or {}
            out["shadows"].append({"id": e["id"], "name": fix(e.get("name") or mon_name(e["id"])), "icon": f"{base_id(e['id'])}.png",
                                   "trainer": fix(e.get("trainer") or ""), "lv": None, "event": bool(e.get("event_only")),   # (lv: its trainer's, below)
                                   "game": sd.get("game"), "heart": sd.get("heart")})
    out["hordes"], out["dexnav"] = [], []
    hp, hr = p.get("horde_pool_percentages"), float(p.get("horde_rate") or 0)
    if hp and DATA.get(hp) and hr > 0:
        # (src/world/hordes.py: that share of the wild battles here are five at once; a key "41+41+41+42+42" names a mixed five)
        hlv = p.get("horde_levels") or list(band)
        for k, v in sorted(pct(DATA[hp]).items(), key=lambda kv: -kv[1]):
            ids = [int(x) for x in str(k).split("+") if x]
            out["hordes"].append({"id": ids[0], "ids": ids, "how": "Horde", "lv": list(hlv), "rate": v, "share": hr})
    rp = p.get("radar_pool_percentages")
    if rp and DATA.get(rp):
        # (src/world/poke_radar.py: the Poke Radar's own Pokemon, in tall grass, once you have the National Pokedex)
        for r in rows_of(DATA[rp], "Poké Radar", band):
            r["dex_when"] = "radar"
            out["dexnav"].append(r)
    for kind, pkey in (("land", "dexnav_pool_percentages"), ("surf", "dexnav_surf_pool_percentages")):
        dp = p.get(pkey)
        if dp and DATA.get(dp):
            # (src/world/dexnav.py: with the DexNav, #1-386 after Groudon / Kyogre, later ones after the title)
            for r in rows_of(DATA[dp], "DexNav" + (" (water)" if kind == "surf" else ""), band):
                r["dex_when"] = "title" if r["id"] > 386 else "origin"
                out["dexnav"].append(r)
    floor_tables(p, key, out, band)
    slot_levels(p, key, out)
    if key == "JOHTO_SAFARI_ZONE":
        johto_safari(p, out)
    hisui_spawns(key, out)
    region = region_of(key)
    for r in out["land"] + out["water"] + out["trees"] + out["hordes"] + out["dexnav"] + [r for z in out["zones"] for r in z["rows"]]:
        r["name"] = mon_name(r["id"]) if not r.get("form") else f"{FORM_WORD.get(r['form'], r['form'].title())} {mon_name(r['id'])}"
        r["icon"] = f"{base_id(r['id'])}.png"
        w8 = later(r, region)
        if w8:
            r["after"] = w8
    own = (p.get("wild_levels") or {}).get("species") or {}   # (a Pokemon's own levels here: Valencia Park's evolved ones)
    for r in out["land"] + [r for z in out["zones"] for r in z["rows"]]:
        if str(r["id"]) in own:
            r["lv"] = list(own[str(r["id"])])
    for r in out["dexnav"]:
        r.pop("after", None)   # (the DexNav's own gate is the story, not a region visited: its table says when)
    boss = p.get("area_boss")
    if boss:
        out["boss"] = deep_fix(boss)
    return out


# ---------------------------------------------------------------- people, items, trainers

def menu(key):
    p = PLACES.get(key) or {}
    by = {}
    for e in (p.get("route_menu") or []) + (p.get("explore_options") or []):
        if isinstance(e, dict) and "text" in e:
            by.setdefault(e["text"], e)
    return by


def resolve(entry, by):
    if isinstance(entry, str):
        return by.get(entry, {"text": entry, "_unresolved": True})
    if isinstance(entry, list):
        return {"text": " / ".join(str(resolve(e, by).get("text", "")) for e in entry),
                "alternatives": [resolve(e, by) for e in entry]}
    return entry


def gifts_in(person, where, out):
    ev = person.get("event") or {}
    if not isinstance(ev, dict):
        ev = {}   # (a named event: Hoenn's "world" hooks and the like, run by code)
    gi = ev.get("gift_item") or {}
    for k, q in gi.items():
        out.append({"item": k, "name": item_name(k), "sprite": item_sprite(k), "qty": q, "where": where,
                    "found": bool(person.get("found")), "who": fix(person.get("text")),
                    "needs": deep_fix(ev.get("requires") or person.get("condition") or person.get("flag_condition")),
                    "flag": ev.get("flag")})
    for alt in person.get("alternatives") or []:
        gifts_in(alt, where, out)


_FLAG_TEXT = None


def never_set(flags):
    """True when one of a pool trainer's "when_flags" is never set anywhere (dungeon.py places a pool trainer only once
    all its when_flags hold): the flag's name shows up in no code and in the data only as a when_flags entry - Galar's
    gl_not_in_shield keeps Sword/Shield's Shield-less trainers off the maps for good."""
    global _FLAG_TEXT
    if not flags:
        return False
    if _FLAG_TEXT is None:
        import glob
        parts = []
        for f in glob.glob("src/**/*.py", recursive=True) + glob.glob("assets/data/*.json"):
            try:
                parts.append(open(f, encoding="utf-8", errors="ignore").read())
            except OSError:
                pass
        _FLAG_TEXT = "\n".join(parts)
    import re
    for f in flags:
        if ":" in f:   # (a "badge:NAME"-style test, not a flag: story._holds reads it)
            continue
        total = _FLAG_TEXT.count(f)
        as_gate = len(re.findall(r'"when_flags":\s*\[[^\]]*"' + re.escape(f) + '"', _FLAG_TEXT))
        if total and total == as_gate:
            return True
    return False


def trainers_of(key):
    p = PLACES.get(key) or {}
    m = MAPS.get(key) or {}
    pool = p.get("trainer_pool") or []
    out = []
    spots = [(s_, "on the map", None) for s_ in m.get("trainer_spots") or []]
    names = m.get("floor_names") or []
    for i, fl in enumerate(m.get("floors") or []):
        if isinstance(fl, dict):
            nm = fix(names[i]) if i < len(names) and names[i] else f"Floor {i + 1}"
            spots += [(s_, nm, f"floor_{i}") for s_ in fl.get("trainer_spots") or []]
    for rk, r in (m.get("rooms") or {}).items():
        spots += [(s_, fix(r.get("title") or rk), rk) for s_ in r.get("trainer_spots") or []]
    used = set()
    for spot, where, rk in spots:   # (one pool entry per spot: four "Grunt" spots take the four Grunts, in order)
        t = (next((t for t in pool if t.get("spot_name") == spot and id(t) not in used), None)
             or next((t for t in pool if t.get("name") == spot and id(t) not in used), None))
        if t:
            used.add(id(t))
            out.append(dict(team(t, where), spot=True, rk=rk))   # (rk: the room's own key - five rooms called "Cabin")
    gym = p.get("gym") or {}
    for t in gym.get("trainers") or []:
        out.append(team(t, "Gym"))
    if gym.get("leader"):
        out.append(team(gym["leader"], "Gym Leader"))
    return out


def team(t, where):
    out = _team(t, where)
    if t.get("team_choice"):   # (a rival's team by your starter)
        out["by_starter"] = {mon_name(s): [{"id": pid, "name": mon_name(pid), "icon": f"{base_id(pid)}.png", "lv": lv}
                                           for pid, lv in zip(tm, t.get("levels") or [None] * len(tm))]
                             for s, tm in t["team_choice"].items()}
    return out


def _team(t, where):
    role = t.get("villain") or next(iter((t.get("villain_by_version") or {}).values()), None)
    villain = role in VILLAIN_NAMES   # (Hoenn: the chosen version's team, admins and Pokemon, src/world/hoenn.py _villain)

    def version_team(key, swap):
        """The team as src/world/hoenn.py _villain makes it for one version: the swap, then team_by_version."""
        tm = [swap.get(p, p) for p in (t.get("team") or [])]
        lv = list(t.get("levels") or [None] * len(tm))
        tm = list((t.get("team_by_version") or {}).get(key) or tm)
        lv = list((t.get("levels_by_version") or {}).get(key) or lv)
        return tm, lv + [None] * (len(tm) - len(lv))

    def mon(pid, lv):
        return {"id": pid, "name": mon_name(pid), "icon": f"{base_id(pid)}.png", "lv": lv}
    if villain:
        orr, orl = version_team("OMEGA_RUBY", {322: 322, 323: 323, 318: 322, 319: 323})
        asr, asl = version_team("ALPHA_SAPPHIRE", {322: 318, 323: 319})
        members = []
        for i, (pid, lv) in enumerate(zip(orr, orl)):
            m = mon(pid, lv)
            if i < len(asr) and asr[i] != pid:
                m["alt"] = {"id": asr[i], "name": mon_name(asr[i]), "icon": f"{base_id(asr[i])}.png"}
            members.append(m)
    else:
        tm = t.get("team") or []
        fm = list(t.get("forms") or []) + [None] * len(tm)
        members = [mon(form_id(pid, f), lv) for pid, lv, f in zip(tm, t.get("levels") or [None] * len(tm), fm)]
    return {"name": VILLAIN_NAMES[role] if villain else (fix(t.get("name")) or "").strip(),
            "class": "TEAM_VILLAIN" if villain and role != "leader" else ("ROCKET_LEADER" if villain else t.get("class")),
            "villain": role, "where": where, "sprite": t.get("sprite"),
            "team": members,
            "rewards": {item_name(k): v for k, v in (t.get("rewards") or {}).items()},
            "reward_keys": t.get("rewards") or {}, "badge": t.get("badge_reward"), "boss": bool(t.get("is_boss_battle")),
            "dialogue": deep_fix(t.get("dialogue")), "moves": t.get("movesets")}


def battles_in(person, where, out):
    ev = person.get("event") or {}
    if not isinstance(ev, dict):
        ev = {}
    for b in [ev.get("battle")] + [st.get("battle") for st in ev.get("stages") or [] if isinstance(st, dict)]:
        if b:   # (its own battle, and any in its "stages": a person fought again later, Orre's duel square)
            t = team(b, where)
            t["who"] = fix(person.get("text"))
            out.append(t)
    for alt in person.get("alternatives") or []:
        battles_in(alt, where, out)


def scene_battles(o, where, out):
    """Any trainer team inside a scene (a rival's battle: "team", or "team_choice" by your starter)."""
    if isinstance(o, dict):
        if (o.get("team") or o.get("team_choice")) and (o.get("name") or o.get("class")):
            out.append(team(o, where))
            return
        for v in o.values():
            scene_battles(v, where, out)
    elif isinstance(o, list):
        for v in o:
            scene_battles(v, where, out)


GAME_TEXT = AREA.get("GAME_TEXT", {})


def scene_gifts(o, where, out, seen):
    """What people hand you inside a scene: its "then": "event:X", with the gift in story_events.EVENTS (Bianca's C-Gear, 12-15)."""
    if isinstance(o, dict):
        then = o.get("then")
        for x in then if isinstance(then, list) else [then]:
            if not (isinstance(x, str) and x.startswith("event:")) or x in seen:
                continue
            seen.add(x)
            if ROOT not in sys.path:
                sys.path.insert(0, ROOT)
            from src.world.story_events import EVENTS
            ev = EVENTS.get(x[6:])
            for k, q in ((ev.get("gift_item") or {}) if isinstance(ev, dict) else {}).items():
                if k != "money" and not any(i["item"] == k and i["where"] == where for i in out):   # (not twice: Area Zero's terminals)
                    out.append({"item": k, "name": item_name(k), "sprite": item_sprite(k), "qty": q, "where": where, "found": False,
                                "who": None, "story": True, "needs": None, "flag": ev.get("flag")})
        for v in o.values():
            scene_gifts(v, where, out, seen)
    elif isinstance(o, list):
        for v in o:
            scene_gifts(v, where, out, seen)


def scan_map(m, by, where, facts):
    people = [deep_fix(resolve(e, by)) for e in (m.get("people") or [])]
    for pr in people:
        gifts_in(pr, where, facts["items"])
        battles_in(pr, where, facts["battles"])
        if pr.get("action") == "NPC" and pr.get("target") in GAME_TEXT:
            pr["script_text"] = deep_fix(GAME_TEXT[pr["target"]])
    scene_battles(m.get("scenes") or [], where + " (scene)", facts["battles"])
    scene_gifts(m.get("scenes") or [], where, facts["items"], set())
    for xy, it in (m.get("hidden") or {}).items():
        if str(it).startswith("DIG:"):   # (Hisui: a dig spot, its find rolled as Ursaluna digs - hisui_rides.py)
            facts["digs"] = facts.get("digs", 0) + 1
            continue
        facts["items"].append({"item": it, "name": item_name(it), "sprite": item_sprite(it), "qty": 1, "where": where,
                               "hidden": True, "at": xy})
    return people


_LV = open(os.path.join(ROOT, "src", "world", "levels.py"), encoding="utf-8").read()


def gym_levels(key, size):
    """levels.gym_team_levels for a Gym trainer: the Gym's ace (GYM_ACE by its place in GYM_ORDER) - 4, then 2 lower for
    each Pokemon before the last. None when the place isn't one of its region's Gyms."""
    region = region_of(key)
    m = re.search(rf'"{region}": \[([^\]]+)\]', _LV[_LV.index("GYM_ORDER"):])
    order = re.findall(r'"([A-Z_]+)"', m.group(1)) if m else []
    a = re.search(rf'"{region}": (\[[\d, ]+\])', _LV[_LV.index("GYM_ACE = {"):])
    if key not in order or not a:
        return None
    ace = eval(a.group(1))[order.index(key)] - 4
    return [max(2, ace - (size - 1 - i) * 2) for i in range(size)]


def tera_of(m):
    """Paldea's wild Tera Pokemon standing on this map (src/world/paldea_tera.py): the set ones, and the Terarium's Stellar
    crystals with the first Pokemon and the others that take turns. Where: which part of the map's walkable ground."""
    art = m.get("art") or []
    spots = sorted((y, x) for y, r in enumerate(art) for x, c in enumerate(r) if c == "N")
    people = m.get("people") or []
    if len(spots) != len(people):
        return []
    out, box = {}, None
    for (y, x), p in zip(spots, people):
        for o in p if isinstance(p, list) else [p]:
            ev = o.get("event") if isinstance(o, dict) else None
            t = ev.get("tera") if isinstance(ev, dict) and ev.get("world") == "paldea_tera" else None
            if not t:
                continue
            if box is None:
                ground = [(b, a) for b, r in enumerate(art) for a, c in enumerate(r) if c != "#"]
                box = (min(b for b, _ in ground), max(b for b, _ in ground), min(a for _, a in ground), max(a for _, a in ground))
            v, h = (y - box[0]) / max(1, box[1] - box[0]), (x - box[2]) / max(1, box[3] - box[2])
            ns, ew = "north" if v < 1 / 3 else "south" if v > 2 / 3 else "", "west" if h < 1 / 3 else "east" if h > 2 / 3 else ""
            where = "-".join(w for w in (ns, ew) if w).capitalize() or "Middle"
            mon = {"id": t["id"], "name": mon_name(t["id"]), "icon": f"{base_id(t['id'])}.png", "lv": t["level"]}
            row = out.setdefault(t["key"], {"tera": str(t["tera"]).title(), "where": where, "mons": []})
            if mon not in row["mons"]:
                row["mons"].append(mon)
    return list(out.values())


def place(key):
    CUR["region"] = region_of(key)
    p = PLACES.get(key) or {}
    m = MAPS.get(key) or {}
    by = menu(key)
    facts = {"key": key, "name": fix(p.get("route_name") or key.replace("_", " ").title()), "type": p.get("area_type"),
             "level": area_level(key), "exits": m.get("exits"), "items": [], "battles": [], "rooms": {}}
    facts["wild"] = wild(key)
    facts["wild"]["tera"] = tera_of(m)
    facts["trainers"] = trainers_of(key)
    facts["people"] = scan_map(m, by, "outside", facts)
    facts["signs"] = deep_fix(m.get("signs") or [])
    facts["scenes"] = deep_fix(m.get("scenes") or [])
    facts["barred"] = deep_fix(m.get("barred") or [])
    facts["floors"] = deep_fix(m.get("floor_names") or m.get("floors") and [f.get("name") for f in m["floors"] if isinstance(f, dict)])
    names = m.get("floor_names") or []
    for i, fl in enumerate(m.get("floors") or []):
        if isinstance(fl, dict):
            title = fix(names[i]) if i < len(names) and names[i] else f"Floor {i + 1}"
            facts["rooms"][f"floor_{i}"] = {"title": title, "floor": True, "people": scan_map(fl, by, title, facts),
                                            "signs": deep_fix(fl.get("signs") or []), "scenes": deep_fix(fl.get("scenes") or []),
                                            "barred": deep_fix(fl.get("barred") or [])}
    for rk, r in (m.get("rooms") or {}).items():
        title = fix(r.get("title") or re.sub(r"(?<=[a-z])(?=\d+$)", " ", rk.replace("_", " ").title()))   # ("station2": Station 2)
        n_items = len(facts["items"])
        rf = {"title": title, "people": scan_map(r, by, title, facts), "signs": deep_fix(r.get("signs") or []),
              "scenes": deep_fix(r.get("scenes") or []), "barred": deep_fix(r.get("barred") or [])}
        facts["rooms"][rk] = rf
        for it in facts["items"][n_items:]:
            it.setdefault("rk", rk)
    # every other team in the place's data (rivals in trainer_pool / on_enter_event, scene battles), once each
    seen = {(t["name"], tuple(m["id"] for m in t["team"])) for t in facts["trainers"] + facts["battles"]}
    # a walked area's other trainer_pool trainers stand on free tiles of its map (dungeon.py: every pool trainer that
    # story.trainer_on_map allows), so they're on the map too - rivals, villains and story battles aside
    if p.get("area_type") != "town":
        for t in p.get("trainer_pool") or []:
            special = (t.get("is_boss_battle") or t.get("victory_flag") or t.get("villain")
                       or any(w in str(t.get("class", "")).upper() for w in ("RIVAL", "LEADER", "ELITE", "CHAMPION")))
            tt = team(t, "on the map")
            k = (tt["name"], tuple(m["id"] for m in tt["team"]))
            if not special and k not in seen and tt["team"] and not never_set(t.get("when_flags")):
                seen.add(k)
                facts["trainers"].append(dict(tt, spot=True))
    extra = []
    scene_battles({k: (v if k != "trainer_pool" else [t for t in v if not never_set(t.get("when_flags"))])
                   for k, v in p.items() if k != "gym"}, "story data", extra)
    scene_battles({k: v for k, v in (p.get("gym") or {}).items() if k not in ("trainers", "leader")}, "story data", extra)
    for t in extra:
        k = (t["name"], tuple(m["id"] for m in t["team"]))
        if k not in seen:
            seen.add(k)
            t["where"] = "story / trainer pool (not on a map spot)"
            facts["battles"].append(t)
    # a team with no levels in the data gets the game's own (levels.trainer_team_levels): the area's level, + 0-1 on the
    # first routes (below Lv 8) or + 1-3, for its last Pokemon, one less for each before it; a boss the area's level + 4
    base = area_level(key)
    for t in facts["trainers"] + facts["battles"]:
        n = len(t["team"])
        if n and t["where"] == "Gym" and all(m.get("lv") is None for m in t["team"]):
            gl = gym_levels(key, n)   # (a Gym's own trainers: gym_lobby -> levels.gym_team_levels, the Gym's ace - 4, 2 apart)
            if gl:
                for m, lv in zip(t["team"], gl):
                    m["lv"] = lv
                continue
        if n and all(m.get("lv") is None for m in t["team"]) and not any(str(m["id"]) in PLACEHOLDER for m in t["team"]):
            boss = (t.get("boss") and t["where"] != "Gym") or t["where"] == "Gym Leader"   # (gym_lobby: Gym trainers at the plain rule)
            tops = [base + 4] if boss else ([base, base + 1] if base < 8 else [base + 1, base + 3])
            for i, m in enumerate(t["team"]):
                lo, hi = (max(2, tp - (n - 1 - i)) for tp in (tops[0], tops[-1]))
                m["lv"] = f"{lo}" if lo == hi else f"{lo}–{hi}"
            t["lv_rule"] = True
    facts["travel"] = deep_fix(p.get("travel_options"))
    facts["on_enter"] = deep_fix(p.get("on_enter_event"))
    facts["missions"] = [deep_fix(x) for x in MISSIONS if x.get("target") == key]
    for r in facts["wild"].get("shadows") or []:   # (a Shadow Pokemon's level is its trainer's team's, as fought)
        for t in facts["trainers"] + facts["battles"]:
            if r["trainer"] and r["trainer"] in (t.get("name"), t.get("who")):
                lv = next((m.get("lv") for m in t["team"] if m["id"] == r["id"] and m.get("lv")), None)
                if lv:
                    r["lv"] = lv
                    break
    return facts


def sheet(f):
    """A readable fact sheet for one place."""
    L = [f"# {f['name']} ({f['key']})  type={f['type']}  area level={f['level']}", f"exits: {f['exits']}"]
    w = f["wild"]
    for title, rows in (("LAND", w["land"]), ("WATER", w["water"]), ("HEADBUTT / ROCK SMASH", w["trees"])):
        if rows:
            L.append(f"## {title}")
            L += [f"  {r['name']:<22} {r['how']:<10} Lv {r['lv'][0]}-{r['lv'][1]}  {r['rate']:.1f}%" + (" (ours)" if r.get('ours') else "")
                  + (" [" + ", ".join(f"{t} {v:.0f}%" for t, v in r["times"].items()) + "]" if r.get("times") else "")
                  + (f" (only after you've played {r['after'].title()})" if r.get('after') else "") for r in rows]
    for z in w["zones"]:
        L.append(f"## ZONE {z['zone']}")
        L += [f"  {r['name']:<22} {r['how']:<10} Lv {r['lv'][0]}-{r['lv'][1]}  {r['rate']:.1f}%" for r in z["rows"]]
    if w.get("boss"):
        L.append(f"## AREA BOSS {json.dumps(w['boss'], ensure_ascii=False)}")
    if w.get("shadows"):
        L.append("## SHADOW POKEMON (snag from the trainer)")
        L += [f"  {r['name']:<24} Lv {r['lv']}  from {r['trainer']}{'  (story scene)' if r['event'] else ''}  [{r['game']}]"
              for r in w["shadows"]]
    if w["notes"]:
        L.append("## wild notes: " + "; ".join(w["notes"]))
    if f["missions"]:
        L.append("## JOURNAL MISSIONS (target here)")
        for x in f["missions"]:
            L.append(f"  [{x.get('type')}] {x.get('id')} '{x.get('text') or x.get('title')}': {x.get('desc') or x.get('description')}  cond={json.dumps(x.get('condition'), ensure_ascii=False)}")
    if f["trainers"]:
        L.append("## TRAINERS (map spots / gym)")
        for t in f["trainers"]:
            L.append(f"  {t['where']}: {t['class']} {t['name']}: " + ", ".join(f"{m['name']} Lv{m['lv']}" for m in t["team"])
                     + f"  rewards={t['rewards']}" + (f" badge={t['badge']}" if t['badge'] else ""))
            if t.get("dialogue"):
                L.append(f"     dialogue={json.dumps(t['dialogue'], ensure_ascii=False)}")
    if f["battles"]:
        L.append("## BATTLES IN PEOPLE EVENTS")
        for t in f["battles"]:
            L.append(f"  {t['where']}: {t.get('who') or t['name']} [{t['class']}]: " + ", ".join(f"{m['name']} Lv{m['lv']}" for m in t["team"])
                     + f" rewards={t['rewards']}" + (f" badge={t['badge']}" if t.get('badge') else ""))
            for s_, tm_ in (t.get("by_starter") or {}).items():
                L.append(f"     if your starter is {s_}: " + ", ".join(f"{m['name']} Lv{m['lv']}" for m in tm_))
            if t.get("dialogue"):
                L.append(f"     dialogue={json.dumps(t['dialogue'], ensure_ascii=False)}")
    if f["items"]:
        L.append("## ITEMS")
        for i in f["items"]:
            how = "hidden" if i.get("hidden") else "on the ground" if i.get("found") else f"from {i.get('who')}"
            L.append(f"  {i['name']} x{i['qty']}  [{i['where']}] {how}" + (f" needs={i['needs']}" if i.get('needs') else ""))

    def people_lines(people, ind="  "):
        for pr in people:
            L.append(ind + json.dumps({k: v for k, v in pr.items() if k not in ("color", "action")}, ensure_ascii=False)[:1500])
    L.append("## PEOPLE (outside)")
    people_lines(f["people"])
    if f["signs"]:
        L.append("## SIGNS " + json.dumps(f["signs"], ensure_ascii=False))
    if f["scenes"]:
        L.append("## SCENES")
        for s in f["scenes"]:
            L.append("  " + json.dumps(s, ensure_ascii=False)[:2500])
    if f["barred"]:
        L.append("## BARRED " + json.dumps(f["barred"], ensure_ascii=False)[:1500])
    if f["on_enter"]:
        L.append("## ON ENTER " + json.dumps(f["on_enter"], ensure_ascii=False)[:1500])
    if f["travel"]:
        L.append("## TRAVEL " + json.dumps(f["travel"], ensure_ascii=False)[:1500])
    for rk, r in f["rooms"].items():
        L.append(f"## ROOM {rk}: {r['title']}")
        people_lines(r["people"], "    ")
        if r["signs"]:
            L.append("    signs " + json.dumps(r["signs"], ensure_ascii=False))
        for s in r["scenes"]:
            L.append("    scene " + json.dumps(s, ensure_ascii=False)[:2500])
        if r["barred"]:
            L.append("    barred " + json.dumps(r["barred"], ensure_ascii=False)[:800])
    return "\n".join(L)


def region_keys(region):
    sevii = set(SEVII["STORY_PROGRESSION"])
    if region == "SEVII":
        return [k for k in MAPS if k in sevii]
    if region == "JOHTO":
        return [k for k in MAPS if k in JOHTO["STORY_PROGRESSION"]]
    if region == "ORANGE":
        return [k for k in MAPS if k in ORANGE["STORY_PROGRESSION"]]
    if region == "HOENN":
        return [k for k in MAPS if k in HOENN["STORY_PROGRESSION"]]
    if region == "SINNOH":
        return [k for k in MAPS if k in SINNOH["STORY_PROGRESSION"]]
    if region == "UNOVA":
        return [k for k in MAPS if k in UNOVA["STORY_PROGRESSION"]]
    if region == "ORRE":
        return [k for k in MAPS if k in ORRE["STORY_PROGRESSION"]]
    if region == "KALOS":
        return [k for k in MAPS if k in KALOS["STORY_PROGRESSION"]]
    if region == "ALOLA":
        return [k for k in MAPS if k in ALOLA["STORY_PROGRESSION"]]
    if region == "HISUI":
        return [k for k in MAPS if k in HISUI["STORY_PROGRESSION"]]
    if region == "GALAR":
        return [k for k in MAPS if k in GALAR["STORY_PROGRESSION"]]
    if region == "PALDEA":
        return [k for k in MAPS if k in PALDEA["STORY_PROGRESSION"]]
    if region == "LUMIOSE":   # (Legends Z-A, its own region on Kalos's Lumiose maps: REGION_START "shares_areas", 12-01)
        sh = ((KALOS.get("REGION_START") or {}).get("LUMIOSE") or {}).get("shares_areas") or {}
        return [k for k in MAPS if k in (sh.get("areas") or [])]
    kanto = (set(AREA["STORY_PROGRESSION"]) - sevii - set(JOHTO["STORY_PROGRESSION"]) - set(ORANGE["STORY_PROGRESSION"])
             - set(HOENN["STORY_PROGRESSION"]) - set(SINNOH["STORY_PROGRESSION"]) - set(UNOVA["STORY_PROGRESSION"]) - set(ORRE["STORY_PROGRESSION"]) - set(KALOS["STORY_PROGRESSION"]) - set(ALOLA["STORY_PROGRESSION"]) - set(HISUI["STORY_PROGRESSION"]) - set(GALAR["STORY_PROGRESSION"]) - set(PALDEA["STORY_PROGRESSION"]))
    return [k for k in MAPS if k in kanto and (AREA["STORY_PROGRESSION"][k].get("region") in (None, "KANTO"))]


if __name__ == "__main__":
    region, out = sys.argv[1].upper(), sys.argv[2]
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    keys = [k for r in (["KANTO", "SEVII"] if region == "ALL" else ["KANTO", "SEVII", "JOHTO"] if region == "EVERY" else [region]) for k in region_keys(r)]
    allf = {}
    for k in keys:
        f = place(k)
        allf[k] = f
        with open(os.path.join(out, "sheets", f"{k}.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(sheet(f) + "\n")
    with open(os.path.join(out, "facts.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(allf, fh, ensure_ascii=False, indent=1)
    print(len(allf), "places:", ", ".join(allf))
