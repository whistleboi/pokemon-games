# Hoenn G9 (12-14): Omega Ruby / Alpha Sapphire's Contest Spectaculars (src/world/spectacular.py, src/states/spectacular.py;
# move data kanto_handoff/hoenn_rom_tools/h_g9_contest_moves.py).
#   cat dev/checks/harness_head.py dev/checks/hoenn_contest_body.py > dev/checks/out/check_hoenn_contest.py
import os
import random as _r
from src.world import spectacular as sp

fails = 0
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
SHOTS = os.environ.get("CONTEST_SHOTS")


def check(c, m):
    global fails
    if not c:
        fails += 1
    print(("   ok  " if c else "   FAIL ") + m)


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


def E(name, intro, moves, **kw):
    return sp.Entry(name, name.upper(), intro, moves, **kw)


print("a) ORAS's move data and the wheel")
D = sp.data()
check(len(D["moves"]) == 621 and len(D["effects"]) == 36, f"every ORAS move (621) and its effect (36 kinds) ({len(D['moves'])}, {len(D['effects'])})")
check(sp.move_info("OUTRAGE") == ("COOL", "EASILY_STARTLED_AFTER", 6, 0) and sp.move_info("ICE-BEAM")[1:] == ("STARTLE_PREV_BADLY", 1, 4),
      f"each its own condition, hearts and effect (Outrage {sp.move_info('OUTRAGE')}, Ice Beam {sp.move_info('ICE-BEAM')})")
check(sp.combo("AGILITY", "ELECTRO-BALL") and sp.combo("THUNDER-WAVE", "HEX") and not sp.combo("TACKLE", "GROWL"),
      f"ORAS's combinations ({len(D['combos'])} leads)")
check([sp.relation(c, "COOL") for c in sp.CONDITIONS] == [1, 0, -1, -1, 0], "Cool: Beautiful and Tough beside it, Cute and Clever across")

print("b) the Introduction Round")
cond = {"COOL": 100, "BEAUTY": 40, "TOUGH": 60, "CUTE": 200, "SMART": 200}
check(sp.intro_points(cond, "COOL") == 150 and sp.intro_points(cond, "COOL", "COOL") == 170 and sp.intro_points(cond, "COOL", "CUTE") == 150,
      "the contest's condition + half of each beside it; +20 for its own Scarf only (ORAS)")
check(sp.intro_hearts(171, "SUPER") == 5 and sp.intro_hearts(10, "NORMAL") == 0 and sp.intro_hearts(700, "MASTER") == 8,
      "its hearts from the rank's table (Super 171 points: 5)")

print("c) the Talent Round")
a, b = E("a", 90, ["THUNDERBOLT"]), E("b", 50, ["GROWL"])
t = sp.Talent("COOL", [a, b], _r.Random(1))
t.play_turn({a: ("THUNDERBOLT", True), b: ("GROWL", True)})
check(a.turn_gain == 4 and t.excite == 0, f"turn 1, best intro first; a Cool move +1 excitement, a Cute one across -1 ({a.turn_gain}, excite {t.excite})")
t.play_turn({a: ("THUNDERBOLT", True), b: ("GROWL", True)})
check(a.turn_gain == 3, f"the same move twice: -1 heart and no excitement (ORAS) ({a.turn_gain})")
x = E("x", 90, ["SPARK", "THUNDERBOLT"])
t = sp.Talent("COOL", [x], _r.Random(1))
for i in range(5):
    t.play_turn({x: (["SPARK", "THUNDERBOLT"][i % 2], True)})
check(t.excite == 0 and x.hearts == 4 * 5 + sp.TALENT, f"five Cool appeals fill the meter: a Spectacular Talent, +5, meter back to 0 ({x.hearts})")
m = E("m", 90, ["SPARK", "THUNDERBOLT"], mega=True)
t = sp.Talent("COOL", [m], _r.Random(1))
for i in range(5):
    t.play_turn({m: (["SPARK", "THUNDERBOLT"][i % 2], True)})
check(m.hearts == 4 * 5 + sp.TALENT_MEGA and m.mega_done and any("Mega Evolved" in s for s in t.log),
      f"holding its Mega Stone: it Mega Evolves, +8 ({m.hearts})")
c = E("c", 90, ["AGILITY", "ELECTRO-BALL"])
t = sp.Talent("CUTE", [c], _r.Random(1))
t.play_turn({c: ("AGILITY", True)})
t.play_turn({c: ("ELECTRO-BALL", True)})
check(c.turn_gain == sp.move_info("ELECTRO-BALL")[2] + 2 + sp.COMBO_BONUS and any("combination" in s for s in t.log),
      f"Agility then Electro Ball: a combination, +3 (and +2 for going first, which also excites a Cute crowd) ({c.turn_gain}; {t.log[-2:]})")
p, q = E("p", 90, ["TACKLE"]), E("q", 50, ["ICE-BEAM"])
t = sp.Talent("TOUGH", [p, q], _r.Random(1))
t.play_turn({p: ("TACKLE", True), q: ("ICE-BEAM", True)})
check(p.turn_gain == 4 - 4, f"Ice Beam badly startles the one before it (-4) ({p.turn_gain})")
p, q = E("p", 90, ["PROTECT"]), E("q", 50, ["ICE-BEAM"])
t = sp.Talent("BEAUTY", [p, q], _r.Random(1))
t.play_turn({p: ("PROTECT", True), q: ("ICE-BEAM", True)})
check(p.turn_gain == 2 and any("kept its cool" in s for s in t.log), f"Protect: not startled once that turn ({p.turn_gain})")
d = E("d", 90, ["DRAGON-DANCE", "TACKLE"])
t = sp.Talent("TOUGH", [d], _r.Random(1))
t.play_turn({d: ("DRAGON-DANCE", True)})
t.play_turn({d: ("TACKLE", True)})
check(d.stars == 1 and d.turn_gain == 4 + 1, f"Dragon Dance pumps it up: +1 on every move after (Tackle {d.turn_gain})")
f, s_ = E("f", 10, ["QUICK-ATTACK"]), E("s", 90, ["TACKLE"])
t = sp.Talent("COOL", [f, s_], _r.Random(1))
t.play_turn({f: ("QUICK-ATTACK", True), s_: ("TACKLE", True)})
check(t.order[0] is f, f"Quick Attack: first next turn ({[e.name for e in t.order]})")
w = E("w", 90, ["THUNDERBOLT"])
t = sp.Talent("COOL", [w], _r.Random(1))
t.play_turn({w: ("THUNDERBOLT", False)})
check(w.hearts == 0 and t.excite == 0, "a wrong answer: a nervous flop, no hearts, no excitement")
check(sp.totals([E("u", 100, []), E("v", 50, [])])[0][1] == 100, "results: Introduction points + 20 a Talent heart")

print("d) a whole Normal Rank contest in a Hoenn hall")
from src.states.contest import ContestHallState as _CH
from src.states.spectacular import SpectacularState as _SS
story.current_area_key = "VERDANTURF_TOWN"
hall = _CH(g, g.current_state)
mon = mk(25)
story.player_team = [mon]
mon.moves = ["THUNDERBOLT", "SPARK", "QUICK-ATTACK", "AGILITY"]
st = _SS(g, hall, mon, "COOL", "NORMAL")
st._start_move_anim = lambda *a, **k: False
g.change_state(st)
seen, guard, drawn = [], 0, set()
while g.current_state is st and guard < 400:
    guard += 1
    st.update()
    if st.phase not in drawn:
        drawn.add(st.phase)
        st.draw()
    if st.phase == "CHOOSE" and not st.dialogue_box.visible:
        if st.turn == 3:
            shot("contest_talent")
        st.choose_move(st.turn % len(st.moves))
        seen.append("MATH")
        st.on_answer(st.options.index(st.answer))
    else:
        cb = st.dialogue_box.callback
        st.dialogue_box.callback = None
        if cb is None:
            break
        cb()
me = next(e for e in st.entries.values() if e.is_player)
check(hall.region == "HOENN" and st.talent.turn == 5 and seen.count("MATH") == 5 and me.hearts > 0,
      f"five Talent turns, each a move and a sum ({st.talent.turn} turns, {me.hearts} hearts, phases {sorted(drawn)})")
check(set(m for m, _ in st.moves) == {"THUNDERBOLT", "SPARK", "QUICK-ATTACK", "AGILITY"}, "it appeals with the moves it knows")
check(all(len(e.moves) >= 1 and all(m in D["moves"] for m in e.moves) for e in st.entries.values() if not e.is_player),
      "the rivals' moves are ORAS moves from their own learnsets")

print(f"\n##### {fails} failures")
