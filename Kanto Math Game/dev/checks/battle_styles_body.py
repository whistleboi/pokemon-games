# Battle styles and Hisui's statuses (S12, Systems 2, 12-14 - for Hisui; off everywhere by default): src/states/battle_styles.py.
# Agile / Strong on mastered moves (the picker after the move, power, accuracy, PP), Legends: Arceus's action order, and
# Frostbite / Drowsy in place of Freeze / Sleep. Played through the buttons where a player would. Screenshots: <out>/battle_styles.
#   bash dev/checks/run.sh battle_styles
import os as _os
import random as _rnd
from src.states.battle import TrainerBattleState, TrainerIntroState
from src.states import battle_styles as bs
from src.pokemon import pp as pplib
fails = 0
SHOTS = _os.path.join(S, "battle_styles")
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


def answer(b):
    b.math_ui.on_click(b.options.index(b.correct_ans))
    for _ in range(80):
        b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break


def pick_move(b, move):
    click(b.action_menu.buttons[0].rect.center)
    click(next(x for x in b.move_buttons[:-1] if x.text == move.replace("-", " ")).rect.center)


def battle(mine, foe, styles=True):
    story.player_team = [mine]
    b = TrainerBattleState(g, [foe], trainer_class="YOUNGSTER", trainer_name="Ingo", area_name=AREA,
                           options={"styles": styles} if styles is not None else None)
    g.change_state(b)
    run(b)
    return b


_rnd.seed(1214)
story.level_cap_mode = "NONE"
AREA = story.current_area_key
from src.world import seasons as _seasons
_seasons.area_weather = lambda *a, **k: None

print("1) nothing asks: moves, sleep and freeze as ever")
b = battle(mon(25, 40, ["TACKLE"]), mon(19, 10, ["GROWL"]), styles=None)
pick_move(b, "TACKLE")
check(b.phase == "BATTLE", f"a move goes straight to the question ({b.phase})")
foe = b.opponent_pokemon
foe.status, foe.sleep_turns = "sleep", 2
stopped, why = b._status_stops(foe, "Foe RATTATA")
check(stopped and "asleep" in " ".join(why), f"asleep: can't move ({why})")
check(b._inflict("freeze", foe, "Foe RATTATA") == "Foe RATTATA was frozen solid!", "frozen solid, as ever")
foe.status = None

print("2) the style picker on a mastered move: Strong")
mine = mon(25, 40, ["TACKLE", "THUNDERBOLT", "SPLASH"])
b = battle(mine, mon(19, 30, ["GROWL"]))
pick_move(b, "TACKLE")
check(b.phase == "STYLE_SELECT" and [x.text for x in b._style_buttons[1:]] == ["AGILE", "NORMAL", "STRONG"],
      f"AGILE / NORMAL / STRONG ({b.phase})")
shot("01_style_picker.png")
pp0 = pplib.left(g, mine, "TACKLE")
LOG.clear()
click(b._style_buttons[3].rect.center)
check(b.phase == "BATTLE", "then the question")
answer(b)
run(b)
check(any("Strong Style" in l for l in lines()), f"\"It's a Strong Style move!\" ({[l for l in lines() if 'Style' in l]})")
check(pplib.left(g, mine, "TACKLE") == pp0 - 2, f"two PP ({pp0} -> {pplib.left(g, mine, 'TACKLE')})")
pick_move(b, "SPLASH")
check(b.phase == "BATTLE", "Splash is never mastered: no picker")
b.math_ui.set_visibility(False)
b.return_to_menu()

print("3) power and accuracy by style (Legends: Arceus's list)")
check(bs.styled_power(40, bs.AGILE) == 30 and bs.styled_power(40, bs.STRONG) == 50, "Tackle 40: 30 / 50")
check(bs.styled_power(80, bs.AGILE) == 60 and bs.styled_power(80, bs.STRONG) == 100, "Flamethrower 80: 60 / 100")
check(bs.styled_power(120, bs.STRONG) == 150 and bs.styled_power(45, bs.AGILE) == 35, "Hyper Beam 120 -> 150; an unlisted 45 by the steps")
bs.set_style(b, mine, bs.STRONG)
d, ln = bs.apply_style(b, mine, "THUNDER", {"name": "THUNDER", "power": 110, "accuracy": 70, "category": "SPECIAL"})
check(d["power"] == 130 and d["accuracy"] == 80 and ln, f"Strong: more power, surer ({d['power']}, {d['accuracy']}%)")
bs.set_style(b, mine, bs.AGILE)
d, ln = bs.apply_style(b, mine, "THUNDER", {"name": "THUNDER", "power": 110, "accuracy": 70, "category": "SPECIAL"})
check(d["power"] == 90 and d["accuracy"] == 70, "Agile: less power, the same accuracy")
bs.set_style(b, mine, None)
mine.mastered_moves = ["TACKLE"]
b.battle_options["styles"] = {"mastered": "own"}
check(bs.mastered(b, mine, "TACKLE") and not bs.mastered(b, mine, "THUNDERBOLT"), "its own list: only those mastered")
mine.mastered_moves = None
b.battle_options["styles"] = True

print("4) the action order: a much faster foe acts twice before you")
slow = mon(79, 20, ["TACKLE"])
fast = mon(101, 60, ["GROWL"])
b = battle(slow, fast)
counts = []
for t in range(3):
    LOG.clear()
    pick_move(b, "TACKLE")
    if b.phase == "STYLE_SELECT":
        click(b._style_buttons[2].rect.center)
    answer(b)
    run(b)
    counts.append(len([l for l in lines() if l.startswith("Foe ") and " USED " in l.upper()]))
check(max(counts) >= 2 and sum(counts) > 3, f"the foe's actions each turn: {counts}")
nxt = bs.next_up(b)
check(len(nxt) == 4 and nxt.count(fast) > nxt.count(slow), f"the list of who's next shows it ({[m.display_name for m in nxt]})")
shot("02_action_order.png")
check(bs.wait(b, slow, bs.AGILE) < bs.wait(b, slow) < bs.wait(b, slow, bs.STRONG), "Agile sooner, Strong later")
b2 = battle(mon(101, 60, ["TACKLE"]), mon(79, 20, ["GROWL"]))
LOG.clear()
seen = []
for t in range(3):
    b2.opponent_team[0].current_hp = b2.opponent_team[0].get_max_hp()   # (a critical hit could end it before turn three, 12-17)
    LOG.clear()
    pick_move(b2, "TACKLE")
    if b2.phase == "STYLE_SELECT":
        click(b2._style_buttons[1].rect.center)   # (Agile)
    answer(b2)
    run(b2)
    seen.append(len([l for l in lines() if l.startswith("Foe ") and " USED " in l.upper()]))
check(0 in seen, f"you far faster (and Agile): turns where the foe doesn't act at all ({seen})")

print("5) Frostbite in place of Freeze")
mine, foe = mon(9, 40, ["SURF"]), mon(19, 30, ["GROWL"])
b = battle(mine, foe)
b._mv_last_d = {"name": "ICE-BEAM", "category": "SPECIAL"}   # (left by an Ice Beam: a hit's side effect, three turns)
line = b._inflict("freeze", foe, "Foe RATTATA")
check(line == "Foe RATTATA got frostbite!" and foe.status == "freeze" and b._hs_turns[id(foe)] == 3, f"\"got frostbite!\", three turns ({line})")
stopped, why = b._status_stops(foe, "Foe RATTATA")
check(not stopped, "it still acts (no frozen solid)")
check(bs.hit_mult(b, foe, mine, {"category": "SPECIAL"}) == 0.5 and bs.hit_mult(b, foe, mine, {"category": "PHYSICAL"}) == 1,
      "its special moves do half")
b._focus(mine, foe) if hasattr(b, "_focus") else None
hp0 = b.opponent_hp
out = bs.end_of_turn(b, [foe])
check(b.opponent_hp == hp0 - max(1, b.opp_max_hp // 12) and "frostbite" in out[0], f"1/12 of its HP at the turn's end ({hp0} -> {b.opponent_hp})")
bs.end_of_turn(b, [foe])
out = bs.end_of_turn(b, [foe])
check(foe.status is None and any("wore off" in l for l in out), f"three turns, then it wears off ({out[-1:]})")
b.return_to_menu()
check(b.renderer.STATUS_TAGS["freeze"][0] == "FRB" and b.renderer.STATUS_TAGS["sleep"][0] == "DRW"
      and type(b.renderer).STATUS_TAGS["freeze"][0] != "FRB", "FRB / DRW tags in this battle only")
foe.status = "freeze"
check(bs.after_move(b, foe, "FLARE-BLITZ", "Foe RATTATA") and foe.status is None, "Flare Blitz cures the user's frostbite")

print("6) Drowsy in place of Sleep, through a real turn (Spore)")
mine, foe = mon(286, 50, ["SPORE", "TACKLE"]), mon(19, 30, ["GROWL"])
b = battle(mine, foe)
LOG.clear()
pick_move(b, "SPORE")
if b.phase == "STYLE_SELECT":
    click(b._style_buttons[2].rect.center)   # (Normal)
answer(b)
run(b)
check(foe.status == "sleep" and any("became drowsy" in l for l in lines()), f"\"became drowsy!\" ({[l for l in lines() if 'drows' in l]})")
check(b.__dict__.get("_hs_turns", {}).get(id(foe)) in (5, 4), f"a status move's five turns ({b.__dict__.get('_hs_turns', {}).get(id(foe))})")
shot("03_drowsy.png")
check(abs(bs.hit_mult(b, mine, foe, {"category": "PHYSICAL"}) - 4 / 3) < 1e-6, "it takes 4/3")
_r0 = bs.random.random
bs.random.random = lambda: 0.1
stopped, why = b._status_stops(foe, "Foe RATTATA")
bs.random.random = lambda: 0.9
stopped2, _w = b._status_stops(foe, "Foe RATTATA")
bs.random.random = _r0
check(stopped and "drowsy" in why[0] and not stopped2, f"now and then it can't act, else it does ({why})")
check(foe.status == "sleep", "no waking up by itself mid-turn: it wears off by its turns")
print(f"##### {fails} failures")
