# Kalos batch 13 (11-30): the post-game - the TMV to Kiloude City (your rival, the Absolite), the legends' lairs (Mewtwo,
# Zygarde in X's own 3D, the Kanto bird of your starter's line in the Sea Spirit's Den, the other version's legend) and
# the Looker Bureau chapter (Looker, Emma and Mimi, the Lumiose Gang, Essentia, Malva, Xerosic).
# Built ahead of the League (batch 12): Champion = beat_kalos_champion, batch 7's own flag.
# Screenshots: dev/checks/out/kalos_b13_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b13
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b13_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState", "WildBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags.update({"received_starter_kalos": True, "kalos_version": "X", "xy_mega_ring_got": True, "kalos_power_plant_cleared": True,
              "pokeball_factory_cleared": True, "frost_cavern_cleared": True, "lysandre_labs_cleared": True,
              "geosenge_flare_cleared": True, "xy_legend_caught": True, "beat_kalos_champion": True, "starter_kalos": 650,
              "move_offer_kalos": True})   # (Mom's move offer after the title: already made)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B13 = ["KILOUDE_CITY", "UNKNOWN_DUNGEON", "TERMINUS_DEPTHS", "SEA_SPIRITS_DEN", "XEROSIC_HIDEOUT"]


def fight(st, label, want=None):
    ok = talk(st, label)
    cur = until(BATTLES, 2500)
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return ok and type(cur).__name__ in BATTLES and (want is None or want in [s for s, _l in t]), t


print("1) the maps")
for k in B13:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic and k in AREAS, f"{k}: walkable, drawn by X's own 3D scene")
for k, pid, spot in (("UNKNOWN_DUNGEON", 150, [8, 8]), ("TERMINUS_DEPTHS", 718, [36, 22])):
    check(AREAS[k]["area_boss"]["id"] == pid and _tm[k].get("boss_spot") == spot and os.path.exists(f"assets/3d/unova/prop_xy_{pid}.npz"),
          f"{k}: {AREAS[k]['area_boss']['name']} Lv. {AREAS[k]['area_boss']['level']} on its own tile, drawn by X's own 3D field model")
PV, TC1 = _tm["POKEMON_VILLAGE"], _tm["TERMINUS_CAVE"]["rooms"]["1f"]
check(PV["exits"].get("^") == "UNKNOWN_DUNGEON" and any(b.get("until", {}).get("flag_condition") == "beat_kalos_champion" for b in PV.get("barred", [])),
      "the Pokemon Village's guard lets only Champions into the Unknown Dungeon")
check(TC1["exits"].get("n") == "TERMINUS_DEPTHS" and any(b.get("until", {}).get("flag_condition") == "beat_kalos_champion" for b in TC1.get("barred", [])),
      "Terminus Cave's Ace Trainer lets only Champions down to the depths")
den = [c for o in _tm["SEA_SPIRITS_DEN"]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("action") == "BOSS"]
check(sorted(c["boss"]["id"] for c in den) == [144, 145, 146] and _tm["AZURE_BAY"]["exits"].get("n") == "SEA_SPIRITS_DEN",
      "the Sea Spirit's Den, off Azure Bay: Articuno, Zapdos or Moltres by your starter's line")
ch = [c for o in _tm["GEOSENGE_FLARE_HQ"]["rooms"]["chamber"]["people"] for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("legend")]
ch = [dict(c, boss=c["event"]["legend"]) for c in ch]   # (11-30: kalos_story's legend event - a walked town has no BOSS button)
check(any(c["boss"].get("victory_flag") == "xy_other_legend" and c["boss"]["id"] == 717 for c in ch),
      "in X, Yveltal waits in Team Flare's old chamber once you're Champion (the other version's legend)")

print("2) the TMV, Kiloude City")
st = town("LUMIOSE_NORTH_EAST", (8, 27), room="station", face=(0, -1))
check(talk(st, "Professor Sycamore") and story.inventory.get("TMV_PASS", 0) >= 1, "Sycamore gives the TMV Pass at Lumiose Station")
stn = _tm["LUMIOSE_NORTH_EAST"]["rooms"]["station"]
check(any(c.get("text") == "TMV pass scanner" and c["event"]["cab"][0][1] == "KILOUDE_CITY" for o in stn["people"] for c in _opts(o) if isinstance(c, dict)),
      "the TMV pass scanner: the train to Kiloude City")
kst = _tm["KILOUDE_CITY"]["rooms"]["station"]
check(any(c.get("text") == "TMV pass scanner" and c["event"]["cab"][0][1] == "LUMIOSE_NORTH_EAST" for o in kst["people"] for c in _opts(o) if isinstance(c, dict)),
      "and back from Kiloude Station")
st = town("KILOUDE_CITY", (5, 42))
settle(300)
check(story.inventory.get("VS_RECORDER", 0) >= 1, f"outside the station, a fan's Vs. Recorder ({said[-1:]})")
shot("01_kiloude")
st = town("KILOUDE_CITY", (39, 4), face=(0, -1))
ok, t = fight(st, "Rival", 655)
check(ok and len(t) == 6 and (655, 70) in t, f"on the northern hill your rival's six, up to Lv. 70 ({t})")
st = g.current_state
check(talk(st, "Rival") and story.inventory.get("ABSOLITE", 0) >= 1, "then the Absolite, and Sycamore's message")

print("3) the legends")
st = walked("UNKNOWN_DUNGEON", (8, 10))
shot("02_mewtwo")
go(0, -1)
st = g.current_state
st.step(0, -1); settle(60)
cur = until(BATTLES, 1500)
check("Battle" in type(cur).__name__ or "Intro" in type(cur).__name__, f"Mewtwo, asleep on its tile: the battle ({type(cur).__name__})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
st = walked("TERMINUS_DEPTHS", (36, 27))
go(0, -1, 3)
shot("03_zygarde")

print("4) the Looker Bureau")
LUM = "LUMIOSE_PLAZAS"
_lk = [c for o in _tm[LUM]["rooms"]["vacant"]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Looker"
       and "not:xy_looker_1" in (c.get("condition") or [])]
_clip = [sc for m in _tm.values() for sc in (m.get("scenes") or []) if sc.get("flag") == "xy_looker_0"]
check(_lk and _clip and all("xy_home_champion" in x["condition"] for x in _lk + _clip),
      "the Holo Clip and Looker's first talk wait till you've gone home as Champion (xy_home_champion, as X)")
flags["xy_home_champion"] = True
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Looker") and flags.get("xy_looker_1"), f"Looker hires you: find five Looker Tickets ({said[-1:]})")
st = town("LUMIOSE_NORTH_EAST", (30, 13), room="museum", face=(0, -1))
check(talk(st, "Something sparkling") and story.inventory.get("LOOKER_TICKET", 0) >= 1, "a Looker Ticket among the museum's art")
for n in range(1, 6):
    flags["xy_looker_ticket_%d" % n] = True
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Looker") and flags.get("xy_looker_2"), "all five: the back alley case")
st = town("LUMIOSE_CITY", (11, 33), room="back_alley", face=(0, -1))
ok, t = fight(st, "Preschooler Natalie", 220)
check(ok, f"the alley's kids battle you (Natalie: {t})")
flags.update({"xy_looker_kid_1": True, "xy_looker_kid_3": True, "xy_looker_kid_4": True})
st = town("LUMIOSE_CITY", (12, 9), room="back_alley", face=(0, -1))
go(0, -1)
settle(900)
check(flags.get("xy_looker_3"), f"Emma and Mimi; Mimi runs off ({said[-1:]})")
shot("04_alley")
st = town("LUMIOSE_NORTH", (10, 30), room="alley_1", face=(0, -1))
check(talk(st, "Mimi") and flags.get("xy_looker_mimi") and flags.get("xy_looker_4"), "you dance with Mimi; Emma joins the Bureau")
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Looker") and flags.get("xy_looker_5"), "a tourist's Pokemon stolen at the station")
st = town("LUMIOSE_NORTH_EAST", (8, 27), room="station", face=(0, -1))
ok, t = fight(st, "Gang Member Eris", 675)
check(ok, f"the Lumiose Gang at the station (Eris: {t})")
flags.update({"xy_looker_gang_2": True, "xy_looker_gang_3": True})
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Looker") and flags.get("xy_looker_6"), "the sting: the alley thief")
st = town("LUMIOSE_NORTH", (10, 30), room="alley_2", face=(0, -1))
ok, t = fight(st, "Suspicious Woman", 593)
check(ok and flags.get("xy_looker_sting_1"), f"the suspicious woman - a suit underneath ({t})")
flags.update({"xy_looker_sting_2": True, "xy_looker_sting_3": True})
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Looker") and flags.get("xy_looker_7"), "Essentia is Emma; Looker 'goes to the hospital'")
ok, t = fight(g.current_state, "Butler Chalmers", 628)
check(ok and flags.get("xy_looker_chalmers"), f"Chalmers the butler ({t})")
st = town("LUMIOSE_NORTH_EAST", (5, 5), room="hotel_5f")
ok, t = fight(st, "Malva", 668)
check(ok and flags.get("xy_looker_malva"), f"Malva in the Royal Suite ({t})")
st = town("XEROSIC_HIDEOUT", (25, 6))
check(hasattr(st, "_live") and st._live() is not None, "the hidden floor under Lysandre Cafe, in X's 3D")
shot("05_hideout")
st = town("XEROSIC_HIDEOUT", (5, 15), room="back_room", face=(0, -1))
settle(300)
check(flags.get("xy_looker_notes") and talk(st, "Gang Member Nix") and flags.get("xy_looker_xerosic_met"), "Xerosic's notes; Nix's shift ends; Xerosic")
ok, t = fight(g.current_state, "Essentia", 593)
check(ok and flags.get("xy_essentia_1"), f"Essentia, again and again ({t})")
flags.update({"xy_essentia_2": True, "xy_essentia_3": True, "xy_essentia_4": True})
st = g.current_state
check(talk(st, "Looker") and flags.get("xy_looker_xerosic"), "Looker and Mimi break Xerosic's control")
st = town(LUM, (6, 11), room="vacant", face=(0, -1))
check(talk(st, "Mimi") and flags.get("xy_looker_8"), "Looker's letter: Emma heads the Looker Bureau")
ok, t = fight(g.current_state, "Essentia", 687)
check(ok and (687, 75) in t, f"Essentia's own battle, Malamar Lv. 75 ({t})")

print("5) X's music")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
check(mj["areas"].get("KILOUDE_CITY") == "c_09" and mj["areas"].get("UNKNOWN_DUNGEON") == "d_08",
      "Kiloude's own c_09; the lairs' d_08 (X's map-track table)")

print(f"##### {len(fails)} failures")
