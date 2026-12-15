# Unova batch 12d (12-13): unova_b12c's second part, split off for time (Checks' ~90 s limit) - Black and White's story
# battles two years ago (parts 24-28: 41-41e) on Pokemon White's own maps. Its first lines as unova_b12c's.
#   bash dev/checks/run.sh unova_b12d
import json
from src.states.overworld import CityState, PlayState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.player_character = "nate"
flags = story.story_flags
flags["unova_version"] = "BLACK_2"; story.starting_region = "UNOVA"
story.badges["UNOVA"] = ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE"]
for k in ("beat_unova_champion", "b2_hall_of_fame", "move_offer_unova", "visited_ASPERTIA_CITY", "visited_NUVEMA_TOWN"):
    flags[k] = True
said = []
tmaps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
prog = json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))
SP = prog["STORY_PROGRESSION"]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())

# (12-13: what unova_b12c's first half leaves set - the past, its badges)
for k in ("past_badge_basic", "past_badge_bolt", "past_badge_freeze", "past_badge_insect", "past_badge_jet",
          "past_badge_legend", "past_badge_quake", "past_badge_trio", "past_beat_alder", "past_hall_of_fame",
          "unlocked_unova_badges", "unova_past", "visited_PAST_CASTELIA_CITY", "visited_PAST_CELESTIAL_TOWER_ROOF",
          "visited_PAST_COLD_STORAGE", "visited_PAST_DRIFTVEIL_CITY", "visited_PAST_ICIRRUS_CITY",
          "visited_PAST_MISTRALTON_CITY", "visited_PAST_NACRENE_CITY", "visited_PAST_NIMBASA_CITY",
          "visited_PAST_NUVEMA_TOWN", "visited_PAST_N_CASTLE", "visited_PAST_OPELUCID_CITY", "visited_PAST_POKEMON_LEAGUE",
          "visited_PAST_STRIATON_CITY", "w1_cas_called", "w1_cas_munna", "w1_cas_pier", "w1_cas_trio", "w1_cas_yache",
          "w1_castle_rose", "w1_castle_sages", "w1_cs_patton", "w1_dark_stone", "w1_e4_shauntal", "w1_ghetsis_beaten",
          "w1_gym_chandra", "w1_gym_grant", "w1_gym_isaac", "w1_gym_kendrew", "w1_gym_mikiko", "w1_gym_miriam",
          "w1_gym_thomas", "w1_icirrus_curve_0", "w1_lab_deerling", "w1_n_beaten", "w1_nacrene_book", "w1_ope_drayden_met",
          "w1_throne_talked", "w1_zekrom_awakened"):
    flags[k] = True
flags["starter_unova"] = 495
flags["w1_lab_deerling_seen"] = 'SPRING,SUMMER,AUTUMN,WINTER'
story.current_area_key = "ASPERTIA_CITY"

print("41) Black and White's story battles two years ago, Nuvema to Route 3 (part 24): White's teams, picked by your partner")
flags["starter_unova"] = 495   # (Snivy: Cheren brings Tepig, Bianca Oshawott)
BATTLE = ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState")


def story_fight(area, at, room_, who, want, flag, why):
    flags.pop(flag, None)
    st = town(area, at, room_, face=(0, -1))
    ok = talk(st, who)
    cur = until(BATTLE, 800)
    t = team_of(cur)
    check(ok and (t == want if want is not None else bool(t) and t[0] == (442, 75)), f"{why} ({t})")
    if type(cur).__name__ in BATTLE:
        win(cur)
    settle(300)
    check(flags.get(flag), f"...and won ({flag})")


story_fight("PAST_NUVEMA_TOWN", (6, 6), "hero_2f", "Bianca", [(501, 5)], "w1_nuv_bianca", "your room: Bianca's Oshawott, Lv 5")
story_fight("PAST_NUVEMA_TOWN", (6, 6), "hero_2f", "Cheren", [(498, 5)], "w1_nuv_cheren", "...then Cheren's Tepig, Lv 5")
story_fight("PAST_ACCUMULA_TOWN", (17, 16), None, "N", [(509, 7)], "w1_acc_n", "Accumula: N and his Purrloin, Lv 7")
story_fight("PAST_UNOVA_ROUTE_2", (49, 6), None, "Bianca", [(506, 6), (501, 7)], "w1_r2_bianca", "Route 2: Bianca's Lillipup and Oshawott")
story_fight("PAST_STRIATON_CITY", (9, 4), "school", "Cheren", [(498, 8), (509, 8)], "w1_school_cheren", "the Trainers' School: Cheren, Lv 8")
story_fight("PAST_UNOVA_ROUTE_3", (53, 20), None, "Cheren", [(498, 14), (509, 12)], "w1_r3_cheren", "Route 3: Cheren by the preschool")
print("41b) ...Wellspring Cave to Nimbasa (part 25)")
story_fight("PAST_WELLSPRING_CAVE", (19, 6), None, "Team Plasma Grunt", [(504, 12)], "w1_ws_grunt", "Wellspring Cave: a Grunt's Patrat")
story_fight("PAST_WELLSPRING_CAVE", (19, 6), None, "Team Plasma Grunt", [(504, 12), (504, 12)], "w1_ws_plasma",
            "...then two Grunts in a Double Battle beside Cheren")
_ws = [c for c in tmaps["PAST_WELLSPRING_CAVE"]["people"] for c in (c if isinstance(c, list) else [c])
       if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "w1_ws_plasma"]
_bo = _ws and _ws[0]["event"]["battle"].get("battle_options") or {}
check(_bo.get("double") and _bo["partner"]["name"] == "Cheren" and _bo["partner"]["team_choice"]["495"] == [498, 509]
      and _bo["second_trainer"]["team"] == [504], "Cheren beside you with his Route 3 team (Tepig, with your Snivy)")
flags["past_badge_trio"] = True; flags.pop("past_badge_basic", None)
story_fight("PAST_NACRENE_CITY", (33, 8), None, "N", [(519, 13), (535, 13), (532, 13)], "w1_nac_n", "Nacrene: N by the museum")
flags["past_badge_basic"] = True; flags["past_badge_insect"] = True
story_fight("PAST_CASTELIA_CITY", (6, 9), "gate_route4", "Bianca", [(507, 18), (513, 18), (517, 18), (502, 20)],
            "w1_cas_bianca", "the Castelia Gate: Bianca's friendly battle")
story_fight("PAST_UNOVA_ROUTE_4", (46, 105), None, "Cheren", [(519, 20), (510, 20), (511, 20), (499, 22)], "w1_r4_cheren",
            "Route 4: Cheren, both with the Insect Badge")
story_fight("PAST_NIMBASA_CITY", (26, 14), "park", "N", [(551, 22), (554, 22), (559, 22), (561, 22)], "w1_nim_n",
            "Nimbasa's amusement park: N after the Ferris wheel")

print("41c) ...Route 5 to the Moor of Icirrus (part 26)")
flags["past_badge_bolt"] = True
story_fight("PAST_UNOVA_ROUTE_5", (54, 22), None, "Cheren", [(510, 24), (511, 24), (520, 24), (499, 26)], "w1_r5_cheren",
            "Route 5: Cheren with the Bolt Badge")
flags["past_badge_quake"] = True
story_fight("PAST_DRIFTVEIL_CITY", (4, 21), None, "Bianca", [(507, 26), (513, 26), (518, 26), (502, 28)], "w1_drift_bianca",
            "Driftveil: Bianca on the way out to Route 6")
story_fight("PAST_CHARGESTONE_CAVE", (7, 51), None, "N", [(525, 28), (597, 28), (595, 28), (599, 28)], "w1_chargestone_n",
            "Chargestone Cave: N at the last tunnel")
flags["past_badge_jet"] = True
story_fight("PAST_TWIST_MOUNTAIN_ENTRANCE", (16, 24), None, "Cheren", [(521, 33), (510, 33), (512, 33), (499, 35)], "w1_tm_cheren",
            "outside Twist Mountain: Cheren with the Jet Badge")
flags["past_badge_freeze"] = True; flags.pop("past_badge_legend", None)
story_fight("PAST_MOOR_OF_ICIRRUS", (31, 47), None, "Bianca", [(508, 38), (514, 38), (518, 38), (503, 40)], "w1_moor_bianca",
            "the Moor of Icirrus: Bianca with the Freeze Badge")

print("41d) ...Route 10, and the rematches after the Hall of Fame (part 27)")
flags["past_badge_legend"] = True; flags.pop("w1_r10_bianca", None); story.inventory.pop("MAX_REVIVE", None)
story_fight("PAST_UNOVA_ROUTE_10", (50, 22), None, "Cheren", [(521, 43), (510, 43), (512, 43), (500, 45)], "w1_r10_cheren",
            "Route 10: Cheren before the League")
st = town("PAST_UNOVA_ROUTE_10", (50, 23), None, face=(0, -1))
talk(st, "Bianca"); settle(200)
check(flags.get("w1_r10_bianca") and story.inventory.get("MAX_REVIVE") == 3, "...then Bianca heals you and gives three Max Revives")
flags["past_hall_of_fame"] = True; flags.pop("w1_cheren_vr", None)
st = town("PAST_UNOVA_ROUTE_5", (46, 21), None, face=(0, -1))
talk(st, "Cheren by the trailer"); settle(200)
check(flags.get("w1_cheren_vr"), "after the Hall of Fame: Cheren by Route 5's trailer, off to Victory Road")
for k in [k for k in flags if k.startswith("w1_vr_cheren")]:
    flags.pop(k)
st = town("PAST_VICTORY_ROAD", (8, 4), "cave228", face=(0, -1))
talk(st, "Cheren")
cur = until(BATTLE, 800)
t = team_of(cur)
check(t == [(510, 65), (512, 65), (521, 65), (526, 65), (612, 65), (500, 67)],
      f"Victory Road's top cave: Cheren, Lv 65-67 ({t})")
if type(cur).__name__ in BATTLE:
    win(cur)
settle(300)
check(any(k.startswith("w1_vr_cheren@") for k in flags), "...today's battle marked by the real clock")
st = town("PAST_VICTORY_ROAD", (8, 4), "cave228", face=(0, -1))
talk(st, "Cheren")
cur = until(BATTLE, 200)
check(type(cur).__name__ not in BATTLE, "...and only once a day")
_bn = [c for c in tmaps["PAST_NUVEMA_TOWN"]["people"] for c in (c if isinstance(c, list) else [c])
       if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "w1_nuv_bianca_post"]
check(len(_bn) == 4 and all("weekday:sat,sun" in c["condition"] and "past_hall_of_fame" in c["condition"] and c["event"].get("daily")
                            for c in _bn) and {c["event"]["battle"]["levels"][-1] for c in _bn} == {65},
      "Nuvema: Bianca on weekends after the Hall of Fame, once a day, Lv 63-65")

print("41e) Chargestone Cave: the Shadow Triad (part 28)")
for k in ("w1_cs_triad", "w1_cs_triad_2"):
    flags.pop(k, None)
st = town("PAST_CHARGESTONE_CAVE", (7, 51), None); settle(200)
check(flags.get("w1_cs_triad"), "the Shadow Triad brings you to N on the way in")
st = town("PAST_CHARGESTONE_CAVE_B1F", (2, 2), None); settle(200)
_b1 = tmaps["PAST_CHARGESTONE_CAVE_B1F"].get("scenes") or []
check(any(sc.get("flag") == "w1_cs_triad_2" for sc in _b1), "...and again below: Team Plasma is waiting")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
