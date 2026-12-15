# Lumiose City, its own region (12-01, Jordan via the hub): "Lumiose City" on the start screen begins Legends Z-A - Lumiose
# five years later, with nothing; your Team MZ partner offers Chikorita / Tepig / Totodile at the station; Z-A's own
# levels from Lv. 5; its own Lumiose Pokedex (232); its own party, PC and Bag; the city's gates shut while it's played.
# Kalos no longer leads into Z-A (no train), and Kalos's Lumiose shows none of Z-A. After Z-A's post-game (its last
# mission) the move-region offer. Glue after harness_head.py:
#   bash dev/checks/run.sh lumiose_start
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.states.menus import RegionSelectionState
from src.world import kalos_story

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.states.overworld.common import _run_story_event
from src.world import kalos_story

print("1) The start screen")
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
g.intro_scenes = False
g.start_new_game(); g.player_name, g.player_character = "CALEM", "calem"
story = g.story_manager
rs = RegionSelectionState(g)
check("LUMIOSE" in rs.regions and rs.regions.index("LUMIOSE") == rs.regions.index("KALOS") + 1,
      f"Lumiose City is on the start screen, after Kalos ({rs.regions})")
rs.selected_idx = rs.regions.index("LUMIOSE")
rs.confirm_selection()
picked = None
for _i in range(8):   # (your partner; the math level; then Lumiose's opening)
    settle(5)
    c = g.current_state
    if type(c).__name__ == "RivalSelectionState" and picked is None:
        picked = [k for _n, k in c.options]
        c.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="a")])
        c._move(1); c.confirm_selection()   # (the second: Urbain for a boy - not the one by look)
    elif hasattr(c, "on_confirm") and type(c).__name__ == "DifficultySelectionState":
        c.on_confirm()
    elif type(c).__name__ in ("AreaTransitionState", "CityState", "WalkTownState"):
        break
until(("CityState", "WalkTownState"), 900)
settle(60)
check(story.starting_region == "LUMIOSE" and story.current_area_key == "LUMIOSE_NORTH_EAST" and story.get_current_region() == "LUMIOSE",
      f"you start in Lumiose, in the Lumiose City region ({story.current_area_key}, {story.get_current_region()})")
check(story.story_flags.get("lumiose_active") and story.story_flags.get("za_started") and not [p for p in story.player_team if p],
      "Z-A's mode on, and you arrive with nothing")
check(story.active_store == "LUMIOSE", f"its own party, PC and Bag ({story.active_store})")
dex = story.get_region_start("LUMIOSE").get("dex_list") or []
check(len(dex) == 232 and dex[:3] == [152, 153, 154] and dex[-1] == 150, f"Z-A's own Lumiose Pokedex ({len(dex)})")
check(picked == ["sd_taunie", "sd_urbain"] and (story.region_rivals.get("LUMIOSE") or {}).get("character") == "sd_urbain"
      and story.region_rivals["LUMIOSE"]["name"] == "URBAIN",
      f"you choose your Team MZ partner at the start (Taunie shown first for a boy; Urbain picked, name kept) ({picked})")
check(kalos_story.condition(story, "za_partner:urbain") and not kalos_story.condition(story, "za_partner:taunie"),
      "your pick, not your look, decides your partner")
g.player_character = "serena"
check(story.rival_options("LUMIOSE")[0][1] == "sd_urbain", "for a girl Urbain is shown first (Z-A's other-look partner)")
g.player_character = "calem"
heard_open = " ".join(said)
check("Gare de Lumiose" in heard_open or "redevelopment" in heard_open, "Z-A's opening at the station")

print("2) Your first partner and the first mission")
tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
ne = tm["LUMIOSE_NORTH_EAST"]
partners = [c for o in ne["people"] for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict) and (c.get("event") or {}).get("za_starter")]
partner = next((c for c in partners if "world:kalos_story:za_partner:urbain" in (c.get("condition") or [])), None)
check(partner and partner.get("text") == "Urbain" and len(partners) == 2, f"Urbain, your pick, waits at the station ({[c.get('text') for c in partners]})")
said.clear()
_run_story_event(g.current_state, partner["event"], lambda c: True, lambda lines: said.extend(lines))
pl = until(("PickListState",), 300)
pl.pick(152); settle(30)
team = [p for p in story.player_team if p]
check(team and team[0].id == 152 and team[0].level == 5 and story.story_flags.get("received_starter_lumiose"),
      f"Chikorita at Lv. 5 from your partner ({[(p.id, p.level) for p in team]})")
andi = next(c for o in ne["people"] for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "za_mm01")
check(andi["event"]["battle"]["levels"] == [4] and "world:kalos_story:za_mode" in andi["condition"],
      "the first mission's battle at Z-A's own level (Andi's Pancham Lv. 4)")
missions = {m["id"]: m for m in g.loader.area_data.get("JOURNAL_MISSIONS", [])}
check("kalos_za1" not in missions and (missions.get("kalos_za2") or {}).get("condition", {}).get("required_region") == "LUMIOSE",
      "the Journal's Z-A missions are the Lumiose City region's (no train step)")

print("3) The city's gates while Z-A is played")
st = town("LUMIOSE_NORTH_EAST", (60, 60))
gate = [b for b in ne.get("barred", []) if "redevelopment" in str(b.get("lines"))]
check(gate and all(tuple(t) in st.barred for t in gate[0]["tiles"]), "Lumiose's gates are shut")

print("4) Kalos's Lumiose shows none of Z-A")
story.story_flags.pop("lumiose_active")
story.story_flags["kalos_version"] = "X"   # (a Kalos game has picked X or Y, and its rival)
story.assign_region_rival("KALOS")["chosen"] = True
check(story.get_current_region() == "KALOS", "without Z-A's mode the same maps are Kalos's")
check(not kalos_story.condition(story, "za_mode"), "Z-A's cast hidden")
st = town("LUMIOSE_NORTH_EAST", (60, 60))
check(not any(tuple(t) in st.barred for t in gate[0]["tiles"]), "and the gates open")
station = ne["rooms"]["station"]
check(not any(isinstance(c, dict) and c.get("text") == "Train attendant" for o in station["people"] for c in (o if isinstance(o, list) else [o])),
      "no train from Kalos into Z-A")
story.story_flags["lumiose_active"] = True
story.visited_region_set.discard("KALOS"); story.story_flags.pop("unlocked_kalos_badges", None)   # (step 4 walked Kalos's Lumiose only to look: a Lumiose player hasn't been to Kalos)

print("4b) The story level cap climbs with Z-A's story (no Gyms: REGION_START level_ladder; the encyclopedia 12-01)")
from src.world import levels
_keep = dict(story.story_flags)
_caps = []
for _f in (None, "za_mm01", "za_mm24", "za_mm36_partner", "za_royale_14"):
    if _f:
        story.story_flags[_f] = True
    _caps.append(levels.story_level_cap(story))
story.story_flags.clear(); story.story_flags.update(_keep)
check(story.get_current_region() == "LUMIOSE" and _caps == sorted(_caps) and _caps[0] <= 8 and _caps[2] >= 50 and _caps[-1] >= 80,
      f"Lv. cap through Z-A: start, Bag Thief, Rank C, Ange Floette, before L ({_caps})")

print("5) After Z-A's post-game: a move")
check(not story.is_region_champion("LUMIOSE"), "not before Z-A's last mission")
story.story_flags["za_mm42"] = True
check(story.is_region_champion("LUMIOSE"), "Z-A's last mission is the Lumiose City title")
_new = [k for k, _c in RegionSelectionState.new_regions(story)]
check("LUMIOSE" not in _new and "KALOS" in _new, f"the move offer: anywhere not yet played, Kalos too ({_new})")
nxt = story.move_to_region("KALOS")
check(not story.story_flags.get("lumiose_active") and story.get_current_region() == "KALOS",
      "moving to Kalos ends Z-A's mode: Lumiose is Kalos's again")

print(f"##### {len(fails)} failures")
