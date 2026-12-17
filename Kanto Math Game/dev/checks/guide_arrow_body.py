# The guide arrow (Jordan 12-16): Q, ZR or the button on the Journal's card sends one gold arrow from your feet along the way
# to the tracked mission's next stop, fading as it goes; nothing marks the tile itself. src/world/guide_arrow.py
#   bash dev/checks/run.sh guide_arrow      (pictures: guide_*.png in the checks' out folder)
import math
import os
from src.states.overworld import CityState, PlayState
from src.world import guide, guide_arrow as GA

fails = []
OUT = "dev/checks/out"
os.makedirs(OUT, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.day_night = False
flags = story.story_flags
flags.update(unova_version="BLACK_2", galar_version="SHIELD", paldea_version="SCARLET", kalos_version="X", alola_version="MOON")
clock = [100000]
pygame.time.get_ticks = lambda: clock[0]


def go(area, region, last=None, town=True, at=None, room=None):
    story.starting_region = region
    story.current_area_key, story.last_area_key = area, last
    flags["visited_" + area] = True
    g.walk_town_pos = at; g.walk_town_room = room
    g.change_state((CityState if town else PlayState)(g))
    for _ in range(12):
        clock[0] += 33
        g.current_state.update(); g.current_state.draw()
    return g.current_state


def key(st, k):
    st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=k, unicode="", mod=0)])


def far_exit(st):
    """A way out you can walk to, the furthest of those near."""
    run = getattr(st, "run", None)
    ways = run.floor.exits if run is not None else st.exits
    step = GA._step_ok(st, GA._walkable(st))
    found = [(len(w), t) for t in ways for w in [GA._walk(step, GA._me(st), {t}, 30000)] if w]
    return max(found)[1] if found else None


def until(st, most=600):
    """Frames drawn till the arrow goes (12-17: the way is worked out a few ms a frame)."""
    for n in range(most):
        if getattr(st, "_guide_arrow", None):
            break
        st.draw()
    return n


def look(name, area, region, **kw):
    """Sent with Q: it runs from your feet along open ground, drawn part way, then gone; pictures of it."""
    st = go(area, region, **kw)
    me, real = GA._me(st), st._guide_spot
    goal = far_exit(st)
    if goal is None:
        check(False, f"{name}: no way out to point at from {me}"); return st
    st._guide_spot = lambda: (goal, "Route 1")
    for k in [k for k in st.__dict__ if k.startswith("_look_")]:   # (the real way, maybe still being looked for: 12-17, guide_look)
        st.__dict__.pop(k)
    st._guide_arrow = None
    for _ in range(400):   # (someone speaking as you come in)
        if not (st._busy() if hasattr(st, "_busy") else st.dialogue_box.visible):
            break
        box = st.npc_dialogue if getattr(st, "npc_active", False) else getattr(st, "dialogue_box", None)
        box.advance() if box else None
        clock[0] += 33; st.update(); st.draw()
    clock[0] += 5000
    st.draw(); bare = g.screen.copy()
    st.draw()
    key(st, pygame.K_q)
    until(st)
    a = getattr(st, "_guide_arrow", None)
    check(a is not None and a["pts"][0] == me, f"{name}: Q sends it from your feet ({me} toward {goal}: {a and a['pts'][:4]})")
    if not a:
        print("      busy:", type(g.current_state).__name__, {k: bool(v) for k, v in vars(st).items() if k in ("npc_active", "npc_lines", "npc_dialogue", "_scene", "_story_scene", "scene", "_auto_walk", "anim", "_picnic")}, st.mode)
        return st
    step = GA._step_ok(st, GA._walkable(st))
    cut = [(p, q) for p, q in zip(a["pts"], a["pts"][1:]) if q != goal and not GA._clear(step, p, q)]
    check(not cut, f"   never through a wall ({cut[:2]})")
    seen = []
    st.draw()
    ground = []
    for i, ms in enumerate((350, 350, 400)):
        clock[0] += ms
        st.draw()
        diff = pygame.mask.from_threshold(g.screen, (0, 0, 0), (12, 12, 12, 255), bare).count()
        seen.append(g.screen.get_width() * g.screen.get_height() - diff)
        pygame.image.save(g.screen, f"{OUT}/guide_{name}_{i}.png")
    clock[0] += 2000
    st.draw()
    check(a["far"] > 0.9 and min(seen[:2]) > 300, f"   drawn on the map as it runs {a['far']:.1f} tiles ({seen} pixels)")
    check(st._guide_arrow is None, "   gone at the end")
    st._guide_spot = real
    return st


print("1) On the flat maps and in every 3D region, towns and routes")
for name, area, region, kw in (
        ("kanto_town", "VIRIDIAN_CITY", "KANTO", {}),
        ("kanto_route", "KANTO_ROUTE_1", "KANTO", {"town": False, "last": "PALLET_TOWN"}),
        ("johto_town", "VIOLET_CITY", "JOHTO", {}),
        ("unova_town", "MISTRALTON_CITY", "UNOVA", {}),
        ("unova_route", "UNOVA_ROUTE_4", "UNOVA", {"town": False, "last": "CASTELIA_CITY"}),
        ("alola_town", "HAUOLI_CITY", "ALOLA", {}),
        ("galar_town", "MOTOSTOKE", "GALAR", {}),
        ("hisui_town", "HISUI_JUBILIFE", "HISUI", {}),
        ("paldea_town", "PALDEA_MESAGOZA", "PALDEA", {}),
        ("paldea_route", "PALDEA_AREA_TWO", "PALDEA", {"town": False, "last": "PALDEA_MESAGOZA_WEST"})):
    try:
        st = look(name, area, region, **kw)
    except Exception as e:
        import traceback; traceback.print_exc()
        check(False, f"{name}: {type(e).__name__} {e}")

print("2) The Journal's own way: the marker's search is the arrow's path")
st = go("PALDEA_AREA_TWO", "PALDEA", last="PALDEA_MESAGOZA_WEST", town=False)
hit = st._guide_spot()
way = GA._found(st, GA._me(st), tuple(hit[0])) if hit else []
check(hit and len(way) > 1 and way[0] == GA._me(st) and way[-1] == tuple(hit[0]), f"Area Two: {hit}, {len(way)} tiles, as the search found them")
n = [0]
real = st._step_route
st._step_route = lambda *a, **k: (n.__setitem__(0, n[0] + 1), real(*a, **k))[1]
key(st, pygame.K_q)
took = until(st)
check(getattr(st, "_guide_arrow", None) and n[0] == 0 and took < 60, f"   asked: no new search on a big map ({n[0]}), there {took} frames on")
st = go("VIRIDIAN_CITY", "KANTO")
hit = st._guide_spot()
check(hit is not None, f"Viridian City's way on a new game ({hit})")
way = GA._found(st, GA._me(st), tuple(hit[0])) if hit else []
check(len(way) > 1 and way[-1] == tuple(hit[0]), f"   the town's search left its path ({len(way)} tiles)")

print("3) Nothing on the tile, nothing till you ask")
st._guide_arrow = None
clock[0] += 3000
calls = []
poly = GA._poly
GA._poly = lambda *a, **k: calls.append(1)
for _ in range(3):
    st.draw()
check(not calls, "not asked: nothing drawn")
jr = st._journal_rect()
b = GA.button(st)
check(jr is not None and b is not None and jr.inflate(8, 8).contains(b), f"the button sits on the Journal's card ({b} on {jr})")
st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=b.center, button=1)])
check(g.current_state is st and getattr(st, "_guide_arrow", None), "a tap on it sends the arrow, and doesn't open the Journal")
st.draw(); clock[0] += 300; st.draw()
check(calls, "asked: drawn")
GA._poly = poly
g.pad.out = []
g.pad._down("ZR"); g.pad._up("ZR")
check(any(getattr(e, "key", None) == pygame.K_q for e in g.pad.out), "ZR on a controller asks too")
st._guide_arrow = None
st._guide_spot = lambda: None
clock[0] += 5000; st.draw()
key(st, pygame.K_q); st.draw()
check(not st._guide_arrow and st.toast, f"nowhere to point: a line says so ({st.toast!r})")

print(f"##### {len(fails)} failures")
