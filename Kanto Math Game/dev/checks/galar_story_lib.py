# Galar's walked story, shared by its parts (Checks 12-06, Jordan: "a 2nd check for the 2nd part of the story ... with a
# generated save at the end point of the first check, after maps are built so they aren't stale"):
#   galar_story    part 1: the start to batch 3 (Postwick to Milo)
#   galar_story_2  part 2: batches 4-6 (Route 5 to Ballonlea and Opal's ride), from part 1's save
#   galar_story_3  part 3: batch 7 on (Route 7 to Spikemuth, and what comes next), from part 2's save
# Each part, with 0 fails, ends by writing its save (dev/checks/out/galar_story_<n>_save.json); the next part starts from
# it. A save carries a fingerprint of what that part's end state depends on: this file, the bodies of parts 1..n, the
# story code (story.py, galar_story.py, story_events.py) and the walked maps and area data of every place the run went.
# Anything changed: the save is stale, and the next part plays the part before it again first, quietly (which itself
# starts from its own save, or plays the one before it - all the way back to part 1 if need be); any fail on the way
# stops the run and says so. It never plays on from a stale save.
# run_par.sh runs a part right after the one it starts from, in one job (suites.txt tag after=<suite>); run.sh runs them
# in suites.txt order. Each part: keep it under ~90 s; when the last one nears that, add the next one the same way
# (a body like galar_story_3's, its name in GS_PARTS below, its suites.txt line with after=).
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):   # (quiet while galar_story_2 remakes part 1's save: GS_MAKING; its fails still kept)
    if not GS_MAKING:
        print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())


def _busy(st):   # (anything still going on: words up, a scene playing or someone walking off, a step, a screen change)
    sc = getattr(st, "scenes", None) or getattr(st, "_scene_run", None)
    box = getattr(st, "dialogue_box", None)
    return (getattr(st, "npc_active", False) or (box is not None and getattr(box, "visible", False))
            or (sc is not None and (sc.playing or sc.departing)) or getattr(st, "anim", 0) or getattr(g, "transitioning", False))


def settle(n=60):   # (unova_lib's, drawing only every 8th frame and the last - the game moves on in update, not draw - and
    quiet, last = 0, None   #  done early once nothing has moved for 45 frames: most waits were idle frames, 12-06)
    for i in range(n):
        st = g.current_state
        box = getattr(st, "npc_dialogue", None) if getattr(st, "npc_active", False) else getattr(st, "dialogue_box", None)
        if box is not None and getattr(box, "visible", True):
            for line in getattr(box, "text_lines", []) or []:
                if not said or said[-1] != line:
                    said.append(line)
        db = getattr(st, "dialogue_box", None)
        if db is not None and getattr(db, "visible", False):
            db.advance()
        elif getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        st.update()
        now = (id(g.current_state), tuple(getattr(getattr(g.current_state, "run", None), "player", None)
                                          or getattr(g.current_state, "player", None) or ()), getattr(g.current_state, "room", None))
        quiet = quiet + 1 if now == last and not _busy(g.current_state) else 0
        last = now
        if i % 8 == 7 or i == n - 1 or quiet >= 45:
            g.current_state.draw()
        if quiet >= 45:
            break


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
flags = story.story_flags
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")


def talk_ev(st, key):   # (the person whose option is story_events[key], shown now; on a route, its figure)
    if not hasattr(st, "people"):
        m = next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)
                  and key in (m.payload.get("_from_event"), (m.payload.get("event") or {}).get("flag"))), None)
        if m is None:
            return False
        said.clear(); st._use_figure(m); settle(80)
        return True
    spot = next((k for k, o in st.people.items() for c in _opts(o)
                 if isinstance(c, dict) and key in (c.get("_from_event"), (c.get("event") or {}).get("flag")) and st._shown(c)), None)
    if spot is None:
        return False
    said.clear(); st._talk(spot); settle(80)
    return True


def fight(want=None, n=900):   # (the battle that's starting: its team's ids, then won)
    cur = until(BATTLES, n)
    got = [p for p, _l in team_of(cur)]
    kind = type(getattr(cur, "next_state", None) or cur).__name__
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return got, kind


def shot(name):
    if isinstance(g.current_state, _WTS) or hasattr(g.current_state, "draw"):
        g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/galar_{name}.png")




import hashlib as _gs_h
import os as _gs_os
import time as _gs_t
GS_MAKING = globals().get("GS_MAKING", False)
GS_PARTS = ["galar_story", "galar_story_2", "galar_story_3", "galar_story_4", "galar_story_5"]   # (part n's suite: GS_PARTS[n - 1])


def _gs_save(n):
    return _gs_os.path.join("dev", "checks", "out", f"galar_story_{n}_save.json")


def _gs_areas():
    return sorted({k[len("visited_"):] for k, v in story.story_flags.items() if v and k.startswith("visited_")}
                  | {str(story.current_area_key or "")} - {""})


def _gs_fp(areas, n):
    """What part n's end state depends on (see the top): a short hash."""
    h = _gs_h.sha1()
    for p in (["dev/checks/galar_story_lib.py"] + [f"dev/checks/{x}_body.py" for x in GS_PARTS[:n]]
              + ["src/world/story.py", "src/world/galar_story.py", "src/world/story_events.py"]):
        try:
            h.update(open(p, "rb").read().replace(b"\r\n", b"\n"))
        except OSError:
            h.update(b"-")
    tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
    tm = tm.get("maps", tm)
    ad = g.loader.area_data.get("STORY_PROGRESSION", {})
    h.update(json.dumps([[k, tm.get(k), ad.get(k)] for k in areas], sort_keys=True, default=str).encode())
    return h.hexdigest()[:12]


def gs_write_save(n):
    """Part n's end: the game's own save data, written whole then put in place (another run may be reading it)."""
    p = _gs_save(n)
    if fails:
        if _gs_os.path.exists(p):
            _gs_os.remove(p)
        print(f"   (no save written: part {n} had {len(fails)} fails)")
        return
    g.update_save_data()
    ar = _gs_areas()
    tmp = p + ".tmp%d" % _gs_os.getpid()
    _gs_os.makedirs(_gs_os.path.dirname(p), exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"data": g.data.data, "player": [g.player_name, g.player_character], "areas": ar, "fp": _gs_fp(ar, n),
                   "when": _gs_t.strftime("%Y-%m-%d %H:%M")}, fh, default=str)
    _gs_os.replace(tmp, p)
    if not GS_MAKING:
        print(f"   (save for part {n + 1} written: {p})")


def gs_load_save(n):
    """Part n + 1's start: part n's save if it matches today's game, else play part n again (quietly) to make it.
    Returns where it came from; stops the run (1 fail) if part n fails on the way."""
    global GS_MAKING, fails, story, flags
    p, why = _gs_save(n), "none there"
    if _gs_os.path.exists(p):
        try:
            sv = json.load(open(p, encoding="utf-8"))
            why = f"stale (part {n}, its maps or the story code changed since {sv.get('when')})"
            if sv.get("fp") == _gs_fp(sv.get("areas") or [], n):
                g.data.data = sv["data"]
                g.load_game_data()
                g.player_name, g.player_character = sv["player"]
                story = g.story_manager
                flags = story.story_flags
                g.rival_name = "Hop"; g.rival_character = "hop"
                return f"from part {n}'s save ({sv.get('when')}, fp {sv.get('fp')})"
        except (OSError, ValueError, KeyError, TypeError) as e:
            why = f"can't be used ({type(e).__name__}: {e})"
    if not GS_MAKING:
        print(f"== part {n}'s save: {why} - playing part {n} first to make it", flush=True)
    t0, was = _gs_t.time(), GS_MAKING
    GS_MAKING = True
    exec(open(f"dev/checks/{GS_PARTS[n - 1]}_body.py", encoding="utf-8").read(), globals())
    GS_MAKING = was
    if fails:
        for m in fails[:6]:
            print(f"   FAIL part {n}, making its save: " + m)
        print(f"   (run {GS_PARTS[n - 1]} to see its own failures)")
        print(f"##### {len(fails)} failures", flush=True)
        _gs_os._exit(1)
    fails = []
    return f"part {n} played again to make its save ({_gs_t.time() - t0:.0f} s)"
