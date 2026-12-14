
# The 10-27 Serebii PokéEarth recheck of Orre (Colosseum + XD): Shadow Pokemon, bosses, Poké Spots.
import os
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from src.states.overworld import PlayState
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


g.data.save = lambda *a, **k: None
data = g.loader.area_data
prog = data["STORY_PROGRESSION"]
orre = {k: a for k, a in prog.items() if isinstance(a, dict) and str(a.get("region")).upper() == "ORRE"}

print("1) all 131 Shadow Pokemon, once each")
fm = data.get("FORM_MAP", {})
ids = [fm.get(str(s["id"]), {}).get("id", s["id"]) for a in orre.values() for s in a.get("shadow_pool") or []]
check(len(ids) == 135 and len(set(ids)) == 134, f"{len(ids)} shadows (131 + 3 Kanto starters + XD's own Makuhita, G5), {len(set(ids))} species")


def find(name):
    out = []

    def walk(o):
        if isinstance(o, dict):
            if o.get("name") == name and o.get("team"):
                out.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(orre)
    return out


import json as _rj
_PREV = {}
for _pr in _rj.load(open("assets/data/pokemon_levels.json", encoding="utf-8"))["pairs"]:
    _x, _y = (int(v) for v in _pr.split(">"))
    _PREV.setdefault(_y, _x)


def _line(pid):
    """The first stage of a Pokemon's evolution line (a Shadow id stays itself)."""
    seen = set()
    while pid in _PREV and pid not in seen:
        seen.add(pid)
        pid = _PREV[pid]
    return pid


print("2) the bosses' teams from the games")
for name, team in (("Cipher Admin Dakim", [229, 330, 205, 340, 344]), ("Cipher Admin Ein", [310, 121, 112, 279, 169]),
                   ("Cipher Admin Venus", [350, 182, 26, 40, 200]), ("Cipher Head Evice", [9399, 373, 68, 212, 289, 199]),
                   ("Cipher Admin Lovrina", [370, 267, 315, 9408]), ("Cipher Admin Gorigan", [305, 364, 199, 217, 9313, 9324]),
                   ("Grand Master Greevil", [9331, 9346, 9326, 9341, 9344, 9345]), ("Pre Gym Leader Justy", [27, 331, 207, 192, 184, 299]),
                   ("Cipher Admin Miror B.", [348, 272, 272, 55, 294]), ("Cipher Nascour", [9431, 282, 178, 356, 365, 257]),
                   ("Cipher Admin Snattle", [375, 195, 212, 9422, 351, 9335]), ("Cipher Admin Ardos", [9403, 65, 230, 214, 9338, 9343]),
                   ("Cipher Admin Eldes", [291, 9412, 9430, 330, 9327, 9342]), ("Snagem Head Gonzap", [101, 274, 45, 340, 227])):
    t = [x for x in find(name) if len(x["team"]) == len(team) and all(_line(a_) == _line(b_) for a_, b_ in zip(x["team"], team))]
    # (11-24, L1: each Pokemon at the stage its level fits - Flygon at Lv 34 is a Trapinch - so the game's team is matched
    #  line by line, by evolution family. Dakim, Ein and Snattle also have earlier story battles; Lovrina: her Cipher Lab
    #  battle from the XD disc since batch 5a - her later team comes with Citadark, batch 8)
    check(t and len(t[0]["levels"]) == len(team), f"{name}")
gv = next(o for o in orre["XD_CITADARK_ISLE"]["route_menu"] if "GREEVIL" in o["text"])
_st = gv["event"]["stages"]   # (batch 8a: XD's own order - Snattle, Ardos at the Dome's door, Eldes behind the glass, whose fall opens
check(len(_st) == 2 and "xd_xd001" in _st[1]["requires"], "Greevil: XD001 first, then his six (the way up gated on the map: Ardos, the glass, Eldes)")

print("3) the Poké Spots")
pool = {p for k in ("ORRE_POKE_SPOTS", "OASIS_POKE_SPOT", "CAVE_POKE_SPOT") for p in data[orre[k]["wild_pool_percentages"]]}
check({"27", "207", "328", "187", "231", "283", "41", "304", "194"} <= pool, "Rock, Oasis and Cave species")
check(any(o.get("target_area") == "ORRE_POKE_SPOTS" for o in orre["ORRE_DESERT"]["route_menu"]), "the Rock Poke Spot is off the Desert Trail")
story.current_area_key = "ORRE_POKE_SPOTS"
try:
    st = PlayState(g)
    g.change_state(st)
    st.draw()
    ok = True
except Exception as e:
    ok = False
    print("     ", type(e).__name__, e)
check(ok, "Poké Spots opens")

print("4) the walkthroughs' story beats (Bulbapedia: Colosseum, XD)")


def opts(area):
    a = orre[area]
    return [o.get("text") for o in (a.get("route_menu") or []) + (a.get("explore_options") or [])]


import json as _json
_willie = _json.dumps(_json.load(open("assets/data/town_maps.json", encoding="utf-8"))["OUTSKIRT_STAND"])
check("Rider Willie" in _willie, "OUTSKIRT_STAND: Rider Willie (in the diner, on the walked map)")   # (11-23: his old menu button is gone)
for area, text in (("GATEON_PORT", "Professor Krane's Lab"),
                   ("MT_BATTLE", "DAKIM ATTACKS MT. BATTLE"), ("SHADOW_PKMN_LAB", "SHADOW POKEMON LAB: EIN"),
                   ("PHENAC_CITY", "PHENAC STADIUM: SNATTLE"), ("RELIC_FOREST", "HO-OH AT THE RELIC STONE"),
                   ("PYRITE_CAVE", "PYRITE CAVE: MIROR B."), ("SNAGEM_HIDEOUT", "SNAGEM HIDEOUT: GONZAP")):
    check(text in opts(area), f"{area}: {text}")
pool = [s for a in orre.values() for s in a.get("shadow_pool") or []]
for s_ in pool:
    story.story_flags[s_["flag"]] = True
check(not story.special_condition("orre_all_purified"), "all snagged but none purified: no Ho-Oh yet")
for s_ in pool:
    story.story_flags[f"purified_line_{fm[str(s_['id'])]['id']}"] = True
story.player_team = [Pokemon(g.loader.fetch_specific(9348), g.assets, size_mult=2.5)]  # a kept Shadow Bayleef
check(story.special_condition("orre_all_purified"), "every line purified once: Ho-Oh comes, even with a Shadow Pokemon kept")
story.story_flags[pool[0]["flag"]] = False
check(not story.special_condition("orre_all_purified"), "one not snagged: no Ho-Oh yet")
story.story_flags[pool[0]["flag"]] = True
_sd = g.loader.area_data.get("SHADOW_DATA", {})
_xd = [s_ for s_ in pool if (_sd.get(str(s_["id"])) or {}).get("game") != "col"]
for s_ in _xd:
    story.story_flags[s_["flag"]] = False
check(len([s_ for s_ in pool if (_sd.get(str(s_["id"])) or {}).get("game") == "col"]) == 48
      and story.special_condition("orre_all_purified"),
      f"Ho-Oh counts Colosseum's 48 only (Jordan 12-13): {len(_xd)} XD / own Shadows unsnagged, Ho-Oh still comes")
for s_ in _xd:
    story.story_flags[s_["flag"]] = True

print("5) Shadow evolution and keeping Shadow Pokemon (Jordan, 10-27; not in the games)")
from src.pokemon import evolution
new_forms = {k: v for k, v in fm.items() if v.get("form") == "shadow" and int(k) >= 9601}
check(len(new_forms) >= 30 and all(v["id"] <= 386 for v in new_forms.values()), f"{len(new_forms)} Shadow evolutions, Gen 3 or earlier")
check(all(os.path.exists(f"assets/graphics/sprites/pokemon/{k}.png") for k in new_forms), "each has a Shadow sprite")
bay = Pokemon(g.loader.fetch_specific(9348), g.assets, size_mult=2.5)
bay.level = 40
bay.evo_due = True  # (it just levelled up)
check("MEGANIUM_SHADOW" in evolution.ready_evolutions(g, bay), f"Shadow Bayleef -> Shadow Meganium {evolution.ready_evolutions(g, bay)}")
mega = g.loader.fetch_specific(154, form="shadow")
check("SHADOW" in mega["name"].upper() and mega["img"], f"Shadow Meganium loads with its art ({mega['name']})")
mega_id = int(next(k for k, v in new_forms.items() if v["id"] == 154))
story.player_team = [Pokemon(g.loader.fetch_specific(mega_id), g.assets, size_mult=2.5)]
story.purify_slot(0)
check(story.story_flags.get("purified_line_153") and story.player_team[0].id == 154,
      "purifying a Shadow Meganium counts for the Bayleef line")
story.inventory["SNAG_MACHINE"] = 1
story.story_flags["got_snag_machine"] = True   # (Snag menus open once Phenac's guards are beaten: the pilot, 11-20)
story.current_area_key = "ORRE_DESERT"
for s_ in orre["ORRE_DESERT"]["shadow_pool"]:
    story.story_flags[s_["flag"]] = True
g.dungeon_routes = True   # (R1, 11-23: on the walked desert, as a player meets them - not the old route menu)
story.last_area_key = "OUTSKIRT_STAND"
st = PlayState(g)
g.change_state(st)
for _ in range(3):
    g.current_state.update()
st = g.current_state
btns = [i.get("text") for i in getattr(st, "placed", [])]
check(type(st).__name__ == "DungeonState" and "SNAG AGAIN" in btns and "SNAG SHADOW POKEMON" not in btns,
      f"area cleared: SNAG AGAIN stands on the walked desert for another copy {btns}")

# R5 11-29: a trainer wearing one of Orre's own made battle pictures (orre_xd_*) walks the maps in a sheet - by their name
# or by that picture in trainers_ORRE - never as a flat copy of the battle picture (the 3D-model pictures had none at first)
import json as _json
import re as _re
_ds = _json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8-sig"))
_tor = _ds.get("trainers_ORRE") or {}
_bare = set()
for _p in ("assets/data/orre_area_data.json", "dev/builders/data/orre_trainers.json"):
    for _n, _sp in _re.findall(r'"name": "([^"]*)"[^{}]*?"sprite": "(orre_xd_[^"]+)"', open(_p, encoding="utf-8").read()):
        if not (_tor.get(f"name:{_n}") or _tor.get(_sp)):
            _bare.add((_n, _sp))
check(not _bare, f"every trainer in a made battle picture has a walking sheet {sorted(_bare)[:6]}")
check(all(os.path.exists(char_sheet("assets", v)) for k, v in _tor.items() if k.startswith("orre_xd_")), "and each sheet is there")
# (11-29, Jordan: "use fan game walksheet or fanmade walksheets whenever available") every Orre trainer, whatever their
# picture, has a sheet - by name, by picture (trainers_ORRE, then all regions' "trainers") or as a map figure - and it exists
_tr = _ds.get("trainers") or {}
_fig = {k.split(":", 1)[1] for k, v in (_ds.get("figures") or {}).items() if ":" in k and isinstance(v, dict) and v.get("sheet")}
_none, _gone = set(), set()
# (none known: Justy and Battlus got recoloured class sheets, questions/ORRE.md 18)
_NO_SHEET_YET = set()
for _p in ("assets/data/orre_area_data.json", "dev/builders/data/orre_trainers.json"):
    for _n, _sp in _re.findall(r'"name": "([^"]*)"[^{}]*?"sprite": "([^"]+\.png)"[^{}]*?"team"', open(_p, encoding="utf-8").read()):
        _sh = _tor.get(f"name:{_n}") or _tor.get(_sp) or _tr.get(_sp)
        if not _sh and _n not in _fig and _sp not in _NO_SHEET_YET:
            _none.add((_n, _sp))
        elif isinstance(_sh, str) and not os.path.exists(char_sheet("assets", _sh)):
            _gone.add((_n, _sh))
check(not _none, f"every Orre trainer walks in a sheet, none a flat battle picture {sorted(_none)[:6]}")
check(not _gone, f"and every Orre trainer's sheet is there {sorted(_gone)[:6]}")
# (12-08: a trainer standing in a walked town is drawn by its figure ("AREA:Name"), else as a plain townsperson - the
# 21 met in Pyrite, Agate and the Snagem Hideout had none; and the basic classes on Gen 5/Gen 4 sheets, Jordan 12-08,
# kanto_handoff/standin_sprites/orre.md)
_tm = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_plain = []
for _a in orre:
    _m = _tm.get(_a) or {}
    for _fl in [_m] + [r for r in (_m.get("rooms") or {}).values() if isinstance(r, dict)] + [r for r in (_m.get("floors") or []) if isinstance(r, dict)]:
        for _pp in _fl.get("people") or []:
            if isinstance(_pp, dict) and any(isinstance(s, dict) and s.get("battle") for s in ((_pp.get("event") or {}).get("stages") or [])):
                if not ((_ds.get("figures") or {}).get(f"{_a}:{_pp.get('text')}") or {}).get("sheet"):
                    _plain.append(f"{_a}:{_pp.get('text')}")
check(not _plain, f"every trainer standing in a walked Orre town has their own sheet, not a townsperson's {_plain[:4]}")
check(_tor.get("orre_xd_researcher.png") == "b2_c73.png" and _tor.get("orre_xd_worker.png") == "b2_c67.png"
      and _tor.get("orre_matron.png") == "pt_oldwoman1.png" and _tor.get("orre_roller_boy_kaib.png") == "pt_boy1.png",
      "basic classes with no Orre sheet walk on Black 2's or Gen 4's (Researcher, Worker, Matron, Roller Boy...)")

print("G1) Canon gaps, batch 1 (Jordan's cards 12-13)")
_ad = g.loader.area_data
_dl = set(_ad["REGION_START"]["ORRE"]["dex_list"])
check({1, 4, 7, 438, 446, 3, 6, 9, 185} <= _dl, "Orre's Pokedex: Munchlax, Bonsly, the Kanto Shadow trio and their evolutions")
_tm = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_mtb = _ad["STORY_PROGRESSION"]["MT_BATTLE"]["route_menu"]
_prize = next((o for o in _mtb if o["text"] == "MT. BATTLE PRIZE"), {})
check(_prize.get("condition") == ["mt_battle_battlus"]
      and [c["value"] for c in _prize["event"]["choose"]["choices"]] == ["152", "155", "158"]
      and "MT. BATTLE PRIZE" in _tm["MT_BATTLE"]["floors"][1]["people"],
      "Mt. Battle's prize after the 100th: Chikorita, Cyndaquil or Totodile, by the reception")
_hord = [st for st in _json.dumps(_tm["OUTSKIRT_STAND"]).split('"requires"') if "xd_hordel_elekid" in st]
check(_hord and "purified_line_175" in _hord[0] and '"gift_pokemon": 239' in _hord[0],
      "Hordel gives XD's Elekid once his Togepi's heart is open")
_pg = _ad["STORY_PROGRESSION"]["PYRITE_TOWN"]["gym"]["leader"]["rewards"]
check(_pg.get("TM175") and _pg.get("TM064"), "Pyrite Colosseum: Colosseum's TM Toxic as well as Duking's own TM")
_deep = _json.dumps(_tm)
check('["TAUNT", null], ["SKILL-SWAP", null], ["REST", null]' in _deep and "20448" in _deep,
      "Deep Colosseum: Taunt and Rest TMs and the disc's money")
_sn = _json.dumps(_tm["SNAGEM_HIDEOUT"])
_figs = _json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(all(t in _sn and _figs.get(f"SNAGEM_HIDEOUT:{t}", {}).get("item") for t in
          ("MAX POTIONS", "ELIXIR", "PP UPS", "MAX ELIXIR", "MAX REVIVES", "MAX ETHERS", "RARE CANDIES")),
      "Snagem Hideout: Colosseum's own loot for the post-game raid, each drawn as its item")

print("G2) Canon gaps, batch 2: disc item balls, colognes (Jordan's cards 12-13)")
import sys as _sys
_sys.path.insert(0, "dev/builders")
from town_maps.orre_story import GAP_BALLS as _GB, _ball_place as _bp
_miss = []
for _a, _bs in _GB.items():
    for _pl, _t, _it, _n, _c, _w in _bs:
        _where = _bp(_tm[_a], _pl)
        if not any(isinstance(_p, dict) and _p.get("text") == _t and _p["event"]["gift_item"] == {_it: _n}
                   for _p in _where.get("people", [])) or _figs.get(f"{_a}:{_t}", {}).get("item") != _it:
            _miss.append((_a, _pl, _t))
check(sum(len(v) for v in _GB.values()) >= 59 and not _miss,
      f"every disc item ball we lacked is on its map, drawn as its item ({sum(len(v) for v in _GB.values())}; missing {_miss[:4]})")
from src.pokemon import items as _itl
check(all(_itl.price(k) for k in ("JOY_SCENT", "EXCITE_SCENT", "VIVID_SCENT")), "the three colognes are items with prices")
from src.world import shadow as _sh
_mon = Pokemon(g.loader.fetch_specific(9348), g.assets, size_mult=2.5)
_sh.make_shadow(g, _mon)
_g0 = _mon.shadow["gauge"]
_said = _sh.cologne(g, _mon, "VIVID_SCENT")
check(_mon.shadow["gauge"] < _g0 and _said, f"a Vivid Scent opens a Shadow Pokemon's heart ({_g0} -> {_mon.shadow['gauge']})")

from src.pokemon import tms as _tmsl
_shops = {k: data["STORY_PROGRESSION"][k].get("mart_stock") for k in
          ("OUTSKIRT_STAND", "PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "THE_UNDER", "GATEON_PORT", "REALGAM_TOWER")}
_bad = [(k, e) for k, v in _shops.items() for e in (v or [])
        if not ("$" in e or _itl.price(e.partition("@")[0]) or _tmsl.is_tm(e.partition("@")[0]))]
check(all(_shops.values()) and not _bad, f"every Orre Mart has its game's own shelf, every item priced (bad {_bad[:4]})")
check(all(any(e.startswith(c) for e in _shops["AGATE_VILLAGE"]) for c in ("JOY_SCENT", "EXCITE_SCENT", "VIVID_SCENT"))
      and not any("SCENT" in e for k, v in _shops.items() if k != "AGATE_VILLAGE" for e in v),
      "the colognes are sold in Agate's Mart only, as in both games")
check(not any(e.split("@")[0].endswith("BALL") or e.startswith("POKE_BALLS") for e in _shops["THE_UNDER"])
      and all("@" in e for e in _shops["REALGAM_TOWER"]),
      "The Under sells no Poke Balls; Realgam's Mart dome opens in Part 2 (XD's)")
from src.states.systems import PokeMartState as _PM
_st = g.story_manager
_st.current_area_key = "AGATE_VILLAGE"
_st.story_flags.pop("orre_part2", None); _st.story_flags["got_snag_machine"] = True
_ag = _PM(g, g.current_state)._shop_items()
_st.current_area_key = "GATEON_PORT"
_st.story_flags.pop("xd_exol_beaten", None)
_ga = _PM(g, g.current_state)._shop_items()
_st.story_flags["xd_exol_beaten"] = True
_ga2 = _PM(g, g.current_state)._shop_items()
_st.story_flags.pop("xd_exol_beaten", None)
check("VIVID_SCENT" in _ag and "POKE_BALLS" in _ag and "POKE_BALLS" not in _ga and "POKE_BALLS" in _ga2
      and "ENERGY_ROOT" in _ga, f"the shelves open in game: Agate {len(_ag)}, Gateon {len(_ga)} -> {len(_ga2)} after ONBS")
print("G3) Canon gaps, batch 3: XD's eighteen Shadow moves, each Shadow with its disc's set (Jordan's cards 12-13)")
from src.pokemon import moves as _ml
from src.states.battle import TrainerBattleState as _TBS
_tab = _ml.table(g)
check(len(_sh.SHADOW_MOVES) == 18 and all(m in _tab and _ml.usable(_ml.info(g, m)) and _ml.info(g, m)["type"] == "SHADOW"
                                         for m in _sh.SHADOW_MOVES), "all 18 Shadow moves are in the game, Shadow type, usable")
_used = {m for v in data["SHADOW_DATA"].values() for m in v.get("moves") or []}
check(_used <= set(_sh.SHADOW_MOVES) and all(v.get("moves") == ["SHADOW-RUSH"] for v in data["SHADOW_DATA"].values()
                                             if v.get("game") == "col"),
      f"every disc set is made of them; Colosseum's Shadows know Shadow Rush only ({len(_used)} used)")


def _mk(pid, lv=40):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    p.level = lv
    p.current_hp = p.get_max_hp()
    return p


_rhy = _mk(9331)
_ml.ensure_moves(g, _rhy)
check(_rhy.moves[:4] == ["SHADOW-END", "SHADOW-DOWN", "SHADOW-PANIC", "SHADOW-HOLD"],
      f"a trainer's Shadow Rhydon fights with its disc's four Shadow moves ({_rhy.moves})")
_arb = _mk(9306)
_ml.ensure_moves(g, _arb)
check(_arb.moves[:2] == ["SHADOW-RUSH", "SHADOW-HALF"] and len(_arb.moves) == 4 and not set(_arb.moves[2:]) & set(_sh.SHADOW_MOVES),
      f"Shadow Arbok: its two Shadow moves, then its own ({_arb.moves})")
_sh.make_shadow(g, _arb)
check(_arb.moves == ["SHADOW-RUSH", "SHADOW-HALF"] and not set(_arb.shadow["hidden"]) & set(_sh.SHADOW_MOVES),
      f"snagged, it keeps its Shadow moves and hides its own ({_arb.moves}, hidden {_arb.shadow['hidden']})")
_sh.open_heart(g, _arb, 0.5)
check(_arb.moves[:2] == ["SHADOW-RUSH", "SHADOW-HALF"] and 2 < len(_arb.moves) <= 4, f"as its heart opens its own come back, four in all ({_arb.moves})")
_rec = _sh.to_record(_arb)
_arb2 = _mk(9306)
_sh.from_record(_arb2, _rec)
check(_arb2.shadow["smoves"] == ["SHADOW-RUSH", "SHADOW-HALF"], "its Shadow moves are saved with it")
_sh.purified(_arb)
check(not set(_arb.moves) & set(_sh.SHADOW_MOVES), f"purified, every Shadow move is gone ({_arb.moves})")

_st.player_team = [_mk(196)]
_foe = [_mk(9310)]
_bt = _TBS(g, _foe, trainer_class="CIPHER_PEON", trainer_name="Test")
g.change_state(_bt)
_me, _them = _bt.player_pokemon, _bt.opponent_pokemon
_ml.ensure_moves(g, _them)
_d, _ln, _ = _bt._use_move(_them, _me, "SHADOW-SKY", "Foe DUGTRIO", "ESPEON", _bt.player_max_hp, _bt.player_hp)
_hp0 = _bt.player_hp
_ohp0 = _bt.opponent_hp
_ln2 = _bt._weather_end_of_turn()
check(_bt.weather == "SHADOW_SKY" and _bt.player_hp < _hp0 and _bt.opponent_hp == _ohp0
      and _bt._weather_type_mult("SHADOW") == 1.5,
      f"Shadow Sky: a shadowy sky that hurts only the non-Shadow side and powers Shadow moves ({_ln} {_ln2[:2]})")
_bt.side(_me)["reflect"] = 5
_bt.side(_them)["light_screen"] = 5
_d, _ln, _ = _bt._use_move(_them, _me, "SHADOW-SHED", "Foe DUGTRIO", "ESPEON", _bt.player_max_hp, _bt.player_hp)
check(not _bt.side(_me).get("reflect") and not _bt.side(_them).get("light_screen"), f"Shadow Shed clears both sides' walls ({_ln})")
_me.current_hp = _bt.player_hp = _bt.player_max_hp
_bt.opponent_hp = _them.current_hp = _bt.opp_max_hp
_d, _ln, _ = _bt._use_move(_them, _me, "SHADOW-HALF", "Foe DUGTRIO", "ESPEON", _bt.player_max_hp, _bt.player_hp)
check(_d == _bt.player_max_hp // 2 and _bt.opponent_hp <= _bt.opp_max_hp // 2 + 1 and "SHADOW-HALF" in _ml.RECHARGE,
      f"Shadow Half halves the target and the user, then it rests ({_d}, {_ln})")
for _try in range(12):   # (80% accurate: a miss or two is the game's own)
    _d, _ln, _ = _bt._use_move(_them, _me, "SHADOW-HOLD", "Foe DUGTRIO", "ESPEON", _bt.player_max_hp, _bt.player_hp)
    if not any("missed" in x for x in _ln):
        break
check(_bt.vol(_me).get("no_escape") or any("escape" in x for x in _ln), f"Shadow Hold: the foe can't get away ({_ln})")
print("G4) Canon gaps, batch 4: XD's Pyrite Colosseum, Battle Bingo, Miror B.'s spots, the double-battle snag (Jordan's cards 12-13)")
import json as _j4
_tm4 = _j4.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _ppl(room):
    return [p if isinstance(p, str) else (p.get("text") if isinstance(p, dict) else "") for p in room.get("people") or []]


def _ev(room, text):
    return next((p for p in room.get("people") or [] if isinstance(p, dict) and p.get("text") == text), None)


_arena = _tm4["PYRITE_TOWN"]["rooms"]["arena"]
_desk = (_ev(_arena, "Pyrite Colosseum desk") or {}).get("event", {}).get("xd_colosseum") or {}
check(len(_desk.get("rounds") or []) == 4 and all(len(r) == 4 for r in _desk["rounds"]) and _desk.get("open") == "orre_part2"
      and [p[0] for p in _desk.get("prizes") or []] == ["BRICK-BREAK", "TAUNT", "TORMENT", "ROAR"],
      f"Pyrite Colosseum: XD's four rounds of four, Part 2, its four TMs ({[len(r) for r in _desk.get('rounds') or []]})")
_lab = _tm4["REALGAM_TOWER"]["rooms"]
check("WANDERER MIROR B." in str(_ppl(_arena)).upper() and "WANDERER MIROR B." in str(_ppl(_lab["colosseum"])).upper(),
      "Miror B. can turn up at Pyrite's Colosseum and Realgam's")
from src.world import miror_radar as _mr
check({"PYRITE_TOWN", "REALGAM_TOWER"} <= set(_mr.SPOTS) and all(s in _mr.SPOT_NAMES for s in _mr.SPOTS), "the radar knows both spots")
_bd = _ev(_lab["realgam"], "Battle Bingo")
check(bool(_bd) and _bd.get("condition") == "orre_part2" and _bd["event"].get("world") == "battle_bingo",
      "Battle Bingo's desk in Realgam's lobby, Part 2")

_sq = _tm4["PYRITE_TOWN"]
_sq_ev = [p for p in _sq.get("people") or [] if isinstance(p, dict) and len((p.get("event") or {}).get("stages") or []) == 2
          and "orre_dakim_mt_battle" in str(p["event"]["stages"][1].get("requires"))]
check(len(_sq_ev) == 8, f"the duel square's eight have stronger teams after Dakim ({len(_sq_ev)})")
_pb = [p for f in _tm4["PYRITE_BUILDING"]["floors"] for p in f.get("people") or [] if isinstance(p, dict) and p.get("text") == "Hunter Doken (again)"]
check(len(_pb) == 1, "Hunter Doken's rematch in the Pyrite Building")
_hx = [p for f in _tm4["XD_CIPHER_LAB"]["floors"] for p in f.get("people") or [] if isinstance(p, dict) and p.get("text") == "Hexagon Brothers"]
check(len(_hx) == 1 and len(_hx[0]["event"]["stages"]) == 6 and _hx[0].get("condition") == "xd_greevil_beaten"
      and not any(t >= 9000 for s in _hx[0]["event"]["stages"] for t in s["battle"]["team"]),
      "the Hexagon Brothers' six rematches after Greevil, no Shadows")

from src.world import battle_bingo as _bb
check(len(_bb.CARDS) == 11 and all(len(c["panels"]) == 16 and sum(isinstance(p, str) for p in c["panels"]) == 3
                                   and {p for p in c["panels"] if isinstance(p, str)} == {"MB", "EP1", "EP2"} for c in _bb.CARDS),
      "Battle Bingo: 11 cards, each 13 Pokemon and three ? panels")
check(all(_ml.info(g, p[1]) for c in _bb.CARDS for p in c["panels"] + [c["start"]] if isinstance(p, tuple)),
      "every Bingo Pokemon's one move is in the game")
_st4 = g.story_manager
_st4.story_flags.pop(_bb.KEY, None)
for _i in range(11):
    _st4.story_flags.pop(f"bingo_card_{_i + 1}", None)
_st4.story_flags.pop("xd_bonsly_home", None)
check([_bb.is_open(_st4, i) for i in range(11)] == [True] * 3 + [False] * 8, "Novice cards open first")
_r = _bb.new_run(_st4, 0)
check(all(_bb.can_pick(_r, p) for p in range(16)), "the first panel can be any")
_r["done"] = [0]
check([p for p in range(16) if _bb.can_pick(_r, p)] == [1, 4], "then only next to a cleared one")
_r["done"] = [0, 1, 2]
_bb._clear(g, _r, 3, 0)
check(_r["lines"] == 1 and _r["mons"][0][2] == 3, f"a full row is a line, +1 EP to who finished it ({_r})")
_r["done"] = list(range(16))
_r["lines"] = 10
from src.world import orre_coupons as _oc
_m0, _inv0 = _oc.coupons(_st4), _st4.inventory.get("ETHER", 0)
_bb.payout(g, _r)
check(200 <= _oc.coupons(_st4) - _m0 <= 400 and _st4.inventory.get("ETHER", 0) == _inv0 + 2 and _st4.story_flags.get("bingo_card_1")
      and _bb.KEY not in _st4.story_flags, f"a cleared Novice card pays Poke Coupons (+{_oc.coupons(_st4) - _m0}), gives its item once, and ends")
for _i in range(3):
    _st4.story_flags[f"bingo_card_{_i + 1}"] = True
check(_bb.is_open(_st4, 3) and not _bb.is_open(_st4, 6), "every Novice card cleared opens Regular, not Expert")
_st4.story_flags["xd_bonsly_home"] = True
check(_bb.is_open(_st4, 10), "the Bonsly card once Bonsly is home")
_own = list(_st4.player_team)
_r = _bb.new_run(_st4, 0)
_intro = _bb.start_battle(g, _r, 2, 0)
_b4 = _intro.next_state
check(len(_st4.player_team) == 1 and _st4.player_team[0].moves == ["OUTRAGE"] and _b4.opponent_team[0].moves == ["SURF"],
      f"a panel's battle: your one Bingo Pokemon against the panel's, one move each ({_b4.opponent_team[0].moves})")
_r["mons"][0][2] = 1
_said = _bb.after_battle(g, _b4, True)
check(_st4.player_team == _own and 2 in _bb.run(_st4)["done"], f"after it: your own team back, the panel cleared ({_said})")
_st4.story_flags.pop(_bb.KEY, None)

from src.states.battle_double import DoubleBattleState as _DBS
_st4.player_team = [_mk(196), _mk(197)]
_st4.inventory["SNAG_MACHINE"] = 1
_d4 = _DBS(g, [_mk(9331), _mk(9306)], trainer_class="CIPHER_PEON", trainer_name="Test", area_name="XD_CIPHER_LAB")
g.change_state(_d4)
_picked = []
_d4.__dict__["throw_from_bag_real"] = _d4.throw_from_bag
_d4.throw_from_bag()
check(_d4.phase == "TARGET_SELECT" and _d4.__dict__.get("_snag_choosing"), f"two Shadows out in a double: you pick which to snag ({_d4.phase})")
_d4._target_back()
check(_d4.phase != "TARGET_SELECT" and not _d4.__dict__.get("_snag_choosing"), "BACK: no snag, back to the menu")

print("G5) Canon gaps, batch 5: polish (Jordan's cards 12-13)")
_tm5 = _j4.load(open("assets/data/town_maps.json", encoding="utf-8"))
_hc = _ev(_tm5["PYRITE_TOWN"]["rooms"]["hotel"], "Hotel clerk")
check(bool(_hc) and _hc["event"].get("pay") == 100 and _hc["event"].get("heal"), "the Pyrite Hotel: a night's rest for $100")
_nr = _ev(_tm5["AGATE_VILLAGE"]["rooms"]["house_west"], "Name Rater")
check(bool(_nr) and _nr["event"].get("name_rater"), "Agate's Name Rater")
from src.world import battle_cd as _bcd


class _FakeB:
    battle_cd = "01"
    turn_count = 1


_fb = _FakeB()
_ok1 = not _bcd.times_up(g, _fb)
_fb.turn_count = 2
check(_ok1 and _bcd.times_up(g, _fb) and not _bcd.times_up(g, type("B", (), {"battle_cd": "02", "turn_count": 99})()),
      "a Battle CD stops as its turn limit passes (CD 01: 2 turns; CD 02: no limit)")
_mk9 = data["SHADOW_DATA"].get("9441") or {}
check(fm.get("9441", {}).get("id") == 296 and _mk9.get("game") == "xd" and _mk9.get("moves") == ["SHADOW-BLITZ", "SHADOW-SHED"]
      and any(s.get("id") == 9441 and s.get("flag") == "snagged_shadow_makuhita_xd" for s in prog["XD_ONBS"]["shadow_pool"])
      and "9441" in _j4.dumps([t for t in prog["XD_ONBS"]["trainer_pool"] if t.get("name") == "Cipher Peon Torkin"]),
      "XD's Shadow Makuhita: its own form, disc moves and snag flag (Peon Torkin)")
from src.states.systems import pda as _pda
_st5 = g.story_manager
_st5.story_flags.pop(_pda.MEMO_FLAG, None)
_t0 = [k for k, _ in _pda.tabs(g)]
_st5.story_flags[_pda.MEMO_FLAG] = True
g.data.data.setdefault("seen_pokemon", [])
for _sp in (1, 446):
    if _sp not in g.data.data["seen_pokemon"]:
        g.data.data["seen_pokemon"].append(_sp)
_memo = _pda.rows(g, "memo")
check("memo" not in _t0 and "memo" in [k for k, _ in _pda.tabs(g)] and any("BULBASAUR" in r[0] and "FIRE" in r[1] for r in _memo),
      f"the Strategy Memo tab: once given, every seen Orre species with its weaknesses ({_memo[:2]})")
from src.states.time_card import TimeCardState as _TCS
_done5 = []
_tc = _TCS(g, "FIVE YEARS LATER", lambda: _done5.append(1), years=5, subtitle="Orre")
for _k in range(400):
    _tc.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    _tc.update(); _tc.draw()
    if _done5:
        break
from src.world import orre_skip as _osk
check(_done5 == [1] and _osk.CARD[0] == "FIVE YEARS LATER" and "FIVE YEARS LATER" not in _osk.LINES + _osk.AFTER,
      "the time skip: an animated FIVE YEARS LATER card, tapped through")

print("G5a) the Small Tablet, Agate's Celebi, the Strategy Memo's teacher, the DNA lock, Vander's tip, the games' mails")
_ag = _tm5["AGATE_VILLAGE"]["rooms"]
_bel = (_ev(_ag["elder"], "Beluh") or {}).get("event", {}).get("stages") or []
_sen = (_ev(_ag["house_centre"], "Senilor") or {}).get("event", {}).get("stages") or []
check(len(_bel) >= 2 and _bel[0].get("flag") == "orre_beluh_search" and _bel[1].get("requires") == ["orre_senilor_celebi"]
      and _bel[1].get("gift_item") == {"SMALL_TABLET": 1} and _sen and _sen[0].get("flag") == "orre_senilor_celebi"
      and "tablet" in str(_itl.describe("SMALL_TABLET") or "").lower(),
      "the Small Tablet: Beluh looks, Senilor tells of Celebi, Beluh gives it")
_cel = next((s for s in _sen if s.get("gift_pokemon") == 251), {})
check(_cel.get("gift_level") == 10 and "orre_all_purified" in _cel.get("requires", [])
      and _cel.get("gift_moves", {}).get("moves") == ["CONFUSION", "RECOVER", "HEAL-BELL", "SAFEGUARD"],
      "Agate's Celebi (the bonus disc's): Lv 10, its four moves, once Colosseum's 48 are purified")
_tch = _ev(_tm5["PHENAC_CITY"]["rooms"]["gym"], "Teacher")
check(bool(_tch) and _tch["event"].get("flag") == _pda.MEMO_FLAG, "the Pre Gym's teacher gives the Strategy Memo")
_lab3 = _tm5["SHADOW_PKMN_LAB"]["floors"][3]
_dna = _ev(_lab3, "DNA Analyzer")
check(bool(_dna) and _lab3["barred"][0]["until"] == {"condition": ["orre_dna_lock"]}, "Ein's door waits on the DNA lock, the analyzer beside it")
from src.world import orre_dna as _od
_st5.story_flags.pop(_od.SET, None)
_a5 = _od.answer(_st5)
check(len(set(_a5)) == 3 and set(_a5) <= set(_od.NINE) and _od.answer(_st5) == _a5 and _od.check_entry(_st5, _a5)
      and not _od.check_entry(_st5, list(reversed(_a5))), f"the password: three of the game's nine, kept per save, in order ({_a5})")
check(any(isinstance(p, dict) and p.get("text") == "Vander" for p in _tm5["MT_BATTLE"]["floors"][1].get("people") or []),
      "Vander's tip in Mt. Battle's lobby, while Krane is held")
for _f in ("orre_beluh_tablet", "orre_got_jail_key", "xd_pregym_freed", "xd_hordel", "visited_SNAGEM_HIDEOUT", "orre_part2"):
    _st5.story_flags[_f] = True
_subs = [m[1] for m in _pda.mail(g)]
check(all(s in _subs for s in ("Mt. Battle is under attack!", "Caught them", "The Pre Gym's open", "Someone's waiting",
                                "Snagem is back", "Realgam Colosseum")), f"the games' own mails arrive ({len(_subs)} now)")

print("G5b) Poke Coupons and Mt. Battle's prize corner, the Cry Analyzer's quizzes, Bonsly's slow approach, flavour scenes")
from src.world import orre_coupons as _oc, orre_cry as _cq, orre_bonsly as _bon
for _f in (_oc.FLAG, _oc.TOTAL, "orre_part2", *[f for _n, _r, f in _oc.RANKS]):
    _st5.story_flags.pop(_f, None)
_l1 = _oc.area_pay(g, 1)
_c1 = _oc.coupons(_st5)
_st5.story_flags["orre_part2"] = True
_inv = _st5.inventory.get("MACHO_BRACE", 0)
_oc.area_pay(g, 1)
check(_c1 == 100 and _oc.coupons(_st5) == 300 and _st5.inventory.get("MACHO_BRACE", 0) == _inv + 1,
      f"Mt. Battle Area 1: Colosseum's 100 coupons in Part 1; XD's 200 and a Macho Brace in Part 2 ({_c1}, {_oc.coupons(_st5)})")
_sp = _j4.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]["MT_BATTLE"]["route_menu"]
_rests = [o["event"] for o in _sp if str(o.get("text", "")).startswith("REST POINT")]
_fl = _tm5["MT_BATTLE"]["floors"]
check(len(_rests) == 9 and all(e.get("world") == "orre_coupons" and e.get("area") == i + 1 for i, e in enumerate(_rests))
      and (_ev(_fl[20], "Mt. Battle staff") or {}).get("event", {}).get("area") == 10 and _ev(_fl[1], "Prize corner"),
      "each break room's staff pays its Area (Area 10 at the top); the prize corner in the lobby")
_xd = dict(_oc.stock(g))
_st5.story_flags.pop("orre_part2")
_col = dict(_oc.stock(g))
check("SHELL_BELL" in _xd and "LEFTOVERS" not in _xd and "LEFTOVERS" in _col and "SHELL_BELL" not in _col
      and _col.get("CHOICE_BAND") == 10000 and _xd.get("CHOICE_BAND") == 8000 and len(_col) == 18 and len(_xd) == 18,
      f"the prize corner: Colosseum's list and prices in Part 1, XD's in Part 2 ({len(_col)}, {len(_xd)})")
_oc.add(_st5, 9700)
_m = _oc.buy(g, "CHOICE_BAND", 10000)
check(_st5.inventory.get("CHOICE_BAND") and _oc.coupons(_st5) == 0 and _oc.total(_st5) == 10000,
      f"buying spends coupons, not the total earned ({_m})")
_party0 = len([p for p in list(_st5.player_team) + list(_st5.pc_pokemon) if p])
_pp0 = _st5.inventory.get("PP_MAX", 0)
_said = _oc.rank_gifts(g)
_pika = [p for p in list(_st5.player_team) + list(_st5.pc_pokemon) if p and p.id == 25 and p.level == 10]
check(_oc.rank(_st5) == "SILVER" and _st5.inventory.get("PP_MAX", 0) == _pp0 + 1 and _pika
      and _pika[-1].held_item == "LIGHT_BALL" and _pika[-1].moves == ["THUNDER-SHOCK", "GROWL", "TAIL-WHIP", "THUNDER-WAVE"]
      and not _oc.rank_gifts(g), f"Bronze's PP Max and Silver's bonus-disc Pikachu, once each ({_said})")
from src.states.game_corner import CouponShopState as _CSS
_cs = _CSS(g, g.current_state)
check(_cs._wallet().endswith("COUPONS") and _cs.list, "the prize corner's screen counts coupons")

_cpl = []
for _a in ("GATEON_PORT", "PHENAC_CITY"):
    for _room in [_tm5[_a]] + list(_tm5[_a]["rooms"].values()):
        _cpl += [p["event"]["quiz"] for p in _room.get("people") or [] if isinstance(p, dict) and p.get("event", {}).get("world") == "orre_cry"]
check(sorted(_cpl) == list(range(1, 9)), f"the Cry Analyzer's eight: four in Gateon, four in Phenac ({sorted(_cpl)})")
for _f in _cq.FLAGS:
    _st5.story_flags.pop(_f, None)
check(not _cq.answer(_st5, 1, "Leaf Stone") and _cq.answer(_st5, 1, "Sun Stone") and _cq.freed(_st5, 1) and not _cq.all_freed(_st5)
      and all(q[3] in q[2] for q in _cq.QUIZZES.values()), "a quiz: wrong answer buzzes, right one frees it; every answer is a choice")
_km = [o for o in _j4.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]["KAMINKO_HOUSE"]["route_menu"]
       if "xd_le_analyzer" in str(o)][0]["event"]["stages"]
check(_km[-2]["flag"] == "xd_le_analyzer" and _km[-2].get("gift_item") == {"CRY_ANALYZER": 1}
      and _km[-1]["requires"] == _cq.FLAGS and _km[-1]["flag"] == "xd_le_kaminko_done",
      "Kaminko gives the Cry Analyzer after Shroomish; his Wobbuffet advice waits on all eight")

check(_bon.step(5, "tiptoe", True) == (4, False) and _bon.step(5, "step", False) == (3, False) and _bon.step(5, "step", True)[1],
      "Bonsly: tiptoe is always safe; a step only while its back is turned")
from src.world import poke_snacks as _ps
for _f in ("xd_bonsly_fled", "xd_bonsly_found"):
    _st5.story_flags.pop(_f, None)


class _R5:
    def __init__(self, v):
        self.v = list(v)

    def random(self):
        return self.v.pop(0) if self.v else 0.99


_v0 = _ps._choose(g, "ORRE_POKE_SPOTS", _R5([0.5, 0.1, 0.5]))
_st5.story_flags["xd_bonsly_fled"] = True
_v1 = _ps._choose(g, "ORRE_POKE_SPOTS", _R5([0.5, 0.1]))
check((not _v0 or _v0["kind"] != "bonsly") and _v1 and _v1["kind"] == "bonsly",
      "Bonsly comes to a Poke Spot only after it ran off the Libra")
_ps.trays(_st5)["ORRE_POKE_SPOTS"]["visitor"] = {"id": 438, "kind": "bonsly", "rare": True}
check(_ps.visitor_mon(g, "ORRE_POKE_SPOTS") is None, "Bonsly at a spot is crept up on at the tray, not battled")
_ps.trays(_st5)["ORRE_POKE_SPOTS"]["visitor"] = None
_on = _j4.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_girl = next(o for o in _on["XD_ONBS"]["route_menu"] if o.get("text") == "BONSLY'S GIRL")
_lib = next(o for o in _on["SS_LIBRA"]["route_menu"] if o.get("text") == "BONSLY")
check(_girl["event"].get("gift_item") == {"BONSLY_CARD": 1} and _lib["event"].get("world") == "orre_bonsly",
      "the Libra's Bonsly runs (orre_bonsly); the girl gives the Bonsly Card")
_scn = {s.get("flag") for a in ("PHENAC_CITY", "PYRITE_TOWN") for s in _tm5[a].get("scenes") or []}
check({"orre_nascour_door", "xd_deep_sand", "xd_pyrite_chase", "xd_pyrite_folly"} <= _scn,
      "the flavour scenes: Nascour at the Mayor's door, the deep sand, Pyrite's camera chase, the officer and Folly & Trudly")
for _f in ("xd_bonsly_fled", "xd_le_analyzer"):
    _st5.story_flags[_f] = True
_subs = [m[1] for m in _pda.mail(g)]
check("A novel!" in _subs and "Chobin!" in _subs, "Acri's e-mail (the ringtone that scared Bonsly), Kaminko's about Chobin")

print("G6) Hyper Mode (Colosseum's Shadows) and Reverse Mode (XD's), as the games")
from src.pokemon import natures as _nat
from src.states.battle_shadow import ShadowBattle as _SB


class _Rng:
    def __init__(self, *v):
        self.v = list(v)

    def random(self):
        return self.v.pop(0) if self.v else 0.99

    def choice(self, xs):
        return list(xs)[0]


check(set(_sh.NATURE_GROUP) == set(_nat.NATURES) and all(abs(sum(w) - 100) < 1 for w in _sh.HYPER_ACTS.values()),
      "every one of the 25 natures has its Hyper Mode group; each group's odds add to 100%")
_col = _mk(9348)
_sh.make_shadow(g, _col)
_col.nature = "ADAMANT"
_xdm = _mk(9441)
_sh.make_shadow(g, _xdm)
check(_sh.mode_of(g, _col) == "hyper" and _sh.mode_of(g, _xdm) == "reverse", "Colosseum's Shadows go into Hyper Mode, XD's into Reverse Mode")
check(abs(_sh.hyper_enter_chance(_col) - 0.30) < 1e-9 and not _sh.try_hyper(g, _col, "TACKLE", _Rng(0.0))
      and not _sh.try_hyper(g, _xdm, "SHADOW-RUSH", _Rng(0.0)) and _sh.try_hyper(g, _col, "SHADOW-RUSH", _Rng(0.1)) and _sh.in_mode(_col),
      "Hyper Mode: only on a Shadow Rush order, by nature and bars (Adamant, full gauge: 30%)")
_xdm.shadow["gauge"] = _xdm.shadow["max"]
_c0 = _sh.reverse_chance(g, _xdm)
_xdm.shadow["gauge"] = 1
_c4 = _sh.reverse_chance(g, _xdm)
_xdm.shadow["gauge"] = _xdm.shadow["max"]
check(_c0 == 0 and abs(_c4 - 0.30) < 1e-9, f"Reverse Mode: Makuhita never at a full gauge, 30% once nearly open ({_c0}, {_c4})")
check(_sh.item_blocked(g, _col, "POTION") and not _sh.item_blocked(g, _col, "JOY_SCENT") and not _sh.item_blocked(g, _xdm, "POTION"),
      "no items but Scents in Hyper / Reverse Mode")
_rec = _sh.to_record(_col)
_col2 = _mk(9348)
_sh.from_record(_col2, _rec)
check(_col2.shadow["hyper"], "Hyper Mode lasts after the battle (saved with it)")
_g0 = _col.shadow["gauge"]
_said = _sh.call(g, _col)
check(not _sh.in_mode(_col) and 224 <= _g0 - _col.shadow["gauge"] <= 225 and any("trainer's call" in x for x in _said),
      f"CALL brings it round and opens its heart by its nature's amount (Adamant 225: {_g0 - _col.shadow['gauge']})")


class _FB(_SB):
    def __init__(self):
        self.game, self.chosen_move, self.hp = g, None, {}

    def _label(self, m):
        return m.display_name.upper()

    def _hp(self, m):
        return self.hp.get(id(m), m.current_hp)

    def _max_hp(self, m):
        return m.get_max_hp()

    def _adjust_hp(self, m, d, floor=0):
        self.hp[id(m)] = self._hp(m) + d

    def stat_mult(self, m, s):
        return 1

    def _level(self, m):
        return m.level


_fb = _FB()
_fb.chosen_move = "SHADOW-RUSH"
_stop, _l = _fb._shadow_before_move(_col, _Rng(0.1))
_in = _sh.in_mode(_col)
_stop2, _l2 = _fb._shadow_before_move(_col, _Rng(0.5))
_rush = _fb._hyper_rush is _col
_fb.chosen_move = "TACKLE"
_stop3, _l3 = _fb._shadow_before_move(_col, _Rng(0.5, 0.45))   # (Adamant: 20 move, 10 trainer, 10 player, then 10 hit self)
_hp3 = _fb._hp(_col)
check(_stop and _in and any("HYPER MODE" in x for x in _l) and not _stop2 and _rush and _stop3 and "It attacked itself!" in _l3
      and _hp3 < _col.current_hp, f"in battle: going in takes the turn; Shadow Rush goes ahead (90% crit); other orders may be ignored ({_l3})")
_col.shadow["hyper"] = False
_fb.hp = {}
_fb._shadow_acted = {id(_xdm)}
_ent = _fb._shadow_end_of_turn(_xdm, _Rng(0.0))
_xdm.shadow["gauge"] = 1
_fb._shadow_acted = {id(_xdm)}
_ent2 = _fb._shadow_end_of_turn(_xdm, _Rng(0.0))
_chip = _fb._shadow_end_of_turn(_xdm, _Rng(0.0))
_lost = _xdm.current_hp - _fb._hp(_xdm)
check(not _ent and _ent2 and _chip and abs(_lost - _xdm.get_max_hp() // 16) <= 1,
      f"Reverse Mode: after a move (none at a full gauge), then a sixteenth of its HP each turn's end ({_lost})")

print(f"##### {fails} failures")
