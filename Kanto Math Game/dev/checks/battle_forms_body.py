# ---- Two shared battle pieces (12-14, Jordan's Kalos picks via the hub; game-wide, content with the regions):
#  1) "hp_forms": a foe changes form at set HP points, stats, types, name and picture in place (Zygarde 10% -> 50% ->
#     Complete) - src/states/battle_hp_forms.py;
#  2) "loss_ok": losing doesn't white out, the story goes on (Z-A's partner battle) - battle.py.
#   bash dev/checks/run.sh battle_forms
import random as _r
from src.states.battle import WildBattleState, TrainerBattleState
from src.states import battle_hp_forms as hpf
from src.pokemon import forms
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def click(pos):
    for t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(t, button=1, pos=pos)
        if not g.ui_manager.handle_events([ev]):
            g.current_state.handle_events([ev])


def run(b, frames=900, log=None):
    log = log if log is not None else []
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible:
            shown = tuple(box.text_lines)
            if getattr(run, "_last", None) != (id(box), shown):
                run._last = (id(box), shown)
                log.extend(shown)
            click(box.rect.center)
        st.update()
        if st is b and b.phase == "MENU" and not b.dialogue_box.visible and not b.turn_actions:
            break
    return log


def fight(b):
    click(b.action_menu.buttons[0].rect.center)
    click(b.move_buttons[0].rect.center)
    b.math_ui.on_click(b.options.index(b.correct_ans))


def lv(pid, level, moves=None):
    p = mk(pid)
    p.level = level
    p.moves = list(moves or [])
    p.current_hp = p.get_max_hp()
    return p


story.level_cap_mode = "NONE"
story.current_area_key = "KALOS_ROUTE_18" if "KALOS_ROUTE_18" in g.loader.area_data["STORY_PROGRESSION"] else story.current_area_key
_area = story.current_area_key

print("1) Zygarde 10% -> 50% -> Complete at half HP, in place")
Z10 = {"HP": 54, "ATTACK": 100, "DEFENSE": 71, "SPECIAL-ATTACK": 61, "SPECIAL-DEFENSE": 85, "SPEED": 115}   # (canon: Kalos's content)
Z50 = {"HP": 108, "ATTACK": 100, "DEFENSE": 121, "SPECIAL-ATTACK": 81, "SPECIAL-DEFENSE": 95, "SPEED": 95}
ZC = {"HP": 216, "ATTACK": 100, "DEFENSE": 121, "SPECIAL-ATTACK": 91, "SPECIAL-DEFENSE": 95, "SPEED": 85}
STEPS = [{"below": 0.5, "id": 718, "stats": Z50, "lines": ["{was} gathered its Cells!", "{was} became {name}!"]},
         {"below": 0.5, "id": 6002, "stats": ZC, "lines": ["{was} became {name}!"]}]
story.player_team = [lv(6, 90, ["GROWL"])]
zy = g.loader.fetch_specific(6001)
from src.pokemon.data import Pokemon
foe = Pokemon(zy, g.assets)
foe.level = 70
foe.base_stats = dict(Z10)
foe.moves = ["GROWL"]
foe.current_hp = foe.get_max_hp()
name0, stats0, max0, img0 = foe.display_name, dict(foe.base_stats), foe.get_max_hp(), foe.image
b = WildBattleState(g, foe, _area)
b.battle_options["hp_forms"] = STEPS
g.change_state(b)
run(b)
check(b.opponent_pokemon is foe and "10" in name0, f"a 10% Forme foe ({name0}, HP {max0})")
check(hpf.end_of_turn(b) == [], "above half: no change")
b.opponent_hp = int(b.opp_max_hp * 0.4)
hp_before = b.opponent_hp
lines = hpf.end_of_turn(b)
check(lines and "became" in lines[-1], f"at 40%: it changes, its own lines ({lines})")
want = Pokemon(g.loader.fetch_specific(718), g.assets)
check(foe.display_name != name0 and foe.base_stats == Z50 and foe.types == list(want.types),
      f"name, stats and types those of the form it became ({foe.display_name}, HP base {foe.base_stats.get('HP')})")
check(b.opp_max_hp == foe.get_max_hp(), f"the HP bar's max follows ({max0} -> {b.opp_max_hp})")
check(b.opp_max_hp > max0 and b.opponent_hp == hp_before + (b.opp_max_hp - max0), f"its HP rose by the rise in max (Power Construct): {hp_before} -> {b.opponent_hp}")
check(foe.image is not img0, "its picture switched")
check(forms.is_changed(foe) and foe._form_state["display_name"] == name0, "what it was is kept for the battle's end")
mid_name, mid_max = foe.display_name, b.opp_max_hp
b.opponent_hp = int(b.opp_max_hp * 0.6)
check(hpf.end_of_turn(b) == [], "the next step waits for its own share")
b.opponent_hp = int(b.opp_max_hp * 0.3)
lines = hpf.end_of_turn(b)
check(lines and foe.display_name != mid_name and "COMPLETE" in foe.display_name.upper(), f"then Complete Forme ({foe.display_name})")
check(b.opp_max_hp > mid_max and foe._form_state["display_name"] == name0, f"bigger again ({mid_max} -> {b.opp_max_hp}); still its 10% self underneath")
check(hpf.end_of_turn(b) == [], "no steps left: no more changes")
forms.revert_form(foe)
check(foe.display_name == name0 and foe.base_stats == stats0, "put back as it was (as after the battle)")

print("2) The same through a real turn: the change at the turn's end")
foe2 = Pokemon(g.loader.fetch_specific(6001), g.assets)
foe2.level, foe2.moves = 70, ["GROWL"]
foe2.base_stats = dict(Z10)
foe2.current_hp = foe2.get_max_hp()
story.player_team = [lv(6, 90, ["GROWL"])]
b = WildBattleState(g, foe2, _area)
b.battle_options["hp_forms"] = STEPS
g.change_state(b)
run(b)
b.opponent_hp = int(b.opp_max_hp * 0.45)
_r.seed(3)
fight(b)
log = run(b, 1500)
check(any("became" in ln for ln in log) and foe2.display_name != foe.display_name or forms.is_changed(foe2), f"changed during the turn ({foe2.display_name}; {[ln for ln in log if 'became' in ln][:2]})")
check(b.opponent_hp > int(b.opp_max_hp * 0.45) - 1 or b.opponent_hp > 0, "still in the fight with its new HP")

print("3) A form given outright (any region's boss): {form, name, types, stats}")
foe3 = lv(25, 40, ["GROWL"])
story.player_team = [lv(6, 90, ["GROWL"])]
b = WildBattleState(g, foe3, _area)
b.battle_options["hp_forms"] = [{"below": 0.6, "hp": "full", "form": {"form": "boss", "name": "Angry Pikachu", "types": ["ELECTRIC", "FIGHTING"],
                                  "stats": {"HP": 80, "ATTACK": 120, "DEFENSE": 60, "SPECIAL-ATTACK": 90, "SPECIAL-DEFENSE": 70, "SPEED": 130}}}]
g.change_state(b)
run(b)
b.opponent_hp = 3
lines = hpf.end_of_turn(b)
check(foe3.display_name == "Angry Pikachu" and foe3.types == ["ELECTRIC", "FIGHTING"], f"its new name and types ({lines})")
check(b.opponent_hp == b.opp_max_hp, "hp: full - back to full")

print("4) Losing is fine: no white-out, the team healed, the story goes on")
story.current_area_key = _area
mine = lv(10, 3, ["STRING-SHOT"])
story.player_team = [mine]
told = []
foe4 = lv(6, 90, ["FLAMETHROWER"])
b = TrainerBattleState(g, [foe4], trainer_img_name="steven.png", trainer_class="YOUNGSTER", trainer_name="Partner",
                       area_name=_area, options={"loss_ok": True})
b.after_battle = lambda bb, won: told.append(won)
g.change_state(b)
run(b)
b.player_hp = 0
mine.current_hp = 0
b.trigger_outro(win=False)
text = list(b.dialogue_box.text_lines) if hasattr(b.dialogue_box, "text_lines") else []
log = run(b, 600)
allt = " ".join(text + log)
check("whited out" not in allt, "no 'whited out'")
check(told == [False], f"the battle's after_battle told it was lost ({told})")
check(g.current_state is not b and story.current_area_key == _area, f"back on the map where you were ({story.current_area_key})")
check(mine.current_hp == mine.get_max_hp(), "the team healed")
mine.current_hp = 0
story.player_team = [mine]
b = TrainerBattleState(g, [lv(6, 90, ["FLAMETHROWER"])], trainer_img_name="steven.png", trainer_class="YOUNGSTER", trainer_name="Partner",
                       area_name=_area, options={"loss_ok": {"heal": False}})
mine.current_hp = 1
g.change_state(b)
run(b)
b.player_hp = 0
mine.current_hp = 0
b.trigger_outro(win=False)
run(b, 600)
check(mine.current_hp == 0 and story.current_area_key == _area, "{heal: false}: no heal, still no white-out")
print(f"##### {fails} failures")
