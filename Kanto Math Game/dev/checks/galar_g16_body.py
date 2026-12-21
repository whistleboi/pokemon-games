# Galar canon gaps, G16 (12-15, Jordan's review: an offline version of visitors' camps): visiting other Trainers' camps -
# Shield's eight route camps (Bulbapedia's "Pokemon Camp"; the tents and campers where Shield's file stands them) and the
# daily tents of the Wild Area, the Isle of Armor and the Crown Tundra (src/world/galar_camps.py, CampVisitState in
# src/states/galar_camp.py, dev/builders/town_maps/galar_camps.py). Lean: no save.
#   bash dev/checks/run.sh galar_g16
import sys as _sysL
_sysL.path.insert(0, "dev/checks")
import cook_play_lib as _LB
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_camps as cs, galar_curry as gc
from src.pokemon.data import Pokemon

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
story.story_flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
story.player_team = [Pokemon(g.loader.fetch_specific(i), g.assets, size_mult=3.125) for i in (812, 831)]
for p in story.player_team:
    p.level, p.friendship = 20, 70
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

print("1) the route camps: Shield's campers, ingredients, Pokemon")
check(len(cs.ROUTE) == 8 and sum(len(c[2]) for c in cs.ROUTE.values()) == 15, "eight camps, fifteen campers (Routes 3 to 10)")
check([len(cs.ROUTE[k][3]) for k in ("becca", "molly", "harrison", "cam", "renee", "lisa", "stephan", "tristan")] == [6, 7, 6, 8, 8, 8, 6, 6],
      "their Pokemon, as the page lists them")
check(all(c[1] in gc.RARITY and all(b in gc.BERRY_RARITY for _n, _s, ch in c[2] for bs in ch for b in bs) for c in cs.ROUTE.values()),
      "every key ingredient and Berry is one of ours")
check(cs.mon_name(g, cs.ROUTE["renee"][3][0]) == "Meowrauder (Galarian Meowth)", "a nickname and its kind")

print("2) on the maps")
at = {}
for a, m in TM.items():
    for r in (m.get("camps") or []) if isinstance(m, dict) else []:
        at[r.get("who") or r["spot"]] = (a, r)
check(set(at) == set(cs.ROUTE) | set(cs.WILD_SPOTS) and {a for a, _r in at.values()} == cs.PLACES, f"thirteen tents ({sorted(at)})")


def person(a, r):
    ns = sorted((y, x) for y, row in enumerate(TM[a]["art"]) for x, c in enumerate(row) if c == "N")
    o = TM[a]["people"][ns.index((r["by"][1], r["by"][0]))]
    return o if isinstance(o, dict) else {}


check(all(person(a, r).get("event", {}).get("world") == "galar_camps" and person(a, r)["event"].get("who", person(a, r)["event"].get("spot")) == k
          for k, (a, r) in at.items()), "each camper (or the tent itself) in front of it")
check(all(TM[a]["art"][round(r["at"][1])][round(r["at"][0])] == "c" for a, r in at.values()), "nobody walks through a tent")
check(all(person(*at[k]).get("draw") == "none" for k in cs.WILD_SPOTS), "the daily ones: only the tent shows")
looks = {s for c in cs.ROUTE.values() for _n, s, _b in c[2]} | {h[1] for h in cs.HOSTS} | {cs.CHALLENGER_F, cs.CHALLENGER_M}
st = walked("GALAR_ROUTE_3", (30, 18))
check(all(st._sheet_frame(s, (0, 1)) is not None for s in looks), "everybody has a walking sheet")
check(all(st._mon_img(m[0]) is not None for c in cs.ROUTE.values() for m in c[3]), "...and every Pokemon")
live = st._dl_live()
if live:
    check(len(cs.props(st, live[0], st._dl_height)) == 1, "Becca's tent stands on Route 3 (Shield's model)")

print("3) the daily tents")
d1 = cs.daily(g, "2026-12-15")
check(d1 == cs.daily(g, "2026-12-15") and set(d1) == set(cs.WILD_SPOTS), "the same five camps all day")
hosts = lambda d: [cs.host(c) for c in d.values()]   # noqa: E731
named = {h[0] for h in cs.HOSTS}
days = [cs.daily(g, "2026-11-%02d" % n) for n in range(1, 29)]
check(all(len(set(hosts(d))) == 5 for d in days) and len({tuple(hosts(d)) for d in days}) > 15, "nobody twice a day; other people other days")
check({h for d in days for h in hosts(d)} & named == {"Sonia"}, "before any badge, of the story's people only Sonia")
story.badges["GALAR"] = ["GRASS", "WATER", "FIRE", "GHOST", "FAIRY", "ICE", "DARK", "DRAGON"]
story.story_flags["beat_galar_champion"] = True
days = [cs.daily(g, "2026-%02d-%02d" % (mo, n)) for mo in (9, 10, 11) for n in range(1, 29)]
seen = {h for d in days for h in hosts(d)} & named
check(seen == named - {"Bea", "Gordie"}, f"later the Leaders you've beaten, Hop, Marnie, Bede, Leon - Shield's own ({sorted(seen)})")
check(all(c["mons"] for d in days for c in d.values()), "each with their own team")
check(all(not set(cs.BOX_LEGENDS) & {m[0] for m in c["mons"]} for d in days for c in d.values()), "...no box legends at a picnic")

print("4) would you like to visit?")
import src.world.galar_jobs as gj
_picks, _real = [], gj._pick
gj._pick = lambda s, title, rows, chose, lines=(): _picks.append((title, rows, chose, list(lines)))
had = story.inventory.get("CHERI_BERRY", 0)
cs.event(st, {"who": "becca"}, [], lambda ls: None)
title, rows, chose, lines = _picks[-1]
check(title == "BECCA'S CAMP" and "visit Becca's Pokemon Camp" in lines[-1] and story.inventory.get("CHERI_BERRY", 0) == had + 1,
      "Becca asks (and still gives her Cheri Berry)")
cs.event(st, {"who": "becca"}, [], lambda ls: None)
check(story.inventory.get("CHERI_BERRY", 0) == had + 1, "...once")
chose(None)
check(g.current_state is st, "NO: you stay on the route")
chose(True)
c = g.current_state
gj._pick = _real
check(type(c).__name__ == "CampVisitState" and c.title() == "BECCA'S CAMP", "YES: her camp")
settle(8)
c.draw()
check(c.draw_stage(g.screen) if live else True, "a 3D stage at her tent")
pygame.image.save(g.screen, "dev/checks/out/galar_g16_camp.png")

print("5) chat, meet, play")
said.clear()
c.chat(); settle(40)
check("Becca" in heard(), "chat")
c.meet()
pl = g.current_state
check(type(pl).__name__ == "PickListState" and len(pl.choices) == 6, "meet her six Pokemon")
pl.pick(0)
check(g.current_state is c and c.met == 0, "...Pixi comes over")
settle(60)
f0, x0 = [p.friendship for p in story.player_team], [p.xp for p in story.player_team]
c.play()
check(all(p.friendship > f for p, f in zip(story.player_team, f0)) and cs.used(story, c.camp, "play"), "play: friendship")
f1 = [p.friendship for p in story.player_team]
settle(60); c.play()
check([p.friendship for p in story.player_team] == f1, "...once a day")
settle(60)

print("6) cooking together")


class _R:
    def choice(self, s):
        return list(s)[0]


mol = cs.camp(g, {"who": "molly"})
check(dict(cs.adds(mol, ["CHERI_BERRY"], _R())) == {"Molly": ["LEPPA_BERRY"], "Susan": ["CHERI_BERRY"]}, "the campers' Berries go by yours")
story.inventory["ORAN_BERRY"] = 2
burger = story.inventory.get("PRECOOKED_BURGER", 0)
c.show_berries(); settle(60)
pl = g.current_state
check(type(pl).__name__ == "PickListState" and pl.title.startswith("BERRIES"), "her ingredient, your Berries")
pl.pick("ORAN_BERRY")
g.current_state.pick("cook")
check(story.inventory.get("ORAN_BERRY") == 1 and c.ingredient == "PRECOOKED_BURGER" and len(c.berries) == 2
      and story.inventory.get("PRECOOKED_BURGER", 0) == burger, f"in the pot: your Berry and hers; nothing else of yours ({c.berries})")
for _k in range(3):
    c.dialogue_box.callback()
    _LB.cook_play(c)
    if _k == 2:
        c.dialogue_box.callback()
check(c.result and c.result[2] == 4 and "Burger-Steak" in c.result[1] and str(c.result[0]) in gc.dex(story), f"a Charizard Class curry, in your Curry Dex ({c.result})")
check(cs.used(story, c.camp, "curry") and not story.story_flags.get("camp_curry_GALAR_ROUTE_3"), "once a day here; your own camp's curry is still to cook")
check(abs(c.more() - 0.1) < 1e-9, "more Exp. cooking with others")


class _G(_R):
    def random(self):
        return 0.0

    def choices(self, pool, _w):
        return [pool[0]]


got = cs.mate_gift(g, c.camp, _G())
check(got and got[0] == "Pixi", f"one of hers may bring you something ({got})")
c.leave()
check(g.current_state is st, "leave: back on the route")

print("7) a daily tent")
cs.visit(st, {"spot": "rolling"})
check(type(g.current_state).__name__ == "CampVisitState" and g.current_state._host() == cs.host(cs.daily(g)["rolling"]), "today's host")
g.current_state.leave()
print(f"##### {len(fails)} failures")
