# Rotation battles (12-11, Kalos's Battle Maison - Jordan: "Triple and rotation"): a wheel of three a side, only the front
# one battling (src/states/battle_rotation.py). Played through the buttons: one question a turn, ROTATE (once a turn),
# moves only on the fronts, the trainer's own rotation, a front one fainting, and a win. Screenshots go to <out>/rotations.
#   bash dev/checks/run.sh rotations
import os as _os
from src.states.overworld import common as _common
from src.states.battle import TrainerIntroState
from src.states.battle_rotation import RotationBattleState
from src.states.battle_double import battle_options
fails = 0
SHOTS = _os.path.join(S, "rotations")
_os.makedirs(SHOTS, exist_ok=True)


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(kind, button=1, pos=pos)
        left = g.ui_manager.unconsumed([ev])
        if left:
            g.current_state.handle_events(left)


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, _os.path.join(SHOTS, name))


LOG = []


def run(b, frames=4000):
    """Play frames, tapping through text, till b waits for a choice (or the battle is over)."""
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            if not LOG or LOG[-1] != tuple(box.text_lines):
                LOG.append(tuple(box.text_lines))
            click(box.rect.center)
        st.update()
        if st is b and b.phase == "MENU" and not b.dialogue_box.visible:
            return True
        if st is not b and not isinstance(st, TrainerIntroState):
            return False
    return False


def lines():
    return [l for t in LOG for l in t]


def mon(pid, level, moves):
    p = mk(pid)
    p.level = level
    p.moves = list(moves)
    p.current_hp = p.get_max_hp()
    return p


def answer(b, right=True):
    idx = b.options.index(b.correct_ans) if right else next(i for i, o in enumerate(b.options) if o != b.correct_ans)
    b.math_ui.on_click(idx)
    for _ in range(80):
        b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break


def open_fight(b, move):
    click(b.action_menu.buttons[0].rect.center)
    click(next(x for x in b.move_buttons[:-1] if x.text == move.replace("-", " ")).rect.center)


import random as _rnd
_rnd.seed(1211)   # (12-11: pinned, as triples - a crit or a miss can't change the turn)
story.level_cap_mode = "NONE"
story.enter_region("KALOS")
story.current_area_key = "KILOUDE_CITY"
info = {"name": "Chatelaine Morgan", "class": "FRONTIER_BRAIN", "sprite": "sd_morgan.png", "team": [226, 586, 317, 707],
        "levels": [50, 50, 50, 50], "rotation": True, "rewards": {"balls": 1}}

import random as _r0; _r0.seed(7)   # (12-11 Checks: the whole run on one seed - a move missing in 2) or 3) failed 1 run in 24)
print("1) a rotation battle from the data: a wheel of three a side")
check(battle_options(info).get("rotation") is True, "\"rotation\": true on the trainer is a battle option")
a1 = mon(9, 50, ["SURF", "ICE-BEAM", "PROTECT", "TACKLE"])
a2 = mon(26, 50, ["THUNDERBOLT", "EARTHQUAKE", "QUICK-ATTACK", "TACKLE"])
a3 = mon(3, 50, ["GIGA-DRAIN", "SLUDGE-BOMB", "TACKLE", "GROWL"])
a4 = mon(6, 50, ["FLAMETHROWER", "TACKLE"])
story.player_team = [a1, a2, a3, a4]
intro = _common._start_event_battle(g, "KILOUDE_CITY", dict(info), None)
b = intro.next_state
check(isinstance(b, RotationBattleState), f"a RotationBattleState ({type(b).__name__})")
check([p.id for p in b.o_slots] == [226, 586, 317] and b.p_slots == [a1, a2, a3], "three foes out; your first three")
for _f in b.opponent_team:   # (the foes only Growl till part 5: nothing of yours faints by chance)
    _f.moves = ["GROWL"]
check(b.battlers("player") == [a1] and b.battlers("opponent") == [b.o_slots[0]], "only the fronts battle")
g.change_state(intro)
for _ in range(800):
    st = g.current_state
    if st is b:
        break
    if st.dialogue_box.visible and not st.dialogue_box.is_finished:
        LOG.append(tuple(st.dialogue_box.text_lines))
        st.dialogue_box.advance()
    st.update()
run(b)
check(b.phase == "MENU" and b.player_pokemon is a1, "the front one picks")
rot = next((x for x in b.action_menu.buttons if getattr(x, "text", "") == "ROTATE"), None)
check(rot is not None and not any(getattr(x, "text", "") == "SHIFT" for x in b.action_menu.buttons), "ROTATE on offer, no SHIFT")
shot("01_menu.png")

print("2) ROTATE: one of the other two to the front, once a turn")
click(rot.rect.center)
check(b.phase == "ROTATE_PICK" and [x.text for x in b._rot_buttons[:-1]] == ["RAICHU", "VENUSAUR"],
      f"the two beside it ({[x.text for x in b._rot_buttons]})")
shot("02_rotate_pick.png")
click(b._rot_buttons[1].rect.center)
check(b.p_slots[0] is a3 and b.player_pokemon is a3 and b.phase == "MENU", "VENUSAUR is at the front, picking its move")
check(not any(getattr(x, "text", "") == "ROTATE" for x in b.action_menu.buttons), "no second ROTATE this turn")
shot("03_rotated.png")

print("3) one question a turn; the move hits the foe's front")
open_fight(b, "SLUDGE-BOMB")
check(b.phase == "BATTLE", f"no target to pick: straight to the question ({b.phase})")
foes_hp = {id(m): m.current_hp for m in b.o_slots}
answer(b)
check(b.phase == "D_RESOLVE", f"one answer: the turn plays ({b.phase})")
LOG.clear()
run(b)
check(any("SLUDGE BOMB" in l.upper() for l in lines()), "VENUSAUR used its move")
hurt = [m for m in b.o_slots if m.current_hp < foes_hp[id(m)]]
check(len(hurt) == 1 and hurt[0] is b.o_slots[0], f"only the foe's front was hit ({[m.display_name for m in hurt]})")
check(b.phase == "MENU" and any(getattr(x, "text", "") == "ROTATE" for x in b.action_menu.buttons), "next turn: ROTATE again")

print("4) Earthquake hits only the foe's front")
from src.pokemon import moves as movelib
hit = b.move_targets(b.p_slots[0], movelib.info(g, "EARTHQUAKE"))
check(hit == [b.o_slots[0]], f"Earthquake: the foe's front only ({[m.display_name for m in hit]})")

print("5) the trainer rotates to a better hit")
fire = mon(6, 50, ["FLAMETHROWER", "TACKLE"])
b.o_slots[1] = fire
b.opponent_team.append(fire)
b.o_slots[0].moves = ["TACKLE"]
b.p_slots[0] = a3
import random as _r
_r.seed(1)
for _ in range(10):
    b._foe_rotates()
    if b.o_slots[0] is fire:
        break
check(b.o_slots[0] is fire, f"the foe's CHARIZARD came round to face VENUSAUR ({b.o_slots[0].display_name})")
check(any("rotated in" in l for l in b._form_msgs), f"\"... rotated in CHARIZARD!\" ({b._form_msgs[-1:]})")
b._form_msgs = []

print("6) the front one fainting: the bench's next, or the wheel turns")
b.p_slots[0].current_hp = 0
b._d_down.add(id(b.p_slots[0]))
check(b._replace_fainted() and g.current_state is not b, "you pick who comes in (the party list)")
g.current_state.on_select(3)
check(b.p_slots[0] is a4, f"CHARIZARD from the bench takes the front ({b.p_slots[0].display_name})")
run(b)
b.p_slots[0].current_hp = 0
b._d_down.add(id(b.p_slots[0]))
b._replace_fainted()
b._begin_input()
check(b._alive(b.p_slots[0]) and b.p_slots[0] in (a1, a2), f"no bench left: the wheel turns ({b.p_slots[0].display_name})")
shot("04_after_faint.png")

print("7) a win")
for x in b.opponent_team:
    if x is not None:
        x.current_hp = 0
b._end_check()
for _ in range(600):
    st = g.current_state
    if st is not b:
        break
    if st.dialogue_box.visible and not st.dialogue_box.is_finished:
        st.dialogue_box.advance()
    st.update()
check(g.current_state is not b, "the battle ends in a win")

print(f"##### {fails} failures")
