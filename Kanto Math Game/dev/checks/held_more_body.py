# Six held items with their games' battle effects (12-02, Jordan: "Yes, add effects"; src/states/battle_items.py):
# Adrenaline Orb, Cell Battery, Eject Button, Red Card, Grassy Seed, Misty Seed (and the Electric / Psychic Seeds).
#   bash dev/checks/run.sh held_more
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.states.battle import WildBattleState, TrainerBattleState
from src.states.overworld import common as _common
from src.states.battle_double import DoubleBattleState


def _mon(pid, level=30, item=None, moves=("TACKLE",)):
    p = mk(pid)
    p.level = level
    p.moves = list(moves)
    p.current_hp = p.get_max_hp()
    p.held_item = item
    if item:
        story.inventory[item] = story.inventory.get(item, 0) + 1   # (a held item's copy is the Bag's)
    return p


def _trainer(mine, theirs):
    story.player_team = list(mine)
    b = TrainerBattleState(g, list(theirs), trainer_img_name="steven.png", trainer_class="YOUNGSTER", trainer_name="T",
                           area_name="HOENN_ROUTE_101")
    g.change_state(b)
    return b


story.level_cap_mode = "NONE"
story.current_area_key = "HOENN_ROUTE_101"

print("1) Cell Battery: hit by an Electric move, Attack +1, used up")
me = _mon(25, item="CELL_BATTERY")
b = _trainer([me, _mon(263)], [_mon(26), _mon(263)])
lines = b.held_after_hit(b.opponent_pokemon, me, "THUNDER-SHOCK", 5, b._hp(me))
check(b.stages(me).get("ATTACK") == 1 and me.held_item is None, f"Attack +1, the Cell Battery gone ({lines})")
me2 = _mon(25, item="CELL_BATTERY")
b = _trainer([me2], [_mon(26)])
b.held_after_hit(b.opponent_pokemon, me2, "TACKLE", 5, b._hp(me2))
check(b.stages(me2).get("ATTACK", 0) == 0 and me2.held_item == "CELL_BATTERY", "a Normal move: nothing, it keeps the battery")

print("2) Red Card: the attacker is sent back, another comes in at random; a wild one flees")
me = _mon(25, item="RED_CARD")
b = _trainer([me], [_mon(26), _mon(263)])
foe = b.opponent_pokemon
lines = b.held_after_hit(foe, me, "TACKLE", 5, b._hp(me))
check(any(k == "force" and m is foe for k, m, _b in b._mv()["pending"]) and me.held_item is None,
      f"the foe is to be dragged out, the card used up ({lines})")
me = _mon(25, item="RED_CARD")
story.player_team = [me]
w = WildBattleState(g, _mon(19, 10), "HOENN_ROUTE_101"); g.change_state(w)
w.held_after_hit(w.opponent_pokemon, me, "TACKLE", 3, w._hp(me))
check(getattr(w, "_flee_by_move", None) is not None, "against a wild Pokemon: it runs off, the battle ends")
me = _mon(25, item="RED_CARD")
b = _trainer([me], [_mon(26), _mon(263)])
b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 999, b._hp(me))
check(me.held_item == "RED_CARD", "knocked out by the hit: the card isn't used")

print("3) Eject Button: its holder switches out, its trainer picking who's next")
me = _mon(25, item="EJECT_BUTTON")
b = _trainer([me, _mon(263)], [_mon(26)])
lines = b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 5, b._hp(me))
check(any(k == "pivot" and m is me for k, m, _b in b._mv()["pending"]) and me.held_item is None,
      f"you're to pick who comes in, the button used up ({lines})")
me = _mon(25, item="EJECT_BUTTON")
b = _trainer([me], [_mon(26)])
b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 5, b._hp(me))
check(me.held_item == "EJECT_BUTTON", "nobody left to send in: it stays")

print("4) Adrenaline Orb: Intimidate turned on it, Speed +1, used up")
me = _mon(25, item="ADRENALINE_ORB")
_gy = _mon(130)
_gy.ability_override = "INTIMIDATE"   # (its own ability pinned: 1 in 20 rolls its hidden Moxie - the hub's flake, 12-02)
b = _trainer([me], [_gy])   # (Gyarados: Intimidate as it comes out)
check(b.ab(b.opponent_pokemon) == "INTIMIDATE" and b.stages(me).get("SPEED") == 1 and b.stages(me).get("ATTACK") == -1
      and me.held_item is None, f"Gyarados's Intimidate as the battle starts: Attack -1, Speed +1 from the orb ({b.stages(me)})")
me = _mon(25, item="ADRENALINE_ORB")
b = _trainer([me], [_mon(26)])
check(me.held_item == "ADRENALINE_ORB" and b.stages(me).get("SPEED", 0) == 0, "no Intimidate: it keeps the orb")

print("5) Grassy / Misty Seed: their terrain up, Defense / Sp. Def +1, used up - set while out, or coming in to it")
me = _mon(25, item="GRASSY_SEED")
b = _trainer([me], [_mon(26, item=None)])
lines = b.set_terrain("grassy")
check(b.stages(me).get("DEFENSE") == 1 and me.held_item is None, f"Grassy Terrain: Defense +1 ({lines})")
me = _mon(25, item="MISTY_SEED")
b = _trainer([me], [_mon(26)])
b.field()["terrain"] = ("misty", 5)
lines = b.held_on_entry(me)
check(b.stages(me).get("SPDEF") == 1 and me.held_item is None, f"coming into Misty Terrain: Sp. Def +1 ({lines})")
me = _mon(25, item="MISTY_SEED")
b = _trainer([me], [_mon(26)])
b.set_terrain("grassy")
check(me.held_item == "MISTY_SEED" and b.stages(me).get("SPDEF", 0) == 0, "the wrong terrain: nothing")

print("6) in a double battle")
story.enter_region("ORANGE")
story.current_area_key = "KUMQUAT_ISLAND"
prog = g.loader.area_data["STORY_PROGRESSION"]
_lu = next(o for o in prog["KUMQUAT_ISLAND"]["explore_options"] if o["text"] == "Luana ")["event"]["battle"]
a, c = _mon(9, 60, "GRASSY_SEED", ("SURF",)), _mon(26, 58, "ADRENALINE_ORB", ("THUNDERBOLT",))
story.player_team = [a, c, _mon(3, 55, "EJECT_BUTTON")]
d = _common._start_event_battle(g, "KUMQUAT_ISLAND", dict(_lu), "orange_luana_badge").next_state
g.change_state(d)
check(isinstance(d, DoubleBattleState), f"Luana's double battle ({type(d).__name__})")
d.set_terrain("grassy")
check(d.stages(a).get("DEFENSE") == 1 and a.held_item is None, "a terrain: both your Pokemon out checked, the seed used")
foe0 = d.o_slots[0]
d.vol(foe0)["ability"] = "INTIMIDATE"
d.ability_on_entry(foe0)
check(d.stages(c).get("SPEED") == 1 and c.held_item is None, "Intimidate on both: the orb's holder gets its Speed")
c.held_item = "EJECT_BUTTON"; story.inventory["EJECT_BUTTON"] = story.inventory.get("EJECT_BUTTON", 0) + 1
d.held_after_hit(foe0, c, "TACKLE", 5, d._hp(c))
check(any(k == "pivot" and m is c for k, m, _b in d._mv()["pending"]), "Eject Button: its holder is to leave its slot")
print(f"##### {fails} failures")
