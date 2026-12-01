# Alola batch 19, the battle side (12-01): species Z-Moves, Lycanroc's Midnight / Dusk forms, Alola's ribbons, the Battle
# Tree's Super courses and Rada. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b19_battle
import datetime
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
TM = json.load(open("assets/town_maps.json", encoding="utf-8"))
from src.pokemon import zpower, moves as movelib, evolution
from src.world import alola_ribbons as AR, frontier as FR, battle_tree as BT, game_clock


def opts(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def all_opts():
    for m in TM.values():
        for a in [m] + list((m.get("rooms") or {}).values()):
            if isinstance(a, dict):
                for c in opts(a.get("people") or []):
                    if isinstance(c.get("event"), dict):
                        yield c


print("1) species Z-Crystals")
_given = {k for c in all_opts() for k in ((c.get("event") or {}).get("gift_item") or {}) if k.endswith("IUM_Z")}
_given |= {"LYCANIUM_Z"}   # (Hau's reward in Malie: story_events)
_own = _given - set(zpower.CRYSTAL.values())
check(_own and _own <= set(zpower.SPECIES_Z), f"every species crystal Alola hands out is built ({sorted(_own - set(zpower.SPECIES_Z))} missing)")
check(all(zpower.is_crystal(c) and c in zpower.KEY_ITEMS and c in zpower.ITEM_TEXT for c in zpower.SPECIES_Z),
      "each one: a Z-Crystal, a key item, its own Bag text")
check(all(movelib.info(g, row[1]) for row in zpower.SPECIES_Z.values()), "each one's move is in the game")
check(zpower.SPECIES_Z["PIKANIUM_Z"][1:4] == ("VOLT-TACKLE", "Catastropika", 210), "the Pikanium Z: Volt Tackle -> Catastropika, 210")

story.current_area_key = "ALOLA_ROUTE_1"
story.inventory["Z_RING"] = 1


def zbattle(pid, item, move, foe_id=19, level=50):
    b = battle("ALOLA_ROUTE_1", pid, foe_id)
    mon, foe = b.player_pokemon, b.opponent_pokemon
    mon.level = foe.level = level
    mon.current_hp, foe.current_hp = mon.get_max_hp(), foe.get_max_hp()
    mon.held_item = item
    mon.moves = [move, "TACKLE"]
    b._answer_mode = None
    b._gimmicks()["z_armed"].add(id(mon))
    return b, mon, foe


def use(b, mon, foe, move):
    return b._use_move(mon, foe, move, "MON", "Foe", b._max_hp(foe), b._hp(foe))


b, mon, foe = zbattle(25, "PIKANIUM_Z", "VOLT-TACKLE")
b._gimmicks()["z_armed"].discard(id(mon))
check(b.z_option() and b._z_moves_for(mon) == ["VOLT-TACKLE"], f"a Pikachu with the Pikanium Z and Volt Tackle: the Z-MOVE button ({b._z_moves_for(mon)})")
b._gimmicks()["z_armed"].add(id(mon))
zd, zl = b.z_convert(mon, "VOLT-TACKLE", movelib.info(g, "VOLT-TACKLE"), foe)
check(zd.get("power") == 210 and zd.get("_z_name") == "Catastropika" and "CATASTROPIKA!" in zl and not zd.get("drain"),
      f"Volt Tackle becomes Catastropika (210, no recoil) ({zd.get('power')}, {zl[-1:]})")
b, mon, foe = zbattle(26, "PIKANIUM_Z", "VOLT-TACKLE")
b._gimmicks()["z_armed"].clear()
check(not b._z_moves_for(mon), "a Raichu holding it: nothing (only Pikachu)")

b, mon, foe = zbattle(133, "EEVIUM_Z", "LAST-RESORT")
dmg, lines, _e = use(b, mon, foe, "LAST-RESORT")
st = b.stages(mon)
check(dmg == 0 and all(st.get(s) == 2 for s in ("ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")) and any("EXTREME EVOBOOST" in l for l in lines),
      f"Extreme Evoboost: no hit, +2 to each stat ({st})")

b, mon, foe = zbattle(785, "TAPUNIUM_Z", "NATURES-MADNESS")
hp = b._hp(foe)
dmg, lines, _e = use(b, mon, foe, "NATURES-MADNESS")
check(dmg == max(1, hp * 3 // 4) and any("GUARDIAN OF ALOLA" in l for l in lines), f"Guardian of Alola: 3/4 of the foe's HP ({dmg} of {hp})")

b, mon, foe = zbattle(2003, "ALORAICHIUM_Z", "THUNDERBOLT", foe_id=143, level=20)
foe.level = 90; foe.current_hp = foe.get_max_hp()
dmg, lines, _e = use(b, mon, foe, "THUNDERBOLT")
check(any("STOKED SPARKSURFER" in l for l in lines) and getattr(foe, "status", None) == "paralysis",
      f"Alolan Raichu: Stoked Sparksurfer, the foe paralyzed ({getattr(foe, 'status', None)})")

b, mon, foe = zbattle(143, "SNORLIUM_Z", "GIGA-IMPACT", foe_id=143, level=60)
use(b, mon, foe, "GIGA-IMPACT")
check(id(mon) not in (b.__dict__.get("_recharging") or set()), "Pulverizing Pancake: no turn to recharge")

b, mon, foe = zbattle(745, "LYCANIUM_Z", "STONE-EDGE", foe_id=143, level=60)
b.set_terrain("electric")
use(b, mon, foe, "STONE-EDGE")
check(b.terrain() is None, "Splintered Stormshards ends the terrain")
b, mon, foe = zbattle(151, "MEWNIUM_Z", "PSYCHIC", foe_id=143, level=60)
use(b, mon, foe, "PSYCHIC")
check(b.terrain() == "psychic", "Genesis Supernova leaves Psychic Terrain")
b, mon, foe = zbattle(784, "KOMMONIUM_Z", "CLANGING-SCALES", foe_id=143, level=60)
use(b, mon, foe, "CLANGING-SCALES")
check(b.stages(mon).get("SPEED") == 1 and b.stages(mon).get("DEFENSE") == 1, f"Clangorous Soulblaze: +1 to each of its stats ({b.stages(mon)})")
b, mon, foe = zbattle(724, "DECIDIUM_Z", "LEAF-BLADE")
check(not b._z_moves_for(mon), "Decidueye's crystal only works on Spirit Shackle")

print("2) Lycanroc's Midnight and Dusk forms")
fm = g.loader.area_data.get("FORM_MAP", {})
sd = json.load(open("assets/species_data.json", encoding="utf-8"))
check(fm.get("7044", {}).get("form") == "midnight" and sd.get("7044", {}).get("form_of") == 745 and sd["7044"]["hidden"] == "NOGUARD",
      "Midnight Lycanroc: form 7044 (FORM_MAP, species_data's abilities)")
_raw = g.loader.fetch_specific(745, form="midnight")
check(_raw.get("form") == "midnight" and _raw.get("img") and (_raw.get("stats") or {}).get("HP") == 85,
      f"fetched by form: its sprite and its own stats ({(_raw.get('stats') or {}).get('HP')})")
check(os.path.isfile("assets/sprites/pokemon/altform/745_midnight.png") and os.path.isfile("assets/dungeon/followers/745_midnight.png"),
      "its battle sprite and its walking sheet")
_real_now = game_clock.now


def at(hour):
    game_clock.now = lambda h=hour: datetime.datetime(2026, 12, 1, h, 30)


story.player_team = [mk(744)]
rr = story.player_team[0]
rr.level, rr.evo_due, rr.caught_level = 25, True, 10
at(12); day = evolution.ready_evolutions(g, rr)
at(22); night = evolution.ready_evolutions(g, rr)
at(17); dusk_plain = evolution.ready_evolutions(g, rr)
ot = mk(7006); ot.level, ot.evo_due, ot.caught_level = 25, True, 10
at(17); dusk = evolution.ready_evolutions(g, ot, [ot])
at(12); ot_day = evolution.ready_evolutions(g, ot, [ot])
game_clock.now = _real_now
check(day == ["LYCANROC"] and night == ["LYCANROC_MIDNIGHT"] and dusk_plain == ["LYCANROC"],
      f"Rockruff: Midday by day, Midnight by night ({day}, {night}, {dusk_plain})")
check(dusk == ["LYCANROC_DUSK"] and ot_day == ["LYCANROC"], f"Own Tempo Rockruff: Dusk from 5 to 6 PM, else Midday ({dusk}, {ot_day})")
_ol = [c["event"]["battle"] for c in all_opts() if "Olivia" in str(((c.get("event") or {}).get("battle") or {}).get("name", ""))
       and set(c["event"]["battle"].get("team") or []) & {745, 7007, 7044}]
check(len(_ol) >= 2 and all(7044 in t["team"] and 745 not in t["team"] for t in _ol), f"Olivia's Lycanroc is Midnight ({[t['team'] for t in _ol]})")
from src.world import alola_title_data as _atd
check(_atd.ELITE_FOUR["olivia"]["team"][-1] == 7044, "and in her rematch")
_ad = g.loader.area_data
check(_ad.get("VAST_PONI_CANYON_NIGHT_PERCENTAGES", {}).get("7044") and "7007" not in _ad.get("VAST_PONI_CANYON_NIGHT_PERCENTAGES", {}),
      "Vast Poni Canyon's night Lycanroc: Midnight (Ultra Moon's form 1)")

print("3) ribbons")
p = mk(25); p.level, p.caught_level = 20, None
rec = story._pokemon_record(p)
check(rec.get("met_level") == 20 and p.met_level == 20, "an unrecorded met level: its level now, kept from then on")
p.level = 55
check(story._pokemon_record(p).get("met_level") == 20, "and saved as it was")
q = mk(25); story._apply_record(q, dict(rec, met_level=None), "normal")
check(q.met_level is None and story._load_pokemon(rec, g.loader).met_level == 20, "old saves load with none; new ones keep it")
_hl = TM["HANO_GRAND_RESORT"]["rooms"]["lobby"]
_br = [c for c in opts(_hl["people"]) if c.get("text") == "Pokemon Breeder"]
check(_br and _br[0]["event"].get("world") == "alola_ribbons" and _br[0]["event"].get("breeder"), "the Hano Grand Resort's Breeder gives it")
_cc = [c for c in opts(TM["MALIE_CITY"]["rooms"]["community"]["people"]) if (c.get("event") or {}).get("best_friends")]
check(len(_cc) == 1, "the girl in Malie's community center")


class _S:
    game = g


out = []
young = mk(25); young.level, young.met_level = 30, 10
story.player_team = [young]
AR.event(_S(), {"breeder": True}, [], lambda l: out.extend(l))
check("FOOTPRINT" not in young.ribbons and "20 levels" in " ".join(out), f"20 levels grown: not yet ({out[-1:]})")
young.level = 40
st = town("HANO_GRAND_RESORT", next((x, y) for y, r in enumerate(_hl["art"]) for x, c in enumerate(r) if c == "."), room="lobby")
_ok = talk(st, "Pokemon Breeder")
check(_ok and "FOOTPRINT" in young.ribbons and "Footprint Ribbon" in heard(), f"30 levels: the Footprint Ribbon ({heard()[-90:]})")
young.affection, young.friendship = 120, 100
out.clear(); AR.event(_S(), {"best_friends": True}, [], lambda l: out.extend(l))
check("BEST_FRIENDS" not in young.ribbons, "not yet best friends: no ribbon")
young.affection = 255
out.clear(); AR.event(_S(), {"best_friends": True}, [], lambda l: out.extend(l))
check("BEST_FRIENDS" in young.ribbons and "Best Friends Ribbon" in " ".join(out), "the most affection: the Best Friends Ribbon")
from src.states.systems.summary import PokemonDetailState
try:
    _sm = PokemonDetailState(g, young, g.current_state, roster=[young]); _sm.draw(); _ok = True
except Exception as e:
    _ok = str(e)
check(_ok is True, f"the Summary shows its ribbons ({_ok})")

from src.states.hall_of_fame import HallOfFameState
story.story_flags.pop("al_champion_ribbon", None)
story.player_team = [young, mk(724)]
_got = []
HallOfFameState(g, "ALOLA", lambda s: _got.extend(s), call=False)
check(not any("ALOLA_CHAMPION" in p.ribbons for p in story.player_team), "a title defense's entry: no Champion Ribbon")
_h = HallOfFameState(g, "ALOLA", lambda s: _got.extend(s))
_h.then([])
check(all("ALOLA_CHAMPION" in p.ribbons for p in story.player_team) and story.story_flags.get("al_champion_ribbon")
      and any("Alola Champion Ribbon" in l for l in _got), "first time Champion: the team's Alola Champion Ribbon")
story.player_team.append(mk(25))
HallOfFameState(g, "ALOLA", lambda s: None)
check("ALOLA_CHAMPION" not in story.player_team[-1].ribbons, "only the first time")

print("4) the Battle Tree: Super courses, its ribbons, Rada")
for _k in [k for k in story.story_flags if k.startswith("frontier_tree") or k.startswith("al_tree_")]:
    story.story_flags.pop(_k, None)
story.story_flags.update(beat_alola_champion=True, al_tree_met=True)
story.player_team = [mk(724), mk(745), mk(784)]
for _p in story.player_team:
    _p.level = 70; _p.current_hp = _p.get_max_hp()
check(set(FR.SUPER.values()) <= FR.TREE and "tree_double_super" in FR.DOUBLES and FR.goal(g, "tree_super") == FR.SUPER_WINS
      and not FR.super_open(g, "tree"), "frontier.py: the three Super courses, shut at first")
story.story_flags["frontier_tree_wins"] = FR.goal(g, "tree")
_l = FR.after_battle(g, "tree", True)
check(FR.super_open(g, "tree") and all("BATTLE_TREE_GREAT" in p.ribbons for p in story.player_team)
      and any("Super Single" in l for l in _l) and any("Great Ribbon" in l for l in _l), f"Red beaten: the Great Ribbon, Super Singles open ({_l[2:]})")
story.story_flags["frontier_tree_super_wins"] = FR.goal(g, "tree_super")
_b = FR.next_trainer(g, "tree_super")
check(_b["team"] == FR.BRAINS["tree"][3] and _b["is_boss_battle"], "a Super course's Legend: his second team")
_l = FR.after_battle(g, "tree_super", True)
check(all("BATTLE_TREE_MASTER" in p.ribbons for p in story.player_team) and any("Master Ribbon" in l for l in _l), "Red beaten in a Super course: the Master Ribbon")

from src.states.systems.pick_list import PickListState as _PL
_BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")
from src.world import seasons as _sea
story.story_flags["last_season"] = _sea.current_season()
st = town("BATTLE_TREE", (20, 20))
_ok = talk(st, "Single Battles")
_pick = until(("PickListState",), 300)
_vals = [v for _l2, v in getattr(_pick, "choices", [])]
check(_ok and isinstance(_pick, _PL) and _vals == ["tree", "tree_super"], f"the counter asks: normal or Super ({_vals})")
if isinstance(_pick, _PL):
    _pick.pick("tree_super")
cur = until(_BATTLES, 600)
_bb = getattr(cur, "next_state", None) or cur
check(getattr(_bb, "frontier", None) == "tree_super", f"a Super Single Battle ({type(cur).__name__}, {getattr(_bb, 'frontier', None)})")
if type(cur).__name__ in _BATTLES:
    win(cur)
settle(200)
check(FR.wins(g, "tree_super") == 1 and FR.wins(g, "tree") == 0, "its own streak")

_sc = BT.scouted(g)
check(_sc[0]["key"] == "Rada" and _sc[0]["team"] == [689, 701] and _sc[0]["movesets"]["701"][0] == "ACROBATICS",
      "Rada first on the partner list: Barbaracle and Hawlucha (the Tree's first two sets)")
story.story_flags[BT.PARTNER] = {"key": "Rada"}
check(BT.partner_info(g)["name"] == "Pokemon Breeder Rada", "picked as your partner")
story.story_flags["frontier_tree_multi_super_wins"] = FR.goal(g, "tree_multi_super")
_lg = BT.next_multi(g, "tree_multi_super")
check(_lg["team"] == BT.LEGEND_PAIRS["Red"][1] and _lg["battle_options"]["second_trainer"]["team"] == BT.LEGEND_PAIRS["Blue"][1],
      "the Super Multi's end: Red and Blue's second pairs")
check(any(c.get("text") == "Pokemon Breeder Rada" for c in opts(TM["BATTLE_TREE"]["people"])), "Rada stands by the Multi counter")

print(f"\n##### {len(fails)} failures")
