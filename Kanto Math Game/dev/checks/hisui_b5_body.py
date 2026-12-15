# Hisui batch 5 (12-02): the Alabaster Icelands walked (13 maps by land and sea, the caves, the Pearl Clan's tents,
# Snowpoint Temple's 1F / 2F / top floor) and mission 13: your senior at the Snowfields Camp, Gaeric's double battle,
# Sabi's chase, the temple's three doors (the titans' marks in the statues' order), Sabi's battle, Braviary, the Braviary
# ride and the Sky Plate, the Eternal Ice, Gaeric's Snow Balms, the Noble Avalugg, the Icicle Plate, the sixth star.
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_b5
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
_sp = g.loader.area_data["STORY_PROGRESSION"]
flags = story.story_flags
OPEN_T = set('.",s')
ICE = ["GLACIER_TERRACE", "HISUI_LAKE_ACUITY", "PEARL_SETTLEMENT", "ICEPEAK_ARENA", "ICEPEAK_CAMP", "AVALUGGS_LEGACY",
       "HEARTS_CRAG", "ARENAS_APPROACH", "ICE_ROCK", "BONECHILL_WASTES", "AVALANCHE_SLOPES", "ICEBOUND_FALLS",
       "WHITEOUT_VALLEY", "ICEPEAK_CAVERN", "SECRET_HOLLOW", "ICE_COLUMN_CHAMBER", "BONECHILL_CAVE", "HIBERNAL_CAVE",
       "CREVASSE_PASSAGE", "SNOWPOINT_TEMPLE_1F", "SNOWPOINT_TEMPLE_2F", "SNOWPOINT_TEMPLE_TOP"]


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


print("1) the Icelands: 13 maps, caves and the temple's floors, joined both ways")
for key in ICE:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    back = all(key in (_tm.get(t) or {}).get("exits", {}).values() or str(t).startswith(("OUT:", "ROOM:"))
               for t in m.get("exits", {}).values() if not str(t).startswith(("OUT:", "ROOM:")))
    check(bool(m.get("art")) and a.get("region") == "HISUI" and back,
          f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out (each leads back)")
check(len(_tm["PEARL_SETTLEMENT"].get("rooms", {})) == 5, "the Pearl Clan's five tents")
check("ACUITY_CAVERN" not in _tm, "Acuity Cavern stays shut till the post-game")

print("2) Snowpoint Temple's doors")
t2 = _tm["SNOWPOINT_TEMPLE_2F"]
check(len(t2.get("barred", [])) == 3 and all(b["until"]["condition"][0].startswith("hi_door_d") for b in t2["barred"]),
      "2F: three great doors, shut till their marks are pressed")
_marks = [l[0].split("mark of ")[1].rstrip(".").upper() for l in t2.get("signs", []) if "mark of" in l[0]]
check(len(_marks) == 14 and sum(r.count("!") for r in t2["art"]) == 14,
      f"the game's 14 statues read like signs, each with a titan's mark ({len(_marks)})")
from src.world import hisui_story as _hs


class _St:
    pass


_s = _St(); _s.game = g
heardl = []
_hs.event(_s, {"press": ["d1", "ROCK"]}, [], heardl.extend)
_hs.event(_s, {"press": ["d1", "ICE"]}, [], heardl.extend)
check(not flags.get("hi_door_d1") and flags.get("hi_seq_d1") == [] and "dark" in heardl[-1], "a wrong mark: the panels go dark")
for _mk in ("ROCK", "STEEL", "ICE"):
    _hs.event(_s, {"press": ["d1", _mk]}, [], heardl.extend)
check(flags.get("hi_door_d1") is True, f"Rock, Steel, Ice: the first door opens ({heardl[-1]})")
st = walked("SNOWPOINT_TEMPLE_2F", tuple(t2["barred"][0]["tiles"][0]))
check(st.run.floor.walkable(*t2["barred"][0]["tiles"][0]) and not st.run.floor.walkable(*t2["barred"][1]["tiles"][0]),
      "door one open, door two still shut")
flags.pop("hi_door_d1", None)
_ns = sorted((y, x) for y, r in enumerate(t2["art"]) for x, c in enumerate(r) if c == "N")
_shut = {tuple(t) for b in t2["barred"] for t in b["tiles"]}
_pan = [(x, y) for (y, x), o in zip(_ns, t2["people"]) if any(c.get("text") == "Door panels" for c in (o if isinstance(o, list) else [o]))]
check(len(_pan) == 3 and not any(t in _shut for t in _pan),
      f"each door's panels stand outside its shut tiles, where a player can reach them ({_pan})")

print("3) mission 13")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_joined",
           "received_pokedex_hisui", "hi_ride_wyrdeer", "hi_ride_ursaluna", "hi_ride_basculegion", "hi_ride_sneasler",
           "hi_electrode_calmed", "hi_m13", "hi_cyllene_set", "hi_buizel_shown", "hi_kleavor_calmed", "hi_lilligant_calmed",
           "hi_arcanine_calmed", "hi_adaman4_battled", "hi_cyllene_ingo"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 6)]
gate = opts(_tm["HISUI_JUBILIFE"], "To Alabaster Icelands")
check(bool(gate) and gate[0]["event"]["travel"] == "WHITEOUT_VALLEY" and "world:hisui_story:rank:5" in gate[0]["condition"],
      "the gate guard: to the Snowfields Camp at five stars")
check(bool(opts(_tm["WHITEOUT_VALLEY"], "Back to Jubilife")) and bool(opts(_tm["ICEPEAK_CAMP"], "Back to Jubilife")),
      "both Icelands camps: back to Jubilife")
sen = [c for c in opts(_tm["WHITEOUT_VALLEY"], "Akari") if (c.get("event") or {}).get("battle")]
check(bool(sen) and sen[0]["event"]["battle"]["team"] == [122, 397, 25], "your senior: Mr. Mime, Staravia, Pikachu")
ga = [c for c in opts(_tm["AVALUGGS_LEGACY"], "Warden Gaeric") if (c.get("event") or {}).get("battle")]
check(bool(ga) and ga[0]["event"]["battle"]["team"] == [362, 478] and ga[0]["event"]["battle"].get("double"),
      "Gaeric: Glalie 48 and Froslass 24, both at once")
chase = [k for k in ("AVALUGGS_LEGACY", "ICEBOUND_FALLS", "HISUI_LAKE_ACUITY", "PEARL_SETTLEMENT") if opts(_tm[k], "Warden Sabi")]
check(len(chase) == 4, f"Sabi's chase: {chase}")
sa = [c for c in opts(_tm["SNOWPOINT_TEMPLE_TOP"], "Warden Sabi") if (c.get("event") or {}).get("battle")]
check(bool(sa) and sa[0]["event"]["battle"]["team"] == [464, 467, 466] and "hi_door_d3" in sa[0]["condition"],
      "Sabi at the temple's top, past the third door: Rhyperior, Magmortar, Electivire")
for key, sid, lv, cond, noble in (("SNOWPOINT_TEMPLE_TOP", 2050, 54, "hi_sabi_battled", False),
                                  ("ICEPEAK_ARENA", 2053, 56, "hi_snow_balms", True)):
    b = _sp[key]["area_boss"]
    check(b["id"] == sid and b["level"] == lv and b["condition"] == cond and bool(b.get("noble")) == noble
          and _tm[key].get("boss_spot"), f"{key}: {b['name']} Lv. {lv}")
rides = [c for c in opts(_tm["SNOWPOINT_TEMPLE_TOP"], "Warden Sabi") if (c.get("event") or {}).get("flag") == "hi_ride_braviary"]
check(bool(rides) and "SKY_PLATE" in rides[0]["event"]["gift_item"], "Sabi: the Braviary ride and the Sky Plate")
ice = opts(_tm["AVALUGGS_LEGACY"], "Braviary")
check(bool(ice) and "ETERNAL_ICE" in ice[0]["event"]["gift_item"] and "hi_ride_braviary" in ice[0]["condition"],
      "the Eternal Ice, on Braviary's wings")
flags.update({"hi_ice_senior": True, "hi_gaeric_battled": True, "hi_sabi1": True, "hi_sabi2": True, "hi_sabi3": True,
              "hi_sabi4": True, "hi_door_d1": True, "hi_door_d2": True, "hi_door_d3": True, "hi_sabi_battled": True,
              "hi_braviary_won": True, "hi_ride_braviary": True, "hi_eternal_ice": True, "hi_snow_balms": True})
story.inventory["SNOW_BALM"] = 10
bx, by = _tm["ICEPEAK_ARENA"]["boss_spot"]
_art = _tm["ICEPEAK_ARENA"]["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in OPEN_T)
t = walked("ICEPEAK_ARENA", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState" and bool(getattr(cur, "noble", None)) and cur.noble["balm"] == "SNOW_BALM",
      f"walking up to Avalugg: a Noble battle with Snow Balms ({type(cur).__name__})")
flags["hi_avalugg_calmed"] = True
check("ICICLE_PLATE" in {k for c in opts(_tm["ICEPEAK_ARENA"], "Warden Gaeric") for k in (c["event"].get("gift_item") or {})},
      "Gaeric: the Icicle Plate")
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
check(talk(t, "Cyllene") and _hs.rank(story) == 6, f"Cyllene: the sixth star ({story.badges.get('HISUI')})")
print(f"##### {len(fails)} failures")
