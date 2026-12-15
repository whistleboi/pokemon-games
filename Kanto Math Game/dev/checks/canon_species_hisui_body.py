# Every Hisui species in one playthrough (12-02, Region Checklist; Jordan's dex rule: "all of that dex's mons must be
# available in the first playthrough somehow"). The Hisui dex is PLA's 242 (REGION_START.HISUI.dex_list, Hisuian forms by
# their own ids). Counted: every Hisui wild pool, outbreak pack, boss (and its variants), legend, gift, request meeting
# and collection prize on the walked maps, the starters, then everything those evolve into and hatch from.
#   bash dev/checks/run.sh canon_species_hisui
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
DEX = A["REGION_START"]["HISUI"]["dex_list"]
EV = json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8"))
N2I = dict(g.name_to_id)
I2N = {v: k for k, v in N2I.items()}
FORMS = A.get("FORM_MAP", {})   # ("2039": {"id": 58, "form": "hisuian", "name": "Hisuian Growlithe"})
have = set()


def add_pool(name):
    pool = A.get(name) if isinstance(name, str) else None
    for k in (pool or {}):
        for s in str(k).split("+"):
            if s.isdigit():
                have.add(int(s))


def ids_in(v):
    if isinstance(v, (int, str)) and str(v).isdigit():
        have.add(int(v))
    elif isinstance(v, list):
        for x in v:
            ids_in(x)


def scan(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("gift_pokemon", "meet", "species", "pokemon") and not isinstance(v, dict):
                ids_in(v)
            elif k in ("boss", "area_boss", "legend") and isinstance(v, dict):
                ids_in(v.get("id"))
                for var in v.get("variants") or []:
                    ids_in(var.get("id"))
            elif k == "mons" and isinstance(v, dict):   # (a distortion's Pokemon: HISUI_DISTORTIONS, hisui-2 12-02)
                for kk in v:
                    ids_in(kk)
            elif k in ("pack", "packs") or k.endswith("pool_percentages") or k.endswith("_POOL") or k.endswith("_pool"):
                if isinstance(v, str):
                    add_pool(v)
                else:
                    scan(v) if isinstance(v, dict) else ids_in(v)
            else:
                scan(v)
    elif isinstance(o, list):
        for v in o:
            scan(v)


hisui_keys = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "HISUI"]
for k in hisui_keys:
    scan(P[k])
    scan(T.get(k) or {})
for k, v in A.items():   # (Hisui's own tables: outbreak packs, the Unown, the Reverie...)
    if str(k).upper().startswith("HISUI_") and k not in P:
        scan(v)
have.update({722, 155, 501})   # (the three starters; Laventon keeps the other two)


def name_of(pid):
    return (FORMS.get(str(pid)) or {}).get("name") or I2N.get(pid, "")


for pid in list(have):   # (a form that isn't its own dex entry counts for its species: White-Striped Basculin 2059 -> 550)
    f = FORMS.get(str(pid)) or {}
    if f.get("id") in DEX and pid not in DEX:
        have.add(int(f["id"]))


def evo_key(pid):   # (the game's own key for a form: NAME_FORM - src/pokemon/evolution.py evolution_options)
    f = FORMS.get(str(pid)) or {}
    base = I2N.get(int(f["id"]), "") if f.get("id") else ""
    return "%s_%s" % (base, str(f.get("form", "")).upper()) if base and f.get("form") not in (None, "normal") else ""


changed = True
while changed:   # (evolutions forward; hatching back - by name, a Hisuian form by its own name)
    changed = False
    for pid in list(have):
        for nxt in EV.get(name_of(pid), []) or EV.get(evo_key(pid), []) or EV.get(I2N.get(pid, ""), []) or []:
            n = N2I.get(nxt) or next((int(s) for s, f in FORMS.items() if f.get("name") == nxt), None)
            if n and n not in have:
                have.add(n); changed = True
    for name, nxts in EV.items():
        me = N2I.get(name) or next((int(s) for s, f in FORMS.items() if f.get("name") == name), None)
        if me and me not in have and any((N2I.get(x) or next((int(s) for s, f in FORMS.items() if f.get("name") == x), None)) in have
                                         for x in nxts or []):
            have.add(me); changed = True
# (known gaps, 12-02 - hisui-2 builds them from the file, then takes each out of this list: water spawners (surfed on
#  Basculegion), tree spawners (Cherubi), the space-time distortions (wormhole_spawners: Porygon, Magnemite, Cranidos,
#  Shieldon...), and what they lead to)
KNOWN_GAPS = set()   # (all built 12-02, hisui-2: water pools surfed on Basculegion incl. White-Striped Basculin 2059 ->
#  Basculegion; Cherubi's spawner; the space-time distortions - Porygon, Magnemite, Cranidos, Shieldon, Sneasel / Weavile)
gaps = [p for p in DEX if p not in have and p in KNOWN_GAPS]
missing = [p for p in DEX if p not in have and p not in KNOWN_GAPS]
print("   (known gaps, to build: %s)" % [(p, name_of(p)) for p in gaps])
check(not [p for p in KNOWN_GAPS if p in have], "known gaps list up to date (built ones taken out: %s)" % [p for p in KNOWN_GAPS if p in have])
check(not missing, f"all {len(DEX)} of the Hisui dex obtainable in one playthrough (missing {[(p, name_of(p)) for p in missing]})")
print(f"##### {len(fails)} failures")
