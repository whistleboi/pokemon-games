# Kalos canon gaps G3 (12-14, Jordan's picks - ROADMAP_KALOS "Canon gaps"): the Kanto bird of your starter's line meets
# you at Lumiose Station, flees and roams Kalos's routes (src/world/roamers.py), and settles in the Sea Spirit's Den after
# 11 meetings; Z-A's leftover mission pieces (Klefki in the sewers, the Gengar flat, the sewer crystals and TM Taunt, the
# missions' TMs); Zygarde on Prism Tower's roof growing 10% -> 50% -> Complete as it's worn down (hp_forms, through
# walked_legend); MM36's partner battle may be lost (loss_ok). Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g3
import json
import types
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "move_offer_kalos": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_kd = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))


def opts(m):
    return [c for o in m.get("people") or [] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


from src.world import roamers

print("1) The roaming Kanto bird")
R = roamers.ROUTES["KALOS"]
check(len(R) == 22 and all(k in _tm for k in R), f"Kalos's 22 routes, all built ({len(R)})")
check(all(b in roamers.NEXT[a] for a in R for b in roamers.NEXT[a]) and all(roamers.NEXT[a] for a in R)
      and all(a in roamers.NEXT[b] for a in R for b in roamers.NEXT[a]), "each route has neighbours, both ways")
seen, todo = {R[0]}, [R[0]]
while todo:
    for n in roamers.NEXT[todo.pop()]:
        if n not in seen:
            seen.add(n); todo.append(n)
check(seen == set(R), "every route reached from every other")
check(all(k in roamers.MAP_AT for k in R), "each has its spot on the Town Map")
sc = [s for s in _tm["LUMIOSE_NORTH_EAST"]["rooms"]["station"].get("scenes") or [] if (s.get("event") or {}).get("world") == "roamers"]
check(sorted((s["event"]["flee"], [c for c in s["condition"] if "starter" in c][0][-3:]) for s in sc) == [(144, "650"), (145, "653"), (146, "656")],
      "Lumiose Station: the bird of your starter's line (Chespin's Articuno, Fennekin's Zapdos, Froakie's Moltres)")
check(all("xy_tmv_pass" in s["condition"] and "beat_kalos_champion" in s["condition"] for s in sc), "after the League, once you've the TMV Pass")
check(not any(roamers.loose(story, "KALOS")), "not loose before you meet it")
got = []
roamers.event(types.SimpleNamespace(game=g), {"world": "roamers", "flee": 145}, [], lambda ls: got.append(ls))
lz = roamers.loose(story, "KALOS")
check(list(lz) == [145] and lz[145]["area"] in R and lz[145]["met"] == 1, f"met: it flees and roams Kalos ({lz.get(145, {}).get('area')}, met 1)")
check(got and "ZAPDOS fled!" in got[0] and "roaming Kalos" in got[0][-1], f"its lines ({got[0][-2:] if got else ''})")
story.starting_region = "KALOS"
story.current_region = "KALOS" if hasattr(story, "current_region") else None
was = lz[145]["area"]
roamers.on_arrive(story, "KALOS_ROUTE_7")
check(roamers.loose(story, "KALOS")[145]["area"] in roamers.NEXT[was], "you arrive somewhere: it moves on to a route next to its own")
mk = roamers.markers(story, "KALOS")
check(len(mk) == 1 and mk[0][0] == 145, f"the Town Map shows it ({mk})")
e = roamers.loose(story, "KALOS")[145]
roamers.CHANCE, _c = 1.0, roamers.CHANCE
import random
mon = roamers.roll(g, e["area"], random.Random(1))
roamers.CHANCE = _c
check(mon is not None and mon.id == 145 and mon.level == 70, f"on its route it turns up among the wild Pokemon, Lv 70 ({getattr(mon, 'level', None)})")
for i in range(9):
    mon.current_hp = mon.get_max_hp() - 5
    roamers.after_battle(g, mon)
e = roamers.loose(story, "KALOS").get(145)
check(e is not None and e["met"] == 10 and not flags.get("xy_kanto_bird_den"), "10 meetings: still roaming")
mon.current_hp = 50
roamers.after_battle(g, mon)
check(flags.get("xy_kanto_bird_den") and not roamers.loose(story, "KALOS") and not flags.get("xy_bird_roaming_145"),
      "the 11th: it stops roaming and settles in the Sea Spirit's Den")
den = opts(_tm["SEA_SPIRITS_DEN"])
check(len(den) == 3 and all("xy_kanto_bird_den" in o["condition"] for o in den), "the den's bird waits only once it has settled")
s9 = next(m for m in _kd["JOURNAL_MISSIONS"] if m["id"] == "kalos_s9")
check(s9["condition"].get("flag") == "xy_bird_met" and "roams" in s9["description"], "the Journal's side mission: from the meeting, roaming first")
# (knocked out while roaming: still to be caught, so the den's step stays open - it roams again after the next Hall of Fame)
flags.pop("xy_kanto_bird_den", None)
story.story_flags["roamers"].pop("145", None)
flags["xy_bird_roaming_144"] = True
m2 = roamers.make(g, 144, roamers.loose(story, "KALOS")[144])
m2.current_hp = 0
roamers.after_battle(g, m2)
check(not flags.get("xy_kanto_bird") and 144 not in roamers.loose(story, "KALOS"), "knocked out while it roams: gone for now, its step still open")

print("2) Z-A's leftover mission pieces")
sew = opts(_tm["LUMIOSE_PLAZAS_SOUTH"]["rooms"]["sewers"])
kl = [o for o in sew if o.get("text") == "Klefki"]
check(kl and kl[0]["event"]["legend"]["id"] == 707 and "za_mm19_canari" in kl[0]["condition"], "MM19: a wild Klefki in the sewers")
sew_sc = _tm["LUMIOSE_PLAZAS_SOUTH"]["rooms"]["sewers"].get("scenes") or []
check(any((s.get("event") or {}).get("gift_item") == {"ULTRA_BALL": 10} for s in sew_sc), "Emma's 10 Ultra Balls for it")
cr = [o for o in sew if o.get("text", "").startswith("Mega Crystal")]
check(len(cr) == 4 and all(o["event"]["flag"].startswith("za_sewer_crystal_") and "za_mm20_philippe" in o["condition"] for o in cr),
      f"MM20's job: the sewers' Mega Crystals, once each ({len(cr)})")
check(any("TM087" in json.dumps(o) for o in sew), "TM Taunt at the far end")
check(any(s.get("flag") == "za_sewer_job" for s in sew_sc), "every crystal smashed: the job's done")
fl = opts(_tm["LUMIOSE_SOUTH_WEST"]["rooms"]["office_south_2f"])
sq = sorted(o["event"]["legend"]["id"] for o in fl if (o.get("event") or {}).get("legend"))
check(sq == [92, 92, 94], f"MM20's job: the squatters in the flat - a Gengar and two Gastly ({sq})")
tms = {"LUMIOSE_CITY": ("lab_3f", "TM294"), "LUMIOSE_SOUTH_WEST": ("racine", "TM048"),
       "LUMIOSE_NORTH_EAST": ("dojo", "TM064"), "LUMIOSE_CITY ": ("rust", "TM102")}
for k, (room, tm) in tms.items():
    r = _tm[k.strip()]["rooms"][room]
    check(any((s.get("event") or {}).get("gift_item") == {tm: 1} for s in r.get("scenes") or []), f"{room}: its mission's TM ({tm})")
for tm in ("TM294", "TM048", "TM064", "TM102", "TM087"):
    check(tm in json.load(open("assets/data/tms.json", encoding="utf-8")), f"{tm} is a TM we have")

print("3) Zygarde: one battle, 10% -> 50% -> Complete")
roof = opts(_tm["LUMIOSE_CENTRICO"]["rooms"]["roof"])
zy = [o for o in roof if (o.get("event") or {}).get("legend", {}).get("id") == 718]
lg = zy[0]["event"]["legend"] if zy else {}
check(lg.get("form") == "ten_percent" and lg.get("base_stats", {}).get("HP") == 54, "it starts as the 10% Forme, its own stats")
hf = lg.get("hp_forms") or []
check([s.get("id") for s in hf] == [718, 6002] and hf[1]["stats"]["HP"] == 216, "then the 50% Forme, then Complete (canon stats)")
from src.states.overworld import common as _common
from src.world import walked_legend
_keep = _common._say_then
_common._say_then = lambda st, lines, go: go()
walked_legend.event(types.SimpleNamespace(game=g, area_key="LUMIOSE_CENTRICO"), zy[0]["event"], [], lambda ls: None)
_common._say_then = _keep
b = g.current_state
foe = getattr(b, "opponent_pokemon", None)
check(type(b).__name__ == "WildBattleState" and foe is not None and foe.base_stats.get("HP") == 54,
      f"the battle: a 10% Forme foe ({getattr(foe, 'display_name', None)})")
check(b.battle_options.get("hp_forms") == hf, "the battle carries its form steps")
from src.states import battle_hp_forms as hpf
b.opponent_hp = int(b.opp_max_hp * 0.6)
l1 = hpf.end_of_turn(b)
check(l1 and "50%" in l1[-1] and foe.base_stats.get("HP") == 108, f"worn to 60%: its 50% Forme ({l1})")
b.opponent_hp = int(b.opp_max_hp * 0.3)
l2 = hpf.end_of_turn(b)
check(l2 and "Complete" in l2[-1] and foe.base_stats.get("HP") == 216, f"worn to 30%: its Complete Forme ({l2})")

print("4) MM36: the partner's battle may be lost")
cen = opts(_tm["LUMIOSE_CENTRICO"])
pb = [o for o in cen if (o.get("event") or {}).get("flag") == "za_mm36_partner"]
check(len(pb) == 6 and all(o["event"]["battle"].get("battle_options", {}).get("loss_ok") for o in pb),
      f"all six (partner x your starter): loss_ok ({len(pb)})")
check(all(o["event"]["battle"]["dialogue"].get("player_lost") for o in pb), "and words for a loss: the story goes on")

print("5) In game (Z-A): the sewers' crystals and Klefki, the Gengar flat")
import pygame
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "za_starter": 152,
              "za_mm19_canari": True, "za_mm20_philippe": True})
for k in ("xy_kanto_bird_den", "xy_kanto_bird"):
    flags.pop(k, None)
for area, room, at, name, want in (("LUMIOSE_PLAZAS_SOUTH", "sewers", (12, 24), "sewers", "Mega Crystal"),
                                   ("LUMIOSE_SOUTH_WEST", "office_south_2f", (8, 7), "flat", "Gengar")):
    st = town(area, at, room=room)
    settle(200)
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g3_{name}.png")
    cs = g.current_state
    names = [c.get("text", "") for o in (getattr(cs, "people", None) or {}).values() for c in _opts(o)
             if isinstance(c, dict) and cs._shown(c)]
    check(any(n.startswith(want) for n in names), f"{name}: {want} stands there ({sorted(set(n.strip() for n in names if n))[:8]})")
print(f"##### {len(fails)} failures")
