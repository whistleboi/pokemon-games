# Paldea's whole-area maps drawn flat (12-09, the hub: dungeon_kanto's every-region loop segfaulted on PALDEA_AREA_TWO -
# its whole flat picture, 514 x 512 tiles at 56 px, is 3 GB). With no live 3D (the checks, a card without it) a map past
# DungeonState.BIG_MAP draws a window of its picture around the view, never the whole. Lean: every map past BIG_MAP
# counted, three drawn (one code path; Checks 12-09): open, draw, walk the camera far, draw again. Glue after harness_head.py:
#   bash dev/checks/run.sh paldea_flat_draw
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
g.dungeon_routes = True
g.live3d = False   # (the flat view, as dungeon_kanto draws it)
from src.states.overworld import dungeon as _dg

_big = []
for _k in _prog:
    if not _k.startswith("PALDEA_"):
        continue
    _art = (_dg.recipe_for(g, _k).get("art") or {}) if _prog[_k].get("area_type") != "town" else {}
    _gr = _art.get("art") or ((_art.get("floors") or [{}])[0].get("art") or [])
    if _gr and max(len(_gr), len(_gr[0])) > DungeonState.BIG_MAP:
        _big.append(_k)
check(len(_big) >= 20 and "PALDEA_AREA_TWO" in _big, f"Paldea's whole-area maps past BIG_MAP found ({len(_big)})")
_bad = []
_draw = [a for a in ("PALDEA_AREA_TWO", "PALDEA_GLASEADO_NORTH", "PALDEA_EAST_ONE") if a in _big]
check(len(_draw) == 3, "Area Two, Glaseado's north (the widest) and East One among them")
for _a in _draw:
    try:
        story.badges.setdefault("PALDEA", [])
        _p = kanto(_a, came=None)
        if not isinstance(_p, DungeonState):
            _bad.append((_a, "not a map")); continue
        _p.draw()
        _ch = _p.__dict__.get("_floor_chunk")
        if _p.__dict__.get("_floor_surf") is not None or not _ch:
            _bad.append((_a, "whole picture made")); continue
        _w, _h = _ch[0].get_size()
        if _w * _h > 4000 * 3000:
            _bad.append((_a, f"window {_w}x{_h}")); continue
        _f = _p.run.floor
        _p.run.player = (_f.w - 3, _f.h - 3)   # (the far corner: a new window)
        _p.draw()
        if _p.__dict__["_floor_chunk"][2][2] != _f.w:
            _bad.append((_a, "window didn't follow"))
    except Exception as _e:
        _bad.append((_a, repr(_e)[:80]))
check(not _bad, f"each drawn flat a window at a time, never its whole picture {_bad[:4]}")

# (G6 12-11: Paldea's maps are walked in walk_town, not the route walker above - with no live 3D its flat view built the
#  whole picture and Casseroya crashed pygame on entry; a sea with a scene hole fell back to it on any PC. Now a window.)
from src.states.overworld import walk_town as _wtm
from src.dungeon import live3d as _l3f
_l3f_avail = _l3f.available
_l3f.available = lambda game=None: False   # (no live 3D: a phone, a card without OpenGL 3.3)
_bad = []
_tmf = _wtm.custom(g)
story.story_flags["paldea_version"] = story.story_flags.get("paldea_version") or "SCARLET"
story.current_region = "PALDEA"
_wt_was = getattr(g, "walk_towns", None)
g.walk_towns = True   # (walked maps on, as in the game)
for _a in ("PALDEA_CASSEROYA", "PALDEA_EAST_SEA_1"):
    try:
        _art = _tmf[_a]["art"]
        _at = next((x, y) for y in range(len(_art) // 2, len(_art)) for x in range(len(_art[0]) // 2, len(_art[0])) if _art[y][x] in ".o")
        story.current_area_key = _a
        g.walk_town_pos = (_a, _at, (0, 1)); g.walk_town_room = None
        g.change_state(_CS(g)); _st = g.current_state
        _st.update(); _st.draw()
        if not isinstance(_st, _wtm.WalkTownState):
            _bad.append((_a, "not walk_town: " + type(_st).__name__)); continue
        _ch = _st.__dict__.get("_map_chunk")
        if _st.__dict__.get("_map_img") is not None or not _ch:
            _bad.append((_a, "whole picture made")); continue
        _w, _h = _ch[0].get_size()
        if _w * _h > 4000 * 3000:
            _bad.append((_a, f"window {_w}x{_h}")); continue
        _st.player = (_st.w - 3, _st.h - 3)
        _st.draw()
        if _st.__dict__["_map_chunk"][1][2] != _st.w:
            _bad.append((_a, "window didn't follow"))
    except Exception as _e:
        _bad.append((_a, repr(_e)[:80]))
_l3f.available = _l3f_avail
g.walk_towns = _wt_was
check(not _bad, f"walk_town: Casseroya and East Sea 1 enter and draw flat a window at a time {_bad[:4]}")

# (G6 12-11: no Paldea, Kitakami or Terarium map has a walked tile - land, or water once you can Surf - with nothing of its
#  live scene under it: one such tile draws the whole map flat (walk_town._live), and East Sea 1 crashed that way)
import json
_geo = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))
_holes, _n = [], 0
for _gk, _ge in _geo.items():
    _mk = next((c for c in ("PALDEA_" + _gk, _gk) if c in _tmf), None)
    _sp = os.path.join("assets", "3d", "paldea", (_ge.get("scene") or "") + ".npz")
    if not _mk or not _ge.get("scene") or not os.path.exists(_sp):
        continue
    _sc = _l3f.Scene(_sp, (0, 0)); _n += 1
    _ex = set()
    for _ek in (_tmf[_mk].get("exits") or {}):
        try: _ex.add(tuple(int(v) for v in str(_ek).split(",")))
        except ValueError: pass
    _tl = [(x, int(round(_sc.wz(x, y)))) for y, r in enumerate(_tmf[_mk]["art"]) for x, c in enumerate(r) if c in ".,o" and (x, y) not in _ex]
    for _s in (_tmf[_mk].get("edge_to") or {}):   # (an edge crossing is walked as well: South Sea 1's 109 had no floor)
        _x, _y = (int(v) for v in _s.split(","))
        _tl.append((_x, int(round(_sc.wz(_x, _y)))))
    _h = _sc.holes(_tl)
    if _h:
        _holes.append((_mk, len(_h), _h[:2]))
    _sc.release(); del _sc   # (Checks 12-14: its textures and buffers are on the card - del alone kept every one: 7.8 GB
    #  after Paldea's 80-odd scenes; release() as live3d._keep does)
check(_n >= 80 and not _holes, f"every Paldea / Kitakami / Terarium scene ({_n}) has floor under each walked tile {_holes[:5]}")
print(f"##### {fails} failures")
