# Alola gap G8 (12-14, Tip D): the Ultra Warp Ride in 2.5D - a tunnel drawn in depth, warp rings coming at you, steered
# into (arrows / WASD / a held finger); a right answer charges the ring (a size better: better odds), the maths kept for
# the odds. src/minigames/ultra_warp_ride.py. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g8
import math
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.starting_region = "ALOLA"
from src.minigames import ultra_warp_ride as uw

FLAG = uw.FLAG


def ride(seed):
    story.story_flags.pop(FLAG, None)
    done = []
    mg = uw.UltraWarpRide(g, lambda won: done.append(won), seed=seed)
    mg._play()
    for _ in range(60 * 12):
        mg.update()
        if mg.hole:
            break
    return mg, done


print("1) Rings in the tunnel, steered into")
mg, done = ride(4)
h = mg.hole
check(h is not None and -1 <= h["x"] <= 1 and -1 <= h["y"] <= 1, f"a ring comes, somewhere in the tunnel ({h and (round(h['x'], 2), round(h['y'], 2))})")
for _ in range(40):
    mg.update()
mg.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g8_far.png")
x0 = mg._at(h["x"], h["y"], 1.0)
x1 = mg._at(h["x"], h["y"], 0.0)
check(mg.f(1.0) < 0.2 and mg.f(0.0) == 1.0 and x0 != x1, "far away it's small near the tunnel's end; close up, full size where you'd fly")
mg.aim = (h["x"], h["y"])
while mg.phase == "PLAY" and mg.hole is h and h["t"] > 20:
    mg.update()
mg.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g8_near.png")
check(math.hypot(mg.px - h["x"], mg.py - h["y"]) < 0.1, f"holding a finger on it steers you there ({round(mg.px, 2)}, {round(mg.py, 2)})")
while mg.phase == "PLAY":
    mg.update()
land = story.story_flags.get(FLAG)
check(mg.phase == "WON" and isinstance(land, dict) and land.get("level") == uw.LEVEL, f"through the ring: into its world ({land})")

print("2) Missing a ring flies on")
mg, done = ride(9)
h = mg.hole
mg.px, mg.py = (-1.0 if h["x"] > 0 else 1.0), (-1.0 if h["y"] > 0 else 1.0)
mg.aim = (mg.px, mg.py)
ly0 = None
while mg.phase == "PLAY" and mg.hole is h:
    mg.update()
check(mg.phase == "PLAY" and FLAG not in story.story_flags and any("Missed" in p[2] for p in mg.popups), "steered wide: it passes, you fly on")

print("3) The maths charges a ring")
mg, done = ride(12)
h = mg.hole
r0 = mg.reach(h)
q = h["q"]
mg._answer([str(o) for o in q[2]].index(str(q[1])))
check(h["charged"] and mg.reach(h) > r0, "a right answer: charged, a bigger reach")
mg2, _d = ride(13)
h2 = mg2.hole
q2 = h2["q"]
mg2._answer(next(i for i, o in enumerate(q2[2]) if str(o) != str(q2[1])))
check(not h2["charged"] and q2[3] is False, "a wrong one: no charge (you can still fly in)")
import random as _rnd
_r = _rnd.Random(2)
plain = sum(1 for _ in range(3000) if uw.landing(story, "red", uw.MAX_LY, _r, 1).get("legend"))
charged = sum(1 for _ in range(3000) if uw.landing(story, "red", uw.MAX_LY, _r, 2).get("legend"))
check(charged > plain, f"a charged ring lands better ({plain} vs {charged} Legendaries of 3000)")

print("4) A finger anywhere steers toward it")
mg, done = ride(5)
mg.on_tap((mg.area.right - 5, mg.area.centery - 30))
for _ in range(30):
    mg.update()
mg.on_release((0, 0))
check(mg.px > 0.9 and mg.aim is None, f"held at the right edge: you fly right ({round(mg.px, 2)}); let go and you hold your line")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
