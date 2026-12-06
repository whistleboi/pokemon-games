"""A Galar save at the end of what's built (Jordan 12-06, to try the routes' and towns' sizes): a new game started in
Galar, the story walked from Postwick through batch 2 (every flag galar_story's walk sets: Leon, the starter, Route 1-2,
the Weald, the Pokedex, the Dynamax Band, the train, the Wild Area's Box Link, Motostoke, Team Yell, the ceremony, Hop's
third battle), every built place visited, standing in Motostoke by the way to Route 3. Written to the first empty save
slot, named GALAR TEST; no other file is touched.

    python dev/tools/make_galar_test_save.py [grookey|scorbunny|sobble]

Update STORY as batches are built (dump the flags a galar_story run sets).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.getcwd())
import pygame  # noqa: E402

pygame.display.init()
pygame.display.set_mode((1280, 720))
pygame.display.Info = lambda: type("I", (), {"current_w": 1280, "current_h": 720})()
import src.core.game as gm  # noqa: E402
from src.core import save_slots  # noqa: E402
from src.pokemon.data import Pokemon  # noqa: E402

NAME = "GALAR TEST"
STARTERS = {"grookey": 810, "scorbunny": 813, "sobble": 816}
TYPE_ITEM = {810: "MIRACLE_SEED", 813: "CHARCOAL", 816: "MYSTIC_WATER"}   # (Leon's present in Motostoke)
STORY = ["gl_woke", "gl_hop_met", "gl_leon_arrived", "gl_garden", "gl_hop_battled", "gl_wh_lab", "gl_lab_met",
         "gl_weald_open", "gl_weald_in", "gl_weald_w1", "gl_weald_w2", "gl_weald_w3", "gl_weald_s3", "gl_weald_s4",
         "gl_weald_mist", "gl_weald_done", "gl_pokedex", "gl_r2_meet", "gl_r2_balls", "gl_r2_magnolia",
         "gl_hop_battle_2", "gl_dynamax_band", "gl_endorsed", "gl_swift_scene", "gl_swift", "gl_train",
         "gl_wa_station", "gl_wa_met", "gl_box_link", "gl_moto_in", "gl_moto_center_s", "gl_moto_center",
         "gl_leon_lift", "gl_leon_item", "gl_registered", "gl_bede_met", "gl_yell_1", "gl_yell_2", "gl_yell_3",
         "gl_yell_done", "gl_inn_night", "gl_ceremony", "gl_hop_battle_3"]
PLACES = ["POSTWICK", "GALAR_ROUTE_1", "WEDGEHURST", "GALAR_ROUTE_2", "SLUMBERING_WEALD", "WILD_AREA", "MOTOSTOKE"]
CATCHES = [(821, 13), (831, 12), (819, 12)]   # (Rookidee, Wooloo, Skwovet: Routes 1-2 and the Wild Area)
STARTER_LV = 15
SPOT = {"area": "MOTOSTOKE", "kind": "town", "x": 6, "y": 42, "face": [-1, 0]}   # (by the way to Route 3, facing it)

pick = (sys.argv[1] if len(sys.argv) > 1 else "scorbunny").lower()
starter = STARTERS[pick]

g = gm.Game()
slot = save_slots.first_empty(save_slots.folder(g))
g.data.save_file = save_slots.slot_path(save_slots.folder(g), slot)  # before anything can write
g.start_new_game()
g.player_name, g.player_character = "TESTER", "red"

story = g.story_manager
story.starting_region = "GALAR"
story.current_area_key = "MOTOSTOKE"  # first: each region keeps its own team, PC and Bag
story.enter_region("GALAR")
for r in story.RIVAL_CHOICES:   # (no rival screen: every region's rival already picked, as the checks do)
    story.assign_region_rival(r)["chosen"] = True
for flag in STORY:
    story.story_flags[flag] = True
for k in PLACES:
    story.story_flags[f"visited_{k}"] = True
story.story_flags.update({"received_starter_galar": True, "has_galar_starter": True, "starter_galar": starter,
                          "unlocked_galar_badges": True})
story.active_badge_region = "GALAR"
for item, n in (("TOWN_MAP", 1), ("DYNAMAX_BAND", 1), ("TM032", 1), (TYPE_ITEM[starter], 1), ("POTION", 5)):
    story.inventory[item] = n
story.balls_left = 30

team = []
for pid, lv in [(starter, STARTER_LV)] + CATCHES:
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    p.level = lv
    p.current_hp = p.get_max_hp()
    team.append(p)
story.player_team = team

g.last_spot = dict(SPOT)
g.update_save_data()
g.data.data["save_name"] = NAME
g.data.data["save_area"] = "Motostoke"
g.data.save()
blank = g.data.save_file + ".bak"  # (the blank new game the first save wrote: not a real backup)
if os.path.exists(blank) and os.path.getsize(blank) < 1000:
    os.remove(blank)
print(f"slot {slot + 1} ({os.path.basename(g.data.save_file)}): {NAME}, Motostoke,"
      f" team {[(p.display_name, p.level) for p in team]}")
