# Paldea's Pokemon Centers and shops (F14, 12-12; the region checklist's "Centers / Marts"): Scarlet's Centers are open-air
# stands, so each nurse the file places (pokecen_woman in paldea_geo.json) has ours beside it, healing, with a shop at the
# same stand; the shops' own shelves open and every item on them can be bought. Reads the data; no maps walked.
#   bash dev/checks/run.sh paldea_centers
import ast
import json
import re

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


GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))


def key_of(place):
    k = {"POCO_PATH": "PALDEA_ROUTE_1", "MESAGOZA_PLAZA": "PALDEA_MESAGOZA", "KITAKAMI_ROAD": "KITAKAMI"}.get(place)
    return k or (place if place in T else "PALDEA_" + place)


def people(m):
    ns = [(x, y) for y, row in enumerate(m["art"]) for x, c in enumerate(row) if c == "N"]
    return list(zip(ns, m.get("people") or []))


def near(a, b, d):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= d


print("1) every Center the file stands")
n, bad = 0, []
for place, e in GEO.items():
    nurses = [(p["x"], p["y"]) for p in e.get("people") or [] if p["name"] == "pokecen_woman"]
    if not nurses or key_of(place) not in T:
        continue
    ps = people(T[key_of(place)])
    heal = [at for at, p in ps if any(d.get("action") == "HEAL" for d in walk(p))]
    shop = [at for at, p in ps if any(d.get("action") == "SHOP" for d in walk(p))]
    for at in nurses:
        n += 1
        if not any(near(at, h, 4) for h in heal) or not any(near(at, s, 6) for s in shop):
            bad.append((place, at))
check(n >= 35 and not bad, f"{n} Centers, each with its nurse and its shop beside her ({bad or 'all'})")

print("2) the shops with a shelf of their own")
from src.states.systems.mart import PokeMartState   # noqa: E402
story.enter_region("PALDEA")
story.story_flags.update({"paldea_version": "SCARLET", "starter_paldea": 906, "beat_paldea_champion": True, "pd_champion": True})
story.badges["PALDEA"] = ["BUG", "GRASS", "ELECTRIC", "WATER", "NORMAL", "GHOST", "PSYCHIC", "ICE"]
seen = {}
for k in PALDEA:
    for d in walk(T[k]):
        st = d.get("stock")
        if isinstance(st, list) and st:
            seen.setdefault(tuple(map(str, st)), k)
wrong = {}
for stock, k in seen.items():
    story.current_area_key = k
    m = PokeMartState(g, g.current_state, stock=list(stock))
    items = m._shop_items()
    for s in stock:
        it, pr = s.split("@")[0].partition("$")[::2]   # ("ITEM$price@what it waits for")
        if it not in items and not it.startswith("TM"):   # (a TM a tutor sells is off the shelf: Jordan 11-19)
            wrong.setdefault(k, []).append(it)
        elif it in items and pr.isdigit() and m._price(it) != int(pr):
            wrong.setdefault(k, []).append((it, m._price(it), int(pr)))
check(len(seen) >= 3 and not wrong, f"{len(seen)} shelves of their own, every item for sale at its price ({wrong or 'all'})")

print(f"\n##### {len(fails)} failures")
