# Paldea's content against Pokemon Scarlet's file (F14, 12-12; the region checklist's "Canon content checker"): every
# Trainer, item ball and hidden item read from the file (dev/builders/town_maps/paldea_ / kitakami_ / terarium_content.json,
# made by kanto_handoff/paldea_rom_tools) stands on our walked maps as the file has it, and - on a PC with the file's cache -
# the Leaders', the Elite Four's and the Champion's teams are the trainer table's. Reads the data; no maps walked.
#   bash dev/checks/run.sh paldea_canon
import json
import os
import sys as _sys

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]


def walk(o):
    """Every dict inside o."""
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
BASE = {int(k): int(v["form_of"]) for k, v in SD.items() if k.isdigit() and isinstance(v, dict) and v.get("form_of")}
KEY = {"POCO_PATH": "PALDEA_ROUTE_1", "MESAGOZA_PLAZA": "PALDEA_MESAGOZA", "KITAKAMI_ROAD": "KITAKAMI", "KITAKAMI_WILDS": "KITAKAMI_TIMELESS_WOODS",
       "REVELERS_ROAD": "KITAKAMI_REVELERS_ROAD", "PARADISE_BARRENS": "KITAKAMI_PARADISE_BARRENS", "TERARIUM_PLAZA": "TERARIUM_CENTRAL_PLAZA",
       "CRYSTAL_CHAMBER": "UNDERDEPTHS_CHAMBER"}
key_of = lambda p: KEY.get(p) or (p if p in T else "PALDEA_" + p)
plain = lambda n: BASE.get(int(str(n).split("-")[0]), int(str(n).split("-")[0]))
short = lambda xs, n=6: f"{len(xs)}: {xs[:n]}" if xs else "all"


def flags_of(m):
    return {d["flag"]: d for d in walk(m) if isinstance(d.get("flag"), str)}


FL, HID = {}, 0
for name, least in (("paldea", 269), ("kitakami", 28), ("terarium", 60)):
    C = json.load(open(f"dev/builders/town_maps/{name}_content.json", encoding="utf-8"))
    print(f"{name.title()}: {len(C['trainers'])} Trainers, {len(C['balls'])} item balls, {len(C['hidden'])} hidden items")
    off = []
    for t in C["trainers"]:
        k = key_of(t["map"])
        teams = [(sorted(zip(map(plain, b["team"]), b.get("levels") or []))) for b in walk(T.get(k) or {}) if b.get("name") == t["name"] and b.get("team")]
        if sorted(zip(map(plain, t["team"]), t["levels"])) not in teams:
            off.append((k, t["name"], list(zip(t["team"], t["levels"])), teams[:1]))
    check(len(C["trainers"]) >= least and not off, f"  every Trainer on their map with the file's team ({short(off, 3)})")
    off = []
    for b in C["balls"]:
        k = key_of(b["map"])
        FL.setdefault(k, None)
        if FL[k] is None:
            FL[k] = flags_of(T.get(k) or {})
        ev = FL[k].get(b["flag"])
        if ev is None or not ev.get("gift_item"):
            off.append((k, b["flag"], b["item"]))
        elif list(ev["gift_item"].items()) != [("balls" if b["item"] == "POKE_BALLS" else b["item"], b["num"])]:   # (our Poke Balls: "balls")
            off.append((k, b["flag"], b["item"], b["num"], ev["gift_item"]))
    check(not off, f"  every item ball holds what the file's does ({short(off)})")
    off, want = [], {}
    for h in C["hidden"]:
        want.setdefault(key_of(h["map"]), []).append(h)
    for k, hs in want.items():   # (each on its tile, or the nearest open one without an item yet; paldea.py's _hide)
        left = [(tuple(map(int, xy.split(","))), it) for xy, it in ((T.get(k) or {}).get("hidden") or {}).items()]
        for h in hs:
            near = [(abs(x - h["x"]) + abs(y - h["y"]), (x, y), it) for (x, y), it in left if it == h["item"]]
            if not near:
                off.append((k, h["x"], h["y"], h["item"]))
            else:
                left.remove(min(near)[1:])
    HID += len(C["hidden"])
    off = off if len(off) > 40 else []   # (a spot off its own map's ground goes on the map beside it)
    check(not off, f"  every hidden item at its spot ({short(off)})")

whole = sum(len((T[k] or {}).get("hidden") or {}) for k in T if k in P and str(P[k].get("region", "")).upper() == "PALDEA")
check(whole >= HID, f"no hidden item lost: {whole} on the walked maps, {HID} in the file")

print("The League's teams, from the trainer table")


def _handoff():
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return ""


_T = os.path.join(_handoff(), "paldea_rom_tools")
if not os.path.isdir(os.path.join(_T, "cache")):
    check(False, "the Scarlet file's cache is missing (kanto_handoff/paldea_rom_tools/cache): the League's teams weren't compared")
else:
    _sys.path[:0] = [_T, os.path.join(_handoff(), "hisui_rom_tools"), os.path.join(_handoff(), "galar_rom_tools")]
    import svcontent as _ct
    _names = {v.upper(): int(k) for k, v in json.load(open("assets/data/pokemon_names.json", encoding="utf-8")).items() if k.isdigit()}
    _norm = lambda s: "".join(c for c in str(s).upper() if c.isalnum())
    _names = {_norm(k): v for k, v in _names.items()}
    _dex = lambda n: _names.get(_norm(n)) or min([v for k, v in _names.items() if k.startswith(_norm(n))] or [0])   # ("mimikyu-disguised")
    table = {t["id"]: sorted((_dex(m["species"]), m["level"]) for m in t["team"]) for t in _ct.trainers()}
    ours = {}
    for k in PALDEA:
        for b in walk(T[k]):
            if b.get("team") and b.get("class") in ("GYM_LEADER", "ELITE_FOUR", "CHAMPION"):
                ours.setdefault(b["name"], []).append(sorted(zip(map(plain, b["team"]), b["levels"])))
    for who, tid in (("Katy", "gym_mushi_leader_01"), ("Brassius", "gym_kusa_leader_01"), ("Iono", "gym_denki_leader_01"), ("Kofu", "gym_mizu_leader_01"),
                     ("Larry", "gym_normal_leader_01"), ("Ryme", "gym_ghost_leader_01"), ("Tulip", "gym_esper_leader_01"), ("Grusha", "gym_koori_leader_01"),
                     ("Elite Four Rika", "e4_jimen_01"), ("Elite Four Poppy", "e4_hagane_01"), ("Elite Four Larry", "e4_hikou_01"),
                     ("Elite Four Hassel", "e4_dragon_01"), ("Top Champion Geeta", "chairperson_01")):
        check(table.get(tid) in ours.get(who, []), f"  {who}: {table.get(tid)}" + ("" if table.get(tid) in ours.get(who, []) else f" - ours {ours.get(who)}"))

# F13 (12-12): Blueberry's Club Room coaches each in their own look - none but Miriam in the school nurse's (Miriam's own sheet
# or the old stand-in kx_nurse), Raifort / Saguaro / Salvatore / Tyme on their own sheets, Clavell (Mr. Walksabout) on his own
_club = T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["club"]
_coach = {}
for _o in walk(_club["people"]):
    if isinstance(_o, dict) and _o.get("text") and _o.get("_look"):
        _coach.setdefault(_o["text"], set()).add(_o["_look"])
_nurse = set(_coach.get("Miriam", ())) | {"sheet:kx_nurse.png"}
_bad = sorted(k for k, v in _coach.items() if k != "Miriam" and v & _nurse)
check(_coach.get("Miriam") and not _bad, f"Club Room: only Miriam wears the school nurse's look {_bad}")
for _c in ("Raifort", "Saguaro", "Salvatore", "Tyme"):
    check(_coach.get(_c) == {"sheet:pd_%s.png" % _c.lower()}, f"Club Room: {_c} on their own sheet {sorted(_coach.get(_c, ()))}")
check(_coach.get("Clavell") == {"sheet:pd_clavell_scarlet.png", "sheet:pd_clavell_violet.png"}, f"Club Room: Clavell on his own sheets {sorted(_coach.get('Clavell', ()))}")

print("G1 (12-14): the mainland species that had no wild source, in Bulbapedia's areas at their weights")
_ad = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))
_G1 = {931: ("AREA_THREE", "EAST_ONE", "EAST_TWO", "EAST_THREE"), 957: ("AREA_TWO", "AREA_FIVE", "WEST_ONE", "EAST_TWO"),
       174: ("AREA_ONE", "AREA_TWO"), 96: ("AREA_ONE", "AREA_THREE"), 636: ("ASADO_DESERT",), 953: ("ASADO_DESERT",),
       975: ("CASSEROYA", "NORTH_ONE", "NORTH_THREE"), 707: ("GLASEADO", "SOUTH_SIX"), 442: ("GLASEADO", "SOCARRAT_TRAIL")}
for _pid, _areas in _G1.items():
    _miss = [a for a in _areas if str(_pid) not in _ad.get("PALDEA_%s_PERCENTAGES" % a, {})]
    check(not _miss, f"#{_pid} is wild in {', '.join(_areas)} {_miss}")
check(_ad["PALDEA_ASADO_DESERT_PERCENTAGES"].get("953") == 80 and _ad["PALDEA_AREA_ONE_PERCENTAGES"].get("174") == 60,
      "...at the area pages' own weights (Rellor 80, Igglybuff 60)")

print(f"\n##### {len(fails)} failures")
