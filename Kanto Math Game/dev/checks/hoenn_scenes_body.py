# Hoenn G10 (12-14): ORAS's own scenes on our maps - kanto_handoff/hoenn_rom_tools/h_g10_amx.py + h_g10_scenes.py read
# Omega Ruby's zone scripts into steps (dev/builders/town_maps/hoenn_oras_scenes.json); oras_cast.py makes them our scenes'
# casts (src/dungeon/npc.py), with our 2D sheets and our own words.
#   cat dev/checks/harness_head.py dev/checks/hoenn_scenes_body.py > dev/checks/out/check_hoenn_scenes.py
import os
import sys
import json as _json

fails = 0
SHOTS = os.environ.get("SCENE_SHOTS")
sys.path.insert(0, "dev/builders/town_maps")
import oras_cast as oc  # noqa: E402


def check(c, m):
    global fails
    if not c:
        fails += 1
    print(("   ok  " if c else "   FAIL ") + m)


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


print("a) Omega Ruby's scenes, read out of the game")
D = oc.data()
n_scripts = sum(len(v["scripts"]) for v in D.values())
check(len(D) >= 200 and n_scripts >= 600, f"every zone's scenes that do more than talk ({len(D)} zones, {n_scripts} scripts)")
check(not any("text" in x for v in D.values() for st in v["scripts"].values() for x in st),
      "ORAS's own words are not kept (a line's number only: our scenes say it in our words)")
z6 = D["6"]
check([(w["x"], w["y"]) for w in z6["warps"]] == [(94, 171), (106, 171), (96, 183)] and len(z6["people"]) == 11,
      f"Littleroot (zone 6): its three doors and eleven people ({len(z6['people'])})")
kid = oc.steps_of(6, 10)
check([x.get("say") for x in kid if "say" in x] == [9] and {"move": 255, "steps": [["walk", "s", 1]]} in kid,
      "the boy at the edge of town (script 10): a '!', he turns to you, one line, and you are sent back a step south")
mom = oc.steps_of(6, 12, {"gender": 0})
check({"show": 6} in mom and {"place": 6, "at": [100, 176]} in mom and {"hide": 6} in mom
      and {"walk_to": 6, "to": [94, 173], "kind": 17} in mom and [x["say"] for x in mom if "say" in x] == [1, 2, 5],
      "Mom's send-off (script 12): she comes out, walks up, says her piece, runs home (west, a boy's house)")
mom1 = oc.steps_of(6, 12, {"gender": 1})
check({"walk_to": 6, "to": [106, 173], "kind": 17} in mom1, "...a girl's way, east: branches follow the pick")
check(sum("camera" in x for x in mom) >= 3, "the camera's moves are kept (the view pans to what it looks at)")

print("b) who they are: ORAS's models as our sheets (part 2)")
LK = oc.looks()
from src.core import sprite_paths as _sp
def _on_disk(sheet):
    return sheet.startswith("mon:") or os.path.exists(_sp.char_sheet("assets", _sp.swapped(sheet) if hasattr(_sp, "swapped") else sheet))
check(len(LK) >= 90 and all(_on_disk(v) for v in LK.values()),
      f"{len(LK)} models with a sheet, every one of them a sheet we have ({[v for v in LK.values() if not _on_disk(v)][:3]})")
check(LK.get("218") == "em_35.png" and LK.get("219") and LK.get("236") == "em_44.png",
      f"trainers by their names in Emerald (Youngster Calvin's model: {LK.get('218')}, Black Belt {LK.get('236')})")
check(LK.get("199") == "em_119.png" and LK.get("204") == "em_117.png" and LK.get("200") == "em_120.png" and LK.get("205") == "em_118.png",
      "Team Magma's and Team Aqua's grunts, men and women (whichever team is this version's)")
check(LK.get("4137") == "mon:352" and LK.get("4153") == "mon:293" and LK.get("4141") == "mon:261",
      "Pokemon by the cry in their script (Kecleon, Zinnia's Whismur, Poochyena)")
check(LK.get("280") == "b2_mom.png" and LK.get("179") == "em_64.png" and LK.get("182") == "em_134.png" and LK.get("212") == "g5_zinnia.png",
      "the story's own: Mom, Birch, Steven, Zinnia")
check("122" not in LK and "123" not in LK, "townsfolk with no sure sign are left out (a scene names them itself)")

print("c) every place: ORAS's zones on our maps (part 3)")
PL = oc.places()
_TM = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
def _exists(o):
    k, room, fl = o.split("#")[0].split(":")[0], (o.split(":")[1] if ":" in o else None), (int(o.split("#")[1]) if "#" in o else None)
    m = _TM.get(k)
    return bool(m) and (room is None or room in (m.get("rooms") or {})) and (fl is None or fl < len(m.get("floors") or []))
_zs = [p["zone"] for p in PL]
check(len(PL) >= 400 and len(_zs) == len(set(_zs)) and all(_exists(o) for p in PL for o in p["ours"]),
      f"{len(PL)} of ORAS's zones placed, each once, every one on a place we have ({sum(bool(p['ours']) for p in PL)} on a room or floor of ours)")
_towns = ["LITTLEROOT_TOWN", "OLDALE_TOWN", "PETALBURG_CITY", "RUSTBORO_CITY", "DEWFORD_TOWN", "SLATEPORT_CITY", "MAUVILLE_CITY",
          "VERDANTURF_TOWN", "FALLARBOR_TOWN", "LAVARIDGE_TOWN", "FORTREE_CITY", "LILYCOVE_CITY", "MOSSDEEP_CITY", "SOOTOPOLIS_CITY",
          "PACIFIDLOG_TOWN", "EVER_GRANDE_CITY"]
check(all(any(t in p["ours"] and p["how"] == "name" and p["sure"] for p in PL) for t in _towns)   # (Fortree: its ground and its tree-houses, one zone)
      and all(any(p["ours"] and p["ours"][0].split("#")[0] == "HOENN_ROUTE_%d" % r and p["how"] == "name" for p in PL) for r in range(101, 135)),
      "every town and route by its name (a route of floors on its first: Route 110 under the Cycling Road, the sea routes' surface)")
_by = {p["zone"]: p for p in PL}
check([_by[z]["ours"] for z in (223, 224, 225, 226, 227)] == [["LITTLEROOT_TOWN:home"], ["LITTLEROOT_TOWN:home_2"], ["LITTLEROOT_TOWN:rival"],
      ["LITTLEROOT_TOWN:rival_2"], ["LITTLEROOT_TOWN:lab"]] and all(_by[z]["sure"] for z in (223, 224, 225, 226, 227)),
      "through the doors: your house and upstairs, the rival's and upstairs, the Lab")
check(_by[286]["ours"] == ["RUSTBORO_CITY:devon"] and _by[287]["ours"] == ["RUSTBORO_CITY:devon_2"] and _by[312]["ours"] == ["LILYCOVE_CITY:museum"]
      and _by[445].get("town") == "MAUVILLE_CITY" and not _by[445]["ours"] and not _by[445]["sure"],
      "Devon's floors, Lilycove's museum; ORAS's own Mauville (one covered town) left to its name, not a guess at a room")
_f = oc.zone_fit(6)
check(_f is not None and [_f(t) for t in ((94, 171), (106, 171), (96, 183), (99, 164))] == [(5, 8), (14, 8), (7, 16), (9, 3)],
      "Littleroot's tiles onto ours by its own doors, found by themselves")
_lr = {p["zone"] for p in oc.places_of("LITTLEROOT_TOWN")}
check({6, 223, 224, 225, 226, 227} <= _lr and all(set(p["scenes"]) <= {int(k) for k in D[str(p["zone"])]["scripts"]} for p in PL if p["scenes"]),
      f"a place's ORAS scenes, for G11 (Littleroot and its rooms: {sum(len(p['scenes']) for p in oc.places_of('LITTLEROOT_TOWN'))})")

print("d) fitted to our map, as our scene's cast")
f = oc.fit([((94, 171), (5, 8)), ((106, 171), (14, 8)), ((96, 183), (7, 16))])
check(f((94, 171)) == (5, 8) and f((106, 171)) == (14, 8) and f((96, 183)) == (7, 16) and f((99, 164)) == (9, 3),
      f"ORAS's tiles onto ours by the doors (its edge-of-town trigger, 99,164: ours {f((99, 164))}, in our scene's zone)")
MAPS = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
sc = next(s for s in MAPS["LITTLEROOT_TOWN"]["scenes"] if s.get("flag") == "hoenn_mom_sendoff")
cast = sc["cast"]
mom_i = next(i for i, c in enumerate(cast) if c.get("sheet") == "b2_mom.png")
check(sc.get("oras") == [6, 12] and cast[mom_i]["from"] == [5, 9] and cast[-1] == {"as": mom_i}
      and any(c.get("path") == [[5, 9]] and c.get("as") == mom_i for c in cast),
      f"Littleroot's send-off is ORAS's own: Mom out of your door, back in at the end ({len(cast)} steps)")
check(all(c.get("as", mom_i) == mom_i for c in cast) and any(c.get("emote") for c in cast)
      and all("Mom:" in l for c in cast for l in c.get("lines", [])),
      "...each of her steps hers ('as'), your '!', our own words")
check(any(c.get("fade") == 30 for c in cast) and not any("sheet" in c and c is not cast[mom_i] for c in cast),
      "...her sheet from the models' table, and ORAS's fade before she comes out")

print("e) played on the map")
from src.states.overworld import CityState as _CS  # noqa: E402
from src.states.overworld.walk_town import WalkTownState as _WTS  # noqa: E402
g.dungeon_routes = True
g.walk_towns = True
said = []
exec(open("dev/checks/events_lib.py", encoding="utf-8").read())
story.story_flags["received_pokedex_hoenn"] = True
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
story.story_flags["hoenn_mom_sendoff"] = True      # (held back till you stand where we want: you arrive in its zone)
story.player_team = [mk(258)]
t = town("LITTLEROOT_TOWN", "HOENN_ROUTE_101")
t.player = t.anim_from = (10, 4); t.anim = 0; t.walk_goal = None
frames(2)
story.story_flags.pop("hoenn_mom_sendoff", None)
t.scenes.done_here.clear()
said.clear()
t.step(0, -1)          # (north, into the edge of town)
seen, emoted, mom_at, said_n, dark = set(), False, [], 0, 0
for _ in range(4000):
    st = g.current_state
    sc_ = getattr(st, "scenes", None)
    talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
    if sc_ is not None:
        if sc_.fade_left and sc_.fade_n and abs(sc_.fade_left - sc_.fade_n // 2) <= 1 and not dark:
            dark = 1
            shot("scene_littleroot_fade")
        if sc_.you_emote > 0 and not emoted:
            emoted = True
            shot("scene_littleroot_wait")
        for a in sc_.actors:
            if a["sheet"] and "mom" in str(a["sheet"]):
                if not mom_at or mom_at[-1] != a["m"].pos:
                    mom_at.append(a["m"].pos)
                if talking and "talk" not in seen:
                    seen.add("talk")
                    shot("scene_littleroot_mom")
    if talking:
        _note(st)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        else:
            st.dialogue_box.advance()
        said_n += 1
    st.update(); st.draw()
    if sc_ is not None and not sc_.busy() and said_n and story.story_flags.get("hoenn_mom_sendoff"):
        break
check(dark and not t.scenes.fade_left, "the view goes dark and comes back (ORAS's fade), and is clear once it's over")
check(emoted and said, f"Mom calls you from off the screen and a '!' goes up over you ({said[:1]})")
check((10, 8) in mom_at and mom_at[0] in ((5, 9), (6, 9)) and mom_at[-1] == (5, 9),
      f"she comes out of your door, walks up to you, runs back and goes in ({mom_at[:1]} .. {mom_at[-1:]})")
check(len([s for s in said if "Mom" in s]) >= 3 and story.story_flags.get("hoenn_mom_sendoff") and not t._scene_lock,
      f"her three lines, then the scene is over and you can walk ({len(said)} lines)")

print("f) G11 part 1: Route 101, Birch chased round the grass (zone 23, script 1)")
R1 = MAPS["HOENN_ROUTE_101"]
ch = R1["scenes"][0]
_bi = next(i for i, c in enumerate(ch["cast"]) if c.get("sheet") == "em_64.png")
_pi = next(i for i, c in enumerate(ch["cast"]) if c.get("sheet") == "mon:261")
check(ch.get("oras") == [23, 1] and ch["flag"] == "hoenn_birch_chased" and ch["cast"][_pi].get("concurrent")
      and len(ch["cast"][_bi]["path"]) >= 20 and ch["cast"][_bi]["path"][-1] == [9, 13],
      "ORAS's chase: Birch runs rings in the grass with the Poochyena at his heels, together, and ends where he stands")
check(all((b.get("when") or {}).get("flag_condition") == "hoenn_birch_chased" for b in R1["barred"]
          if b.get("look") in ("sheet:em_64.png", "mon:261", "ow:em:bag")),
      "Birch, the Poochyena and the bag stand there once the chase has played")
from src.states.menus import StarterSelectionState as _SSS  # noqa: E402
_keep = dict(story.story_flags); _team = list(story.player_team)
for k in ("received_starter_hoenn", "hoenn_birch_rescued", "hoenn_birch_walked_up", "hoenn_birch_thanked", "hoenn_birch_chased", "received_pokedex_hoenn"):
    story.story_flags.pop(k, None)
story.player_team = []
from src.states.overworld import PlayState as _PS  # noqa: E402
story.current_area_key, story.last_area_key = "HOENN_ROUTE_101", "LITTLEROOT_TOWN"
p = _PS(g); g.states["play"] = p; g.change_state(p)
said.clear()
_bpos, _ppos, _bag, _shots = [], [], False, set()
for _ in range(6000):
    st = g.current_state
    if isinstance(st, _SSS):
        _bag = True
        break
    sc_ = st._scenes() if hasattr(st, "_scenes") and hasattr(st, "run") else None
    if sc_ is not None:
        for a in sc_.actors:
            (_bpos if a["sheet"] == "em_64.png" else _ppos if a["sheet"] == "mon:261" else []).append(tuple(a["m"].pos))
        if sc_.fade_left and "fade" not in _shots and abs(sc_.fade_left - sc_.fade_n // 2) <= 2:
            _shots.add("fade"); shot("scene_r101_fade")
        if len(_bpos) == 60 and "run" not in _shots:
            _shots.add("run"); shot("scene_r101_chase")
    if getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible:
        _note(st)
        if "talk" not in _shots and any("Birch" in s_ for s_ in said):
            _shots.add("talk"); shot("scene_r101_birch")
        st.dialogue_box.advance()
    st.update(); st.draw()
check(len(set(_bpos)) >= 8 and len(set(_ppos)) >= 8, f"both run round on the map ({len(set(_bpos))} and {len(set(_ppos))} tiles)")
check(any("Help" in s_ for s_ in said) and any("Birch" in s_ for s_ in said) and story.story_flags.get("hoenn_birch_chased"),
      f"a cry for help from off the screen, then Birch begs you to use his bag ({said[:2]})")
_bb = {t: b_.get("look") for t, b_ in getattr(p, "_bars", {}).items()}
if SHOTS:
    p.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, "scene_r101_after.png"))
check(_bag and _bb.get((9, 13)) == "sheet:em_64.png" and _bb.get((10, 13)) == "mon:261",
      "then his bag opens: the starter pick, as before - Birch and the Poochyena standing where the chase left them")
story.story_flags.clear(); story.story_flags.update(_keep); story.player_team = _team

print("g) G11 part 2: Wally's lesson, walked (zone 24, script 6)")
from src.states.hoenn import WallyCatchState as _WCS  # noqa: E402
R2 = MAPS["HOENN_ROUTE_102"]["scenes"][0]
_w = R2["cast"]
check(R2.get("oras") == [24, 6] and _w[0].get("sheet") == "em_135.png" and any(c.get("emote") for c in _w)
      and any((c.get("event") or {}).get("scene") == "wally_catch" for c in _w)
      and (R2.get("event") or {}).get("travel") == "PETALBURG_CITY" and R2["event"].get("flag") == "helped_wally",
      "Route 102's lesson: Wally walks to the grass with you, the '!', the catch, then back to the Gym")
check(any(s_.get("then") == "event:norman_wally_walk" for s_ in MAPS["PETALBURG_CITY"]["scenes"]),
      "Dad's welcome in the walked town sends you off to Route 102 (the menu town keeps the catching screen)")
_keep = dict(story.story_flags)
for k in ("helped_wally", "hoenn_wally_lesson", "hoenn_wally_caught", "petalburg_center_tour"):
    story.story_flags.pop(k, None)
story.story_flags.update({"received_pokedex_hoenn": True, "hoenn_birch_thanked": True})
story.player_team = [mk(258)]
g.walk_town_pos = g.walk_town_exit = g.walk_town_room = None
story.current_area_key, story.last_area_key = "PETALBURG_CITY", "HOENN_ROUTE_102"
g.change_state(_CS(g))
said.clear()
_seen, _wpos, _shots = [], set(), set()
for _ in range(9000):
    st = g.current_state
    _n = type(st).__name__
    if not _seen or _seen[-1] != _n:
        _seen.append(_n)
    if isinstance(st, _WCS):
        if "catch" not in _shots:
            _shots.add("catch"); st.update(); shot("scene_wally_catch")
        st.wait = 999
    sc_ = st._scenes() if hasattr(st, "_scenes") and hasattr(st, "run") else None
    if sc_ is not None and story.current_area_key == "HOENN_ROUTE_102":
        for a in sc_.actors:
            if a["sheet"] == "em_135.png":
                _wpos.add(tuple(a["m"].pos))
                if a["m"].pos == (8, 6) and "grass" not in _shots:
                    _shots.add("grass"); shot("scene_wally_grass")
    talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
    if talking:
        _note(st)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        else:
            st.dialogue_box.advance()
    st.update(); st.draw()
    if story.story_flags.get("helped_wally") and story.current_area_key == "PETALBURG_CITY" and not talking \
            and getattr(g.current_state, "room", None) == "gym" and any("Rustboro" in l for l in said):
        break
check("WallyCatchState" in _seen and (8, 6) in _wpos and len(_wpos) >= 3,
      f"on Route 102 Wally walks into the grass and catches his Ralts ({len(_wpos)} spots; {' > '.join(_seen[:8])})")
check(story.story_flags.get("helped_wally") and story.current_area_key == "PETALBURG_CITY" and getattr(g.current_state, "room", None) == "gym",
      f"then you're both back in the Gym, the lesson done (in {story.current_area_key}, {getattr(g.current_state, 'room', None)})")
check(any("Rustboro" in l for l in said) and any("Ralts" in l for l in said), f"Norman sends you to Rustboro ({len(said)} lines)")
shot("scene_wally_gym")
story.story_flags.clear(); story.story_flags.update(_keep)

print("h) G11 part 3: the moving truck (ORAS zone 5 -> Littleroot)")
LR = MAPS["LITTLEROOT_TOWN"]
_cfg = story.get_region_start("HOENN")
_tr = next((b_ for b_ in LR.get("barred") or [] if b_.get("look") == "ow:em:truck"), None)
check(_tr and _tr["tiles"] == [[2, 10]] and os.path.exists("assets/graphics/tiles/em/ow_truck.png") and _cfg.get("start_pos") == [3, 10],
      "Emerald's own truck (object 94) parked by your house, and a new game starts at its open back")
_keep = dict(story.story_flags)
for k in list(story.story_flags):
    if "hoenn" in k:
        story.story_flags.pop(k, None)
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
story.player_team = []
g.walk_town_pos, g.walk_town_room, g.walk_town_exit = ("LITTLEROOT_TOWN", (3, 10), (1, 0)), None, None
story.current_area_key, story.last_area_key = "LITTLEROOT_TOWN", None
t = _CS(g); g.change_state(t)
said.clear(); _start = tuple(g.current_state.player); _mom = False
for _ in range(3000):
    st = g.current_state
    sc_ = getattr(st, "scenes", None)
    if sc_ is not None and any("mom" in str(a["sheet"]) for a in sc_.actors):
        _mom = True
    talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
    if talking:
        _note(st)
        if "truck" not in said[-1:] and _mom:
            shot("scene_truck_mom")
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        else:
            st.dialogue_box.advance()
    st.update(); st.draw()
    if story.story_flags.get("hoenn_truck_intro") and not talking and sc_ is not None and not sc_.busy():
        break
check(_start == (3, 10) and tuple(g.current_state.player) == (4, 10), f"you step out of the truck's back ({_start} -> {g.current_state.player})")
check(_mom and any("Littleroot" in l for l in said) and story.story_flags.get("hoenn_truck_intro"),
      f"Mom comes out to meet you, says her piece and goes in ({len(said)} lines)")
shot("scene_truck_after")
story.story_flags.clear(); story.story_flags.update(_keep)

print("i) G11 part 3: Mr. Briney's boat over the sea (ORAS zone 27 script 11)")
from src.states.systems.pick_list import PickListState as _PLS  # noqa: E402
from src.states.overworld.area_transition import AreaTransitionState as _ATS  # noqa: E402
_rs = g.loader.area_data.get("RIDE_SCENES") or {}
check(all(k in _rs for k in ("hoenn_briney_dewford", "hoenn_briney_104", "hoenn_briney_slateport", "hoenn_briney_slateport_back"))
      and "oi_blimp" in _rs and len(_rs["hoenn_briney_dewford"]["legs"]) == 6,
      "Briney's four trips sail over Emerald's own sea maps (Orange's rides still there)")
_dew = g.loader.area_data["STORY_PROGRESSION"]["DEWFORD_TOWN"]["travel_options"]
check({o.get("ride") for o in _dew if o.get("door") == "harbor"} == {"hoenn_briney_slateport", "hoenn_briney_104"},
      "Dewford's harbour boats sail too")
_keep = dict(story.story_flags)
story.story_flags.update({"met_mr_stone": True, "received_pokedex_hoenn": True})
story.player_team = [mk(258)]
story.current_area_key, story.last_area_key = "HOENN_ROUTE_104", "PETALBURG_CITY"
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(3)
_br = next((m_ for m_ in p.run.floor.movers if m_.kind == "figure" and isinstance(m_.payload, dict) and m_.payload.get("text") == "Mr. Briney"), None)
said.clear(); _legs, _ride_shot, _picked = 0, False, False
if _br is not None:
    p._use_figure(_br)
for _ in range(4000):
    st = g.current_state
    if isinstance(st, _PLS):
        _picked = [c[0] for c in st.choices]
        st.pick("DEWFORD_TOWN")
        continue
    if isinstance(st, _ATS) and getattr(st, "scene", None):
        _legs = max(_legs, len(st.scene))
        if not _ride_shot and getattr(st, "timer", 0) < 500:
            _ride_shot = True; st.draw(); shot("scene_briney_sea")
    talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
    if talking:
        _note(st)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        else:
            st.dialogue_box.advance()
    st.update(); st.draw()
    if story.current_area_key == "DEWFORD_TOWN" and hasattr(g.current_state, "player") and not isinstance(g.current_state, _ATS):
        break
check(_br is not None and _picked == ["Dewford Town"] and any("sail" in l for l in said),
      f"Mr. Briney asks if you'll sail, and where ({_picked})")
check(_legs in (6, 1) and story.current_area_key == "DEWFORD_TOWN" and tuple(getattr(g.current_state, "player", ())) == (11, 9),
      f"the boat crosses the sea and sets you down on Dewford's pier ({_legs} legs, {story.current_area_key} {getattr(g.current_state, 'player', None)})")
shot("scene_briney_dewford")
story.story_flags.clear(); story.story_flags.update(_keep)



def _sc(st):
    return st._scenes() if hasattr(st, "_scenes") and hasattr(st, "run") else None


def _play(until, n=4000, on=None):
    """Play the walked map till until() (talk clicked through, what's said noted); on(st) each frame."""
    for _ in range(n):
        st = g.current_state
        if on:
            on(st)
        talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
        if talking:
            _note(st)
            if getattr(st, "npc_active", False):
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            else:
                st.dialogue_box.advance()
        st.update(); st.draw()
        sc_ = _sc(st)
        if until() and not talking and (sc_ is None or not sc_.busy()):
            return True
    return False


print("j) G11 bundle 3: Rusturf - Mr. Briney comes for Peeko (ORAS zone 75 script 3)")
_keep = dict(story.story_flags)
story.story_flags.update({"rusturf_rescued": True, "rusturf_grunt_met": True, "rusturf_west_reached": True})
story.story_flags.pop("rusturf_briney_thanks", None)
story.player_team = [mk(258)]
g.walk_town_pos, g.walk_town_room, g.walk_town_exit = ("HOENN_RUSTURF_TUNNEL", (15, 5), (-1, 0)), None, None
story.current_area_key, story.last_area_key = "HOENN_RUSTURF_TUNNEL", "HOENN_ROUTE_116"
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
said.clear(); _seen = set()


def _who(st):
    sc_ = _sc(st)
    if sc_ is not None:
        for a_ in sc_.actors:
            _seen.add(str(a_["sheet"]))
        if "em_21.png" in _seen and len(said) >= 2 and "rus" not in _seen:
            _seen.add("rus"); shot("scene_rusturf_briney")


_ok = _play(lambda: story.story_flags.get("rusturf_briney_thanks"), on=_who)
check(_ok and "em_21.png" in _seen and "mon:278" in _seen and any("Briney" in l for l in said) and any("Peeko" in l for l in said),
      f"Mr. Briney hurries in, runs to Peeko, thanks you and takes Peeko home ({len(said)} lines)")
sc_ = _sc(g.current_state)
check(sc_ is not None and not sc_.actors and g.current_state.run.floor.walkable(14, 4),
      "they walk off west together: nobody left standing, Peeko's spot is clear")
shot("scene_rusturf_after")
story.story_flags.clear(); story.story_flags.update(_keep)

print("k) G11 bundle 3: the Lati@s flight - Route 118 to Southern Island with Steven (ORAS zones 45 and 214)")
from src.states.battle import TrainerIntroState as _TIS, TrainerBattleState as _TBS  # noqa: E402


def _beat(st):
    """A trainer battle the check stands in for: won, then back to the map."""
    b = st
    for _ in range(3):
        if isinstance(b, _TIS) and getattr(b, "next_state", None) is not None:
            b = b.next_state
            g.change_state(b); frames(1)
    b = g.current_state
    b.player_won = True
    b.exit_battle()


_keep = dict(story.story_flags); _inv = dict(story.inventory); _team = list(story.player_team)
for k in ("got_mega_bracelet", "hoenn_eon_flight", "hoenn_eon_island_landed", "southern_island_grunt_met",
          "southern_island_grunt_beaten", "hoenn_eon_met"):
    story.story_flags.pop(k, None)
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
story.badges["HOENN"] = ["STONE_BADGE", "KNUCKLE_BADGE", "DYNAMO_BADGE", "HEAT_BADGE", "BALANCE_BADGE"]
story.player_team = [mk(258)]; story.player_team[0].level = 40
g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
g.arrive_floor = ("HOENN_ROUTE_118", 0, [40, 7])
story.current_area_key, story.last_area_key = "HOENN_ROUTE_118", "MAUVILLE_CITY"
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
said.clear(); _fl = {"legs": 0, "shot": False}


def _fly(st):
    if isinstance(st, _ATS) and getattr(st, "scene", None):
        _fl["legs"] = max(_fl["legs"], len(st.scene))
        if not _fl["shot"] and st.ride_t > 150:
            _fl["shot"] = True; shot("scene_eon_flight")
    sc_ = _sc(st)
    if sc_ is not None and story.current_area_key == "HOENN_SOUTHERN_ISLAND" and len(sc_.actors) >= 3 and "beach" not in _fl:
        _fl["beach"] = True; shot("scene_eon_beach")


_ok = _play(lambda: story.story_flags.get("hoenn_eon_island_landed") and story.current_area_key == "HOENN_SOUTHERN_ISLAND", 6000, on=_fly)
check(_ok and _fl["legs"] == 3 and any("Southern Island" in l for l in said),
      f"Steven on Route 118 takes you: Latios and Latias carry you over the sea to Southern Island ({_fl['legs']} legs, {story.current_area_key})")
check(any("dream" in l for l in said) and getattr(g.current_state, "floor_i", 0) == 0,
      "on the beach the Eon Pokemon fly off, and Steven feels something odd")
story.defeated_trainers.pop("HOENN_SOUTHERN_ISLAND", None)   # (the save's own beaten grunt: a new visit)
g.arrive_floor = ("HOENN_SOUTHERN_ISLAND", 1, [13, 16])
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
_fought = []


def _grunt(st):
    if isinstance(st, (_TIS, _TBS)):
        _fought.append(1); _beat(st)


_play(lambda: story.story_flags.get("hoenn_eon_met") or story.current_area_key == "HOENN_ROUTE_118", 6000,
      on=lambda st: (_grunt(st), _fly(st), (not _fl.get("eon") and any("drifts" in l for l in said)
                                              and (_fl.update(eon=True), shot("scene_eon_gift")))))
_play(lambda: story.current_area_key == "HOENN_ROUTE_118" and hasattr(g.current_state, "run"), 4000)
check(_fought and story.story_flags.get("southern_island_grunt_beaten"), "in the island's heart the grunt is waiting: beaten")
check(story.story_flags.get("got_mega_bracelet") and any(x and x.id == 381 and x.level == 30 for x in story.player_team + list(story.pc_pokemon.values() if isinstance(story.pc_pokemon, dict) else story.pc_pokemon or []))
      and story.inventory.get("LATIOSITE") and story.inventory.get("MEGA_BRACELET"),
      "Latios (Omega Ruby) comes down to you: Lv 30, its Latiosite and Steven's Mega Bracelet")
check(story.current_area_key == "HOENN_ROUTE_118" and tuple(g.current_state.run.player) == (44, 7),
      f"and back over the sea to Route 118 ({story.current_area_key} {getattr(getattr(g.current_state, 'run', None), 'player', None)})")
shot("scene_eon_back")
story.story_flags.clear(); story.story_flags.update(_keep); story.inventory.clear(); story.inventory.update(_inv); story.player_team = _team

print("l) G11 bundle 3: the Primal awakening in the Seafloor Cavern (ORAS zone 111 script 2)")
_keep = dict(story.story_flags)
for k in ("seafloor_orb_raised", "seafloor_awakening_seen"):
    story.story_flags.pop(k, None)
story.story_flags.update({"hoenn_version": "OMEGA_RUBY", "seafloor_cavern_cleared": True})
g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
g.arrive_floor = ("HOENN_SEAFLOOR_CAVERN", 9, [10, 41])
story.current_area_key, story.last_area_key = "HOENN_SEAFLOOR_CAVERN", "HOENN_ROUTE_128"
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
said.clear(); _aw = {}


def _wake(st):
    sc_ = _sc(st)
    if sc_ is None:
        return
    looks = {str(a_["sheet"]) for a_ in sc_.actors}
    if "primal_groudon.png" in looks and "primal" not in _aw:
        _aw["primal"] = True; shot("scene_primal_awake")
    if "em_195.png" in looks and "em_196.png" in looks and "both" not in _aw:
        _aw["both"] = True; shot("scene_primal_leaders")


_ok = _play(lambda: story.story_flags.get("seafloor_awakening_seen"), 6000, on=_wake)
check(_ok and story.story_flags.get("seafloor_orb_raised") and any("Red Orb" in l for l in said),
      "Maxie (Omega Ruby), beaten, walks up to sleeping Groudon and raises the Red Orb")
check(_aw.get("primal") and any("Primal Groudon has awoken" in l for l in said),
      "Primal Groudon wakes with a roar and bursts away to the surface")
check(_aw.get("both") and any("Archie" in l for l in said) and any("Sootopolis" in l for l in said),
      "Archie runs in with word of the weather, everyone flees, and Groudon heads for Sootopolis")
shot("scene_primal_after")
story.story_flags.clear(); story.story_flags.update(_keep)

print("m) G11 bundle 3: the Museum's and the Space Center's leaders walk up once their people are beaten")
for _area, _beaten, _done, _start, _who in (
        ("HOENN_OCEANIC_MUSEUM", ["museum_grunt_1_beaten", "museum_grunt_2_beaten"], "oceanic_museum_cleared", [3, 8], "Maxie"),
        ("HOENN_SPACE_CENTER", ["space_center_admin_beaten", "badge_mind_earned"], "space_center_cleared", None, "Maxie")):
    _keep = dict(story.story_flags)
    for k in (_done, "museum_leader_met", "space_center_leader_met"):
        story.story_flags.pop(k, None)
    story.story_flags.update({f: True for f in _beaten}); story.story_flags["hoenn_version"] = "OMEGA_RUBY"
    story.defeated_trainers.pop(_area, None)
    _f = MAPS[_area]["floors"][1]
    _st = _start or next([x, y] for y, r in enumerate(_f["art"]) for x, c in enumerate(r) if c == "." and 2 < x)
    g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
    g.arrive_floor = (_area, 1, list(_st))
    story.current_area_key, story.last_area_key = _area, None
    p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
    said.clear(); _met = []
    _sh = []

    def _lead(st):
        if isinstance(st, (_TIS, _TBS)):
            _met.append(st)
        elif not _sh and any(_who in l for l in said):
            _sh.append(1); shot("scene_leader_" + _area.lower())
    _play(lambda: _met, 3000, on=_lead)
    _b = _met[0] if _met else None
    _b = _b.next_state if isinstance(_b, _TIS) and getattr(_b, "next_state", None) else _b
    check(_met and any(_who in l for l in said), f"{_area}: {_who} walks up, says his piece, and the battle starts ({said[:1]}, {type(_b).__name__})")
    if _met:
        g.change_state(p); frames(1)
    story.story_flags.clear(); story.story_flags.update(_keep)

print("n) G12 bundle A: the Delta Episode's opening - Littleroot, Petalburg, Devon, Granite Cave")
_keep = dict(story.story_flags); _inv = dict(story.inventory)
for k in [k for k in story.story_flags if k.startswith("delta_")] + ["got_meteorite_shard"]:
    story.story_flags.pop(k, None)
story.story_flags.update({"beat_hoenn_champion": True, "hoenn_version": "OMEGA_RUBY", "received_pokedex_hoenn": True,
                          "hoenn_mom_sendoff": True, "delta_started": True, "move_offer_hoenn": True,
                          "helped_wally": True, "petalburg_center_tour": True})
story.player_team = [mk(260)]; story.player_team[0].level = 60
g.dungeon_routes = True; g.walk_towns = True


def _tplay(until, n=3000, on=None):
    """_play for a town's walking map (its scenes are st.scenes)."""
    for _ in range(n):
        st = g.current_state
        if on:
            on(st)
        talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
        if talking:
            _note(st)
            if getattr(st, "npc_active", False):
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            else:
                st.dialogue_box.advance()
        st.update(); st.draw()
        sc_ = getattr(st, "scenes", None) or _sc(st)
        if until() and not talking and (sc_ is None or not sc_.busy()):
            return True
    return False


def _shot_when(word, name):
    done = []

    def on(st):
        if not done and any(word in l for l in said) and (getattr(st, "npc_active", False) or getattr(getattr(st, "dialogue_box", None), "visible", False)):
            done.append(1); shot(name)
    return on


said.clear()
t = town("LITTLEROOT_TOWN", "HOENN_ROUTE_101")
t.player = t.anim_from = (5, 10); t.anim = 0; t.walk_goal = None; frames(2)
t.step(0, -1)
_ok = _tplay(lambda: story.story_flags.get("delta_zinnia_littleroot"), on=_shot_when("Zinnia", "scene_delta_zinnia_littleroot"))
check(_ok and any("Zinnia" in l for l in said) and any("Aster" in l for l in said),
      "Littleroot: out of your door after Mom's news, Zinnia and Aster are waiting, and leave up Route 101")
said.clear()
t = town("LITTLEROOT_TOWN", "HOENN_ROUTE_101", room="rival_2")
_ok = _tplay(lambda: story.story_flags.get("delta_rival_keystone"), on=_shot_when("Key Stone", "scene_delta_rival_keystone"))
check(_ok and any("Key Stone" in l for l in said) and any("Petalburg" in l for l in said),
      f"next door, your friend's Key Stone is gone - in by the window - and she was heading for Petalburg ({type(g.current_state).__name__} {getattr(g.current_state, 'room', None)} {[(sc_.pending(x), x.get('flag')) for sc_ in [getattr(g.current_state, 'scenes', None)] if sc_ for x in sc_.list]} {said[:2]})")
for ver, who, admin in (("ALPHA_SAPPHIRE", "Matt", "matt"), ("OMEGA_RUBY", "Courtney", "courtney")):
    for k in ("delta_admin_petalburg_met", "delta_courtney_petalburg", "delta_matt_petalburg", "delta_steven_call_petalburg"):
        story.story_flags.pop(k, None)
    story.story_flags["hoenn_version"] = ver
    said.clear(); _met = []
    t = town("PETALBURG_CITY", "HOENN_ROUTE_102")
    t.player = t.anim_from = (13, 10) if ver == "OMEGA_RUBY" else (5, 12); t.anim = 0; t.walk_goal = None; frames(2)   # (from the east too: the playthrough's way in)
    t.step(-1, 0) if ver == "OMEGA_RUBY" else t.step(0, -1)
    _sheets = set()

    def _pb(st, _met=_met, _sheets=_sheets):
        if isinstance(st, (_TIS, _TBS)):
            _met.append(st)
        for a in (getattr(getattr(st, "scenes", None), "actors", None) or []):
            _sheets.add(str(a.get("sheet")))
        if ver == "OMEGA_RUBY":
            _shot_cw(st)
    _shot_cw = _shot_when("Key Stone", "scene_delta_petalburg")
    _tplay(lambda: _met, on=_pb)
    _b = _met[0].next_state if _met and isinstance(_met[0], _TIS) and getattr(_met[0], "next_state", None) else (_met[0] if _met else None)
    _name = str(getattr(_b, "trainer_name", "") or getattr(_b, "opponent_name", "") or (getattr(_b, "trainer_info", None) or {}).get("name", ""))
    check(_met and any("Wally" in l for l in said) and any(f"{who}:" in l for l in said) and "em_135.png" in _sheets,
          f"{ver}: Petalburg - {who} has Wally cornered by his door, turns on you, and battles ({_name or type(_b).__name__} {said[:3]} {sorted(_sheets)[:5]})")
    if _met:
        _beat(_met[0])
        frames(2)
    story.story_flags["delta_" + admin + "_petalburg"] = True
    said.clear()
    _ok = _tplay(lambda: story.story_flags.get("delta_steven_call_petalburg"), on=_shot_when("Entry Call", "scene_delta_steven_call"))
    check(_ok and any("Steven" in l for l in said) and any("Devon" in l for l in said) and not story.story_flags.get(
          "delta_" + ("courtney" if admin == "matt" else "matt") + "_petalburg"),
          f"{ver}: afterwards Wally goes in, and Steven's Entry Call sends you to Devon (only {who} in this version) ({getattr(g.current_state, 'player', None)} {[(x['spec'].get('path'), x['m'].pos, x['m'].path) for x in getattr(getattr(g.current_state, 'scenes', None), 'actors', [])]} {getattr(getattr(g.current_state, 'scenes', None), 'playing', None) and g.current_state.scenes.playing[1]} {said[-2:]})")
said.clear()
t = town("RUSTBORO_CITY", "HOENN_ROUTE_104", room="devon_3")
_ok = _tplay(lambda: story.story_flags.get("delta_devon_story"), on=_shot_when("Mr. Stone", "scene_delta_devon"))
check(_ok and any("Infinity Energy" in l for l in said) and any("Granite Cave" in l for l in said),
      "Devon's top floor: Mr. Stone tells the old weapon's story and the rocket plan, and asks for a Meteorite Shard")
said.clear(); _met = []
story.defeated_trainers.pop("HOENN_GRANITE_CAVE", None)
g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
g.arrive_floor = ("HOENN_GRANITE_CAVE", 0, [7, 4])
story.current_area_key, story.last_area_key = "HOENN_GRANITE_CAVE", "HOENN_ROUTE_106"
p = _PS(g); g.states["play"] = p; g.change_state(p); frames(2)
_zon = _shot_when("painting", "scene_delta_zinnia_granite")
_play(lambda: _met, 3000, on=lambda st: (_met.append(st) if isinstance(st, (_TIS, _TBS)) else _zon(st)))
check(_met and any("painting" in l for l in said) and any("Aster" in l for l in said),
      "Granite Cave's back room: Zinnia at the old painting with Aster, then her battle")
if _met:
    _beat(_met[0]); frames(2)
story.story_flags["delta_zinnia_granite"] = True
said.clear()
_ok = _play(lambda: story.story_flags.get("got_meteorite_shard"), 3000, on=_shot_when("Meteorite Shard", "scene_delta_shard"))
check(_ok and story.inventory.get("METEORITE_SHARD", 0) > 0 and any("Space Center" in l for l in said),
      "she hands over a Meteorite Shard and goes; Steven calls you to the Space Center")
story.story_flags.clear(); story.story_flags.update(_keep); story.inventory.clear(); story.inventory.update(_inv)

print("o) G12 bundle B: the Space Center's plan, Meteor Falls, Devon's grunts, the Space Center attack and the shifter")
_keep = dict(story.story_flags); _inv = dict(story.inventory)
for k in [k for k in story.story_flags if k.startswith(("delta_", "h4_rustboro_city_delta"))]:
    story.story_flags.pop(k, None)
story.story_flags.update({"beat_hoenn_champion": True, "hoenn_version": "OMEGA_RUBY", "received_pokedex_hoenn": True,
                          "hoenn_mom_sendoff": True, "move_offer_hoenn": True, "helped_wally": True, "petalburg_center_tour": True,
                          "delta_started": True, "got_meteorite_shard": True})
for _a in ("HOENN_SPACE_CENTER", "HOENN_METEOR_FALLS"):
    story.defeated_trainers.pop(_a, None)


def _go_floor(area, fl, at, came):
    g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
    g.arrive_floor = (area, fl, list(at))
    story.current_area_key, story.last_area_key = area, came
    p_ = _PS(g); g.states["play"] = p_; g.change_state(p_); frames(2)
    return p_


said.clear()
_go_floor("HOENN_SPACE_CENTER", 1, [13, 2], "MOSSDEEP_CITY")
_ok = _play(lambda: story.story_flags.get("delta_space_center_plan"), 3000, on=_shot_when("warp hole", "scene_delta_space_plan"))
check(_ok and any("Cozmo:" in l for l in said) and any("Zinnia:" in l for l in said) and any("Meteor Falls" in l for l in said),
      f"the Space Center's 2F: Cozmo's rocket plan, Zinnia's warning, and a second shard in Meteor Falls ({said[:2]})")
said.clear()
_go_floor("HOENN_METEOR_FALLS", 1, [9, 5], "HOENN_ROUTE_114")
_dr1, _dr2 = _shot_when("over here", "scene_delta_draconid_0"), _shot_when("Elder:", "scene_delta_draconid")
_ok = _play(lambda: story.story_flags.get("delta_draconid_story"), 3000, on=lambda st: (_dr1(st), _dr2(st)))
check(_ok and any("Lorekeeper" in l for l in said) and any("Devon" in l for l in said),
      f"Meteor Falls: Steven and the Draconid elder - Rayquaza, the Lorekeeper Zinnia; Steven goes back to Devon ({said[:2]})")
said.clear()
t = town("RUSTBORO_CITY", "HOENN_ROUTE_104")
t.player = t.anim_from = (11, 21); t.anim = 0; t.walk_goal = None; frames(2)
t.step(0, -1)
_ok = _tplay(lambda: story.story_flags.get("delta_devon_raid_seen"), on=_shot_when("burst into Devon", "scene_delta_devon_raid"))
_grunts = [o.get("text") for o in g.loader.area_data["STORY_PROGRESSION"]["RUSTBORO_CITY"]["explore_options"]
           if "(Devon" in str(o.get("text")) and story.check_condition(o.get("condition"))] if hasattr(story, "check_condition") else ["?"]
check(_ok and any("Devon" in l for l in said) and any("Grunt:" in l for l in said),
      f"Rustboro: a scientist runs out of Devon with the grunts behind him ({said[:3]})")
for _i in (1, 2, 3):
    story.story_flags[f"h4_rustboro_city_delta_grunt_{_i}"] = True
said.clear()
t = town("RUSTBORO_CITY", "HOENN_ROUTE_104")
t.player = t.anim_from = (11, 21); t.anim = 0; t.walk_goal = None; frames(2)
t.step(0, -1)
_ok = _tplay(lambda: story.story_flags.get("delta_shifter_stolen"), on=_shot_when("dimensional shifter", "scene_delta_shifter_stolen"))
check(_ok and any("dimensional shifter" in l for l in said) and any("Space Center" in l for l in said),
      f"after the three grunts: they got away with the dimensional shifter, off to the Space Center ({getattr(g.current_state, 'player', None)} {said[:2]})")
story.story_flags["delta_shifter_stolen"] = True
said.clear()
t = town("MOSSDEEP_CITY", "HOENN_ROUTE_124")
t.player = t.anim_from = (64, 25); t.anim = 0; t.walk_goal = None; frames(2)
t.step(0, -1)
_ok = _tplay(lambda: story.story_flags.get("delta_admin_space_glimpse"), on=_shot_when("Inside, quickly", "scene_delta_glimpse"))
check(_ok and any("Courtney:" in l for l in said), f"Mossdeep: Courtney and her grunts hurry into the Space Center ({getattr(g.current_state, 'player', None)} {said[:2]})")
for ver, who in (("ALPHA_SAPPHIRE", "Aqua"), ("OMEGA_RUBY", "Magma")):
    story.story_flags["hoenn_version"] = ver
    for k in ("delta_space_center_horde_met", "delta_space_center_horde"):
        story.story_flags.pop(k, None)
    said.clear(); _met = []
    _go_floor("HOENN_SPACE_CENTER", 0, [7, 8], "MOSSDEEP_CITY")
    _hz = _shot_when("stairs", "scene_delta_horde") if ver == "OMEGA_RUBY" else (lambda st: None)
    _play(lambda: _met, 3000, on=lambda st: (_met.append(st) if isinstance(st, (_TIS, _TBS)) else _hz(st)))
    _b = _met[0].next_state if _met and isinstance(_met[0], _TIS) and getattr(_met[0], "next_state", None) else (_met[0] if _met else None)
    _n = len([p_ for p_ in (getattr(_b, "opponent_team", None) or []) if p_ is not None])
    check(_met and any("stairs" in l for l in said), f"{ver}: the Space Center's 1F - five {who} grunts hold the stairs, all at once ({_n} Pokemon)")
    if _met:
        _beat(_met[0]); frames(2)
    story.story_flags["delta_space_center_horde"] = True
story.story_flags.pop("delta_space_center_horde", None)   # (the 2F pair stand there as soon as the shifter is stolen: the
said.clear(); _met = []                                    #  grunts' battle is fought after the building has opened)
_go_floor("HOENN_SPACE_CENTER", 1, [13, 2], "MOSSDEEP_CITY")
_play(lambda: _met, 3000, on=lambda st: (_met.append(st) if isinstance(st, (_TIS, _TBS)) else None))
_b = _met[0].next_state if _met and isinstance(_met[0], _TIS) and getattr(_met[0], "next_state", None) else (_met[0] if _met else None)
_bo = getattr(_b, "battle_options", None) or {}
check(_met and (_bo.get("partner") or {}).get("name") == "Steven" and _bo.get("second_trainer"),
      f"2F: Courtney and a grunt against you and Steven - a Multi Battle ({type(_b).__name__} {sorted(_bo)})")
if _met:
    _beat(_met[0]); frames(2)
story.story_flags["delta_space_center_multi"] = True
said.clear()
_ok = _play(lambda: story.story_flags.get("delta_shifter_crushed"), 3000, on=_shot_when("crushed", "scene_delta_shifter_crushed"))
check(_ok and any("Aster" in l for l in said) and any("crushed" in l for l in said) and any("base" in l for l in said),
      f"then Aster snatches the shifter, Zinnia crushes it, takes Courtney's Key Stone and heads for the team's base ({said[:3]})")
story.story_flags.clear(); story.story_flags.update(_keep); story.inventory.clear(); story.inventory.update(_inv)

print("p) G12 bundle C: the hideout, Steven again, Wallace in Sootopolis, Sky Pillar's five chapters")
_keep = dict(story.story_flags); _inv = dict(story.inventory)
for k in [k for k in story.story_flags if k.startswith("delta_")]:
    story.story_flags.pop(k, None)
story.story_flags.update({"beat_hoenn_champion": True, "hoenn_version": "ALPHA_SAPPHIRE", "received_pokedex_hoenn": True,
                          "hoenn_mom_sendoff": True, "move_offer_hoenn": True, "helped_wally": True, "petalburg_center_tour": True,
                          "seafloor_cavern_cleared": True, "sootopolis_wallace_met": True, "delta_started": True,
                          "got_meteorite_shard": True, "delta_shifter_crushed": True, "delta_space_center_plan": True,
                          "delta_space_center_horde_met": True, "delta_space_center_horde": True, "delta_space_center_multi": True,
                          "delta_shifter_stolen": True, "delta_draconid_story": True})
for _a in ("HOENN_TEAM_HIDEOUT", "HOENN_SPACE_CENTER", "HOENN_SKY_PILLAR"):
    story.defeated_trainers.pop(_a, None)
story.inventory.pop("SHARPEDONITE", None)
story.story_flags.pop("got_sharpedonite", None)
said.clear()
_go_floor("HOENN_TEAM_HIDEOUT", 2, [18, 2], "LILYCOVE_CITY")
_r = getattr(g.current_state, "run", None)
if _r:
    _r.player = (22, 7); frames(2)
    g.current_state.run.player = (22, 7)
    try:
        g.current_state.step(0, 1)
    except Exception:
        pass
_ok = _play(lambda: story.story_flags.get("delta_hideout_keystone"), 4000, on=_shot_when("grabbed the Key Stone", "scene_delta_hideout"))
check(_ok and any("Zinnia:" in l for l in said) and any("Archie" in l for l in said) and story.inventory.get("SHARPEDONITE"),
      f"the hideout (Alpha Sapphire): Zinnia beats Archie, takes his Key Stone and goes; Shelly hands you the Sharpedonite; Steven calls ({said[:2]} {story.inventory.get('SHARPEDONITE')})")
# one of each Mega Stone a version (12-15): whoever has it already (the glint on a hideout's floor) gets the words alone
_had15 = story.inventory.get("SHARPEDONITE", 0)
_flag15 = story.story_flags.get("got_sharpedonite")
story.story_flags.pop("delta_hideout_keystone", None)
said.clear()
_go_floor("HOENN_TEAM_HIDEOUT", 2, [18, 2], "LILYCOVE_CITY")
_r = getattr(g.current_state, "run", None)
if _r:
    _r.player = (22, 7); frames(2)
    g.current_state.run.player = (22, 7)
    try:
        g.current_state.step(0, 1)
    except Exception:
        pass
_ok = _play(lambda: story.story_flags.get("delta_hideout_keystone"), 4000)
check(_ok and _had15 == 1 and _flag15 and story.inventory.get("SHARPEDONITE", 0) == 1 and any("already have one" in l for l in said),
      f"...with the hideout floor's Sharpedonite in the Bag, Shelly gives no second one ({story.inventory.get('SHARPEDONITE')}, {[l for l in said if 'Shelly' in l][-1:]})")
from src.states.overworld.common import _run_story_event as _rse15
_got15 = []
for _sc15 in MAPS["HOENN_BATTLE_FRONTIER"]["scenes"]:
    _ev15 = next((c["event"] for c in _sc15.get("cast") or [] if (c.get("event") or {}).get("gift_item")), None)
    if not _ev15:
        continue
    _st15 = next(iter(_ev15["gift_item"]))
    _keep15 = (story.inventory.pop(_st15, None), story.story_flags.pop(_ev15["flag"], None))
    _ls15 = []
    for _ in range(2):
        _rse15(g.current_state, _ev15, lambda c: True, _ls15.extend)
    _got15.append((_st15, _ev15["flag"], story.inventory.get(_st15, 0), any("already got" in l for l in _ls15)))
    if _keep15[0] is not None:
        story.inventory[_st15] = _keep15[0]
    else:
        story.inventory.pop(_st15, None)
    if _keep15[1] is None:
        story.story_flags.pop(_ev15["flag"], None)
check(sorted(_got15) == [("CAMERUPTITE", "got_cameruptite", 1, True), ("SHARPEDONITE", "got_sharpedonite", 1, True)],
      f"the Frontier's pier (ORAS's Battle Resort): the other team's stone once, words alone if you have it ({_got15})")
_scp = [t for t in g.loader.area_data["STORY_PROGRESSION"]["HOENN_SPACE_CENTER"]["trainer_pool"][:3]]
check(not any(story.trainer_on_map("HOENN_SPACE_CENTER", i, t) for i, t in enumerate(_scp)),
      f"after the title the Space Center's story grunt, admin and leader are gone - no rematch on the Delta visit ({[t['name'] for t in _scp]})")
said.clear()
_go_floor("HOENN_SPACE_CENTER", 1, [13, 2], "MOSSDEEP_CITY")
_ok = _play(lambda: story.story_flags.get("delta_lorekeeper_told"), 3000, on=_shot_when("Lorekeeper", "scene_delta_lorekeeper"))
check(_ok and any("Wallace" in l for l in said), f"the Space Center: Steven - only a Lorekeeper opens Sky Pillar; find Wallace ({said[:1]})")
said.clear()
t = town("SOOTOPOLIS_CITY", "HOENN_ROUTE_126")
t.player = t.anim_from = (29, 8); t.anim = 0; t.walk_goal = None; frames(2)
t.step(0, -1)
_ok = _tplay(lambda: story.story_flags.get("delta_wallace_sootopolis"), on=_shot_when("Draconids", "scene_delta_wallace_sootopolis"))
check(_ok and any("Wallace:" in l for l in said), f"Sootopolis: Wallace by the Cave of Origin will open Sky Pillar ({getattr(g.current_state, 'player', None)} {said[:1]})")
_o = find_opt("HOENN_ROUTE_131", "BATTLE WALLACE") if "find_opt" in globals() else None
story.story_flags["delta_wallace_131"] = True
_rep_sp = getattr(story, "repel_routes", 0)
story.repel_routes = 99
for _n, (_fl, _at, _d) in enumerate(((2, [11, 7], (0, -1)), (3, [5, 2], (-1, 0)), (4, [9, 4], (1, 0)), (5, [7, 2], (-1, 0)),
                                     (6, [9, 3], (1, 0))), 1):
    said.clear()
    _go_floor("HOENN_SKY_PILLAR", _fl, _at, "HOENN_ROUTE_131")
    try:
        g.current_state.run.floor.movers[:] = [m for m in g.current_state.run.floor.movers if m.kind != "wild"]   # (the wild Pokemon walking
        #  the floors: one reaching you opened its catch / run choice now and then, and the chapter never came - the flaky fails)
        g.current_state.run.player = tuple(_at); frames(1)
        g.current_state.step(*_d)
    except Exception:
        pass
    _ok = _play(lambda: story.story_flags.get("delta_pillar_ch%d" % _n), 3000,
                on=_shot_when("Zinnia:", "scene_delta_pillar_%d" % _n))
    check(_ok and any("Zinnia:" in l for l in said), f"Sky Pillar floor {_fl - 1}F: Zinnia's chapter {_n} of the Draconids' story ({said[:1]})"
          + ("" if _ok else f" [{type(g.current_state).__name__} {getattr(getattr(g.current_state, 'run', None), 'index', None)} {getattr(getattr(g.current_state, 'run', None), 'player', None)} ch{_n - 1}={story.story_flags.get('delta_pillar_ch%d' % (_n - 1))} w131={story.story_flags.get('delta_wallace_131')} mode={getattr(g.current_state, 'mode', None)}]"))
story.story_flags.clear(); story.story_flags.update(_keep); story.inventory.clear(); story.inventory.update(_inv)

print("q) G12 bundle D: the apex in ORAS's order - Rayquaza comes, Dragon Ascent, Zinnia, then the 3D ride and Deoxys")
_keep = dict(story.story_flags); _inv = dict(story.inventory); _team = list(story.player_team)
story.story_flags.update({"beat_hoenn_champion": True, "hoenn_version": "OMEGA_RUBY", "received_pokedex_hoenn": True,
                          "hoenn_mom_sendoff": True, "got_meteorite_shard": True, "delta_wallace_131": True,
                          **{"delta_pillar_ch%d" % _n: True for _n in range(1, 6)}})
for _k in ("delta_apex_scene", "rayquaza_awakened", "delta_dragon_ascent", "delta_zinnia_defeated", "delta_episode_cleared"):
    story.story_flags.pop(_k, None)
story.defeated_trainers.pop("HOENN_SKY_PILLAR", None)
said.clear()
_go_floor("HOENN_SKY_PILLAR", 7, [12, 13], "HOENN_ROUTE_131")
try:
    g.current_state.run.player = (12, 13); frames(1)
    g.current_state.step(0, -1)
except Exception:
    pass
_ok = _play(lambda: story.story_flags.get("delta_apex_scene"), 5000, on=_shot_when("swallowed", "scene_delta_apex"))
check(_ok and any("Mega Evolve" in l for l in said) and any("swallowed" in l for l in said) and any("Aster" in l for l in said),
      f"the apex: Zinnia and Aster under the meteor shower, Rayquaza comes but can't change till it swallows your glowing shard ({said[:2]})")
_sp = g.loader.area_data["STORY_PROGRESSION"]["HOENN_SKY_PILLAR"]
_menu = {o["text"]: o for o in _sp["route_menu"]}
check(_menu["SUMMON RAYQUAZA"]["condition"][0] == "delta_apex_scene" and _sp["area_boss"].get("level") == 70,
      "then Rayquaza tests you (Lv 70) - before Zinnia's battle, as in ORAS")
check(_sp["trainer_pool"][0].get("when_flags") == ["delta_dragon_ascent"] and _menu["RIDE RAYQUAZA INTO SPACE"]["condition"][0] == "delta_zinnia_defeated",
      "Zinnia battles you after Rayquaza is caught (a rematch stands on the top if you lose); the ride opens once she's beaten")
_ray = mk(384); _ray.moves = ["EXTREME-SPEED", "DRAGON-PULSE", "DRAGON-DANCE", "FLY"]
story.player_team = [mk(258), _ray]
story.story_flags["rayquaza_awakened"] = True
said.clear()
try:
    g.current_state.run.player = (12, 12); frames(1)
    g.current_state.step(0, -1)
except Exception:
    pass
_ok = _play(lambda: type(g.current_state).__name__ != "PlayState"
            and not hasattr(g.current_state, "run"), 5000, on=_shot_when("Dragon Ascent", "scene_delta_dragon_ascent"))
check("DRAGON-ASCENT" in _ray.moves and "FLY" not in _ray.moves and "Battle" in type(g.current_state).__name__ + type(getattr(g.current_state, "next_state", None)).__name__,
      f"Zinnia teaches Rayquaza Dragon Ascent in place of Fly, then battles you ({_ray.moves} {type(g.current_state).__name__})")
from src.states.delta_ride import DeltaRide as _DR, END as _END
_boss = dict(_menu["RIDE RAYQUAZA INTO SPACE"]["boss"])
check(_boss.get("cutscene") == "delta_ride" and _boss.get("level") == 80, "the ride: the 3D ride into space first, then Deoxys (Lv 80)")
story.story_flags["delta_zinnia_defeated"] = True
_go_floor("HOENN_SKY_PILLAR", 7, [14, 10], "HOENN_ROUTE_131")
_ps = g.current_state
_ps.action_challenge_boss(dict(_boss, lines=None))
_r = g.current_state
check(isinstance(_r, _DR), f"RIDE RAYQUAZA INTO SPACE plays the ride ({type(_r).__name__})")
if isinstance(_r, _DR) and SHOTS:
    for _t, _n in ((2.5, "rise"), (9.5, "space"), (12.6, "meteoroid"), (15.0, "shatter"), (17.4, "delta")):
        _r.t = _t; _r.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, "scene_delta_ride_%s.png" % _n))
    _r.t = 0.0
for _ in range(int(_END * 25) + 30):
    if not isinstance(g.current_state, _DR):
        break
    g.current_state.update()
_b = g.current_state
_foe = getattr(_b, "opponent_pokemon", None)
check(type(_b).__name__ == "WildBattleState" and getattr(_foe, "id", None) == 386 and getattr(_foe, "level", None) == 80,
      f"after the ride: Deoxys, Lv 80 ({type(_b).__name__} {getattr(_foe, 'id', None)} {getattr(_foe, 'level', None)})")
# (back on top after Deoxys: Aster brings Zinnia's letter, then the ending on Omega Ruby's own stages - delta_ending.py)
from src.states.delta_ending import DeltaEnding as _DE, SHOTS as _ESHOTS
for _k in ("delta_episode_cleared", "delta_ending_seen"):
    story.story_flags.pop(_k, None)
story.story_flags["delta_episode_cleared"] = True
_go_floor("HOENN_SKY_PILLAR", 7, [15, 10], "HOENN_ROUTE_131")
said.clear()
_ok = _play(lambda: isinstance(g.current_state, _DE), 3000)
_e = g.current_state
_shots = []
if isinstance(_e, _DE):
    for _i, _sh in enumerate(_ESHOTS):
        _e.i, _e.t = _i, (9.0 if _i == 0 else _e.secs(_i) * 0.5)
        _e.draw(); _shots.append(_e.caption(_i, _e.t))
        if SHOTS:
            pygame.image.save(g.screen, os.path.join(SHOTS, "scene_delta_end_%d_%s.png" % (_i, _sh["key"])))
    _e.i, _e.t = 0, 0.0
    for _ in range(int(sum(_e.secs(_j) for _j in range(len(_ESHOTS))) * 25) + 60):
        if not isinstance(g.current_state, _DE):
            break
        g.current_state.update()
_play(lambda: story.story_flags.get("delta_ending_seen"), 600)
_zin = [m for m in getattr(getattr(getattr(g.current_state, "run", None), "floor", None), "movers", []) if m.kind == "trainer"
        and "Zinnia" in str((m.payload[1] or {}).get("name") if isinstance(m.payload, (list, tuple)) else "")]
check(_ok and len(_shots) == len(_ESHOTS) and story.story_flags.get("delta_ending_seen") and hasattr(g.current_state, "run") and not _zin,
      f"after Deoxys: Aster brings Zinnia's letter; the ending plays on Omega Ruby's 3D stages ({len(_shots)} shots), then back on the top - Zinnia gone ({_ok} {story.story_flags.get('delta_ending_seen')} {type(g.current_state).__name__} {len(_zin)})")
story.player_team = _team
story.story_flags.clear(); story.story_flags.update(_keep); story.inventory.clear(); story.inventory.update(_inv)
story.repel_routes = _rep_sp

print("r) the 3D pass (Jordan 12-14: every scene 3D with 2D sprites): G11's walked scenes on Omega Ruby's own places")
_staged = {}
for _k, _m in MAPS.items():
    if not _k.startswith(("HOENN_", "LITTLEROOT", "PETALBURG")):
        continue
    for _part in [_m] + list((_m.get("rooms") or {}).values()) + list(_m.get("floors") or []):
        for _scx in _part.get("scenes") or []:
            if isinstance(_scx, dict) and _scx.get("stage3d"):
                _staged[_scx.get("flag")] = _scx["stage3d"]
_want = ["hoenn_truck_intro", "hoenn_mom_sendoff", "hoenn_birch_chased", "hoenn_wally_caught", "rusturf_briney_thanks",
         "seafloor_orb_raised", "seafloor_awakening_seen", "hoenn_eon_island_landed", "southern_island_grunt_met",
         "hoenn_eon_met", "museum_leader_met", "space_center_leader_met"]
_bad = [f for f in _want if f not in _staged or not os.path.exists("assets/3d/hoenn_scenes/%s.npz" % _staged[f]["stage"])
        or len(_staged[f].get("fit") or []) != 4]
check(not _bad, f"{len(_want)} scenes have a stage (assets/3d/hoenn_scenes, ORAS's own maps) and a fit onto it (missing: {_bad})")
_dstage, _dmiss = 0, []
for _k, _m in MAPS.items():
    for _part in [_m] + list((_m.get("rooms") or {}).values()) + list(_m.get("floors") or []):
        for _scx in _part.get("scenes") or []:
            _f = str(_scx.get("flag", ""))
            if not _f.startswith(("delta_", "got_meteorite_shard")) or _f == "delta_ending_seen":
                continue
            _st = _scx.get("stage3d") or {}
            _all = list((_st.get("versions") or {}).values()) or [_st]
            if all(v.get("stage") and os.path.exists("assets/3d/hoenn_scenes/%s.npz" % v["stage"]) and len(v.get("fit") or []) == 4 for v in _all):
                _dstage += 1
            else:
                _dmiss.append(_f)
check(_dstage >= 28 and not _dmiss and "174" in str(MAPS), f"the Delta Episode's walked scenes on Omega Ruby's places too ({_dstage}; the hideout each version's own; missing: {_dmiss})")
from src.world import oras_stage as _ost
from src.dungeon import live3d as _l3
g.live3d_headless = True
if _l3.available(g):   # (a card that draws: the truck scene really drawn on its stage, you on Omega Ruby's ground there)
    for _k in list(story.story_flags):
        if "hoenn" in _k:
            story.story_flags.pop(_k, None)
    story.story_flags["hoenn_version"] = "OMEGA_RUBY"
    _tm = list(story.player_team); story.player_team = []
    g.walk_town_pos, g.walk_town_room, g.walk_town_exit = ("LITTLEROOT_TOWN", (3, 10), (1, 0)), None, None
    story.current_area_key, story.last_area_key = "LITTLEROOT_TOWN", None
    g.change_state(_CS(g))
    _drawn, _sp = None, None
    for _ in range(400):
        _st = g.current_state
        _st.update()
        _sp = _ost.spec(_st)
        if _sp:
            _drawn = _ost.draw(_st, g.screen, _st._view(), g.assets.fonts)
            break
    _scn = _ost._SCENES.get("z6")
    _fx = _sp["fit"] if _sp else [0, 0, 0, 0]
    _g0 = _scn.ground_under(_fx[0] * 4.5 + _fx[1], _fx[2] * 10.5 + _fx[3]) if _scn is not None else None
    check(_drawn is not None and _sp.get("hide") == ["ow:em:truck"] and _g0 is not None and abs(_g0) < 0.5,
          f"the truck scene drawn on ORAS's Littleroot (its own truck there, ours left off); you on its ground ({_g0})")
    if SHOTS:
        _st.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, "scene_3d_truck.png"))
    story.player_team = _tm
    story.story_flags.clear(); story.story_flags.update(_keep)
from src.states.overworld.area_transition import AreaTransitionState as _ATS, ride_scene as _ride
_rides = ("hoenn_briney_dewford", "hoenn_briney_104", "hoenn_briney_slateport", "hoenn_briney_slateport_back",
          "hoenn_eon_flight", "hoenn_eon_flight_back")
g.live3d_headless = True
_bad = []
if _l3.available(g):
    for _r in _rides:
        _st = _ATS(g, "DEWFORD_TOWN", initial_message=["..."], ride=_r)
        _legs = _st.scene or []
        if not _legs or not all(l.get("stage3d") for l in _legs):
            _bad.append((_r, "flat"))
            continue
        _tot = sum(l["frames"] for l in _legs)
        for _k in (0.1, 0.5, 0.9):
            _st.ride_t = int(_tot * _k)
            _st._draw_scene()
        _l0 = _legs[0]["stage3d"]
        if "briney" in _r and _l0.get("model") != "boat":
            _bad.append((_r, "no boat"))
    check(not _bad, f"Briney's boat and the Eon pair's flight ride in 3D on Omega Ruby's own seas (its own boat model, you and Briney on deck) - 6 rides drawn ({_bad})")
_had = g.__dict__.get("live3d", "none")
g.live3d = False
check(all(not any(l.get("stage3d") for l in (_ride(g, _r) or [{"stage3d": 1}])) for _r in _rides),
      "no live 3D (a phone): the rides play their flat Emerald legs as before")
g.__dict__.pop("live3d") if _had == "none" else setattr(g, "live3d", _had)
from src.states import delta_ending as _dend
_lit = max(len(_dend.stars(t)) for t in (2.0, 4.0, 6.0, 8.0))
check(_lit >= 8 and os.path.exists("assets/3d/hoenn_delta/star.npz") and os.path.exists("assets/graphics/delta_ending/star.png"),
      f"the Litleonid shower: Omega Ruby's own meteoroid flame, small and many ({_lit} at once; star.npz + the phone's star.png)")
_de = _dend.DeltaEnding(g)
_card = _de.letter_card((960, 540))
_px = _card.get_at((12, _card.get_height() // 2))[:3] if _card is not None else (0, 0, 0)
check(_card is not None and _card.get_width() > 500 and abs(_px[0] - 243) < 40 and abs(_px[2] - 204) < 50,
      f"Zinnia's letter: a sheet of the Journal's parchment, its vines, woodcut and hand ({_px})")
g.live3d_headless = False

print("t) G11 bundle 4: the early story on Omega Ruby's places, and Birch's lab played out (ORAS zone 227 script 4)")
_want4 = {"OLDALE_TOWN": "z7", "HOENN_ROUTE_103": "z25", "HOENN_PETALBURG_WOODS": "z82", "HOENN_ROUTE_104": "z26",
          "HOENN_ROUTE_101": "z23", "HOENN_ROUTE_102": "z24", "PETALBURG_CITY": "z13"}
_bad4 = [(k, sc.get("flag") or sc.get("who")) for k, z in _want4.items() for sc in MAPS[k].get("scenes") or []
         if (sc.get("stage3d") or {}).get("stage") not in (z,) and not str(sc.get("flag", "")).startswith("delta_")]
_lab = MAPS["LITTLEROOT_TOWN"]["rooms"]["lab"]["scenes"][0]
check(not _bad4 and _lab["stage3d"]["stage"] == "z227" and all(os.path.exists("assets/3d/hoenn_scenes/%s.npz" % z) for z in list(_want4.values()) + ["z227"]),
      f"Oldale, Routes 101-104, Petalburg Woods and Petalburg's walked scenes on ORAS's own places (off: {_bad4})")
_keep = dict(story.story_flags)
story.story_flags.update({"hoenn_birch_rescued": True, "hoenn_birch_thanked": True, "hoenn_rival_103": True})
story.story_flags.pop("received_pokedex_hoenn", None); story.story_flags.pop("hoenn_lab_dex_scene", None)
_balls = story.balls_left
said.clear()
t = town("LITTLEROOT_TOWN", "HOENN_ROUTE_101", room="lab")
_ok = _tplay(lambda: story.story_flags.get("received_pokedex_hoenn"), on=_shot_when("Pok\u00e9 Balls!", "scene_lab_dex"))
_sc4 = getattr(g.current_state, "scenes", None)
check(_ok and any("Route 103" in l for l in said) and any("Pok\u00e9dex" in l for l in said) and story.balls_left == _balls + 10
      and _sc4 is not None and not _sc4.actors,
      f"Birch's lab: you walk up, he gives the Pok\u00e9dex, your rival the Balls and heads out ({story.balls_left - _balls} Balls, {said[:1]})")
story.story_flags.clear(); story.story_flags.update(_keep)
print("u) G11 bundle 5: every walked Hoenn scene on ORAS's places (left flat: Mauville, the Frontier - Emerald's own - and the Trick House)")
_TOWNS5 = "LITTLEROOT_TOWN OLDALE_TOWN PETALBURG_CITY RUSTBORO_CITY DEWFORD_TOWN SLATEPORT_CITY VERDANTURF_TOWN FALLARBOR_TOWN LAVARIDGE_TOWN FORTREE_CITY LILYCOVE_CITY MOSSDEEP_CITY SOOTOPOLIS_CITY PACIFIDLOG_TOWN EVER_GRANDE_CITY".split()
_flat5, _n5 = [], 0
for _k, _m in MAPS.items():
    if not (_k.startswith("HOENN") or _k in _TOWNS5) or "TRICK_HOUSE" in _k or _k == "HOENN_BATTLE_FRONTIER":
        continue
    for _part in [_m] + list((_m.get("rooms") or {}).values()) + list(_m.get("floors") or []):
        for _scx in _part.get("scenes") or []:
            if _scx.get("flag") == "delta_ending_seen":
                continue
            _st5 = _scx.get("stage3d") or {}
            _all5 = list((_st5.get("versions") or {}).values()) or [_st5]
            if all(v.get("stage") and os.path.exists("assets/3d/hoenn_scenes/%s.npz" % v["stage"]) and len(v.get("fit") or []) == 4 for v in _all5):
                _n5 += 1
            else:
                _flat5.append((_k, _scx.get("flag") or _scx.get("who")))
check(_n5 >= 85 and not _flat5, f"{_n5} walked scenes on ORAS's places; flat: {_flat5}")
print(f"\n##### {fails} failures")
