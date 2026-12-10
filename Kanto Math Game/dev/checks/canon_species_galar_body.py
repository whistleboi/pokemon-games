# Every Galar species in one playthrough (12-07, Region Checklist; Jordan's dex rule: "all of that dex's mons must be
# available in the first playthrough somehow"). The Galar dex is REGION_START.GALAR: dex_range 810-898 (Gen 8's own) +
# dex_extra. Counted, for each side (Sword and Shield: one playthrough is one version) - every Galar wild table the
# walked places name (each swapped for the side's own by "version_pools", and the early visit's), the rods' and surf's
# pools, the Max Raid dens, the Max Lair's paths and legends, gifts, trades, bosses, fixed wild battles and catches on the
# walked maps, then everything those evolve into and hatch from.
#   bash dev/checks/run.sh canon_species_galar
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_RS = A["REGION_START"]["GALAR"]
DEX = list(range(_RS["dex_range"][0], _RS["dex_range"][1] + 1)) + list(_RS.get("dex_extra") or [])
EV = json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8"))
N2I = dict(g.name_to_id)
I2N = {v: k for k, v in N2I.items()}
I2N.update({int(k): v.upper() for k, v in json.load(open("assets/data/pokemon_names.json", encoding="utf-8")).items() if k.isdigit()})
SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
BASE = {int(k): int(v["form_of"]) for k, v in SD.items() if k.isdigit() and isinstance(v, dict) and v.get("form_of")}
LAIR = json.load(open("assets/data/galar_max_lair.json", encoding="utf-8"))
from src.states.overworld.town_kanto import KantoTown as _KT   # noqa: E402
FOSSILS = _KT.FOSSIL_COMBOS
from src.world import galar_dig as _DIG   # noqa: E402
GALAR = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "GALAR"]


def pid(x):
    """A table's key or an event's id -> its id ("133-gmax" -> 133; a form keeps its own: Galarian Mr. Mime 2026)."""
    s = str(x).split("-")[0].split("+")[0]
    return int(s) if s.isdigit() else None


from src.pokemon import evolution as _E   # noqa: E402
story.starting_region = "GALAR"
story.enter_region("GALAR")
story.story_flags["beat_galar_champion"] = True   # (every evolution the region allows)
story.current_area_key = "POSTWICK"
_GTEXT = json.dumps([P[k] for k in GALAR]) + json.dumps([T[k] for k in GALAR if k in T])   # (an item Galar gives, sells or hides)
NO_ITEM = []   # (evolutions left out: their item is nowhere in Galar)
DEPT = [k for k in GALAR if P[k].get("department_store")]   # (src/states/systems/mart.py: a department store sells every
SOLD = set(g.loader.evolution_map.get("EVOLUTION_ITEMS", {}))   #  evolution item in EVOLUTION_ITEMS)
GFORM = {}   # (species -> its Galarian form's id: an evolution into "LINOONE_GALARIAN" gives 2033)
for _k, _b in BASE.items():
    if 2001 <= _k <= 2100:
        try:
            if mk(_k).form == "galarian":
                GFORM.setdefault(_b, _k)
        except Exception:
            pass
_EVO = {}


def evolves(n):
    """The ids n evolves into, by the game's own rules (src/pokemon/evolution.py: forms, items, counters)."""
    if n not in _EVO:
        try:
            out = []
            for e, t, r in _E.evolution_options(g, mk(n)):
                item = (r or {}).get("item")
                if item and f'"{item}"' not in _GTEXT and not (DEPT and item in SOLD):
                    NO_ITEM.append((I2N.get(BASE.get(n, n)), e, item))
                    continue
                out.append(GFORM.get(t, t) if e.endswith("_GALARIAN") else t)
            _EVO[n] = out
        except Exception:
            _EVO[n] = []
    return _EVO[n]


def obtainable(side):
    have, where, halves = set(), {}, {}

    def add(x, why):
        n = pid(x)
        if n:
            have.add(n)
            where.setdefault(n, why)

    def pool(name, area, why):
        a = P.get(area) or {}
        names = [name]
        e = a.get("early") or {}
        if name in (e.get("pools") or {}):
            names.append(e["pools"][name])
        names = [((a.get("version_pools") or {}).get(side) or {}).get(n, n) for n in names]
        for n in names:
            for k in (A.get(n) or {}) if isinstance(n, str) else ():
                if k != "_comment":
                    add(k, f"{area}: {n}")

    other = "version_sword" if side == "SHIELD" else "version_shield"

    def scan(o, area):
        if isinstance(o, dict):
            if any(other in str(c) for c in (o.get("condition") or [])):
                return   # (the other version's: Stow-on-Side's fossil man, the ice cream seller's trade...)
            for k, v in o.items():
                if k == "gift_item" and isinstance(v, dict):
                    for it, n in v.items():
                        if str(it).startswith("FOSSILIZED_"):
                            halves[it] = halves.get(it, 0) + int(n or 1)
                elif k == "hidden" and isinstance(v, dict):
                    for it in v.values():
                        if str(it).startswith("FOSSILIZED_"):
                            halves[it] = halves.get(it, 0) + 1
                if k in ("gift_pokemon", "wild_fixed") and v is not None:
                    add(v[0] if isinstance(v, list) else v, f"{area}: {k}")
                elif k == "evolve" and isinstance(v, dict):   # (an event that evolves one: Kubfu's scroll -> Urshifu)
                    for t in v.values():
                        add(t, f"{area}: evolve")
                elif k == "trade" and isinstance(v, dict) and v.get("give") is not None:
                    add(v["give"], f"{area}: trade")
                elif k in ("boss", "area_boss", "legend") and isinstance(v, dict) and v.get("id") is not None:
                    add(v["id"], f"{area}: {k}")
                elif k == "max_raid_den" and isinstance(v, dict):
                    for stars in v.values():
                        for s in (stars or {}):
                            add(s, f"{area}: Max Raid den")
                elif k == "version_dens" and isinstance(v, dict):   # (a side's own den tables: Shield's Stonjourner, 12-07)
                    for stars in (v.get(side) or {}).values():
                        for s in (stars or {}):
                            add(s, f"{area}: {side.title()}'s Max Raid den")
                elif k == "world" and v == "galar_dig":   # (the Digging Duo: a dig for money, again and again -
                    for it in _DIG.DIG:                   #  src/world/galar_dig.py; Jordan 12-07)
                        if it.startswith("FOSSILIZED_"):
                            halves[it] = halves.get(it, 0) + 99
                elif k == "wild" and isinstance(v, list):
                    for r in v:
                        if isinstance(r, list) and r:
                            add(r[0], f"{area}: wild")
                elif k == "version_pools":
                    continue
                elif isinstance(v, str) and (k.endswith("pool_percentages") or k.endswith("_POOL") or k.endswith("_pool")
                                             or k.endswith("_PERCENTAGES")):
                    pool(v, area, k)
                else:
                    scan(v, area)
        elif isinstance(o, list):
            for v in o:
                scan(v, area)

    for area in GALAR:
        scan(P[area], area)
        if area in T:
            scan(T[area], area)
        for k in (P[area].get("version_pools") or {}).get(side) or {}:   # (rods / surf pools a side swaps in)
            pool(k, area, "version pool")
    for rk in [x for x in A if ("ROD" in x or "SURF" in x) and x.endswith("PERCENTAGES") and not x.endswith(("_SWORD_PERCENTAGES", "_SHIELD_PERCENTAGES"))]:
        sided = rk.replace("_PERCENTAGES", f"_{side}_PERCENTAGES")
        for k in A.get(sided if sided in A else rk) or {}:
            add(k, rk)
    for r in (LAIR.get("pool") or []) + (LAIR.get("legends") or []):
        add(r.get("id") if isinstance(r, dict) else r, "the Max Lair")
    for (top, bottom), n in FOSSILS.items():   # (Cara Liss on Route 6 joins a top and a bottom half)
        if halves.get(top) and halves.get(bottom):
            add(n, f"Cara Liss: {top} + {bottom}")
    for n in (810, 813, 816):   # (Leon's three; Hop takes the one that beats yours)
        add(n, "Leon's starters")
    changed = True
    while changed:   # (evolutions forward; hatching back: the Nursery)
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
    return {BASE.get(x, x) for x in have} | have, where, halves


# Known gaps waiting on Galar's decision (12-07): skipped and printed, so any new gap still fails. Drop each as it is filled.
# (12-07, Jordan: none now - Shield's Stonjourner from its Wild Area North dens, Sword's second Drake from the Digging Duo)
KNOWN_GAPS = {}

for side in ("SHIELD", "SWORD"):
    print(f"{side.title()}: the whole Galar dex")
    have, where, halves = obtainable(side)
    missing = [p for p in DEX if p not in have]
    for p in [p for p in missing if (side, p) in KNOWN_GAPS]:
        print(f"   known gap (waiting on Galar): {side} {I2N.get(p)} - {KNOWN_GAPS[(side, p)]}")
        missing.remove(p)
    check(not missing, f"{side}: all {len(DEX)} of the Galar dex obtainable in one playthrough (missing {[(p, I2N.get(p)) for p in missing]})")
    only = [(pair, n) for pair, n in FOSSILS.items() if str(where.get(n, "")).startswith("Cara")]   # (the fossil Pokemon nothing else gives)
    need = {}
    for (top, bottom), _n in only:
        need[top] = need.get(top, 0) + 1
        need[bottom] = need.get(bottom, 0) + 1
    short = {h: (k, halves.get(h, 0)) for h, k in need.items() if halves.get(h, 0) < k}
    for h in [h for h in short if (side, h) in KNOWN_GAPS]:
        print(f"   known gap (waiting on Galar): {side} {h} {short.pop(h)} - {KNOWN_GAPS[(side, h)]}")
    check(not short, f"{side}: enough fossil halves for every fossil Pokemon only Cara Liss gives ({[I2N.get(n) for _p, n in only]}; "
                     f"have {dict(sorted(halves.items()))}; short {short})")

print("Shield's Stonjourner and the Digging Duo (12-07)")
import random as _rnd   # noqa: E402
from src.states.overworld.route_encounters import RouteEncounters as _RE   # noqa: E402


class _Den:   # (just enough of a walked map's state to roll its den)
    roll_raid = _RE.roll_raid
    _raid_next = None

    def __init__(self, area, star):
        self.area_data, self.game, self._star = P[area], g, star

    def _roll_raid_star(self):
        return self._star


_got = {}
for _side in ("SHIELD", "SWORD"):
    story.story_flags["galar_version"] = _side
    _got[_side] = set()
    for _ in range(400):
        _d = _Den("WILD_AREA_NORTH", _rnd.choice((4, 5)))
        _got[_side].add(_d.roll_raid()[1])
check("874" in _got["SHIELD"] and "874" not in _got["SWORD"], f"the Wild Area North's 4-5 star dens raise Stonjourner in Shield only ({sorted(_got['SHIELD'])})")
_dig = [q for q in T["WILD_AREA_NORTH"]["people"] if isinstance(q, dict) and (q.get("event") or {}).get("world") == "galar_dig"]
check(sorted(q["event"]["brother"] for q in _dig) == ["skill", "stamina"], "Bridge Field's Digging Duo dig: the Skill brother and the Stamina brother")
_haul = [it for b in ("skill", "stamina") for _ in range(300) for it in _DIG.haul(b)]
check({"FOSSILIZED_BIRD", "FOSSILIZED_FISH", "FOSSILIZED_DRAKE", "FOSSILIZED_DINO"} <= set(_haul), "a dig turns up all four fossils")
_n = {b: [len(_DIG.haul(b)) for _ in range(300)] for b in ("skill", "stamina")}
check(set(_n["stamina"]) == {2, 3} and min(_n["skill"]) == 1 and max(_n["skill"]) >= 4, f"the Stamina brother finds 2-3 a dig, the Skill brother 1 to a big haul ({min(_n['skill'])}-{max(_n['skill'])})")
print(f"##### {len(fails)} failures")
