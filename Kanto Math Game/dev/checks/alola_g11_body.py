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
check(shops == sorted(fp.SHOPS), "a keeper for each of the seven shops (%s)" % shops)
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
said.clear(); fp.event(st, {"shop": "dye"}, [], show)
check("clothes" in heard(), "the dye house: no clothes to dye")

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

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
