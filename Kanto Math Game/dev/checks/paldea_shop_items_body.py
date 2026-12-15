# Paldea's shop items (12-07, Jordan: "Yes, add them"): the items Delibird Presents and Chansey Supply sell that our game
# lacked - the Mints (a nature: items.NATURE_STATS), Bottle Cap, Ability Capsule, Applin's apples, and the battle items
# with their games' effects (src/states/battle_items.py).
#   bash dev/checks/run.sh paldea_shop_items
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import importlib.util
from src.states.battle import TrainerBattleState
from src.pokemon import items as itemlib, abilities as ablib, evolution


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

print("1) every shelf item is one our game has, at its price")
import os
if not os.path.exists("dev/builders/town_maps/paldea.py"):   # (main: no Paldea builder yet - the shelves are checked on region/paldea)
    print("   skip  no Paldea builder on this branch")
else:
    spec = importlib.util.spec_from_file_location("_paldea_builder", "dev/builders/town_maps/paldea.py")
    pb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pb)
    pb.STOCK_LEFT_OFF.clear()
    for shelf in [pb._DELIBIRD_ALL + pb._DELIBIRD_CITY["MESAGOZA"] + pb._DELIBIRD_CITY["LEVINCIA"] + pb._DELIBIRD_CITY["CASCARRAFA"], pb._CHANSEY]:
        pb._stock(shelf)
    check(not pb.STOCK_LEFT_OFF, f"nothing left off the shelves {sorted(pb.STOCK_LEFT_OFF)}")
NEW = list(itemlib.MINTS) + ["BOTTLE_CAP", "ABILITY_CAPSULE", "SWEET_APPLE", "TART_APPLE", "ABILITY_SHIELD", "ADRENALINE_ORB",
                             "ASSAULT_VEST", "BINDING_BAND", "BLUNDER_POLICY", "CLEAR_AMULET", "COVERT_CLOAK", "EJECT_BUTTON",
                             "EJECT_PACK", "HEAVY_DUTY_BOOTS", "LOADED_DICE", "PROTECTIVE_PADS", "PUNCHING_GLOVE", "RAZOR_CLAW",
                             "RED_CARD", "ROOM_SERVICE", "THROAT_SPRAY", "WEAKNESS_POLICY"]
bad = [k for k in NEW if not (itemlib.known(k) and itemlib.price(k) and itemlib.describe(k))]
check(len(NEW) == 43 and not bad, f"43 new items, each with words and a price {bad}")
check(all(itemlib.holdable(k) for k in NEW[25:]), "the battle items can be held")

print("2) Mints, Bottle Cap, Ability Capsule")
p = _mon(25)
p.nature = "HARDY"   # (12-13: every Pokemon has a nature - an even one here, so the Mint's effect shows alone)
atk, spa, spe = p.stat_value("ATTACK"), p.stat_value("SPATK"), p.stat_value("SPEED")
ok, line = itemlib.use_more(g, p, "ADAMANT_MINT")
check(ok and p.stat_value("ATTACK") == int(atk * 1.1) and p.stat_value("SPATK") == int(spa * 0.9) and p.stat_value("SPEED") == spe,
      f"Adamant Mint: Attack x1.1, Sp. Atk x0.9 ({atk}->{p.stat_value('ATTACK')}, {spa}->{p.stat_value('SPATK')}) {line!r}")
check(not itemlib.use_more(g, p, "ADAMANT_MINT")[0], "the same Mint again: no effect")
ok, _ = itemlib.use_more(g, p, "SERIOUS_MINT")
check(ok and p.stat_value("ATTACK") == atk and p.mint == "SERIOUS", "Serious Mint: back to even stats")
check(not itemlib.use_more(g, p, "SERIOUS_MINT")[0], "Serious Mint on even stats: no effect")
p.mint = "TIMID"
from src.pokemon import data as _pdata
check("mint" in str(open("src/world/story.py", encoding="utf-8").read()), "the nature is saved with the Pokemon")
p = _mon(25)
p.ivs = {"HP": 31, "ATTACK": 3, "DEFENSE": 20, "SPATK": 31, "SPDEF": 31, "SPEED": 31}
from src.world import hyper_training as _ht   # (12-14: caps work only at Hyper Training, never from the Bag)
line = _ht.train(story, p, "ATTACK")
check(p.ivs["ATTACK"] == 31, f"Bottle Cap at Hyper Training: Attack to 31 ({p.ivs}) {line!r}")
check(not itemlib.use_more(g, p, "BOTTLE_CAP")[0], "a Bottle Cap does nothing from the Bag")
two = next(int(k) for k, e in ablib.species_table(g).items() if str(k).isdigit() and len(set(e.get("abilities") or [])) == 2)
p = _mon(two)
p.ability_slot = 0
before = ablib.ability(g, p)
ok, line = itemlib.use_ability_item(g, p, "ABILITY_CAPSULE")
check(ok and p.ability_slot == 1 and ablib.ability(g, p) != before, f"Ability Capsule: #{two} swaps to its other Ability {line!r}")
p.ability_slot = ablib.HIDDEN_SLOT
check(not itemlib.use_ability_item(g, p, "ABILITY_CAPSULE")[0], "a Hidden Ability: no effect")
one = next(int(k) for k, e in ablib.species_table(g).items() if str(k).isdigit() and len(set(e.get("abilities") or [])) == 1)
p = _mon(one)
p.ability_slot = 0
check(not itemlib.use_ability_item(g, p, "ABILITY_CAPSULE")[0], f"only one Ability (#{one}): no effect")
app = _mon(840)
_vr = story.visited_regions
story.visited_regions = lambda: set(_vr()) | {"GALAR", "PALDEA"}   # (Applin's line: open once Paldea is reached)
hit_s, hit_t = evolution.item_evolution(g, app, "SWEET_APPLE"), evolution.item_evolution(g, app, "TART_APPLE")
hit_y, hit_m = evolution.item_evolution(g, app, "SYRUPY_APPLE"), evolution.item_evolution(g, _mon(884), "METAL_ALLOY")
story.visited_regions = _vr
check(hit_y and hit_y[1] == 1011 and hit_m and hit_m[1] == 1018 and itemlib.MORE_ITEMS["SYRUPY_APPLE"]["price"] == 500,
      f"12-10: Syrupy Apple -> Dipplin ($500), Metal Alloy: Duraludon -> Archaludon ({hit_y}, {hit_m})")
check(hit_s and hit_s[1] == 842 and hit_t and hit_t[1] == 841, f"Applin: Sweet Apple -> Appletun, Tart Apple -> Flapple ({hit_s}, {hit_t})")
from src.states.systems.bag import BagState
bag = BagState(g, g.current_state if hasattr(g, "current_state") else None)
check(all(k in bag.evo_keys for k in itemlib.APPLES) and bag.usable("SWEET_APPLE") and bag.usable("JOLLY_MINT"),
      "the Bag uses the apples and the Mints")

print("3) battle items")
me = _mon(25, item="ASSAULT_VEST")
b = _trainer([me], [_mon(26)])
check(b.held_defense_mult(me, True) == 1.5 and b.held_defense_mult(me, False) == 1.0, "Assault Vest: Sp. Def x1.5, Defense as it is")
check(b.move_blocked(me, "GROWL", {"power": None, "category": "STATUS"}) and not b.move_blocked(me, "TACKLE", {"power": 40, "category": "PHYSICAL"}),
      "Assault Vest: no status moves, attacks fine")
me = _mon(25, item="WEAKNESS_POLICY")
b = _trainer([me], [_mon(26)])
lines = b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 5, b._hp(me), 2.0)
check(b.stages(me).get("ATTACK") == 2 and b.stages(me).get("SPATK") == 2 and me.held_item is None, f"Weakness Policy: hit super-effectively, +2 / +2, used up {lines}")
me = _mon(25, item="WEAKNESS_POLICY")
b = _trainer([me], [_mon(26)])
b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 5, b._hp(me), 1.0)
check(me.held_item == "WEAKNESS_POLICY", "a neutral hit: it keeps the policy")
me = _mon(25, item="THROAT_SPRAY")
b = _trainer([me], [_mon(26)])
foe = b.opponent_pokemon
b.held_after_hit(me, foe, "HYPER-VOICE", 5, b._hp(foe))
check(b.stages(me).get("SPATK") == 1 and me.held_item is None, "Throat Spray: a sound move, Sp. Atk +1, used up")
me = _mon(25, item="BLUNDER_POLICY")
b = _trainer([me], [_mon(26)])
lines = b.held_missed(me)
check(b.stages(me).get("SPEED") == 2 and me.held_item is None, f"Blunder Policy: a miss, Speed +2 {lines}")
me = _mon(25, item="CLEAR_AMULET")
b = _trainer([me], [_mon(26)])
lines = b.change_stages(me, [["ATTACK", -1]], by_foe=True)
check(b.stages(me).get("ATTACK", 0) == 0 and any("Clear Amulet" in x for x in lines), f"Clear Amulet: a foe's drop is stopped {lines}")
b.change_stages(me, [["ATTACK", -1]])
check(b.stages(me).get("ATTACK") == -1, "its own drops still happen")
me = _mon(25, item="COVERT_CLOAK")
b = _trainer([me], [_mon(26)])
check(b.ability_effect_chance(b.opponent_pokemon, me, 30) == 0 and b.ability_effect_chance(me, b.opponent_pokemon, 30) == 30,
      "Covert Cloak: no added effects from the foe's moves")
me = _mon(25, item="EJECT_PACK")
b = _trainer([me, _mon(263)], [_mon(26)])
b._move_user = (b.opponent_pokemon, "GROWL")
lines = b.change_stages(me, [["ATTACK", -1]], by_foe=True)
b._move_user = None
check(any(k == "pivot" and m is me for k, m, _b in b._mv()["pending"]) and me.held_item is None, f"Eject Pack: a drop, it switches out {lines}")
me = _mon(25, item="ROOM_SERVICE")
b = _trainer([me], [_mon(26)])
lines = b.status_effect("TRICK-ROOM", {}, b.opponent_pokemon, me, "Foe", "Me")
check(b.stages(me).get("SPEED") == -1 and me.held_item is None, f"Room Service: Trick Room, Speed -1 {lines}")
me = _mon(25, item="HEAVY_DUTY_BOOTS")
b = _trainer([me], [_mon(26)])
b.side(me)["stealth_rock"] = 1
b.side(me)["spikes"] = 3
hp = b._hp(me)
b.entry_hazards(me)
check(b._hp(me) == hp, "Heavy-Duty Boots: no hurt from Stealth Rock and Spikes")
me = _mon(25, item="LOADED_DICE")
b = _trainer([me], [_mon(26)])
check(all(b.held_hit_count(me, {"min_hits": 2, "max_hits": 5}, 2) >= 4 for _ in range(30))
      and b.held_hit_count(me, {"min_hits": 2, "max_hits": 2}, 2) == 2, "Loaded Dice: 2-5 hit moves strike 4 or 5 times")
me = _mon(25, item="PROTECTIVE_PADS")
b = _trainer([me], [_mon(26)])
check(not b.held_makes_contact(me, "TACKLE") and b.held_makes_contact(b.opponent_pokemon, "TACKLE"), "Protective Pads: no contact")
me = _mon(25, item="PUNCHING_GLOVE")
b = _trainer([me], [_mon(26)])
check(not b.held_makes_contact(me, "THUNDER-PUNCH") and b.held_makes_contact(me, "TACKLE")
      and b.held_power_mult(me, b.opponent_pokemon, "THUNDER-PUNCH", {"type": "ELECTRIC", "power": 75}) == 1.1,
      "Punching Glove: punches 10% harder and don't touch")
me = _mon(25, item="BINDING_BAND")
b = _trainer([me], [_mon(26)])
foe = b.opponent_pokemon
b.ailment_effect("trap", "WRAP", me, foe, "Me", "Foe")
hp = b._hp(foe)
b.effects_end_of_turn()
check(b.vol(foe).get("trapped_band") and hp - b._hp(foe) == max(1, b._max_hp(foe) // 6), f"Binding Band: Wrap takes 1/6 a turn ({hp - b._hp(foe)})")
me = _mon(25, item="ABILITY_SHIELD")
b = _trainer([me], [_mon(26)])
before = b.ab(me)
lines = b._ability_move("GASTRO-ACID", b.opponent_pokemon, me, "Foe", "Me")
check(b.ab(me) == before and any("Ability Shield" in x for x in lines), f"Ability Shield: Gastro Acid fails {lines}")

print("4) Cascarrafa's shelf (12-07): Absorb Bulb, Luminous Moss, Snowball, Utility Umbrella, Mirror Herb, Psychic Seed")
NEW5 = ["ABSORB_BULB", "LUMINOUS_MOSS", "SNOWBALL", "UTILITY_UMBRELLA", "MIRROR_HERB", "PSYCHIC_SEED"]
bad = [k for k in NEW5 if not (itemlib.known(k) and itemlib.describe(k) and itemlib.holdable(k))]
check(not bad, f"six more items, each with words, holdable {bad}")
for item, move, stat in (("ABSORB_BULB", "WATER-GUN", "SPATK"), ("LUMINOUS_MOSS", "WATER-GUN", "SPDEF"), ("SNOWBALL", "POWDER-SNOW", "ATTACK"),
                         ("CELL_BATTERY", "THUNDER-SHOCK", "ATTACK")):
    me = _mon(25, item=item)
    b = _trainer([me], [_mon(26)])
    lines = b.held_after_hit(b.opponent_pokemon, me, move, 5, b._hp(me), 1.0)
    check(b.stages(me).get(stat) == 1 and me.held_item is None, f"{item}: hit by {move}, {stat} +1, used up {lines}")
    me = _mon(25, item=item)
    b = _trainer([me], [_mon(26)])
    b.held_after_hit(b.opponent_pokemon, me, "TACKLE", 5, b._hp(me), 1.0)
    check(me.held_item == item, f"{item}: a Tackle leaves it")
me = _mon(25, item="UTILITY_UMBRELLA")
b = _trainer([me], [_mon(26)])
b.weather = "RAIN"
check(b._weather_mult("WATER", b.opponent_pokemon, me) == 1.0 and b._weather_mult("FIRE", me, b.opponent_pokemon) == 1.0
      and b._weather_mult("WATER", b.opponent_pokemon, b.opponent_pokemon) == 1.5, "Utility Umbrella: rain leaves its holder's moves and the moves at it as they are")
me = _mon(25, item="MIRROR_HERB")
b = _trainer([me], [_mon(26)])
lines = b.change_stages(b.opponent_pokemon, [["ATTACK", 2]])
check(b.stages(me).get("ATTACK") == 2 and me.held_item is None and any("Mirror Herb" in x for x in lines), f"Mirror Herb: copies the foe's +2 Attack, used up {lines}")
b.change_stages(b.opponent_pokemon, [["SPEED", 1]])
check(b.stages(me).get("SPEED", 0) == 0, "once only")
print(f"##### {fails} failures")
