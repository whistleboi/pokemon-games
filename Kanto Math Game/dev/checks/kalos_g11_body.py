# Kalos canon gap G11 (12-14, ROADMAP_KALOS "Canon gaps", Jordan's picks): Legends: Z-A's Royale nights - a night Battle
# Zone on one boulevard (by turns), points for wins (Z-A's ticket costs, wins scaled), three Bonus Cards a night, a
# Challenger's Ticket for every promotion match and reward match; Lumiose's own clock, moved on by a rest (the Wild Zone
# gates follow it). src/world/kalos_royale.py, src/world/game_clock.py rest_until.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g11
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.systems.pick_list import PickListState
from src.world import kalos_royale as kr, kalos_wild_zones as wz, game_clock

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState", "WildBattleState")
flags = story.story_flags
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True})
flags.update({"za_mm%02d" % n: True for n in range(1, 4)})
story.current_area_key = "LUMIOSE_CITY"
game_clock.bind(story)


def opts(o):
    return o if isinstance(o, list) else [o]


def people(area, room=None):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    return m, list(zip(ns, m["people"]))


def near(area, text, room=None):
    m, ps = people(area, room)
    for (x, y), o in ps:
        if any(isinstance(c, dict) and str(c.get("text", "")).rstrip() == text for c in opts(o)):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def to_hour(h):
    game_clock.rest_until(story, story.get_current_region(), h)


print("1) the tickets: Z-A's costs, wins scaled")
costs = {r[0]: r[2] for r in kr.TICKETS}
check(costs["za_mm04"] == 1000 and costs["za_mm14"] == 36000 and costs["za_mm35"] == 45000 and costs["za_royale_1"] == 50000,
      "Bulbapedia's costs: Rank Y 1,000, Rank E 36,000, Rank A 45,000, a reward match 50,000")
check(len(kr.TICKETS) == 30 and "za_mm39_battle" in costs, "ten promotion matches and twenty reward matches (the 15th your partner's)")
check(kr.next_ticket(story)[0] == "za_mm04" and kr.per_win(story) in (300, 400), f"first: Rank Y, about three wins ({kr.per_win(story)} a win)")
gated = {}
for k, m in _tm.items():
    if not k.startswith("LUMIOSE"):
        continue
    for part in [m] + list((m.get("rooms") or {}).values()):
        for o in part.get("people") or []:
            for c in opts(o):
                if isinstance(c, dict):
                    for cd in c.get("condition") or []:
                        if isinstance(cd, str) and "kalos_royale:ticket:" in cd:
                            gated.setdefault(cd.split(":")[-1], set()).add(cd.startswith("not:"))
check(set(gated) == set(kr.FLAGS) and all(v == {True, False} for v in gated.values()),
      f"every one of the thirty: the match with a ticket, a word about the Battle Zone without ({len(gated)})")

print("2) Lumiose's own clock: a rest moves it, and the gates follow")
to_hour(12)
check(game_clock.now().hour == 12 and kr.night_id() is None and not kr.is_open(story), f"midday: no Battle Zone ({game_clock.now():%H:%M})")
z_day = wz.today(story, 0)
said.clear()
hz = _tm["LUMIOSE_PLAZAS"]["rooms"]["hotel_z"]
seat = next(k for k, e in (hz.get("sign_events") or {}).items() if (e.get("event") or {}).get("bench"))
from src.states.overworld.common import _run_story_event
st = town("LUMIOSE_PLAZAS", (2, 9), room="hotel_z")
_run_story_event(st, hz["sign_events"][seat]["event"], lambda c: True, lambda lines: said.extend(lines)); settle(30)
pk = until(("PickListState",), 200)
check(isinstance(pk, PickListState) and "NIGHTFALL" in pk.choices[0][0], f"Hotel Z's lobby seat: rest until nightfall ({getattr(pk, 'choices', None)})")
if isinstance(pk, PickListState):
    pk.pick(True); settle(60)
check(game_clock.now().hour == 20 and kr.night_id() is not None, f"rested: it's nightfall in Lumiose ({game_clock.now():%H:%M})")
check(wz.today(story, 0) != z_day or len(wz.open_zones(story, 0)) < 2, "the Wild Zone gate turned with it (nightfall)")

print("3) the Battle Zone: tonight's boulevard, five Trainers")
gt = kr.gate_tonight()
key = wz.GATES[gt][0]
check(kr.is_open(story) and all(kr.stands(story, gt, k) for k in range(kr.SPOTS))
      and not any(kr.stands(story, (gt + 1) % 5, k) for k in range(kr.SPOTS)), f"tonight on {kr.BOULEVARDS[gt]}, nowhere else")
name = kr.trainer(gt, 0)[4]
p0, w0 = kr.points(story), kr.per_win(story)
st = town(key, near(key, name))
check(talk(st, name), f"{name} stands there at night")
cur = until(BATTLES, 900)
check(type(cur).__name__ in BATTLES, f"a battle ({type(cur).__name__})")
b = getattr(cur, "next_state", None) or cur
team = [(p.id, p.level) for p in (getattr(b, "opponent_team", None) or [])]
lv = kr.next_ticket(story)[4]
check(team and all(lv - 1 <= l <= lv for _i, l in team), f"Wild Zone Pokemon at the night's level, Lv. {lv} ({team})")
win(cur); settle(200)
paid = 1000 if flags.get("za_ticket_za_mm04") else 0   # (a lucky Bonus Card night: the ticket in one win, its points spent)
check(kr.points(story) + paid >= p0 + w0 and not kr.stands(story, gt, 0), f"points for the win, gone for tonight ({kr.points(story)})")

_had = {k: flags.pop(k) for k in list(flags) if k.startswith("za_ticket_")}
_short = []
for _row in kr.TICKETS:
    if not kr.done(story, _row[0]):
        if kr.next_ticket(story)[0] == _row[0] and kr.per_win(story) * _row[3] < _row[2]:
            _short.append(_row[1])
        flags["za_ticket_" + _row[0]] = True
for k in [k for k in flags if k.startswith("za_ticket_")]:
    flags.pop(k)
flags.update(_had)
check(not _short, f"every ticket in the wins planned for it ({_short})")

print("4) Bonus Cards and the ticket")
cs = kr.cards()
check(len(cs) == 3 and cs == kr.cards() and cs[0][0] == "type", f"three cards a night ({[kr.card_text(c) for c in cs]})")
flags["za_points"] = 0
for k in list(flags):
    if k.startswith("za_ticket_") or k.startswith("za_bz_card") or k.startswith("za_bz_wins"):
        flags.pop(k)
pw = kr.per_win(story)
got = kr.win(story, gt, 1, [cs[0][1]], False)
want = pw + pw * (2 if cs[0][2] else 1) + pw * (2 if cs[1][2] else 1)
check(kr.points(story) == want or flags.get("za_ticket_za_mm04"), f"a win with the card's type leading, none fainted: two cards paid ({got})")
kr.win(story, gt, 2, [], True)
kr.win(story, gt, 3, [], True)
check(bool(flags.get("za_ticket_za_mm04")) and kr.next_ticket(story)[0] in ("za_mm06", "za_mm07"),
      f"enough points: the Rank Y ticket, then on to the next ({kr.points(story)} points, next {kr.next_ticket(story)[1]})")
check(story.get_current_region() == "LUMIOSE" and not (flags.get("clock_shift_minutes") or {}).get("KALOS"), "the rest moved Lumiose's clock, not Kalos's")

print("5) the promotion match wants its ticket")
flags.pop("za_ticket_za_mm04")
st = town("LUMIOSE_CITY", near("LUMIOSE_CITY", "Driver Zach"))
said.clear(); talk(st, "Driver Zach"); settle(120)
check("Challenger's Ticket" in heard() and type(g.current_state).__name__ not in BATTLES, f"no ticket: no match ({heard()[:70]})")
flags["za_ticket_za_mm04"] = True
st = town("LUMIOSE_CITY", near("LUMIOSE_CITY", "Driver Zach"))
talk(st, "Driver Zach")
cur = until(BATTLES, 900)
check(type(cur).__name__ in BATTLES, f"the ticket: Zach's match ({type(cur).__name__})")
win(cur); settle(200)
check(flags.get("za_mm04") and kr.has_ticket(story, "za_mm04"), "Rank Y")

print("6) the Royale app, and morning")
said.clear()
_run_story_event(g.current_state, {"world": "kalos_story", "royale_app": True}, lambda c: True, lambda lines: said.extend(lines)); settle(30)
check("points" in heard() and "Challenger's Ticket for Rank" in heard(), f"the app: points and the next ticket ({heard()[:90]})")
to_hour(6)
check(kr.night_id() is None and not kr.is_open(story), "morning: the Battle Zone's closed")
check(not any(kr.condition(story, "bz:%d:%d" % (g2, k)) for g2 in range(5) for k in range(5)), "no Trainer out by day")

print(f"##### {len(fails)} failures")
