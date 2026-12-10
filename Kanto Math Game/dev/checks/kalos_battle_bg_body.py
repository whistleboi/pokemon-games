# Kalos's battle backgrounds (11-30, Region Checklist; Jordan 11-30: "render X's own"): X's own battle scenes (a/1/4/6),
# rendered by kanto_handoff/kalos_map_tools/xbattlebg.py into assets/graphics/battle_bg/KALOS, and picked the way X uses them
# (src/world/battle_bg.py): each Gym its own, the Elite Four by room, Diantha's stained glass, caves by kind, forests,
# snow, beach, autumn, the sea and rivers.
# Screenshots: dev/checks/out/kalos_battle_bg_*.png
#   bash dev/checks/run.sh kalos_battle_bg
import json, os, datetime
import pygame
from src.world import battle_bg as bbg

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("KALOS")
bbg._INDEX.clear()
noon = datetime.datetime(2026, 1, 1, 12)
name = lambda p: os.path.basename(p) if p else None   # noqa: E731
ix = bbg.index(g, "KALOS")
d = bbg.folder(g, "KALOS")

print("1) X's own pictures")
pics = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
sizes = {pygame.image.load(os.path.join(d, f)).get_size() for f in pics}
check(ix and len(pics) >= 39 and sizes == {(1280, 540)}, f"{len(pics)} of X's battle scenes, each 1280 x 540: the battle area, HD (12-07) ({sizes})")
used = {v for e in ix["areas"].values() for v in ([e] if isinstance(e, str) else [x for x in e.values() if isinstance(x, str)] + (e.get("elite") or []))}
used |= set(ix["terrain"].values())
check(all(os.path.isfile(os.path.join(d, u)) for u in used), f"every picture the index names is there ({len(used)})")

print("2) picked as X picks them")
cases = [("KALOS_ROUTE_2", {}, "kusa.jpg", "Route 2: the grass field"),
         ("KALOS_ROUTE_6", {"trainer": True}, "namk.jpg", "Palais Lane: the tree-lined avenue"),
         ("KALOS_ROUTE_14", {"water": True}, "ak_m.jpg", "Laverre Nature Trail's water: the autumn marsh"),
         ("KALOS_ROUTE_17", {}, "yuki.jpg", "Route 17: snow"),
         ("KALOS_ROUTE_20", {}, "s_mo.jpg", "the Winding Woods"),
         ("AZURE_BAY", {}, "sea.jpg", "Azure Bay: the open sea"),
         ("SANTALUNE_FOREST", {}, "mori.jpg", "Santalune Forest"),
         ("GLITTERING_CAVE", {}, "do_k.jpg", "Glittering Cave: the crystal cave"),
         ("REFLECTION_CAVE", {}, "do_m.jpg", "Reflection Cave: the mirror cave"),
         ("FROST_CAVERN", {}, "do_y.jpg", "Frost Cavern: the ice cave"),
         ("PARFUM_PALACE", {}, "pala.jpg", "Parfum Palace"),
         ("POKEBALL_FACTORY", {}, "fact.jpg", "the Poke Ball Factory"),
         ("SANTALUNE_CITY", {"gym": True, "leader": True}, "gym1.jpg", "Viola's Gym"),
         ("SNOWBELLE_CITY", {"gym": True, "trainer": True}, "gym8.jpg", "Wulfric's Gym trainers"),
         ("LUMIOSE_CENTRICO", {"gym": True, "leader": True}, "gym5.jpg", "Clemont's Gym in Prism Tower"),
         ("LUMIOSE_PLAZAS", {"trainer": True}, "city.jpg", "Lumiose's streets"),
         ("AQUACORDE_TOWN", {}, "t02.jpg", "Aquacorde Town's brick riverside"),
         ("KALOS_POKEMON_LEAGUE", {"gym": True, "leader": True}, "cham.jpg", "Diantha's stained glass")]
for area, kw, want, what in cases:
    got = name(bbg.pick(g, area, water=kw.pop("water", False), now=noon, **kw))
    check(got == want, f"{what}: {got}")
for i, want in enumerate(("4hi.jpg", "4miz.jpg", "4hag.jpg", "4dor.jpg")):
    who = g.loader.area_data["STORY_PROGRESSION"]["KALOS_POKEMON_LEAGUE"]["gym"]["trainers"][i]["name"]
    got = name(bbg.pick(g, "KALOS_POKEMON_LEAGUE", gym=True, elite_index=i, water=False, now=noon))
    check(got == want, f"{who}'s room: {got}")
# (12-01: the menu-era TOWER_OF_MASTERY is gone; the walked tower is Shalour's rooms "tower" / "tower_top", which name
#  X's Mega Evolution scene for every battle in them - Korrina the Leader's too - and Shalour's streets stay the city)
for room, kw, want, what in (("tower_top", {"gym": True, "leader": True}, "mega.jpg", "Korrina's Mega battle atop the Tower of Mastery"),
                             ("tower", {"trainer": True}, "mega.jpg", "the rival's battle in the Tower of Mastery"),
                             (None, {"trainer": True}, "city.jpg", "Shalour's streets")):
    g.walk_town_room = ("SHALOUR_CITY", room) if room else None
    got = name(bbg.pick(g, "SHALOUR_CITY", water=False, now=noon, **kw))
    check(got == want, f"{what}: {got}")
g.walk_town_room = None

print("3) in a battle")
from src.states.battle import WildBattleState   # noqa: E402
story.current_area_key = "GLITTERING_CAVE"
story.player_team = [mk(658)]
b = WildBattleState(g, mk(524), "GLITTERING_CAVE")
g.change_state(b)
for _ in range(20):
    g.current_state.update()
g.current_state.draw()
pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_battle_bg_cave.png")
want = pygame.image.load(os.path.join(d, "do_k.jpg")).convert()
shown = pygame.display.get_surface().get_at((40, 40))[:3]
check(name(bbg.pick(g, "GLITTERING_CAVE", water=False)) == "do_k.jpg" and shown != (0, 0, 0),
      f"a wild battle in Glittering Cave draws X's crystal cave (top-left {shown})")
d2 = g.loader.area_data["STORY_PROGRESSION"]["KALOS_POKEMON_LEAGUE"]
check(name(story.get_gym_battle_background("KALOS_POKEMON_LEAGUE", trainer_index=2)) == "4hag.jpg"
      and name(story.get_gym_battle_background("KALOS_POKEMON_LEAGUE", trainer_index=4, is_leader=True)) == "cham.jpg",
      "the League lobby's battles: Wikstrom's room by his place, Diantha's for her")

print(f"##### {len(fails)} failures")
