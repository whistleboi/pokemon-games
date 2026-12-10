# Galar's old saves (12-07, the Region Checklist's "Old saves loaded in a check"): Jordan's own Galar saves, kept frozen
# in dev/checks/old_saves/galar (never remade), load and play on today -
#   galar_walked_motostoke_1206: slot 2, a walked Galar game at Motostoke (0 badges, saved before the Sword/Shield pick):
#     Continue lands on the walked map, it counts as Shield (galar_version.needs_choice), the map runs, and every Galar
#     place it had been to is still reachable through today's gates.
#   galar_menu_champion_1206: slot 1, the menu-era Galar Champion (8 Galar badges, 30 Galar places, saved in Kalos): it
#     loads where it was saved, then in Galar it is asked the Sword/Shield pick (no walked progress to keep) and stays
#     Champion; the places it had been to, as today's gates see a menu-era Champion.
#   bash dev/checks/run.sh galar_old_saves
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
_gkeys = set(json.load(open("assets/data/galar_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"])
from src.world import galar_version
_new_game, _story0 = copy.deepcopy(g.data.data), g.story_manager
_old = sorted(glob.glob(os.path.join("dev", "checks", "old_saves", "galar", "galar_*.json")))
check(len(_old) >= 2, f"the frozen old saves are there ({len(_old)})")


def _load(p):
    sv = json.load(open(p, encoding="utf-8"))
    g.data.data = copy.deepcopy(sv["data"])
    ok = g.load_game_data()
    return sv, ok, g.story_manager, settle()


def _reach_all(story, start):
    g.data.save = lambda *a, **k: None
    exec(open("dev/checks/reach_lib.py", encoding="utf-8").read(), globals())
    had = {k[8:] for k, v in story.story_flags.items() if k.startswith("visited_") and v and k[8:] in _gkeys}
    seen, _gyms = reach(start)
    return had, sorted(had - set(seen))


print("1) the walked save at Motostoke (slot 2, 12-06)")
_p = os.path.join("dev", "checks", "old_saves", "galar", "galar_walked_motostoke_1206.json")
try:
    _sv, ok, story, st = _load(_p)
    check(ok and _is_map(st) and story.current_area_key == _sv["data"]["story"].get("current_area_key") and story.player_team,
          f"Continue lands on the walked map where it was saved ({story.current_area_key}, {type(st).__name__}, "
          f"{len(story.player_team)} in the party)")
    check(not galar_version.needs_choice(story) and galar_version.version(story) == "SHIELD",
          f"saved before the Sword/Shield pick, with walked progress: it stays Shield ({story.story_flags.get('galar_version')})")
    for _ in range(60):   # (plays on: a second of the map running and drawn)
        g.current_state.update(); g.current_state.draw()
    check(_is_map(g.current_state), f"...the map runs on ({type(g.current_state).__name__})")
    _had, _lost = _reach_all(story, story.current_area_key)
    check(_had and not _lost, f"...every Galar place it had been to is still reachable through today's gates ({len(_had)} visited; cut off: {_lost})")
except Exception as ex:
    import traceback
    check(False, f"slot 2: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")

print("2) the menu-era Galar Champion (slot 1, 12-06)")
_p = os.path.join("dev", "checks", "old_saves", "galar", "galar_menu_champion_1206.json")
try:
    _sv, ok, story, st = _load(_p)
    check(ok and story.current_area_key == _sv["data"]["story"].get("current_area_key") and story.player_team,
          f"Continue lands where it was saved ({story.current_area_key}, {type(st).__name__}, {len(story.player_team)} in the party)")
    story.current_area_key = "WYNDON"   # (to Galar, as the region map takes you)
    story.enter_region("GALAR")
    check(galar_version.needs_choice(story), "in Galar it is asked the Sword/Shield pick (no walked Galar progress to keep)")
    story.story_flags["galar_version"] = "SHIELD"
    check(len(story.badges.get("GALAR", [])) == 8 and story.is_region_champion("GALAR"),
          f"...and is still Galar's Champion ({len(story.badges.get('GALAR', []))} badges)")
    _had, _lost = _reach_all(story, "WYNDON")
    print(f"   (from Wyndon, as today's gates see it: {len(_had) - len(_lost)} of the {len(_had)} Galar places it had been to; "
          f"cut off: {_lost})")
except Exception as ex:
    import traceback
    check(False, f"slot 1: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
g.data.data = _new_game
g.story_manager = story = _story0

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
