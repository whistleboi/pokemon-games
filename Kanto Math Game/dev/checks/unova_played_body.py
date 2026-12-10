# Unova's played checks (11-30, the Region Checklist's "Old saves loaded in a check"): older Unova saves, kept frozen in
# dev/checks/old_saves/unova (never remade), load and play on today: Continue lands on the walked map where each was saved,
# the map runs, and every Unova place it had been to is still reachable through today's gates. The saves are copies of
# unova_playthrough's from 11-25 (before batch 12: early, middle, late - Floccesy, Route 4, Humilau) and its 11-29 Champion
# save (before batch 13c and the Hall of Fame walk). Jordan has no Unova save of his own yet.
#   bash dev/checks/run.sh unova_played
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


g.dungeon_routes = True; g.walk_towns = True
_ukeys = set(json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"])
print("1) older Unova saves (frozen copies, 11-25 and 11-29) load and play on")
_new_game, _story0 = copy.deepcopy(g.data.data), g.story_manager
_old = sorted(glob.glob(os.path.join("dev", "checks", "old_saves", "unova", "unova_*.json")))
check(len(_old) >= 4, f"the frozen old saves are there ({len(_old)})")
for _p in _old:
    _sv = json.load(open(_p, encoding="utf-8"))
    g.data.data = copy.deepcopy(_sv["data"])
    _nm = os.path.basename(_p)
    try:
        ok = g.load_game_data()
        story = g.story_manager
        st = settle()
        check(ok and _is_map(st) and story.current_area_key == _sv["data"]["story"].get("current_area_key") and story.player_team,
              f"{_nm}: Continue lands on the walked map where it was saved ({story.current_area_key}, {type(st).__name__}, "
              f"{len(story.player_team)} in the party, {len(story.badges.get('UNOVA', []))} badges)")
        for _ in range(60):   # (plays on: a second of the map running and drawn)
            g.current_state.update(); g.current_state.draw()
        check(_is_map(g.current_state), f"...the map runs on ({type(g.current_state).__name__})")
        g.data.save = lambda *a, **k: None
        exec(open("dev/checks/reach_lib.py", encoding="utf-8").read())
        _had = {k[8:] for k, v in story.story_flags.items() if k.startswith("visited_") and v and k[8:] in _ukeys}
        _seen, _gyms = reach(story.current_area_key)
        _lost = sorted(_had - set(_seen))
        if story.story_flags.get("beat_unova_champion"):   # (11-30: saved before the Hall of Fame walk - the post-game's key set on load)
            check(story.story_flags.get("b2_hall_of_fame"), "...a Champion saved before the Hall of Fame walk gets the post-game's key (b2_hall_of_fame)")
        check(_had and not _lost, f"...every Unova place it had been to is still reachable through today's gates ({len(_had)} visited; cut off: {_lost})")
    except Exception as ex:
        import traceback
        check(False, f"{_nm}: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
g.data.data = _new_game
g.story_manager = story = _story0

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
