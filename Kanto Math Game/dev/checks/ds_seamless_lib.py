# The game-camera regions' seamless suites (12-18, Systems 2 - Jordan: "Yes all": Johto, Sinnoh, Unova and Kalos seamless as
# Alola, each keeping its own game camera). exec'd by <region>_seamless_body.py after seamless_walk_lib.py:
#   ds_region(region, folder, flags, items, badges, start, pairs, shut, chains)
import json
import os

from src.world import day_light, rides, third_cam


def ds_region(region, folder, flags, items, badges, start, pairs, shut, chains, min_scenes):
    g.dungeon_routes = True
    g.walk_towns = True
    g.live3d_headless = True
    story.starting_region = region
    story.autosave = False
    story.current_area_key = start
    story.prefs.pop("seamless_world", None)
    for f in flags:   # (the story's blockers out of the way, as late in the story)
        story.story_flags[f] = True
    for i in items:
        story.inventory[i] = 1
    story.badges = {region: list(badges)}

    print("the world file:")
    W = json.load(open("assets/3d/%s/_world.json" % folder, encoding="utf-8"))
    check(len(W) >= min_scenes, "%d outdoor zones on the game's own world grid" % len(W))
    a, b = pairs[0]
    check(seamless.crossing(g, a, b) is False and third_cam.game_cam(g), "switched off: crossings load as before, the game's own camera")
    story.prefs["seamless_world"] = True
    check(seamless.on(g) and third_cam.game_cam(g), "on: still the game's own camera (Jordan 12-17 settings kept)")
    joined = sorted({k for p in pairs for k in p})
    check(all(seamless.open_world(g, k) for k in joined), "towns and routes join: %s" % ", ".join(joined))
    check(not any(seamless.open_world(g, k) for k in shut), "keep their doors: %s" % ", ".join(shut))
    check(all(b in seamless.ways(g, a) and a in seamless.ways(g, b) for a, b in pairs), "seams both ways: %d pairs" % len(pairs))

    OUT = os.environ.get("SEAM_SHOTS")
    times, first = [], True
    for name, ch, *extra in chains:   # (extra: flags for this walk only - a Champion's gate, which elsewhere would bring the region picker)
        for f in (extra[0] if extra else ()):
            story.story_flags[f] = True
        story.current_area_key = ch[0]
        try:
            m = seamless._tm(g, ch[0])
            enter(ch[0], next((v for v in m["exits"].values() if isinstance(v, str) and v != ch[1]), ch[1]))
            for i, (a, b) in enumerate(zip(ch, ch[1:])):
                yaw0 = third_cam.view_yaw(g.current_state)
                t = cross(a, b, OUT and OUT + "/%s_%d_%%s.png" % (name, i + 1))
                times.append(t)
                check(t is not None and t < 3.0, "%s -> %s: arrival under 3 s" % (a, b))
                if first and t is not None:
                    first = False
                    check(third_cam.game_cam(g) and yaw_jump() < 3.0,   # (12-18: Kalos's turned camera areas ease from one to the
                          "over the seam: the game's camera, never snapped round (%.1f -> %.1f, at most %.1f a frame)"   #  next, as in X)
                          % (yaw0, third_cam.view_yaw(g.current_state), yaw_jump()))
                if t is None or story.current_area_key != b:
                    break
            if name == chains[0][0] and story.current_area_key == ch[-1] and len(ch) > 1:   # (12-18 "cut pauses": and back the way
                t = cross(ch[-1], ch[-2])                                                    #  you came - the area just left is kept ready)
                times.append(t)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "walking %s: %s %s" % (name, type(e).__name__, e))
        for f in (extra[0] if extra else ()):
            story.story_flags[f] = False
    print("   (arrivals %s s)" % ", ".join("%.2f" % t for t in times if t is not None))

    print("the map you walk into is the one the old way loads:")
    try:
        st = g.current_state
        here, came = st.area_key, story.last_area_key
        grid = lambda s: tuple(getattr(s, "rows", None) or tuple(map(tuple, s.run.floor.tiles)) if hasattr(s, "run") else s.rows)
        seen = (grid(st), dict(getattr(st, "exits", None) or st.run.floor.exits), rides.active(st), day_light.of_state(st), st._guide_spot())
        pos = tuple(st.run.player if getattr(st, "run", None) is not None else st.player)
        st2 = enter(here, came)
        _place(st2, pos)   # (the Journal's marker goes by where you stand: the same tile)
        again = (grid(st2), dict(getattr(st2, "exits", None) or st2.run.floor.exits), rides.active(st2), day_light.of_state(st2), st2._guide_spot())
        for i, what in enumerate(("its walk grid", "its exits and doors", "the ride", "the light of the hour", "the Journal's marker")):
            a_, b_ = (seen[i], again[i]) if i < 4 else (seen[i] and seen[i][1], again[i] and again[i][1])   # (the marker: where it
            check(a_ == b_, "%s: %s the same%s" % (here, what, "" if a_ == b_ else " (%r / %r)" % (a_, b_)))
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, "the same map: %s %s" % (type(e).__name__, e))


def save_flags(folder, prefix="", drop=()):
    """The story flags of the playthrough save furthest on (most flags) in kanto_handoff/playthrough_saves/<folder>, read
    only: the story's blockers out of the way as late in the story. drop: flags that would start something else (the
    Champion's: the region picker)."""
    import glob
    here = os.path.abspath(".")
    while not os.path.isdir(os.path.join(here, "kanto_handoff")) and os.path.dirname(here) != here:
        here = os.path.dirname(here)
    fs = glob.glob(os.path.join(here, "kanto_handoff", "playthrough_saves", folder, prefix + "*.json"))
    if not fs:
        return []
    best = max(fs, key=lambda f: len(json.load(open(f, encoding="utf-8"))["data"]["story"]["story_flags"]))
    sf = json.load(open(best, encoding="utf-8"))["data"]["story"]["story_flags"]
    return [k for k, v in sf.items() if v is True and k not in drop and not k.startswith(drop)]
