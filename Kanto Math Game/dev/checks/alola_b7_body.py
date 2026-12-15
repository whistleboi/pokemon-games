# Alola batch 7 (main, 11-30): Aether Paradise, first visit - the B1F docks (walked), the 1F entrance and the 2F
# conservation area as its floors (the lift), from Ultra Moon's own floor and 3D scenes; USUM part 14: Faba's tour, Wicke,
# Lusamine, the Ultra Beast, the Ultra Recon Squad, Wicke's TM and the ferry to Ula'ula. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b7
import json
import os as _os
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
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the map and its floors")
A = _tm["AETHER_PARADISE"]
pic = (A.get("roofs") or {}).get("_picture", {}).get("f", "")
check(pic == "sm_ground/A_AETHER_DOCKS.png" and all(_os.path.exists("assets/3d/alola/A_%s.npz" % k)
                                                    for k in ("AETHER_DOCKS", "AETHER_PARADISE", "AETHER_CONSERVATION")),
      "Aether Paradise: the docks walked, the entrance and the conservation area in Ultra Moon's own 3D")
check({"entrance", "conservation"} <= set(A.get("rooms", {})),   # (batch 10 adds B2F and the mansion)
      f"its floors ({sorted(A.get('rooms', {}))})")
check(A["rooms"]["entrance"]["exits"].get("k") == "ROOM:conservation" and A["rooms"]["conservation"]["exits"].get("k") == "ROOM:entrance",
      "the lift: entrance <-> conservation area")
check(set(A["exits"].values()) == {"HANO_GRAND_RESORT"}, "the docks' ferry back to Hano")
check(any(c.get("action") == "HEAL" for c in _opts_of(A["rooms"]["entrance"]["people"])), "the entrance's heal counter")
from src.states.overworld import dungeon as _dg
_m = _dg.with_rooms(dict(A, floors=None))
check(len(_m.get("floors") or []) >= 3, f"the route walker takes the floors ({len(_m.get('floors') or [])})")

print("2) the story")
_lb = [c for c in _opts_of(_tm["HANO_GRAND_RESORT"]["rooms"]["lobby"]["people"]) if (c.get("event") or {}).get("travel") == "AETHER_PARADISE"]
check(len(_lb) == 1 and _lb[0]["event"].get("land_floor", [None])[0] == 0, "Faba's boat from the Hano lobby, landing in the docks' hall")
check(any(c.get("flag") == "al_aether_tour" for c in A.get("scenes", [])), "the docks: Faba's tour, Wicke takes over")
_sc = A["rooms"]["conservation"].get("scenes", [])
check(len(_sc) == 1 and _sc[0]["cast"][0]["then"] == "event:al_aether_ub", "the garden: Lusamine, then the Ultra Wormhole")
from src.world import story_events as _se
_ub = _se.get("al_aether_ub")["battle"]
check(_ub["team"] == [793] and _ub["levels"] == [27] and _ub["totem"]["aura"] == {"DEF": 2} and _ub.get("no_catch"),
      "the Ultra Beast: Nihilego Lv. 27, aura +2 Defense, no catching")
_sq = [c for c in _opts_of(A["rooms"]["conservation"]["people"]) if c.get("text") == "Ultra Recon Squad"]
check(len(_sq) == 2 and all(c["condition"][0] == "al_aether_ub" for c in _sq), "the Ultra Recon Squad unmask, by side")
_wk = _ev(A["rooms"]["conservation"]["people"], "al_aether_tm")
check(len(_wk) == 1 and _wk[0]["event"]["gift_item"] == {"TM120": 1} and _wk[0]["event"]["travel"] == "MALIE_CITY",
      "Wicke's TM29 Psychic (our TM120) and the ferry on to Malie City")
from src.states.overworld import common as _cm
story.current_area_key = "AETHER_PARADISE"
try:
    st = _cm._start_event_battle(g, "AETHER_PARADISE", dict(_ub), "al_aether_ub")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or getattr(st, "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot] == [(793, 27)], f"the Ultra Beast's battle starts: {[(p.id, p.level) for p in _ot]}")
except Exception as e:
    check(False, f"the Ultra Beast's battle starts ({e!r})")

print("3) walking in from Hano's boat")
story.story_flags.update({"al_hano_faba": True})
st = walked("AETHER_PARADISE", tuple(_lb[0]["event"]["land_floor"][1:]))
settle(120)
check(getattr(g.current_state, "area_key", None) == "AETHER_PARADISE", f"on the docks ({type(g.current_state).__name__})")
if hasattr(g.current_state, "draw"):
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b7_01_docks.png")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("AETHER_PARADISE") == "nj_megafloat01" and _os.path.exists("assets/audio/music/alola/nj_megafloat01.ogg"),
      "Aether Paradise's own track")

print(f"\n##### {len(fails)} failures")
