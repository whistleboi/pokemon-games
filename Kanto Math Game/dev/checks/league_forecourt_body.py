# The League's forecourt, both Unovas (12-17, Jordan: "the location does not match where the map lays"): the walk map is
# the game's own model (dev/builders/town_maps/unova.py _forecourt): the hedged lane from Victory Road up to the League's
# steps, the Center's arch on the left. From each way in (Fly, Victory Road, out of the League) it walks to the League's
# door and checks the 3D ground under every step is the lane's (not the sand outside the hedges, 2.7 lower), and that
# the door is the steps you see.
#   bash dev/checks/run.sh league_forecourt
from collections import deque
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.dungeon import live3d as _l3
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.repel_routes = 9999
story.story_flags.update({"unova_version": "BLACK_2", "received_starter_unova": True})


def enter(key, came=None, fly=False, room=None, at=None):
    story.current_area_key, story.last_area_key = key, came
    story.story_flags["visited_" + key] = True
    g.walk_town_pos = (key, at, (0, -1)) if at else None
    g.walk_town_room = (key, room) if room else None
    g.fly_landing = key if fly else None
    g.spot_loaded = None
    said.clear(); g.change_state(CityState(g)); settle(30)
    return g.current_state


def path(st, a, b):
    prev, todo = {a: None}, deque([a])
    while todo:
        p = todo.popleft()
        if p == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + dx, p[1] + dy)
            if q not in prev and (q == b or st._open(q)):
                prev[q] = p; todo.append(q)
    if b not in prev:
        return None
    out, p = [], b
    while p is not None:
        out.append(p); p = prev[p]
    return out[::-1]


if not _l3.available(g):
    print("   (no OpenGL 3.3 here: skipped)")
else:
    for n, (key, vr, past) in enumerate((("UNOVA_POKEMON_LEAGUE", "VICTORY_ROAD_TUNNEL", False), ("PAST_POKEMON_LEAGUE", "PAST_VICTORY_ROAD", True))):
        story.story_flags["unova_version"] = "WHITE" if past else "BLACK_2"
        print("%d) %s" % (n + 1, key))
        st = enter(key, fly=True)
        door = next(tuple(int(v) for v in k.split(",")) for k, r in st.town_map["inside"].items() if r == "plaza")
        front = (door[0], door[1] + 1)
        sc = st._live()[0]
        hf = st._live_height(*front)
        hd = min([v for v in sc.surfaces(door[0] + 0.5, door[1] + 0.5) if v > hf + 0.3] or [-9.0])
        check(hd > hf, "the League's door is the steps you see: the model's first step there %.1f up from the tile below it" % (hd - hf))
        low = [t for t in ((x, y) for y in range(st.h) for x in range(st.w)) if st._open(t) and t not in st.exits and t not in st.doors
               and st._live_height(*t) < -1.0]
        check(not low, "no open tile on the sand outside the hedges (%d: %s)" % (len(low), low[:4]))
        stood = [t for t in ((x, y) for y in range(st.h) for x in range(st.w)) if st._open(t) and t not in st.exits and t not in st.doors
                 and max(sc.surfaces(t[0] + 0.5, t[1] + 0.5) or [-9.0]) - st._live_height(*t) > 0.3]
        check(not stood, "no open tile with a rock, a post or a step's side standing on it (%d: %s)" % (len(stood), stood[:4]))
        ways = [("Fly", st)]
        ways.append(("Victory Road", enter(key, came=vr)))
        pz = enter(key, room="plaza", at=(31, 46))
        out = next((t for t, tg in pz.exits.items() if str(tg).startswith("OUT:")), None)
        check(out is not None, "the plaza has its way back out (%s)" % (pz.exits.get(out),))
        if out:
            pz.player = out; pz._leave(pz.exits[out]); settle(60)
        ways.append(("out of the League", g.current_state))
        for name, s in ways:
            at = tuple(s.player)
            check(not getattr(s, "room", None) and s._open(at), "%s: outside, on an open tile %s" % (name, at))
            p = path(s, at, door)
            hs = [s._live_height(*t) for t in (p or [])[:-1]]
            check(p is not None and all(abs(h) < 0.8 for h in hs),
                  "%s: walks to the League's door in %d steps on the lane's ground (lowest %.1f)" % (name, len(p or []) - 1, min(hs or [0])))
        landed = ways[0][1].player
        check(st.doors.get((landed[0], landed[1] - 1)) == "center",
              "Fly lands under the Center's arch %s" % (tuple(landed),))
        _l3._SCENES.clear(); _l3._GROUPS.clear()

print("##### %d failures" % len(fails))
