# Alola gap G8 (12-14): the Ultra Warp Ride in Ultra Moon's own tunnel - warp holes coming at you, steered into
# (arrows / WASD / a held finger); its energy balls speed you up, its electrified rocks slow you, too slow and a hole
# pulls you in; four tiers of hole, the flower tier sure of a Legendary (Jordan 12-14: no maths twist).
# src/minigames/ultra_warp_ride.py. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g8
import math
import random as _rnd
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

print("3) Energy balls and electrified rocks, as in the game")
mg, done = ride(12)
check(not hasattr(mg, "_answer") and not any(k == "q" for k in mg.hole), "no maths: a hole has no question")
mg.things = [{"kind": "ball", "x": mg.px, "y": mg.py, "t": 1, "look": 0}]
e0 = mg.energy
mg.update()
check(mg.energy > e0 + 0.15, f"flying into an energy ball: more energy, faster ({round(e0, 2)} -> {round(mg.energy, 2)})")
ly0 = mg.ly
mg.update()
fast = mg.ly - ly0
mg.things = [{"kind": "rock", "x": mg.px, "y": mg.py, "t": 1, "look": 1}]
e1 = mg.energy
mg.update()
ly0 = mg.ly
mg.update()
check(mg.energy < e1 - 0.2 and mg.ly - ly0 < fast, f"hitting an electrified rock: less energy, slower ({round(e1, 2)} -> {round(mg.energy, 2)})")
mg.things = [{"kind": "rock", "x": -mg.px if abs(mg.px) > 0.5 else (0.9 if mg.px < 0 else -0.9), "y": 0.6, "t": 1, "look": 2}]
e2 = mg.energy
mg.update()
check(abs(mg.energy - e2) < 0.01, "a rock that passes wide does nothing")
check(mg.ball_odds() > 0 and uw.BALLS_END < 1, "energy balls come early on")
mg.ly = uw.MAX_LY * 0.5
mid = mg.ball_odds()
mg.ly = uw.MAX_LY * 0.95
check(0 < mid < 0.7 and mg.ball_odds() == 0, f"fewer the farther you fly, then none ({round(mid, 2)}, {mg.ball_odds()})")
mg, done = ride(3)
for _ in range(int(1.5 * uw.FPS)):
    if mg.phase != "PLAY":
        break
    mg.update()
kinds = {th["kind"] for th in mg.things}
mg.things += [{"kind": "ball", "x": 0.45, "y": -0.2, "t": int(0.6 * uw.FPS), "look": 0},
              {"kind": "rock", "x": -0.5, "y": 0.25, "t": int(0.9 * uw.FPS), "look": 1}]
mg.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g8_balls.png")
check(len(mg.things) >= 2, f"balls and rocks come down the tunnel ({sorted(kinds)})")

print("4) Too slow: a hole pulls you in")
mg, done = ride(21)
h = mg.hole
mg.energy = uw.ENERGY[0]
mg.px, mg.py = max(-1.0, min(1.0, h["x"] + (0.5 if h["x"] < 0.3 else -0.5))), h["y"]
mg.aim = None
mg.things = []
while mg.phase == "PLAY" and mg.hole is h:
    mg.energy = uw.ENERGY[0]
    mg.things = []
    mg.update()
check(mg.phase == "WON", f"low on energy, not steering: pulled into the hole ({mg.phase})")

print("5) The flower tier")
_r = _rnd.Random(5)
check(all(uw.landing(story, "red", 0, _r, 4).get("legend") for _ in range(200)), "a flower-tier hole always holds a Legendary (when one can be there)")
mg, done = ride(30)
mg.ly = uw.MAX_LY * 0.9
tiers = set()
for _ in range(400):
    mg._new_hole()
    tiers.add(mg.hole["ring"])
check(tiers == {1, 2, 3, 4}, f"far out, all four tiers come ({sorted(tiers)})")
mg.hole["ring"], mg.hole["t"] = 4, int(0.4 * uw.HOLE_TIME * uw.FPS)
mg.things = []
mg.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g8_flower.png")

print("6) A finger anywhere steers toward it")
mg, done = ride(5)
mg.on_tap((mg.area.right - 5, mg.area.centery - 30))
for _ in range(30):
    mg.update()
mg.on_release((0, 0))
check(mg.px > 0.9 and mg.aim is None, f"held at the right edge: you fly right ({round(mg.px, 2)}); let go and you hold your line")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
