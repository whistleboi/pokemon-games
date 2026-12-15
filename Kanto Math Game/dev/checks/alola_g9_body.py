# Alola gap G9 (12-14, Tip E): S.O.S. and Totem battles two-on-one, on Systems' S10 (src/states/battle_many.py; no
# battle.py change). a) every Alola area with an S.O.S. table has "sos": the helper joins the field at once beside its
# caller, with Ultra Sun / Ultra Moon's chain rewards (alola_wild.py write_sos); b) every Totem with an ally fights
# beside it - battle option "many" (alola_gaps.py). Played through the buttons. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g9
import json
import os
from src.states.battle import TrainerBattleState, WildBattleState, TrainerIntroState
from src.states import battle_many as bm
from src.states.overworld import common as _common

fails = []
SHOTS = os.path.join(S, "alola_g9")
os.makedirs(SHOTS, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(kind, button=1, pos=pos)
        left = g.ui_manager.unconsumed([ev])
        if left:
            g.current_state.handle_events(left)


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, os.path.join(SHOTS, name))


LOG = []


def run(b, frames=4000, stop=("MENU",)):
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


def fight(b, move, target=0):
    click(b.action_menu.buttons[0].rect.center)
    click(next(x for x in b.move_buttons[:-1] if x.text == move.replace("-", " ")).rect.center)
    if b.phase == "TARGET_SELECT":
        click(b._target_buttons[target].rect.center)
    answer(b)


story.starting_region = "ALOLA"
AD = g.loader.area_data
SP = AD["STORY_PROGRESSION"]
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

print("1) The switches in the data")
pools = [k for k, v in SP.items() if isinstance(v, dict) and v.get("sos_pool") and v.get("region") == "ALOLA"]
on = [k for k in pools if (SP[k].get("sos") or {}).get("join") and SP[k]["sos"].get("bonus")]
check(len(pools) >= 40 and on == pools, f"every Alola area with an S.O.S. table: the helper joins at once, chain bonus on ({len(on)}/{len(pools)})")
check(not any(isinstance(v, dict) and v.get("sos") and v.get("region") != "ALOLA" for v in SP.values()), "no other region's area changes")
totems = []


def walk(x):
    if isinstance(x, dict):
        if isinstance(x.get("totem"), dict) and "team" in x:
            totems.append(x)
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)


for k in ("VERDANT_CAVERN", "BROOKLET_HILL", "WELA_VOLCANO_PARK", "LUSH_JUNGLE", "MOUNT_HOKULANI", "THRIFTY_MEGAMART",
          "SEAFOLK_VILLAGE", "VAST_PONI_CANYON", "ULTRA_MEGALOPOLIS"):
    walk(TM[k])
allied = [t for t in totems if t["totem"].get("ally") or t["totem"].get("ally2")]
check(len(allied) >= 15 and all((t.get("battle_options") or {}).get("many") for t in allied),
      f"every Totem with an ally fights beside it ({len(allied)} battles: the trials and Sun / Moon's rematches)")
check(all(not (t.get("battle_options") or {}).get("many") for t in totems if t not in allied), "an aura alone stays one on one")

print("2) A wild battle in Alola hands over")
story.player_team = [mon(9, 60, ["SURF", "TACKLE", "PROTECT"])]
AREA = "ALOLA_ROUTE_1" if "ALOLA_ROUTE_1" in pools else pools[0]
story.current_area_key = AREA
w = WildBattleState(g, mon(734, 5, ["TACKLE"]), AREA)
check(isinstance(w, bm.SosBattleState), f"{AREA}: the S.O.S. battle ({type(w).__name__})")
kanto = next(k for k, v in SP.items() if isinstance(v, dict) and v.get("area_type") == "wild_route" and v.get("region") == "KANTO")
w2 = WildBattleState(g, mon(16, 5, ["TACKLE"]), kanto)
check(type(w2) is WildBattleState, f"{kanto}: as before ({type(w2).__name__})")
w3 = WildBattleState(g, mon(785, 60, ["TACKLE"]), AREA)
check(not isinstance(w3, bm.SosBattleState), "a Legendary never calls")

print("3) It calls; the helper joins at once; the chain pays")
caller = mon(734, 5, ["GROWL"])
b = WildBattleState(g, caller, AREA)
b.battle_options["sos"] = dict(b.battle_options["sos"], call=[1.0, 0.0], answer=1.0)
g.change_state(b)
run(b)
caller.current_hp = max(1, caller.get_max_hp() // 4)
if hasattr(b, "_focus"):
    b._focus(None, caller)
LOG.clear()
fight(b, "PROTECT")
run(b)
out = b.battlers("opponent")
check(any("called for help" in l for l in lines()) and len(out) == 2 and b.sos_chain == 1,
      f"two out, side by side ({[m.display_name for m in out]}, chain {b.sos_chain})")
shot("01_sos_two.png")
b.sos_chain = 30
import random as _rnd
helper = b.sos_helper(caller, _rnd.Random(3))
perfect = sum(1 for v in getattr(helper, "ivs", {}).values() if v >= 31)
check(perfect >= 4, f"30 in a row: the helper has {perfect} perfect IVs")

print("4) A trial's Totem, from the map, with its ally beside it")
info = next(t for t in allied if t.get("name") == "Totem Gumshoos")
story.player_team = [mon(9, 60, ["SURF", "TACKLE", "PROTECT"])]
intro = _common._start_event_battle(g, "VERDANT_CAVERN", dict(info), "al_g9_test")
tb = intro.next_state
check(type(tb).__name__ == "ManyTrainerBattleState" and tb.totem, f"the Totem battle is the many-foe one ({type(tb).__name__})")
from src.pokemon.data import Pokemon as _P
_tot0, _plain = tb.opponent_team[0], _P(g.loader.fetch_specific(735), g.assets, size_mult=3.125)
check(getattr(_tot0, "totem", False) is True and _tot0.image.get_width() > _plain.image.get_width(),
      f"drawn Totem-sized ({_tot0.image.get_width()} px wide, a plain one {_plain.image.get_width()})")
check(all(t.get("totem_size") == [True] for t in totems if str(t.get("name", "")).startswith("Totem ")), "every trial Totem: Totem-sized")
g.change_state(intro)
LOG.clear()
run(tb)
fight(tb, "PROTECT")
run(tb)
out = tb.battlers("opponent")
check(len(out) == 2 and out[1].id == info["totem"]["ally"]["id"], f"turn one: its ally beside it ({[m.display_name for m in out]})")
shot("02_totem_and_ally.png")
tot = out[0]
tot.current_hp = 1
if hasattr(tb, "_focus"):
    tb._focus(None, tot)
LOG.clear()
fight(tb, "SURF", target=0)
run(tb)
check(tb.player_won, "the Totem down: the trial is won, its ally leaves")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
