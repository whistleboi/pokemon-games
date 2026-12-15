# Kalos's content against Pokemon X's file (11-30, Region Checklist "canon content checker"): on every walked place, zone by
# zone, each of X's item balls (what it holds), hidden items (what, on which tile, reachable) and standing trainers (team
# and levels). The checker is
# kanto_handoff/kalos_map_tools/xcanon.py, reading X's content from its out/canon/kalos_x.json (made by "xcanon.py <X .cci>
# export" with the game file); agreed differences are kalos.py's NO_BALL and xcanon_decisions.json beside the checker.
# It reads the game's data and runs the map builder only. It also writes kalos_check/CANON.md. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_canon
import contextlib as _cl
import importlib.util as _u
import io as _io
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_tools = os.path.join(_handoff(), "kalos_map_tools")
check(os.path.isfile(os.path.join(_tools, "xcanon.py")) and os.path.isfile(os.path.join(_tools, "out", "canon", "kalos_x.json")),
      f"the checker and X's content are in the handoff folder ({_tools}; make out/canon with xcanon.py <X .cci> export)")
_spec = _u.spec_from_file_location("xcanon", os.path.join(_tools, "xcanon.py"))
K = _u.module_from_spec(_spec)
_spec.loader.exec_module(K)

print("1) X's content the checker reads")
_c = json.load(open(K.CANON, encoding="utf-8"))
_nb = sum(len(z["balls"]) for z in _c["zones"].values())
_nt = sum(len(z["trainers"]) for z in _c["zones"].values())
check(_nb >= 180 and _nt >= 220, f"X's item balls ({_nb}) and standing trainers ({_nt}) in {len(_c['zones'])} zones")
_nh = sum(len(z.get("hidden") or []) for z in _c["zones"].values())
check(_nh == 151, f"X's hidden items, all {_nh} (its program's table, xhidden.py)")
_pp = [h for h in _c["zones"].get("272", {}).get("hidden", []) if h[2] == "POWER_PLANT_PASS"]
check(len(_pp) == 1, f"a known one reads right: Route 13's hidden Power Plant Pass ({_pp})")
_sch = _c["trainers"].get("49") or {}
check(_sch.get("team") == [511, 513, 515] and _sch.get("levels") == [3, 3, 3],
      f"a known one reads right: Route 3's Schoolboy Brighton, Pansage / Pansear / Panpour Lv. 3 ({_sch})")

print("2) every walked zone against X")
_out = _io.StringIO()
with _cl.redirect_stdout(_out):
    gaps, agreed, met, ours, unwalked = K.audit()
for kind, z, keys, what, _call in gaps:
    check(False, f"zone {z} {'/'.join(keys)}: [{kind}] {what}")
for z in sorted(ours, key=int):
    if z in _c["zones"] and not any(g[1] == z for g in gaps):
        n = len(_c["zones"][z]["balls"]) + len(_c["zones"][z]["trainers"])
        a = sum(1 for x in agreed if x[1] == z)
        print(f"   ok  zone {z} {'/'.join(ours[z]['keys'])}: as X ({n} balls and trainers" + (f", {a} agreed differences)" if a else ")"))
check(not unwalked, f"every X zone with balls or trainers has a map of ours ({unwalked})")
check(met >= 530, f"{met} of X's balls and trainers met, {len(agreed)} agreed differences, {len(gaps)} differences")
for kind, z, keys, what, call in agreed:
    print(f"   ..  agreed: zone {z} {'/'.join(keys)} [{kind}] {what} - {call}")

_md = os.path.join(_handoff(), "kalos_check", "CANON.md")
K.write_md(_md)
check(os.path.isfile(_md), f"the report: {_md}")

# Land and sea (Jordan 12-06: "swimming trainers and pokemon cannot be on land, and vice versa"; the shared scan,
# dev/checks/land_sea_lib.py). X's Swimmers are two kinds: model 163 out in the sea (exdy_swimmer_*), model 82 a beach
# walker in a swimsuit (kx_swimmer_*: Route 8's Marissa and Genevieve, Route 19's Coral) - the beach walkers belong on land.
exec(open("dev/checks/land_sea_lib.py", encoding="utf-8").read())
town_maps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_own = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8")).get("trainers_KALOS", {})   # (the route walker's "name:" sheets)
_pc = ls_pool_classes()
KEYS = sorted(k for k, a in g.loader.area_data.get("STORY_PROGRESSION", {}).items()
              if isinstance(a, dict) and a.get("region") == "KALOS" and k in town_maps)


def _ls_cls(key, name):
    c = _pc.get(key, {}).get(name, "")
    if "SWIMMER" in c and str(_own.get("name:" + name, "")).startswith("kx_swimmer"):
        return "BEACH"   # (a swimsuit on the sand: X's model 82 - a land trainer)
    return c


_wrong, _n = ls_trainers(KEYS, town_maps, cls=_ls_cls)
check(not _wrong, f"Kalos: every Swimmer in the water (beach walkers on the sand), every other trainer on land ({_n}) {_wrong[:6]}")
_mw, _nm = ls_mons([k for k in KEYS if not k.startswith("HYPERSPACE_")], town_maps)   # (Hyperspace's legends float, Z-A: G12)
check(not _mw, f"Kalos: no sea Pokemon on land, no land Pokemon out on the sea ({_nm}) {_mw[:6]}")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
