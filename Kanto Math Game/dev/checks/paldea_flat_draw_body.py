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
print(f"##### {fails} failures")
