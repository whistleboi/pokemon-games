# The Crown Tundra's Dynamax Adventure, the Max Lair (Galar 12-07: src/world/max_lair.py + src/states/max_lair.py; Shield's
# table in assets/data/galar_max_lair.json): the desk, the rental, the partners and their picks, the path map, a Dynamax battle
# with the run's shared knockouts, the catch and swap, a lost run, the one you keep. Lean: no battle is fought out.
#   bash dev/checks/run.sh galar_max_lair
import json, os
from src.world import max_lair as ml
from src.states import max_lair as sml
from src.states.battle import TrainerBattleState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("GALAR")
story.current_area_key = ml.AREA
real = list(story.player_team)

print("1) Shield's table")
d = ml.data(g)
moves = json.load(open(os.path.join(g.assets.assets_dir, "data", "moves.json"), encoding="utf-8"))
check(len(d["pool"]) == 226 and len(d["legends"]) == 47, f"226 rentals / path Pokemon and 47 legends ({len(d['pool'])}, {len(d['legends'])})")
check(all(s["level"] == 65 for s in d["pool"]) and all(s["level"] == 70 for s in d["legends"]), "Lv 65 on the paths, Lv 70 the legends")
miss = sorted({m for s in d["pool"] + d["legends"] for m in s["moves"] if m not in moves})
check(not miss, f"every move is one of ours {miss[:5]}")
rai = next(s for s in d["pool"] if s["id"] == 26 and s["form"] == "alolan")
check("PSYCHIC" in [t.upper() for t in ml.types(g, rai)], f"Raichu is the Alolan one ({ml.types(g, rai)})")
check({s["id"] for s in d["legends"]} >= {150, 249, 250, 793, 800}, "legends and Ultra Beasts (Mewtwo, Lugia, Ho-Oh, Nihilego, Necrozma)")

print("2) the desk and a run")
said = []
_St = type("S", (), {"game": g})
ml.event(_St(), {"world": "max_lair", "desk": True}, [], lambda lines: said.extend(lines))
st = g.current_state
check(isinstance(st, sml.LairState) and st.mode == "desk", f"the desk opens the Lair ({type(st).__name__})")
st._begin()
run = ml.current(g)
check(run is not None and len(run["offer"]) == 3 and len(run["partners"]) == 3, "three rentals offered, three partners")
check([len(r) for r in run["rows"]] == [2, 4, 4, 1] and run["rows"][-1][0].get("legend"), "the path map: Shield's den - 2, 4, 4 then the legend")
dens = ml.dens(g)
check(len(dens) == 3 and run.get("den") in (0, 1, 2), f"one of Shield's three painted dens (12-09; den {run.get('den')})")
_bad = []
for _k, _dn in enumerate(dens):
    _pic = os.path.join(g.assets.assets_dir, "graphics", "sprites", "max_lair", _dn["bg"])
    _rows = ml.den_rows(_dn)
    if not os.path.exists(_pic) or [len(r) for r in _rows] != [2, 4, 4, 1]:
        _bad.append((_k, "rows", [len(r) for r in _rows]))
    for _r, _row in enumerate(_rows[:-1]):
        for _sp, _nx in _row:
            for _j in _nx:
                if not ml.path_to(_dn, _sp, _rows[_r + 1][_j][0]):
                    _bad.append((_k, _sp, _j))
    if any(not (0 <= s_["at"][0] < _dn["size"][0] and 0 <= s_["at"][1] < _dn["size"][1]) for s_ in _dn["spots"].values()):
        _bad.append((_k, "off the picture"))
check(not _bad, f"each den: its painting, 2-4-4 rows, a painted way to every next spot, every spot on the picture {_bad[:3]}")
_bad = []
for _k, _dn in enumerate(dens):   # (12-09, Shield's real paths: underground_exploration_map.prmb's nodes and ten layouts)
    _ways = {k_: s_ for k_, s_ in _dn["spots"].items() if s_["kind"] == "way"}
    if _dn.get("layouts") != 10 or len(_ways) < 20 or any(len(s_["events"]) != 10 for s_ in _ways.values()):
        _bad.append((_k, "ways", len(_ways)))
    for _l in range(10):
        _ev = [s_["events"][_l] for s_ in _ways.values() if s_["events"][_l]]
        if not 3 <= len(_ev) <= 8 or set(_ev) - set(ml.EXTRAS):
            _bad.append((_k, _l, _ev))
check(not _bad, f"each den's real paths: 20+ bends, ten event layouts of Berries / backpacker / scientist on them {_bad[:3]}")
_dn = dens[run["den"]]
_ev = run.get("events") or {}
check(run.get("layout") in range(10) and _ev and all(_dn["spots"][k_]["kind"] == "way" for k_ in _ev),
      f"the run takes one of its den's layouts ({run.get('layout')}: {len(_ev)} events, all on the paths)")
_seen = {}
for _o in ml.options(run):
    _route = ml.route(_dn, 0, ml.node(run, _o)["spot"])
    _want = next((_ev[str(k_)] for k_ in _route if str(k_) in _ev), None)
    _seen[_o] = (ml.extra(run, _o), _want, len(_route))
check(all(a_ == b_ and n_ >= 3 for a_, b_, n_ in _seen.values()),
      f"what waits on the way to a first spot is the event on that path, walked bend by bend {_seen}")
ids = [(s["id"], s.get("form")) for s in run["offer"]] + [(m.max_lair_spec["id"], m.max_lair_spec.get("form")) for _n, _s, m in run["partners"]] \
      + [(n["spec"]["id"], n["spec"].get("form")) for row in run["rows"][:-1] for n in row]
check(len(ids) == len(set(ids)), "no Pokemon twice on a run")
check(all(m.level == 65 and m.current_hp == m.get_max_hp() for _n, _s, m in run["partners"]), "the partners' rentals: Lv 65, full HP")
st._rent(run["offer"][0])
check(run["rental"] is not None and run["rental"].moves == run["offer"][0]["moves"], "your rental, with the table's own moves")
st._start_map()
try:
    st.dialogue_box.set_visibility(False)
    st.draw()
    _drew = st._den() is not None and getattr(st, "cam", None) is not None
except Exception as _e:   # noqa: BLE001
    _drew = repr(_e)
check(_drew is True, f"the map screen draws the painted den, the group at the start ({_drew})")
v = ml.votes(g, run)
check(len(v) == 3 and len({j for _k, j, _l in v}) >= 2, f"the partners don't all pick the same way ({[j for _k, j, _l in v]})")
check(all(line.startswith(run["partners"][k][0]) for k, _j, line in v), "each says why, by name")
# (whatever the seed: three partners agreeing are split up)
same = []
for seed in range(12):
    r2 = ml.new_run(g, None, seed=seed)
    r2["rental"] = ml.make(g, r2["offer"][0])
    if len({j for _k, j, _l in ml.votes(g, r2)}) < 2:
        same.append(seed)
check(not same, f"12 runs: the partners never all pick the same way {same}")
story.__dict__["max_lair_run"] = run
# (12-09, Shield's own lines: common/chika healevent / itemevent / pokeget, btl_std's storm)
_o = ml.options(run)[0]
ml.node(run, _o)["extra"] = "berry"
_b1 = ml.extra_lines(g, run, _o)
run["rental"].current_hp = 1
_b2 = ml.extra_lines(g, run, _o)
ml.node(run, _o)["extra"] = "backpacker"
_bp = ml.extra_lines(g, run, _o) + ml.give_item(run, ml.backpacker_items(run)[0])
ml.node(run, _o)["extra"] = None
_pt = None
for _ in range(20):
    _pt = _pt or ml.partner_takes(g, run, ml.make(g, run["offer"][2]))
check(_b1[0] == "You found some Berries lying on the ground!" and "already full" in _b1[1] and "HP was restored" in _b2[1]
      and _bp[0] == "You encountered a backpacker!" and "to hold!" in _bp[-1] and _pt and "decided to take the newly caught" in _pt
      and TrainerBattleState.RAID_STORM[3] == "The storm raging above you is growing stronger!",
      f"the game's own lines: Berries, the backpacker, a helper's swap, the storm ({_b2[1]} / {_bp[-1]} / {_pt})")

print("3) a Dynamax battle")
rc = ml.options(run)[0]
b = ml.start_battle(g, run, rc)
g.change_state(b)
check(story.player_team == [run["rental"]] and run["real"] is not None, "your rental alone on your side; your team waits")
check(len(b.raid_allies) == 3 and b.no_catch and b.facility.get("world") == "max_lair", "the partners beside you, no catch prompt, the Lair's hook")
check(b.opponent_pokemon.display_name.upper().startswith("DYNAMAX") and b.opponent_pokemon.raid_stage, "the foe is Dynamaxed")
check(b.battle_options.get("raid_kos") is run["kos"] and b._award_battle_xp() == [], "the run's knockouts; no Exp.")
b.handle_run()
check(g.current_state is b and "no way out" in " ".join(b.dialogue_box.text_lines), "no running from the den")
msgs = []
mon = story.player_team[0]
mon.current_hp = 0
check(b._raid_ko_back(mon, msgs) and run["kos"]["left"] == 3 and mon.current_hp == mon.get_max_hp(), "knocked out: back at once, 3 knockouts left")
TrainerBattleState.RAID_ALLY_HIT, _hit = 1.0, TrainerBattleState.RAID_ALLY_HIT
for _n, _s, m in b.raid_allies:
    m.current_hp = 1
from src.pokemon.mechanics import TypeAdvantage
lines = b._raid_partner_hit(b.opponent_pokemon, TypeAdvantage(g.loader.area_data.get("TYPE_CHART", {})))
TrainerBattleState.RAID_ALLY_HIT = _hit
check(run["kos"]["left"] == 2 and any("fainted" in l for l in lines), f"a partner knocked out uses one too (left {run['kos']['left']})")
check(all(m.current_hp > 0 for _n, _s, m in b.raid_allies), "and is back in the fight")
b.player_won = True
b.exit_battle()
st = g.current_state
check(story.player_team is not None and [p for p in story.player_team] == real, "your own team back after the battle")
check(isinstance(st, sml.LairState) and st.mode == "won" and len(run["caught"]) == 1, "won: the Pokemon is caught")
check(ml.node(run, rc)["done"], "the spot is done")
st._swap_yes()
check(run["rental"] is run["caught"][0], "swapped to it")

print("4) on to the legend")
for _ in range(3):
    opts = ml.options(run)
    if not opts:
        break
    rc = opts[-1]
    b = ml.start_battle(g, run, rc)
    g.change_state(b)
    b.player_won = True
    b.exit_battle()
    g.current_state._swap_no() if not ml.is_legend(run, rc) else None
check(ml.is_legend(run, rc) and run["won_legend"], "four battles down a path, the last the legend")
check(len(run["caught"]) == 4 and ml.is_legend_mon(run["caught"][-1]) and run["caught"][-1].level == 70, "four caught, the legend at Lv 70")
before = len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p])
legend = run["caught"][-1]
said = ml.keep(g, run, legend)
ml.leave(g, run, [said])
check(legend in story.player_team or legend in story.pc_pokemon, f"the one you keep is yours ({said})")
check(len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p]) == before + 1, "just the one")
check(ml.current(g) is None and type(g.current_state).__name__ == "AreaTransitionState", "back by the desk")
check(story.story_flags.get("gl_ct_adventure1") and story.inventory.get("DYNITE_ORE", 0) == 5, f"the story's first-run flag; Dynite Ore: 4 beaten + the legend ({story.inventory.get('DYNITE_ORE')})")

print("5) a lost run")
run = ml.new_run(g, None, seed=3)
ml.choose_rental(g, run, run["offer"][1])
b = ml.start_battle(g, run, ml.options(run)[0])
g.change_state(b)
run["kos"]["left"] = 1
m = story.player_team[0]
msgs = []
check(not b._raid_ko_back(m, msgs) and run["kos"]["left"] == 0, "the last knockout ends it")
b.player_won = False
b.continue_after_starter_loss()
st = g.current_state
check(isinstance(st, sml.LairState) and st.mode == "lost" and story.player_team[0] is not m, "lost: your own team back, the run's end")
st._to_end()
check(ml.current(g) is None, "nothing caught: straight out")

print("6) the Ultra Beasts, Necrozma's clue, Poipole")
flags = story.story_flags
check(not any(int(s["id"]) in ml.ULTRA for s in ml.legends(g)) and len(ml.legends(g)) == 37, "before Clue 3: legends only (37)")
flags["gl_ct_clue3"] = True
check(len(ml.legends(g)) == 47, "after it the Ultra Beasts and Necrozma join (47)")
check(ml.tip(g) == ml.NECROZMA, "Peonia's tip while the clue is open: Necrozma")
run = ml.new_run(g, None, seed=5, target=ml.NECROZMA)
check(run["rows"][-1][0]["spec"]["id"] == ml.NECROZMA, "the scientist sends you to the one you're after")
ml.choose_rental(g, run, run["offer"][0])
rc = (3, 0)
b = ml.start_battle(g, run, rc); g.change_state(b); b.player_won = False; b.continue_after_starter_loss()
check(ml.NECROZMA in ml.saved(g) and run.get("remembered"), "lost at the legend: the scientist remembers it")
run = ml.new_run(g, None, seed=6, target=ml.NECROZMA)
ml.choose_rental(g, run, run["offer"][0])
b = ml.start_battle(g, run, rc); g.change_state(b); b.player_won = True; b.exit_battle()
nec = run["caught"][-1]
said = [ml.keep(g, run, nec)] + ml.rewards(g, run)
check(flags.get("gl_ct_clue4") and story.inventory.get("ABILITY_PATCH") == 1 and story.inventory.get("BEAST_BALL", 0) >= 1, "Necrozma kept: Clue? done, an Ability Patch and a Beast Ball")
check(ml.NECROZMA not in ml.saved(g), "and it's off the scientist's list")
flags[ml.UBS] = 4
run = ml.new_run(g, None, seed=7, target=794)
ml.choose_rental(g, run, run["offer"][0])
b = ml.start_battle(g, run, rc); g.change_state(b); b.player_won = True; b.exit_battle()
n_before = len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p])
said = [ml.keep(g, run, run["caught"][-1])] + ml.rewards(g, run)
check(flags.get("max_lair_poipole") and n_before + 2 == len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p]),
      f"the fifth Ultra Beast: Poipole Lv 20 too ({said[-1]})")
story.inventory["DYNITE_ORE"] = 3
check("PREMIER BALL" in ml.buy(g, "PREMIER_BALL", 1).upper() and story.inventory["DYNITE_ORE"] == 2, "the ore trade")
check("need" in ml.buy(g, "ABILITY_PATCH", 200), "...not without the ore")
_had = story.inventory["PREMIER_BALL"]; story.inventory["PREMIER_BALL"] = story.MAX_ITEMS
check("can't hold" in ml.buy(g, "PREMIER_BALL", 1) and story.inventory["DYNITE_ORE"] == 2, "...a full Bag: the ore stays yours")
story.inventory["PREMIER_BALL"] = _had

print("7) Peony's daily battle")
said = []
S = type("S", (), {"game": g, "show_message": lambda self, l, callback=None: said.extend(l)})()
ml.peony(S, said.extend)
st = g.current_state
b = getattr(st, "next_state", None) or st
check(type(b).__name__ in ("TrainerBattleState", "TrainerIntroState") or hasattr(b, "opponent_team"), f"Peony battles you ({type(st).__name__})")
check([p.id for p in (getattr(b, "opponent_team", None) or [])] == [863, 437, 212, 306, 879], "his five Steel types")
said.clear(); ml.peony(S, said.extend)
check(any("tomorrow" in l for l in said), "once a day")
story.player_team = real

print("8) the Ability Patch and Capsule")
from src.pokemon import items as itemlib, abilities as ablib
from src.states.systems import BagState
pika = mk(25); pika.ability_slot = 0
bag = BagState(g, g.current_state)
check(bag.usable("ABILITY_PATCH") and bag.usable("ABILITY_CAPSULE"), "both can be used from the Bag")
check(bool(itemlib.describe("ABILITY_PATCH")) and bool(itemlib.describe("DYNITE_ORE")), "the Patch and Dynite Ore have their text")
story.player_team = [pika]
story.inventory["ABILITY_PATCH"] = 1
bag.on_pokemon_select_ability(0, "ABILITY_PATCH")
check(pika.ability_slot == ablib.HIDDEN_SLOT and ablib.ability(g, pika) == ablib.species(g, 25)["hidden"]
      and not story.inventory.get("ABILITY_PATCH"), f"the Patch: Pikachu's hidden Ability ({ablib.ability(g, pika)}), the Patch used up")
check(not itemlib.use_ability_item(g, pika, "ABILITY_PATCH")[0], "...not again on a hidden one")
check(not itemlib.use_ability_item(g, pika, "ABILITY_CAPSULE")[0], "the Capsule doesn't touch a hidden Ability")
check(not itemlib.use_ability_item(g, mk(25), "ABILITY_CAPSULE")[0] if len(ablib.species(g, 25).get("abilities") or []) < 2 else True, "...nor one with a single usual Ability")
lax = mk(143); lax.ability_slot = 0
ok, line = itemlib.use_ability_item(g, lax, "ABILITY_CAPSULE")
check(ok and lax.ability_slot == 1, f"the Capsule: Snorlax's other usual Ability ({line})")

print("9) Max Honey; the Rusted Sword and Shield")
pika = mk(25); pika.current_hp = 0
ok, _l = itemlib.medicine_effect("MAX_HONEY", pika)
check(ok and pika.current_hp == pika.get_max_hp(), "Max Honey: revived with all its HP")
check(itemlib.holdable("RUSTED_SWORD") and itemlib.holdable("RUSTED_SHIELD"), "the Rusted Sword and Shield can be held")
for pid, item, move, kinds in ((888, "RUSTED_SWORD", "BEHEMOTH-BLADE", ["FAIRY", "STEEL"]), (889, "RUSTED_SHIELD", "BEHEMOTH-BASH", ["FIGHTING", "STEEL"])):
    z = mk(pid); z.level = 70; z.moves = ["IRON-HEAD", "CRUNCH"]; z.current_hp = z.get_max_hp(); z.held_item = item
    story.inventory[item] = 1
    atk = z.stat_value("ATTACK")
    story.player_team = [z]
    b = WildBattleState(g, mk(143), story.current_area_key)
    g.change_state(b)
    seen = drive(b, 400)
    check(z.types == kinds and z.moves[0] == move and z.stat_value("ATTACK") > atk and any("Crowned" in l for l in seen),
          f"{z.display_name}: {kinds}, {move}, Attack {atk} -> {z.stat_value('ATTACK')}")
    check(os.path.exists(os.path.join(g.assets.mega_sprites_dir, f"{pid}_crowned.png")), "  with its own picture")
    b.player_won = True; b.exit_battle()
    check(z.types != kinds and z.moves[0] == "IRON-HEAD" and z.stat_value("ATTACK") == atk and z.held_item == item,
          f"  itself again after the battle, still holding the {item.replace('_', ' ').title()}")
z = mk(888); z.moves = ["IRON-HEAD"]
story.player_team = [z]
b = WildBattleState(g, mk(143), story.current_area_key); g.change_state(b); drive(b, 200)
check(z.types == ["FAIRY"] and z.moves == ["IRON-HEAD"], "Zacian holding nothing: its Hero form")
b.player_won = True; b.exit_battle()

print("10) Catching Charm, Max Mushrooms, Terrain Extender")
from src.pokemon import catching
story.inventory.pop("CATCHING_CHARM", None)
g.data.data.setdefault("pokedex", {}).update({f"cc{i}": {"id": i} for i in range(1, 200)})
base = catching.crit_multiplier(g)
story.inventory["CATCHING_CHARM"] = 1
check(base > 0 and catching.crit_multiplier(g) == 2 * base, f"Catching Charm: critical captures twice as likely ({base} -> {catching.crit_multiplier(g)})")
story.inventory.pop("CATCHING_CHARM", None)
char, pika = mk(6), mk(25)
story.inventory["MAX_MUSHROOMS"] = 4
story.player_team = [char, pika]
from src.world import galar_dynamax as _gdx   # (G12 12-15: Honey cooks it at the Master Dojo, not the Bag)
_gdx.cook(g, pika)
check(not pika.gmax_factor and story.inventory["MAX_MUSHROOMS"] == 4, "Max Soup: not for Pikachu (its G-Max came another way)")
_gdx.cook(g, char)
check(char.gmax_factor and story.inventory["MAX_MUSHROOMS"] == 1, "Max Soup: Charizard gains the Gigantamax Factor, three Max Mushrooms used")
check(not _gdx.cook(g, mk(9))[0], "...and it takes three")
check(itemlib.holdable("TERRAIN_EXTENDER") and itemlib.holdable("ELECTRIC_SEED"), "the Terrain Extender and terrain seeds can be held")
user = mk(25); user.moves = ["ELECTRIC-TERRAIN"]
story.player_team = [user]
b = WildBattleState(g, mk(143), story.current_area_key); g.change_state(b); drive(b, 200)
b.field().pop("terrain", None)
b.set_terrain("electric", user)
check(b.field()["terrain"] == ("electric", 5), "a terrain: 5 turns")
b.field().pop("terrain", None)
user.held_item = "TERRAIN_EXTENDER"
b.set_terrain("electric", user)
check(b.field()["terrain"] == ("electric", 8), "with a Terrain Extender: 8 turns")
b.player_won = True; b.exit_battle()
print("11) Dynamax and Gigantamax in battle")
from src.pokemon import dynamax as dmx, moves as movelib
check(dmx.max_power(90, "FIRE") == 130 and dmx.max_power(120, "FIGHTING") == 95 and dmx.max_power(40, "NORMAL") == 90
      and dmx.max_power(150, "WATER") == 150, "Max Move power from the move's own (90 -> 130; Fighting 120 -> 95)")
char = mk(6); char.level = 50; char.gmax_factor = True; char.moves = ["FLAMETHROWER", "AIR-SLASH", "GROWL", "SURF"]
char.current_hp = char.get_max_hp() // 2
story.player_team = [char]
story.inventory.pop(dmx.BAND, None)
b = WildBattleState(g, mk(143), story.current_area_key); g.change_state(b); drive(b, 200)
check(not b.dynamax_option(), "no Dynamax Band: no button")
story.inventory[dmx.BAND] = 1
check(not b.dynamax_option(), "a wild Pokemon on a route isn't a Power Spot: no button")
b.battle_options["power_spot"] = True
check(b.dynamax_option() and b.dynamax_button()[0][0] == "G-MAX", "at a Power Spot with the band: the G-MAX button (Gigantamax Factor)")
hp, mx, img = b.player_hp, b.player_max_hp, char.back_image
b.phase = "MENU"
b.activate_dynamax()
check(char.__dict__.get("_dynamax") == "gmax" and b.player_max_hp == int(1.5 * mx) and abs(b.player_hp - 1.5 * hp) <= 1,   # (G12: Dynamax Level 0, +50%)
      f"Charizard Gigantamaxes: HP {hp}/{mx} -> {b.player_hp}/{b.player_max_hp}")
check(char.back_image is not img, "  in its G-Max form's picture")
check(not b.dynamax_option(), "  once a battle")
fl = movelib.info(g, "FLAMETHROWER")
gd, gname = b.max_convert(char, "FLAMETHROWER", fl)
ad, aname = b.max_convert(char, "AIR-SLASH", movelib.info(g, "AIR-SLASH"))
sd, sname = b.max_convert(char, "GROWL", movelib.info(g, "GROWL"))
check(gname == "G-MAX-WILDFIRE" and gd["power"] == 130 and gd["accuracy"] is None, f"Flamethrower -> G-Max Wildfire, 130 ({gname}, {gd['power']})")
check(aname == "MAX-AIRSTREAM" and ad["flinch"] == 0, "Air Slash -> Max Airstream, no flinch")
check(sname == "MAX-GUARD" and sd["priority"] == 4, "Growl -> Max Guard")
foe = b.opponent_pokemon
before = b.opponent_hp
_dmg, lines, _e = b._use_move(char, foe, "FLAMETHROWER", "CHARIZARD", "Foe SNORLAX", b.opp_max_hp, b.opponent_hp)
check(any("G-Max Wildfire" in l for l in lines) and _dmg > 0 and b.side(foe).get("gmax_chip"),
      f"used in battle: G-Max Wildfire hits and sets its fire ({lines[:3]})")
b.vol(char)["last_move"] = None
sd2, _n = b.max_convert(char, "SURF", movelib.info(g, "SURF"))
b.weather = None
check(any("rain" in l.lower() for l in b.max_after_hit(char, foe, sd2)) and b.weather == "RAIN", "Surf -> Max Geyser: rain")
before = b.opponent_hp
end = b.dynamax_end_of_turn()
check(b.opponent_hp < before and any("Wildfire" in l for l in end), "G-Max Wildfire burns the foe at the turn's end")
b._flinched = {id(char)}
check(not b._status_stops(char, "CHARIZARD")[0], "a Dynamax Pokemon can't flinch")
b.turn_count = b._dmax()["player"]["start"] + 3
end = b.dynamax_end_of_turn()
check(not char.__dict__.get("_dynamax") and char.back_image is img and b.player_max_hp == mx and b.player_hp <= mx
      and any("normal size" in l for l in end), f"three turns: back to normal ({b.player_hp}/{b.player_max_hp})")
b.trainer_class = "GYM_LEADER"; b.opponent_team = [foe]
fl = b.foe_dynamax_on_entry(foe)
check(foe.__dict__.get("_dynamax") == "gmax" and b.opp_max_hp == 2 * foe.get_max_hp() // 2 and any("Gigantamax" in l for l in fl),
      "a Gym Leader's last Pokemon Gigantamaxes (Snorlax)")
gd, gname = b.max_convert(foe, "BODY-SLAM", movelib.info(g, "BODY-SLAM"))
check(gname == "G-MAX-REPLENISH", "  and uses its G-Max Move")
b.player_won = True; b.exit_battle()
check(not foe.__dict__.get("_dynamax") and not char.__dict__.get("_dynamax") and char.current_hp <= char.get_max_hp(),
      "everyone their own size after the battle")
print("12) Dynamax in a Double Battle (Raihan's Gym)")
from src.states.overworld import common as _common
from src.states.battle_double import DoubleBattleState


def _click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        left = g.ui_manager.unconsumed([pygame.event.Event(kind, button=1, pos=pos)])
        if left:
            g.current_state.handle_events(left)


DLOG = []


def _run(b, frames=3000):
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            DLOG.extend(box.text_lines)
            _click(box.rect.center)
        st.update()
        if st is b and b.phase == "MENU" and not b.dialogue_box.visible:
            return True
        if st is not b and type(st).__name__ != "TrainerIntroState":
            return False
    return False


def _fight(b, move, target=None):
    _click(b.action_menu.buttons[0].rect.center)
    btns = b.move_buttons[:-1]   # (by its name, else its place: a Dynamax Pokemon's list shows Max Moves)
    btn = next((x for x in btns if x.text == move.replace("-", " ")), None) or btns[b.player_pokemon.moves.index(move)]
    _click(btn.rect.center)
    names = []
    if b.phase == "TARGET_SELECT":
        names = [x.text for x in b._target_buttons]
        _click(next((x for x in b._target_buttons if x.text == target), b._target_buttons[0]).rect.center)
    b.math_ui.on_click(b.options.index(b.correct_ans))
    for _ in range(80):
        b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break
    return names


story.current_area_key = "HAMMERLOCKE"
story.level_cap_mode = "NONE"
char = mk(6); char.level = 80; char.gmax_factor = True; char.moves = ["HEAT-WAVE", "AIR-SLASH", "PROTECT"]
char.current_hp = char.get_max_hp()
mate = mk(143); mate.level = 80; mate.moves = ["PROTECT", "BODY-SLAM"]; mate.current_hp = mate.get_max_hp()
story.player_team = [char, mate]
story.inventory[dmx.BAND] = 1
_rai = dict(g.loader.area_data["STORY_PROGRESSION"]["HAMMERLOCKE"]["gym"]["leader"])
intro = _common._start_event_battle(g, "HAMMERLOCKE", _rai, "gl_dmax_check")
b = intro.next_state
check(isinstance(b, DoubleBattleState), f"Raihan's Gym is a Double Battle ({type(b).__name__})")
g.change_state(intro)
for _ in range(800):
    st = g.current_state
    if st is b:
        break
    if st.dialogue_box.visible and not st.dialogue_box.is_finished:
        st.dialogue_box.advance()
    st.update()
_run(b)
check(b.phase == "MENU" and b.player_pokemon is char and [x[0] for x in b.dynamax_button()] == ["G-MAX"],
      "Charizard's turn to pick: the G-MAX button")
full = char.get_max_hp()
b.activate_dynamax(); _run(b)
check(char.__dict__.get("_dynamax") == "gmax" and char.current_hp == int(1.5 * full), f"it Gigantamaxes: {full} -> {char.current_hp} HP")   # (Level 0)
_click(b.action_menu.buttons[0].rect.center)
cards = [(x.text, getattr(x, "detail", None)) for x in b.move_buttons[:-1]]
check([c[0] for c in cards] == ["G-MAX WILDFIRE", "MAX AIRSTREAM", "MAX GUARD"], f"the move list shows its Max Moves ({cards})")
_click(b.move_buttons[-1].rect.center)   # (BACK)
import random as _random
_random.seed(1207)   # (the turns' rolls the same every run)


def _topup():
    """Raihan's Gigalith can knock out even a Dynamax Charizard: full HP before each turn, so it lasts the three turns
    the check counts (Checks 12-07: 0/217 in 1 run of 5)."""
    for m in (char, mate):
        m.current_hp = m.get_max_hp()
        m.status = None
        if b.player_pokemon is m:   # (the battle's own mirror of the one it's pointed at)
            b.player_max_hp, b.player_hp = m.get_max_hp(), m.current_hp


_topup()
names = _fight(b, "HEAT-WAVE")
check(len(names) >= 2, f"Heat Wave (a move that hits both) as G-Max Wildfire asks which foe ({names})")
_run(b)
check(b.player_pokemon is mate and not b.dynamax_option(), "Snorlax's turn: no button (once a battle)")
DLOG.clear()
_fight(b, "PROTECT")
_run(b)
used = [l for l in DLOG if "G-Max Wildfire" in l or "Max Wildfire" in l]
check(any("USED G-Max Wildfire" in l for l in DLOG) and any("caught in G-Max Wildfire" in l for l in DLOG),
      f"the turn: G-Max Wildfire hits one foe and sets the fire ({used[:2]})")
for _ in range(2):
    if b.phase != "MENU":
        break
    _topup()
    _fight(b, "AIR-SLASH") if b.player_pokemon is char else _fight(b, "PROTECT")
    _run(b)
    if b.player_pokemon is mate and b.phase == "MENU":
        _fight(b, "PROTECT"); _run(b)
check(not char.__dict__.get("_dynamax") and 0 <= char.current_hp <= full and any("normal size" in l for l in DLOG),
      f"three turns: back to its normal size ({char.current_hp}/{full})")
dura = b.opponent_team[-1]
if not b._gimmicks().get("dmax_used", {}).get("opponent"):   # (not out yet: send it in)
    b._switch_in("opponent", 0, dura); _run(b)
check(b._gimmicks().get("dmax_used", {}).get("opponent") and any("DURALUDON Gigantamaxed" in l for l in DLOG + b._form_msgs)
      or dura.__dict__.get("_dynamax") == "gmax", f"Raihan's last, {dura.display_name}, Gigantamaxes")
b.player_won = True; b.exit_battle()
check(not dura.__dict__.get("_dynamax") and not char.__dict__.get("_dynamax"), "everyone their own size after it")
story.story_flags.pop("gl_dmax_check", None)
from src.world import battle_bg as _bbg
_pic = str(_bbg.pick(g, ml.AREA, trainer=True) or "")
check(_pic.endswith("a_btl72_d0901.jpg"), f"the Lair's battles on Shield's own Max Lair stage, btl72_d0901 (12-09) ({_pic[-20:]})")
story.player_team = real
print(f"##### {len(fails)} failures")
