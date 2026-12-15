# Kalos canon gap G4 (12-14, Jordan's pick - ROADMAP_KALOS "Canon gaps"): the Battle Chateau as X - titles on noble points
# (Baron .. Grand Duke), 6-10 nobles in by title, one new every 6 minutes (3 / 1 with the writs), X's own 83 nobles from
# its trainer table, Gym Leaders / Elite Four / Diantha by title and story, writs, prizes, the title given in the hall.
# src/world/kalos_chateau.py. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g4
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X", "move_offer_kalos": True, "xy_chateau_baron": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
from src.world import kalos_chateau as kc

clock = [1_000_000.0]
kc._now = lambda: clock[0]
N = kc.nobles()

print("1) X's nobles")
check(len(N) == 83, f"83 nobles from X's trainer table ({len(N)})")
moray = next(n for n in N.values() if n["name"] == "Baron Moray")
check(moray["team"] == [661] and moray["levels"] == [15] and moray["look"] == "butler", "Baron Moray: Fletchling Lv 15, a Butler")
hen = next(n for n in N.values() if n["name"] == "Duke Hennessy")
check(hen["team"] == [398, 34, 612] and hen["levels"] == [50] * 3, "Duke Hennessy: Staraptor / Nidoking / Haxorus Lv 50")
dia = next(n for n in N.values() if n["look"] == "champion")
check(dia["rank"] == 5 and dia["items"][-1] == "Gardevoirite", "Grand Duchess Diantha with her Gardevoirite")
check(sum(1 for n in N.values() if n["look"] == "leader") == 16, "each Gym Leader's two teams (Lv 40 and Lv 50)")

print("2) titles and who comes in")
story.badges["KALOS"] = ["BUG"]
check(kc.rank(story) == 0 and kc.title(story) == "Baron", f"you start a Baron ({kc.title(story)})")
pres = kc.refresh(story)
check(len(pres) == 6 and all(N[p[0]]["rank"] == 0 for p in pres), f"6 Barons and Baronesses in ({len(pres)})")
check(not any(N[i]["look"] in ("leader", "elite", "champion") for i in kc.eligible(story)), "no Leaders while a Baron")
first = pres[0][0]
clock[0] += 6 * 60 + 1
kc.refresh(story)
check(len(kc._state(story)["present"]) == 6 and kc._state(story)["present"][0][0] != first or
      kc._state(story)["present"][-1][0] != first, "6 minutes on: a new noble in, the oldest out")
check(kc.condition(story, "news"), "the new arrival is told")

print("3) a battle on the map, points, the title in the hall")
spot = None
for r, m in _tm["BATTLE_CHATEAU"]["rooms"].items():
    for o in m["people"]:
        if isinstance(o, list) and any("kalos_chateau:slot:0:" in json.dumps(c) for c in o):
            spot = r
check(spot == "salon_w", f"spot 0 is in the west salon ({spot})")
e0 = kc.in_slot(story, 0)
lk = kc.look_key(N[e0[0]])
ns = [(x, y) for y, row in enumerate(_tm["BATTLE_CHATEAU"]["rooms"]["salon_w"]["art"]) for x, c in enumerate(row) if c == "N"]
x, y = ns[0]
st = town("BATTLE_CHATEAU", (x, y + 1), room="salon_w", face=(0, -1))
settle(60)
talk(st, "Noble")
cur = until(BATTLES, 800)
t = team_of(cur)
check(t and t[0][0] == N[e0[0]]["team"][0], f"spot 0's noble ({N[e0[0]]['name']}) battles you with X's team ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(kc.points(story) == 1 and kc.in_slot(story, 0)[1], f"a Baron's win: 1 point; they won't battle again ({kc.points(story)})")
kc._state(story)["points"] = 5
check(kc.condition(story, "rank_up") and kc.rank(story) == 0, "5 points: Viscount waits to be given")
said.clear()
st = town("BATTLE_CHATEAU", (12, 15), face=(0, -1))
settle(200)
check(kc.rank(story) == 1 and any("Viscount" in s for s in said), f"the Maid makes you a Viscount in the hall ({said[:1]})")
check(len(kc.refresh(story)) == 7, "a Viscount: 7 nobles in")

print("4) Leaders, the Elite Four, Diantha, Hennessy")
kc._state(story).update(points=100, rank=3)
el = kc.eligible(story)
check(any(N[i]["who"] == "viola" and max(N[i]["levels"]) == 40 for i in el) and not any(N[i]["who"] == "grant" for i in el),
      "a Marquis: Viola (beaten) comes, Grant (not yet) doesn't")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags["beat_kalos_champion"] = True
kc._state(story).update(points=300, rank=4)
el = kc.eligible(story)
check(all(max(N[i]["levels"]) == 50 for i in el if N[i]["look"] == "leader") and any(N[i]["look"] == "elite" for i in el)
      and hen["id"] in el and dia["id"] not in el, "a Duke and Champion: the Leaders' stronger teams, the Elite Four, Hennessy; not Diantha")
kc._state(story).update(points=1000, rank=5)
check(dia["id"] in kc.eligible(story) and kc.title(story) == "Grand Duke", "Grand Duke: Diantha comes")
malva = next(n for n in N.values() if n["who"] == "malva")
kc._state(story)["present"] = [[malva["id"], False]]
out = kc.after_battle(g, {"id": malva["id"]}, True)
check(flags.get("battle_chateau_cleared") and kc.points(story) == 1008, f"Malva beaten: 8 points, battle_chateau_cleared ({out[:1]})")

print("5) writs")
story.money = 400000
kc._state(story)["writs"]["black"] = kc._today()
b = kc.battle_info(story, moray)
check(b["levels"] == [35], f"a Black Writ: +20 levels ({b['levels']})")
kc._state(story)["writs"]["silver"] = kc._today()
check(kc._interval(story) == 60, "a Silver Writ: a new noble every minute")
clock[0] += 2 * 86400
check(not kc.writ_on(story, "black") and kc._interval(story) == 360, "writs end at midnight")
check(kc.prize(moray) == "STARDUST" if moray["rank"] == 1 else kc.prize(moray) == "PEARL", "a Baron's prize: a Pearl")

print("6) the Journal and the old save")
kj = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))
s5 = [m for m in kj["JOURNAL_MISSIONS"] if m["id"] == "kalos_s5"][0]
check(s5["completed_flag"] == "battle_chateau_cleared", "SIDE kalos_s5 still ends on battle_chateau_cleared")
del flags["xy_chateau"]
flags.pop("battle_chateau_cleared", None)
flags.update({"xy_chateau_%d" % i: True for i in range(1, 7)})
check(kc.rank(story) == 3 and kc.points(story) == 100, f"a 12-01 save (6 ladder wins): Marquis, 100 points ({kc.rank(story)})")

print("7) in game: the salons and the gallery show their nobles")
import pygame
S = "dev/checks/out"
kc._state(story).update(points=300, rank=4, present=[])
for room, at in (("salon_w", (6, 10)), ("gallery", (24, 4))):
    st = town("BATTLE_CHATEAU", at, room=room)
    settle(200)
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g4_{room}.png")
    cs = g.current_state
    names = [c.get("text", "") for o in (getattr(cs, "people", None) or {}).values() for c in _opts(o)
             if isinstance(c, dict) and cs._shown(c)]
    want = 2 if room == "salon_w" else 4
    check(sum(1 for n in names if n.startswith("Noble")) == want, f"{room}: {want} nobles stand there ({len(names)})")

print(f"##### {len(fails)} failures")
