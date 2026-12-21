# The Paladin Tower (D11, 12-21; Jordan: "add a few optional areas and a Trainer Tower", "Own islet", "Yes, build the Paladin Tower"):
# FireRed's Trainer Tower rules on an islet east of Paladin, after the tournament. The islet, the Queen's stop, the lobby, eight floors
# and the roof; the trainers (Unova's, Gen 5 or earlier); then a climb of each kind played on the walked islet - the counter, every
# floor's trainers, the stairs that open, a loss that sends you down, the owner's time and prize - and Sevii's tower left as it was.
#   bash dev/checks/run.sh decolore_tower
import json
import os

import pygame
from src.states.overworld import CityState, PlayState
from src.world import paladin_tower as PT, trainer_tower as TT

fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
BATTLES = ("TrainerIntroState", "TrainerBattleState", "BattleState")
flags = story.story_flags
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
story.starting_region = "UNOVA"
story.autosave = False
for f in ("beat_unova_champion", "move_offer_unova", "past_hall_of_fame", "dc_pa_done"):
    flags[f] = True
flags["unova_version"] = "BLACK_2"
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
TM = TM.get("maps", TM)
D = json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))
P = json.load(open("assets/data/paladin_tower.json", encoding="utf-8"))
SHEETS = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["trainers_UNOVA"]
AREA = "PALADIN_TOWER_ISLE"

print("The islet and the Queen's stop")
I = TM.get(AREA) or {}
check(D["STORY_PROGRESSION"].get(AREA, {}).get("subregion") == "DECOLORE", "the islet is one of the Decolore Islands")
check(os.path.exists("assets/3d/decolore/PALADIN_TOWER_ISLE.npz"), "its 3D scene (X's Battle Maison on the rock)")
q = next(o for o in TM["DECOLORE_FERRY"]["people"] for o in (o if isinstance(o, list) else [o]) if o.get("text") == "Porter")
stop = next((c for c in q["event"]["travel_choices"] if c["to"] == AREA), None)
check(stop and stop["requires"] == ["dc_pa_done"], "the Queen's Porter sails there once the tournament is won")
check("v" in I.get("exits", {}) and I["exits"]["v"] == "DECOLORE_FERRY", "and the islet's pier takes you back aboard")
R = I.get("rooms") or {}
check(list(I.get("inside", {}).values()) == ["lobby"] and {"lobby", "roof"} | {"f%d" % n for n in range(1, 9)} <= set(R),
      "its door: the lobby, eight floors and the roof (%d rooms)" % len(R))
check(R["lobby"]["exits"].get("^") == "ROOM:f1" and R["lobby"]["barred"][0]["until"]["condition"] == ["pt_on"], "the lobby's stairs: challengers only")
for n in range(1, 9):
    r = R["f%d" % n]
    up, down = r["exits"].get("^"), r["exits"].get("v")
    check(up == "ROOM:" + ("roof" if n == 8 else "f%d" % (n + 1)) and down == "ROOM:" + ("lobby" if n == 1 else "f%d" % (n - 1))
          and r["barred"][0]["until"]["condition"] == ["pt_floor_%d" % n], "%dF: up to %s once pt_floor_%d, down to %s" % (n, up[5:], n, down[5:]))
roof = [o for o in R["roof"]["people"] for o in (o if isinstance(o, list) else [o])]
check(any(o["event"].get("tt") == "owner" for o in roof) and any(o["event"].get("lift") for o in roof), "the roof: the owner, and a lift down")

print("The trainers")
check(sorted(P["climbs"]) == sorted(TT.CLIMBS) and all(len(v) == 8 for v in P["climbs"].values()), "four climbs of eight floors")
bad = [(k, m["id"]) for k, f in P["floors"].items() for t in f["trainers"] for m in t["mons"] if not 1 <= int(m["id"]) <= 649]
check(not bad, "every Pokemon from Gen 5 or earlier %s" % bad[:3])
check(all(len(t["mons"]) == 6 for f in P["floors"].values() for t in f["trainers"]), "six Pokemon each, for FireRed's picks")
kinds = {k: f["type"] for k, f in P["floors"].items()}
check(all(len(P["floors"][k]["trainers"]) == {"SINGLE": 1, "DOUBLE": 2, "KNOCKOUT": 3}[v] for k, v in kinds.items()), "one, a pair, or three to a floor")
check({kinds[k] for k in P["climbs"]["MIXED"]} == {"SINGLE", "DOUBLE", "KNOCKOUT"}, "the Mixed climb mixes all three")
pics = {p[1] for f in P["floors"].values() for t in f["trainers"] for p in t["people"]}
check(all(os.path.exists("assets/graphics/sprites/trainers/" + p) and p in SHEETS for p in pics), "Black 2's portraits, each with its walking sheet (%d)" % len(pics))
check(set(P["prizes"]) == set(TT.CLIMBS), "a prize for each climb: %s" % P["prizes"])
here = {o["condition"][0] for n in range(1, 9) for o in R["f%d" % n]["people"] for o in (o if isinstance(o, list) else [o])}
want = {"pt_here_" + nm.replace(" ", "_") for c in TT.CLIMBS for nm in PT.on_climb(c)}
check(here == want, "every climber stands on their floor, shown by the climb's own flag (%d)" % len(want))


def floor_room(st):
    if getattr(st, "room", None):
        return st.room
    run = getattr(st, "run", None)
    rf = ((getattr(run, "recipe", None) or {}).get("art") or {}).get("room_floors") or {}
    return next((r for r, i in rf.items() if i == getattr(run, "index", -1)), None)


def on_floor(room, at):
    return town(AREA, at, room)


def counter(choice):
    st = on_floor("lobby", PT.LOBBY)
    said.clear()
    talk(st, "Receptionist")
    pl = until(("PickListState",), 300)
    if type(pl).__name__ != "PickListState":
        return False
    pl.pick(choice)
    settle(200)
    return True


print("A climb of each kind, walked")
story.player_team = [mk(i) for i in (149, 248, 376, 445, 635, 609)]
from src.world import levels
levels.set_team(story.player_team, [70] * 6, exact=True)
times = {}
for c in TT.CLIMBS:
    ok = counter(c)
    st = g.current_state
    check(ok and flags.get("pt_on") and PT.climb(story) == c and floor_room(st) == "lobby",
          "%s: signed up at the counter, the clock running, set down in the lobby (%s)" % (c, floor_room(st)))
    lost_once = c == "DOUBLE"
    for n in range(1, 9):
        st = on_floor("f%d" % n, (16, 7))
        check(floor_room(st) == "f%d" % n and PT._T._floor_here(st) == n and (16, 0) in st.barred, "  %dF: on the floor (%s), the stairs up shut" % (n, floor_room(st)))
        f = PT._T.floor_data(story, n)
        names = [t["name"] for t in f["trainers"]]
        for _round in range(3 if f["type"] == "KNOCKOUT" else 1):
            st = g.current_state
            if type(st).__name__ not in BATTLES:
                who = next(nm for nm in names if any(isinstance(o, dict) and o.get("text", "").strip() == (nm.split(" & ")[0] if " & " in nm else nm)
                                                     and st._shown(o) for v in st.people.values() for o in _opts(v)))
                talk(st, who.split(" & ")[0])
            cur = until(BATTLES, 400)
            t = team_of(cur)
            check(type(cur).__name__ in BATTLES and t and all(l == 70 for _s, l in t),
                  "    %s, %s: their Pokemon at your strongest's level %s" % (f["type"], names[_round] if f["type"] == "KNOCKOUT" else names[0], t))
            if lost_once and n == 2:
                b = cur.next_state if getattr(cur, "next_state", None) else cur
                g.change_state(b); settle(1)
                b.player_won = False
                nxt = PT.after_battle(g, b.facility, False)
                nxt()
                settle(200)
                check(not flags.get("pt_on") and floor_room(g.current_state) == "lobby" and story.current_area_key == AREA,
                      "    lost: the challenge over, back down in the lobby (%s)" % floor_room(g.current_state))
                break
            win(cur)
        if lost_once and n == 2:
            break
        st = on_floor("f%d" % n, (16, 7))
        check(flags.get("pt_floor_%d" % n) and (16, 0) not in st.barred, "  %dF beaten: the stairs up open" % n)
    if lost_once:
        ok = counter(c)
        for n in range(1, 9):   # (the second try, quicker: each floor's battles won straight off)
            f = PT._T.floor_data(story, n)
            for k in range(3 if f["type"] == "KNOCKOUT" else 1):
                b = PT._T._battle(g, n, f, k).next_state
                PT.after_battle(g, b.facility, True)
        check(flags.get("pt_floor_8"), "  climbed again after the loss, to the 8th floor")
    st = on_floor("roof", (6, 3))
    talk(st, "Owner")
    settle(120)
    prize = P["prizes"][c]
    check(story.inventory.get(prize) == 1 and flags.get("pt_best_" + c) is not None and flags.get("pt_beaten_" + c) and not flags.get("pt_on"),
          "  the roof: the owner's prize (%s), the time kept (%s), the challenge done" % (prize, flags.get("pt_best_" + c)))
    check(not any(k.startswith("pt_here_") or k.startswith("pt_floor_") for k in flags if flags.get(k)), "  the floors empty again for the next climb")
check(flags.get("pt_cleared"), "the Journal's mark for climbing it (pt_cleared)")
st = on_floor("roof", (6, 3))
talk(st, "Lift attendant")
settle(60)
pl = until(("PickListState",), 200)
if type(pl).__name__ == "PickListState":
    pl.pick(pl.choices[0][1]); settle(120)
check(floor_room(g.current_state) == "lobby", "the roof's lift: down to the lobby (%s)" % floor_room(g.current_state))

print("Sevii's tower, its own")
check(not any(k.startswith("tt_") for k in flags), "no Trainer Tower flags from the Paladin Tower's climbs")
check(TT.AREA == "TRAINER_TOWER" and TT.data() is not PT.data() and TT.data()["about"].startswith("FireRed"), "the Trainer Tower keeps FireRed's trainers")
print(f"##### {len(fails)} failures")
