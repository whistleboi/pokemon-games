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

print(f"\n##### {fails} failures")
