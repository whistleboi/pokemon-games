# Alola Tip H (12-15): Kiawe's and Sophocles' trials played on 3D stages - Wela's summit and Hokulani's trial room in
# live 3D from Ultra Moon's own maps, the dancing Marowak and the Pokemon on the screen as 2D sprites
# (src/world/alola_trials.py: STAGES, TrialShowState). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_h
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True
story.starting_region = "ALOLA"
from src.world import alola_trials as tr


def bright(surf):
    s = pygame.transform.smoothscale(surf, (32, 18))
    px = [s.get_at((x, y)) for x in range(32) for y in range(18)]
    return sum(p[0] + p[1] + p[2] for p in px) / len(px)


def show(bg, frames, name):
    st = tr.TrialShowState(g, g.current_state if hasattr(g, "current_state") else None, bg, frames, lambda: None)
    shots = []
    for i, f in enumerate(frames):
        st.i, st.t = i, 20
        g.screen.fill((255, 0, 255))
        st.draw()
        pygame.image.save(g.screen, f"dev/checks/out/alola_h_{name}_{i}.png")
        shots.append(g.screen.copy())
    return st, shots


print("1) Kiawe's dance on Wela's summit")
first, second, odd, stranger = tr.dance_puzzle(1, random.Random(3))
st, shots = show("kaza", tr._dance_frames(g, 1, first, second, stranger), "dance")
check(st.scene is not None and st.bg is None, "the summit in live 3D from Ultra Moon's own map, not the battle backdrop")
check(shots[0].get_at((640, 700))[:3] != (255, 0, 255), "the stage fills the screen")
empty = st.scene.render(g.screen.get_size(), st._cam())
diff = sum(1 for x in range(200, 1080, 20) for y in range(200, 600, 20) if shots[0].get_at((x, y))[:3] != empty.get_at((x, y))[:3])
check(diff > 20, f"the Marowak dance on it as 2D sprites ({diff} spots differ from the bare stage)")
check(bright(shots[1]) < 0.5 * bright(shots[0]), f"between the dances the stage goes dark ({int(bright(shots[1]))} vs {int(bright(shots[0]))})")
sp = st._spots(len(first))
check(len(sp) == len(first) and all(sp[k][0] < sp[k + 1][0] for k in range(len(sp) - 1)), "the dancers stand in a row across the ring, left to right")
first, second, odd, stranger = tr.dance_puzzle(2, random.Random(4))
st, shots = show("kaza", tr._dance_frames(g, 2, first, second, stranger), "dance2")
check(stranger is not None and st.scene is not None, "the second dance, a stranger in the line, on the same stage")

print("2) Sophocles' trial in Hokulani's trial room")
shown, q, ids, right = tr.lights_puzzle(1, random.Random(5))
fr = tr._lights_frames(g, shown)
st, shots = show("heya", fr, "lights")
check(st.scene is not None and st.stage.get("indoor"), "the trial room in live 3D from Ultra Moon's own map")
empty = st.scene.render(g.screen.get_size(), st._cam())
diff = sum(1 for x in range(200, 1080, 16) for y in range(60, 560, 16) if shots[1].get_at((x, y))[:3] != empty.get_at((x, y))[:3])
check(diff > 10, f"a Pokemon shows up on the room's glowing pad as a 2D sprite ({diff} spots)")
check(bright(shots[-1]) < 0.5 * bright(shots[0]), "the lights go out: the room dark")

print("3) No 3D card: the old backdrop")
g.live3d = False
st = tr.TrialShowState(g, None, "kaza", tr._dance_frames(g, 1, first, second, None), lambda: None)
check(st.scene is None and st.bg is not None, "without live 3D the trial still plays on the battle backdrop")
g.live3d = True

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
