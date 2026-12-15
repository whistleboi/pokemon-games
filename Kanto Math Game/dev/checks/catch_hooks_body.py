# S11 catch hooks (12-14, Systems 2): src/pokemon/catching.py - Hisui's Feather / Wing / Jet and Heavy / Leaden /
# Gigaton balls (Bulbapedia's Legends: Arceus pages), a region's own per-ball rule (BALL_HOOKS), a sneak bonus a caller
# passes, and a region's catch-level cap (Sword / Shield's badge levels): over it no ball is thrown, with a line.
# All off unless asked: every ball and throw elsewhere as it was.
#   bash dev/checks/run.sh catch_hooks
import random as _rnd
from src.pokemon import catching as C
from src.states.battle import WildBattleState, TrainerIntroState
from src.states.battle_wild_double import WildDoubleBattleState
fails = 0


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


LOG = []


def run(b, frames=3000, stop=("MENU",)):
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


def mon(pid, level):
    p = mk(pid)
    p.level = level
    p.moves = ["GROWL"]
    p.current_hp = p.get_max_hp()
    return p


_rnd.seed(1214)
story.level_cap_mode = "NONE"
AREA = story.current_area_key
REGION = story.get_current_region()
pidgey = mon(16, 10)

print("1) nothing asks: the old balls and throws as they were")
old = {b: C.ball_bonus(b, g, pidgey) for b in ("POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "HEAVY_BALL", "NET_BALL")}
check(old == {"POKE_BALLS": 1.0, "GREAT_BALL": 1.5, "ULTRA_BALL": 2.0, "HEAVY_BALL": max(1, C.catch_rate(g, pidgey) - 20) / C.catch_rate(g, pidgey),
              "NET_BALL": 1.0}, f"Poke / Great / Ultra / Heavy / Net unchanged {old}")
check(C.catch_cap(g) is None and C.blocked(g, mon(16, 100)) is None, "no region cap: a Lv 100 can be caught")
c0 = C.chance(g, pidgey, "POKE_BALLS", hp=1)
check(abs(C.chance(g, pidgey, "POKE_BALLS", hp=1, sneak=None) - c0) < 1e-12, f"no sneak: the same odds ({c0:.3f})")

print("2) Hisui's flying balls (Bulbapedia: Feather 1 / 1.25, Wing 1.25 / 2, Jet 2 / 2.75)")
for b, plain, boost in (("FEATHER_BALL", 1.0, 1.25), ("WING_BALL", 1.25, 2.0), ("JET_BALL", 2.0, 2.75)):
    got = (C.ball_bonus(b, g, pidgey), C.ball_bonus(b, g, pidgey, flying=True))
    check(got == (plain, boost), f"{C.label(b)}: {got[0]} on the ground, {got[1]} on a flying encounter")
check(C.in_range("JET_BALL", 10) and not C.in_range("POKE_BALLS", 10) and C.in_range("POKE_BALLS", 5),
      "Jet Ball reaches 10 tiles, a Poke Ball 5")

print("3) Hisui's heavy balls (Bulbapedia: Heavy 1 / 1.25, Leaden 1.75 / 2, Gigaton 2.5 / 2.75; in battle: unseen)")
for b, plain, boost in (("HISUI_HEAVY_BALL", 1.0, 1.25), ("LEADEN_BALL", 1.75, 2.0), ("GIGATON_BALL", 2.5, 2.75)):
    got = (C.ball_bonus(b, g, pidgey, noticed=True), C.ball_bonus(b, g, pidgey))
    check(got == (plain, boost), f"{C.label(b)}: {got[0]} once it's seen you, {got[1]} unseen")
check(not C.in_range("GIGATON_BALL", 4) and C.in_range("GIGATON_BALL", 3), "the heavy balls fall short (3 tiles)")
check(all(b in C.BALL_TEXT and b in C.BALLS for b in C.HISUI_BALLS), "each has a label and its Bag text")

print("4) a region's own ball rule (BALL_HOOKS), by weight")
C.BALL_HOOKS["TEST_BALL"] = lambda game, t, ctx: 3.0 if ctx["kg"] >= 200 else (None if ctx["flying"] else 0.5)
snorlax = mon(143, 30)
check(C.ball_bonus("TEST_BALL", g, snorlax) == 3.0 and C.ball_bonus("TEST_BALL", g, pidgey) == 0.5,
      f"x3 on Snorlax ({C.weight(g, snorlax)} kg), x0.5 on Pidgey ({C.weight(g, pidgey)} kg)")
check(C.ball_bonus("TEST_BALL", g, pidgey, flying=True) == 1.0, "None: the ball's usual bonus")
del C.BALL_HOOKS["TEST_BALL"]

print("5) the sneak bonus (from behind x1.75, unseen x1.5, or a caller's number)")
low = mon(16, 30)
base = C.chance(g, low, "POKE_BALLS")
back = C.chance(g, low, "POKE_BALLS", sneak="behind")
check(back > base and C.sneak_mult("behind") == 1.75 and C.sneak_mult("unseen") == 1.5 and C.sneak_mult(2) == 2.0,
      f"from behind: {base:.3f} -> {back:.3f}")
_rnd.seed(5)
a = sum(C.throw(g, low, "POKE_BALLS")[0] for _ in range(600))
_rnd.seed(5)
b2 = sum(C.throw(g, low, "POKE_BALLS", sneak="behind")[0] for _ in range(600))
check(b2 > a, f"more catches from behind over 600 throws ({a} -> {b2})")
w = WildBattleState(g, mon(16, 10), AREA)
w.battle_options = {"flying": True, "sneak": "behind"}
check(C.battle_hooks(w) == {"flying": True, "sneak": "behind"} and C.battle_hooks(WildBattleState(g, mon(16, 10), AREA)) == {},
      "a battle's options \"flying\" / \"sneak\" reach its throws; none by default")

print("6) a region's catch-level cap (Sword / Shield: no badges Lv 20, ... 7 badges Lv 55, 8: any)")
saved = list(story.badges.get(REGION, []))
C.set_cap(REGION, C.GALAR_BADGE_CAPS)
story.badges[REGION] = []
check(C.catch_cap(g) == 20 and C.blocked(g, mon(16, 20)) is None and C.blocked(g, mon(16, 21)) == C.CAP_LINE,
      "no badges: Lv 20 can be caught, Lv 21 can't")
story.badges[REGION] = ["b%d" % i for i in range(3)]
check(C.catch_cap(g) == 35, f"3 badges: Lv 35 ({C.catch_cap(g)})")
story.badges[REGION] = ["b%d" % i for i in range(8)]
check(C.catch_cap(g) is None, "8 badges: any level")
story.badges[REGION] = []
big = mon(16, 40)
check(C.throw(g, big, "MASTER_BALL") == (False, 0, False) and C.window_throw(g, big, "POKE_BALLS", guaranteed=True)[0] is False
      and C.chance(g, big, "MASTER_BALL") == 0.0, "over the cap even a Master Ball fails")

print("7) in battle over the cap: the line, and the ball stays in the Bag")
story.player_team = [mon(9, 60)]
story.inventory["GREAT_BALL"] = 3
story.selected_ball = "GREAT_BALL"
w = WildBattleState(g, mon(16, 40), AREA)
g.change_state(w)
run(w)
LOG.clear()
w.throw_from_bag()
run(w)
check(any("too strong" in l for l in lines()) and story.inventory.get("GREAT_BALL") == 3 and w.phase == "MENU",
      f"a ball from the Bag: the line, none used, back to the menu ({story.inventory.get('GREAT_BALL')}, {lines()[-2:]})")
LOG.clear()
w.opponent_hp = 0
w.catch_yes()
run(w, stop=("MENU", "END"))
check(any("too strong" in l for l in lines()) and story.inventory.get("GREAT_BALL") == 3,
      f"at the catch window: the line, none used ({lines()[-2:]})")
wd = WildDoubleBattleState(g, [mon(16, 40), mon(19, 5)], AREA)
g.change_state(wd)
run(wd)
LOG.clear()
wd.throw_from_bag(target=wd.battlers("opponent")[0])
run(wd)
check(any("too strong" in l for l in lines()) and story.inventory.get("GREAT_BALL") == 3,
      f"a wild double: the same ({lines()[-2:]})")
C.set_cap(REGION, None)
story.badges[REGION] = saved
check(C.catch_cap(g) is None, "set_cap(region, None) takes it away")
print(f"##### {fails} failures")
