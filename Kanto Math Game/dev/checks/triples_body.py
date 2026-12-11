# Triple battles (12-11, Kalos's Battle Maison - Jordan: "Triple and rotation"): three Pokemon a side, built on the double
# battle engine (src/states/battle_triple.py). Played through the buttons: one question per Pokemon's action (three a turn),
# reach (left / middle / right), SHIFT, spread moves only on those in reach, the end of turn for all three, the centre rule,
# and a win. Screenshots go to <out>/triples.
#   bash dev/checks/run.sh triples
import os as _os
from src.states.overworld import common as _common
from src.states.battle import TrainerIntroState
from src.states.battle_triple import TripleBattleState
from src.states.battle_double import battle_options
fails = 0
SHOTS = _os.path.join(S, "triples")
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
_rnd.seed(1211)   # (12-11, hub: a crit or a miss could knock one of yours out mid-check and open the party list - pinned)
story.level_cap_mode = "NONE"
story.enter_region("KALOS")
story.current_area_key = "KILOUDE_CITY"
info = {"name": "Chatelaine Dana", "class": "FRONTIER_BRAIN", "sprite": "sd_dana.png", "team": [221, 691, 547, 82],
        "levels": [50, 50, 50, 50], "triple": True, "rewards": {"balls": 1}}

print("1) a triple battle from the data: three a side")
check(battle_options(info).get("triple") is True, "\"triple\": true on the trainer is a battle option")
a1 = mon(9, 50, ["SURF", "ICE-BEAM", "PROTECT", "TACKLE"])
a2 = mon(26, 50, ["THUNDERBOLT", "EARTHQUAKE", "QUICK-ATTACK", "TACKLE"])
a3 = mon(3, 50, ["GIGA-DRAIN", "SLUDGE-BOMB", "TACKLE", "GROWL"])
a4 = mon(6, 50, ["FLAMETHROWER", "TACKLE"])
story.player_team = [a1, a2, a3, a4]
intro = _common._start_event_battle(g, "KILOUDE_CITY", dict(info), None)
b = intro.next_state
check(isinstance(b, TripleBattleState) and b.is_doubles, f"a TripleBattleState ({type(b).__name__})")
check([p.id for p in b.o_slots] == [221, 691, 547] and b.p_slots == [a1, a2, a3], "three foes out; your first three")
for _f in b.opponent_team:   # (the foes only Growl: nothing of yours faints, so every turn comes back to the menu)
    _f.moves = ["GROWL"]
g.change_state(intro)
for _ in range(800):
    st = g.current_state
    if st is b:
        break
    if st.dialogue_box.visible and not st.dialogue_box.is_finished:
        LOG.append(tuple(st.dialogue_box.text_lines))
        st.dialogue_box.advance()
    st.update()
check(any(", " in l and " and " in l and "sent out" in l for l in lines()), f"\"... sent out A, B and C!\" ({[l for l in lines() if 'sent out' in l][:1]})")
run(b)
check(b.phase == "MENU" and b._slot_turn == 0, "the left one picks first")
shot("01_menu_left.png")

print("2) reach: the left one reaches the foes' left and middle; the middle one all three")
open_fight(b, "ICE-BEAM")
names = [x.text for x in b._target_buttons[:-1]]
check(b.phase == "TARGET_SELECT" and set(names) == {b.o_slots[0].display_name.upper(), b.o_slots[1].display_name.upper(),
                                                     a2.display_name.upper()}, f"left: foes left and middle, ally middle ({names})")
shot("02_targets_left.png")
click(b._target_buttons[0].rect.center)
answer(b)
check(b._slot_turn == 1, "then the middle one, with its own question")
open_fight(b, "THUNDERBOLT")
names = [x.text for x in b._target_buttons[:-1]]
check(len([n for n in names if n in {m.display_name.upper() for m in b.o_slots}]) == 3, f"middle: all three foes ({names})")
click(b._target_buttons[0].rect.center)
answer(b)
check(b._slot_turn == 2 and any(t[0] == "SHIFT" for t in b._noble_buttons()), "the right one: SHIFT on offer")
b._focus(b.p_slots[1], None)
mid_shift = any(t[0] == "SHIFT" for t in (b._noble_buttons() if b._slot_turn != 1 else []))
b._focus(b.p_slots[2], None)
open_fight(b, "GIGA-DRAIN")
names = [x.text for x in b._target_buttons[:-1]]
check(b.o_slots[0].display_name.upper() not in names, f"right: not the foes' left ({names})")
click(b._target_buttons[0].rect.center)
answer(b)
check(b.phase == "D_RESOLVE", f"three answers in: the turn plays ({b.phase})")
run(b)
check(b.phase == "MENU", "...and the next turn's choices come round")
shot("03_after_turn.png")

print("3) spread moves hit only those in reach")
from src.pokemon import moves as movelib
d = movelib.info(g, "SURF")
b.o_slots[:] = [p if p is not None and p.current_hp > 0 else p for p in b.o_slots]
for p in b.o_slots + b.p_slots:
    if p is not None:
        p.current_hp = p.get_max_hp()
hit = b.move_targets(b.p_slots[0], d)
check(b.o_slots[2] not in hit and b.o_slots[0] in hit and b.o_slots[1] in hit and b.p_slots[1] in hit and b.p_slots[2] not in hit,
      f"Surf from the left: the foes' left and middle and your middle one ({[m.display_name for m in hit]})")
hit = b.move_targets(b.p_slots[1], movelib.info(g, "EARTHQUAKE"))
check(len(hit) == 5, f"Earthquake from the middle: everyone else ({len(hit)})")

print("4) SHIFT: the right one moves to the middle")
b._slot_turn = 0
k0 = b._next_input_slot(-1)
b._prompt_slot(k0)
open_fight(b, "PROTECT")
answer(b)
open_fight(b, "QUICK-ATTACK")
click(b._target_buttons[0].rect.center) if b.phase == "TARGET_SELECT" else None
answer(b)
right = b.p_slots[2]
b.setup_action_menu()
btn = next((x for x in b.action_menu.buttons if getattr(x, "text", "") == "SHIFT"), None)
check(btn is not None, "a SHIFT button for the right one")
if btn is not None:
    click(btn.rect.center)
run(b)
check(b.p_slots[1] is right, f"it moved to the middle ({[m.display_name if m else None for m in b.p_slots]})")
check(any("moved to the center" in l for l in lines()), "\"... moved to the center!\"")

print("5) the end of the turn for all three: the right one's poison")
far = b.p_slots[2]
if far is not None:
    far.status = "poison"
    hp0 = far.current_hp
    b._turn_end_done = False
    out = b._end_of_turn()
    check(far.current_hp < hp0 or any(far.display_name.upper() in l and "poison" in l.lower() for l in out),
          f"the third Pokemon is hurt by poison too ({hp0} -> {far.current_hp})")
    far.status = None

print("6) the centre rule: one each, out of reach - both to the middle")
for k in (0, 1):
    b.o_slots[k].current_hp = 0
b.o_slots[2].current_hp = b.o_slots[2].get_max_hp()
for p in [q for q in story.player_team if q is not None and q is not b.p_slots[0]]:
    p.current_hp = 0
b.p_slots[0].current_hp = b.p_slots[0].get_max_hp()
for x in b.opponent_team:
    if x is not None and x is not b.o_slots[2]:
        x.current_hp = 0
check(not b.reaches(b.p_slots[0], b.o_slots[2]), "your left one and their right one can't reach each other")
b._begin_input()
check(b.p_slots[1] is not None and b.o_slots[1] is not None and b.reaches(b.p_slots[1], b.o_slots[1]),
      "both moved to the center")
shot("04_centre.png")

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
check(g.current_state is not b or getattr(b, "phase", "") in ("OUTRO", "END", "VICTORY"), "the battle ends in a win")

print(f"##### {fails} failures")
