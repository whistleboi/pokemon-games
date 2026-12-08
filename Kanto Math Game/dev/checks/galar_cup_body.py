# Galar's Champion tournaments (12-07, the region checklist's Gym Leader / League rematches: src/world/galar_cup.py,
# Shield's own teams in assets/galar_cup.json from dev/builders/galar_cup.py): the roster by version, the teams by starter
# and by the Star Tournament, the desk, the bracket, a round fought turn by turn, the next rounds, the prize, a lost run.
# Lean: a fresh Galar game with the post-game flags, no save.
#   bash dev/checks/run.sh galar_cup
import json, os
import pygame
from src.world import galar_cup as cup

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("GALAR")
story.current_area_key = "WYNDON"
F = story.story_flags
F["starter_galar"] = 810   # (Grookey: Leon's Cinderace, Hop's Inteleon)

print("1) Shield's teams")
names = dict(cup.roster(g))
special = sorted(n for n, s in names.items() if s)
check(len(names) == 26 and special == sorted(["Leon", "Hop", "Bede", "Milo", "Nessa", "Kabu", "Allister", "Melony", "Piers",
                                              "Raihan", "Marnie"]), f"Shield: 11 special Trainers (no Bea, no Gordie) + 15 Challengers ({special})")
leon = cup.entry(g, "Leon")
check([p["id"] for p in leon["team"]] == [681, 887, 537, 815, 6] and max(p["level"] for p in leon["team"]) == 70,
      "Leon after a Grookey start: Cinderace, Lv 68-70 (Shield's TRID_CHAMPION_TN01)")
hop = cup.entry(g, "Hop")
check(hop["team"][-1]["id"] == 888 and 818 in [p["id"] for p in hop["team"]], "Hop on Shield: Zacian and Inteleon")
mel = cup.entry(g, "Melony")
check(2035 in [p["id"] for p in mel["team"]], "Melony's Darmanitan is the Galarian one")
moves = json.load(open(os.path.join(g.assets.assets_dir, "moves.json"), encoding="utf-8"))
allm = {m for t in cup.data(g)["trainers"] for p in t["team"] for m in p["moves"]}
check(allm and all(m in moves for m in allm), f"every move is one of ours ({len(allm)})")
F["gl_gst_won"] = True
check(max(p["level"] for p in cup.entry(g, "Leon")["team"]) == 80 and max(p["level"] for p in cup.entry(g, "Yue")["team"]) == 70,
      "after the Star Tournament: the *_TN_2 teams (Leon 80, Yue 70)")
F.pop("gl_gst_won")
F["galar_version"] = "SWORD"
sw = dict(cup.roster(g))
check("Bea" in sw and "Allister" not in sw and cup.entry(g, "Hop")["team"][-1]["id"] == 889,
      "Sword: Bea instead of Allister, Hop's Zamazenta")
F.pop("galar_version")

print("2) the desk")
said = []
_St = type("S", (), {"game": g})
cup.event(_St(), {"desk": True}, [], lambda lines: said.extend(lines))
check(said and "come back" in said[0].lower(), "before the post-game story's end: not yet")
tm = json.load(open(os.path.join(g.assets.assets_dir, "town_maps.json"), encoding="utf-8"))
desk = [c for p in tm["WYNDON"]["rooms"]["stadium"]["people"] if isinstance(p, list) for c in p
        if isinstance(c, dict) and (c.get("event") or {}).get("world") == "galar_cup"]
check(len(desk) == 1 and desk[0]["condition"] == ["beat_galar_champion"], "Wyndon Stadium's receptionist runs it")

print("3) the bracket")
F.update({"beat_galar_champion": True, cup.OPEN: True})
bad = []
for _ in range(60):
    opp = cup.draw(g)
    if len(opp) != 3 or len(set(opp)) != 3 or not all(o in names for o in opp):
        bad.append(opp)
check(not bad, f"60 draws: three different entrants each {bad[:2]}")
finals = [cup.draw(g)[2] for _ in range(60)]
check(sum(1 for n in finals if names[n]) >= 50, f"the final is nearly always a special Trainer (the stronger side wins: {sum(1 for n in finals if names[n])}/60)")
info = cup.battle_info(g, {"round": 1, "opponents": ["Leon", "Piers", "Yue"]})
check(info["battle_options"] == {"power_spot": True, "foe_dynamax": True} and info["is_boss_battle"], "Leon: a Power Spot, he Gigantamaxes")
info = cup.battle_info(g, {"round": 2, "opponents": ["Leon", "Piers", "Yue"]})
check("foe_dynamax" not in info["battle_options"], "Piers doesn't")


def _click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        left = g.ui_manager.unconsumed([pygame.event.Event(kind, button=1, pos=pos)])
        if left:
            g.current_state.handle_events(left)


def _to_battle(n=900):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ in ("TrainerBattleState", "DoubleBattleState"):
            return st
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            box.advance()
        st.update()
    return None


def _play(b):
    """Fight it out: the first move, the right answer, turn after turn; the turns taken."""
    turns = 0
    for _ in range(80):
        if g.current_state is not b or getattr(b, "player_won", False):
            break
        for _f in range(400):
            if b.phase == "MENU" and not b.dialogue_box.visible:
                break
            if b.dialogue_box.visible and not b.dialogue_box.is_finished:
                b.dialogue_box.advance()
            b.update()
            if g.current_state is not b:
                break
        if g.current_state is not b or b.phase != "MENU":
            continue
        _click(b.action_menu.buttons[0].rect.center)
        _click(b.move_buttons[0].rect.center)
        b.math_ui.on_click(b.options.index(b.correct_ans))
        turns += 1
    return turns


def _finish(b):
    for _f in range(3000):   # (the win's lines, then on)
        if g.current_state is not b:
            break
        if b.dialogue_box.visible and not b.dialogue_box.is_finished:
            b.dialogue_box.advance()
        b.update()


print("4) a tournament: Nessa and Leon fought turn by turn")
mew = mk(150); mew.level = 100; mew.moves = ["PSYSTRIKE"]; mew.current_hp = mew.get_max_hp()
story.player_team = [mew]
money0 = story.money
run = {"round": 1, "opponents": ["Nessa", "Yue", "Leon"]}   # (a known bracket, no Dark types for Psystrike: Nessa, Yue, Leon)
F["gl_cup_run"] = run
cup.start_battle(g, run)
b = _to_battle()
run = F.get("gl_cup_run")
check(b is not None and run and b.trainer_name == run["opponents"][0], f"round one: {run and run['opponents'][0]} ({type(b).__name__})")
want = cup.entry(g, run["opponents"][0])["team"]
check([p.level for p in b.opponent_team] == [p["level"] for p in want], "  at Shield's own levels")
turns = _play(b)
_finish(b)
check(getattr(b, "player_won", False) and turns >= len(want), f"won in {turns} turns, one Pokemon at a time")
b2 = _to_battle()
run = F.get("gl_cup_run") or {}
check(b2 is not None and run.get("round") == 2 and b2.trainer_name == run["opponents"][1], f"round two: {run.get('opponents', [None, None])[1]}")
check(mew.current_hp == mew.get_max_hp(), "  healed before it")
b2.player_won = True; b2.exit_battle()
b3 = _to_battle()
check(b3 is not None and (F.get("gl_cup_run") or {}).get("round") == 3, "the final")
inv0 = dict(story.inventory)
check(b3.trainer_name == "Leon" and b3.trainer_class == "PKMN_TRAINER", "the final: Leon")
t3 = _play(b3)
check(getattr(b3, "player_won", False) and t3 >= 5, f"  beaten turn by turn ({t3} turns)")
check(b3._gimmicks().get("dmax_used", {}).get("opponent"), "  his last Pokemon Gigantamaxed")
_finish(b3)
for _ in range(200):
    g.current_state.update()
won = story.money - money0
check(not F.get("gl_cup_run") and F.get("gl_cup_wins") == 1, "the trophy: the run over, one win")
check(won >= 50000, f"prize money: ${won:,} (the receptionist's $50,000-100,000, plus the battles')")
check(story.inventory.get("WISHING_PIECE", 0) == inv0.get("WISHING_PIECE", 0) + 1, "the day's first win: the Ball Guy's Wishing Piece")

print("5) a lost run")
cup.begin(g)
b = _to_battle()
b.player_won = False
b.exit_battle(lost=True)
for _ in range(200):
    g.current_state.update()
check(not F.get("gl_cup_run") and F.get("gl_cup_wins") == 1 and mew.current_hp == mew.get_max_hp(),
      "lost: the run ends, healed, no whiting out")
cup.begin(g)
b = _to_battle(); b.player_won = True; b.exit_battle()
b = _to_battle(); b.player_won = True; b.exit_battle()
b = _to_battle(); inv0 = dict(story.inventory); b.player_won = True; b.exit_battle()
got = {k: v - inv0.get(k, 0) for k, v in story.inventory.items() if v != inv0.get(k, 0)}
bg = {i for i, _n, _w in cup.BALL_GUY}
check(F.get("gl_cup_wins") == 2 and "WISHING_PIECE" not in got and any(k in bg for k in got),
      f"the second win today: one of the Ball Guy's others ({got})")

print(f"\n##### {len(fails)} failures")
