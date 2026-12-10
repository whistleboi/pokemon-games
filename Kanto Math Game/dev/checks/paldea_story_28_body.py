# Paldea's walked story, part 28 (12-10): D3 part B, The Indigo Disk's Terarium walked, from part 27's save - a side part,
# it writes no save (the Indigo Disk's story parts come later). Jordan's cut (paldea2/d3/D3A_BLOCKOUT.md, OK'd 12-10):
# Central Plaza (the hub + a 150 m ring, open all round) and the four biomes on Scarlet's own ground, Chargestone Cavern
# and Torchlit Labyrinth joined at their mouths, Blueberry Academy's nine rooms off the plaza (the Entrance Hall's
# escalators, the academy map's lift); the League Club members, item balls and hidden items from the file; each map's
# wild Pokemon by version, the Club Room computer's biome upgrades (BP) and the School Store's BP counter.
# Maps: dev/builders/town_maps/paldea.py ("D3 part B"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_28
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import os
from collections import deque
_SP = g.loader.area_data["STORY_PROGRESSION"]
PLAZA = "TERARIUM_CENTRAL_PLAZA"
BIOMES = ("SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME")
CAVES = ("CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH")
ROOMS = ("entrance", "class_1", "class_2", "cafe", "shop", "dorm_1", "dorm_2", "dorm_3", "club")

flags["defeated_carmine_central_plaza"] = True   # (the menu-era plaza battle with Carmine: the story part redoes it)
for _k in (PLAZA,) + BIOMES + CAVES:   # (the League Club members counted as beaten: none stops the walks below)
    for _o in _tm[_k]["people"]:
        for _c in _opts(_o):
            if isinstance(_c, dict) and ((_c.get("event") or {}).get("battle") or {}).get("class") == "LEAGUE CLUB":
                flags[_c["event"]["flag"]] = True
print("93) the Terarium's five maps: Central Plaza open all round, joined to the biomes; each loading")
check(all(k in _tm for k in (PLAZA,) + BIOMES + CAVES), "the plaza, the four biomes and the two caves are walked maps")
check(set(_tm[PLAZA]["exits"].values()) >= set(BIOMES), f"the plaza's edge leads into all four biomes {sorted(set(_tm[PLAZA]['exits'].values()))}")
for area in BIOMES:
    st = town(area, open_tile(area))
    check(type(st).__name__ in ("CityState", "WalkTownState") and PLAZA in set(_tm[area]["exits"].values()),
          f"{area} loads and leads back to the plaza {sorted(set(_tm[area]['exits'].values()))}")
_tp = tiles_of(PLAZA, ".")
st = town(PLAZA, _tp[len(_tp) // 2])
_seen = walk_from(st, st.player)
_reach = {_tm[PLAZA]["exits"][_tm[PLAZA]["art"][y][x]] for y, r in enumerate(_tm[PLAZA]["art"]) for x, c in enumerate(r)
          if c in _tm[PLAZA]["exits"] and any((x + dx, y + dy) in _seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
check(_reach >= set(BIOMES) - {"SAVANNA_BIOME"}, f"from the plaza's middle, Coastal, Canyon and Polar walked to {sorted(_reach)}")
check({"COASTAL_BIOME", "CANYON_BIOME"} <= set(_tm["SAVANNA_BIOME"]["exits"].values()),   # (the plaza's Savanna edge is a
      "...and the Savanna through Coastal or Canyon (the plaza's own Savanna edge is a walled terrace)")  #  terrace: final pass)
check(sum(1 for k in BIOMES for o in _tm[k]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("action") == "HEAL") >= 4,
      "the biomes' Pokemon Centers heal (the file's counters)")

print("94) Blueberry Academy off the plaza: the door, the Entrance Hall's escalators, the academy map's lift to all nine rooms")
_rm = _tm[PLAZA].get("rooms") or {}
check(set(ROOMS) <= set(_rm), f"the nine rooms {sorted(_rm)}")
_door = next(k for k, v in _tm[PLAZA]["inside"].items() if v == "entrance")
check(_tm[PLAZA]["art"][int(_door.split(",")[1])][int(_door.split(",")[0])] == "D", f"the Academy's door on the plaza at {_door}")
_hall = _rm["entrance"]
check(_hall["exits"].get("v") == "OUT:" + _door, f"the hall's escalators come down to that door {_hall['exits']}")
_lift = next(iter(_hall["sign_events"].values()))["event"]["lift"]
check(sorted(r[1] for r in _lift) == sorted(ROOMS), f"the academy map lists every room {[r[0] for r in _lift]}")
_bad = [r[0] for r in _lift if _rm[r[1]]["art"][r[3]][r[2]] != "."]
check(not _bad, f"each room's landing is open floor {_bad}")
for _r in ("entrance", "club", "shop"):
    st = town(PLAZA, tuple(_rm[_r]["landings"][0]), room=_r)
    check(getattr(st, "room", None) == _r, f"the {_r} room loads")

print("95) the Terarium's caves: joined at their mouths, dark inside, every piece of floor with a way out")
_out = {k: set(_tm[k]["exits"].values()) for k in CAVES}
check(all(_out[k] and _out[k] <= set(BIOMES) | {PLAZA} for k in CAVES), f"the caves' mouths {_out}")
check(all(_tm[k].get("fog3d") for k in CAVES), "each cave clears to its own dark past the walls")
for area in CAVES:
    st = town(area, tiles_of(area, ".")[0])
    left, pieces = set(tiles_of(area, ".")), []
    balls = {k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Item ball"}
    ppl = st._people()
    while left:
        seen, q = {next(iter(left))}, deque([next(iter(left))])
        while q:
            t = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (t[0] + dx, t[1] + dy)
                if n not in seen and (st._open(n, ppl) or n in balls):
                    seen.add(n)
                    q.append(n)
        left -= seen
        pieces.append((any(_tm[area]["art"][y + dy][x + dx] in _tm[area]["exits"] for (x, y) in seen
                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                          if 0 <= y + dy < len(_tm[area]["art"]) and 0 <= x + dx < len(_tm[area]["art"][0])), len(seen), min(seen)))
    check(all(p for p, _n, _t in pieces), f"{area}: each of its {len(pieces)} pieces of floor has a way out {[(n, t) for p, n, t in pieces if not p]}")

print("96) the League Club members, item balls and hidden items, from the file")
_tr = [c for k in (PLAZA,) + BIOMES + CAVES for o in _tm[k]["people"] for c in _opts(o)
       if isinstance(c, dict) and ((c.get("event") or {}).get("battle") or {}).get("class") == "LEAGUE CLUB"]
check(len(_tr) == 60 and all("g5_student_blueberry_" in c["_look"] for c in _tr),
      f"the 60 League Club members, on Blueberry's student sheets ({len(_tr)})")
_nb = {k: sum(1 for o in _tm[k]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Item ball")
       for k in (PLAZA,) + BIOMES + CAVES}
_nh = {k: len(_tm[k].get("hidden") or {}) for k in (PLAZA,) + BIOMES}
check(sum(_nb.values()) > 400 and all(_nb.values()), f"item balls on every map and in both caves {_nb}")
check(all(_nh.values()) and sum(_nh.values()) > 2000, f"hidden items on every outdoor map {_nh}")

print("97) each map's wild Pokemon by version; the Club Room's biome upgrades for BP; the School Store's BP counter")
from src.world import version_pools as _vpo, blueberry_club as _bbc, battle_points as _bpl
_ver = flags.get("paldea_version")


def pool(area, ver):
    flags["paldea_version"] = ver
    a = _SP[area]
    return {int(k) for k in (g.loader.area_data.get(_vpo.pool_name(story, a, a["wild_pool_percentages"])) or {})}


_cs, _cv = pool("CANYON_BIOME", "SCARLET"), pool("CANYON_BIOME", "VIOLET")
check(408 in _cs and 408 not in _cv and 410 in _cv and 410 not in _cs, "Canyon Biome: Cranidos in Scarlet, Shieldon in Violet")
check(all(len(pool(k, "SCARLET")) >= 5 for k in BIOMES + CAVES), "every map has its own Pokemon")
_had_bp, _had_up = _bpl.bp(story), flags.get("pd_bb_up_savanna_biome")
flags.pop("pd_bb_up_savanna_biome", None)
_before = pool("SAVANNA_BIOME", "SCARLET")
_bpl.add_bp(story, 3050 - _bpl.bp(story))
_said = _bbc.buy(story, "pd_bb_up_savanna_biome")
_after = pool("SAVANNA_BIOME", "SCARLET")
check(4 not in _before and 4 in _after and _before < _after and _bpl.bp(story) == 50,
      f"the Savanna's upgrade for 3,000 BP (Scarlet's price) brings Charmander and the rest ({_said})")
check("already" in _bbc.buy(story, "pd_bb_up_savanna_biome") and _bpl.bp(story) == 50, "bought once only")
flags["paldea_version"] = _ver
_bpl.add_bp(story, _had_bp - _bpl.bp(story))
if _had_up:
    flags["pd_bb_up_savanna_biome"] = True
else:
    flags.pop("pd_bb_up_savanna_biome", None)
_club = _rm["club"]
check(any((v.get("event") or {}).get("club_pc") for v in _club["sign_events"].values()), "the Club Room's computer")
_stk = dict(_bpl.stock(g, "sv_blueberry"))
check(_stk.get("RARE_CANDY") == 100 and sum(1 for k in _stk if "TM" in k.upper()) > 30,
      f"the School Store: Scarlet's BP prices, its TMs ({len(_stk)} things)")
check(any(isinstance(c, dict) and (c.get("event") or {}).get("bp_shop") == "sv_blueberry" for o in _rm["shop"]["people"] for c in _opts(o)),
      "the School Store's clerk sells for BP")
check(all(_stk.get(k) == 250 for k in ("DRAGON_SCALE", "UPGRADE", "PROTECTOR", "ELECTIRIZER", "MAGMARIZER", "DUBIOUS_DISC")),
      "the School Store's evolution items, 250 BP each")
check(_stk.get("METAL_ALLOY") == 300, "Metal Alloy, 300 BP")
_tcj = json.load(open(os.path.join("dev", "builders", "town_maps", "terarium_content.json"), encoding="utf-8"))
check({"DRAGON_SCALE", "PROTECTOR", "ELECTIRIZER", "MAGMARIZER", "DUBIOUS_DISC", "METAL_ALLOY"} <= {b["item"] for b in _tcj["balls"]},
      "the Terarium's item balls hold the evolution items too")

print("98) the Terarium's water: each biome's swimmers, the plaza's, Chargestone's cave water")
_ad = g.loader.area_data
_sp = _ad["STORY_PROGRESSION"]
for k in BIOMES + ("CHARGESTONE_CAVERN",):
    _surf = _ad.get(_sp[k].get("surf_pool_percentages") or "", {})
    _land = set(_ad.get(_sp[k]["wild_pool_percentages"], {}))
    check(_surf and set(_surf) <= _land, f"{k}: its Surf table, all from its own land pool {sorted(_surf)}")
check(sum(_ad[_sp["TERARIUM_CENTRAL_PLAZA"]["surf_pool_percentages"]].values()) == 100 and
      {"72", "170", "86", "751"} <= set(_ad[_sp["TERARIUM_CENTRAL_PLAZA"]["surf_pool_percentages"]]),
      "the plaza's water has all four biomes' swimmers")
check(not set(_ad[_sp["SAVANNA_BIOME"]["surf_pool_percentages"]]) & {"7", "158", "258", "393", "501", "656", "728"},
      "the water starters stay with the Club Room's upgrades, not Surf")
st = town("COASTAL_BIOME", open_tile("COASTAL_BIOME"))
_pl, _lk = st._surf_table()
check(_lk == "COASTAL_BIOME" and "72" in _pl and "456" in _pl, f"surfing the Coastal Biome meets Tentacool and Finneon ({_lk})")
st = town("TORCHLIT_LABYRINTH", open_tile("TORCHLIT_LABYRINTH"))
_pl, _lk = st._surf_table()
check(_lk == "TORCHLIT_LABYRINTH" and set(_pl) == set(_ad["CANYON_BIOME_SURF_PERCENTAGES"]),
      f"Torchlit Labyrinth's pools: the Canyon's swimmers ({_lk})")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
