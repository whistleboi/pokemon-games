# Unova batch 13 (11-29): the legends and the far south, today, on Black 2's own maps. 13a: Routes 17 and 18 and the P2
# Laboratory (Route 17's currents; Route 18's trainers, boulders and items, Crasher Wake, the Magma Stone that wakes Heatran,
# the healer and the Rare Bone buyer; the P2 Lab island and its lab). 13b: Twist Mountain, Clay Tunnel (miners, carts) and
# the Underground Ruins (the switch, Regirock, Registeel, Regice), Regigigas.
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

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
