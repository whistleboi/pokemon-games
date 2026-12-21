# Math OFF (Jordan 12-17: "a math setting of 'off' where all math checks are removed globally"): story.math_difficulty "OFF"
# (src/core/math_off.py). Turned on, then battle, catching, minigames and care screens with no question shown; back on, they ask again.
#   bash dev/checks/run.sh math_off
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os
import types
from src.core import math_off
from src.ui.widgets import MathBattleUI

SHOTS = os.path.join(S, "math_off")
os.makedirs(SHOTS, exist_ok=True)
story.level_cap_mode = "NONE"


def shot(name):
    pygame.image.save(g.screen, os.path.join(SHOTS, name))


def stats():
    s = story.math_stats
    return (s.get("right", 0), s.get("wrong", 0)) if isinstance(s, dict) else None


print("1) the setting: OFF in both menus, saved per save file, old saves keep theirs")
from src.states.menus import DifficultySelectionState
from src.states.systems.options import OptionsState
story.math_difficulty = "AUTO"
d = DifficultySelectionState(g, lambda: None, lambda: None)
keys = [e["key"] for e in d.entries]
check(keys[0] == "AUTO" and keys[-1] == "OFF", f"the level cards: AUTO first, OFF last ({keys})")
d.select(len(d.entries) - 1)
check(d.preview is None, "OFF picked: no example question")
d.draw(); shot("difficulty_off.png")
d.confirm()
check(story.math_difficulty == "OFF" and math_off.on(g), "CONFIRM: math is OFF")
o = OptionsState(g, g.current_state, lambda: None)
check([e["key"] for e in o.levels][-1] == "OFF", "Options > MATH lists OFF too")
o.tab = o.tabs.index("MATH"); o._new_preview()
check(o.preview is None, "no example while OFF")
o.draw(); shot("options_off.png")
o._pick_level(1)
check(story.math_difficulty != "OFF" and o.preview, f"another level: questions again ({o.preview!r})")
o._pick_level(len(o.levels) - 1)
check(story.math_difficulty == "OFF", "and back to OFF")
check(g.math.describe("OFF") == "OFF" and g.math.resolve_level("OFF", "GLOBAL", 3) == g.math.resolve_level("AUTO", "GLOBAL", 3),
      "the level behind OFF is AUTO's (for what still uses it)")
check(story.get_math_level() == g.math.resolve_level("AUTO", "GLOBAL", story.get_total_badges()), "get_math_level still answers")
check(str(math_off.TEXT).startswith("Off: no math questions"), f"the menu's words: {math_off.TEXT!r}")
before = stats()
story.note_answer("1 + 1 = ?", True, True)
check(stats() == before, "Math Stats and streaks don't count while OFF")

print("2) battle: a move goes at once, no question, as a plain right answer")
story.current_area_key = "HOENN_ROUTE_101"
lead = mk(258); lead.level = 30; lead.current_hp = lead.get_max_hp()
story.player_team = [lead]
foe = mk(263); foe.level = 3; foe.current_hp = foe.get_max_hp()
b = WildBattleState(g, foe, "HOENN_ROUTE_101")
g.change_state(b)
drive(b)
check(b.phase == "MENU", f"the battle waits at its menu ({b.phase})")
turn, hp0 = b.turn_count, b.opponent_hp
from src.pokemon import moves as _mv
hit = next((m for m in b.player_pokemon.moves if (_mv.info(g, m).get("power") or 0) > 0), b.player_pokemon.moves[0])
b.open_move_menu()
b.choose_move(hit)
check(not b.math_ui.visible and b.phase == "ANSWER_FEEDBACK", f"no question shown ({b.phase}, panel visible {b.math_ui.visible})")
check(getattr(b, "_answer_mode", "x") is None and b._answer_correct, "a plain right answer: no weak hit, no quick bonus")
b.update()
check(b.turn_count == turn + 1, "the turn plays")
for _ in range(25):
    b.update()
b.draw(); shot("battle_off.png")
seen = drive(b, 1500)
shown_q = bool(b.math_ui and b.math_ui.visible)
for _ in range(4):   # (a move can miss: the next turn, as a player would)
    if b.opponent_hp < hp0 or g.current_state is not b or b.phase != "MENU":
        break
    b.open_move_menu(); b.choose_move(hit)
    shown_q |= bool(b.math_ui and b.math_ui.visible)
    drive(b, 1500)
check(not shown_q, "never a question on screen")
check(b.opponent_hp < hp0 or g.current_state is not b, f"the move landed ({hit}: {hp0} -> {b.opponent_hp})")

print("3) catching: the ball goes at once, with the usual odds")
from src.states.battle_safari import SafariState as BattleSafariState
safari = {"balls": 5}
sv = BattleSafariState(g, g.current_state, mk(84), safari, lambda r, m: None)
sv.mode = "MENU"
sv.pick(0)
check(sv.mode == "THROW" and safari["balls"] == 4, f"Safari: BALL throws at once ({sv.mode})")
p = kanto("ROUTE_1")
p.catch_selection_active, p.selected_catch_idx = False, -1
p.p_data = [mk(16), mk(19), None]
p.problem_str, p.correct_ans, p.options = p.generate_math_set(num_options=3)
balls = catching.total_balls(story)
p.throw_math_off(0)
check(catching.total_balls(story) == balls - 1 and p.ball_active, "a route: tap a Pokemon and the ball goes")
stub = types.SimpleNamespace(game=g, mode="MAP", contest=None, safari=None, area_data={}, total_caught=0, current_streak=0,
                             encounter=types.SimpleNamespace(payload=mk(16)))
stub.generate_math_set = lambda *a, **k: g.math.generate(story.get_math_level(), num_options=3)
stub._answer = lambda *a, **k: _dg.DungeonState._answer(stub, *a, **k)
stub._throw_hooks = lambda: {}
_dg.DungeonState._start_math(stub)
check(stub.mode == "THROW" and stub.throw_result in ("caught", "broke"), f"a walked map: thrown at once ({stub.mode}, {getattr(stub, 'throw_result', None)})")

print("3b) QUICK CATCH (Jordan 12-17): a sneak throw, no battle - the ball's own odds on an unhurt Pokemon, a quarter of the Exp.")
from src.world import lets_go
from src.pokemon import growth, affection
from src.pokemon.items import xp_held_mult
from src.pokemon.evolution import base_id
from src.world import meals as _meals
qm = kanto("KANTO_ROUTE_1")
ww, _ = beside(qm, "wild")
qm._meet_wild(ww)
qm.draw(); shot("quick_catch.png")
check(qm.mode == "CHOICE" and qm.choice == 0, "a wild one met: the choice, QUICK CATCH picked first")
qp, lead = ww.payload, qm.lead()
seen_odds = []
_wt = catching.window_throw
catching.window_throw = lambda game, mon, ball, **k: (seen_odds.append((k.get("hp"), k.get("max_hp"))), (True,) + tuple(_wt(game, mon, ball, **k))[1:])[1]
try:
    balls = catching.total_balls(story)
    qm._pick(0)
finally:
    catching.window_throw = _wt
check(qm.mode == "THROW" and catching.total_balls(story) == balls - 1 and seen_odds and seen_odds[0][0] == seen_odds[0][1] == qp.get_max_hp(),
      f"QUICK CATCH: a ball at once, no question, at full HP odds ({seen_odds})")
base = g.assets.movesets.get(str(base_id(qp)), {}).get("base_xp") or 100
want = max(1, int(growth.battle_xp(base, qp.level, lead.level) * affection.xp_mult(lead) * xp_held_mult(lead) * lets_go.EXP * _meals.exp_mult(g, qp)))
xp0 = lead.xp if hasattr(lead, "xp") else None
qm.throw_result = "caught"
qm._resolve_throw()
said = " ".join(qm.dialogue_box.text_lines)
check(f"gained {want} XP" in said, f"caught: {want} XP, a quarter of a battle's (lets_go.EXP {lets_go.EXP}): '{said[-90:]}'")
for _ in range(90):
    qm.dialogue_box.update()
qm.draw(); shot("quick_catch_caught.png")

print("4) minigames and care screens")
got = []
ui = MathBattleUI(g, *g.math.generate(1, 4)[::2], got.append)
ui.draw(g.screen); ui.draw(g.screen)
check(len(got) == 1 and ui.options[got[0]] == g.math.answer_to(ui.problem_str), "the answer panel answers itself, once, rightly")
from src.minigames.beach import PikachuBeach
bch = PikachuBeach(g, lambda *a: None); bch.start(); bch._play()
bch._ask()
check(bch.question[3] is True and bch._draw_question(g.screen) is None, "Pikachu's Beach (the shared question panel): right, not shown")
from src.minigames.sevii import PokemonJump
pj = PokemonJump(g, lambda *a: None); pj.start(); pj._play(); pj.ask()
check(pj.question[3] is True, "Pokemon Jump: right, not shown")
from src.minigames.target_practice import TargetPractice
tp = TargetPractice(g, lambda *a: None); tp.start(); tp._play()
g.screen.fill((0, 0, 0)); tp.render(g.screen); shot("target_off.png")
gold = [t for t in tp.targets if str(t[1]) == str(tp.question[1])][0][0]
check(g.screen.get_at((gold.centerx, gold.top + 4))[:3] == (240, 190, 40), "Target Practice: the one to hit has a gold ring (no numbers)")
from src.states.berry_crush import BerryCrushState
bc = BerryCrushState(g, g.current_state, "ORAN_BERRY", None)
bc._next_sum(); bc._press()
check(len(bc.presses) == 1 and len(bc._answer_rects()) == 1, "Berry Crush: one PRESS button, a press drives it down")
from src.minigames.kanto import SurgeCans
sc = SurgeCans(g, lambda *a: None); sc.start(); sc._play()
for _ in range(200):
    sc.step()
check(sc.phase == "WON", f"Surge's cans: no sums, the way opens ({sc.phase}, {sc.score})")
from src.states.gym_puzzles import GymPuzzleState
gp = GymPuzzleState(g, "SEVII", "braille", lambda ok: None)
check(gp.finished and gp.solved and not gp.prompt, "a story puzzle: solved, no question")
from src.world import hearthome_gym as hg
shown = []
st = types.SimpleNamespace(game=g, show_message=lambda lines, callback=None: (shown.extend(lines), callback and callback()))
hg.event(st, {"room": 1}, [], shown.extend)
check(story.story_flags.get("hearthome_gym_door_1") == hg.LAST["right"], f"Hearthome's doors: the right one glows and opens ({shown[:2]})")
from src.states.slide_puzzle import SlidePuzzleState
sp = SlidePuzzleState(g, lambda ok: None)
check(sp.values == list(range(1, len(sp.values) + 1)), "the slide puzzle: plain 1, 2, 3...")
from src.states.super_training import SuperTrainingState
tr = SuperTrainingState(g, g.current_state); tr.start()
tr.mon, tr.stat = story.player_team[0], "SPEED"; story.player_team[0].evs = {}
tr.begin(1)
for _ in range(10):
    if tr.dialogue_box.visible:
        tr.dialogue_box.advance()
    tr.update(); g.ui_manager.draw(g.screen)
check(tr.phase == "PLAY" and getattr(tr, "math_ui", None) is None, f"Super Training: no problems at all, a shooting game (12-20: {tr.phase})")

print("5) co-op: each player follows their own setting")
check(math_off.coop_setting("OFF", "AUTO") == "OFF", "a guest with OFF, a host with math: the guest stays OFF")
check(math_off.coop_setting("3", "OFF") == "3", "a host with OFF, a guest with math: the guest still asked")
check(math_off.coop_setting("AUTO", "5") == "5", "both on: asked at the host's level, as before")

print("6) back on: questions again")
story.math_difficulty = "AUTO"
check(not math_off.on(g), "math is on")
b2 = WildBattleState(g, mk(263), "HOENN_ROUTE_101")
story.player_team[0].current_hp = story.player_team[0].get_max_hp()
g.change_state(b2); drive(b2)
b2.open_move_menu(); b2.choose_move(b2.player_pokemon.moves[0])
check(b2.math_ui.visible and b2.phase == "BATTLE", "a battle asks again")
got = []
ui = MathBattleUI(g, *g.math.generate(1, 4)[::2], got.append)
ui.draw(g.screen)
check(not got, "the answer panel waits for you")
bch._ask()
check(bch.question[3] is None and bch._draw_question(g.screen) is not None, "Pikachu's Beach asks")
before = stats()
story.note_answer("1 + 1 = ?", True, True)
check(stats() != before, "Math Stats count again")

print(f"##### {fails} failures")
