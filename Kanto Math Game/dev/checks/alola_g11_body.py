# Alola gap G11 (12-14, Tip G): Festival Plaza - Ultra Moon's own plaza walked in live 3D (smplaza.py), the MENU in and
# back out, Sophocles, Plaza Rank and Festival Coins, the seven shops and the visitors' requests (src/world/festival_plaza.py).
# The clock is festival_plaza.NOW. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g11
import datetime
import json
import os
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
SHOTS = os.path.join(S, "alola_g11")
os.makedirs(SHOTS, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
story.enter_region("ALOLA")
flags = story.story_flags
from src.world import festival_plaza as fp
from src.states.systems import home_menu
fp.NOW = datetime.datetime(2026, 12, 14, 10, 30)
fp.RNG = random.Random(7)
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
GEOK = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))["FESTIVAL_PLAZA"]["keepers"]


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, os.path.join(SHOTS, name))


def flat(m):
    return [c for o in m.get("people", []) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) The plaza from Ultra Moon's file")
m = TM.get("FESTIVAL_PLAZA") or {}
check(bool(m) and len(m["art"]) == 40 and len(m["art"][0]) == 40, "FESTIVAL_PLAZA is built, 40 x 40")
check((m.get("roofs") or {}).get("_picture", {}).get("f") == "sm_ground/FESTIVAL_PLAZA.png"
      and os.path.exists("assets/3d/alola/FESTIVAL_PLAZA.npz"), "its scene: Ultra Moon's castle, ring and shops")
ppl = flat(m)
shops = sorted(c["event"]["shop"] for c in ppl if (c.get("event") or {}).get("shop"))
check(shops == sorted(fp.SHOPS), "a keeper for each of the six shops (%s)" % shops)
check(sum(1 for c in ppl if (c.get("event") or {}).get("guest") is not None) == fp.GUESTS, "ten visitors round the ring")
check(any(c.get("text") == "Sophocles" for c in ppl), "Sophocles at the castle steps")
check(m["art"][fp.START[1]][fp.START[0]] in '."', "you arrive on open ground at the foot of the steps")
ctr = [s for s in TM["HAUOLI_OUTSKIRTS"]["rooms"]["center"].get("scenes", []) if s.get("flag") == "sm_center_tour"]
check(ctr and any("Festival Plaza" in l for l in ctr[0]["call"]), "Lillie mentions it on Route 1's Center tour")

print("2) The MENU takes you there and back")
flags.pop(fp.UNLOCK, None)
st = town("HAUOLI_CITY", (19, 28))
check("PLAZA" not in [t for t, _c, _b in home_menu.entries_for(st)], "not before Lillie's tour")
flags[fp.UNLOCK] = True
check("PLAZA" in [t for t, _c, _b in home_menu.entries_for(st)], "on the MENU after it")
WAS = tuple(st.player)   # (where town() stood you; the game keeps it in last_spot)
next(c for t, c, _b in home_menu.entries_for(st) if t == "PLAZA")()
st = until(("CityState",), 400); settle(60)
check(story.current_area_key == fp.AREA and tuple(st.player) == fp.START, "into the plaza at the steps (%s %s)" % (
    story.current_area_key, tuple(getattr(st, "player", ()))))
check(flags.get("al_plaza_met") and "Sophocles" in heard(), "Sophocles greets you the first time")
check(st._live() is not None, "drawn live in 3D")
shot("01_arrive.png")
for nm, (x, y) in (("02_lottery.png", (11, 30)), ("03_back.png", (20, 5)), ("04_east.png", (33, 19))):
    g.walk_town_pos = (fp.AREA, (x, y), (0, 1)); g.change_state(CityState(g)); settle(30)
    shot(nm)
st = g.current_state

print("3) Plaza Rank by the game's table")
check([fp.need(r) for r in (1, 2, 4, 10, 11, 20, 21, 30, 31, 101)] == [6, 16, 61, 451, 551, 1451, 1571, 2651, 2801, 18851],
      "FC to leave ranks 1, 2, 4, 10, 11, 20, 21, 30, 31, 101")
check([fp.requests_open(r) for r in (1, 10, 11, 25, 35, 45, 60)] == [5, 5, 6, 7, 8, 9, 10], "visitors with requests by rank")
_back = (flags.get(fp.FLAG) or {}).get("back")   # (a fresh plaza for the sums, still remembering where you came from)
flags[fp.FLAG] = {"back": _back}
s = fp.state(story)
out = fp.pay(story, 40)
check(s["rank"] == 2 and s["fc"] == 40 and s["due"] == 2, "40 FC at once: one rank only (%d)" % s["rank"])
fp.pay(story, 1)
check(s["rank"] == 3, "the next payout gives the next rank")
fp.spend(story, 30)
check(s["fc"] == 11 and s["earned"] == 41, "spending doesn't lower what you've earned")
before = dict(s["shops"]); bag = dict(story.inventory)
got = fp.reward(story, random.Random(3))
check(got and s["due"] == 0 and (s["shops"] != before or story.inventory != bag), "Sophocles's reward: a better shop or an item")
check(fp.reward(story) is None, "one reward a rank")

print("4) The shops")
said.clear()
fp.pay(story, 500)
show = lambda ls: said.extend(ls)
p0 = story.player_team[0]
fp.event(st, {"shop": "lottery"}, [], show)
check(any("received" in l or "Poke Balls" in l for l in said), "the lottery's free draw: a prize")
said.clear(); fp.event(st, {"shop": "lottery"}, [], show)
check("today's draw" in heard(), "once a day")
fc = s["fc"]; said.clear()
fp.event(st, {"shop": "haunted"}, [], show); settle(40)
g.current_state.pick(p0); settle(5)
check(s["fc"] == fc - 10 and "came back with" in heard(), "the haunted house: 10 FC, and an item")
evs0 = dict(getattr(p0, "evs", {}) or {}); fc = s["fc"]
fp.event(st, {"shop": "bouncy"}, [], show); settle(40)
g.current_state.pick(("Course F: Speed", "SPEED")); settle(5)
g.current_state.pick(p0); settle(5)
check(int(p0.evs.get("SPEED", 0)) == int(evs0.get("SPEED", 0)) + fp.BOUNCY_COST[s["shops"]["bouncy"]][1]
      and s["fc"] == fc - fp.BOUNCY_COST[s["shops"]["bouncy"]][0], "the bouncy house: effort points in Speed")
said.clear(); fp.event(st, {"shop": "bouncy"}, [], show); settle(40)
check(all("SPEED" != v[1] for _l, v in g.current_state.choices), "each course once a day")
g.current_state.pick(None); settle(5)
p0.level = 20; p0.evo_due = False; fc = s["fc"]
fp.event(st, {"shop": "food"}, [], show); settle(40)
g.current_state.pick(("Rare Breakfast", 4, 29)); settle(5)
g.current_state.pick(p0); settle(5)
check(p0.level == 21 and not p0.evo_due and s["fc"] == fc - 4, "the food stall: a level, no evolving")
balls = int(story.balls_left)
fp.event(st, {"shop": "goody"}, [], show); settle(40)
g.current_state.pick(("Ball Set A", 12, "POKE_BALLS")); settle(5)
check(int(story.balls_left) == balls + 12, "the goody shop: twelve Poke Balls")
fp.event(st, {"shop": "fortune"}, [], show); settle(40)
g.current_state.pick(True); settle(5)
check((s.get("luck") or {}).get("day") == "2026-12-14" and "luck" in heard(), "the fortune teller: today's luck")
check("dye" not in fp.SHOPS and "dye" not in GEOK, "no Dye House (Jordan 12-14): its pad stands empty")

print("5) Visitors' requests")
have = [i for i in range(fp.GUESTS) if fp.request(story, i)]
check(len(have) == fp.requests_open(s["rank"]), "this hour: %d visitors with requests" % len(have))
check(fp.request(story, have[0]) == fp.request(story, have[0]), "the same request all hour")
s["luck"] = {"day": "2026-12-14", "where": "plaza", "deg": "good"}
rec = next((i for i in have if fp.request(story, i)[0] == "recommend"), None)
if rec is not None:
    k, n = fp.request(story, rec)
    right = sorted(fp.RECOMMEND[n][2])[0]
    fc = s["fc"]
    fp.event(st, {"guest": rec, "name": "Guest"}, [], show); settle(40)
    g.current_state.pick(right); settle(5)
    check(s["fc"] == fc + fp.RECOMMEND_FC * 3 and fp.request(story, rec) is None, "the right shop: 5 FC, x3 with good luck")
other = next((i for i in have if fp.request(story, i) and fp.request(story, i)[0] != "recommend"), None)
if other is not None:
    fc = s["fc"]
    fp.event(st, {"guest": other, "name": "Guest"}, [], show); settle(40)
    if type(g.current_state).__name__ == "PickListState":
        g.current_state.pick(g.current_state.choices[0][1]); settle(5)
    check(s["fc"] > fc and fp.request(story, other) is None, "a questionnaire or a story pays too")
fp.NOW = datetime.datetime(2026, 12, 14, 11, 30)
check(sum(1 for i in range(fp.GUESTS) if fp.request(story, i)) == fp.requests_open(s["rank"]), "next hour: new requests")

print("6) Back where you were")
st = g.current_state
g.change_state(CityState(g)); settle(20); st = g.current_state
next(c for t, c, _b in home_menu.entries_for(st) if t == "PLAZA")()
st = until(("CityState",), 400); settle(40)
check(story.current_area_key == "HAUOLI_CITY" and tuple(st.player) == WAS, "the MENU takes you back to where you were in Hau'oli (%s %s)" % (
    story.current_area_key, tuple(getattr(st, "player", ()))))

print("7) The Battle Agency (Tip G2)")
from src.world import battle_agency as ba
BATTLES = ("TrainerIntroState", "TrainerBattleState")
flags.pop(ba.TRIAL, None)
st = town(fp.AREA, fp.START); said.clear()
fp.event(st, {"agency": True}, [], show)
check("trial" in heard(), "the desk at the castle gate: shut till Sophocles's trial")
flags[ba.TRIAL] = True
a = ba.state(story)
check([ba.needed(x) for x in (0, 9, 10, 25, 45, 50)] == [1, 1, 2, 3, 5, 5], "challenges a grade: 1 to grade 9 ... 5 from 40")
check([ba.coins(0, w) for w in range(4)] == [5, 20, 65, 200] and ba.coins(49, 3) == 935 and ba.coins(50, 1) == 270,
      "Festival Coins by the game's table")
scr = ba.screen(g)
check(len(set(scr)) == 3 and scr == ba.screen(g), "three Pokemon on the screen, the same all day")
own = [(p.id, p.level) for p in story.player_team]
candy = story.inventory.get("RARE_CANDY", 0)
fp.event(st, {"agency": True}, [], show); settle(40)
g.current_state.pick("start"); settle(5)
g.current_state.pick(scr[0]); settle(5)
check(len(g.current_state.choices) == 11, "invite a visitor (ten, each borrowing one today) or a Festival Fan")
g.current_state.pick(g.current_state.choices[0][1]); settle(5)
g.current_state.pick(g.current_state.choices[-1][1]); settle(60)
cur = until(BATTLES, 400)
b = getattr(cur, "next_state", None) or cur
r0 = ba.rental(g, scr[0])
check(type(cur).__name__ in BATTLES and story.player_team[0].id == r0["id"] and story.player_team[0].held_item == r0["held"]
      and all(p.level == 50 for p in story.player_team) and all(p.level == 50 for p in b.opponent_team),
      "battle 1: three rentals (with their own items) at Lv. 50, against a Tree Trainer at Lv. 50")
shot("05_agency_battle.png")
fc = fp.state(story)["fc"]
for _n in range(3):
    win(until(BATTLES, 400))
settle(80)
check(a["grade"] == 1 and fp.state(story)["fc"] >= fc + 200 and story.inventory.get("RARE_CANDY", 0) == candy + 1,
      "three wins: 200 FC, grade 1, a Rare Candy (grade %d)" % a["grade"])
check([(p.id, p.level) for p in story.player_team] == own, "your own team back after the challenge")
check(a["rental"] is None, "a new grade: the rentals go back")
a["grade"], a["cleared"] = 9, 0
boss = ba.foe(g, 2)
check(ba.is_boss(story, 2) and not ba.is_boss(story, 1) and boss["name"] == "Sophocles"
      and set(boss["team"]) <= {738, 777, 466, 76, 462}, "grade 9's last battle: the boss, Sophocles (%s)" % boss["team"])
check(ba.foe(g, 0)["team"] == ba.foe(g, 0)["team"], "the same opponents all day")
a["grade"], a["cleared"] = 1, 0

print("8) Episode RR's prologue (Tip G2)")
HOME = TM["HAUOLI_OUTSKIRTS"]["rooms"]["home"]
hp = flat(HOME)
check(any((c.get("event") or {}).get("rr_start") for c in hp)
      and all("al_rr_plaza" in c["condition"] for c in hp if (c.get("event") or {}).get("flag") == "al_rr_start"),
      "Sophocles at your door after the title, Lillie's call to Aether after the plaza")
check(not any(c.get("facility") == "agency" for c in flat(TM["ROYAL_AVENUE"])), "Royal Avenue's old Agency counter is gone")
for k in (ba.RR_DONE, ba.RR_ON, fp.RR_LOOK, "al_rr_plaza_seen"):
    flags.pop(k, None)
st = town("HAUOLI_CITY", WAS); said.clear()
fp.event(st, {"rr_start": True}, [], show); settle(40)
st = until(("CityState",), 400); settle(80)
from src.dungeon import art as _art
pic = _art._version_file((st.town_map.get("roofs") or {}).get("_picture") or {})
check(story.current_area_key == fp.AREA and flags.get(ba.RR_ON) and "rainbow R" in heard() and str(pic).endswith("FESTIVAL_PLAZA_RR.png"),
      "Sophocles takes you to the plaza in Team Rainbow Rocket's castle (%s)" % pic)
check(st._live() is not None, "Rainbow Rocket's castle drawn live in 3D")
shot("06_rr.png")
eject = story.inventory.get("EJECT_BUTTON", 0)
fp.event(st, {"rr_grunt": True}, [], show); settle(40)
g.current_state.pick(g.current_state.choices[0][1]); settle(60)
cur = until(BATTLES, 400)
b = getattr(cur, "next_state", None) or cur
check(sorted(p.id for p in b.opponent_team) == [20, 24, 42] and all(p.level == 50 for p in story.player_team + b.opponent_team),
      "the Grunt's Raticate, Arbok and Golbat against your rentals, all Lv. 50")
win(cur); settle(80)
check(flags.get(ba.RR_DONE) and not flags.get(ba.RR_ON) and story.inventory.get("EJECT_BUTTON", 0) == eject + 1
      and [(p.id, p.level) for p in story.player_team] == own, "the Rockets thrown out, an Eject Button, your team back")
settle(200); st = g.current_state
said.clear(); fp.event(st, {"sophocles": True}, [], show); settle(40)
g.current_state.pick("look"); settle(20)
check(not flags.get(fp.RR_LOOK), "Sophocles changes the castle back on request")
g.walk_town_pos = (fp.AREA, (20, 33), (0, -1)); g.change_state(CityState(g)); settle(30)
shot("07_after.png")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
