# Every Alola species in one playthrough (12-01, Region Checklist; Jordan's dex rule: "all of that dex's mons must be
# available in the first playthrough somehow"). The Alola dex is REGION_START.ALOLA: dex_range 722-809 + dex_extra (the Alolan forms); Meltan / Melmetal (not in USUM)
# from Kukui's Mystery Box once you're Champion (Jordan 12-01). Counted: every
# Alola wild table (day / night / sides / SOS / rods / surf), the rooms' own tables, gifts, bosses and story battles' wild
# Pokemon on the walked maps, then everything those evolve into and hatch from.
#   bash dev/checks/run.sh canon_species_alola
import json
from src.states.overworld import CityState, PlayState   # noqa: F401

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.starting_region = "ALOLA"
flags = story.story_flags
A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


print("2) the whole Alola dex")
_RS = A["REGION_START"]["ALOLA"]
DEX = list(range(_RS["dex_range"][0], _RS["dex_range"][1] + 1)) + list(_RS.get("dex_extra") or [])   # (Gen 7's own + the Alolan forms)
EV = json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8"))
N2I = dict(g.name_to_id)
I2N = {v: k for k, v in N2I.items()}
I2N.update({int(k): v.upper() for k, v in json.load(open("assets/data/pokemon_names.json", encoding="utf-8")).items() if k.isdigit()})   # (the evolution file's own names: TYPE-NULL, not the name map's "TYPE")
have = set()


def add_pool(name):
    pool = A.get(name) if isinstance(name, str) else None
    for k in (pool or {}):
        for s in str(k).split("+"):
            if s.isdigit():
                have.add(int(s))


def scan(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("gift_pokemon",) and str(v).isdigit():
                have.add(int(v))
            elif k in ("boss", "area_boss", "legend") and isinstance(v, dict) and str(v.get("id", "")).isdigit():
                have.add(int(v["id"]))
            elif k == "beast_hunt" and isinstance(v, list):   # (the Ultra Beasts: walked up to where they were sighted - src/world/beast_hunt.py)
                have.update(int(r["id"]) for r in v if isinstance(r, dict) and str(r.get("id", "")).isdigit())
            elif k == "wild" and isinstance(v, list):
                have.update(int(r[0]) for r in v if isinstance(r, list) and r)
            elif k == "wild_tables" and isinstance(v, dict):
                for kinds in v.values():
                    for rows in (kinds or {}).values():
                        have.update(int(r[0]) for r in rows if r)
            elif k.endswith("pool_percentages") or k.endswith("_POOL") or k.endswith("_pool"):
                add_pool(v)
            else:
                scan(v)
    elif isinstance(o, list):
        for v in o:
            scan(v)


for k, a in P.items():
    if isinstance(a, dict) and str(a.get("region", "")).upper() == "ALOLA":
        scan(a)
        for rk in [x for x in A if x.startswith("ALOLA_") and ("ROD" in x or "SURF" in x)]:
            add_pool(rk)
for k, m in T.items():
    if str((P.get(k) or {}).get("region", "")).upper() == "ALOLA":
        scan(m)
have.update({722, 725, 728})   # (the Alola starters: Kukui's three)
changed = True
while changed:   # (evolutions forward; hatching back: the Day Care)
    changed = False
    for pid in list(have):
        for nxt in EV.get(I2N.get(pid, ""), []) or []:
            n = N2I.get(nxt)
            if n and n not in have:
                have.add(n); changed = True
    for name, nxts in EV.items():
        if N2I.get(name) and N2I[name] not in have and any(N2I.get(x) in have for x in nxts or []):
            have.add(N2I[name]); changed = True
SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
FORM = {}   # (base species -> its Alolan form: species_data's form_of, Alola's 2001-2020)
for k, v in SD.items():
    if k.isdigit() and 2001 <= int(k) <= 2020 and isinstance(v, dict) and v.get("form_of"):
        FORM.setdefault(int(v["form_of"]), int(k))
BASE = {f: b for b, f in FORM.items()}
from src.pokemon.evolution import ALOLA_EVOLVES   # (Pikachu, Exeggcute, Cubone evolve Alolan in Alola)
changed = True
while changed:   # (an Alolan form evolves into its Alolan form: Sandshrew -> Sandslash, Grimer -> Muk... as the game keys them)
    changed = False
    for pid in list(have):
        base = BASE.get(pid, pid if pid in FORM and False else None)
        src = BASE.get(pid)
        for nxt in (EV.get(I2N.get(src, ""), []) or []) if src else []:
            n = N2I.get(nxt.split("_")[0].upper())
            if n and FORM.get(n) and FORM[n] not in have:
                have.add(FORM[n]); changed = True
        for nxt in EV.get(I2N.get(pid, ""), []) or []:
            n = N2I.get(nxt.split("_")[0].upper())
            if n in ALOLA_EVOLVES and FORM.get(n) and FORM[n] not in have:
                have.add(FORM[n]); changed = True
missing = [p for p in DEX if p not in have]
check(not missing, f"all {len(DEX)} of the Alola dex obtainable in one playthrough (missing {[(p, I2N.get(p)) for p in missing]})")

print(f"##### {len(fails)} failures")
