# Paldea's live picnic (sign-off 9, 12-15; src/world/paldea_picnic.py, paldea_picnic_games.py): your team out on its own round
# the table, you walking among them, petting and washing one, the ball game won and lost, the washing game, packing up.
# SHOTS=<folder> saves pictures.
#   bash dev/checks/run.sh paldea_picnic
import math
import os
import random
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.pokemon.data import Pokemon as _P
from src.world import paldea_picnic as pp
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = g.walk_towns = g.dungeon_routes = True
random.seed(4)
story = g.story_manager
story.story_flags["paldea_version"] = "SCARLET"


def mon(n):
    p = _P(g.loader.fetch_specific(n), g.assets)
    p.level = 50
    p.current_hp = p.get_max_hp()
    return p


def back_to(st):
    g.change_state(st)
    st.npc_active, st.mode = False, "MAP"


def shot(n):
    if os.environ.get("SHOTS"):
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(os.environ["SHOTS"], n + ".png"))


A = "PALDEA_AREA_TWO"
story.player_team[:] = [mon(i) for i in (942, 936, 25, 915)]
st = town(A, (337, 154), face=(0, -1))
settle(20)
check(st._live() and pp.can(st), "South Province (Area Two), in 3D: a picnic can be set up")
pp.start(st)
settle(60)
pic = st._picnic
check(type(g.current_state).__name__ == "PickListState" and len(pic["mons"]) == 4, "set up: the menu, your four out round the table")
back_to(st)
check(not pp.can(st) and pp.on(st) and st.follower() is None, "the menu shut, the picnic stays; nobody's behind you")
at = pic["at"]
check(not st._open(at) and not st._open((at[0] + pp.REACH + 1, at[1])), "the table's in the way, and you don't wander off from it")
acts, far, stuck = set(), 0, 0
was = [tuple(m["p"]) for m in pic["mons"]]
for _ in range(30 * 120):
    pp.roam(st, 1 / 30)
    acts |= {m["act"] for m in pic["mons"]}
    far = max([far] + [math.dist(m["p"], at) for m in pic["mons"]])
    stuck += sum(1 for m in pic["mons"] if not st._open((int(round(m["p"][0])), int(round(m["p"][1])))))
check(acts == {"look", "stroll", "nap", "chase", "ball"}, f"two minutes of it: {sorted(acts)}")
check(far < pp.REACH + 1 and not stuck and all(math.dist(a, m["p"]) > 0.1 for a, m in zip(was, pic["mons"])), f"they've moved, never far ({far:.1f} tiles) nor into anything")
shot("picnic")

m0 = pic["mons"][0]
t0 = (int(round(m0["p"][0])), int(round(m0["p"][1])))
check(pp.touch(st, t0) and [t for t, _v in g.current_state.choices] == ["PET", "WASH"], "face one: pet it or wash it")
back_to(st)
check(pp.touch(st, at) and type(g.current_state).__name__ == "PickListState", "face the table: the menu")
back_to(st)

got = []
for swing in (True, False):
    pp.ball_game(st, lambda: got.append(1))
    b = g.current_state
    n0 = type(b).__name__
    for i in range(4000):
        b.tick(1 / 60)
        if swing and b.to == 0 and abs(b.left()) < 0.05 and not b.over:
            b.hit()
        if i in (110, 300):
            shot(f"ball{i}{swing:d}")
            b.draw()
        if g.current_state is not b:
            break
    check(n0 == "BallGame" and g.current_state is st and b.over == ((b.GOAL,) if swing else (0,)),
          "the ball game: " + ("ten hits and everyone jumps" if swing else "never hit, the ball gets away and it ends"))
    settle(60)
    back_to(st)
check(pic["played"], "...its friendship given")

for who in (0, 2):
    pp.wash_game(st, who, lambda: None)
    w = g.current_state
    for i in range(3000):
        half = w.wide() / 2
        w.mouse = [half * math.sin(i / 12), 1.1 - 1.1 * (i % 240) / 240] if w.stage == "soap" else [half * math.sin(i / 30), 1.05]
        w.tick(1 / 60)
        if i in (0, 60, 300):
            shot(f"wash{who}{i}")
            w.draw()
        if g.current_state is not w:
            break
    check(w.over == (True,) and g.current_state is st and who in pic["washed"] and not w.table_between(w._cam["eye"]),
          f"the washing game: {w.p.display_name.title()} soaped, rinsed and shining, the table out of the way")
    settle(60)
    back_to(st)
pp.end(st)
check(not pp.on(st) and pp.can(st) and st._open(at), "packed up: the ground's clear again")

from src.minigames.base import name_of   # (the hub, 12-15: "MAUSHOLD-FAMILY-OF-FOUR" while washing)
_nm = [name_of(mk(n)) for n in (925, 9006, 931, 964, 978, 982, 984, 1001, 250, 122, 902, 916, 26, 936)]
_nk = mk(925)
_nk.nickname = "Squeak"
check(_nm == ["MAUSHOLD", "MAUSHOLD", "SQUAWKABILLY", "PALAFIN", "TATSUGIRI", "DUDUNSPARCE", "GREAT TUSK", "WO-CHIEN", "HO-OH", "MR. MIME",
              "BASCULEGION", "OINKOLOGNE", "RAICHU", "ARMAROUGE"] and name_of(_nk) == "Squeak", f"plain names at a picnic, whatever the form {_nm}")
import json as _js
_odd = [n for n in map(str.upper, _js.load(open("assets/data/pokemon_names.json", encoding="utf-8")).values())
        if "-" in name_of(type("P", (), {"name": n, "display_name": n})) and n.lower() not in ("ho-oh", "porygon-z", "jangmo-o", "hakamo-o", "kommo-o", "wo-chien", "chien-pao", "ting-lu", "chi-yu")]
check(not _odd, f"...and no other species' name keeps its form or a dash {_odd[:5]}")

print(f"\n##### {len(fails)} failures")
