# The walk heights of the seamless world's routes and towns (towns 12-18, "cut pauses"), worked out ahead (12-18, the seamless world trial: they took 3-5 s each time
# you came in, Paldea's are baked into its scenes). Each route is entered once, as the game does, and what
# dungeon_live.ground() worked out is written to assets/3d/<region>/_ground/<scene>.npz, which the game reads instead.
# A map changed since asks other tiles, so its entry isn't used and the heights are worked out as before: run again after.
# Runs inside the checks' harness (it opens the game headless):
#   cat dev/checks/harness_head.py dev/tools/seamless_ground_bake.py > <scratch>/bake.py
#   python -X utf8 <scratch>/bake.py <scratch>   [REGIONS=HISUI,GALAR] [ONLY=AREA,AREA]
import json

import numpy as np
from src.dungeon import live3d
from src.states.overworld import PlayState
from src.states.overworld.walk_town import custom, story_map

g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.autosave = False
PIC = {"HISUI": "la_ground/", "GALAR": "sw_ground/", "ALOLA": "sm_ground/",   # (Alola: its open-world pilot, 12-18)
       "JOHTO": "ss_ground/", "SINNOH": "pt_ground/", "UNOVA": "b2_ground/", "KALOS": "xy_ground/", "DECOLORE": "dc_ground/"}   # (12-18, "Yes all")
from src.world import seamless


def _w(region):
    p = os.path.join("assets", "3d", seamless.REGIONS[region][1], "_world.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}



SP = g.loader.area_data.get("STORY_PROGRESSION", {})
TOWNS = os.environ.get("TOWNS", "1") != "0"   # (12-18, "cut pauses": the towns' too - walk_town keeps them on the scene as a route's)
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
VERSION = {"GALAR": ("galar_version", "SHIELD"), "ALOLA": ("alola_version", "MOON"), "UNOVA": ("unova_version", "BLACK_2"),
           "KALOS": ("kalos_version", "X")}   # (else the version screen comes first)
for region in os.environ.get("REGIONS", "HISUI,GALAR").split(","):
    story.starting_region = region
    if region in VERSION:
        story.story_flags[VERSION[region][0]] = VERSION[region][1]
    keys = []
    for k in custom(g):
        m = story_map(g, k)
        pic = str(((m or {}).get("roofs") or {}).get("_picture", {}).get("f") or "") if isinstance(m, dict) else ""
        if pic.startswith(PIC[region]) and (TOWNS or SP.get(k, {}).get("area_type") not in ("town", "city")) and (not ONLY or k in ONLY) \
                and os.path.splitext(os.path.basename(pic))[0] in _w(region):   # (only the open world's: in its _world.json)
            keys.append(k)
    print(region, len(keys), "areas", flush=True)
    from src.world import hms as _hms
    _need = _hms.USE_BADGE.get(region, {})
    _late = [("HM_CUT", "HM_ROCK_SMASH", "HM_SURF", "HM_STRENGTH", "HM_WATERFALL", "HM_ROCK_CLIMB", "BICYCLE", "MACH_BIKE"),
             sorted(set(_need.values()))]
    for _pass, k in [(p, k) for p in os.environ.get("PASSES", "early,late").split(",") for k in keys]:   # (12-18: what the walk grid
        for _i in _late[0]:                                       #  is with and without the HMs - cut trees, cracked rocks open -
            story.inventory[_i] = 1 if _pass == "late" else 0     #  each has its own entry, so both are ready)
        story.badges = {region: list(_late[1]) if _pass == "late" else []}
        try:
            story.current_area_key, story.last_area_key = k, k
            g.walk_town_pos = None
            g.change_state(PlayState(g))
            st = g.current_state
            st.update()
            st.draw()
            got = st._dl_live() if hasattr(st, "_dl_live") and getattr(st, "run", None) is not None else \
                st._live() if hasattr(st, "_live") and hasattr(st, "player") else None
            if not got:
                print("  %s: no live scene" % k)
                continue
            sc = got[0]
            kept = {kk: v for kk, v in (sc.__dict__.get("_wh_kept") or {}).items() if v}
            if not kept:
                print("  %s: nothing worked out" % k)
                continue
            folder = os.path.join(os.path.dirname(os.path.abspath(sc.path)), "_ground")
            os.makedirs(folder, exist_ok=True)
            arrs, names = {}, sorted(kept)
            for i, kk in enumerate(names):
                ts = sorted(kept[kk])
                arrs["t%d" % i] = np.array(ts, "i4").reshape(-1, 2)
                arrs["h%d" % i] = np.array([kept[kk][t] for t in ts], "f8")
            arrs["keys"] = np.array("\n".join(names))
            cov = dict(sc.__dict__.get("_covers_baked") or {})   # (12-18: Scene.covers' answers too - live3d._baked_covers)
            cov.update(sc.__dict__.get("_covers") or {})
            if cov:
                arrs["covers"] = np.array([[int(h), int(bool(v))] for h, v in sorted(cov.items())], "i8").reshape(-1, 2)
            np.savez_compressed(live3d.ground_file(sc), **arrs)   # (one for all of a scene's seasons)
            print("  %s: %d entries, %d tiles" % (k, len(names), sum(len(kept[kk]) for kk in names)), flush=True)
        except Exception as e:
            print("  %s: %s %s" % (k, type(e).__name__, e), flush=True)
