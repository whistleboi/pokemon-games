# Paldea's old saves (12-10, the Region Checklist's row 17 "Old saves loaded in a check"): Jordan's own Paldea save,
# kept frozen in dev/checks/old_saves/paldea (never remade), loads and plays on today -
#   paldea_menu_glaseado_1210: slot 3, a menu-era Paldea game (8 Paldea badges) saved standing in GLASEADO_MOUNTAIN,
#     one of the 48 menu-era keys retired (the final pass F2; F11b): it wakes on the walked Glaseado Mountain map
#     (paldea_area_data AREA_MOVED, read in game.load_game_data), keeps its team and badges, and the places it had been
#     to count as their walked maps. Other retired keys (the Academy, Cortondo, a sea) land on theirs too.
#   bash dev/checks/run.sh paldea_old_saves
import json, os, copy, glob

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def settle(n=120):
    for _ in range(n):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False):
            box.visible = False
        st.update()
    return g.current_state


def _is_map(st):
    return type(st).__name__ in ("WalkTownState", "DungeonState")


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
g.data.save = lambda *a, **k: None
_PD = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))
_MOVED = {k: v for k, v in _PD["AREA_MOVED"].items() if not k.startswith("_")}
_TM = set(json.load(open("assets/data/town_maps.json", encoding="utf-8")))
_SP = g.loader.area_data["STORY_PROGRESSION"]

print("1) the menu-era keys are gone, and each has a walked map to wake on")
check(len(_MOVED) == 48 and not set(_MOVED) & set(_SP), f"48 retired keys, none still an area ({sorted(set(_MOVED) & set(_SP))[:4]})")
check(all(v in _SP and v in _TM for v in _MOVED.values()), f"each moves to a walked map {[v for v in _MOVED.values() if v not in _TM][:4]}")
check(all(k in _TM for k in _PD["STORY_PROGRESSION"]), f"every Paldea area left is walked {[k for k in _PD['STORY_PROGRESSION'] if k not in _TM][:4]}")
_links = [(k, o.get("target_area")) for k, a in _SP.items() for o in (a.get("route_menu") or []) + (a.get("travel_options") or [])
          if isinstance(o, dict) and o.get("target_area") in _MOVED]
check(not _links, f"no area still links to a retired key {_links[:4]}")

_old = sorted(glob.glob(os.path.join("dev", "checks", "old_saves", "paldea", "paldea_*.json")))
check(len(_old) >= 1, f"the frozen old save is there ({len(_old)})")
_SV = json.load(open(os.path.join("dev", "checks", "old_saves", "paldea", "paldea_menu_glaseado_1210.json"), encoding="utf-8"))


def _load(area=None):
    d = copy.deepcopy(_SV["data"])
    if area:
        d["story"]["current_area_key"] = area
    g.data.data = d
    ok = g.load_game_data()
    return ok, g.story_manager, settle()


print("2) Jordan's save at the menu-era Glaseado Mountain (slot 3, 12-10)")
ok, story, st = _load()
check(_SV["data"]["story"]["current_area_key"] == "GLASEADO_MOUNTAIN", "the frozen save stands in GLASEADO_MOUNTAIN")
check(ok and story.current_area_key == "PALDEA_GLASEADO" and _is_map(st),
      f"Continue wakes on the walked Glaseado Mountain ({story.current_area_key}, {type(st).__name__})")
check(len(story.player_team) == len(_SV["data"]["story"]["player_team"]) and len(story.badges.get("PALDEA", [])) == 8,
      f"its team ({len(story.player_team)}) and its 8 Paldea badges kept ({len(story.badges.get('PALDEA', []))})")
for _ in range(60):   # (plays on: a second of the map running and drawn)
    g.current_state.update(); g.current_state.draw()
check(_is_map(g.current_state), f"...the map runs on ({type(g.current_state).__name__})")
_fl = story.story_flags
_had = [k for k in _MOVED if _SV["data"]["story"]["story_flags"].get("visited_" + k)]
check(_had and all(_fl.get("visited_" + _MOVED[k]) for k in _had),
      f"the {len(_had)} menu-era places it had been to count as their walked maps "
      f"{[k for k in _had if not _fl.get('visited_' + _MOVED[k])][:4]}")

print("3) other retired keys land on their walked maps")
for _k in ("NARANJA_ACADEMY", "CORTONDO", "NORTH_PALDEAN_SEA", "SOUTH_PROVINCE_AREA_1", "TERARIUM", "BLUEBERRY_ACADEMY"):
    ok, story, st = _load(_k)
    check(ok and story.current_area_key == _MOVED[_k] and _is_map(st), f"{_k} -> {story.current_area_key} ({type(st).__name__})")

print("4) a save already on a walked map stays where it was")
ok, story, st = _load("PALDEA_MEDALI")
check(ok and story.current_area_key == "PALDEA_MEDALI" and _is_map(st), f"PALDEA_MEDALI stays ({story.current_area_key})")
print("the Hall of Fame for a Champion from before 12-12")
for _on in (False, True):
    _d = _SV["data"]["story"].setdefault("story_flags", {})
    _was = _d.get("beat_paldea_champion"), _d.get("pd_champion")
    _d["beat_paldea_champion"], _d["pd_champion"] = _on, _on
    _ok, _st, _ = _load()
    _r = [r for r in _st.story_flags.get("hall_of_fame_records") or [] if r.get("region") == "PALDEA"]
    check(_ok and len(_r) == int(_on) and (not _on or _r[0]["team"]), f"{'Champion: the Paldea team is recorded once' if _on else 'not Champion yet: no record'} ({len(_r)})")
    _d["beat_paldea_champion"], _d["pd_champion"] = _was
print(f"##### {len(fails)} failures")
