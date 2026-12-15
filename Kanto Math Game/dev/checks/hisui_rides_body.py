# Hisui's rides and plates (12-02): the Celestica Flute picks a land ride (src/world/hisui_rides.py) - drawn under you,
# at running speed; Basculegion on the water; riding Ursaluna digs up the game's own buried things (each map's "hidden",
# from the search items) and its panel points the way - on foot they stay buried; the six plates from the first three
# areas' Nobles and rides. Glue after harness_head.py:  bash dev/checks/run.sh hisui_rides
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
from src.world import hisui_rides, itemfinder
from src.states.overworld import dungeon as _dg


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


def gifts(key, who, room=None):
    m = _tm[key] if room is None else _tm[key]["rooms"][room]
    return {k for c in opts(m, who) for k in ((c.get("event") or {}).get("gift_item") or {})}


print("1) the plates from the Nobles and the rides")
for key, who, plate in (("GRANDTREE_ARENA", "Warden Lian", "INSECT_PLATE"), ("DEERTRACK_HEIGHTS", "Warden Mai", "MIND_PLATE"),
                        ("SLUDGE_MOUND", "Warden Calaba", "EARTH_PLATE"), ("DIAMOND_SETTLEMENT", "Warden Arezu", "MEADOW_PLATE"),
                        ("GINKGO_LANDING", "Warden Iscan", "SPLASH_PLATE"), ("FIRESPIT_ISLAND", "Warden Iscan", "FLAME_PLATE")):
    check(plate in gifts(key, who), f"{who} ({key}): the {plate.replace('_', ' ').title()}")

# (a "world" event's own flag and gifts: the story runner leaves them to hisui_story - Mai's flute and plate, 12-02)
from src.world import hisui_story as _hsx
_mai = next(c for c in opts(_tm["DEERTRACK_HEIGHTS"], "Warden Mai") if (c.get("event") or {}).get("flag") == "hi_ride_wyrdeer")


class _SX:
    pass


_sx = _SX(); _sx.game = g
_inv0 = story.inventory.get("MIND_PLATE", 0)
_hsx.event(_sx, dict(_mai["event"]), [], lambda l: None)
check(flags.get("hi_ride_wyrdeer") and story.inventory.get("CELESTICA_FLUTE", 0) >= 1 and story.inventory.get("MIND_PLATE", 0) == _inv0 + 1,
      "Mai's world event: its flag, the Celestica Flute and the Mind Plate")
print("2) the Celestica Flute picks your ride")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_joined",
           "received_pokedex_hisui", "hi_ride_wyrdeer", "hi_ride_ursaluna", "hi_ride_basculegion"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_1", "STAR_2", "STAR_3"]
st = walked("GOLDEN_LOWLANDS", (63, 46))
check(story.get_current_region() == "HISUI", f"in Hisui ({story.get_current_region()})")
check([n for n, _p, _l in hisui_rides.owned(story)] == ["wyrdeer", "ursaluna"], f"rides owned: {hisui_rides.owned(story)}")
from src.states.systems.bag import BagState
from src.states.systems.pick_list import PickListState
story.inventory["CELESTICA_FLUTE"] = 1
bag = BagState(g, previous_state=g.current_state) if "previous_state" in BagState.__init__.__code__.co_varnames else BagState(g)
g.change_state(bag); settle(2)
bag.use_item("CELESTICA_FLUTE")
pk = g.current_state
check(isinstance(pk, PickListState) and [v for _l, v in pk.choices] == ["wyrdeer", "ursaluna", ""],
      f"the flute: a pick of Wyrdeer, Ursaluna, on foot ({getattr(pk, 'choices', None)})")
if isinstance(pk, PickListState):
    pk.done("wyrdeer"); settle(20)
check(hisui_rides.current(story) == "wyrdeer" and _dg.skating(g), "on Wyrdeer: running speed")
flags["hi_mount"] = ""
check(hisui_rides.current(story) is None and not _dg.skating(g), "on foot: walking speed")

print("3) drawn under you (Systems' src/world/rides.py)")
from src.world import rides as _rides
for _pick, _want in (("wyrdeer", "wyrdeer"), ("ursaluna", "ursaluna"), ("", None)):
    flags["hi_mount"] = _pick
    st = walked("GOLDEN_LOWLANDS", (63, 46))
    check(_rides.active(st) == _want, f"the flute's pick {_pick or 'on foot'!r}: drawn as {_rides.active(st)}")
flags.pop("hi_mount", None)
check(_rides.active(st) == "wyrdeer", "never picked: Wyrdeer")
flags["hi_mount"] = "wyrdeer"
try:
    st.draw(); _drew = True
    import os as _os
    if _os.environ.get("SHOT"):
        pygame.image.save(g.screen, _os.environ["SHOT"])
except Exception as e:   # noqa: BLE001
    _drew = repr(e)
check(_drew is True, f"the map draws with you riding ({_drew})")
check(hisui_rides.water_id(story) == 902, "Basculegion on the water")

print("4) Ursaluna digs up what's buried")
_gl = _tm["GOLDEN_LOWLANDS"]
spot = next(iter(_gl.get("hidden") or {}), None)
check(bool(spot) and sum(len(m.get("hidden") or {}) for k, m in _tm.items() if k in g.loader.area_data["STORY_PROGRESSION"]
                         and g.loader.area_data["STORY_PROGRESSION"][k].get("region") == "HISUI") > 200,
      f"the game's dig spots on the maps ({spot})")
x, y = (int(v) for v in spot.split(","))
item = _gl["hidden"][spot]
check(item == "DIG:common_02", f"the Golden Lowlands (the Mirelands) dig from the game's own set common_02 ({item})")
_loot = [r[0] for r in __import__("json").load(open("assets/data/hisui_dig.json", encoding="utf-8"))["common_02"]]
have = sum(story.inventory.get(k, 0) for k in _loot) + story.balls_left
flags["hi_mount"] = ""
st = walked("GOLDEN_LOWLANDS", (x, y))
check(not st._hidden_item((x, y)) and sum(story.inventory.get(k, 0) for k in _loot) + story.balls_left == have
      and not itemfinder.dowsing_on(story),
      "on foot: it stays buried, no panel")
flags["hi_mount"] = "ursaluna"
check(itemfinder.dowsing_on(story), "on Ursaluna: its panel is on")
said.clear()
check(st._hidden_item((x, y)) and sum(story.inventory.get(k, 0) for k in _loot) + story.balls_left > have,
      f"on Ursaluna: dug up something from the set ({said[-1:]})")
from src.world import hisui_rides as _HRd
class _Rq:
    def __init__(self, v): self.v = v
    def random(self): return self.v
check(_HRd.dig_roll("DIG:common_01", _Rq(0.0)) == ("BALL_OF_MUD", 5) and _HRd.dig_roll("DIG:common_01", _Rq(0.999)) == ("PEAT_BLOCK", 1)
      and _HRd.dig_roll("STARDUST") == ("STARDUST", 1), "the roll: Ball of Mud x5 first (20%), Peat Block last; a plain item is itself")
check(not st._hidden_item((x, y)), "once only")
flags["hi_mount"] = ""
print(f"##### {len(fails)} failures")
