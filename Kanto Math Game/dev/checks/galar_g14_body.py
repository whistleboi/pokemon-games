# Galar canon gaps, G14 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Kabu's Gym mission as Shield has it - each wild
# battle 2-on-1, the patch's Gym Trainer's Pokemon competing (src/states/battle_rival_wild.py on Systems' S10). Played
# through the battle's buttons. Lean: no save.
#   bash dev/checks/run.sh galar_g14
import json
import random as _rnd
from src.states.battle import TrainerIntroState
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.battle_rival_wild import RivalWildBattleState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(kind, button=1, pos=pos)
        left = g.ui_manager.unconsumed([ev])
        if left:
            g.current_state.handle_events(left)


LOG = []


def run(b, frames=4000, stop=("MENU",)):
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            if not LOG or LOG[-1] != tuple(box.text_lines):
                LOG.append(tuple(box.text_lines))
            click(box.rect.center)
        st.update()
        if st is b and b.phase in stop and not b.dialogue_box.visible:
            return True
        if st is not b and not isinstance(st, TrainerIntroState):
            return False
    return False


def lines():
    return [l for t in LOG for l in t]


def mon(pid, level, moves):
    from src.pokemon.data import Pokemon
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=3.125)
    p.level = level
    p.moves = list(moves)
    p.current_hp = p.get_max_hp()
    return p


def answer(b):
    b.math_ui.on_click(b.options.index(b.correct_ans))
    for _ in range(80):
        b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break


def fight(b, move, target=0):
    click(b.action_menu.buttons[0].rect.center)
    click(next(x for x in b.move_buttons[:-1] if x.text == move.replace("-", " ")).rect.center)
    if b.phase == "TARGET_SELECT":
        click(b._target_buttons[target].rect.center)
    answer(b)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
story.story_flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
story.level_cap_mode = "NONE"
_rnd.seed(1215)
from src.world import seasons as _seasons
_seasons.area_weather = lambda *a, **k: None
AREA = story.current_area_key
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

print("1) the field: each patch's Gym Trainer with Bulbapedia's team")
_ev = [c["event"] for r in [_tm["MOTOSTOKE"]["rooms"]["gym"]] for o in r["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and isinstance(c.get("event"), dict) and c["event"].get("mo_wild")]
check(sorted((e["mo_wild"][0], e["mo_rival"][0], tuple(t for t, _l in e["mo_rival"][1])) for e in _ev) ==
      [(37, "Gym Trainer Darren", (837, 58)), (607, "Gym Trainer Chaka", (850, 757)), (850, "Gym Trainer Elle", (757,))],
      "Vulpix + Darren, Litwick + Chaka, Sizzlipede + Elle")

print("2) a 2-on-1 battle, played")
mine = mon(9, 40, ["SURF", "TACKLE"])
story.player_team = [mine]
wild, riv = mon(37, 24, ["GROWL"]), mon(837, 24, ["GROWL"])
b = RivalWildBattleState(g, wild, AREA, "Gym Trainer Darren", [riv])
b.facility = {"world": "galar_gyms", "mo": True}
check(b.o_slots[0] is b.wild and b.o_slots[1] is riv and b.p_slots[0] is mine and b.p_slots[1] is None,
      "your one against the wild Vulpix and Darren's Rolycoly")
check(b._label(riv) == "Gym Trainer Darren's ROLYCOLY" and b._label(b.wild).startswith("Wild"), f"named ({b._label(riv)})")
g.change_state(b)
run(b)
check(any("compete with you" in l for l in lines()), "Darren sends it out to compete")
g.current_state.draw(); pygame.image.save(g.screen, "dev/checks/out/galar_g14_battle.png")
LOG.clear()
b.throw_from_bag(riv); run(b)
check(any("another Trainer" in l for l in lines()), "no catching Darren's Pokemon")
riv.current_hp = 1
xp0 = mine.exp if hasattr(mine, "exp") else None
LOG.clear()
fight(b, "TACKLE", target=1)
run(b)
check(riv.current_hp <= 0 and g.current_state is b and b.wild.current_hp > 0, "Rolycoly down, the battle goes on")
check(xp0 is None or mine.exp == xp0, "no Exp. for the trainer's Pokemon")
b.wild.current_hp = 1
LOG.clear()
fight(b, "TACKLE", target=0)
run(b, stop=("CATCH_OFFER",))
if b.phase == "CATCH_OFFER":
    b.skip_offered(); run(b)
check(g.current_state is not b and b.player_won and not b.rival_ko, f"the wild one beaten: the battle's won ({type(g.current_state).__name__})")
check(story.story_flags.get("gl_mo_points") == 1, f"Kabu's mission: +1 ({story.story_flags.get('gl_mo_points')})")

print("3) the trainer's Pokemon knocks the wild one out: no point")
story.player_team = [mon(9, 40, ["GROWL"])]
wild2, riv2 = mon(37, 24, ["GROWL"]), mon(58, 60, ["FLAMETHROWER"])
b = RivalWildBattleState(g, wild2, AREA, "Gym Trainer Darren", [riv2])
b.facility = {"world": "galar_gyms", "mo": True}
b._acting = riv2
b.wild.current_hp = 0
b._collect_faints()
check(b.rival_ko, "the rival's knockout is marked")
from src.world import galar_gyms
said2 = galar_gyms.after_battle(g, {"mo": True, "rival_ko": True}, True)
check(story.story_flags.get("gl_mo_points") == 1 and "no points" in said2[0], f"no point ({said2[0]})")

print("4) batch 2: the stadium raids and Eternamax with partners")
from src.world import galar_story as gs, story_events as se
F = story.story_flags
F.update({"starter_galar": 813, "galar_version": "SHIELD"})
pm = gs.raid_partners(story, "pg_milo")
check([(p["name"], p["id"]) for p in pm] == [("Hop", 812), ("Piers", 862), ("Milo", 842)], f"Turffield: Hop's Rillaboom, Piers, Milo's Appletun ({[(p['name'], p['id']) for p in pm]})")
pe = gs.raid_partners(story, "eternamax")
check([p["id"] for p in pe] == [812, 8001, 8002], "Eternamax: Hop, crowned Zacian and Zamazenta")
check(all(se.EVENTS[k]["boss"].get("partners") for k in ("galar_pg_turffield", "galar_pg_hulbury", "galar_pg_motostoke", "galar_eternatus_2"))
      and not se.EVENTS["galar_pg_hammerlocke"]["boss"].get("partners"), "the three raid stadiums and Eternamax have partners; Hammerlocke's is yours alone")
story.player_team = [mon(9, 70, ["SURF", "TACKLE"])]
st = town("MOTOSTOKE", (21, 44), room="gym")
gs._boss(st, se.EVENTS["galar_eternatus_2"], [])
bb = until(("BossBattle",), 900)
allies = getattr(bb, "raid_allies", None) or []
check(type(bb).__name__ == "BossBattle" and [m.id for _n, _s, m in allies] == [812, 8001, 8002] and [m.level for _n, _s, m in allies] == [60, 70, 70]
      and bb.battle_options.get("raid_kos") == {"left": 4}, f"the Eternamax battle: three beside you, four knockouts ({[(n, m.id) for n, _s, m in allies]})")
bb.draw(); pygame.image.save(g.screen, "dev/checks/out/galar_g14_eternamax.png")
print(f"##### {len(fails)} failures")
