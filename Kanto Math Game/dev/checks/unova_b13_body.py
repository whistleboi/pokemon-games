# Unova batch 13 (11-29): the legends and the far south, today, on Black 2's own maps. 13a: Routes 17 and 18 and the P2
# Laboratory (Route 17's currents; Route 18's trainers, boulders and items, Crasher Wake, the Magma Stone that wakes Heatran,
# the healer and the Rare Bone buyer; the P2 Lab island and its lab).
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
tmaps = json.load(open("assets/town_maps.json", encoding="utf-8"))
prog = json.load(open("assets/unova_area_data.json", encoding="utf-8"))
SP = prog["STORY_PROGRESSION"]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())


def opts(m):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) 13a: Route 1's gate -> Route 17 (the sea) -> Route 18, and the P2 Lab's island")
r1, r17, r18, p2 = (tmaps[k] for k in ("UNOVA_ROUTE_1", "UNOVA_ROUTE_17", "UNOVA_ROUTE_18", "P2_LABORATORY"))
check(r1["rooms"]["gate"]["exits"].get("<") == "UNOVA_ROUTE_17" and set(r17["exits"].values()) >= {"UNOVA_ROUTE_18", "P2_LABORATORY", "UNOVA_ROUTE_1"}
      and set(r18["exits"].values()) == {"UNOVA_ROUTE_17"} and set(p2["exits"].values()) == {"UNOVA_ROUTE_17"} and "lab" in p2["rooms"],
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

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
