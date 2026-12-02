# Hisui's live 3D maps (12-01, the helper): Legends: Arceus's own ground and models, drawn live and walked.
# The scenes are assets/la_3d/L_<PLACE>.npz and the walk grids dev/builders/town_maps/hisui_geo.json, both written by
# kanto_handoff/hisui_rom_tools/hisui_import.py from Jordan's own file (2 m a tile outdoors, 1 m in rooms). The pilot's
# maps are in town_maps.json (town_maps/hisui.py) and hisui_pilot walks them through the story; this suite walks what
# that doesn't (the canal's covered bridge, Horseshoe Plains) and checks every batch's geo: the maps of each area
# (one table line a batch: _field_batch, from the Checks lane 12-01), their rooms (_rooms) and doors.
# Screenshots: dev/checks/out/hisui_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh hisui_live3d
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.dungeon import live3d as _l3

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_geo = json.load(open("dev/builders/town_maps/hisui_geo.json", encoding="utf-8"))
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_fl = {}


def _joins(a, b):
    """Tiles open on both sides of the line two maps of _fl share."""
    ea, eb = _fl[a], _fl[b]
    (ax, az), (bx, bz) = ea["origin"], eb["origin"]
    n = 0
    if az + ea["h"] == bz:
        for x in range(max(ax, bx), min(ax + ea["w"], bx + eb["w"])):
            n += ea["rows"][-1][x - ax] in '.s"' and eb["rows"][0][x - bx] in '.s"'
    elif ax + ea["w"] == bx:
        for z in range(max(az, bz), min(az + ea["h"], bz + eb["h"])):
            n += ea["rows"][z - az][-1] in '.s"' and eb["rows"][z - bz][0] in '.s"'
    return n


def _field_batch(area, n_maps, min_pairs, tiles=None, ground='."', skip=()):
    """One batch's field maps (Checks lane 12-01): count, no overlap (and the exact tile total when given), each drawn
    live with 1,000+ ground tiles, and at least min_pairs shared edges with open ground on both sides. skip: maps of
    the area that stand apart (the Temple of Sinnoh). Returns the maps."""
    fl = {k: e for k, e in _geo.items() if e["area"] == area and e.get("outdoor") and k not in skip}
    cells, over = set(), 0
    for e in fl.values():
        x0, z0 = e["origin"]
        for z in range(z0, z0 + e["h"]):
            for x in range(x0, x0 + e["w"]):
                over += (x, z) in cells
                cells.add((x, z))
    check(len(fl) == n_maps and over == 0 and (tiles is None or len(cells) == tiles),
          f"{area}: {len(fl)} maps, none overlapping, {len(cells)} tiles" + (f" (want {tiles})" if tiles else ""))
    bad = [k for k, e in fl.items() if _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)) is None
           or sum(sum(r.count(c) for c in ground) for r in e["rows"]) < 1000]
    check(not bad, f"{area}: each draws live from its own scene, 1,000+ tiles of {ground!r} ({bad or 'all'})")
    global _fl
    _fl = fl   # (_joins reads _fl)
    pairs = [(a, b) for a in fl for b in fl if a != b and _joins(a, b) > 0]
    check(len(pairs) >= min_pairs, f"{area}: neighbours meet with open ground on {len(pairs)} shared edges (want {min_pairs}+)")
    return fl


def _rooms(pairs, least=15):
    """Rooms that open off a batch's field maps: drawn indoors, 15+ open tiles, and each one's door pairs with the map outside."""
    for k, out in pairs:
        e = _geo[k]
        sc = _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0))
        n = sum(r.count(".") for r in e["rows"])
        to = {d.get("to") for d in e["doors"]}
        back = {d.get("to") for d in _geo[out]["doors"]}
        check(sc is not None and sc.indoor and n >= least and out in to and k in back,   # (15: the Pearl clan's tents)
              f"{k}: drawn indoors, {n} open, its door pairs with {out}'s")


def _caves(pairs):
    """Caves cut as their own maps: drawn indoors, and every way out named reached across their own floor."""
    for k, outs in pairs:
        e = _geo[k]
        sc = _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0))
        R, ds = e["rows"], [d for d in e["doors"] if d.get("to") in outs]
        seen, st = {(ds[0]["x"], ds[0]["y"])} if ds else set(), [(ds[0]["x"], ds[0]["y"])] if ds else []
        while st:
            x, y = st.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[1] < len(R) and 0 <= n[0] < len(R[0]) and R[n[1]][n[0]] == "." and n not in seen:
                    seen.add(n)
                    st.append(n)
        ok = {d["to"] for d in ds if (d["x"], d["y"]) in seen}
        check(sc is not None and sc.indoor and ok == set(outs),
              f"{k}: drawn as a cave, its ways out {sorted(ok)} joined by its own floor ({len(seen)} tiles)")


print("1) the live scenes on the real maps: over Jubilife's canal, across Horseshoe Plains")
_sc = _l3.scene_of(g, "la_ground/L_JUBILIFE_VILLAGE.png", at=(0, 0))
check(_sc is not None and _sc.bdhc is not None and list(_sc.cam)[:3] == [58.0, 28.0, 30.0],
      "live3d.scene_of reads Legends: Arceus's scenes (la_ground/ -> assets/la_3d, compact), with Jordan's camera B")
_rows = _tm["HISUI_JUBILIFE"]["art"]
_bx = next((x for x in range(40, 60) if all(_rows[y][x] in '.s"' for y in range(35, 43))), None)
check(_bx is not None, f"HISUI_JUBILIFE keeps an open column over the canal (the covered bridge, column {_bx})")
if _bx is not None:
    t = town("HISUI_JUBILIFE", (_bx, 43), face=(0, -1))
    for _ in range(8):
        t.step(0, -1); settle(16)
    check(isinstance(t, _WTS) and t._live() is not None and getattr(t, "player", (0, 99))[1] <= 36,
          f"you cross the canal on its covered bridge, drawn live ({getattr(t, 'player', None)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_05_canal_bridge.png")
_hp = _tm["HORSESHOE_PLAINS"]["art"]
_at = next((x, y) for y in range(60, len(_hp)) for x in range(40, len(_hp[0])) if _hp[y][x] == "." and _hp[y - 3][x] == "."
           and _hp[y - 1][x] == "." and _hp[y - 2][x] == ".")
t = town("HORSESHOE_PLAINS", _at, face=(0, -1))
if isinstance(t, _WTS):
    _start = tuple(t.player)
    for _ in range(3):
        t.step(0, -1); settle(16)
    check(t._live() is not None and tuple(t.player) != _start,
          f"you walk Horseshoe Plains, drawn live with its rocks and grass clumps ({_start} -> {tuple(t.player)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_06_horseshoe_plains.png")

print("2) the pilot's rooms at 1 m a tile: the Galaxy Hall's floors, your quarters, the Craftworks")
_rooms([("GALAXY_HALL_1F", "JUBILIFE_VILLAGE"), ("YOUR_QUARTERS", "JUBILIFE_VILLAGE"), ("CRAFTWORKS", "JUBILIFE_VILLAGE")])
_st = {k: {d["to"] for d in _geo[k]["doors"] if d.get("kind") == "stairs"} for k in ("GALAXY_HALL_B1", "GALAXY_HALL_2F", "GALAXY_HALL_3F")}
check(_st == {"GALAXY_HALL_B1": {"GALAXY_HALL_1F"}, "GALAXY_HALL_2F": {"GALAXY_HALL_1F", "GALAXY_HALL_3F"}, "GALAXY_HALL_3F": {"GALAXY_HALL_2F"}}
      and all(_l3.scene_of(g, "la_ground/L_%s.png" % k, at=(0, 0)).indoor for k in _st),
      f"the hall's other floors drawn indoors, joined by its own stairs ({_st})")

print("3) batch 1: the Obsidian Fieldlands (the pilot's Aspiration Hill and Horseshoe Plains among them)")
_fl = _field_batch("ha_area01", 16, 18, tiles=512 * 502)
check(sum(r.count("o") for r in _fl["LAKE_VERITY"]["rows"]) > 3000 and _fl["GRANDTREE_ARENA"]["places"],
      "Lake Verity's water and Grandtree Arena's place both come from the file")
_caves([("OREBURROW_TUNNEL", {"OBSIDIAN_FALLS", "THE_HEARTWOOD_NORTH"}), ("VERITY_CAVERN", {"LAKE_VERITY"})])
_gt = [x for x in _geo["GRANDTREE_ARENA"].get("gates", []) if x["cond"] == "FSYS_NS_BTL_WALL_ENABLE"]
check(_gt and len(_gt[0]["tiles"]) >= 5, f"Grandtree Arena's Noble wall listed as a story gate ({[(x['name'], len(x['tiles'])) for x in _gt]})")

print("4) batch 2: the Crimson Mirelands")
_fl = _field_batch("ha_area02", 12, 12, tiles=430 * 485)
_ds = [p["name"] for p in _fl["DIAMOND_SETTLEMENT"]["places"]]
check("Diamond Settlement" in _ds and sum(r.count("o") for r in _fl["LAKE_VALOR"]["rows"]) > 2000,
      f"Diamond Settlement's map holds its place ({sorted(set(_ds))}); Lake Valor and the rivers are water")
_rooms([("DIAMOND_TENT", "DIAMOND_SETTLEMENT"), ("DIAMOND_TENT_A", "SOLACEON_RUINS"), ("DIAMOND_TENT_B", "DIAMOND_SETTLEMENT"),
        ("DIAMOND_TENT_C", "DIAMOND_SETTLEMENT"), ("DIAMOND_TENT_D", "SOLACEON_RUINS"), ("VALOR_CAVERN", "LAKE_VALOR"),
        ("SOLACEON_RUINS_INSIDE", "SOLACEON_RUINS")])
_shut = [(k, d["id"]) for k, e in _geo.items() for d in e["doors"] if e["rows"][d["y"]][d["x"]] not in '.s"']
_drop = sorted(d["id"] for e in _geo.values() for d in e.get("dropped_doors", []))
check(not _shut and _drop == ["DOOR_AREA00_S01_2_TO_AREA00", "DOOR_AREA00_TO_AREA00_S01_2"],
      f"every door stands on an open tile; the Galaxy Hall's rooftop door is dropped, with its reason ({_shut or 'none shut'}, {_drop})")

print("5) batch 3: the Cobalt Coastlands, the sea as water")
_fl = _field_batch("ha_area03", 16, 12, ground='."so')
_sea = sum(r.count("o") for r in _fl["TRANQUILITY_COVE_WEST"]["rows"])
check(_sea > 10000 and sum(r.count("o") for r in _fl["DEADWOOD_HAUNT"]["rows"]) > 3000
      and "Firespit Island" in [p["name"] for p in _fl["FIRESPIT_ISLAND"]["places"]],
      f"the sea is water (its surface 25 m over a floor at 0: Tranquility Cove West {_sea} tiles, Deadwood Haunt's south); Firespit Island its own map")
_rooms([("ISCANS_HOME", "AIPOM_HILL"), ("TURNBACK_CAVE", "SPRING_PATH"), ("LAVA_DOME_SANCTUM", "FIRESPIT_ISLAND"),
        ("SEASIDE_HOLLOW", "CASTAWAY_SHORE")])
_opened = sorted((k, d["id"]) for k, e in _geo.items() for d in e["doors"] if d.get("opened"))
check(_opened == [("FIRESPIT_ISLAND", "DOOR_AREA03_TO_AREA03_S03"), ("PEARL_SETTLEMENT", "DOOR_AREA05_TO_AREA05_S01_1"),
                  ("PEARL_SETTLEMENT", "DOOR_AREA05_TO_AREA05_S01_2"), ("SPRING_PATH", "DOOR_AREA03_TO_AREA03_S02")],
      f"doors with no ground by them (reached riding in the game) open their own tile and say so: {_opened}")

print("6) batch 4: the Coronet Highlands, the Temple of Sinnoh apart")
_fl = _field_batch("ha_area04", 9, 9, tiles=440 * 345, skip=("TEMPLE_OF_SINNOH",))
_tp = _geo["TEMPLE_OF_SINNOH"]
check(_l3.scene_of(g, "la_ground/%s.png" % _tp["scene"], at=(0, 0)) is not None and sum(r.count(".") for r in _tp["rows"]) > 300
      and {d.get("to") for d in _tp["doors"]} >= {"STONE_PORTAL"},
      "the Temple of Sinnoh stands apart at the summit, drawn live, its approach path reached by the Stone Portal's upper door")
_caves([("WAYWARD_CAVE", {"WAYWARD_WOOD", "SONOROUS_PATH"}), ("STONE_PORTAL", {"CELESTICA_RUINS", "TEMPLE_OF_SINNOH"})])

print("7) batch 5: the Alabaster Icelands - its maps, the Pearl clan's tents, Acuity Cavern, six caves, the Snowpoint Temple")
_fl = _field_batch("ha_area05", 13, 12, tiles=360 * 130 + 470 * 120 + 380 * 120 + 380 * 115)
_rooms([("PEARL_TENT", "PEARL_SETTLEMENT")] + [("PEARL_TENT_%s" % c, "PEARL_SETTLEMENT") for c in "ABCD"] + [("ACUITY_CAVERN", "LAKE_ACUITY")])
_caves([("CREVASSE_PASSAGE", {"WHITEOUT_VALLEY"}), ("BONECHILL_CAVE", {"ICE_ROCK"}), ("ICEPEAK_CAVERN", {"ICEPEAK_CAMP"}),
        ("ICE_COLUMN_CHAMBER", {"ARENAS_APPROACH", "AVALANCHE_SLOPES"}), ("HIBERNAL_CAVE", {"ICEBOUND_FALLS"}), ("SECRET_HOLLOW", {"ICEPEAK_CAMP"})])
_tp = {k: _geo[k] for k in _geo if k.startswith("SNOWPOINT_TEMPLE_")}
_in = {d.get("to") for k in ("SNOWPOINT_TEMPLE_1F", "SNOWPOINT_TEMPLE_TOP") for d in _geo[k]["doors"]
       if not d.get("to", "").startswith("SNOWPOINT_TEMPLE_")}
_reach, _todo = {"SNOWPOINT_TEMPLE_1F"}, ["SNOWPOINT_TEMPLE_1F"]   # (walked from the front door, doors and stairs only)
while _todo:
    for _d in _geo[_todo.pop()]["doors"]:
        if _d.get("to") in _tp and _d["to"] not in _reach and _geo[_d["to"]]["rows"][_d["arrive"][1]][_d["arrive"][0]] == ".":
            _reach.add(_d["to"])
            _todo.append(_d["to"])
_gates = {gg["cond"] for e in _tp.values() for gg in e.get("gates", [])}
check(len(_tp) == 5 and all(_l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)).indoor for e in _tp.values())
      and _in == {"PEARL_SETTLEMENT"} and _reach == set(_tp) and len(_gates) == 4,
      "the Snowpoint Temple's five storeys drawn indoors, its front and upper doors from Pearl Settlement, every storey "
      "reached from the front door by its ramps and the plate door (story doors kept as gates)")

print("8) Jubilife's homes: the row houses, the Photography Studio, the homes and huts")
_rooms([(k, "JUBILIFE_VILLAGE") for k in sorted(_geo) if k.startswith(("JUBILIFE_ROW_", "JUBILIFE_HOME_", "JUBILIFE_HUT_"))]
       + [("PHOTOGRAPHY_STUDIO", "JUBILIFE_VILLAGE")])
print("9) batch 6: the Ancient Retreat, Cogita's home, the temple stairway, the Temple of Sinnoh under the red sky")


def _one_piece(k):
    """(open tiles, tiles in the biggest 4-way piece) of a map."""
    R = _geo[k]["rows"]
    seen, best = set(), 0
    for y0, r in enumerate(R):
        for x0, c in enumerate(r):
            if c in '.s"' and (x0, y0) not in seen:
                st, n = [(x0, y0)], 0
                seen.add((x0, y0))
                while st:
                    x, y = st.pop()
                    n += 1
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        q = (x + dx, y + dy)
                        if 0 <= q[1] < len(R) and 0 <= q[0] < len(r) and R[q[1]][q[0]] in '.s"' and q not in seen:
                            seen.add(q)
                            st.append(q)
                best = max(best, n)
    return len(seen), best


_ar = _geo["ANCIENT_RETREAT"]
check(_l3.scene_of(g, "la_ground/%s.png" % _ar["scene"], at=(0, 0)) is not None and _one_piece("ANCIENT_RETREAT")[1] >= 150
      and {d.get("to") for d in _ar["doors"]} == {"COGITAS_HOME"},
      f"the Ancient Retreat drawn live, its walled clearing one piece ({_one_piece('ANCIENT_RETREAT')}), its door to Cogita's home")
_rooms([("COGITAS_HOME", "ANCIENT_RETREAT")])
for _k, _min, _to in (("TEMPLE_STAIRWAY", 250, {"TEMPLE_STAIRWAY_TOP"}), ("TEMPLE_STAIRWAY_TOP", 2500, {"TEMPLE_STAIRWAY"}),
                     ("TEMPLE_OF_SINNOH_SKY", 15000, set())):
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _geo[_k]["scene"], at=(0, 0))
    _n, _b = _one_piece(_k)
    _ds = _geo[_k]["doors"]
    check(_sc is not None and _sc.indoor and _b >= _min and _b == _n and {d["to"] for d in _ds} == _to
          and all(_geo[d["to"]]["rows"][d["arrive"][1]][d["arrive"][0]] == "." for d in _ds),
          f"{_k}: drawn live, walked surface by surface in one piece ({_b} of {_n} tiles, want {_min}+), doors only "
          f"{sorted(_to) or 'none (the story moves you in)'}" + (" - the stairway shortened to half: its landings joined, a link a column" if _to else ""))

print("10) the Clothier and the Hairdresser: their rooms, a door beside each keeper in Jubilife (Jordan 12-02)")
_rooms([("CLOTHIER", "JUBILIFE_VILLAGE"), ("HAIRDRESSER", "JUBILIFE_VILLAGE")], least=10)   # (the Clothier's shop: 11)

_bad = []   # (the five Noble arenas, at their battle walls' centres (metres): walked into from the map round them)
for _k, _cx, _cz in (("GRANDTREE_ARENA", 905, 905), ("DIAMOND_SETTLEMENT", 415, 122), ("FIRESPIT_ISLAND", 836, 127),
                     ("MOONVIEW_ARENA", 116, 433), ("ICEPEAK_ARENA", 213, 510)):
    _e = _geo[_k]
    _R, (_x0, _z0) = _e["rows"], _e["origin"]
    _lab, _size = {}, []   # (the map's open pieces; the arena's middle must be in the biggest, or (Brava, on Diamond
    for _y, _r in enumerate(_R):   # Settlement's west edge) in one that runs off the map's edge onto its neighbour)
        for _x, _c in enumerate(_r):
            if _c in '.s"' and (_x, _y) not in _lab:
                _st, _lab[(_x, _y)], _n_, _edge = [(_x, _y)], len(_size), 0, False
                while _st:
                    _a, _b = _st.pop()
                    _n_ += 1
                    _edge |= _a in (0, len(_r) - 1) or _b in (0, len(_R) - 1)
                    for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        _q = (_a + _dx, _b + _dy)
                        if 0 <= _q[1] < len(_R) and 0 <= _q[0] < len(_r) and _R[_q[1]][_q[0]] in '.s"' and _q not in _lab:
                            _lab[_q] = len(_size)
                            _st.append(_q)
                _size.append((_n_, _edge))
    _big = max(range(len(_size)), key=lambda i: _size[i][0])
    _X, _Z = _cx // 2 - _x0, _cz // 2 - _z0
    if not any(abs(x - _X) + abs(y - _Z) <= 4 and (c == _big or _size[c][1]) for (x, y), c in _lab.items()):
        _bad.append(_k)
check(not _bad, f"each Noble arena's middle is joined to its map's main ground (or, Brava, its neighbour's) ({_bad or 'all five'})")
_dang = sorted((k, d["id"]) for k, e in _geo.items() for d in e["doors"] if not d.get("to"))
check(not _dang, f"every door leads to a built map (the Stone Portal's way up to the Temple of Sinnoh's path too): {_dang or 'none left'}")

print(f"\n##### {len(fails)} failures")
