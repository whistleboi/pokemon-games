# Alola batch 5 (alola-ahead, 11-30): Route 6, Royal Avenue (+ the Pokemon Center, the Battle Royal Dome, the Thrifty
# Megamart, two houses), Route 7 walkable from Ultra Moon's own floor, walls and 3D scenes; USUM parts 8-9's story: the
# Skull grunts harassing Hapu on Route 6, the Battle Royal Dome's demonstration round, Kiawe sending you to Wela.
# (Wela Volcano Park + Kiawe's trial, the Dividing Peak Tunnel, Route 8, Lush Jungle + Mallow's trial: next parts.)
# Screenshots: dev/checks/out/alola_b5_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b5
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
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
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_ad = json.load(open("assets/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]
TOWNS = {"ROYAL_AVENUE", "HEAHEA_CITY", "PANIOLA_TOWN"}


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def through(key, ch, want, shot=None):
    """From the open tile beside key's exit ch, step onto it: are we in want?"""
    art = _tm[key]["art"]
    ex = next(((x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == ch), None)
    nb = None
    if ex:
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            x, y = ex[0] + dx, ex[1] + dy
            if 0 <= y < len(art) and 0 <= x < len(art[0]) and art[y][x] in '.",s':
                nb = (x, y, -dx, -dy)
                break
    if not nb:
        check(False, f"{key} -> {want}: no open tile beside its '{ch}' ({ex})")
        return None
    if key in TOWNS:
        town(key, nb[:2], face=nb[2:])
    else:
        walked(key, nb[:2])
    for _ in range(2):
        if getattr(g.current_state, "area_key", None) != key or not hasattr(g.current_state, "step"):
            break
        go(*nb[2:])
    settle(60)
    st = g.current_state
    now = getattr(st, "area_key", None)
    check(now == want, f"{key} '{ch}' -> {want} ({type(st).__name__}, {now})")
    if shot and hasattr(st, "draw"):
        st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b5_{shot}.png")
    return st


print("1) the maps from the file: their scenes, ways and rooms")
for key in ("ALOLA_ROUTE_6", "ROYAL_AVENUE", "ALOLA_ROUTE_7"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    open_ = sum(r.count(".") + r.count('"') + r.count("s") for r in m.get("art", []))
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key and open_ > 150,
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, {open_} open tiles, its scene")
check(_tm["ALOLA_ROUTE_6"]["exits"] == {"^": "PANIOLA_RANCH", "v": "HEAHEA_CITY", ">": "ROYAL_AVENUE"},
      "Route 6: Paniola Ranch north, Heahea south, Royal Avenue east")
RA = _tm["ROYAL_AVENUE"]
check(set(RA["rooms"]) == {"center", "dome", "megamart", "house_155", "house_143"} and _sp["ROYAL_AVENUE"]["area_type"] == "town",
      "Royal Avenue: a walkable town - the Center, the Dome, the Thrifty Megamart, two houses")
check(set(_tm["ALOLA_ROUTE_7"]["exits"].values()) == {"ROYAL_AVENUE", "WELA_VOLCANO_PARK", "DIVIDING_PEAK_TUNNEL"},
      "Route 7: Royal Avenue, Wela Volcano Park, the Dividing Peak Tunnel")
_r6c = _tm["ALOLA_ROUTE_6"]["art"]
check(sum(r[1:7].count(".") for r in _r6c[25:33]) >= 15, "Route 6 holds Paniola Town's fenced corner (walked from here)")
check(any(c.get("action") == "HEAL" for c in _opts_of(RA["rooms"]["center"]["people"]))
      and sum(1 for c in _opts_of(RA["rooms"]["megamart"]["people"]) if c.get("action") == "SHOP") >= 3,
      "the Pokemon Center's nurse, the Megamart's checkouts")

print("2) the story: Route 6's grunts, the Battle Royal, Kiawe")
R6 = _tm["ALOLA_ROUTE_6"]
_gr = [c for c in _opts_of(R6["people"]) if (c.get("event") or {}).get("flag") == "al_r6_grunt"]
check(len(_gr) == 1 and _gr[0]["event"]["battle"]["team"] == [96] and _gr[0]["event"]["battle"]["levels"] == [17],
      "Route 6's Skull grunt: Drowzee Lv. 17 (trainer 80)")
check(any(b.get("until", {}).get("condition") == ["al_r6_grunt"] for b in R6.get("barred", [])),
      "the way to Royal Avenue is crowded till the grunt is beaten")
check(R6.get("trainer_spots") == ["Office Worker Jen", "Preschooler Fumiko", "Pokemon Breeder William", "Beauty Brittney",
                                  "Dancer Maika"]
      and [t["name"] for t in _sp["ALOLA_ROUTE_6"]["trainer_pool"]][:5] == R6["trainer_spots"], "Route 6's trainers (Ultra Moon's teams)")
_sc = RA["rooms"]["dome"].get("scenes") or []
check(len(_sc) == 1 and _sc[0]["cast"][0]["then"] == "event:al_battle_royal", "the Dome: the Masked Royal's demonstration round")
from src.world.story_events import EVENTS
_br = EVENTS["al_battle_royal"]["battle"]
check(_br["team"] == [744] and _br["levels"] == [20] and len(_br["battle_options"]["royal"]) == 2,
      "the Royal: Rockruff Lv. 20 (trainer 81), with Gladion and Hau in the round")
from src.states.overworld import common as _cm
from types import SimpleNamespace as _NS
try:
    st = _cm._start_event_battle(g, "ROYAL_AVENUE", dict(_br), "al_battle_royal")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:2] == [(744, 20), (772, 20)] and len(_ot) == 3,
      f"the Battle Royal starts: the Royal's Rockruff, Gladion's Type: Null, Hau's starter ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"the Battle Royal starts ({e!r})")
check(any(b.get("until", {}).get("condition") == ["al_battle_royal"] for b in RA.get("barred", [])),
      "Route 7 opens after the Battle Royal")
check(any(b.get("until", {}).get("condition") == ["al_kiawe_trial"] for b in _tm["ALOLA_ROUTE_7"].get("barred", [])),
      "the Dividing Peak Tunnel waits for Kiawe's trial")
_mm = [c for c in _opts_of(RA["rooms"]["megamart"]["people"]) if (c.get("event") or {}).get("gift_item") == {"TM085": 1}]
check(len(_mm) == 1 and _mm[0]["event"]["pay"] == 1000, "the Megamart's Hypno: TM44 Rest (our TM085) for $1,000")

print("3) wild Pokemon from the file")
check("506" in _ad.get("ALOLA_ROUTE_6_PERCENTAGES", {}) and "7042" in _ad["ALOLA_ROUTE_6_PERCENTAGES"],
      "Route 6: Ultra Sun + Ultra Moon's table (Lillipup, Oricorio in the Pa'u Style: batch 17)")
check(_ad.get("ALOLA_ROUTE_7_PERCENTAGES") == {"2008": 100}, "Route 7's beach: Alolan Diglett's dirt clouds")

print("4) walking: Heahea -> Route 6 -> Royal Avenue -> Route 7, and back")
story.story_flags.update({"al_grand_trial": True, "al_heahea_lillie": True, "al_heahea_tourist": True,
                          "al_hotel_lillie": True, "al_lana_trial": True})
through("HEAHEA_CITY", ">", "ALOLA_ROUTE_6", "01_route6")
through("PANIOLA_RANCH", ">", "ALOLA_ROUTE_6")
through("ALOLA_ROUTE_6", "^", "PANIOLA_RANCH")
through("ALOLA_ROUTE_6", "v", "HEAHEA_CITY")
story.story_flags.pop("al_r6_grunt", None)
through("ALOLA_ROUTE_6", ">", "ALOLA_ROUTE_6")
story.story_flags["al_r6_grunt"] = True
through("ALOLA_ROUTE_6", ">", "ROYAL_AVENUE", "02_royal_avenue")
through("ROYAL_AVENUE", "<", "ALOLA_ROUTE_6")
story.story_flags["al_battle_royal"] = True
through("ROYAL_AVENUE", "^", "ALOLA_ROUTE_7", "03_route7")
through("ALOLA_ROUTE_7", "v", "ROYAL_AVENUE")

print("5) Wela Volcano Park: its pieces, tunnels and slopes; Kiawe's trial on the summit")
W = _tm["WELA_VOLCANO_PARK"]
check(W["roofs"]["_picture"]["f"] == "sm_ground/A_WELA_VOLCANO_PARK.png" and W["exits"] == {"e": "ALOLA_ROUTE_7"}
      and "summit" in W["rooms"], "Wela: field set 83, Route 7 below, the summit (set 84) up the Captain's Gate")
check(len(W.get("warps") or []) == 6, "two tunnels (303 <-> 304, 305 <-> 306) and two slopes join its four pieces")
check([t["name"] for t in _sp["WELA_VOLCANO_PARK"]["trainer_pool"]] == W.get("trainer_spots")
      == ["Ace Trainer Jim", "Hiker Calhoun", "Sightseer Mariah"] or set(W.get("trainer_spots") or []) ==
      {"Ace Trainer Jim", "Hiker Calhoun", "Sightseer Mariah"}, f"Wela's trainers ({W.get('trainer_spots')})")
check("661" in _ad.get("ALOLA_WELA_VOLCANO_PERCENTAGES", {}) and "757" in _ad["ALOLA_WELA_VOLCANO_PERCENTAGES"],
      "Wela's table from the file (Fletchling, Salandit...)")
_kt = next(c for c in _opts_of(W["rooms"]["summit"]["people"]) if c.get("text") == "Captain Kiawe")
_stg = _kt["event"]["stages"]
check([bool(x.get("quiz")) for x in _stg] == [True, False, True, False, True, False, False], "Kiawe: three dances, two battles, the Totem, the gifts")
_tb = _stg[5]["battle"]
check(_tb["team"] == [2018] and _tb["levels"] == [22] and _tb["totem"]["aura"] == {"SPE": 2} and _tb["totem"]["ally"]["id"] == 758
      and _tb["held"] == ["THICK_CLUB"], "Totem Alolan Marowak Lv. 22 (+2 Speed, Thick Club), ally Salazzle")
check(_stg[3]["battle"]["team"] == [126] and _stg[3]["battle"]["levels"] == [19], "Hiker David: Magmar Lv. 19 (trainer 186)")
check(_stg[6]["gift_item"] == {"FIRIUM_Z": 1, "QUICK_BALL": 10} and "al_ride_charizard" in _stg[6]["also_flags"],
      "Kiawe's gifts: the Firium Z, ten Quick Balls, Charizard")
picked = []
from src.states.systems.pick_list import PickListState as _PLS
story.story_flags["al_battle_royal"] = True
for f in ("al_wela_d1", "al_wela_m1", "al_wela_d2", "al_wela_david", "al_wela_d3", "al_kiawe_trial", "al_firium"):
    story.story_flags.pop(f, None)
_cm._run_story_event(_NS(game=g), dict(_kt["event"]), lambda c: (story.story_flags.get(c[4:]) is None) if c.startswith("not:")
                     else bool(story.story_flags.get(c)), lambda ls: picked.extend(ls))
check(isinstance(g.current_state, _PLS), f"talk to Kiawe: the first dance's question ({type(g.current_state).__name__})")
story.story_flags["al_wela_d1"] = True
try:
    st = _cm._start_event_battle(g, "WELA_VOLCANO_PARK", dict(_tb), "al_kiawe_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:1] == [(2018, 22)], f"the Totem's battle starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"the Totem's battle starts ({e!r})")
through("ALOLA_ROUTE_7", "e", "WELA_VOLCANO_PARK", "04_wela")
through("WELA_VOLCANO_PARK", "e", "ALOLA_ROUTE_7")
_w = {tuple(x["at"]): tuple(x["to"]) for x in W["warps"]}
_a = sorted(_w)[0]
_nb = next(((_a[0] + dx, _a[1] + dy, -dx, -dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
            if W["art"][_a[1] + dy][_a[0] + dx] in '.",s' and (_a[0] + dx, _a[1] + dy) not in _w), None)
walked("WELA_VOLCANO_PARK", _nb[:2])
go(*_nb[2:])
settle(80)
_pl = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or ())
check(_pl == _w[_a], f"a tunnel carries you across the mountain ({_a} -> {_pl}, want {_w[_a]})")

print("6) the Dividing Peak Tunnel, Route 8 (with Route 5's north end), Lush Jungle and Mallow's trial")
T8, LJ = _tm["ALOLA_ROUTE_8"], _tm["LUSH_JUNGLE"]
check(_tm["DIVIDING_PEAK_TUNNEL"]["exits"] == {"v": "ALOLA_ROUTE_7", "^": "ALOLA_ROUTE_8"}, "the tunnel: Route 7 to Route 8")
check(T8["exits"] == {"e": "DIVIDING_PEAK_TUNNEL", "f": "LUSH_JUNGLE", "g": "LUSH_JUNGLE"}
      and set(T8["rooms"]) == {"aether", "motel_141", "motel_142", "fossil", "center"},
      "Route 8: the tunnel, the jungle (Route 5's north end and the cave mouth), its five buildings")
check(len(T8.get("trainer_spots") or []) == 8 and [t["name"] for t in _sp["ALOLA_ROUTE_8"]["trainer_pool"]][-1] == "Ace Trainer Eileen",
      "Route 8's eight trainers (Ultra Moon's teams)")
check(any((c.get("event") or {}).get("gift_item") == {"TM038": 1} for c in _opts_of(T8["people"])), "Colress: TM43 Flame Charge")
check(set(LJ["rooms"]) == {"nw", "n", "e", "cave"} and LJ["rooms"]["cave"]["exits"].get("f") == "ALOLA_ROUTE_8"
      and all((LJ["rooms"][r].get("wild_tables") or {}).get("ALL", {}).get("grass") for r in ("nw", "n", "e", "cave")),
      "Lush Jungle: its four parts, each with its own wild table; the cave out to Route 8")
_mt = next(c for c in _opts_of(LJ["people"]) if c.get("text") == "Captain Mallow" and (c.get("event") or {}).get("stages"))["event"]["stages"]   # (Mina's trial options stand first since batch 12)
_lt = _mt[1]["battle"]
check(_lt["team"] == [754] and _lt["levels"] == [24] and _lt["totem"]["ally"]["id"] == 352 and _lt["totem"]["ally2"]["id"] == 764
      and _lt["held"] == ["POWER_HERB"], "Totem Lurantis Lv. 24 (Power Herb), allies Kecleon and Comfey")
check(_mt[2]["gift_item"] == {"GRASSIUM_Z": 1, "NEST_BALL": 10, "TM053": 1}, "the Grassium Z, ten Nest Balls, Kukui's TM67 Smart Strike")
_ing = {r: [c for c in _opts_of(LJ["rooms"][r]["people"]) if (c.get("event") or {}).get("battle")] for r in ("nw", "n", "e")}
check([_ing[r][0]["event"]["battle"]["team"][0] for r in ("nw", "n", "e")] == [753, 764, 185],
      "the ingredients: Fomantis (Mago Berry), Comfey (Honey), Sudowoodo (Big Root)")
check(sum(1 for b in LJ.get("barred", []) if b["until"]["condition"][0].startswith("al_lush_")) == 3,
      "Mallow sends you to one area at a time")
for _k, _sid in (("DIVIDING_PEAK_TUNNEL", "352"), ("ALOLA_ROUTE_8", "757"), ("ALOLA_LUSH_JUNGLE", "753")):
    check(_sid in _ad.get(_k + "_PERCENTAGES", {}), f"{_k}: its table from the file")
try:
    st = _cm._start_event_battle(g, "LUSH_JUNGLE", dict(_lt), "al_mallow_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:1] == [(754, 24)], f"the Totem's battle starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"the Totem's battle starts ({e!r})")
story.story_flags["al_kiawe_trial"] = True
through("ALOLA_ROUTE_7", "f", "DIVIDING_PEAK_TUNNEL", "05_tunnel")
through("DIVIDING_PEAK_TUNNEL", "^", "ALOLA_ROUTE_8", "06_route8")
through("ALOLA_ROUTE_8", "e", "DIVIDING_PEAK_TUNNEL")
through("ALOLA_ROUTE_8", "f", "LUSH_JUNGLE", "07_lush")
_pl = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or ())
_e = next(((x, y) for y, r in enumerate(LJ["art"]) for x, c in enumerate(r) if c == "e"), None)
check(_e and _pl and abs(_pl[0] - _e[0]) + abs(_pl[1] - _e[1]) <= 2, f"in by the jungle's south way ({_pl}, its 'e' at {_e})")
through("LUSH_JUNGLE", "e", "ALOLA_ROUTE_8")
_pl = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or ())
check(_pl and abs(_pl[0] - 48) + abs(_pl[1] - 50) <= 2, f"out onto Route 5's north end ({_pl})")
_lj_st = g.current_state
through("ALOLA_ROUTE_8", "g", "LUSH_JUNGLE")
_st = g.current_state
_names = list((getattr(_st, "run", None) and _st.run.recipe.get("art", {}).get("floor_names")) or [])
_cf = (_st.run.recipe.get("art", {}).get("room_floors") or {}).get("cave") if hasattr(_st, "run") else None
check(getattr(getattr(_st, "run", None), "index", None) == _cf and _cf is not None,
      f"in by the cave mouth: the jungle's cave ({getattr(getattr(_st, 'run', None), 'index', None)} vs {_cf})")
_cfx = next(((x, y) for y, r in enumerate(LJ["rooms"]["cave"]["art"]) for x, c in enumerate(r) if c == "f"), None)
_cnb = next(((_cfx[0] + dx, _cfx[1] + dy, -dx, -dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
             if LJ["rooms"]["cave"]["art"][_cfx[1] + dy][_cfx[0] + dx] in '.",s'), None)
walked("LUSH_JUNGLE", _cnb[:2], floor=_cf or 0)
go(*_cnb[2:])
settle(60)
_pl = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or ())
_cmx = next((x, y) for y, r in enumerate(T8["art"]) for x, c in enumerate(r) if c == "g")
check(getattr(g.current_state, "area_key", None) == "ALOLA_ROUTE_8" and _pl and abs(_pl[0] - _cmx[0]) + abs(_pl[1] - _cmx[1]) <= 2,
      f"out of the cave onto Route 8 by its mouth ({_pl}, the mouth at {_cmx})")

print("7) every batch 5 map and room draws live: no walked tile over a gap in its 3D scene")
from src.dungeon import live3d as _l3
for _k in ("ALOLA_ROUTE_6", "ROYAL_AVENUE", "ALOLA_ROUTE_7", "WELA_VOLCANO_PARK", "DIVIDING_PEAK_TUNNEL", "ALOLA_ROUTE_8", "LUSH_JUNGLE"):
    for _rk, _m in [(_k, _tm[_k])] + [(_k + "/" + r, v) for r, v in (_tm[_k].get("rooms") or {}).items()]:
        _p = (_m.get("roofs") or {}).get("_picture") or {}
        _sc = _l3.scene_of(g, _p.get("f"), _p.get("at"))
        _h = _sc.holes([(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '.",s']) if _sc else ["no scene"]
        if _h:
            check(False, f"{_rk}: {len(_h)} walked tiles over gaps ({_h[:4]})")
check(True, "the scenes cover every walked tile (the maps and their rooms)")

print("8) the Battle Royal (Jordan 11-30): four Trainers at once - you, the Royal, Gladion, Hau")
from src.states.battle_royal import BattleRoyalState
from src.states.battle import TrainerIntroState


def _click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(kind, button=1, pos=pos)
        left = g.ui_manager.unconsumed([ev])
        if left:
            g.current_state.handle_events(left)


_LOG = []


def _run(b, frames=4000):
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            if not _LOG or _LOG[-1] != tuple(box.text_lines):
                _LOG.append(tuple(box.text_lines))
            _click(box.rect.center)
        st.update()
        if st is b and b.phase == "MENU" and not b.dialogue_box.visible:
            return True
        if st is not b and not isinstance(st, TrainerIntroState):
            return False
    return False


def _splash(b):
    _click(b.action_menu.buttons[0].rect.center)
    btn = next(x for x in b.move_buttons[:-1] if x.text == "SPLASH")
    _click(btn.rect.center)
    if b.phase == "TARGET_SELECT":
        _click(b._target_buttons[0].rect.center)
    b.math_ui.on_click(b.options.index(b.correct_ans))
    for _ in range(80):
        b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break


story.level_cap_mode = "NONE"
_snor = mk(143)
_snor.level = 40
_snor.moves = ["SPLASH"]
_snor.current_hp = _snor.get_max_hp()
story.player_team = [_snor]
story.story_flags.pop("al_battle_royal", None)
story.current_area_key = "ROYAL_AVENUE"
_intro = _cm._start_event_battle(g, "ROYAL_AVENUE", dict(_br), "al_battle_royal")
g.change_state(_intro)
_b = _intro
for _ in range(3000):
    if isinstance(g.current_state, BattleRoyalState):
        _b = g.current_state
        break
    _st = g.current_state
    _box = getattr(_st, "dialogue_box", None)
    if _box is not None and _box.visible and not _box.is_finished:
        _click(_box.rect.center)
    _st.update()
check(isinstance(_b, BattleRoyalState) and len(_b.o_slots) == 3
      and [_b.owner_name("opponent", k) for k in range(3)] == ["The Royal", "Gladion", "Hau"],
      f"a Battle Royal: three across, one each ({type(_b).__name__}, {[getattr(m, 'id', None) for m in getattr(_b, 'o_slots', [])]})")
if isinstance(_b, BattleRoyalState):
    _run(_b)
    g.screen.fill((0, 0, 0)); _b.draw(); pygame.image.save(g.screen, f"{S}/alola_b5_08_battle_royal.png")
    _hp0 = [m.current_hp for m in _b.o_slots]
    foe_hit = False
    for _turn in range(15):
        if g.current_state is not _b or _b.phase not in ("MENU",):
            break
        _before = [m.current_hp for m in _b.o_slots]
        _splash(_b)
        _run(_b)
        if any(m.current_hp < h for m, h in zip(_b.o_slots, _before)):
            foe_hit = True   # (you only splashed: the foes hit each other)
    check(foe_hit, f"the three across hit each other, not just you ({_hp0} -> {[m.current_hp for m in _b.o_slots]})")
    _L = [l for t in _LOG for l in t]
    check(any("The Battle Royal is over!" in l for l in _L) and any(l.startswith("You came ") for l in _L),
          f"the round ends when a Trainer is out of Pokemon: the ranking ({[l for l in _L if 'point' in l or 'You came' in l][:5]})")
    for _ in range(3000):
        if g.current_state is not _b:
            break
        _box = getattr(_b, "dialogue_box", None)
        if _box is not None and _box.visible and not _box.is_finished:
            _click(_box.rect.center)
        _b.update()
    check(story.story_flags.get("al_battle_royal") and _snor.current_hp == _snor.get_max_hp(),
          "the round counts as done whoever wins, and your Pokemon are healed after")

print("9) wild Pokemon by side (main card clean-main-alola-version-wild): the Sun side meets Ultra Sun's, the Moon side Ultra Moon's")
_lsp = _sp["LUSH_JUNGLE"].get("version_pools") or {}
check(set(_lsp) == {"SUN", "MOON"} and _lsp["SUN"].get("ALOLA_LUSH_JUNGLE_DAY_PERCENTAGES") == "ALOLA_LUSH_JUNGLE_SUN_DAY_PERCENTAGES",
      "an area's version_pools name each side's pools")
story.region = "ALOLA" if hasattr(story, "region") else None
_lj = walked("LUSH_JUNGLE", (24, 47))
_got = {}
for _side in ("SUN", "MOON", None):
    if _side:
        story.story_flags["alola_version"] = _side
    else:
        story.story_flags.pop("alola_version", None)
    _pool = _lj._base_wild_pool(_lj.area_data) if hasattr(_lj, "_base_wild_pool") else {}
    _got[_side] = set(_pool)
check("766" in _got["SUN"] and "765" not in _got["SUN"] and "765" in _got["MOON"] and "766" not in _got["MOON"],
      f"Lush Jungle: Passimian on the Sun side, Oranguru on the Moon side ({sorted(_got['SUN'] ^ _got['MOON'])})")
check({"765", "766"} <= _got[None], "no side picked yet: the shared table (both)")
story.story_flags.pop("alola_version", None)

print(f"\n##### {len(fails)} failures")
