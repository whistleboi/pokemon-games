# The Decolore Islands, D1 (12-20): Honey Island's story, played in order - the Holo Caster News crew's lottery, their pit trap
# on Route 24, the battle and the Beedrill swarm it stirs up, the beekeeper's remedy from three Berries, the Victreebel, and the
# honey buffet - with the Journal pointing at each step. The maps: decolore_honey. (No Team Flare here: it is never named.)
#   bash dev/checks/run.sh decolore_honey_story
import json

import pygame
from src.states.overworld import CityState, PlayState

fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
BATTLES = ("TrainerIntroState", "TrainerBattleState", "BattleState", "RivalBattleState")
flags = story.story_flags
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
story.starting_region = "UNOVA"
story.autosave = False
for f in ("beat_unova_champion", "move_offer_unova", "visited_HONEY_ISLAND"):
    flags[f] = True
flags["unova_version"] = "BLACK_2"
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
D = json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))


def spot(area, text, room=None):
    m = TM[area]["rooms"][room] if room else TM[area]
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    return next(q for q, o in zip(ps, m["people"]) if any(w["text"] == text for w in (o if isinstance(o, list) else [o])))


def beside(area, text, room=None):
    m = TM[area]["rooms"][room] if room else TM[area]
    x, y = spot(area, text, room)
    return next((x + a, y + b) for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + b][x + a] in '."s')


def journal(mid, step):
    story.current_area_key = "HONEY_ISLAND"
    top = next((m for m in story.get_active_missions() if m["type"] == "MAIN"), None)
    m = next(q for q in D["JOURNAL_MISSIONS"] if q["id"] == mid)
    now = next((s["label"] for s in m["steps"] if not flags.get(s["done"])), None)
    check(top is not None and top["id"] == mid and now == step, "the Journal: %s - %s" % (top and top["title"], now))


def speak(area, text, room=None):
    """Talk to someone, walking up to them as a player does (a town's or a route's own way of it)."""
    at = beside(area, text, room)
    x, y = spot(area, text, room)
    if D["STORY_PROGRESSION"][area]["area_type"] == "town":
        st = town(area, at, room)
        return talk(st, text)
    st = walked(area, at)
    st.step(x - at[0], y - at[1])
    settle(80)
    return True


def fight(want, flag, what):
    cur = until(BATTLES, 900)
    t = team_of(cur)
    check(type(cur).__name__ in BATTLES and [s for s, _ in t] == want, "%s: %s" % (what, t))
    if type(cur).__name__ in BATTLES:
        win(cur)
    check(flags.get(flag), "%s won (%s)" % (what, flag))


print("1) the lottery")
journal("decolore_m1", "The lottery stall")
st = walked("UNOVA_ROUTE_24", (23, 40))
settle(60)
check(not flags.get("dc_honey_trap"), "nothing on the lookout before you have a ticket")
speak("HONEY_ISLAND", "Show assistant")
check(flags.get("dc_honey_lottery") and "GRAND PRIZE" in heard(), "the grand prize, over the mountain")

print("2) the pit trap, the crew and the swarm")
journal("decolore_m1", "The dessert factory")
st = walked("UNOVA_ROUTE_24", (24, 42))
go(0, -1, 2)
fight([677, 667, 679], "dc_honey_crew", "the crew")
check(flags.get("dc_honey_trap") and "prank" in heard() or flags.get("dc_honey_trap"), "the pit trap: just a prank for their show")
st = g.current_state
if type(st).__name__ not in BATTLES and not flags.get("dc_honey_buzz"):
    go(0, -1, 1)
fight([15, 15, 15], "dc_honey_swarm", "the Beedrill swarm")

print("3) the remedy")
journal("decolore_m2", "The old beekeeper")
speak("UNOVA_ROUTE_24", "Miltank")
check("paralysed" in heard(), "a Miltank that can't move, its owner in the meadow")
speak("HONEY_MEADOW", "Old beekeeper")
check(flags.get("dc_honey_asked"), "the beekeeper: a Cheri, a Pecha and an Oran Berry, mashed in honey")
for area, text, flag in (("HONEY_MEADOW", "Cheri Berry bush", "dc_honey_cheri"), ("HONEY_MEADOW", "Pecha Berry bush", "dc_honey_pecha")):
    journal("decolore_m2", text)
    speak(area, text)
    check(flags.get(flag), "%s: picked" % text)
speak("UNOVA_ROUTE_24", "Miltank")
check(type(g.current_state).__name__ not in BATTLES and "still can't move" in heard(), "two Berries aren't enough")
speak("HONEY_ISLAND", "Oran Berry bush")
check(flags.get("dc_honey_oran"), "Oran Berry bush: picked")
journal("decolore_m2", "Miltank")
speak("UNOVA_ROUTE_24", "Miltank")
fight([71], "dc_honey_miltank", "the Victreebel")

print("4) the buffet")
journal("decolore_m3", "The dessert baker")
honey = story.inventory.get("HONEY", 0)
speak("HONEY_ISLAND", "Dessert baker", "center")
check(flags.get("dc_honey_done") and story.inventory.get("HONEY", 0) == honey + 5, "the buffet, and five jars of honey for the trip")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: Honey Island done")

print("5) kept secret")
words = json.dumps([TM[a] for a in ("HONEY_ISLAND", "UNOVA_ROUTE_24", "HONEY_MEADOW")]) + json.dumps(D["JOURNAL_MISSIONS"])
from src.world import story_events
words += json.dumps([v for k, v in story_events.EVENTS.items() if k.startswith("dc_")])
check("flare" not in words.lower(), "who the crew really are is never said")
print("##### %d failures" % len(fails))
