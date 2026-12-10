# Galar's Pokemon Centers (12-07, Region Checklist "Centers / Marts from one builder, each town's own people"): each walked
# Center room is Shield's own (galar_geo.json), and its people are the file's - the nurse, the clerk (the big cities' two:
# the second with that Center's own shelf, Bulbapedia's prices), Hammerlocke's BP exchange, the townsfolk at their spots.
# Built by dev/builders/town_maps/galar_centers.py (run from galar.py). Reads the data and opens the shops; no maps walked.
#   bash dev/checks/run.sh galar_centers
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


GEO = json.load(open("dev/builders/town_maps/galar_geo.json", encoding="utf-8"))
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
TOWN = {"WEDGEHURST": "WEDGEHURST", "MOTOSTOKE": "MOTOSTOKE", "TURFFIELD": "TURFFIELD", "HULBURY": "HULBURY",
        "HAMMERLOCKE": "HAMMERLOCKE", "STOW": "STOW_ON_SIDE", "BALLONLEA": "BALLONLEA", "CIRCHESTER": "CIRCHESTER",
        "SPIKEMUTH": "SPIKEMUTH", "WYNDON": "WYNDON"}
_src = open("dev/builders/town_maps/galar.py", encoding="utf-8").read()
import re as _re
LOOKED = set(_re.findall(r'"(tr\d+_\d+_\w+)": "sheet:', _src))   # (the file's looks with a sheet today: STAND_INS)
CENTERS = sorted(k for k in GEO if k.endswith("_CENTER") or _re.search(r"_CENTER_\d$", k))


def room_of(key):
    town = TOWN[key.split("_")[0]]
    rn = "center" + ("_" + key.rsplit("_", 1)[1] if key[-1].isdigit() else "")
    return town, rn, T[town]["rooms"][rn]


def people(r):
    """(x, y, option) for everyone standing in a room (an option list: a spot with story variants)."""
    ns = sorted((b, a) for b, row in enumerate(r["art"]) for a, c in enumerate(row) if c == "N")
    return [(x, y, p) for (y, x), p in zip(ns, r["people"])]


def opts(p):
    return p if isinstance(p, list) else [p]


print("1) every Center from Shield's file is a walked room")
check(len(CENTERS) == 14 and all(room_of(k) for k in CENTERS), f"{len(CENTERS)} Centers: {[room_of(k)[:2] for k in CENTERS]}")

print("2) each Center's nurse and clerks, as the file has them")
shelves = {}
for k in CENTERS:
    town, rn, r = room_of(k)
    ps = people(r)
    nurse = [p for _x, _y, p in ps if any(o.get("action") == "HEAL" for o in opts(p))]
    shops = [o for _x, _y, p in ps for o in opts(p) if o.get("action") == "SHOP" or (o.get("event") or {}).get("stock")]
    file_shops = [p for p in GEO[k]["people"] if "SHOP" in p["name"]]
    check(len(nurse) == 1 and len(shops) == len(file_shops),
          f"{town} {rn}: a nurse, {len(shops)} clerk(s) (the file's {len(file_shops)})")
    for o in shops:
        if (o.get("event") or {}).get("stock"):
            shelves[(town, rn)] = o["event"]["stock"]

print("3) the second clerks' own shelves (Bulbapedia's town pages)")
from src.states.systems.mart import PokeMartState   # noqa: E402
from src.pokemon import tms as _tms   # noqa: E402
story.starting_region = "GALAR"
story.enter_region("GALAR")
story.current_area_key = "WYNDON"
from src.pokemon import tutors as _tut   # noqa: E402
TUTOR_ONLY = _tut.tutor_tms(g)   # (Jordan 11-19: a TM a tutor in this region teaches is sold by that tutor only)
check(len(shelves) == 7, f"7 Centers with a second clerk's shelf ({sorted(shelves)})")
for (town, rn), stock in sorted(shelves.items()):
    m = PokeMartState(g, g.current_state, stock=list(stock))
    items = m._shop_items()
    want = {s.split("$")[0]: int(s.split("$")[1]) for s in stock}
    bad = [i for i in want if i not in TUTOR_ONLY and (i not in items or m._price(i) != want[i])]
    tm_ok = all(_tms.move_of(g, i) for i in want if _tms.is_tm(i))
    check(not bad and tm_ok, f"{town} {rn}: {len(items)} on the shelf at the game's prices "
                             f"({', '.join(_tms.label(g, i) if _tms.is_tm(i) else i for i in list(want)[:3])}...; wrong {bad})")
_tu = sorted({s.split("$")[0] for st in shelves.values() for s in st} & set(TUTOR_ONLY))
print(f"   (on a shelf but sold by Galar's tutors instead, Jordan 11-19: {[_tms.label(g, i) for i in _tu]})")
_mo = shelves.get(("MOTOSTOKE", "center"), [])
check("HEAL_BALL$300" in _mo and "NET_BALL$1000" in _mo, "Motostoke's lower Center: Heal Balls at 300, Net Balls at 1,000")
_wy = shelves.get(("WYNDON", "center_2"), [])
check(any(_tms.move_of(g, s.split("$")[0]) == "HYPER-BEAM" and s.endswith("$50000") for s in _wy),
      "Wyndon's north Center: Hyper Beam's TM at 50,000")

print("4) Hammerlocke's BP exchange")
from src.world import battle_points as _bp   # noqa: E402
_hl = [o for _x, _y, p in people(T["HAMMERLOCKE"]["rooms"]["center_2"]) for o in opts(p) if o.get("action") == "BP_SHOP"]
_name, _goods = _bp.SHOPS.get("swsh_hammerlocke", ("", []))
check(len(_hl) == 1 and _hl[0].get("shop") == "swsh_hammerlocke" and ("RARE_CANDY", 20) in _goods and len(_goods) == 21,
      f"the middle Center's League Staff trades BP: {_name} ({len(_goods)} goods)")

print("5) the townsfolk where the file stands them")
missing, waiting = [], []
for k in CENTERS:
    town, rn, r = room_of(k)
    spots = [(x, y) for x, y, _p in people(r)]
    for p in GEO[k]["people"]:
        if p["look"].startswith("ob") or p["name"].endswith(("_RIVAL", "_ASSISTANT")):
            continue   # (a cash machine; Hop and Sonia stand where the story puts them)
        if any(abs(p["x"] - a) + abs(p["y"] - b) <= 2 for a, b in spots):
            continue
        (missing if p["look"] in LOOKED else waiting).append(f"{town} {rn}: {p['name'].split('_', 3)[-1]} ({p['look']})")
check(not missing, f"everyone with a look today stands at their spot (missing {missing})")
print(f"   (waiting for their sheets, not placed yet: {len(waiting)} - {waiting})")

print(f"##### {len(fails)} failures")
