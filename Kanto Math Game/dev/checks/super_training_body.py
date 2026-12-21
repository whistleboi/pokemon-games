# Super Training (12-13, Jordan's canon-gap cards): X / Y's regimens as timed math, training bags, base points under
# 252 / 510 (src/pokemon/super_training.py, src/states/super_training.py), from the MENU in every region.
#   bash dev/checks/run.sh super_training
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os
import random
from src.pokemon import super_training as st, pokerus
from src.states.super_training import SuperTrainingState
_tick = pygame.time.get_ticks
from src.states.systems import home_menu

SHOTS = os.path.join(S, "super_training")
os.makedirs(SHOTS, exist_ok=True)
story.story_flags.pop("st_cleared", None); story.story_flags.pop("st_bags", None)

print("1) regimens: 4 / 8 / 12 base points, levels open in turn")
p = mk(25); p.evs = {}
check(st.open_levels(story, "SPEED") == [1], "only level 1 at first")
ok, got, _ = st.finish(story, p, "SPEED", 1, 1, random.Random(1))
check(not ok and got == 0 and st.open_levels(story, "SPEED") == [1], "one right of three: not cleared")
ok, got, _ = st.finish(story, p, "SPEED", 1, 2, random.Random(1))
check(ok and got == 4 and p.evs["SPEED"] == 4 and st.open_levels(story, "SPEED") == [1, 2], "two right: +4, level 2 opens")
ok, got, _ = st.finish(story, p, "SPEED", 2, 3, random.Random(1))
check(ok and got == 8 and st.open_levels(story, "SPEED") == [1, 2, 3], "level 2: +8, level 3 opens")
ok, got, _ = st.finish(story, p, "SPEED", 3, 4, random.Random(1))
check(ok and got == 12 and p.evs["SPEED"] == 24, "level 3: +12")
check(st.open_levels(story, "ATTACK") == [1], "each stat opens on its own")
q = mk(25); q.evs = {}; pokerus.infect(q, days=2)
st.finish(story, q, "ATTACK", 1, 3, random.Random(1))
check(q.evs["ATTACK"] == 8, "Pokerus doubles it")

print("2) the games' limits: 252 a stat, 510 in all")
r = mk(25); r.evs = {"SPEED": 250}
check(st.add(r, "SPEED", 12) == 2 and r.evs["SPEED"] == 252, "up to 252")
check(st.full(r, "SPEED") and not st.full(r, "ATTACK"), "full in Speed only")
r.evs = {"SPEED": 252, "ATTACK": 252, "HP": 4}
check(st.add(r, "DEFENSE", 12) == 2 and sum(r.evs.values()) == 510 and st.full(r), "up to 510 in all")
r.evs = {}; before = r.stat_value("DEFENSE"); r.level = 100
st.add(r, "DEFENSE", 252, doubled=False)
check(r.stat_value("DEFENSE") > before, "the stat grows")

print("3) training bags")
story.story_flags["st_bags"] = {"SPDEF_BAG_L": 1, st.RESET_BAG: 1}
b = mk(25); b.evs = {}
ok, line = st.use_bag(story, b, "SPDEF_BAG_L")
check(ok and b.evs["SPDEF"] == 12 and "SPDEF_BAG_L" not in st.bags(story), f"Sp. Def Bag L: +12, used up ({line!r})")
check(not st.use_bag(story, b, "SPDEF_BAG_L")[0], "none left: nothing")
ok, line = st.use_bag(story, b, st.RESET_BAG)
check(ok and not any(b.evs.values()), f"Reset Bag: all cleared ({line!r})")
drops = [st.finish(story, mk(25), "HP", 3, 5, random.Random(i))[2] for i in range(60)]
check(any(drops) and all(d is None or d == st.RESET_BAG or d.rsplit("_", 1)[1] in "SML" for d in drops), "level 3 drops S / M / L bags")
check(all(d is None or d == st.RESET_BAG or d.endswith("_S") for d in
          (st.finish(story, mk(25), "HP", 1, 3, random.Random(i))[2] for i in range(60))), "level 1 only S bags")

print("4) the screen: from the MENU, played by taps like a player")
story.enter_region("UNOVA")
pl = kanto(story.current_area_key, came=story.current_area_key)
entries = dict((e[0], e[1]) for e in home_menu.entries_for(pl))
check("TRAINING" in entries, "TRAINING in the MENU (Unova)")
entries["TRAINING"]()
sc = g.current_state
check(isinstance(sc, SuperTrainingState), "it opens Super Training")
sc.start()
for _ in range(10):
    if sc.dialogue_box.visible:
        sc.dialogue_box.advance(); sc.update()
mon = story.player_team[0]; mon.evs = {}
sc.pick(mon); sc.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, "chart.png"))
check(sc.phase == "WITH" and len(sc.buttons) == 9, f"its chart, six stats, bags, other, leave ({len(sc.buttons)} buttons)")
story.story_flags["st_cleared"] = {}
sc.show_levels("ATTACK")
check([b.text for b in sc.buttons][0].startswith("LEVEL 1") and len(sc.buttons) == 2, "Attack: level 1 and BACK")
sc.begin(1)
while sc.dialogue_box.visible:
    sc.dialogue_box.advance(); sc.update()
check(sc.phase == "PLAY" and getattr(sc, "math_ui", None) is None, "the regimen: a shooting game, no problems asked (12-20)")
_now = [pygame.time.get_ticks()]
pygame.time.get_ticks = lambda: _now[0]
sc.started = sc.last_land = _now[0]
_now[0] += 400
(bx, by), br = sc.balloon()
sc.shoot((bx, by)); _now[0] += 500; sc.update()
check(sc.right == 0 and sc.marks and sc.marks[-1][2] == "Blocked!", "a ball into the balloon is blocked")
sc.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, "play.png"))
for i in range(12):
    if sc.phase != "PLAY":
        break
    _now[0] += 400; sc.update()
    sc.shoot(sc.goal_spot()); _now[0] += 500; sc.update()
for _ in range(10):
    if sc.dialogue_box.visible:
        sc.dialogue_box.advance(); sc.update()
pygame.time.get_ticks = _tick
check(mon.evs.get("ATTACK") == 4 * (2 if pokerus.doubles(mon) else 1) and sc.phase == "WITH",
      f"four goals: Attack +4, back to its chart ({mon.evs})")
check(st.open_levels(story, "ATTACK") == [1, 2], "level 2 open")
sc.leave()
check(g.current_state is not sc, "LEAVE goes back")
story.enter_region("KANTO")

print(f"##### {fails} failures")
