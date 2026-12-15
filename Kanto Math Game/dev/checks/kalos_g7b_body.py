# Kalos canon gap G7b (12-14, ROADMAP_KALOS "Canon gaps", Jordan: own batch): the four rides as animated 3D scenes on
# X's own models, 2D sprites - Coumarine's vines (X's rope, kalos_map_tools/xcgfx.py, swaying and tipping after you),
# the grind rails (Routes 5, 13, 18: along the rail's own top), Cyllage's bike drops (rolled down), Snowbelle's icy slide
# (X's gym08_gc_hashi01 over the pit after Wulfric). The rides glide (src/world/scene_glide.py) in the live view.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g7b
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import scene_glide as sg, kalos_gym_parts as kgp
from src.dungeon import live3d

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
story.story_flags.update({"received_starter_kalos": True, "kalos_version": "X"})
story.inventory["ROLLER_SKATES"] = 1
story.inventory["BICYCLE"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g7b_{name}.png")


def ride(enter, at, way, frames):
    """Stand on at, step way onto a ride's tile; sample the glide at each of frames (settled between). -> [(feet, height)]"""
    enter(); settle(30)
    st = g.current_state
    if hasattr(st, "run"):
        st.run.player = tuple(at)
    else:
        st.player = tuple(at)
    st.anim_from = st.partner = st.partner_from = tuple(at)
    st.anim = 0
    settle(5)
    st.step(*way)
    out = []
    for w in frames:
        settle(w)
        gl = getattr(st, "_glide", None)
        out.append((sg.feet(gl), sg.height(gl)) if gl else None)
    return st, out


def at_now(st):
    return tuple(getattr(getattr(st, "run", None), "player", None) or st.player)


def gym(area, at):
    st = town(area, (8, 78) if area == "SNOWBELLE_CITY" else (60, 81), room="gym", face=(0, -1))
    return st


print("1) Snowbelle: X's icy slide over the pit, slid down in 3D")
check(all(c.get("glide") for s in _tm["SNOWBELLE_CITY"]["rooms"]["gym"]["scenes"] for c in s.get("cast") or [] if c.get("you") == [[14, 17], [14, 70], [13, 74]]),
      "the slide's scene glides")
st = gym("SNOWBELLE_CITY", None); settle(20)
check(not any(p[0] is live3d.prop(g, "xy_snowbelle_slide") for p in kgp.props(st, None, st._live_height)), "no slide before Wulfric's badge")
story.badges["KALOS"].append("ICEBERG")
st, got = ride(lambda: gym("SNOWBELLE_CITY", None), (14, 15), (1, 0), (8,) * 16 + (120,))
slides = [p for p in kgp.props(st, None, st._live_height) if p[0] is live3d.prop(g, "xy_snowbelle_slide")]
check(live3d.prop(g, "xy_snowbelle_slide") is not None and len(slides) == 2, f"with it: X's slide, two runs down the lane ({len(slides)})")
mid = [x for x in got if x and 30 <= x[0][1] <= 56]
check(mid and all(abs(h - 10.0) < 0.01 for _f, h in mid), f"over the pit you slide at the floors' height, 10 ({[(round(f[1]), round(h, 1)) for f, h in (x for x in got if x)]})")
check(at_now(g.current_state) == (13, 74), f"down at the entrance ({at_now(g.current_state)})")
shot("slide")

print("2) Coumarine: X's rope over each vine, swung on")
for k in range(kgp.ROPE_FRAMES):
    check(live3d.prop(g, "xy_coumarine_rope_%d" % k) is not None, f"the rope, posed at step {k} of X's sway") if k in (0, 6, 11) else None
st = gym("COUMARINE_CITY", None); settle(20)
ropes = kgp.props(st, None, st._live_height)
check(len(ropes) == 4 and len({id(p[0]) for p in ropes}) > 1, f"four ropes, swaying (different poses at once: {len({id(p[0]) for p in ropes})})")
st, got = ride(lambda: gym("COUMARINE_CITY", None), (62, 81), (1, 0), (12, 12, 12, 12, 90))
hs = [h for x in got if x for _f, h in [x]]
check(len(hs) >= 3 and min(hs) < -0.5, f"the swing dips through its arc ({[round(h, 2) for h in hs]})")
check(at_now(g.current_state) == (70, 74), f"landed on the far platform ({at_now(g.current_state)})")
st, got = ride(lambda: gym("COUMARINE_CITY", None), (62, 81), (1, 0), (24,))
tipped = [p for p in kgp.props(st, None, st._live_height) if len(p) > 3]
check(len(tipped) == 1 and tipped[0][3][1] > 5, f"the rope you hold tips after you ({[round(p[3][1], 1) for p in tipped]} degrees)")
shot("vine")
settle(200)

print("3) Grind rails: along the rail's own top")
st, got = ride(lambda: walked("KALOS_ROUTE_18", (24, 7)), (24, 7), (1, 0), (10, 10, 10, 60))
pts = [x for x in got if x]
check(len(pts) >= 3, f"Route 18's rail: carried smoothly ({len(pts)} samples)")
sc = st._dl_live()[0]
ok = [abs(h - 0.05 - max(sc.surfaces(int(round(f[0])), int(round(f[1]))))) < 0.8 for f, h in pts]
check(pts and all(ok), f"at the rail's top all along ({[round(h, 2) for _f, h in pts]})")
check(pts and pts[-1][1] < pts[0][1] - 1.0, "down the sloping rail, as X's runs")
check(at_now(g.current_state) == (37, 7), f"off past its far end ({at_now(g.current_state)})")
shot("rail")

print("4) Cyllage: rolled down the bike drop")
st, got = ride(lambda: town("CYLLAGE_CITY", (81, 13)), (81, 13), (-1, 0), (4, 4, 40))
check(any(got[:2]) and at_now(g.current_state) == (76, 13), f"rolled down to the flat below ({at_now(g.current_state)})")
shot("bike")

print(f"##### {len(fails)} failures")
