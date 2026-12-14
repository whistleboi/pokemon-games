# Protosynthesis, Quark Drive and Booster Energy (12-14, Systems 2 for Paldea's Paradox Pokemon): src/states/battle_paradox.py.
# Bulbapedia's rules: the highest stat (stages counted, ties Atk > Def > SpA > SpD > Spe) x1.3, Speed x1.5; sun / Electric
# Terrain first, then a held Booster Energy (used up); the weather's boost ends with it, the item's lasts.
#   bash dev/checks/run.sh battle_paradox
import random as _rnd
from src.states.battle import TrainerBattleState, TrainerIntroState
from src.states import battle_paradox as px
from src.pokemon import items as itemlib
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


def battle(mine, foe):
    story.player_team = [mine]
    b = TrainerBattleState(g, [foe], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=AREA)
    g.change_state(b)
    LOG.clear()
    run(b)
    return b


_rnd.seed(1214)
story.level_cap_mode = "NONE"
AREA = story.current_area_key
from src.world import seasons as _seasons
_seasons.area_weather = lambda *a, **k: None

print("1) the Abilities and the item are known")
tusk, mane, iron = mon(1005, 60, ["TACKLE"]), mon(987, 60, ["TACKLE"]), mon(992, 60, ["TACKLE"])   # (Roaring Moon, Flutter Mane, Iron Hands)
b = battle(mon(19, 20, ["GROWL"]), tusk)
check(b.ab(tusk) == "PROTOSYNTHESIS" and b.ab(iron) == "QUARKDRIVE", f"Roaring Moon: Protosynthesis; Iron Hands: Quark Drive ({b.ab(tusk)}, {b.ab(iron)})")
check(itemlib.is_holdable("BOOSTER_ENERGY") if hasattr(itemlib, "is_holdable") else "BOOSTER_ENERGY" in itemlib.HELD,
      "Booster Energy can be held")
check(itemlib.consumed("BOOSTER_ENERGY"), "...and is used up")

print("2) nothing on: no boost")
check(b.vol(tusk).get("paradox") is None and px.mult(b, tusk, "ATTACK") == 1.0, "no sun, no item: nothing")

print("3) harsh sunlight: the highest stat (Roaring Moon's Attack) x1.3; it ends with the sun")
b.weather, b.weather_turns = "SUN", 5
check(abs(px.mult(b, tusk, "ATTACK") - 5325 / 4096) < 1e-9 and px.mult(b, tusk, "SPEED") == 1.0, "Attack x1.3, the rest as they were")
out = px.end_of_turn(b, [tusk])
check(any("harsh sunlight activated" in l for l in out) and any("Attack was heightened" in l for l in out), f"its lines ({out})")
b.weather = None
out = px.end_of_turn(b, [tusk])
check(any("wore off" in l for l in out) and px.mult(b, tusk, "ATTACK") == 1.0, f"the sun gone: it wears off ({out})")
b.weather = "SUN"
b.ab = (lambda f: (lambda m: None if m is not tusk else f(m)))(b.ab)   # (Cloud Nine stand-in: weather_now says none)
b.weather_now = lambda: None
check(px.mult(b, tusk, "ATTACK") == 1.0, "Cloud Nine / Air Lock on the field: no boost")
del b.weather_now, b.ab
b.weather = None
px.left_field(b, tusk)

print("4) stat stages count; ties go Attack first; Speed x1.5")
check(px.highest(b, tusk) == "ATTACK", "Roaring Moon: Attack")
_even = mon(984, 60, ["TACKLE"])
_even.stat_value = lambda k: 100
check(px.highest(b, _even) == "ATTACK", "all even: Attack first")
b.stages(tusk)["DEFENSE"] = 6
check(px.highest(b, tusk) == "DEFENSE", "Defense +6: Defense now")
b.stages(tusk)["DEFENSE"] = 0
check(px.highest(b, mane) in ("SPATK", "SPDEF", "SPEED"), f"Flutter Mane: a special stat or Speed ({px.highest(b, mane)})")
fast = mon(987, 60, ["TACKLE"])
b.vol(fast)["paradox"] = {"stat": "SPEED", "by": "item"}
check(px.mult(b, fast, "SPEED") == 1.5, "a Speed boost is x1.5")

print("5) Booster Energy: used on entry with no sun; the boost lasts")
tusk2 = mon(1005, 60, ["TACKLE"])
tusk2.held_item = "BOOSTER_ENERGY"
b = battle(mon(19, 20, ["GROWL"]), tusk2)
check(any("Booster Energy" in l for l in lines()) and tusk2.held_item is None, f"\"... used its Booster Energy ...\" ({[l for l in lines() if 'Booster' in l or 'heightened' in l]})")
check(b.vol(tusk2).get("paradox", {}).get("by") == "item" and px.mult(b, tusk2, "ATTACK") > 1, "Attack up")
b.weather = None
check(px.end_of_turn(b, [tusk2]) == [] and px.mult(b, tusk2, "ATTACK") > 1, "no sun needed: it stays")

print("6) in the sun, Booster Energy is kept; when the sun ends, it's used then")
tusk3 = mon(1005, 60, ["TACKLE"])
story.player_team = [mon(19, 20, ["GROWL"])]
b = TrainerBattleState(g, [tusk3], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=AREA)
tusk3.held_item = "BOOSTER_ENERGY"
b.weather, b.weather_turns = "SUN", 5
px.left_field(b, tusk3)
out = px.update(b, tusk3)
check(any("sunlight" in l for l in out) and tusk3.held_item == "BOOSTER_ENERGY", "the sun first: the item kept")
b.weather = None
out = px.end_of_turn(b, [tusk3])
check(any("wore off" in l for l in out) and any("Booster Energy" in l for l in out) and tusk3.held_item is None
      and b.vol(tusk3)["paradox"]["by"] == "item", f"the sun gone: the item takes over ({out})")

print("7) Quark Drive on Electric Terrain")
iron2 = mon(992, 60, ["TACKLE"])
b = battle(mon(19, 20, ["GROWL"]), iron2)
b.set_terrain("electric")
check(px.mult(b, iron2, px.highest(b, iron2)) > 1, f"its {px.highest(b, iron2)} up")
out = px.end_of_turn(b, [iron2])
check(any("Electric Terrain activated" in l for l in out), f"\"The Electric Terrain activated ...\" ({out[:1]})")

print("8) through a real hit: more damage in the sun")
dmg = {}
for sun in (False, True):
    _rnd.seed(7)
    t = mon(1005, 60, ["EARTHQUAKE"])
    me = mon(143, 60, ["GROWL"])
    b = battle(me, t)
    if sun:
        b.weather, b.weather_turns = "SUN", 5
    _rnd.seed(7)
    dmg[sun] = b._calculate_damage(t, me, 100, 1.0, 1.0, category="PHYSICAL", move_type="GROUND", defender_max_hp=me.get_max_hp())
check(dmg[True] > dmg[False], f"Earthquake: {dmg[False]} -> {dmg[True]} in the sun")
print(f"##### {fails} failures")
