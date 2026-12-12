# Every Paldea species in one playthrough (F14, 12-12; the region checklist's dex line, Jordan's dex rule: "all of that
# dex's mons must be available in the first playthrough somehow"). The Paldea dex is REGION_START.PALDEA: dex_range
# 906-1025 (Gen 9's own). Counted for Scarlet and for Violet, each one playthrough: every wild table the walked places
# name (each swapped for the version's own by "version_pools", the early visit's, the Terarium's upgraded biomes), the
# rods' and surf's pools, the Tera Raid crystals, gifts, trades, the legends and fixed catches on the walked maps, then
# everything those evolve into and hatch from. Made from canon_species_galar.
#   bash dev/checks/run.sh canon_species_paldea
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_RS = A["REGION_START"]["PALDEA"]
DEX = list(range(_RS["dex_range"][0], _RS["dex_range"][1] + 1)) + list(_RS.get("dex_extra") or [])
EV = json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8"))
N2I = dict(g.name_to_id)
I2N = {v: k for k, v in N2I.items()}
I2N.update({int(k): v.upper() for k, v in json.load(open("assets/data/pokemon_names.json", encoding="utf-8")).items() if k.isdigit()})
SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
BASE = {int(k): int(v["form_of"]) for k, v in SD.items() if k.isdigit() and isinstance(v, dict) and v.get("form_of")}
RAID = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))["MAX_RAID"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]
from src.pokemon import evolution as _E   # noqa: E402
story.enter_region("PALDEA")
story.story_flags.update({"beat_paldea_champion": True, "pd_champion": True, "starter_paldea": 906})
story.current_area_key = "PALDEA_AREA_TWO"
_TEXT = json.dumps([P[k] for k in PALDEA]) + json.dumps([T[k] for k in PALDEA])   # (an item Paldea gives, sells or hides)
NO_ITEM = []   # (evolutions left out: their item is nowhere in Paldea)


def pid(x):
    s = str(x).split("-")[0].split("+")[0]
    return int(s) if s.isdigit() else None


_EVO = {}


def evolves(n):
    """The ids n evolves into by the game's own rules (src/pokemon/evolution.py)."""
    if n not in _EVO:
        out = []
        try:
            for e, t, r in _E.evolution_options(g, mk(n)):
                item = (r or {}).get("item")
                if item and f'"{item}' not in _TEXT:
                    NO_ITEM.append((I2N.get(BASE.get(n, n)), e, item))
                    continue
                out.append(t)
        except Exception:
            pass
        _EVO[n] = out
    return _EVO[n]


def obtainable(side):
    have, where = set(), {}
    other = "world:paldea_story:" + ("violet" if side == "SCARLET" else "scarlet")

    def add(x, why):
        n = pid(x)
        if n:
            have.add(n)
            where.setdefault(n, why)

    def pool(name, area, why):
        a = P.get(area) or {}
        names = [name] + [v[name] for v in ((a.get("early") or {}).get("pools") or {},) if name in v]
        for n in [((a.get("version_pools") or {}).get(side) or {}).get(n, n) for n in names]:
            for k in (A.get(n) or {}) if isinstance(n, str) else ():
                if k != "_comment":
                    add(k, f"{area}: {n}")

    def scan(o, area):
        if isinstance(o, dict):
            if any(other in str(c) for c in (o.get("condition") or [])):
                return   # (the other version's)
            for k, v in o.items():
                if k in ("gift_pokemon", "gift_egg", "wild_fixed") and v is not None:
                    for x in (v[:1] if k == "wild_fixed" else v) if isinstance(v, list) else [v]:
                        add(x, f"{area}: {k}")
                elif k == "trade" and isinstance(v, dict) and v.get("give") is not None:
                    add(v["give"], f"{area}: trade")
                elif k in ("boss", "area_boss", "legend", "houndoom") and isinstance(v, dict) and v.get("id") is not None:
                    add(v["id"], f"{area}: {k}")
                elif k == "raid" and isinstance(v, list):   # (Area Zero's event crystals: src/world/paldea_others.py)
                    add(v[1], f"{area}: its own crystal")
                elif k == "gives" and o.get("starters"):    # (Clavell's other two, after the title)
                    for x in v:
                        add(x, "Clavell's starters")
                elif k == "wild" and isinstance(v, list):
                    for r in v:
                        if isinstance(r, list) and r:
                            add(r[0], f"{area}: wild")
                elif k == "version_pools":
                    continue
                elif isinstance(v, str) and (k.lower().endswith("pool_percentages") or v.endswith("_PERCENTAGES")):
                    pool(v, area, k)
                else:
                    scan(v, area)
        elif isinstance(o, list):
            for v in o:
                scan(v, area)

    for area in PALDEA:
        scan(P[area], area)
        scan(T[area], area)
        for k in (P[area].get("version_pools") or {}).get(side) or {}:
            pool(k, area, "version pool")
    for rk in [x for x in A if x.startswith("PALDEA_") and "_ROD_" in x and x.endswith("PERCENTAGES")]:
        for k in A[rk]:
            add(k, rk)
    for stars in ((RAID.get("version_dens") or {}).get(side) or RAID.get("dens") or {}).values():
        for k in stars:
            add(k, "a Tera Raid crystal")
    for n in _RS["starters"]:   # (Director Clavell's three: the one you leave is Nemona's; all three hatch or raid)
        if n == 906:
            add(n, "Clavell's starters")
    changed = True
    while changed:   # (evolutions forward; hatching back)
        changed = False
        for p in list(have):
            for n in evolves(p):
                if n not in have:
                    have.add(n); where.setdefault(n, f"evolves from {I2N.get(BASE.get(p, p))}"); changed = True
        plain = {BASE.get(x, x) for x in have}
        for name, nxts in EV.items():
            b = N2I.get(name)
            if b and b not in have and isinstance(nxts, list) and any(N2I.get(str(x).split("_")[0].upper()) in plain for x in nxts):
                have.add(b); where.setdefault(b, "hatched"); changed = True
    return {BASE.get(x, x) for x in have} | have, where


for side in ("SCARLET", "VIOLET"):
    print(f"{side.title()}: the whole Paldea dex")
    story.story_flags["paldea_version"] = side
    _EVO.clear()
    have, where = obtainable(side)
    missing = [p for p in DEX if p not in have]
    check(not missing, f"{side}: all {len(DEX)} of the Paldea dex obtainable in one playthrough (missing {[(p, I2N.get(p)) for p in missing]})")
    raids = sorted(p for p in DEX if where.get(p) == "a Tera Raid crystal")
    print(f"   (only from Tera Raids: {[I2N.get(p) for p in raids]})")
print(f"   (evolutions whose item Paldea doesn't have: {sorted(set(NO_ITEM), key=str)[:12]})")

print(f"\n##### {len(fails)} failures")
