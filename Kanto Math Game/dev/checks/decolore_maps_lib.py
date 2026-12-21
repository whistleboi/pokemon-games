# The Decolore Islands' map checks, one island at a time (exec'd by decolore_honey, decolore_scalchop, decolore_spectrala, 12-20): the
# body sets AREAS (its areas), CHAIN (the way walked over their seams), DOCK (the end of its dock) and maybe FLAGS (story so far).
exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
import json

from src.dungeon import live3d as _l3
from src.world import third_cam

OUT = os.environ.get("SEAM_SHOTS")
g.dungeon_routes = g.walk_towns = g.live3d_headless = True
story.starting_region = "UNOVA"
story.autosave = False
for f in ("beat_unova_champion", "move_offer_unova"):
    story.story_flags[f] = True
story.story_flags["unova_version"] = "BLACK_2"
story.inventory["HM_SURF"] = 1
story.badges = {"UNOVA": ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE"]}
story.story_flags.update({f: True for f in globals().get("FLAGS", ())})
story.current_area_key = AREAS[0]

print("one world:")
TM = {a: seamless._tm(g, a) for a in AREAS}
W = json.load(open("assets/3d/decolore/_world.json", encoding="utf-8"))
story.prefs["seamless_world"] = True
check(seamless.on(g) and seamless._region(g) == "DECOLORE" and third_cam.game_cam(g), "Decolore's own world grid, the game's camera kept")
for a in AREAS:
    ax, ay = W[seamless.scene_name(g, a)]["at"]
    n, bad = 0, []
    for k, (x2, y2) in TM[a]["edge_to"].items():
        x, y = (int(v) for v in k.split(","))
        b = TM[a]["exits"][TM[a]["art"][y][x]]
        if seamless.scene_name(g, b) not in W:   # (a cave's mouth: a door, not a seam - Cave Island, D6)
            continue
        bx, by = W[seamless.scene_name(g, b)]["at"]
        n += 1
        if abs(ax + x - bx - x2) + abs(ay + y - by - y2) != 1 or TM[b]["edge_to"].get("%d,%d" % (x2, y2)) != [x, y]:
            bad.append(k)
    check((n > 20 or len(AREAS) == 1) and not bad, "%s: %d edge tiles, each stepping onto the very next tile of the island %s" % (a, n, bad[:4]))

print("the ground under every tile:")
for a in AREAS:
    sc = _l3.scene_of(g, TM[a]["roofs"]["_picture"]["f"], (0, 0))
    art = TM[a]["art"]
    bare = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c != "c" and not sc.covers([(x, y)])] if sc else ["no scene"]
    check(not bare, "%s: ground or sea drawn under every open tile %s" % (a, bare[:4]))

print("walked over the seams:")
enter(CHAIN[0], "DECOLORE_FERRY")
st = g.current_state
me = tuple(st.run.player if hasattr(st, "run") else st.player)   # (the Pirate Isles are a route)
check(abs(me[0] - DOCK[0]) <= 1 and me[1] >= DOCK[1], "off the ferry: on the end of the dock, %s" % (me,))
for i, (a, b) in enumerate(zip(CHAIN, CHAIN[1:])):
    cross(a, b, OUT and OUT + "/%d_%%s.png" % i)
    if story.current_area_key != b:
        break

print("what stands there can be reached:")
for a in AREAS:
    st = enter(a, None)
    ex, ok = _exits(st)
    art = TM[a]["art"]
    H, Wd = len(art), len(art[0])
    seen, todo = set(), [e for e in ex]
    while todo:
        p = todo.pop()
        for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
            if q not in seen and 0 <= q[0] < Wd and 0 <= q[1] < H and art[q[1]][q[0]] in '."so<>^vnwu':
                seen.add(q)
                todo.append(q)
    want = [(x, y, c) for y, r in enumerate(art) for x, c in enumerate(r) if c in "NX!D"] + \
           [tuple(int(v) for v in k.split(",")) + ("hidden",) for k in TM[a].get("hidden") or {}]
    far = [w for w in want if not any((w[0] + dx, w[1] + dy) in seen for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
    check(not far, "%s: %d people, trainers, signs, doors and items, all beside ground you can walk to %s" % (a, len(want), far[:4]))

print("a battle you lost can be fought again:")
from src.world import story_events as _sev


def _froms(o):
    if isinstance(o, dict) and o.get("_from_event"):
        yield o
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        yield from _froms(v)


_f = [o for a in AREAS for o in _froms(TM[a])]
check(all(o["event"].get("flag") == _sev.EVENTS[o["_from_event"]]["flag"] and ("battle" in o["event"]) == ("battle" in _sev.EVENTS[o["_from_event"]]) for o in _f),
      "%d people who stand for a story event carry it whole" % len(_f))

print("the rooms:")
import pygame
for a in AREAS:
    for k, room in (TM[a].get("inside") or {}).items():
        R = TM[a]["rooms"][room]
        x, y = (int(v) for v in k.split(","))
        check("OUT:%d,%d" % (x, y) in R["exits"].values() and _l3.scene_of(g, R["roofs"]["_picture"]["f"], R["roofs"]["_picture"]["at"]) is not None,
              "%s: %s opens on its own 3D room and leads back out" % (a, room))
