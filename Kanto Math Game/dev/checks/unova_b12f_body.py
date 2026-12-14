# Unova batch 12f (12-14): Opelucid Gym two years ago - Iris's dragon statues as White plays them, by best fit (Jordan:
# "Build it by best fit"; unova.py _opelucid_puzzle). The reach, worked by the walk's own rules from the built room
# (bars, ledges, bridges, the six hands), and the way to Iris walked in the game.
#   bash dev/checks/run.sh unova_b12f
import json
from src.states.overworld import CityState, PlayState
from src.dungeon import art as _art

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.player_character = "nate"
flags = story.story_flags
flags["unova_version"] = "BLACK_2"; story.starting_region = "UNOVA"
story.badges["UNOVA"] = ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE"]
for k in ("beat_unova_champion", "b2_hall_of_fame", "move_offer_unova", "visited_ASPERTIA_CITY", "visited_NUVEMA_TOWN", "unova_past", "visited_PAST_OPELUCID_CITY", "past_badge_basic",
          "past_badge_trio", "past_badge_insect", "past_badge_bolt", "past_badge_quake", "past_badge_jet", "past_badge_freeze"):
    flags[k] = True
flags["starter_unova"] = 495
story.current_area_key = "ASPERTIA_CITY"
said = []
tmaps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())

print("1) the room: the six hands turn the statues, the necks bar by their pose")
gym = tmaps["PAST_OPELUCID_CITY"]["rooms"]["gym"]
fl = gym.get("flips") or {}
necks = [b for b in gym.get("barred", []) if b.get("until_any") and str(b.get("lines", [""])[0]).startswith("The dragon statue")]
check(sorted(fl) == ["18,29", "21,27", "33,27", "36,22", "48,22", "6,29"] and len({f["flag"] for f in fl.values()}) == 6,
      f"six hands, each turning one arm ({sorted(fl)})")
check(len(necks) == 12 and sum(len(b["tiles"]) for b in necks) == 82, f"12 neck bars over 82 tiles ({len(necks)})")
check(gym["art"][7][27] == "|" and gym["art"][8][27] == "|" and gym["art"][27][34] == "(" and gym["art"][22][49] == "(",
      "the middle head's deck over Iris's stairs; the drops onto the hands Bulbapedia names")

print("2) the reach, by the walk's rules: every trainer and Iris, only past the hands; no pose leaves you stuck")
TR = ("tom", "jose", "olwen", "webster", "clara", "kim", "dara")
for k in TR:
    flags.pop("w1_gym_" + k, None)
FL = sorted(f["flag"] for f in fl.values())
for f_ in FL:
    flags[f_] = False
t = town("PAST_OPELUCID_CITY", (27, 49), "gym", face=(0, -1))
check(tuple(t.player) == (27, 49) and (27, 10) in t.barred and (42, 4) in t.barred, f"in the Gym at its door; the necks barred ({t.player})")
people = set(t._people())
standing = sorted(people)
def _barred(st):
    for f_, v in zip(FL, st):
        flags[f_] = v
    return {tuple(tl) for bar in t._bar_list if not t._bar_met(bar) and t._bar_here(bar) for tl in bar.get("tiles", [])}
BAR = {}
spans = t.bridge or {}
flipat = {tuple(map(int, k.split(","))): FL.index(v["flag"]) for k, v in fl.items()}
def _open(q, st):
    if st not in BAR:
        BAR[st] = _barred(st)
    x, y = q
    return 0 <= x < t.w and 0 <= y < t.h and t.rows[y][x] == "." and q not in people and q not in BAR[st]
def _moves(s, use_flips=True):
    here, st, deck = s
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        to = (here[0] + dx, here[1] + dy)
        if not (0 <= to[0] < t.w and 0 <= to[1] < t.h):
            continue
        if _art.LEDGES.get(t.grid[to[1]][to[0]]) == (dx, dy):
            over = (to[0] + dx, to[1] + dy)
            if _open(over, st):
                to = over
        if not _open(to, st):
            continue
        nd = deck
        if here in spans and to not in spans and ((abs(dx), abs(dy)) == spans[here]) != deck:
            continue
        if to in spans and here not in spans:
            nd = (abs(dx), abs(dy)) == spans[to]
        elif to not in spans:
            nd = True
        ns = st
        if use_flips and to in flipat:
            ns = tuple((not v) if i == flipat[to] else v for i, v in enumerate(st))
        yield (to, ns, nd)
def _reach(use_flips=True):
    s0 = ((27, 49), tuple([False] * 6), True)
    prev, todo, back = {s0: None}, [s0], {}
    while todo:
        s = todo.pop()
        for n in _moves(s, use_flips):
            back.setdefault(n, set()).add(s)
            if n not in prev:
                prev[n] = s; todo.append(n)
    return prev, back
prev, back = _reach()
at_ = {s[0] for s in prev}
near = lambda q: any((q[0] + a, q[1] + b) in at_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
missed = [q for q in standing if not near(q)]
check(not missed and len(standing) == 11, f"every trainer, the guide, the veteran and Iris are reached ({len(standing)} people, missed {missed})")
prev0, _ = _reach(False)
check(not any(abs(s[0][0] - 27) + abs(s[0][1] - 3) == 1 for s in prev0), "without the hands Iris isn't reached")
good = {s for s in prev if s[0] in ((27, 49), (27, 4))}
todo = list(good)
while todo:
    s = todo.pop()
    for q in back.get(s, ()):
        if q in prev and q not in good:
            good.add(q); todo.append(q)
stuck = [s for s in prev if s not in good]
check(not stuck, f"from anywhere, in any pose, the door or Iris can still be reached ({len(prev)} places, stuck {stuck[:3]})")

print("3) walked in the game: Bulbapedia's way up - the east statue's two hands, then the middle statue's, to Iris")
_barred(tuple([False] * 6))
for k in TR:   # (beaten: no one steps out to battle on the way)
    flags["w1_gym_" + k] = True
t = town("PAST_OPELUCID_CITY", (27, 49), "gym", face=(0, -1))
WAY = ("rruuuuuuuuuurrrrrdddddrrrrrrrrrruuulululllluuuurrururrrrururuuuullulluluuullllllrrrrrruuuuuuuuuurrrrrrrrrrrrddddddddddl"
       "llllllllluuuuuuuuuuuuuuuuuuuuururrrrrrrrrrdddddddddddddddddddldlllllllllllldddddddlllllllrllllluuuuuuuuuullllllllllll"
       "ddddddddddrrrrrrrrrrruuuuuuuuuuuuuuuuuuuuuuu")
D = {"r": (1, 0), "l": (-1, 0), "d": (0, 1), "u": (0, -1)}
hands, lost = [], None
for i, c in enumerate(WAY):
    was = tuple(t.player)
    t.anim = 0
    t._step_tile(*D[c]); settle(3)
    t.anim = 0
    if tuple(t.player) == was:
        lost = (i, was, c); break
    if "%d,%d" % tuple(t.player) in fl:
        hands.append(tuple(t.player))
check(lost is None and tuple(t.player) == (27, 4), f"up to Iris ({t.player}, stopped at {lost})")
check(hands == [(36, 22), (48, 22), (33, 27), (33, 27), (21, 27)], f"by the hands: the east statue's west and east, the middle's ({hands})")
flags.pop("past_badge_legend", None)
talk(t, "Iris")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
check(type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), f"Iris battles ({type(cur).__name__})")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
