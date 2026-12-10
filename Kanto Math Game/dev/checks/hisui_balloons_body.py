# Hisui's balloon races (12-02, Jordan: "build it now"): src/minigames/balloon_race.py - steer Braviary into balloons,
# answer to pop them, the course's target before the time runs out; Taggart at the game's four hosts once Braviary
# carries you; a prize on each course's first win. Glue after harness_head.py:  bash dev/checks/run.sh hisui_balloons
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.config import FPS
from src.minigames import balloon_race as br

print("1) the race")
done = []
r = br.BalloonRace(g, done.append, course="ha_area03")
r._play()
check(r.phase == "PLAY" and r.target() == 16 and r.left == 60 * FPS, f"Coastlands: 16 balloons in 60 seconds ({r.target()}, {r.left // FPS})")
b = [r._px() / r.W, r.y, (255, 0, 0), 0.0]
r.balloons = [b]
r.next_balloon = 999
r.step()
check(r.held is not None and r.question is not None, "Braviary reaches a balloon: held, its question comes up")
q = r.question
r._answer(next(i for i, o in enumerate(q[2]) if str(o) == str(q[1])))
check(r.popped == 1 and r.held is None and r.question is None, "the right answer: it pops")
r.balloons = [[r._px() / r.W, r.y, (0, 0, 255), 0.0]]
r.step()
q = r.question
r._answer(next(i for i, o in enumerate(q[2]) if str(o) != str(q[1])))
check(r.popped == 1 and r.held is None, "a wrong answer: it slips away")
r.balloons = [[r._px() / r.W, r.y, (0, 255, 0), 0.0]]
r.step()
for _ in range(br.HOLD + 1):
    r.step()
check(r.popped == 1 and r.held is None, "too slow: it slips away")
r.left = 1
r.balloons = []
r.step()
check(r.phase == "LOST" and story.story_flags.get(br.BEST_FLAG % "ha_area03") == 1, f"time up short of the target: lost, best kept ({r.message})")
r._play()
r.popped = 15
r.balloons = [[r._px() / r.W, r.y, (255, 0, 0), 0.0]]
r.step()
q = r.question
r._answer(next(i for i, o in enumerate(q[2]) if str(o) == str(q[1])))
r.step()
check(r.phase == "WON" and story.story_flags.get(br.BEST_FLAG % "ha_area03") == 16, f"the 16th: won, a new best ({r.message})")
r.climb = 1
y0 = r.y
r.phase = "PLAY"
r.step()
check(r.y > y0, "steering: up")
r.draw()

print("2) Taggart at the game's four hosts")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
hosts = {}
for key in ("DEERTRACK_HEIGHTS", "TOMBOLO_WALK", "MOONVIEW_ARENA", "ICEPEAK_CAMP"):
    for o in _tm[key]["people"]:
        for c in (o if isinstance(o, list) else [o]):
            ev = c.get("event") or {}
            if ev.get("minigame") == "balloon_race" and ev["course"] != "ultimate":
                hosts[key] = (ev["course"], c["condition"], ev.get("prize_flag"), ev.get("prize"))
check(len(hosts) == 4 and all("hi_ride_braviary" in v[1] and v[2] and v[3] for v in hosts.values()),
      f"four races, each once Braviary carries you, each with a first-win prize ({sorted(v[0] for v in hosts.values())})")
print(f"##### {len(fails)} failures")
