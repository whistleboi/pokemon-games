# Hisui batch 1 (12-01): the rest of the Obsidian Fieldlands walked (16 maps on Jordan's 4 x 4 cut + Oreburrow Tunnel,
# each joined to every map it meets) and missions 6-7: Kamado's summons, Mai at the Heights Camp, Lian and Irida at
# Grandtree Arena, the Noble Kleavor (the arena's boss), the Celestica Flute, the second star.
# Maps: dev/builders/town_maps/hisui.py (batch 1 part); areas: dev/builders/hisui_areas.py. Glue after harness_head.py:
#   bash dev/checks/run.sh hisui_b1
import json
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
_sp = g.loader.area_data["STORY_PROGRESSION"]
flags = story.story_flags
BATTLES = ("TrainerIntroState", "TrainerBattleState")
FIELD = ["ASPIRATION_HILL", "HORSESHOE_PLAINS", "FLOARO_GARDENS", "GRUELING_GROVE", "HISUI_LAKE_VERITY", "DEERTRACK_PATH",
         "DEERTRACK_HEIGHTS", "OBSIDIAN_FALLS", "SANDGEM_FLATS", "WINDSWEPT_RUN", "NATURES_PANTRY", "THE_HEARTWOOD_NORTH",
         "SANDGEM_FLATS_SOUTH", "RAMANAS_ISLAND", "THE_HEARTWOOD", "GRANDTREE_ARENA", "OREBURROW_TUNNEL"]

print("1) the Fieldlands: 16 maps + Oreburrow Tunnel, joined, each with the game's own wild Pokemon")
for key in FIELD:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    pool = g.loader.area_data.get(a.get("wild_pool_percentages", ""), {})
    back = all(key in (_tm.get(t) or {}).get("exits", {}).values() for t in m.get("exits", {}).values())
    listed = {o["target_area"] for o in a.get("travel_options", [])} >= set(m.get("exits", {}).values())
    check(m.get("art") and pic.startswith("la_ground/") and a.get("region") == "HISUI" and pool and back and listed,
          f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out (each leads back, each listed), {len(pool)} species")
check(_tm["OREBURROW_TUNNEL"]["exits"] == {"^": "OBSIDIAN_FALLS", "v": "THE_HEARTWOOD_NORTH"}, "Oreburrow Tunnel joins Obsidian Falls and The Heartwood")

print("2) missions 6-7: Kamado's summons, Mai, Lian, Irida")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_trial_caught",
           "hi_joined", "hi_cyllene_set", "received_pokedex_hisui", "hi_buizel_shown", "hi_zisu_lesson", "hi_senior_battled"):
    flags[_f] = True   # (the pilot played: hisui_pilot)
story.badges["HISUI"] = ["STAR_1"]
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m6"), f"Kamado: the Noble Kleavor's frenzy ({said[:1]})")
t = walked("DEERTRACK_HEIGHTS", (19, 106))
st = g.current_state
_dh = [o for o in _tm["DEERTRACK_HEIGHTS"]["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == "Warden Mai"]
check(_dh and getattr(st, "area_key", None) == "DEERTRACK_HEIGHTS", "Mai waits at the Heights Camp")
flags["hi_mai_met"] = True
_ga = [c for o in _tm["GRANDTREE_ARENA"]["people"] for c in (o if isinstance(o, list) else [o])]
lian = next(c for c in _ga if c.get("text") == "Warden Lian" and (c.get("event") or {}).get("battle"))
irida = next(c for c in _ga if c.get("text") == "Irida" and (c.get("event") or {}).get("battle"))
check(lian["event"]["battle"]["team"] == [704] and lian["event"]["battle"]["levels"] == [15], "Lian: Goomy, Lv. 15")
check(irida["event"]["battle"]["team"] == [471] and irida["event"]["battle"]["levels"] == [17], "Irida: Glaceon, Lv. 17")
flags["hi_lian_battled"] = flags["hi_irida_battled"] = True

print("3) the Noble Kleavor")
boss = _sp["GRANDTREE_ARENA"]["area_boss"]
check(boss["id"] == 900 and boss["level"] == 18 and boss["condition"] == "hi_irida_battled" and boss.get("no_catch"),
      "Grandtree Arena's boss: Noble Kleavor, Lv. 18, after Irida, not to be caught")
bx, by = _tm["GRANDTREE_ARENA"]["boss_spot"]
_art = _tm["GRANDTREE_ARENA"]["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in '.",s')
t = walked("GRANDTREE_ARENA", (nx, ny))
st = g.current_state
check(getattr(st, "_boss_spot", lambda: None)() == (bx, by), f"Kleavor waits by the middle of its arena ({bx}, {by})")
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState" and 900 in [getattr(p, "id", None) for p in vars(cur).values() if hasattr(p, "id") and hasattr(p, "level")],
      f"walking up to it: the Noble battle ({type(cur).__name__})")
if type(cur).__name__ == "WildBattleState":
    from src.world import noble as _nb
    nb = getattr(cur, "noble", None)
    check(nb and nb["gauge"] == 4 and nb["balm"] == "FOREST_BALM", f"a Noble battle: a frenzy gauge of 4 ({nb})")
    story.inventory["FOREST_BALM"] = 10
    cur.setup_action_menu()
    labels = [b.text if hasattr(b, "text") else getattr(b, "label", "") for b in cur.action_menu.buttons]
    check(any("BALM" in str(l) for l in labels), f"a BALM button beside FIGHT / BAG / POKEMON / RUN ({labels})")
    _nb.throw(cur)
    _d = cur.__dict__.get("_noble_dodge")   # (canon gaps G7: Kleavor lunges first - dodged, then the throw)
    if _d is not None:
        _d.press(_d.way); _d.ended -= 10 ** 4
        _nb.draw(cur, g.screen)
    check(getattr(cur, "_balm_throw", False) and cur.phase == "BATTLE", "BALM: a dodge, then the math problem comes up")
    cur.resolve_turn(True)
    cur.turn_actions.pop(0)()
    check(nb["gauge"] == 3 and story.inventory["FOREST_BALM"] == 9, f"a right answer: a balm hits, a bar of frenzy gone ({nb['gauge']})")
    _nb.throw(cur); cur.resolve_turn(False); cur.turn_actions.pop(0)()
    check(nb["gauge"] == 3 and story.inventory["FOREST_BALM"] == 8, "a wrong answer: the balm misses")
    cur.opponent_hp = max(1, cur.opp_max_hp // 4)
    _nb.throw(cur); cur.resolve_turn(True); cur.turn_actions.pop(0)()
    check(nb["gauge"] == 1, f"worn down to a quarter: a great hit, two bars ({nb['gauge']})")
    _nb.throw(cur); cur.resolve_turn(True); cur.turn_actions.pop(0)()
    check(nb["gauge"] == 0 and cur.opponent_hp == 0 and getattr(cur, "_noble_calmed", False) and not cur.turn_actions,
          "the gauge empty: the Noble calms down - the battle is won")
    cur.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_b1_noble.png")
flags["hi_kleavor_calmed"] = True
t = walked("DEERTRACK_HEIGHTS", (19, 106))
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
from src.world import hisui_story as _hs
check(talk(t, "Cyllene") and _hs.rank(story) == 2, f"Cyllene: the second star ({story.badges.get('HISUI')})")
_mai = next(c for o in _tm["DEERTRACK_HEIGHTS"]["people"] for c in (o if isinstance(o, list) else [o])
            if c.get("text") == "Warden Mai" and "CELESTICA_FLUTE" in (c.get("event") or {}).get("gift_item", {}))
check(_mai["condition"] == ["hi_kleavor_calmed", "not:hi_ride_wyrdeer"], "Mai gives the Celestica Flute (Wyrdeer) once Kleavor is calm")
print(f"##### {len(fails)} failures")
