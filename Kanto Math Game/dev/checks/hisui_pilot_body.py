# Hisui's walkable pilot (12-01): Legends: Arceus's prologue and missions 1-5 on the file's own maps (2 m a tile, live
# 3D), from a new game: Prelude Beach (Laventon's three caught back), Jubilife Village and the Galaxy Hall (Kamado), a
# night in your quarters, the front gate (your partner, Volo), Aspiration Hill (the entry trial), Kamado again, Cyllene,
# the Pokedex and the Buizel, the first star, the Training Grounds (Zisu, your senior's battle).
# Maps: dev/builders/town_maps/hisui.py; conditions / events: src/world/hisui_story.py. Screenshots dev/checks/out/hisui_p*.
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_pilot
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
BATTLES = ("TrainerIntroState", "TrainerBattleState")


def caught(*ids):
    dex = g.data.data.setdefault("pokedex", {})
    for i in ids:
        dex[str(i)] = {"id": int(i), "caught": True}


print("1) the maps: Legends: Arceus's own ground, live")
for key in ("PRELUDE_BEACH", "HISUI_JUBILIFE", "ASPIRATION_HILL", "HORSESHOE_PLAINS"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(bool(m.get("art")) and pic.startswith("la_ground/"), f"{key}: {len(m.get('art', [''])[0])} x {len(m.get('art', []))}, scene {pic}")
check(_tm["HISUI_JUBILIFE"]["exits"].get("v") == "PRELUDE_BEACH" and _tm["PRELUDE_BEACH"]["exits"].get("^") == "HISUI_JUBILIFE",
      "Prelude Beach and Jubilife Village meet at the village's south gate")
check(_tm["HISUI_JUBILIFE"]["exits"].get(">") == "ASPIRATION_HILL" and _tm["ASPIRATION_HILL"]["exits"].get("<") == "HISUI_JUBILIFE",
      "Jubilife's front gate opens onto Aspiration Hill's road")
check(set(_tm["HISUI_JUBILIFE"].get("rooms", {})) >= {"hall_1f", "hall_b1", "hall_2f", "hall_3f", "quarters", "craftworks"},
      "the Galaxy Hall's four floors, your quarters and the Craftworks")

print("2) a new game in Hisui: Prelude Beach, Laventon")
from src.states.menus import StarterSelectionState as _SSS, region_opening_state
for _f in [k for k in flags if k.startswith("hi_") or k.endswith("_hisui")]:
    flags.pop(_f, None)
story.player_team = []
story.current_area_key = None
g.walk_town_pos = None; g.walk_town_room = None
story.starting_region = "HISUI"
st = region_opening_state(g, "HISUI")
g.change_state(st)
until(("WalkTownState",), 1500); settle(200)
t = g.current_state
check(getattr(t, "area_key", None) == "PRELUDE_BEACH", f"you land on Prelude Beach ({getattr(t, 'area_key', None)}, {getattr(t, 'player', None)})")
check(flags.get("hi_met_laventon") and "Laventon" in heard(), f"Professor Laventon finds you ({said[:1]})")
if isinstance(t, _WTS):
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_p1_beach.png")
for nm in ("Rowlet", "Cyndaquil", "Oshawott"):
    t = town("PRELUDE_BEACH", (60, 30))
    check(talk(t, nm), f"{nm} on the beach: caught back")
check(all(flags.get("hi_runaway_%d" % s) for s in (722, 155, 501)), "all three of Laventon's Pokemon caught back")
t = town("PRELUDE_BEACH", (60, 30))
check(talk(t, "Professor Laventon") and flags.get("hi_to_village"), f"Laventon takes you to Jubilife ({said[:1]})")

print("3) Jubilife Village and the Galaxy Hall: Commander Kamado; your quarters")
t = town("HISUI_JUBILIFE", (47, 66), face=(0, -1))
check(flags.get("hi_village_seen"), "Jubilife Village")
if isinstance(g.current_state, _WTS):
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_p2_jubilife.png")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_kamado_met"), f"Kamado sets your entry trial ({said[:2]})")
t = town("HISUI_JUBILIFE", (4, 8), room="quarters"); settle(200)
check(flags.get("hi_rested"), f"a night in your quarters ({said[:1]})")

print("4) the front gate: your partner, Volo")
t = town("HISUI_JUBILIFE", (76, 28))
check(talk(t, "Professor Laventon") or isinstance(g.current_state, _SSS), "Laventon offers you a partner")
until(("StarterSelectionState",), 300)
s = g.current_state
check(isinstance(s, _SSS) and s.region == "HISUI", f"the starter screen: Rowlet, Cyndaquil, Oshawott ({type(s).__name__})")
if isinstance(s, _SSS):
    s.load_starters(); s.selected_idx = [p.id for p in s.starters].index(155); s.complete_selection()
    if getattr(s, "dialogue_box", None) is not None and s.dialogue_box.callback:
        s.dialogue_box.callback()
settle(300)
check(flags.get("received_starter_hisui") and story.player_team and story.player_team[0].id == 155
      and story.player_team[0].level == 5, f"Cyndaquil, Lv. 5 ({[(p.id, p.level) for p in story.player_team if p]})")
t = town("HISUI_JUBILIFE", (76, 28))
talk(t, "Volo")
cur = until(BATTLES, 300)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(175, 5)], f"Volo battles you: Togepi, Lv. 5 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("hi_volo_battled"), "Volo's battle won")
gate = next(b for b in _tm["HISUI_JUBILIFE"]["barred"] if [80, 28] in b["tiles"])
check(gate["until"]["condition"] == ["received_starter_hisui"], "the front gate opens once you have a partner")

print("5) Aspiration Hill: the entry trial")
t = walked("ASPIRATION_HILL", (58, 62))
check(getattr(g.current_state, "area_key", None) == "ASPIRATION_HILL", f"out on Aspiration Hill ({type(g.current_state).__name__})")
pool = g.loader.area_data.get("ASPIRATION_HILL_PERCENTAGES", {})
check(all(str(i) in pool for i in (399, 396, 403)), f"Bidoof, Starly and Shinx live here, from the game's spawners ({pool})")
check("418" in g.loader.area_data.get("HORSESHOE_PLAINS_PERCENTAGES", {}), "Buizel on the Horseshoe Plains")
_asp = _tm["ASPIRATION_HILL"]
check(any(isinstance(o, list) and any(c.get("text") in ("Akari", "Rei") for c in o if isinstance(c, dict)) for o in _asp["people"]),
      "your senior (Akari / Rei) waits at the Fieldlands Camp")
if g.current_state is not None:
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_p3_aspiration.png")
from src.world import hisui_story as _hs
flags["hi_trial_given"] = True
caught(399, 396)
check(not _hs.condition(story, "caught_all:399,396,403"), "two of three is not a pass")
caught(403)
check(_hs.condition(story, "caught_all:399,396,403"), "Bidoof, Starly, Shinx: the trial's three")
flags["hi_trial_caught"] = True

print("6) a Survey Corps member: Kamado, Cyllene, the Pokedex, the Buizel, the first star")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_joined"), f"Kamado: welcome to the Survey Corps ({said[:1]})")
t = town("HISUI_JUBILIFE", (33, 10), room="hall_1f")
b0 = story.balls_left
check(talk(t, "Cyllene") and flags.get("hi_cyllene_set"), f"Cyllene sets you up ({said[:1]})")
t = town("HISUI_JUBILIFE", (31, 19), room="hall_1f")
check(talk(t, "Professor Laventon") and flags.get("received_pokedex_hisui"), "Laventon gives you the Pokedex and asks for a Buizel")
caught(418)
t = town("HISUI_JUBILIFE", (31, 19), room="hall_1f")
check(talk(t, "Professor Laventon") and flags.get("hi_buizel_shown"), "the Buizel shown to Laventon")
t = town("HISUI_JUBILIFE", (33, 10), room="hall_1f")
check(talk(t, "Cyllene") and _hs.rank(story) == 1, f"Cyllene: your first star ({story.badges.get('HISUI')})")
from src.world import levels as _lv
_orig = story.get_current_region
story.get_current_region = lambda: "HISUI"
_mode = getattr(story, "level_cap_mode", "STORY"); story.level_cap_mode = "OBEDIENCE"
check(_lv.obey_level(story) == 20, f"1 star: Pokemon up to Lv. 20 obey ({_lv.obey_level(story)})")
story.level_cap_mode = _mode
story.get_current_region = _orig

print("7) the Training Grounds: Zisu, your senior's battle")
t = town("HISUI_JUBILIFE", (19, 20))
check(talk(t, "Zisu") and flags.get("hi_zisu_lesson"), f"Zisu at the Training Grounds ({said[:1]})")
t = town("HISUI_JUBILIFE", (21, 21))
_who = "Rei" if _hs.female(story) else "Akari"
talk(t, _who)
cur = until(BATTLES, 300)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(25, 9)], f"{_who} battles you: Pikachu, Lv. 9 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("hi_senior_battled"), "the pilot's last battle won")
_end = next((sc for sc in _tm["HISUI_JUBILIFE"].get("scenes", []) if sc.get("flag") == "hi_pilot_end"), {})
if not flags.get("hi_pilot_end"):   # (it plays as you're back on the map after the battle; else on your next visit)
    t = town("HISUI_JUBILIFE", (47, 66), face=(0, -1)); settle(200)
check(flags.get("hi_pilot_end") and any("next orders" in x for x in _end.get("call", []))
      and not any("as far as Hisui goes" in x for x in _end.get("call", [])),
      "after the senior: word from the Galaxy Hall of the next orders (12-02: no more 'as far as Hisui goes')")
print(f"##### {len(fails)} failures")
