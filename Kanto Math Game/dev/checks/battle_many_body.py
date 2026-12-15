# N against one (S10, Systems 2, 12-14 - Jordan: shared battle pieces for Kalos, Alola, Galar, Hisui): src/states/battle_many.py.
# A trainer's whole team at once (Hisui's Path of Tenacity), a trainer and a wild Pokemon (Galar's Motostoke Gym), a Totem
# beside its allies and an S.O.S. helper that joins at once (Alola), the S.O.S. chain's rewards, raids with partners (Galar).
# Played through the buttons where a player would. Screenshots go to <out>/battle_many.
#   bash dev/checks/run.sh battle_many
import os as _os
import random as _rnd
from src.states.battle import TrainerBattleState, WildBattleState, TrainerIntroState
from src.states import battle_many as bm
fails = 0
SHOTS = _os.path.join(S, "battle_many")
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


def run(b, frames=4000, stop=("MENU",)):
    """Play frames, tapping through text, till b waits for a choice (or the battle is over)."""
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


def answer(b, right=True):
    idx = b.options.index(b.correct_ans) if right else next(i for i, o in enumerate(b.options) if o != b.correct_ans)
    b.math_ui.on_click(idx)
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


_rnd.seed(1214)
story.level_cap_mode = "NONE"
story.current_area_key = "HOENN_ROUTE_101" if "HOENN_ROUTE_101" in g.loader.area_data["STORY_PROGRESSION"] else story.current_area_key
AREA = story.current_area_key
from src.world import seasons as _seasons
_seasons.area_weather = lambda *a, **k: None   # (no day weather: the lines are the battle's own)

print("1) nothing asks: every battle as it was")
story.player_team = [mon(6, 50, ["GROWL"])]
b = TrainerBattleState(g, [mon(19, 10, ["GROWL"])], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=AREA)
check(type(b) is TrainerBattleState, f"a trainer battle with no option is a single one ({type(b).__name__})")
w = WildBattleState(g, mon(19, 5, ["GROWL"]), AREA)
check(type(w) is WildBattleState, f"a wild battle where the area has no \"sos\" is a single one ({type(w).__name__})")

print("2) a trainer sends all its Pokemon at once (Hisui's Path of Tenacity)")
mine = mon(9, 60, ["SURF", "EARTHQUAKE", "TACKLE", "PROTECT"])
story.player_team = [mine, mon(25, 40, ["GROWL"])]
foes = [mon(19, 40, ["GROWL"]), mon(16, 40, ["GROWL"]), mon(41, 40, ["GROWL"]), mon(10, 40, ["GROWL"])]
b = TrainerBattleState(g, foes, trainer_class="GALAXY_GRUNT", trainer_name="Grunt", area_name=AREA, options={"many": {}})
check(isinstance(b, bm.ManyTrainerBattleState) and b.is_doubles, f"option \"many\": ManyTrainerBattleState ({type(b).__name__})")
check(b.o_slots == foes and b.p_slots[0] is mine and b.p_slots[1] is None, f"all four foes out, your one ({len(b.o_slots)} foes)")
g.change_state(b)
run(b)
check(b.phase == "MENU" and b._slot_turn == 0, f"your one picks ({b.phase})")
shot("01_four_at_once.png")
LOG.clear()
fight(b, "TACKLE", target=2)
run(b)
used = [l for l in lines() if l.startswith("Foe ") and " USED " in l.upper()]
check(len(used) == 4, f"each of the four foes takes its own turn ({len(used)}: {used[:4]})")
check(any(l.upper() == f"{mine.display_name.upper()} USED TACKLE!" for l in lines()) and foes[2].current_hp < foes[2].get_max_hp(),
      "your Tackle at the one you picked (the third)")
LOG.clear()
hp0 = [f.current_hp for f in foes]
fight(b, "SURF")
run(b)
check(all(f.current_hp < h for f, h in zip(foes, hp0)), f"Surf hits all four ({hp0} -> {[f.current_hp for f in foes]})")
for _ in range(6):
    if g.current_state is not b or b.phase not in ("MENU",):
        break
    fight(b, "EARTHQUAKE")
    run(b)
check(not any(f.current_hp > 0 for f in foes) and b.player_won, f"beaten: all four down, the win ({[f.current_hp for f in foes]})")

print("3) \"out\": 2 of four - the rest step in as one falls")
story.player_team = [mon(9, 70, ["SURF", "TACKLE"]), mon(25, 40, ["GROWL"])]
foes = [mon(19, 10, ["GROWL"]), mon(16, 10, ["GROWL"]), mon(41, 10, ["GROWL"]), mon(10, 10, ["GROWL"])]
b = TrainerBattleState(g, foes, trainer_class="GALAXY_GRUNT", trainer_name="Grunt", area_name=AREA, options={"many": {"out": 2}})
check(b.o_slots == foes[:2], "two out")
g.change_state(b)
run(b)
foes[0].current_hp = 1
LOG.clear()
fight(b, "TACKLE", target=0)
run(b)
check(foes[0].current_hp <= 0 and b.o_slots[0] in foes[2:] and b._alive(b.o_slots[0]), f"the third steps in ({b.o_slots[0].display_name if b.o_slots[0] else None})")
check(any("sent out" in l for l in lines()), "\"... sent out ...\"")

print("4) a trainer and a wild Pokemon together, your two (Galar's Motostoke Gym)")
a1, a2 = mon(9, 40, ["SURF", "TACKLE"]), mon(25, 40, ["THUNDERBOLT", "TACKLE"])
story.player_team = [a1, a2]
team = [mon(58, 20, ["GROWL"]), mon(37, 20, ["GROWL"])]
b = TrainerBattleState(g, team, trainer_class="GYM_TRAINER", trainer_name="Gym Trainer", area_name=AREA,
                       options={"many": {"mine": 2, "out": 1, "wild": [{"id": 4, "level": 18, "moves": ["GROWL"]}]}})
wild = b.o_slots[1]
check(b.o_slots[0] is team[0] and wild is not None and wild.id == 4 and b.p_slots == [a1, a2],
      f"the trainer's first and a wild Charmander; your two ({[m.display_name for m in b.o_slots if m]})")
check(b._label(wild) == "Wild CHARMANDER" and b._label(team[0]).startswith("Foe "), f"the wild one is \"Wild\" ({b._label(wild)})")
g.change_state(b)
run(b)
shot("02_trainer_and_wild.png")
wild.current_hp = 1
team[0].current_hp = 1
fight(b, "TACKLE", target=0)
if b.phase == "MENU" or b.phase == "TARGET_SELECT":
    fight(b, "TACKLE", target=1)
run(b)
check(b.o_slots[0] is team[1] and (b.o_slots[1] is None or b.o_slots[1].current_hp <= 0),
      f"the trainer's next comes in, the wild one's slot isn't refilled ({[m.display_name if m else None for m in b.o_slots]})")

print("5) a Totem calls its allies onto the field beside it (Alola)")
story.player_team = [mon(9, 60, ["SURF", "TACKLE", "PROTECT"]), mon(25, 40, ["GROWL"])]
tot = mon(20, 30, ["GROWL"])
b = TrainerBattleState(g, [tot], trainer_class="POKEMON", trainer_name="Totem Raticate", area_name=AREA, options={"many": True})
b.totem = {"aura": {"DEF": 1}, "ally": {"id": 19, "level": 25, "moves": ["GROWL"]}, "ally2": {"id": 52, "level": 25, "moves": ["GROWL"]}}
g.change_state(b)
LOG.clear()
run(b)
check(any("cloaked" in l for l in lines()), "its aura as the battle opens")
LOG.clear()
fight(b, "PROTECT")
run(b)
out = b.battlers("opponent")
check(any("called its ally" in l for l in lines()) and len(out) == 2 and out[1].id == 19, f"turn one: it calls, the ally is out beside it ({[m.display_name for m in out]})")
shot("03_totem_and_ally.png")
tot.current_hp = int(tot.get_max_hp() * 0.5)
b.opponent_hp = tot.current_hp if b.opponent_pokemon is tot else b.opponent_hp
LOG.clear()
fight(b, "PROTECT")
run(b)
check(len(b.battlers("opponent")) == 3, f"at two thirds or less: the second ally ({[m.display_name for m in b.battlers('opponent')]})")
tot.current_hp = 1
LOG.clear()
fight(b, "TACKLE", target=0)
run(b)
check(tot.current_hp <= 0 and b.player_won, f"the Totem down: the win, its allies leave (won {b.player_won})")

print("6) an S.O.S. helper joins at once; you pick which to throw at; the catch window as one falls (Alola)")
story.player_team = [mon(9, 60, ["SURF", "TACKLE", "PROTECT"])]
caller = mon(19, 12, ["GROWL"])
caller.current_hp = 1
b = bm.SosBattleState(g, caller, AREA, options={"sos": {"pool": {"16": 1}, "call": [1.0, 0.0], "answer": 1.0}})
check(b.o_slots[0] is caller and b.battlers("opponent") == [caller], "one wild Pokemon to start")
g.change_state(b)
run(b)
caller.current_hp = 1
b._focus(None, caller)
LOG.clear()
fight(b, "PROTECT")
run(b)
out = b.battlers("opponent")
check(any("called for help" in l for l in lines()) and len(out) == 2 and b.sos_chain == 1,
      f"it calls; the helper is out at once, beside it ({[m.display_name for m in out]}, chain {b.sos_chain}; {lines()[:6]})")
shot("04_sos_two.png")
check(b.sos_ally is None, "no one waiting (they're out)")
story.inventory["POKE_BALL"] = max(5, story.inventory.get("POKE_BALL", 0))
b.throw_from_bag()
check(b.phase == "TARGET_SELECT" and len(b._target_buttons) == 3, f"a ball from the Bag: which one? ({b.phase}, {len(b._target_buttons)} buttons)")
b._target_back()
run(b)
helper = out[1]
helper.current_hp = 1
LOG.clear()
fight(b, "TACKLE", target=1)
run(b, stop=("MENU", "CATCH_OFFER"))
check(b.phase == "CATCH_OFFER" and b._offered is helper, f"the one knocked out: the catch window ({b.phase})")
shot("05_sos_catch_window.png")
b.skip_offered()
run(b)
check(b.phase == "MENU" and caller.current_hp > 0 and helper.current_hp <= 0, "let go: the battle goes on with the caller")
story.inventory["MASTER_BALL"] = 1
story.selected_ball = "MASTER_BALL"
caller.current_hp = 1
b._focus(None, caller)
fight(b, "TACKLE")
run(b, stop=("MENU", "CATCH_OFFER"))
check(b.phase == "CATCH_OFFER" and b._offered is caller, f"the caller knocked out: its catch window ({b.phase})")
n0 = len(story.player_team) + len(story.pc_pokemon)
click(b._target_buttons[0].rect.center)
run(b)
check(len(story.player_team) + len(story.pc_pokemon) == n0 + 1 and any("Gotcha" in l for l in lines()) and g.current_state is not b,
      f"caught: it joins you, the battle is over ({g.current_state.__class__.__name__})")
story.player_team = [p for p in story.player_team if p is not caller]

print("7) the chain's rewards (Ultra Sun / Moon): IVs, Hidden Ability, Shiny rolls")
from src.pokemon import abilities as _ab
p = bm.chain_bonus(mon(16, 10, []), 30, _rnd.Random(1))
check(sum(1 for v in p.ivs.values() if v == p.PERFECT_IV) >= 4, f"chain 30: four or more perfect IVs ({p.ivs})")


class _Lucky(_rnd.Random):
    def random(self):
        return 0.0


b.battle_options["sos"]["bonus"] = True
b.sos_chain = 30
h = b.sos_helper(caller, _Lucky())
check(h.is_shiny and getattr(h, "ability_slot", None) == _ab.HIDDEN_SLOT and h.sos_chain == 31,
      f"chain 31 with luck: Shiny, Hidden Ability ({h.is_shiny}, slot {getattr(h, 'ability_slot', None)})")
b.battle_options["sos"]["bonus"] = False
b.sos_chain = 0
h = b.sos_helper(caller, _Lucky())
check(not h.is_shiny and getattr(h, "ability_slot", None) != _ab.HIDDEN_SLOT and h.sos_chain == 1,
      "no \"bonus\": no Shiny rolls of the chain, no Hidden Ability from it")
check(bm._by_chain(bm.CHAIN_SHINY, 5) == 0 and bm._by_chain(bm.CHAIN_SHINY, 11) == 4 and bm._by_chain(bm.CHAIN_IVS, 10) == 2,
      "the chain table's steps")

print("8) the area hook: \"sos\": {\"join\": true} hands back the S.O.S. battle")
_area = g.loader.area_data["STORY_PROGRESSION"][AREA]
_area["sos"] = {"join": True, "answer": 1.0}
story.player_team = [mon(9, 60, ["TACKLE"])]
w = WildBattleState(g, mon(19, 5, ["GROWL"]), AREA)
check(isinstance(w, bm.SosBattleState) and w.battle_options["sos"].get("answer") == 1.0, f"an S.O.S. battle ({type(w).__name__})")
w = WildBattleState(g, mon(19, 5, ["GROWL"]), AREA, is_boss_battle=True)
check(type(w) is WildBattleState, "a boss: a single battle as ever")
w = WildBattleState(g, mon(150, 70, ["GROWL"]), AREA)
check(type(w) is WildBattleState, "a legend: a single battle as ever")
_area.pop("sos")

print("9) raids with partners (Galar: the Max Lair's partner engine, anywhere)")
story.player_team = [mon(9, 60, ["TACKLE"])]
boss = mon(130, 50, ["GROWL"])
r = bm.raid_battle(g, boss, AREA, partners=3)
check(len(r.raid_allies) == 3 and all(m.current_hp > 0 for _n, _s, m in r.raid_allies), f"three partners beside you ({[n for n, _s, _m in r.raid_allies]})")
r = bm.raid_battle(g, mon(130, 50, ["GROWL"]), AREA, partners=[{"name": "Hop", "sprite": "hop.png", "id": 810, "level": 48, "moves": ["BRANCH-POKE"]}], kos=4)
check([n for n, _s, _m in r.raid_allies] == ["Hop"] and r.raid_allies[0][2].level == 48 and r.battle_options["raid_kos"] == {"left": 4},
      "named partners and shared knockouts")
g.change_state(r)
run(r)
hp0 = r.opponent_hp
LOG.clear()
click(r.action_menu.buttons[0].rect.center)
click(r.move_buttons[0].rect.center)
answer(r)
run(r)
check(any(l.startswith("Hop's ") for l in lines()), f"the partner strikes after you ({[l for l in lines() if 'Hop' in l][:1]})")
shot("06_raid_partner.png")
print("10) after a wild double or a horde: healed only with a walking partner (12-14)")
from src.states.battle_wild_double import WildDoubleBattleState
from src.states.battle_horde import HordeBattleState
hurt = mon(9, 60, ["TACKLE"])
hurt.current_hp = 5
story.player_team = [hurt]
wd = WildDoubleBattleState(g, [mon(19, 5, ["GROWL"]), mon(16, 5, ["GROWL"])], AREA)
check(not wd.battle_options.get("heal_after") and wd._partner_heal_lines() == [] and hurt.current_hp == 5,
      f"a dark-grass double, no partner: no heal ({hurt.current_hp} HP)")
hd = HordeBattleState(g, [mon(19, 5, ["GROWL"]) for _ in range(5)], AREA)
check(hd._partner_heal_lines() == [] and hurt.current_hp == 5, "a horde: no heal")
print(f"##### {fails} failures")
