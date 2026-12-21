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
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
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
sd = json.load(open("assets/data/species_data.json", encoding="utf-8"))
check(fm.get("7044", {}).get("form") == "midnight" and sd.get("7044", {}).get("form_of") == 745 and sd["7044"]["hidden"] == "NOGUARD",
      "Midnight Lycanroc: form 7044 (FORM_MAP, species_data's abilities)")
_raw = g.loader.fetch_specific(745, form="midnight")
check(_raw.get("form") == "midnight" and _raw.get("img") and (_raw.get("stats") or {}).get("HP") == 85,
      f"fetched by form: its sprite and its own stats ({(_raw.get('stats') or {}).get('HP')})")
check(os.path.isfile("assets/graphics/sprites/pokemon/altform/745_midnight.png") and os.path.isfile("assets/graphics/dungeon/followers/745_midnight.png"),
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
story.story_flags.update(beat_alola_champion=True, move_offer_alola=True, al_tree_met=True)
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

print("5) the walkthrough's gaps (12-01): species crystals' givers, Dusk Lycanroc, Necrozma's fusions, caught level")
_hand = {k for c in all_opts() for k in list(((c.get("event") or {}).get("gift_item") or {}))
         + list((((c.get("event") or {}).get("battle") or {}).get("rewards") or {}))}
_hand |= {"LYCANIUM_Z"}   # (Hau's reward in Malie: story_events)
check(set(zpower.SPECIES_Z) <= _hand, f"every species Z-Crystal is handed out somewhere ({sorted(set(zpower.SPECIES_Z) - _hand)} not)")
_gent = opts(TM["HEAHEA_CITY"]["rooms"]["hotel_128"]["people"])
_want = {list(c["event"]["gift_item"])[0]: c["condition"][0] for c in _gent if (c.get("event") or {}).get("gift_item")}
check(_want == {"SNORLIUM_Z": "world:alola_side:has_mon:143", "MEWNIUM_Z": "world:alola_side:has_mon:151",
                "MARSHADIUM_Z": "world:alola_side:has_mon:802"},
      "the Tide Song Hotel's 3F Gentleman (first room left of the lift): Snorlium / Mewnium / Marshadium Z for showing the Pokemon")
_vet = [c for c in opts(TM["SEAFOLK_VILLAGE"]["rooms"]["steelix"]["people"]) if (c.get("event") or {}).get("gift_item") == {"ALORAICHIUM_Z": 1}]
check(len(_vet) == 1 and _vet[0]["condition"][0] == "world:alola_side:has_mon:26:alolan", "the Steelix ship's Veteran: Aloraichium Z for an Alolan Raichu")
story.player_team = [mk(26)]
_no = story.special_condition("world:alola_side:has_mon:26:alolan")
story.player_team = [mk(2003)]
_yes = story.special_condition("world:alola_side:has_mon:26:alolan") and story.special_condition("world:alola_side:has_mon:26")
check(_yes and not _no, f"has_mon: an Alolan Raichu counts, a Kanto one doesn't ({_yes}, {_no})")
check(any((c.get("event") or {}).get("gift_item") == {"KOMMONIUM_Z": 1} for c in opts(TM["PONI_PLAINS"]["rooms"]["grotto"]["people"])),
      "the Kommonium Z on the Plains Grotto's pedestal")
_mim = [c for c in opts(TM["THRIFTY_MEGAMART"]["rooms"]["back_room"]["people"]) if (c.get("event") or {}).get("gift_item") == {"MIMIKIUM_Z": 1}]
check(len(_mim) == 1 and {"al_nanu_grand_trial", "time:night"} <= set(_mim[0]["condition"]),
      "the Mimikium Z: the Megamart's back room, at night, after Nanu's grand trial")

_dl = [(k, r) for k, m in TM.items() for r in [m] + list((m.get("rooms") or {}).values())
       if isinstance(r, dict) and any(c.get("text") == "Deliveryman" for c in opts(r.get("people") or []))]
_heal = [r for m in TM.values() for r in [m] + list((m.get("rooms") or {}).values())
         if isinstance(r, dict) and any(c.get("action") == "HEAL" and c.get("_look") == "sheet:al_nurse.png" for c in opts(r.get("people") or []))]
_dl = [(k, r) for k, r in _dl if any(r is h for h in _heal)]   # Alola's own Centers (Galar's World Cap deliverymen too, 12-10)
check(len(_dl) >= 10 and len(_dl) == len(_heal), f"the Mystery Gift deliveryman in every Alola Pokemon Center ({len(_dl)} of {len(_heal)})")
_gifts = [c["event"] for c in opts(_dl[0][1]["people"]) if (c.get("event") or {}).get("gift_pokemon")]
check(len(_gifts) == 2 and all(e["gift_pokemon"] == 7006 and e["gift_level"] == 10 and e["gift_held"] == "FOCUS_BAND" for e in _gifts)
      and {e["gift_moves"]["else"][-1] for e in _gifts} == {"FIRE-FANG", "THUNDER-FANG"}
      and all(movelib.info(g, m) for e in _gifts for m in e["gift_moves"]["else"]),
      "his gift: Own Tempo Rockruff Lv. 10, Focus Band, Tackle / Bite / Happy Hour + Fire Fang (Sun) or Thunder Fang (Moon)")
_ck, _cr = _dl[0]
_room = next((rk for rk, rv in (TM[_ck].get("rooms") or {}).items() if rv is _cr), None)
story.player_team = [mk(724)]
story.story_flags.pop("al_gift_rockruff", None)
_cell = next((x, y) for y, r in enumerate(_cr["art"]) for x, c in enumerate(r) if c == ".")
st = town(_ck, _cell, room=_room)
_ok = talk(st, "Deliveryman")
_rr = story.player_team[-1]
check(_ok and int(_rr.id) == 7006 and _rr.level == 10 and _rr.held_item == "FOCUS_BAND" and "HAPPY-HOUR" in _rr.moves
      and story.story_flags.get("al_gift_rockruff"), f"talked to: the Rockruff joins ({_rr.id}, {_rr.moves}, {heard()[-80:]})")
_rr.level, _rr.evo_due, _rr.caught_level = 25, True, 10
at(17)
_dk = evolution.ready_evolutions(g, _rr, [_rr])
game_clock.now = _real_now
check(_dk == ["LYCANROC_DUSK"], f"and at 5 PM it's ready to be Dusk Lycanroc ({_dk})")
check(_ad.get("VAST_PONI_CANYON_NIGHT_PERCENTAGES", {}).get("7044") and '"7006"' not in json.dumps(
      {k: v for k, v in _ad.items() if k.endswith("PERCENTAGES")}), "wild Rockruff never Own Tempo; Vast Poni's night Lycanroc still Midnight")

from src.pokemon import fusion
from src.world import hms as _hms
from src.pokemon.items import OTHER_TEXT as _OTXT   # (Galar's Reins of Unity)
check({"N_SOLARIZER", "N_LUNARIZER"} <= zpower.KEY_ITEMS and all(k in zpower.ITEM_TEXT or k in _OTXT for k in fusion.FUSERS)
      and _hms.item_name("N_SOLARIZER") == "N-Solarizer", "the N-Solarizer / N-Lunarizer: key items with their Bag text")
_col = [c for c in opts(TM["MOUNT_LANAKILA"]["people"]) if ((c.get("event") or {}).get("gift_item") or {}).get("N_SOLARIZER")]
check(len(_col) == 2 and any(c["event"]["gift_item"].get("ULTRANECROZIUM_Z") and "MOUNT_LANAKILA_boss_defeated" in c["condition"]
                             for c in _col) and any(c["condition"] == ["al_colress_crater", "not:al_colress_nfuse"] for c in _col),
      "Colress in the crater gives them with the Ultranecrozium Z (and to a save that met him before)")
_nz, _sol = mk(800), mk(791)
_nz.moves = ["PHOTON-GEYSER", "PSYCHO-CUT", "IRON-DEFENSE", "CONFUSION"]
story.player_team = [_nz, _sol]
check(fusion.works("N_SOLARIZER", _nz, story.player_team) and not fusion.works("N_LUNARIZER", _nz, story.player_team),
      "the N-Solarizer works on Necrozma with Solgaleo along; the N-Lunarizer doesn't")
_l = fusion.use(g, "N_SOLARIZER", 0)
_dm = story.player_team[0]
check(len(story.player_team) == 1 and int(_dm.id) == 7001 and str(_dm.form) == "dusk_mane" and "SUNSTEEL-STRIKE" in _dm.moves
      and "CONFUSION" not in _dm.moves, f"fused: Dusk Mane Necrozma, Solgaleo inside it, Sunsteel Strike learned ({_dm.id}, {_dm.moves}, {_l})")
_dm = story._load_pokemon(story._pokemon_record(_dm), g.loader)
story.player_team[0] = _dm
check(((_dm.fused_with or {}).get("mon") or {}).get("id") == 791, "saved and loaded, it still holds Solgaleo")
_dm.held_item = "SOLGANIUM_Z"
_s1 = zpower.species_z(_dm, "SUNSTEEL-STRIKE")
_dm.held_item = "ULTRANECROZIUM_Z"
_s2 = zpower.species_z(_dm, "PHOTON-GEYSER")
_nz.held_item = "ULTRANECROZIUM_Z"
check(_s1 and _s1[2] == "Searing Sunraze Smash" and _s2 and _s2[2] == "Light That Burns the Sky" and not zpower.species_z(_nz, "PHOTON-GEYSER"),
      "Dusk Mane: Solganium Z and Ultranecrozium Z work; plain Necrozma: no Ultranecrozium Z")
b, mon, foe = zbattle(7001, "SOLGANIUM_Z", "SUNSTEEL-STRIKE", foe_id=143, level=60)
check(b._z_moves_for(mon) == ["SUNSTEEL-STRIKE"], f"in battle: the Z-MOVE button for Sunsteel Strike ({b._z_moves_for(mon)})")
story.player_team = [_dm]
_l = fusion.use(g, "N_SOLARIZER", 0)
check([int(p.id) for p in story.player_team] == [800, 791] and "CONFUSION" in story.player_team[0].moves
      and "SUNSTEEL-STRIKE" not in story.player_team[0].moves, f"used again: split, Solgaleo back in the party ({_l})")
story.player_team = [mk(800), mk(792)] + [mk(19) for _ in range(4)]
fusion.use(g, "N_LUNARIZER", 0)
_dw = story.player_team[0]
story.player_team.append(mk(19))
check(int(_dw.id) == 7002 and not fusion.works("N_LUNARIZER", _dw, story.player_team)
      and "room" in " ".join(fusion.use(g, "N_LUNARIZER", 0)), "Dawn Wings with Lunala; a full party: no room to split")

from src.states.systems.evolution_scene import EvolutionState
_pk = mk(25)
_pk.level, _pk.caught_level, _pk.met_level = 40, 6, 6
story.player_team = [_pk]
_ev = EvolutionState(g, _pk, 26, 0)
g.change_state(_ev)
_ev.evolve_yes()
for _ in range(3000):
    if story.player_team[0] is not _pk:
        break
    _ev.timer = 0
    _ev.update()
_ra = story.player_team[0]
check(_ra is not _pk and int(_ra.id) == 26 and _ra.caught_level == 6 and AR.met_level(_ra) == 6,
      f"evolving keeps the caught level (the Footprint Ribbon's count) ({getattr(_ra, 'id', None)}, {getattr(_ra, 'caught_level', None)})")

print(f"\n##### {len(fails)} failures")
