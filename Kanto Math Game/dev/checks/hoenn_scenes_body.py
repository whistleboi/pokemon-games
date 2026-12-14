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

print("b) fitted to our map, as our scene's cast")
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

print("c) played on the map")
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
seen, emoted, mom_at, said_n = set(), False, [], 0
for _ in range(4000):
    st = g.current_state
    sc_ = getattr(st, "scenes", None)
    talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
    if sc_ is not None:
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
check(emoted and said, f"Mom calls you from off the screen and a '!' goes up over you ({said[:1]})")
check((10, 8) in mom_at and mom_at[0] in ((5, 9), (6, 9)) and mom_at[-1] == (5, 9),
      f"she comes out of your door, walks up to you, runs back and goes in ({mom_at[:1]} .. {mom_at[-1:]})")
check(len([s for s in said if "Mom" in s]) >= 3 and story.story_flags.get("hoenn_mom_sendoff") and not t._scene_lock,
      f"her three lines, then the scene is over and you can walk ({len(said)} lines)")

print(f"\n##### {fails} failures")
