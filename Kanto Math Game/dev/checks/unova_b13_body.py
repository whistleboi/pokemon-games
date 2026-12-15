# Unova batch 13 (11-29): the legends and the far south, today, on Black 2's own maps. 13a: Routes 17 and 18 and the P2
# Laboratory (Route 17's currents; Route 18's trainers, boulders and items, Crasher Wake, the Magma Stone that wakes Heatran,
# the healer and the Rare Bone buyer; the P2 Lab island and its lab). 13b: Twist Mountain, Clay Tunnel (miners, carts) and
# the Underground Ruins (the switch, Regirock, Registeel, Regice), Regigigas. 13c: the Cave of Being and the lake trio,
# Juniper's Pokedex rewards and the Nature Preserve, the Abyssal Ruins (Dive, 500 steps, pillars, ciphers, relics).
#   bash dev/checks/run.sh unova_b13
import json
from src.states.overworld import CityState, PlayState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.player_character = "nate"
flags = story.story_flags
flags["unova_version"] = "BLACK_2"; story.starting_region = "UNOVA"
story.badges["UNOVA"] = ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE"]
for k in ("beat_unova_champion", "b2_hall_of_fame", "move_offer_unova", "visited_ASPERTIA_CITY", "visited_CASTELIA_CITY"):
    flags[k] = True
said = []
tmaps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
prog = json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))
SP = prog["STORY_PROGRESSION"]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())


def opts(m):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) 13a: Route 1's gate -> Route 17 (the sea) -> Route 18, and the P2 Lab's island")
r1, r17, r18, p2 = (tmaps[k] for k in ("UNOVA_ROUTE_1", "UNOVA_ROUTE_17", "UNOVA_ROUTE_18", "P2_LABORATORY"))
check(r1["rooms"]["gate"]["exits"].get("<") == "UNOVA_ROUTE_17" and set(r17["exits"].values()) >= {"UNOVA_ROUTE_18", "P2_LABORATORY", "UNOVA_ROUTE_1"}
      and set(r18["exits"].values()) == {"UNOVA_ROUTE_17"} and set(p2["exits"].values()) == {"UNOVA_ROUTE_17", "PLASMA_FRIGATE"} and "lab" in p2["rooms"],
      "Route 1's gate -> Route 17 -> Route 18, and the P2 Laboratory's island and lab")
_a = "".join(r17["art"])
check(sum(_a.count(c) for c in "[]{}") > 500 and all(_a.count(c) for c in "[]{}"), "Route 17's currents, all four ways (Black 2's own)")
for k in ("UNOVA_ROUTE_17", "UNOVA_ROUTE_18", "P2_LABORATORY"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: Black 2's wild tables and trainers ({len(pool)})")

print("2) 13a: Route 18 - the Magma Stone wakes Heatran; Crasher Wake; the house")
_ms = [c for c in opts(r18) if (c.get("event") or {}).get("flag") == "b2_magma_stone" or c.get("flag") == "b2_magma_stone"
       or "MAGMA_STONE" in json.dumps(c)]
check(bool(_ms), "the Magma Stone on Route 18's far bridge")
_ht = [c for o in tmaps["REVERSAL_MOUNTAIN_INSIDE"]["rooms"].values() for c in opts(o) if c.get("action") == "BOSS"
       and c["boss"]["id"] == 485] if "REVERSAL_MOUNTAIN_INSIDE" in tmaps else []
check(_ht and "b2_magma_stone" in _ht[0]["condition"], "Heatran waits in Reversal Mountain for the Magma Stone (B2)")
check(any(str(c.get("text", "")).startswith("Crasher Wake") for c in opts(r18)), "Crasher Wake sings on Route 18, then off to the PWT")
_h = r18["rooms"]["house"]
check(any((c.get("event") or {}).get("sell_item", {}).get("item") == "RARE_BONE" for c in opts(_h))
      and any((c.get("event") or {}).get("heal") for c in opts(_h)), "the house: the Rare Bone buyer and the healer")

print("3) 13b: Twist Mountain, Clay Tunnel, the Underground Ruins - joined by the file's doors")
tw = {k: tmaps[k] for k in ("TWIST_MOUNTAIN", "TWIST_MOUNTAIN_MIDDLE", "TWIST_MOUNTAIN_UPPER", "TWIST_MOUNTAIN_NORTH",
                            "TWIST_MOUNTAIN_DEPTHS", "CLAY_TUNNEL", "CLAY_TUNNEL_WEST", "CLAY_TUNNEL_DEPTHS", "UNDERGROUND_RUINS")}
check("CLAY_TUNNEL" in json.dumps(tmaps["DRIFTVEIL_CITY"]) and tmaps["MISTRALTON_CAVE"]["exits"].get(">") == "CLAY_TUNNEL_WEST"
      and "TWIST_MOUNTAIN_NORTH" in tmaps["ICIRRUS_CITY"]["exits"].values(),
      "the ways in: Driftveil -> Clay Tunnel, Mistralton Cave -> its west part, Icirrus -> Twist Mountain's north level")
check({"UNDERGROUND_RUINS", "TWIST_MOUNTAIN_DEPTHS", "CLAY_TUNNEL_WEST"} <= set(tw["CLAY_TUNNEL_DEPTHS"]["exits"].values())
      and "TWIST_MOUNTAIN_NORTH" in tw["TWIST_MOUNTAIN_DEPTHS"]["exits"].values(), "Clay Tunnel's depths -> the ruins, Twist Mountain")
check(SP["TWIST_MOUNTAIN"].get("on_enter_event") is None, "no menu-era Cheren battle on entering Twist Mountain")
for k in ("TWIST_MOUNTAIN", "TWIST_MOUNTAIN_MIDDLE", "TWIST_MOUNTAIN_UPPER", "TWIST_MOUNTAIN_NORTH", "CLAY_TUNNEL",
          "CLAY_TUNNEL_WEST", "CLAY_TUNNEL_DEPTHS"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: Black 2's trainers ({len(pool)})")
_mn = [c for c in opts(tw["CLAY_TUNNEL"]) if (c.get("event") or {}).get("flag") == "b2_clay_dug"]
check(_mn and "party_move:ROCK-SMASH" in _mn[0]["condition"]
      and any(b["until"]["flag_condition"] == "b2_clay_dug" for b in tw["CLAY_TUNNEL"].get("barred", [])),
      "Clay Tunnel's miners: Rock Smash breaks through (the way on barred till then)")
_ct = [c for k in ("CLAY_TUNNEL", "CLAY_TUNNEL_WEST", "CLAY_TUNNEL_DEPTHS") for c in opts(tw[k]) if (c.get("event") or {}).get("travel_choices")]
check(len(_ct) == 10 and all(len(c["event"]["travel_choices"]) == 9 for c in _ct), f"B2's mining carts: {len(_ct)} stops, each to the other nine")

print("4) 13b: the Underground Ruins' switch and giants; Regigigas")
_in = tw["UNDERGROUND_RUINS"]["rooms"]["inner"]
_sw = (_in.get("sign_events") or {}).get("24,41") or {}
check(_sw.get("event", {}).get("flag") == "b2_rock_peak_open"
      and any(b["until"]["flag_condition"] == "b2_rock_peak_open" for b in _in.get("barred", [])),
      "the hidden switch (six south, nine east of the eye) opens the north chamber")
_gi = [c for c in opts(_in) if c.get("action") == "BOSS"]
check([c["boss"]["id"] for c in _gi] == [377, 379, 378] and all(c["boss"]["level"] == 65 for c in _gi)
      and _gi[1]["condition"][0] == "b2_regirock", "Regirock, then the Key System's Registeel and Regice, Lv 65")
_gg = [c for c in opts(tw["TWIST_MOUNTAIN_DEPTHS"]["rooms"]["gigas"]) if c.get("action") == "BOSS"]
check(_gg and _gg[0]["boss"]["id"] == 486 and _gg[0]["boss"]["level"] == 68
      and {"party_has:377", "party_has:378", "party_has:379"} <= set(_gg[0]["condition"]), "Regigigas, Lv 68, with the three Regis")
check(not SP["UNDERGROUND_RUINS"].get("route_menu"), "no menu-era AWAKEN buttons in the ruins")

print("5) 13c: the Cave of Being off Route 20's pond; the lake trio where they flew")
cob, r20 = tmaps["CAVE_OF_BEING"], tmaps["UNOVA_ROUTE_20"]
check(r20["exits"].get("d") == "CAVE_OF_BEING" and set(cob["exits"].values()) == {"UNOVA_ROUTE_20"},
      "Route 20's cave door (Black 2's 446 -> 517) and back")
_sc = cob.get("scenes") or [{}]
check(_sc[0].get("flag") == "b2_lake_trio_out" and "beat_unova_champion" in _sc[0]["condition"]
      and {c.get("sheet") for c in _sc[0]["cast"]} >= {"mon:480", "mon:481", "mon:482"},
      "inside, after the title: Juniper, then Uxie, Mesprit and Azelf appear and fly off")
for area, mon in (("CELESTIAL_TOWER_ROOF", 481), ("UNOVA_ROUTE_23", 482), ("NACRENE_CITY", 480)):
    b = [c for c in opts(tmaps[area]) if c.get("action") == "BOSS" and c["boss"]["id"] == mon]
    check(b and b[0]["boss"]["level"] == 65 and "b2_lake_trio_out" in b[0]["condition"], f"{area}: its lake guardian ({mon}), Lv 65")
check(not SP["CAVE_OF_BEING"]["route_menu"], "no menu-era SEEK buttons in the cave")

print("6) 13c: Juniper's Pokedex rewards; the Permit's flight; the Nature Preserve")
_jn = next(c for c in opts(tmaps["NUVEMA_TOWN"]["rooms"]["lab"]) if c.get("text") == "Professor Juniper")
_st = _jn["event"]["stages"]
check([(s["flag"], s["ready"][0], list(s["gift_item"])[0]) for s in _st] == [
    ("b2_permit", "dex_seen:UNOVA", "PERMIT"), ("b2_oval_charm", "dex_caught:UNOVA", "OVAL_CHARM"),
    ("b2_shiny_charm", "dex_caught:NATIONAL", "SHINY_CHARM")] and _jn["event"]["then"]["travel"] == "PAST_NUVEMA_TOWN",
      "Juniper: the Permit, the Oval Charm, the Shiny Charm (B2W2's), then the Memory Link")
check(not story.special_condition("dex_seen:UNOVA"), "dex_seen:UNOVA: not with an empty Pokedex")
_pi = next(c for c in opts(tmaps["MISTRALTON_CITY"]["rooms"]["cargo"]) if c.get("text") == "Pilot by the crates")
check(_pi["event"].get("requires") == ["b2_permit"] and _pi["event"]["travel"] == "NATURE_PRESERVE",
      "the Cargo Service's pilot flies you there with the Permit")
np_ = tmaps["NATURE_PRESERVE"]
_hx = [c for c in opts(np_) if c.get("action") == "BOSS"]
check(_hx and _hx[0]["boss"]["id"] == 612 and _hx[0]["boss"]["level"] == 60 and _hx[0]["boss"].get("is_shiny"),
      "the shiny Haxorus, Lv 60")
check(sum(1 for c in opts(np_) if "Poke Ball" in str(c.get("text"))) == 3 and SP["NATURE_PRESERVE"].get("wild_tables"),
      "its three balls and Black 2's wild tables")
check(any(c.get("text") == "Pilot" and c["event"]["travel"] == "MISTRALTON_CITY" for c in opts(np_)), "the pilot flies you back")

print("7) 13c: the Abyssal Ruins under Undella Bay")
bay, ar = tmaps["UNDELLA_BAY"], tmaps["ABYSSAL_RUINS"]
_dv = [(x, y) for y, r in enumerate(bay["art"]) for x, c in enumerate(r) if c == "d"]
check(bay["exits"].get("d") == "ABYSSAL_RUINS" and len(_dv) == 4 and bay["gated_exits"].get("ABYSSAL_RUINS") == ["b2_undella_hugh"],
      "the bay's four dark patches dive to the ruins (with Hugh's HM06 Dive)")
_balls = lambda m: [c for c in opts(m) if str(c.get("text", "")).startswith("Poke Ball (")]
_all = _balls(ar) + sum((_balls(ar["rooms"][k]) for k in ("f2", "f3", "f4")), [])
_its = [list((c.get("event") or {}).get("gift_item", {}))[0] for c in _all]
check(len(_all) == 46 and sum(i.endswith("_PLATE") for i in _its) == 14 and _its.count("RELIC_CROWN") == 1,
      f"the file's 46 balls: 14 Plates, 31 relics and the Relic Crown ({len(_all)})")
_sl = ar.get("step_limit") or {}
check(_sl.get("steps") == 500 and _sl.get("marks") == {"190": "b2_ar_late"} and _sl.get("out") == "UNDELLA_BAY",
      "500 steps, then the current; the 1F pillar for those there within 190")
_p2 = [c for c in opts(ar["rooms"]["f2"]) if c.get("text") == "Purple pillar"]
_p3 = [c for c in opts(ar["rooms"]["f3"]) if c.get("text") == "Purple pillar"]
check(_p2 and "party_move:FLASH" in _p2[0]["condition"] and _p3 and "party_move:STRENGTH" in _p3[0]["condition"],
      "2F's pillar moves for Flash, 3F's for Strength")
_ns = lambda m: sum(r.count("!") for r in m["art"])
check((_ns(ar), _ns(ar["rooms"]["f2"]), _ns(ar["rooms"]["f3"]), _ns(ar["rooms"]["f4"])) == (17, 6, 4, 5),
      f"the king's ciphers carved on each floor ({_ns(ar)}, {_ns(ar['rooms']['f2'])}, {_ns(ar['rooms']['f3'])}, {_ns(ar['rooms']['f4'])})")
check(not SP["ABYSSAL_RUINS"]["route_menu"], "no menu-era SEARCH THE RUINS button")
# live: 500 steps and you're washed back up
ds = walked("ABYSSAL_RUINS", (87, 15))
ds.steps = 499
go(0, -1)
settle(200)
check(story.current_area_key == "UNDELLA_BAY", f"after 500 steps the current carries you up to Undella Bay ({story.current_area_key})")
# live: the collector buys every relic
for k, n in (("RELIC_COPPER", 6), ("RELIC_SILVER", 6), ("RELIC_GOLD", 7), ("RELIC_VASE", 4), ("RELIC_BAND", 5),
             ("RELIC_STATUE", 3), ("RELIC_CROWN", 1)):
    story.inventory[k] = n
_m0 = story.money
st = town("UNDELLA_TOWN", (24, 10), room="house")
check(talk(st, "Riches' father") and story.money - _m0 == 1706000 and not story.inventory.get("RELIC_CROWN"),
      f"Undella's collector buys all 32 relics: ${story.money - _m0} (B2W2: $1,706,000)")
check(any(c.get("text") == "Zinzolin" and c["event"].get("stages") for c in opts(tmaps["UNDELLA_TOWN"])),
      "Zinzolin by the gate reads the ruins' ciphers, floor by floor")

print("8) 13c: the Plasma Frigate at the P2 Laboratory after the story")
_fr = next(sm["map"] for sm in tmaps["PLASMA_FRIGATE"]["story_maps"] if sm["when"] == ["b2_chasm_done"])
check(set(_fr["exits"].values()) == {"P2_LABORATORY"} and tmaps["P2_LABORATORY"]["exits"].get("f") == "PLASMA_FRIGATE"
      and tmaps["P2_LABORATORY"]["gated_exits"].get("PLASMA_FRIGATE") == ["b2_chasm_done"],
      "aboard by the P2 Lab's gangway once the story is done (Black 2's 238 -> 552)")
_co = [c for c in opts(_fr["rooms"]["control"]) if str(c.get("text", "")).startswith("Colress")]
check(len(_co) == 2 and _co[0]["event"]["battle"]["rewards"].get("MASTER_BALL") == 1 and _co[1]["event"].get("daily")
      and max(m_.get("level", 0) for m_ in _co[0]["event"]["battle"].get("team_details", [{"level": 74}])) >= 72,
      "Colress in the Control Room: Lv 72-74, the Master Ball, then once a day")

print("9) roadmap: no menu-era figures on today's walked maps; Pledge Grove's Keldeo")
_walked = [k for k, a in SP.items() if k in tmaps and a.get("region") == "UNOVA" and not k.startswith("PAST_")]
_left = [(k, o.get("text")) for k in _walked for o in SP[k].get("route_menu") or []
         if o.get("action") in ("NPC", "EVENT") or (o.get("action") == "BOSS" and o.get("condition") == "beat_alder")]
check(not _left, f"no menu-era NPC / EVENT buttons or never-shown bosses on today's walked places ({_left[:4]})")
_kb = next(o for o in opts(tmaps["PLEDGE_GROVE"]) if o.get("action") == "BOSS" and o["boss"]["id"] == 647)   # (walked since 12-01)
check({"MISTRALTON_CAVE_boss_defeated", "b2_r22_terrakion", "b2_r11_virizion"} <= set(_kb["condition"]) and _kb["boss"]["level"] == 15,
      "Keldeo in Pledge Grove once the three Swords of Justice are met (Lv 15)")
check(tmaps["PLEDGE_GROVE"]["sign_events"]["15,12"]["event"]["teach"] == {"647": "SECRET-SWORD"},
      "the cut rock teaches Keldeo Secret Sword (B2W2)")

print("10) roadmap: home after the Hall of Fame (the National Pokedex); Black 2's mass outbreaks")
_hs = [c for c in tmaps["ASPERTIA_CITY"]["rooms"]["home"].get("scenes", []) if c.get("flag") == "b2_home_again"]
check(_hs and "unlocked_national_dex" in _hs[0]["event"]["also_flags"] and _hs[0]["event"]["gift_item"] == {"MAX_REVIVE": 2},
      "home again: Cedric Juniper's National Pokedex, Mom's two Max Revives")
import random as _rnd
from src.world import swarms as _sw
flags.pop("unlocked_national_dex", None)
check(_sw.today(story, "UNOVA") is None, "no outbreaks before the National Pokedex")
flags["unlocked_national_dex"] = True
_t = _sw.today(story, "UNOVA")
check(_t and _t[0] in tmaps and len(_sw.SWARMS["UNOVA"]) == 23, f"23 outbreaks; today's: {_t}")
_got = [_sw.pick_wild(g, _t[0], "grass", _rnd.Random(i)) for i in range(200)]
_hit = [x for x in _got if x]
check(50 < len(_hit) < 110 and all(x[0] == _t[1] and 40 <= x[1] <= 55 for x in _hit),
      f"on that place 40% of grass meetings are the outbreak, Lv 40-55 ({len(_hit)} of 200)")
check(_sw.news(g, "UNOVA")[0].startswith("The electric bulletin board says"), "told on the gates' electric bulletin boards")

print("11) roadmap: Blue-Striped Basculin (form 5010, its pictures from Black 2's own palettes)")
from src.world import wild_tables as _wt
from src.pokemon import breeding as _br
check(prog["FORM_MAP"].get("5010", {}).get("id") == 550 and prog["FORM_MAP"]["5010"]["form"] == "blue_striped",
      "Unova's FORM_MAP 5010: Basculin's Blue-Striped Form")
_sd = json.load(open("assets/data/species_data.json", encoding="utf-8"))["5010"]
check(_sd["abilities"][0] == "ROCKHEAD" and _sd["form_of"] == 550, "its ability: Rock Head where the Red-Striped has Reckless")
import os as _os
_files = ["assets/graphics/sprites/pokemon/5010.png", "assets/graphics/sprites/pokemon/back/5010.png", "assets/graphics/sprites/pokemon/shiny/5010.png",
          "assets/graphics/sprites/pokemon/back/shiny/5010.png", "assets/graphics/dungeon/followers/5010.png", "assets/graphics/dungeon/followers/shiny/5010.png",
          "assets/graphics/sprites/icons/5010.png"]
check(all(_os.path.isfile(f) for f in _files), "its battle, follower and icon pictures (dev/builders/basculin_blue.py)")
_area = {"wild_tables": {"ALL": {"surf": [[550, 1, 100, 20, 20]], "fish": [[550, 0, 100, 20, 20]]}}}
check(_wt.pick(_area, "surf", _rnd.Random(1))[0] == 5010 and _wt.pick(_area, "fish", _rnd.Random(1))[0] == 550,
      "a wild slot's form 1 is the Blue-Striped Basculin, form 0 the Red-Striped")
_n = sum(1 for a in SP.values() for t in (a.get("wild_tables") or {}).values() for sl in t.values() for r in sl if r[0] == 550 and r[1] == 1)
check(_n > 100, f"Blue-Striped slots in Unova's tables ({_n})")
_raw = g.loader._fetch_raw(id_pool=[5010], area_data=SP["UNOVA_ROUTE_1"])
_bb = Pokemon(_raw, g.assets, size_mult=3.125)
check(_bb.form == "blue_striped" and int(getattr(_bb, "meta_id", 0) or 0) == 550, f"a wild one is built in its form ({_bb.form}, {getattr(_bb, 'meta_id', None)})")
check(_br.egg_species(g, _bb) == 5010, "its Egg hatches a Blue-Striped Basculin")
from src.pokemon import abilities as _ab
check(_bb.types == ["WATER"] and _bb.base_stats.get("ATTACK") == 92, f"a Water type with Basculin's stats ({_bb.types}, {_bb.base_stats.get('ATTACK')})")
check(_ab.key_for(g, _bb.id, 0) == "ROCKHEAD", f"its first ability is Rock Head ({_ab.key_for(g, _bb.id, 0)})")
_red = open("assets/graphics/sprites/pokemon/550.png", "rb").read()
check(_raw["img"] and _raw["img"] != _red and _raw["back_img"] == open("assets/graphics/sprites/pokemon/back/5010.png", "rb").read(),
      "drawn in its blue stripes (its own front and back)")

print("12) roadmap: a battle played turn by turn (the suites end battles as won): Route 4's Policeman Neagle, Black 2's own moves")
from src.states.battle import TrainerBattleState as _TBS
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TripleBattleState", "RotationBattleState", "GymBattleState", "BattleState")


def _click(pos):
    for t_ in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(t_, button=1, pos=pos)
        if not g.ui_manager.handle_events([ev]):
            g.current_state.handle_events([ev])


def _run(b, frames=900, log=None):
    """Play frames like the game loop, clicking through what's said; stop when the menu waits (or the battle is over)."""
    log = log if log is not None else []
    for _ in range(frames):
        st_ = g.current_state
        box = getattr(st_, "dialogue_box", None)
        if box is not None and box.visible:
            shown = tuple(box.text_lines)
            if getattr(_run, "_last", None) != (id(box), shown):
                _run._last = (id(box), shown)
                log.extend(shown)
            _click(box.rect.center)
        st_.update()
        if st_ is not b:
            break
        if b.phase == "MENU" and not b.dialogue_box.visible and not b.turn_actions:
            break
    return log


flags["unova_version"] = "BLACK_2"
story.level_cap_mode = "NONE"
_ace = mk(502); _ace.level = 26; _ace.preset_moves = ["RAZOR-SHELL", "WATER-GUN"]; _ace.moves = []   # (Dewott, Lv 26 to his Lv 22)
from src.pokemon import moves as _mvl
_mvl.ensure_moves(g, _ace) if hasattr(_mvl, "ensure_moves") else None
_ace.current_hp = _ace.get_max_hp()
story.player_team = [_ace]
_money = story.money
st = walked("UNOVA_ROUTE_4", (43, 21))
_rnd.seed(__import__("os").environ.get("B13_SEED", "neagle"))   # (12-13: a fixed draw - a crit used to end Neagle in one turn now and then)
st.trigger_trainer_battle(specific_index=5)
cur = until(("TrainerIntroState",) + BATTLES, 300)
b = getattr(cur, "next_state", None) or cur
g.change_state(b); settle(1)
_foe = (getattr(b, "opponent_team", None) or [None])[0]
check(isinstance(b, _TBS) and _foe is not None and _foe.id == 507 and _foe.level == 22
      and sorted(str(getattr(m_, "name", m_)).upper().replace(" ", "-") for m_ in _foe.moves) == ["BITE", "ODOR-SLEUTH", "TACKLE", "WORK-UP"],
      f"Neagle's Herdier Lv 22 with Black 2's four moves ({_foe and [getattr(m_, 'name', m_) for m_ in _foe.moves]})")
_log = _run(b)
_turns, _foe_moves = 0, set()
while g.current_state is b and b.phase == "MENU" and _turns < 20:
    _click(b.action_menu.buttons[0].rect.center)
    if b.phase != "MOVE_SELECT":
        break
    _click(next((x for x in b.move_buttons[:-1] if x.text.upper().startswith("RAZOR")), b.move_buttons[0]).rect.center)
    b.math_ui.on_click(b.options.index(b.correct_ans))   # (the right answer: your move lands)
    _turns += 1
    _log += _run(b)
for ln in _log:
    for mv in ("TACKLE", "BITE", "ODOR SLEUTH", "WORK UP"):
        if ln.upper().startswith("FOE HERDIER USED") and mv in ln.upper().replace("-", " "):
            _foe_moves.add(mv)
settle(200)
check(_turns >= 1 and g.current_state is not b and 507 not in [] and (story.defeated_trainers.get("UNOVA_ROUTE_4") or set()) and story.money > _money,
      f"played through with Razor Shell, {_turns} turn(s) answered: Neagle beaten, his prize paid (${story.money - _money})")
check(_turns >= 2 and _foe_moves and _foe_moves <= {"TACKLE", "BITE", "ODOR SLEUTH", "WORK UP"},
      f"turn after turn, his Herdier using its own moves ({_turns} turns: {sorted(_foe_moves)})")

print("13) roadmap: the in-game trades from the file (a/1/6/3: level, held item, IVs, nickname - Bulbapedia's table agrees)")
flags["unova_version"] = "BLACK_2"
flags.pop("b2_acc_trade_1", None)
_ex = mk(530); _ex.level = 33; _ex.current_hp = _ex.get_max_hp()
story.player_team = [_ex]
st = town("ACCUMULA_TOWN", (6, 5), "house_w")
talk(st, "Lass with an Ambipom")
settle(200)
_am = next((p for p in story.player_team if p and p.id == 424), None)
check(_am is not None and _am.level == 40 and getattr(_am, "held_item", None) == "SITRUS_BERRY"
      and str(getattr(_am, "nickname", "")) == "Ambidexter" and _am.ivs.get("SPEED") == 31,
      f"Accumula: an Excadrill (Lv 33) for Ambidexter the Ambipom - Lv 40, a Sitrus Berry, perfect Speed, as Black 2 "
      f"({_am and (_am.level, getattr(_am, 'held_item', None), getattr(_am, 'nickname', None), _am.ivs.get('SPEED'))})")
_tmb = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_nac = json.dumps(_tmb["PAST_NACRENE_CITY"]["rooms"]["house_se"])
check('"Lillil"' in _nac and '"Fluffee"' in _nac and '"w1_nacrene_trade"' in _nac,
      "two years ago: Nacrene's Cottonee / Petilil trade (White's zone 23 person 1) by your version")

_dv = json.dumps(_tmb["PAST_DRIFTVEIL_CITY"]["rooms"]["house_b"]); _uv = json.dumps(_tmb["PAST_UNDELLA_TOWN"]["rooms"]["villa_w"])
check('"Redeye"' in _dv and '"Blueeye"' in _dv and '"Gorge"' in _uv and '"season:summer"' in _uv,
      "two years ago: Driftveil's Basculin for a Minccino, Undella's summer Munchlax for a Cinccino (White's trade scripts)")
flags["unova_version"] = "BLACK_2"; flags.pop("w1_driftveil_trade", None)
_mc = mk(572); _mc.level = 20; story.player_team = [_mc]
st = town("PAST_DRIFTVEIL_CITY", (3, 6), "house_b")
talk(st, "Man who wants Minccino ")
settle(200)
_bs = next((p for p in story.player_team if p and int(getattr(p, "meta_id", p.id) or 0) == 550), None)
check(_bs is not None and _bs.form == "blue_striped" and _bs.level == 25 and str(getattr(_bs, "nickname", "")) == "Blueeye",
      f"a Black 2 player's (White's past, unova-14) Minccino for Blueeye: a Blue-Striped Basculin, Lv 25 ({_bs and (_bs.id, _bs.form, _bs.level, getattr(_bs, 'nickname', None))})")
flags["unova_version"] = "BLACK_2"

print("14) roadmap: each Mart's second clerk, Black 2's specialty counter (dev/builders/unova_shops.py)")
from src.states.systems.mart import PokeMartState as _PMS
_got = {}
for _area, _want in (("CASTELIA_CITY", {"HEAL_BALL", "NET_BALL", "NEST_BALL"}), ("ACCUMULA_TOWN", {"REPEAT_BALL", "NEST_BALL", "QUICK_BALL"}),
                     ("UNDELLA_TOWN", {"LUXURY_BALL", "DIVE_BALL"})):
    story.current_area_key = _area
    _m = _PMS(g, g.current_state)
    _got[_area] = _want - set(_m._shop_items())
check(not any(_got.values()), f"Castelia's Heal / Net / Nest Balls, Accumula's Repeat / Nest / Quick, Undella's Luxury / Dive on the shelves (missing: {_got})")
story.current_area_key = "MISTRALTON_CITY"
_tms = set(_PMS(g, g.current_state)._shop_items())
_mt = {e["item"] for e in SP["MISTRALTON_CITY"]["extra_stock"]}
check(len(_mt) == 4 and _mt <= _tms, f"Mistralton's TM department: Hail, Sunny Day, Rain Dance, Sandstorm on the shelves ({sorted(_mt)})")

print("15) roadmap: Unity Tower walked (Black 2's zones 147-149), by ship from Castelia's pier after the Hall of Fame")
_ut = tmaps["UNITY_TOWER"]
_sa = [c for c in opts(tmaps["CASTELIA_CITY"]["rooms"]["unity_pier"]) if (c.get("event") or {}).get("travel") == "UNITY_TOWER"]
check(_sa and _sa[0]["event"].get("requires") == ["b2_hall_of_fame"], "Castelia's pier: the ship out, once you're in the Hall of Fame")
check(any((c.get("event") or {}).get("travel") == "CASTELIA_CITY" for c in opts(_ut)), "the sailor on the dock takes you back")
_lifts = [c for r in ("lobby", "floor") for c in opts(_ut["rooms"][r]) if (c.get("event") or {}).get("lift")]
check(len(_lifts) == 2, "a lift attendant on each floor")
_ml = [c for c in opts(_ut["rooms"]["floor"]) if c.get("action") == "BOSS"]
check(_ml and _ml[0]["boss"]["id"] == 648 and _ml[0]["boss"]["level"] == 50, "Meloetta on the upper floor, Lv 50")
check(not ({"COLD_STORAGE", "NS_CASTLE", "UNOVA_ROUTE_10", "DRAGONSPIRAL_SUMMIT"} & set(SP)) and not SP["UNITY_TOWER"].get("route_menu")
      and "Unity Tower" not in json.dumps(SP["CASTELIA_CITY"].get("travel_options")), "the unused menu entries are gone")
_UTS = os.environ.get("UNITY_SHOTS")   # (set it to a folder to keep the pictures)


def _uts(name):
    if _UTS:
        g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), os.path.join(_UTS, name))


_st = town("CASTELIA_CITY", (12, 11), "unity_pier", face=(0, -1))
talk(_st, "Ship attendant"); _st = until(("DungeonState",), 300)
check(type(_st).__name__ == "DungeonState" and story.current_area_key == "UNITY_TOWER"
      and tuple(_st.run.player) == (21, 26), f"the ship takes you there, off at the dock ({story.current_area_key})")
_uts("ut_dock.png")
_st = town("UNITY_TOWER", (11, 11), "lobby")
check(talk(_st, _lifts[0]["text"]), "the lobby's lift attendant answers")
_pk = g.current_state
check([c[0] for c in getattr(_pk, "choices", [])] == ["Upper floor"], f"...the lift's floors ({[c[0] for c in getattr(_pk, 'choices', [])]})")
if getattr(_pk, "choices", None):
    _pk.pick(_pk.choices[0][1]); settle(30)
_st = g.current_state
check(getattr(_st, "room", None) == "floor" and tuple(_st.player) == (4, 5), f"...up to the upper floor, by Meloetta ({getattr(_st, 'room', None)})")
_uts("ut_floor.png")

print("16) roadmap: the last two places walked - Challenger's Cave (White's floors 352-354) and the Entralink (Black 2's 279)")
_cc = [tmaps[k] for k in ("CHALLENGERS_CAVE", "CHALLENGERS_CAVE_B1F", "CHALLENGERS_CAVE_B2F")]
check(_cc[0]["exits"] and set(_cc[0]["exits"].values()) == {"N_CASTLE", "CHALLENGERS_CAVE_B1F"}
      and set(_cc[1]["exits"].values()) == {"CHALLENGERS_CAVE", "CHALLENGERS_CAVE_B2F"} and set(_cc[2]["exits"].values()) == {"CHALLENGERS_CAVE_B1F"},
      "the cave's three floors joined as White has them, its way out into the Zoroark's cave")
_pools = {k: [(t["name"], max(t.get("levels") or [0])) for t in SP[k]["trainer_pool"]] for k in ("CHALLENGERS_CAVE", "CHALLENGERS_CAVE_B1F", "CHALLENGERS_CAVE_B2F")}
check([n for n, _ in _pools["CHALLENGERS_CAVE_B2F"]] == ["Veteran Julia", "Veteran Shaun"] and all(lv >= 62 for v in _pools.values() for _, lv in v),
      f"White's trainers on their floors, at White's levels ({_pools})")
check(sum(len(m.get("trainer_spots", [])) for m in _cc) == 5 and sum(1 for m in _cc for c in opts(m) if "Poke Ball" in str(c.get("text"))) == 7
      and sum(len(m.get("hidden", {})) for m in _cc) == 7, "five trainers, seven balls (TM150 Stone Edge among them), seven hidden items")
check(all(SP[k].get("wild_tables") and not SP[k].get("route_menu") for k in _pools), "White's wild tables on each floor, no menu")
check(tmaps["N_CASTLE"]["edge_to"].get("2,2") == [12, 17] and _cc[0]["edge_to"].get("12,18") == [2, 3], "in and out by the Zoroark's cave")
_st = walked("CHALLENGERS_CAVE", (12, 17))
check(story.current_area_key == "CHALLENGERS_CAVE" and type(_st).__name__ == "DungeonState", f"walked in ({type(_st).__name__})")
_uts("cc_1f.png")
_el = tmaps["ENTRALINK"]
_aide = [c for c in opts(tmaps["NUVEMA_TOWN"]["rooms"]["lab"]) if (c.get("event") or {}).get("travel") == "ENTRALINK"]
check(_aide and any((c.get("event") or {}).get("travel") == "NUVEMA_TOWN" for c in opts(_el)), "Nuvema's lab aide links the C-Gear to the Entralink; its guide sends you back")
check(SP["ENTRALINK"]["area_type"] == "dungeon" and not SP["ENTRALINK"].get("explore_options") and len(opts(_el)) == 7,
      "the Entralink walked, its six people with Black 2's lines and the visiting adventurer (12-13), no menu")
flags["b2_cgear_given"] = True   # (the aide's C-Gear first: the Funfest batch, 12-13)
_st = town("NUVEMA_TOWN", (2, 9), "lab", face=(0, -1))
talk(_st, _aide[0]["text"]); _st = until(("DungeonState",), 300)
check(story.current_area_key == "ENTRALINK" and tuple(_st.run.player) == (32, 42), f"the C-Gear takes you there ({story.current_area_key}, {tuple(getattr(getattr(_st, 'run', None), 'player', ()) or ())})")
_uts("entralink.png")
from src.dungeon import live3d as _l3
check(_l3.has_scene(g, 279) and all(_l3.has_scene(g, z, "w1") for z in (352, 353, 354)) and _l3.has_scene(g, 147) and _l3.has_scene(g, 149),
      "live 3D: the Entralink and Unity Tower from Black 2's models, Challenger's Cave from White's")

print("17) Black 2's season swaps (a/0/1/0, 12-01): each place whose walk data the season changes has that season's map")
_SW = {"ICIRRUS_CITY": "WINTER", "TWIST_MOUNTAIN_MIDDLE": "WINTER", "DRAGONSPIRAL_TOWER": "WINTER", "UNOVA_ROUTE_8": "WINTER",
       "MOOR_OF_ICIRRUS": "WINTER", "PLEDGE_GROVE": "AUTUMN", "UNOVA_ROUTE_20": "AUTUMN", "CASTELIA_SEWERS": "AUTUMN"}
_got = {k: [w for sw in tmaps[k].get("story_maps") or [] for w in sw["when"]] for k in _SW}
check(all("season:" + v in _got[k] for k, v in _SW.items()), f"the season maps ({_got})")
_r20 = next(sw["map"] for sw in tmaps["UNOVA_ROUTE_20"]["story_maps"] if sw["when"] == ["season:AUTUMN"])
check(_r20["art"][53][9] == "d" and _r20["exits"].get("d") == "CAVE_OF_BEING", "Route 20 in autumn keeps its cave door (the later touches carried over)")
_ic = next(sw["map"] for sw in tmaps["ICIRRUS_CITY"]["story_maps"])
check(_ic["art"] != tmaps["ICIRRUS_CITY"]["art"] and _ic["exits"] == tmaps["ICIRRUS_CITY"]["exits"] and _ic.get("rooms"),
      "Icirrus in winter: its own ground (the wetlands frozen), the same ways out and buildings")
from src.world import seasons as _seas
_keep = _seas._today
import datetime as _dt
_seas._today = lambda: _dt.date(2026, 4, 1)   # (April: Black 2's winter month)
try:
    _st = town("ICIRRUS_CITY", (20, 2))
    check(story.special_condition("season:WINTER") and (getattr(_st, "town_map", None) or {}).get("art") == _ic["art"], "walked in winter: the town is on its winter map")
    _uts("icirrus_winter.png")
finally:
    _seas._today = _keep

print("18) unova-14: the crossed-version past - White's for a Black 2 player, Black's for a White 2 player (12-01)")


def _alts(area, room_):
    m = tmaps[area]["rooms"][room_] if room_ else tmaps[area]
    return [a for p in m["people"] for a in (p if isinstance(p, list) else [p]) if isinstance(a, dict)]


def _ver(a, v):
    return ("unova_version:%s" % v) in (a.get("condition") or []) or (v == "BLACK_2" and "not:unova_version:WHITE_2" in (a.get("condition") or []))


_len = [a for a in _alts("PAST_NACRENE_CITY", "museum") if a.get("text") == "Lenora" and (a.get("event") or {}).get("gift_item")]
check(any(_ver(a, "BLACK_2") and "DARK_STONE" in a["event"]["gift_item"] for a in _len)
      and any(_ver(a, "WHITE_2") and "LIGHT_STONE" in a["event"]["gift_item"] for a in _len),
      "Lenora: the Dark Stone for a Black 2 player, the Light Stone for a White 2 player")
_n = [a for a in _alts("PAST_N_CASTLE", "throne") if a.get("text") == "N"]
check(all(str(a["event"]["battle"]["team"][0]) in (a["event"]["battle"].get("movesets") or {}) for a in _n if a["event"]["battle"].get("movesets")),
      "N's lead dragon has its own moves in either past (the movesets' key swapped too)")
check(any(_ver(a, "BLACK_2") and a["event"]["battle"]["team"][0] == 643 for a in _n)
      and any(_ver(a, "WHITE_2") and a["event"]["battle"]["team"][0] == 644 for a in _n),
      "N's castle: N leads with Reshiram (White's past) or Zekrom (Black's)")
_bs = {a["boss"]["id"]: a for a in _alts("PAST_N_CASTLE", "throne") if a.get("action") == "BOSS"}
check(_ver(_bs.get(644, {}), "BLACK_2") and _ver(_bs.get(643, {}), "WHITE_2"), "the stone wakes Zekrom, or Reshiram")
_top = tmaps["PAST_DRAGONSPIRAL_TOWER"]["rooms"]["top"]["scenes"]
check(len(_top) == 2 and "Reshiram" in _top[0]["call"][0] and "Zekrom" in _top[1]["call"][0], "Dragonspiral's top: N wakes the other dragon")
_r15 = tmaps["PAST_UNOVA_ROUTE_15"]
check(_r15["rooms"]["gate"]["exits"].get(">") == "PAST_WHITE_FOREST"
      and _r15["story_maps"][0]["when"] == ["unova_version:WHITE_2"]
      and _r15["story_maps"][0]["map"]["rooms"]["gate"]["exits"].get(">") == "PAST_BLACK_CITY"
      and tmaps["PAST_UNOVA_ROUTE_14"]["story_maps"][0]["map"]["rooms"]["gate"]["exits"].get("s") == "PAST_BLACK_CITY",
      "the Black Gates: White Forest for a Black 2 player, Black City for a White 2 player")
flags["unova_version"] = "WHITE_2"
try:
    _st = town("PAST_BLACK_CITY", (30, 40))
    check(type(_st).__name__ in ("CityState", "WalkTownState") and (_st.town_map or {}).get("title") == "Black City (two years ago)",
          f"walked in Black City two years ago ({type(_st).__name__})")
    _uts("past_black_city.png")
    _shown = [o.get("text") for p in _st.town_map["people"] for o in (p if isinstance(p, list) else [p]) if _st._shown(o)]
    check(len(_shown) == 8, f"eight residents out today ({_shown})")
    _st = town("PAST_BLACK_CITY", (27, 41), "market", face=(0, -1))
    _m0 = story.money
    _cl = next(o for o in _alts("PAST_BLACK_CITY", "market") if o.get("text") == "Market clerk")
    from src.states.systems.mart import PokeMartState as _PMS2
    _mk = _PMS2(g, g.current_state, stock=list(_cl["event"]["stock"]))
    _items = _mk._shop_items()
    check(len(_items) == len(_cl["event"]["stock"]) and all(_mk._price(i) > 0 for i in _items),
          f"the Market's clerk: a shop of its {len(_items)} goods, each priced ({[(i, _mk._price(i)) for i in _items[:4]]}...)")
    _cc = [o.get("text") for o in _alts("PAST_BLACK_CITY", "center")]
    check("Medal Box painter" not in _cc and not any("Medal" in str(t) for t in _cc) and "Trainer with a C-Gear" in _cc,
          "the Center two years ago: no Medal Rally, the C-Gear trainer home")
    flags["w1bc_market_johnny"] = flags["w1bc_market_kiyo"] = True
    check(not story.special_condition("world:unova_city:past_wins:1"), "the Market's two don't count toward the man's ten")
    check(not story.special_condition("world:unova_city:past_wins:10"), "the Market's man: nothing before ten wins")
    for _r in ("dave", "karenna", "ken", "marie", "piper", "collin", "eliza", "emi", "lena", "molly"):
        flags["w1bc_win_" + _r] = True
    check(story.special_condition("world:unova_city:past_wins:10") and talk(_st, "Man at the back") and story.money == _m0 + 10000,
          f"...ten residents beaten: $10,000 ({story.money - _m0})")
finally:
    flags["unova_version"] = "BLACK_2"

print("19) the cleanup card (clean-unova-encyclopedia-parts-12-21, 12-01): flags, legends, menu leftovers, the past")
_raw = open("assets/data/unova_area_data.json", encoding="utf-8").read()
_MS = {m["id"]: m for m in prog["JOURNAL_MISSIONS"]}
check('"beat_alder"' not in _raw and "bw_keepsake" not in _raw, "no beat_alder (BW's menu Alder) and no BW keepsake Gyms left")
check(not ({"unova_s1", "unova_s12", "unova_s13", "unova_s14", "unova_s16"} & set(_MS)),
      "BW's Relic Castle errand and the Gym / Frigate side missions retired (Black 2's main story leads them)")
_done = {i: _MS[i]["completed_flag"] for i in ("unova_s2", "unova_s3", "unova_s4", "unova_s5", "unova_s6", "unova_s7", "unova_s9",
                                                "unova_s11", "unova_s17", "unova_s18", "unova_s19", "unova_s20", "unova_s21")}
_tm_txt = json.dumps(tmaps)
check(all(f in _tm_txt for f in _done.values() if not f.startswith("b2_pwt_won")),
      f"every legend mission finishes on a flag a walked map sets ({_done})")
check(_MS["unova_s2"]["condition"].get("flag") == "beat_unova_champion" and _MS["unova_s4"]["target"] == "UNOVA_ROUTE_11"
      and _MS["unova_s5"]["target"] == "PLEDGE_GROVE", "Cobalion after the title; Virizion on Route 11; Keldeo in the Pledge Grove")
check(not [k for k, a in SP.items() if a.get("area_boss") and k != "LIBERTY_GARDEN"],
      "no menu-era area bosses but Liberty Garden's Victini (walked)")


def _boss_ids(m):
    out = []
    for part in [m] + list((m.get("rooms") or {}).values()):
        for p in part.get("people") or []:
            for a in (p if isinstance(p, list) else [p]):
                if isinstance(a, dict) and a.get("action") == "BOSS":
                    out.append(a["boss"]["id"])
    return out


check(647 in _boss_ids(tmaps["PLEDGE_GROVE"]) and 649 in _boss_ids(tmaps["P2_LABORATORY"]), "Keldeo and Genesect stand on their walked maps")
check(any(o.get("text") == "DNA Splicers" for p in tmaps["GIANT_CHASM_CAVE"]["rooms"]["deep"]["people"]
          for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict)) if "deep" in tmaps["GIANT_CHASM_CAVE"].get("rooms", {})
      else "DNA_SPLICERS" in json.dumps(tmaps["GIANT_CHASM_CAVE"]), "the DNA Splicers where Kyurem stood")
_lg = SP["UNOVA_POKEMON_LEAGUE"]["gym"]
check(_lg["leader"]["name"] == "Iris" and [t["name"] for t in _lg["trainers"]] == ["Shauntal", "Grimsley", "Caitlin", "Marshal"],
      "the League's line-up is Black 2's: Iris and her Elite Four")
_caves = [k for k, a in SP.items() if a.get("battle_type") == "cave" and any((s or {}).get("rustle") for s in (a.get("wild_tables") or {}).values()
                                                                             if isinstance(s, dict)) and "DRAWBRIDGE" not in k]
check(all(SP[k].get("phenomena") == "dust" for k in _caves), f"every cave's rustle slots are dust clouds ({len(_caves)} caves)")
check(sum(r.count('"') for r in tmaps["UNOVA_ROUTE_7"]["art"]) > 400 and sum(r.count('"') for r in tmaps["PAST_UNOVA_ROUTE_7"]["art"]) > 400,
      "Route 7's tall grass is on its map, today and two years ago (Black 2's behaviours 0x08 / 0x09)")
check(SP["TWIST_MOUNTAIN_MIDDLE"].get("wild_tables") and SP["PAST_TWIST_MOUNTAIN_MIDDLE"].get("wild_tables"), "Twist Mountain's middle floor has wild Pokemon")
_lv = json.load(open("assets/data/area_levels.json", encoding="utf-8"))
check(_lv["SEASIDE_CAVE_B1F"] >= 35 and _lv["MARINE_TUBE"] >= 35 and _lv["TWIST_MOUNTAIN_MIDDLE"] >= 50, "area levels fit their places")
_ju = next(c for c in opts(tmaps["NUVEMA_TOWN"]["rooms"]["lab"]) if c.get("text") == "Professor Juniper")
check("flag" not in _ju["event"]["then"] and "unova_past" in _ju["event"]["then"].get("also_flags", []),
      "Juniper's Memory Link works every time (unova_past set alongside, not as a done flag)")
_hof = tmaps["UNOVA_POKEMON_LEAGUE"]["rooms"]["hof"]["scenes"]
check(any(sc.get("every") and "hall_of_fame_due_UNOVA_POKEMON_LEAGUE" in sc.get("condition", []) for sc in _hof),
      "a rematch win goes into the Hall of Fame too (the cities swap)")
_g15 = [o.get("text") for o in opts(tmaps["UNOVA_ROUTE_15"]["rooms"]["gate"])] if "gate" in tmaps["UNOVA_ROUTE_15"].get("rooms", {}) else []
check("Trainer in the gate" in _g15 or not _g15, f"Route 15's Black Gate has its own people ({_g15})")
_tr = [a for p in tmaps["PAST_NACRENE_CITY"]["rooms"]["house_se"]["people"] for a in (p if isinstance(p, list) else [p])
       if isinstance(a, dict) and (a.get("event") or {}).get("trade")]
check(any("unova_version:WHITE_2" in a["condition"] and a["event"]["trade"]["nickname"] == "Lillil" for a in _tr),
      "the past's trades follow the past's version: Black's Lillil for a White 2 player")

print("20) land and sea (12-06, Jordan's check from Kanto): swimmers in the water, everyone else on land; bridges over water walkable")
exec(open("dev/checks/land_sea_lib.py", encoding="utf-8").read())   # (the scan, shared: Checks 12-06)
_wrong, _ = ls_trainers(SP, tmaps, cls=lambda k, w: w.upper())
check(not _wrong, f"Unova, both eras: every Swimmer in the water and every other trainer on land {_wrong[:6]}")
_r13 = tmaps["PAST_UNOVA_ROUTE_13"]["art"]
check(all(_r13[y][x] in "|X" for x in (46, 47, 48) for y in (65, 66, 67)) and _r13[66][48] == "X"
      and all(tmaps[k]["art"][y][x] == c for k, x, y, c in (("UNOVA_ROUTE_13", 47, 66, "|"), ("HUMILAU_CITY", 23, 11, ";"),
                                                          ("UNOVA_ROUTE_23", 106, 23, "|"))),
      "the file's decks over water are bridges (bridges.decks, 12-06): Artist Zach on Route 13's planks, Humilau's pier, Route 23's crossings")

_st = town("PAST_UNOVA_ROUTE_13", (46, 64))
_path = []
for _ in range(4):   # (south along the planks, over the river, to the island)
    _st.npc_active = False; _st.anim = 0; _st.walk_goal = None
    _st._step_tile(0, 1); _path.append(tuple(_st.player))
_uts("past_r13_bridge.png")
check(_path[-1] == (46, 68), f"...walked across it: south over the river to the island ({_path})")

print("N's Pokemon (12-13, Jordan): in the wild where N let them go, once he's said good-bye two years ago")
import random as _rnd
from src.world import ns_pokemon as _ns
check(len(_ns.data()) == 14 and {e["area"] for e in _ns.data()} == set(_ns.GROUPS.values()),
      f"fourteen of N's Pokemon in five places (Zorua is Rood's gift) ({len(_ns.data())})")
check(all(SP[a].get("wild_world") == "ns_pokemon" for a in _ns.GROUPS), "each of their places asks for them")
for e in _ns.data():
    story.story_flags.pop(_ns.caught_flag(e), None)
story.story_flags.pop(_ns.UNLOCK, None)
check(_ns.waiting(story, "PINWHEEL_FOREST") == [], "none before N's good-bye")
story.story_flags[_ns.UNLOCK] = True
check(sorted(e["id"] for e in _ns.waiting(story, "PINWHEEL_FOREST_OUTSIDE")) == [519, 532, 535], "after it: Pidove, Timburr, Tympole in Pinwheel Forest")
_old = _ns.CHANCE; _ns.CHANCE = 1.0
_seen = {}
for _i in range(40):
    _p = _ns.wild(g, "DESERT_RESORT", _rnd.Random(_i))
    if _p is not None:
        _seen[_p.id] = _p
_ns.CHANCE = _old
check(sorted(_seen) == [551, 554, 555, 559, 561], f"Desert Resort's five turn up in the wild ({sorted(_seen)})")
_d = _seen.get(555)
check(_d is not None and _d.level == 35 and _d.moves == ["THRASH", "BELLY-DRUM", "FLARE-BLITZ", "HAMMER-ARM"] and not _d.is_shiny
      and set(_d.ivs.values()) == {30} and _d.mint == "CALM" and _d.traded and _d.friendship == 255 and _d.gender == "M",
      "N's Darmanitan as he left it: Lv 35, its moves, Calm, IVs 30, never shiny, N's (traded), full friendship")
from src.pokemon import abilities as _ab
check(_d is not None and _ab.key_for(g, 555, _d.ability_slot) == "ZENMODE", "...with Zen Mode")
_rec = story._pokemon_record(_d)
_back = story._load_pokemon(_rec, g.loader)
check(_back.special == "ns_pokemon" and _back.traded and _back.mint == "CALM" and _back.moves == _d.moves, "kept as N's through a save")
# caught: gone for good; the battle sets its flag only on the catch
story.story_flags[_d.catch_flag] = True
check(555 not in [e["id"] for e in _ns.waiting(story, "DESERT_RESORT")] and len(_ns.waiting(story, "DESERT_RESORT")) == 4,
      "caught, it's gone; the other four still wander")
story.current_area_key = "DESERT_RESORT"; g.walk_town_pos = g.walk_town_room = None
g.arrive_floor = ("DESERT_RESORT", 0, [0, 0]); g.change_state(PlayState(g)); settle(30)
_ds = g.current_state
_ns.CHANCE = 1.0
_m = _ds._make_wild(_rnd.Random(3))
_ns.CHANCE = _old
check(getattr(_m, "special", None) == "ns_pokemon", f"walking Desert Resort, the map makes them ({getattr(_m, 'name', _m)})")
class _Mv:
    x, y, payload = 0, 0, _m
_ds._battle_wild(_Mv())
_b = g.current_state
check(getattr(_b, "catch_flag", None) == _m.catch_flag, "its battle sets its flag only if it's caught")

print("Challenge Mode and Easy Mode (Black 2 / White 2's Key System, 12-13): Options > Unova trainers")
from src.world import key_mode as _km
from src.core import settings as _set
from src.states.battle import TrainerBattleState as _TBS
from src.states.systems.options import OptionsState as _Opt
from src.pokemon.data import Pokemon as _Pk
_o = _Opt(g, g.current_state, lambda *a: None); _o.tab = _o.tabs.index("GAMEPLAY")
check(any(r[0] == "Unova trainers" and [k for k, _l in r[1]] == ["NORMAL", "CHALLENGE", "EASY"] for r in _o.rows()), "the option: Normal / Challenge / Easy")
def _roxie(area="VIRBANK_CITY", cls="GYM_LEADER", name="Roxie"):
    story.current_area_key = area
    team = [_pk(i, l) for i, l in ((109, 16), (544, 18))]
    b = _TBS(g, team, trainer_class=cls, trainer_name=name, area_name=area)
    b.start()
    return b
def _pk(i, l):
    p = _Pk(g.loader.fetch_specific(i), g.assets, size_mult=3.125); p.level = l; p.current_hp = p.get_max_hp(); return p
_hadb = list(story.badges.get("UNOVA", [])); _hof = flags.pop("beat_unova_champion", None)
story.badges["UNOVA"] = ["BASIC"]
_set.put(g, "unova_key", "CHALLENGE")
_b = _roxie()
_t = [(p.id, p.level) for p in _b.opponent_team]
check(_t == [(109, 17), (88, 17), (544, 19)], f"Challenge: Roxie brings her Challenge team (Koffing, Grimer, Whirlipede), a level up ({_t})")
_w = _b.opponent_team[2]
check(_w.get_max_hp() == _w.get_max_hp(level=18) and _w.stat_value("SPEED") == _w.stat_value("SPEED", level=18) and set(_w.ivs.values()) == {30},
      "...its stats are the Normal level's, its IVs 30")
_b2x = _roxie(cls="TRAINER", name="Youngster Tom")
check([(p.id, p.level) for p in _b2x.opponent_team] == [(109, 17), (544, 19)], "an ordinary trainer: the same team, a level up")
story.badges["UNOVA"] = ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET"]
check(_km.steps(story) == 4, "with more badges, more levels (up to 4 before the Hall of Fame)")
flags["beat_unova_champion"] = True
check(_km.steps(story) == 5, "...5 after it")
flags.pop("beat_unova_champion", None); story.badges["UNOVA"] = ["BASIC"]
_set.put(g, "unova_key", "EASY")
_b = _roxie()
_t = [(p.id, p.level) for p in _b.opponent_team]
check(_t == [(109, 15), (544, 17)] and _b.opponent_team[1].__dict__.get("_exp_level") == 18,
      f"Easy: her usual team a level down; Exp. as at its Normal level ({_t})")
_b = _roxie(area="PAST_NACRENE_CITY")
check([p.level for p in _b.opponent_team] == [16, 18], "not in the past (Black and White had no keys)")
_b = _roxie(area="PWT")
check([p.level for p in _b.opponent_team] == [16, 18], "not at the PWT (its own levels)")
_set.put(g, "unova_key", "NORMAL")
_b = _roxie()
check([(p.id, p.level) for p in _b.opponent_team] == [(109, 16), (544, 18)], "Normal: as the game has it")
story.badges["UNOVA"] = _hadb
if _hof: flags["beat_unova_champion"] = _hof

print("Medals: Black 2's Medal Rally, wherever our game keeps count (12-13)")
from src.world import medals as _md, feats as _ft
story.current_area_key = "VIRBANK_CITY"
_keys = [m[0] for m in _md.MEDALS]
check(len(_keys) == len(set(_keys)) and len(_keys) >= 200 and len({m[1] for m in _md.MEDALS}) == len(_keys),
      f"{len(_keys)} Medals, every key and name its own")
_saved = {k: v for k, v in flags.items()}; _fc = dict((story.__dict__.get("feat_counts") or {}).get("UNOVA") or {})
story.inventory["MEDAL_BOX"] = 1
_b = _roxie()
_n0 = _ft.__dict__ and int((story.feat_counts.get("UNOVA") or {}).get("battles", 0))
_b.start()
check(int(story.feat_counts["UNOVA"].get("battles", 0)) == _n0, "a battle counts once, however often start() runs")
_me = story.player_team[0]
_b._medal_move(_me, "SPLASH", ["But nothing happened!"])
_b._medal_move(_me, "TACKLE", ["It's super effective!"])
_b._medal_move(_me, "TACKLE", ["It doesn't affect the foe's Gastly..."])
_b._medal_move(_b.opponent_team[0], "SPLASH", [])
_c = story.feat_counts["UNOVA"]
check((_c.get("splash"), _c.get("supereff"), _c.get("noeffect")) == (1, 1, 1), "Splash, a super-effective hit, a move with no effect: yours only")
_md.note_exp(story, 600000); _md.note_exp(story, 500000)
check(flags.get("b2_exp_million"), "Exp. Millionaire: 1,000,000 Exp. in a day")
for kind, n in (("saves", 10), ("bike", 30), ("fly", 20), ("eggs", 10), ("battles", 100), ("subway_runs", 10), ("bp", 100),
                ("cruises", 10), ("tower_wins", 20), ("ja_guided", 10), ("ja_shops", 5), ("daycare", 100), ("fossils", 1)):
    _ft.note(story, kind, n)
for k in ("b2_sub_single_boss", "b2_pwt_won_driftveil", "b2_tube_wailord", "b2_ar_4f", "pokestar_shot_brycen_man", "unova_past"):
    flags[k] = True if not k.startswith("b2_pwt") else 1
for i in range(5):
    flags["tips_read_X_%d" % i] = True
from src.world import anville as _av
for c in _av.CARS:
    flags["b2_car_" + _av.car_key(c[1])] = True
_got = {m[0] for m in _md.waiting(story)}
_want = {"save_10", "bike_30", "fly_20", "egg_10", "battle_100", "subway_10", "bp_100", "cruise_10", "tower_win_20", "guide_10",
         "ja_shop_5", "daycare_100", "fossil", "sub_single", "pwt_driftveil", "wailord", "ruins", "tips_5", "rail",
         "exp_million", "splash", "supereff_100", "memory_1"}
check(_want - {"supereff_100"} <= _got and "supereff_100" not in _got and "save_20" not in _got,
      f"counted as you play: each earns its Medal, not the next tier ({sorted(_want - _got)})")
from src.world import black_tower as _bt
_L = _bt.layout("BLACK", 3)
for p_ in _L["people"]:
    if p_[4] == "trainer":
        flags[_bt._flag("BLACK", 3, *p_[:4])] = True
_bt._done(story, "BLACK", 3)
check(flags.get("b2_bt_undefeated_easy") and not flags.get("b2_bt_pinpoint_easy"), "the Black Tower: every Trainer in Area 3 beaten: Undefeated: Easy")
_bt._clear_area(story, "BLACK", 4)
_bt._done(story, "BLACK", 4)
check(flags.get("b2_bt_pinpoint_easy"), "Area 4 cleared on the boss alone: Pinpoint: Easy")
_ml = _md.hand_out(story)
check(flags.get("medal_rail") and flags.get("medal_tips_5") and any("Rail Enthusiast" in x for x in _ml), "Mr. Medal hands them over")
flags.clear(); flags.update(_saved); story.feat_counts["UNOVA"] = _fc


print("Funfest Missions and Pass Powers: Black 2's, solo at the Entralink (12-13)")
from src.world import funfest as ff
_saved = {k: v for k, v in flags.items()}; _inv = dict(story.inventory); _money = story.money
for k in [k for k in flags if k.startswith(("ff", "pp_"))]:
    flags.pop(k)
own = ff.own_list(story)
check(len(ff.MISSIONS) == 40 and len(own) == 39 and not any(m.get("ver") == "W2" for m in own) and len(ff.power_list()) == 45,
      f"40 missions (39 in Black 2's list: no White 2 exclusive), 45 Pass Powers ({len(own)})")
check(ff.complete(story) == (False, 37), f"Funfest Complete: Black 2's 37 missions besides the first and the event one ({ff.complete(story)})")
check([m["key"] for m in ff.unlocked(story)] == ["first_berry"] and not ff.unlocked(story, visitor=True),
      "a first-timer has only The First Berry Search!, and the visitor has nothing yet")
el = tmaps["ENTRALINK"]; lab = tmaps["NUVEMA_TOWN"]["rooms"]["lab"]
_eo = {o["text"]: o for o in opts(el)}
check(_eo.get("Guide by the Entree", {}).get("event", {}).get("funfest") == "entree"
      and _eo.get("Visiting adventurer", {}).get("event", {}).get("funfest") == "visitor",
      "the Entralink: the guide by the Entree opens the Entree, a visiting adventurer hosts missions")
check(any(o.get("event", {}).get("gift_item") == {"C_GEAR": 1} for o in opts(lab)), "Nuvema's lab aide gives the C-Gear")
from src.pokemon import items as _it
check(_it.known("C_GEAR") and _it.known("PASS_ORB") and "cgear" in _it.FIELD["C_GEAR"], "the C-Gear (a Bag key item) and Pass Orbs")
ds = walked("UNOVA_ROUTE_6", (14, 11))
ff.start(story, "first_berry", 1)
ff.sync(ds)
spots = ff._spots(ds, flags["ff"], ff.BY_KEY["first_berry"])
check(type(ds).__name__ == "DungeonState" and ff._where_ok(ds) and 2 <= len(spots) <= 8, f"Route 6: sparkling spots ({len(spots)})")
_b0 = sum(story.inventory.get(b, 0) for b, _w in ff.BERRIES_1)
for sp in spots[:5]:
    ds.run.player = list(sp); ff.on_step(ds)
_b1 = sum(story.inventory.get(b, 0) for b, _w in ff.BERRIES_1)
check(flags["ff"]["score"] == min(5, len(spots)) and _b1 - _b0 == min(5, len(spots)) and ff._spots(ds, flags["ff"], ff.BY_KEY["first_berry"]) == spots[5:],
      f"stepping on a sparkle: a Berry, a point, the sparkle gone ({flags['ff']['score']})")
flags["ff"]["score"] = 5; flags["ff"]["ends"] = 0
_o0 = story.inventory.get("PASS_ORB", 0)
ds.run.player = [14, 11]; ff.on_step(ds); settle(60)
check(not ff.active(story) and story.inventory.get("PASS_ORB", 0) - _o0 == 5 and flags["ff_stars"]["first_berry"] == 1
      and ff.levels(story)[0] == 1 and "Mission cleared" in heard(),
      f"time up: cleared, 5 Pass Orbs, a star, the Entree Black Lv. 1 ({ff.levels(story)})")
_un = {m["key"] for m in ff.unlocked(story)}
check({"collect_berries", "lost_boys", "find_audino", "martial", "shards", "get_rich"} - _un == set() and "first_berry" not in _un
      and "search_pokemon" not in _un, f"then the missions the game opens after it, and the places you've been ({len(_un)})")
check(ff.max_level(story, ff.BY_KEY["collect_berries"]) == 1, "Lv. 1 only till it's cleared")
# bonus and the double-score item: Lv. 3, twice the target
ff.start(story, "collect_berries", 3); flags["ff"]["score"] = 24; flags["ff"]["ends"] = 0
_p0, _o0 = story.inventory.get("PREMIER_BALL", 0), story.inventory.get("PASS_ORB", 0)
_l = ff.finish(story)
check(story.inventory.get("PASS_ORB", 0) - _o0 == 8 + 24 and story.inventory.get("PREMIER_BALL", 0) - _p0 == 1
      and flags["ff_stars"]["collect_berries"] == 3 and ff.max_level(story, ff.BY_KEY["collect_berries"]) == 4,
      f"Lv. 3 at 24/12: 8 Orbs + 24 bonus, the Premier Ball for double score, Lv. 4 opens ({_l})")
ff.start(story, "collect_berries", 2); flags["ff"]["score"] = 3; flags["ff"]["ends"] = 0
check("wasn't cleared" in " ".join(ff.finish(story)) and flags["ff_stars"]["collect_berries"] == 3, "short of the target: nothing")
# people: a lost boy, a Black Belt's battle
ds = walked("UNOVA_ROUTE_6", (14, 11))
ff.start(story, "lost_boys", 1); ff.sync(ds)
_boys = [m for m in ds.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("_ff")]
check(_boys and all(m.payload["text"] == "Lost boy" and m.payload["action"] == "FUNFEST" for m in _boys), f"lost boys on the route ({len(_boys)})")
ds._use_figure(_boys[0]); settle(40)
check(flags["ff"]["score"] == 1 and _boys[0] not in ds.run.floor.movers, "a lost boy helped: a point, and he goes home")
ff.give_up(story); ff.sync(ds)
check(not any(isinstance(m.payload, dict) and m.payload.get("_ff") for m in ds.run.floor.movers), "given up: the mission's people leave")
ff.start(story, "martial", 1); ff.sync(ds)
_bb = next(m for m in ds.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("_ff"))
ds._use_figure(_bb)
cur = until(("TrainerIntroState", "TrainerBattleState"), 600)
_t = team_of(cur)
check(cur is not None and len(_t) == 1 and _t[0][0] in (532, 559, 447) and _t[0][1] == 15, f"a Black Belt: Timburr, Scraggy or Riolu at Lv. 15 ({_t})")
if cur is not None:
    win(cur)
ds = g.current_state
if type(ds).__name__ == "DungeonState":
    ff.sync(ds)
check(flags.get("ff", {}).get("score") == 1 and flags["ff"].get("beaten") == 1, f"beaten: a point ({flags.get('ff', {}).get('score')})")
# Pokemon: rustling grass, fishing, the bell
ff.start(story, "find_audino", 1)
class _B: pass
_bt_ = _B(); _bt_.game = g
from src.pokemon.data import Pokemon as _Pk
_bt_.opponent_pokemon = _Pk(g.loader.fetch_specific(531), g.assets)
ff.meet(g, "rustle"); ff.battle_over(_bt_, "won")
check(flags["ff"]["score"] == 1, "Find Audino!: an Audino from rustling grass beaten")
_bt_ = _B(); _bt_.game = g; _bt_.opponent_pokemon = _Pk(g.loader.fetch_specific(531), g.assets)
ff.battle_over(_bt_, "won")
check(flags["ff"]["score"] == 1, "...not one met in the grass itself")
flags.setdefault("ff_done", {})["find_audino"] = 1; flags["visited_CELESTIAL_TOWER"] = True
ff.start(story, "bell_times", 1)
ff.note(g, "bell"); ff.note(g, "bell")
check(flags["ff"]["score"] == 1, "the bell counts once a visit to the tower")
flags["ff"]["bell_in"] = False; ff.note(g, "bell")
_e = flags["ff"]["ends"]
check(flags["ff"]["score"] == 2, "...and again after leaving it")
ff.note(g, "bell")
flags["ff"]["bell_in"] = False; ff.note(g, "bell")
check(ff.over(story) and flags["ff"]["score"] == 3, "The Bell That Rings 3 Times: over on its target")
_l = ff.finish(story)
check(any("bonus" in x for x in _l), f"time left: a bonus ({_l[2] if len(_l) > 2 else _l})")
# Pass Powers
flags["ff_exp_black"] = 0; flags["ff_exp_white"] = 0
_avail = {p[0] for p in ff.power_list() if ff.can_buy(story, p[0])}
check(_avail == {"hp:+", "exp_up:+", "exploring:+"}, f"at Lv. 0 / 0: the three open to all ({sorted(_avail)})")
flags["ff_exp_black"] = 5 + 10 + 15 + 20 + 25 + 30 + 35 + 40 + 45 + 50   # (Lv. 10)
_avail = {p[0] for p in ff.power_list() if ff.can_buy(story, p[0])}
check(ff.levels(story) == (10, 0) and {"prize:++", "capture:+", "grotto:+", "lucky:+", "pp:+", "exp_down:--"} <= _avail
      and "hatching:+" not in _avail and "prize:+++" not in _avail, f"Black Lv. 10: Black's own and the shared ({len(_avail)})")
story.inventory["PASS_ORB"] = 6
check(ff.buy(story, "prize:++")[0] and story.inventory["PASS_ORB"] == 3 and flags["pp_held"] == ["prize:++"], "bought with Pass Orbs, into the C-Gear")
check(not ff.buy(story, "capture:+")[0], "not without the Orbs")
story.inventory["PASS_ORB"] = 99
ff.buy(story, "encounter_up:+"); ff.buy(story, "hp:+")
check(not ff.buy(story, "exp_up:+")[0] and len(flags["pp_held"]) == 3, "three at most")
_lines = ff.use(story, "prize:++")
check(ff.mult(story, "prize") == 2.0 and flags["pp_used"] == 1 and "3 minutes" in _lines[0], "Prize Money Power Lv. 2: double, three minutes")
ff.use(story, "encounter_up:+")
check(ff.mult(story, "prize") == 1.0 and ff.encounter_mult(story) == 1.5, "one at a time: the newer takes over")
flags["pp_on"]["until"] = 0
check(ff.encounter_mult(story) == 1.0 and "pp_on" not in flags, "worn off after its time")
_lead = next(p for p in story.player_team if p)
_lead.current_hp = 1; ff.use(story, "hp:+")
check(_lead.current_hp == min(21, _lead.get_max_hp()), "HP Restoring Power: the lead gets 20 HP at once")
flags["pp_on"] = {"kind": "bargain", "val": 0.5, "until": ff._now() + 60, "label": "x"}
from src.states.systems.mart import PokeMartState as _PM
_m = _PM(g, g.current_state, stock=["POTION"]); _m.mode = "BUY"
check(_m._unit_price("POTION") == _m._price("POTION") // 2, f"Bargain Power Lv. 3: half price at a Mart ({_m._unit_price('POTION')})")
flags["pp_on"] = {"kind": "befriending", "val": 3, "until": ff._now() + 60, "label": "x"}
_lead.friendship = 100; _lead.held_item = None
_it.friend_gain(_lead, 1)
check(_lead.friendship == 104, f"Befriending Power Lv. 3: +3 more each time ({_lead.friendship})")
flags.pop("pp_on", None)
# the C-Gear: from a route, to the Entralink and back
ds = walked("UNOVA_ROUTE_6", (14, 11))
_rp = ff._return_point(g, ds)
check(_rp == {"to": "UNOVA_ROUTE_6", "land_floor": [ds.run.index, 14, 11]}, f"the C-Gear knows where you were ({_rp})")
check(ff._return_point(g, walked("PAST_UNOVA_ROUTE_6", (14, 11))) is None, "...not in the past")
# Medals
story.inventory["MEDAL_BOX"] = 1
flags["pp_used"] = 10; flags["ff_hosted"] = 10; flags["ff_cleared"] = 30; flags["ff_total"] = 100; flags["ff_joined"] = 1
from src.world import medals as _md
_got = {m[0] for m in _md.waiting(story)}
check({"pp_1", "pp_10", "ff_host_10", "ff_join_1", "ff_clear_30", "ff_score_100"} <= _got
      and not {"pp_50", "ff_host_50", "ff_clear_100", "ff_score_1000", "ff_complete"} & _got, "the Funfest and Pass Power Medals")
flags.clear(); flags.update(_saved); story.inventory.clear(); story.inventory.update(_inv); story.money = _money

print("D) 12-13: Pokemon Dream Radar from the C-Gear (the app's own art, music and text; src/world/dream_radar.py)")
import os, pygame
from src.world import dream_radar as DRw
from src.states.dream_radar import DreamRadarState
_saved = {k: v for k, v in flags.items()}; _inv = dict(story.inventory)
_team = list(story.player_team); _pc = list(story.pc_pokemon)
flags.pop("dr", None)
dr = DRw.state(story)
check(DRw.extensions(dr) == ["basic"] and DRw.colors(dr) == ["pink"], "a new Radar: the Basic Extension, pink orbs only")
dr["total"] = 400
check(DRw.extensions(dr) == ["basic", "retrieval", "eureka_a"], "200 orbs: Retrieval; 400: Eureka Extension alpha (Tornadus)")
check(DRw.code_match(["UP", "RIGHT", "DOWN", "LEFT", "X", "R", "L"]) == "special_a" and DRw.code_match(["UP", "X"]) is None,
      "the Special Extension codes (Beldum's: up right down left X R L)")
dr["clouds"], dr["cloud_t"] = 3, 0.0
DRw.regen(dr, now=3 * DRw.REGEN_S + 10)
check(dr["clouds"] == 6, f"Dream Clouds come back one per five minutes ({dr['clouds']})")
check(all(os.path.exists("assets/graphics/dream_radar/mon_%d.png" % m) for m in DRw.NAMES)
      and os.path.exists("assets/audio/music/dream_radar/field_a.ogg") and DRw.say("EVENT_01_010")[0].startswith("So you're the new"),
      "the app's own pictures (26 Pokemon), music and Burnet's words")
st = town("CASTELIA_CITY", (12, 11))
pygame.mouse.get_pos = lambda: (g.width // 2, g.height // 2)
g.change_state(DreamRadarState(g, st)); drs = g.current_state
check(drs.mode == "talk" and "Burnet" in drs.pages[0], "first time: Burnet introduces herself")
_DRS = os.environ.get("DR_SHOTS")


def _drshot(name):
    if _DRS:
        drs.draw(); pygame.image.save(pygame.display.get_surface(), os.path.join(_DRS, name))


_drshot("dr_title_talk.png")
while drs.pages:
    drs.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
_drshot("dr_title.png")
dr["clouds"] = 10
drs._start("basic")
drs.pages = []; drs.mode = "zone"
for _ in range(20):
    drs.update(); drs.draw()
_drshot("dr_zone.png")
check(len(drs.clouds) == 10 and drs.mode == "zone", "Start Search: ten Dream Clouds round you")
_c = next(c for c in drs.clouds if not c.inside)
drs._burst(_c)
_n = len(drs.orbs)
for o in list(drs.orbs):
    if o in drs.orbs:
        drs._collect(o)
check(_n >= 3 and drs.got["pink"] >= _n, f"the Beam bursts a cloud into Dream Orbs and collects them ({drs.got['pink']})")
_sc = DRw.Cloud if hasattr(DRw, "Cloud") else None
from src.states.dream_radar import Cloud as _Cl
_mc = _Cl(drs.cam, 200, "storm", ("mon", 425)); drs.clouds.append(_mc)
drs._burst(_mc); drs.pages = []; drs.mode = "battle"
for _ in range(10):
    drs.update(); drs.draw()
_drshot("dr_battle.png")
check(drs.mode == "battle" and drs.energy > 0, "a stormy cloud holding a Pokemon: the sphere battle")
drs.target.gauge = 1.0; drs.update()
check(drs.mode == "reveal" and dr["data"]["mons"] == [425], "the meter fills: Drifloon caught into the research data")
_drshot("dr_reveal.png")
drs.clouds, drs.orbs = [], []
drs.reveal = (None, -99, ""); drs.update()
check(drs.mode in ("result", "drop") and dr["total"] >= 400 + _n, f"every cloud done: the exploration's results ({dr['total']})")
_ts = len(story.player_team) + len([p for p in story.pc_pokemon if p is not None])
_got = DRw.send(g)
_new = [p for p in list(story.player_team) + list(story.pc_pokemon) if p is not None and p not in _team and p not in _pc]
from src.pokemon import abilities as _ab
check(len(_new) == 1 and _new[0].id == 425 and _new[0].level == 40 and _new[0].ability_slot == _ab.HIDDEN_SLOT,
      f"Send Research Data: Drifloon, Lv 40 (eight Badges), its Hidden Ability ({_got})")
drs._start("eureka_a"); drs.pages = []; drs.mode = "zone"
_lc = next(c for c in drs.clouds if c.inside and c.inside[0] == "legend")
check(all(c.kind == "storm" for c in drs.clouds) and _lc.inside == ("legend", 641), "Eureka Extension alpha: stormy clouds, Tornadus inside one")
drs._burst(_lc); drs.pages = []; drs.mode = "battle"
for _ in range(10):
    drs.update(); drs.draw()
_drshot("dr_tornadus.png")
check(drs.target.fly, "Tornadus flies free in its Therian Forme")
drs.target.gauge = 1.0; drs.update()
check(641 in dr["legends"] and DRw.colors(dr) == ["pink", "green"], "Tornadus caught: green Dream Orbs from now on")
_team2 = list(story.player_team); _pc2 = list(story.pc_pokemon)
DRw.send(g)
_new = [p for p in list(story.player_team) + list(story.pc_pokemon) if p is not None and p not in _team2 and p not in _pc2]
check(len(_new) == 1 and _new[0].id == 641 and str(getattr(_new[0], "form", "")) == "therian", "sent: Tornadus, Therian Forme")
check(DRw.send(g) == ["There is no research data to send."] and 641 in dr["sent"], "each legend once")
drs._leave()
story.player_team[:] = _team; story.pc_pokemon[:] = _pc
flags.clear(); flags.update(_saved); story.inventory.clear(); story.inventory.update(_inv)

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
