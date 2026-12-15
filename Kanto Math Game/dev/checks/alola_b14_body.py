# Alola batch 14a (alola-ahead, 12-01): the post-game's places (USUM parts 29, 32) - the Tapus at their ruins (Conflict,
# Life, Abundance; Hope's with main's batch 11), Haina Desert's sandstorm maze from Ultra Moon's own warps, the Lakes of
# the Sunne / Moone (Cosmog, the other side's Z-Crystal).
# Screenshots: dev/checks/out/alola_b14_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b14
import json
from types import SimpleNamespace as _NS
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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
CHAMP = "beat_alola_champion"


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return next((c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag), None)


def _at(m, ch):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ch]


print("1) the Tapus' ruins")
for key, tapu, sid in (("RUINS_OF_CONFLICT", "Tapu Koko", 785), ("RUINS_OF_LIFE", "Tapu Lele", 786),
                       ("RUINS_OF_ABUNDANCE", "Tapu Bulu", 787)):
    m = _tm[key]
    R = m.get("rooms") or {}
    b = _sp[key]["area_boss"]
    check({"hall", "shrine"} <= set(R) and "hall" in (m.get("inside") or {}).values(),
          f"{key}: the front walked, its hall and shrine as rooms ({sorted(R)})")
    check(R.get("shrine", {}).get("boss_spot") and b["id"] == sid and b["level"] == 60 and "NATURES-MADNESS" in b.get("moves", []),
          f"{key}: {tapu} Lv. 60 on the altar's step (the area's boss, to catch; USUM's moves)")
    check(any(bb["until"]["condition"] == [CHAMP] for bb in R.get("hall", {}).get("barred", [])),
          f"{key}: the shrine opens for the Champion")
    alt = [c for c in _opts_of(R.get("shrine", {}).get("people", [])) if (c.get("event") or {}).get("gift_item") == {"TAPUNIUM_Z": 1}]
    check(len(alt) == 1 and alt[0]["condition"] == [b["victory_flag"], "not:al_tapunium"], f"{key}: the first Tapu leaves the Tapunium Z")
_mb = _tm["MAHALO_BRIDGE"]
check(_mb["exits"].get("^") == "RUINS_OF_CONFLICT" and any(bb["until"]["condition"] == [CHAMP] for bb in _mb.get("barred", [])),
      "Mahalo Trail's Plank Bridge: on north to the Ruins of Conflict, for the Champion")

print("2) Haina Desert: the maze from the file's warps")
H = _tm["HAINA_DESERT"]
HR = H["rooms"]
check(set(HR) == {str(z) for z in range(178, 185)} and H["exits"].get("e") == "ALOLA_ROUTE_13",
      f"eight rooms of sand (the first walked, from Route 13; {sorted(HR)})")
_links = dict(H.get("links") or {})
_n = len(_links) + sum(len(r.get("links") or {}) for r in HR.values())
check(_n == 20, f"twenty warps between them ({_n})")
_ok = True
for src_m in [H] + list(HR.values()):
    for k, (to, x, y) in (src_m.get("links") or {}).items():
        tm = H if to == 0 else HR[to]
        if tm["art"][y][x] not in '."s':
            _ok = False
check(_ok, "each warp lands on open sand in its room (the far warp's arrive point)")
check(HR["182"]["exits"].get("f") == "RUINS_OF_ABUNDANCE", "the maze's end: north to the Ruins of Abundance")
check(_sp["HAINA_DESERT"].get("weather") == "SAND" and all(r.get("wild_tables") for r in HR.values()),
      "a sandstorm, and each room's own wild Pokemon (Krokorok, Alolan Dugtrio, Trapinch)")

print("3) the Lakes")
_mw = _tm["ULAULA_MEADOW"]
check(_mw["exits"].get("g") == "LAKE_OF_THE_SUNNE_MOONE" and _mw["exits"].get("h") == "LAKE_OF_THE_MOONE",
      "Ula'ula Meadow's east path: the Lake of the Sunne (Sun side), the Lake of the Moone (Moon side)")
_conds = sorted(tuple(bb["until"]["condition"]) for bb in _mw.get("barred", []) if CHAMP in bb["until"]["condition"])
check(len(_conds) == 2 and {c[1] for c in _conds} == {"world:alola_story:version_sun", "not:world:alola_story:version_sun"},
      f"each side its own lake, once you're Champion ({_conds})")
for key, z in (("LAKE_OF_THE_SUNNE_MOONE", "LUNALIUM_Z"), ("LAKE_OF_THE_MOONE", "SOLGANIUM_Z")):
    L = _tm[key]
    ev = [c for c in _opts_of(L["rooms"]["lake4"]["people"]) if (c.get("event") or {}).get("flag") == "got_lake_cosmog"]
    check(set(L["rooms"]) == {"lake2", "lake3", "lake4"} and ev and ev[0]["event"]["gift_pokemon"] == 789
          and ev[0]["event"]["gift_item"] == {z: 1}, f"{key}: the tunnel, the lakeside, the altar - Cosmog and the {z}")

print("4) walking it")
story.story_flags.update({CHAMP: True})
st = walked("HAINA_DESERT", (19, 6))
_rf = st.run.recipe.get("art", {}).get("room_floors") or {}
_pad = next(k for k, v in H["links"].items() if v[0] == "178")
_px, _py = (int(v) for v in _pad.split(","))
st = walked("HAINA_DESERT", (_px, _py + 1))
go(0, -1)
settle(40)
st = g.current_state
check(getattr(st.run, "index", None) == _rf.get("178"), f"north out of the first room: into zone 178's room (floor {getattr(st.run, 'index', None)} of {_rf.get('178')})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_01_haina.png")
st = walked("RUINS_OF_CONFLICT", (13, 29))
_rf2 = st.run.recipe.get("art", {}).get("room_floors") or {}
_fl = st.run.recipe["art"]["floors"][_rf2["shrine"]]
check(_fl.get("boss_spot") == _tm["RUINS_OF_CONFLICT"]["rooms"]["shrine"]["boss_spot"], "the shrine's floor keeps its Tapu's spot (dungeon.with_rooms)")
st = walked("RUINS_OF_CONFLICT", (_fl["boss_spot"][0], _fl["boss_spot"][1] + 1), floor=_rf2["shrine"])
check(st._boss_spot() == tuple(_fl["boss_spot"]), f"Tapu Koko waits on the altar's step ({st._boss_spot()})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_02_conflict.png")

# (12-06, Checks' review: the live-scene test is one loop over every Alola place in alola_pilot section 1)

print("6) 14b: Resolution Cave and the Battle Tree")
RC = _tm["RESOLUTION_CAVE"]
check(RC["exits"].get("e") == "PONI_MEADOW" and "inner" in (RC.get("inside") or {}).values() and RC["rooms"]["inner"].get("boss_spot")
      and _sp["RESOLUTION_CAVE"]["area_boss"]["id"] == 718 and not _sp["RESOLUTION_CAVE"]["trainer_pool"],
      "Resolution Cave: from Poni Meadow, down to the inner chamber - Zygarde Lv. 60 on its platform")
BT = _tm["BATTLE_TREE"]
_bo = _opts_of(BT["people"])
_leg = {c["event"]["flag"]: c for c in _bo if (c.get("event") or {}).get("flag") in ("al_tree_red", "al_tree_blue")}
check(set(_leg) == {"al_tree_red", "al_tree_blue"} and all(c["event"].get("also_flags") == ["al_tree_met"] and c["condition"][0] == CHAMP
                                                          for c in _leg.values())
      and _leg["al_tree_red"]["event"]["battle"]["levels"][0] == 74, "the Battle Tree: Red and Blue the first time (pick one; Ultra Moon's teams)")
_fac = sorted(c.get("facility") for c in _bo if c.get("action") == "FRONTIER")
check(_fac == ["tree", "tree_double"] and BT["exits"].get("v") == "PONI_GAUNTLET", f"the Single and Double Battle counters ({_fac})")
from src.world import frontier as _fr
story.story_flags.update({"frontier_tree_double_wins": 0, "frontier_tree_wins": 0})
_t = _fr.next_trainer(g, "tree_double")
check(_t.get("double") and len(_t["team"]) == 4, f"a Double Battle streak: four Pokemon a side ({len(_t['team'])})")
story.story_flags["frontier_tree_wins"] = _fr.goal(g, "tree")
_b = _fr.next_trainer(g, "tree")
check(_b["name"] == "Battle Legend Red" and _b["team"][0] == 25 and _b["movesets"]["25"][0] == "VOLT-TACKLE",
      "the streak's end: Battle Legend Red")
story.story_flags["frontier_tree_double_wins"] = _fr.goal(g, "tree_double")
_b = _fr.next_trainer(g, "tree_double")
check(_b["name"] == "Battle Legend Blue" and _b.get("double"), "and Blue's, a Double Battle")
_lines = _fr.after_battle(g, "tree", True)
check(any("Tree" in l for l in _lines) and story.story_flags.get("frontier_tree_silver"), f"Red beaten: your name on the Tree's board ({_lines[:1]})")
_ent = next(((x, y) for y, r in enumerate(RC["art"]) for x, c in enumerate(r) if c == "e"), None)
st = walked("RESOLUTION_CAVE", (_ent[0], _ent[1] + 1))
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_03_resolution.png")

print("7) 14c: Looker and Anabel's Ultra Beasts")
_flags_at = {}
for _k, _r in (("ALOLA_ROUTE_8", "motel_142"), ("ALOLA_ROUTE_2", "motel_2f"), ("ALOLA_ROUTE_13", "motel_249"), ("SEAFOLK_VILLAGE", "restaurant"),
                ("AETHER_PARADISE", "lab_b")):   # (batch 19: Nanu's last briefing at Seafolk's restaurant, as Sun and Moon)
    for c in _opts_of(_tm[_k]["rooms"][_r]["people"]):
        f = (c.get("event") or {}).get("flag")
        if f and f.startswith("al_ub"):
            _flags_at.setdefault(f, set()).add(_k)
check(_flags_at == {"al_ub1": {"ALOLA_ROUTE_8"}, "al_ub2": {"ALOLA_ROUTE_2"}, "al_ub3": {"ALOLA_ROUTE_8"},
                    "al_ub4": {"ALOLA_ROUTE_13"}, "al_ub5": {"SEAFOLK_VILLAGE"}, "al_ub_done": {"AETHER_PARADISE"}},
      f"the missions, motel by motel ({ {k: sorted(v) for k, v in sorted(_flags_at.items())} })")
_hunt = {k: [e["id"] for e in v.get("beast_hunt", [])] for k, v in _sp.items() if v.get("beast_hunt")}
check(_hunt.get("WELA_VOLCANO_PARK") == [793] and _hunt.get("DIGLETTS_TUNNEL") == [793] and _hunt.get("MELEMELE_MEADOW") == [794]
      and _hunt.get("VERDANT_CAVERN") == [795] and _hunt.get("LUSH_JUNGLE") == [796] and _hunt.get("MALIE_GARDEN") == [798, 797]
      and _hunt.get("RESOLUTION_CAVE") == [799] and _hunt.get("PONI_GROVE") == [806, 805],
      f"each Ultra Beast at its Sun / Moon spot (Blacephalon / Stakataka at Poni Grove after) ({len(_hunt)} places)")
from src.world import beast_hunt as _bh
import random as _rnd
_bh.CHANCE = 1.0
story.story_flags.pop("al_ub1", None)
check(_bh.roll(g, "DIGLETTS_TUNNEL", _rnd.Random(1)) is None, "no Ultra Beast before the mission")
story.story_flags["al_ub1"] = True
_u = _bh.roll(g, "DIGLETTS_TUNNEL", _rnd.Random(1))
check(_u is not None and _u.id == 793 and _u.level == 55, f"on the mission: Nihilego Lv. 55 among Diglett's Tunnel's wild ({getattr(_u, 'id', None)}, {getattr(_u, 'level', None)})")
st = walked("DIGLETTS_TUNNEL", tuple(next((x, y) for y, r in enumerate(_tm["DIGLETTS_TUNNEL"]["art"]) for x, c in enumerate(r) if c == ".")))
_w = st._make_wild(_rnd.Random(2)) if hasattr(st, "_make_wild") else None
check(_w is not None and _w.id == 793, f"the walked map's wild walkers: Nihilego ({getattr(_w, 'id', None)})")
_saved = list(story.player_team)
story.player_team.append(_u)
check(story.special_condition("world:beast_hunt:own_793") and _bh.roll(g, "DIGLETTS_TUNNEL") is None,
      "once you own one: the next mission opens, no more Nihilego")
story.player_team[:] = _saved
_bh.CHANCE = 0.25

print("8) 14c: the Ultra Warp Ride")
from src.minigames import ultra_warp_ride as _uw
_alt = [m for m in _sp["ALTAR_SUNNE_MOONE"]["route_menu"] if (m.get("event") or {}).get("minigame") == "ultra_warp_ride"]
check(len(_alt) == 1 and _alt[0]["condition"] == CHAMP, "the Altar's Ultra Wormhole: the Ultra Warp Ride, for the Champion")
_worlds = ["ULTRA_SPACE_CLIFF", "ULTRA_SPACE_WATER", "ULTRA_SPACE_ROCKY", "ULTRA_SPACE_CAVE", "ULTRA_DEEP_SEA", "ULTRA_PLANT",
           "ULTRA_CRATER", "ULTRA_DESERT", "ULTRA_FOREST", "ULTRA_JUNGLE", "ULTRA_RUIN"]
check(all(_tm[w]["exits"].get("e") == "ALTAR_SUNNE_MOONE" and _sp[w].get("warp_visitor") and not _sp[w].get("area_boss") for w in _worlds),
      "eleven worlds walked from Ultra Moon's zones, each with its way back and the ride on")
_r = _rnd.Random(5)
_wl = {_uw.landing(story, c, 0, _r)["area"] for c in ("red", "blue", "green", "yellow")}
check(_wl == {"ULTRA_SPACE_CLIFF", "ULTRA_SPACE_WATER", "ULTRA_SPACE_ROCKY", "ULTRA_SPACE_CAVE"}, f"red / blue / green / yellow: the four Wilds ({sorted(_wl)})")
_wb = {(_uw.landing(story, "white", 0, _r)["area"], _uw.landing(story, "white", 0, _r)["id"]) for _ in range(40)}
check({a for a, _ in _wb} <= {a for a, _ in _uw.BEAST_WORLDS["SUN"] + _uw.BEAST_WORLDS["MOON"]} and len(_wb) >= 3,
      f"white: an Ultra Beast's world ({len(_wb)} seen)")
_near = sum(1 for _ in range(400) if _uw.landing(story, "red", 0, _r).get("legend"))
_far = sum(1 for _ in range(400) if _uw.landing(story, "red", _uw.MAX_LY, _r, 3).get("legend"))
check(_far > 3 * max(1, _near), f"farther and a bigger ring: far better odds of a Legendary ({_near} near, {_far} far of 400)")
_done = []
mg = _uw.UltraWarpRide(g, lambda won: _done.append(won), seed=4)
mg._play()
for _ in range(60 * 12):
    mg.update()
    if mg.hole:
        break
mg.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_06_ride.png")
if mg.hole:   # (12-14, gap G8: steered into - the right answer charges it)
    mg._answer([str(o) for o in mg.hole["q"][2]].index(str(mg.hole["q"][1])))
    mg.px, mg.py = mg.hole["x"], mg.hole["y"]
    for _ in range(60 * 6):
        if mg.phase != "PLAY":
            break
        mg.hole and (setattr(mg, "px", mg.hole["x"]), setattr(mg, "py", mg.hole["y"]))
        mg.update()
_land = story.story_flags.get(_uw.FLAG)
check(mg.phase == "WON" and isinstance(_land, dict) and _land.get("area") in _worlds and _land.get("level") == 60,
      f"flying through the ring dives in: {_land}")
if isinstance(_land, dict):
    _wm = _tm[_land["area"]]
    _ex = next((x, y) for y, r in enumerate(_wm["art"]) for x, c in enumerate(r) if c == "e")
    st = walked(_land["area"], _ex)
    _v = st._make_wild(_rnd.Random(1)) if hasattr(st, "_make_wild") else None
    check((_v is None and _land["id"] in {getattr(m.payload, "id", 0) for f in st.run.floors for m in getattr(f, "movers", []) if m.kind == "wild"})
          or (_v is not None and _v.id == _land["id"]), f"there: the ride's one Pokemon ({_land['id']})")
    check(_uw.FLAG not in story.story_flags, "once a visit: it doesn't come again")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_04_warp.png")
for _i, _w in enumerate(("ULTRA_SPACE_CLIFF", "ULTRA_SPACE_WATER", "ULTRA_SPACE_ROCKY", "ULTRA_SPACE_CAVE")):
    _ex = next((x, y) for y, r in enumerate(_tm[_w]["art"]) for x, c in enumerate(r) if c == "e")
    st = walked(_w, (_ex[0], _ex[1] - 1))
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_05_wilds{_i + 1}.png")

print("9) 14d: the title defenses")
from src.world import alola_title as _at
L = _tm["ALOLA_POKEMON_LEAGUE"]
_r4 = {}
for _e in ("molayne", "olivia", "acerola", "kahili"):
    _o = _ev(L["rooms"][_e]["people"], "al_e4r_" + _e)
    _r4[_e] = _o and _o["condition"] == [CHAMP, "not:al_e4r_" + _e] and min(_o["event"]["battle"]["levels"]) == 66
check(all(_r4.values()), f"the Elite Four again once you're Champion: their Lv. 66 rematch teams ({_r4})")
check(any(b.get("when", {}).get("condition") == [CHAMP] and set(b["until"]["condition"]) == {"al_e4r_molayne", "al_e4r_olivia", "al_e4r_acerola", "al_e4r_kahili"}
          for b in L.get("barred", [])), "the Champion's platform: all four again first")
_chal = [c for c in _opts_of(L["rooms"]["champion"]["people"]) if (c.get("event") or {}).get("world") == "alola_title"]
_scn = [s for s in L["rooms"]["champion"].get("scenes") or [] if (s.get("event") or {}).get("after")]
check(len(_chal) == 1 and len(_scn) == 1, "the Champion's chamber: a challenger, and each defense counted")
from src.states.overworld import common as _cm2
_st = _cm2._region_starter_id(g)
_c0, _c1 = _at.challenger(story, 0), _at.challenger(story, 1)
check(_c0["name"] == "Pokemon Trainer Hau" and _c0["team"][-1] == {722: 730, 725: 724, 728: 727}.get(_st, 730) and _c1["name"] == "Pokemon Trainer Gladion"
      and _at.challenger(story, 11)["name"] == "Pokemon Trainer Hau", f"USUM's challengers in turn, Hau's starter by yours ({_c0['team']})")
story.story_flags.update({"al_title_won_0": True, "RUINS_OF_CONFLICT_boss_defeated": True, **{"al_e4r_" + e: True for e in _at.E4}})
check(story.special_condition("world:alola_title:pending"), "a defense won: waiting to be counted")
_shown = []
_at.event(_NS(game=g), {"world": "alola_title", "after": True}, [], lambda ls: _shown.extend(ls))
check(not story.special_condition("world:alola_title:pending") and _at.won(story) == 1 and not any(story.story_flags.get("al_e4r_" + e) for e in _at.E4)
      and not story.story_flags.get("RUINS_OF_CONFLICT_boss_defeated"),
      f"counted: the Elite Four reset, Tapu Koko back at its ruins ({_shown})")

story.story_flags.update({"al_e4r_" + e: True for e in _at.E4}, al_hall_of_fame=True, hall_of_fame_due_ALOLA_POKEMON_LEAGUE=True)
_cs = L["rooms"]["champion"]
_cxy = next((x, y + 1) for y, r in enumerate(_cs["art"]) for x, c in enumerate(r) if c == "N")
st = town("ALOLA_POKEMON_LEAGUE", _cxy, room="champion", face=(0, -1))
_ok = talk(st, "Challenger")
for _ in range(400):
    if "Battle" in type(g.current_state).__name__ or "Intro" in type(g.current_state).__name__:
        break
    settle(1)
_cur = g.current_state
_nx = getattr(_cur, "next_state", None) or _cur
check(_ok and "Battle" in type(_nx).__name__ and [p.id for p in getattr(_nx, "opponent_team", [])][:1] == [_at.challenger(story, 1)["team"][0]],
      f"talk to the challenger: the next defense's battle ({type(_cur).__name__}, {[p.id for p in getattr(_nx, 'opponent_team', [])]})")

print("10) 14e: Poni's post-game north")
_PN = ["PONI_GROVE", "PONI_PLAINS", "PONI_COAST", "PONI_GAUNTLET", "PONI_MEADOW"]
_lk = {k: dict(_tm[k]["exits"]) for k in _PN}
check(_tm["PONI_BREAKER_COAST"]["exits"].get("q") == "PONI_GROVE" and _lk["PONI_GROVE"].get("f") == "PONI_PLAINS"
      and _lk["PONI_PLAINS"].get("e") == "PONI_GROVE" and _lk["PONI_PLAINS"].get("f") == "PONI_COAST" and _lk["PONI_PLAINS"].get("g") == "PONI_MEADOW"
      and _lk["PONI_COAST"].get("f") == "PONI_GAUNTLET" and _lk["PONI_GAUNTLET"].get("f") == "BATTLE_TREE"
      and _lk["PONI_MEADOW"].get("f") == "RESOLUTION_CAVE", f"Breaker Coast's gate -> Grove -> Plains -> Coast -> Gauntlet -> Battle Tree; Plains -> Meadow -> Resolution Cave ({_lk})")
check("grotto" in (_tm["PONI_PLAINS"].get("inside") or {}).values(), "the Plains Grotto off the Plains")
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_wc = {k: {(x + _geo[k]["origin"][0], y + _geo[k]["origin"][1]) for y, r in enumerate(_tm[k]["art"]) for x, c in enumerate(r) if c in '."s'}
       for k in ("PONI_GROVE", "PONI_PLAINS", "PONI_COAST", "PONI_GAUNTLET", "PONI_BREAKER_COAST", "ANCIENT_PONI_PATH")}
_ov = {(a, b): len(_wc[a] & _wc[b]) for a in _wc for b in _wc if a < b and _wc[a] & _wc[b]}
check(not _ov, f"no ground walked twice: each place keeps its own zone's part of the shared ground ({_ov})")
_tr = {k: len(_tm[k].get("trainer_spots") or []) for k in _PN}
check(_tr["PONI_PLAINS"] >= 5 and _tr["PONI_GAUNTLET"] >= 8 and _tr["PONI_COAST"] >= 6, f"the areas' trainers stand on the maps ({_tr})")
check(_ev(_tm["PONI_PLAINS"]["people"], "al_dexio") and _ev(_tm["PONI_PLAINS"]["people"], "al_red_card"), "Dexio's battle, Looker's Red Card")
for _i, _k in enumerate(_PN):
    _m = _tm[_k]
    _e = next((x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c == "e")
    st = walked(_k, _e)
    if hasattr(st, "draw"):
        st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_1{_i}_{_k.lower()}.png")



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_a4_lakes_plaza():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    print("A4) the Lakes, as Ultra Sun / Ultra Moon have them")
    _um = {tuple(b["tiles"][0]): b["until"]["condition"] for b in T["ULAULA_MEADOW"].get("barred") or [] if "beat_alola_champion" in b["until"]["condition"]}
    _ex = T["ULAULA_MEADOW"]["exits"]
    _tile_of = lambda ch: next((x, y) for y, r in enumerate(T["ULAULA_MEADOW"]["art"]) for x, c in enumerate(r) if c == ch)   # noqa: E731
    check("not:world:alola_story:version_sun" in _um[_tile_of("g")] and "world:alola_story:version_sun" in _um[_tile_of("h")],
          "the meadow's path leads to the other side's lake (Moon side: the Sunne's; Sun side: the Moone's)")
    _wh = [o for o in opts(T["ALTAR_SUNNE_MOONE"]["rooms"]["top"]) if o.get("text") == "Ultra Wormhole"]
    check(sorted(o["event"]["travel"] for o in _wh) == ["LAKE_OF_THE_MOONE", "LAKE_OF_THE_SUNNE_MOONE"], "the altar's wormhole to your own side's lake")
    _cz = [o for k in ("LAKE_OF_THE_SUNNE_MOONE", "LAKE_OF_THE_MOONE") for o in opts(T[k]["rooms"]["lake4"]) if (o.get("event") or {}).get("flag") == "got_lake_cosmog"]
    check(len(_cz) == 2 and all(any(c.startswith("world:alola_side:has_mon:79") for c in o["condition"]) for o in _cz),
          "Cosmog only with your own legend in the party")
    print("A4) Ultra Megalopolis's plaza, the gathering after the title")
    um = T["ULTRA_MEGALOPOLIS"]
    check(um["exits"].get("e") == "MEGALO_TOWER" and um.get("landings"), "the plaza, walked: the Warp Ride lands you there, the lift up the tower")
    _af = T["ALOLA_POKEMON_LEAGUE"]["rooms"]["after"]
    check(sum(1 for o in opts(_af) if o.get("text")) == 6 and any((sc.get("event") or {}).get("scene") == "hall_of_fame" for sc in _af.get("scenes") or []),
          "the gathering after the title: Hau, Kukui and the Elite Four, then the Hall of Fame")


_fold_a4_lakes_plaza()

# The Lakes' reverse world (12-09): your own side's lake, reached through the wormhole, runs on the other side's clock
from src.world import game_clock as _gc
_gc.bind(story)
_sh = {}
for _side in ("SUN", "MOON"):
    story.story_flags["alola_version"] = _side
    for _area in ("LAKE_OF_THE_SUNNE_MOONE", "LAKE_OF_THE_MOONE", "IKI_TOWN"):
        story.current_area_key = _area
        _sh[_side, _area] = _gc.shift_hours()
check(_sh == {("SUN", "LAKE_OF_THE_SUNNE_MOONE"): 12, ("SUN", "LAKE_OF_THE_MOONE"): 0, ("SUN", "IKI_TOWN"): 0,
              ("MOON", "LAKE_OF_THE_MOONE"): 0, ("MOON", "LAKE_OF_THE_SUNNE_MOONE"): 12, ("MOON", "IKI_TOWN"): 12},
      "the Lakes' reverse world keeps the other side's clock (%s)" % _sh)

print(f"\n##### {len(fails)} failures")
