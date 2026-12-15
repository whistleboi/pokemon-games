# Hisui batch 3 (12-02): the Cobalt Coastlands walked (16 maps on Jordan's cut, joined by land and - where the sea runs
# on across a cut - by sea, "surf_exits"; Firespit Island by sea only; Iscan's home; Seaside Hollow) and missions 10-11:
# Kamado and Irida, Irida at the Beachside Camp, Palina at Veilstone Cape, Iscan at Aipom Hill and his Dusclops task,
# Basculegion fed at Ginkgo Landing and its ride, the Miss Fortune sisters at Molten Arena, Iscan's Volcano Balms, the
# Noble Arcanine, the fourth star. Glue after harness_head.py:  bash dev/checks/run.sh hisui_b3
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
COAST = ["SPRING_PATH", "ISLESPY_SHORE", "SEAGRASS_HAVEN", "FIRESPIT_ISLAND", "WINDBREAK_STAND", "CASTAWAY_SHORE",
         "VEILSTONE_CAPE", "LUNKERS_LAIR", "GINKGO_LANDING", "TRANQUILITY_COVE_WEST", "TRANQUILITY_COVE", "SANDS_REACH",
         "AIPOM_HILL", "BATHERS_LAGOON", "DEADWOOD_HAUNT", "TOMBOLO_WALK", "SEASIDE_HOLLOW"]


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


print("1) the Coastlands: 16 maps + Seaside Hollow, joined by land and sea, wild Pokemon from the game")
for key in COAST:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    pool = g.loader.area_data.get(a.get("wild_pool_percentages", ""), {})
    back = all(key in (_tm.get(t) or {}).get("exits", {}).values() for t in m.get("exits", {}).values()
               if not str(t).startswith(("OUT:", "ROOM:")))
    check(bool(m.get("art")) and a.get("region") == "HISUI" and bool(pool) and back,
          f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out (each leads back), {len(pool)} species")
fs = _tm["FIRESPIT_ISLAND"]
check({c for c, t in fs["exits"].items() if t != "LAVA_DOME_SANCTUM"} <= set(fs.get("surf_exits", [])),
      f"Firespit Island: reached by sea only - its one door the Lava Dome's, batch 7 ({fs['exits']})")
check("home" in _tm["AIPOM_HILL"].get("rooms", {}), "Iscan's home: a room off Aipom Hill")
check("356" in g.loader.area_data.get("DEADWOOD_HAUNT_PERCENTAGES", {}), "Deadwood Haunt: Dusclops live there")
from src.states.overworld.dungeon import art_recipe
_leg = art_recipe(dict(_tm["VEILSTONE_CAPE"]))["legend"]
_u = next(c for c, t in _tm["VEILSTONE_CAPE"]["exits"].items() if t == "FIRESPIT_ISLAND")
check(_leg.get(_u, {}).get("surf") is True, f"Veilstone Cape's way to Firespit Island is surfed ({_u}: {_leg.get(_u)})")

print("2) travel: Jubilife's front gate and the two camps")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_trial_caught",
           "hi_joined", "hi_cyllene_set", "received_pokedex_hisui", "hi_buizel_shown", "hi_zisu_lesson", "hi_senior_battled",
           "hi_m6", "hi_mai_met", "hi_lian_battled", "hi_irida_battled", "hi_kleavor_calmed", "hi_ride_wyrdeer", "hi_m8",
           "hi_mire_senior", "hi_arezu_met", "hi_volo2_battled", "hi_calaba_task", "hi_ursaluna_calmed", "hi_ride_ursaluna",
           "hi_lilligant_calmed", "hi_m9", "hi_coin_battled"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_1", "STAR_2", "STAR_3"]
gate = opts(_tm["HISUI_JUBILIFE"], "To Cobalt Coastlands")
check(bool(gate) and gate[0]["event"]["travel"] == "GINKGO_LANDING" and "world:hisui_story:rank:3" in gate[0]["condition"],
      "the gate guard: to the Cobalt Coastlands at three stars (the Beachside Camp)")
check(bool(opts(_tm["GINKGO_LANDING"], "Back to Jubilife")) and bool(opts(_tm["TOMBOLO_WALK"], "Back to Jubilife")),
      "both Coastlands camps: back to Jubilife")

print("3) missions 10-11")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m10"), f"Kamado and Irida: the lordless island ({said[:1]})")
ir = [c for c in opts(_tm["GINKGO_LANDING"], "Irida") if (c.get("event") or {}).get("battle")]
check(bool(ir) and ir[0]["event"]["battle"]["team"] == [471, 133] and ir[0]["event"]["battle"]["levels"] == [30, 15],
      "Irida at the Beachside Camp: Glaceon 30, Eevee 15")
check(bool(opts(_tm["VEILSTONE_CAPE"], "Warden Palina")) and bool(opts(_tm["AIPOM_HILL"], "Warden Iscan"))
      and bool(opts(_tm["GINKGO_LANDING"], "Warden Iscan")), "Palina at Veilstone Cape, Iscan at Aipom Hill and Ginkgo Landing")
food = [c for c in opts(_tm["AIPOM_HILL"], "Warden Iscan") if (c.get("event") or {}).get("flag") == "hi_basculegion_food"]
check(bool(food) and "world:hisui_story:caught:356" in food[0]["condition"], "Iscan's food needs a Dusclops caught")
sis = {n: [c for c in opts(fs, n) if (c.get("event") or {}).get("battle")] for n in ("Coin", "Charm", "Clover")}
check(all(sis.values()) and [sis[n][0]["event"]["battle"]["team"] for n in ("Coin", "Clover", "Charm")] == [[454], [460], [112, 94]],
      "the Miss Fortune sisters at Molten Arena: Coin's Toxicroak, Clover's Abomasnow, Charm's Rhydon + Gengar")
b = _sp["FIRESPIT_ISLAND"]["area_boss"]
check(b["id"] == 2040 and b["level"] == 36 and b["condition"] == "hi_volcano_balms" and b["noble"]["balm"] == "VOLCANO_BALM"
      and fs.get("boss_spot"), f"Firespit Island: {b['name']} Lv. 36, a Noble battle with Volcano Balms")
flags.update({"hi_irida3_battled": True, "hi_palina_met": True, "hi_iscan_task": True})
# the sea: without Basculegion Veilstone Cape's way to Firespit is shut; with it you surf across
_va = _tm["VEILSTONE_CAPE"]["art"]
_spots = [(x, y) for y, r in enumerate(_va) for x, c in enumerate(r) if c == _u]
_wx, _wy, _dx, _dy = next((x - dx, y - dy, dx, dy) for x, y in _spots for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))
                          if 0 <= y - dy < len(_va) and 0 <= x - dx < len(_va[0]) and _va[y - dy][x - dx] == "o")
flags["hi_ride_basculegion"] = True
st = walked("VEILSTONE_CAPE", (_wx, _wy))
go(_dx, _dy)
st = until(("DungeonState",), 200)
check(getattr(st, "area_key", None) == "FIRESPIT_ISLAND", f"on Basculegion: Veilstone Cape -> Firespit Island by sea ({getattr(st, 'area_key', None)})")
flags.update({"hi_fs_coin": True, "hi_fs_clover": True, "hi_fs_sisters": True, "hi_volcano_balms": True})
story.game.data.data.setdefault("bag", {})
bx, by = fs["boss_spot"]
_art = fs["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in OPEN_T)
t = walked("FIRESPIT_ISLAND", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState" and bool(getattr(cur, "noble", None)) and cur.noble["balm"] == "VOLCANO_BALM",
      f"walking up to Arcanine: a Noble battle with Volcano Balms ({type(cur).__name__})")
flags.update({"hi_arcanine_calmed": True})
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
from src.world import hisui_story as _hs
check(talk(t, "Cyllene") and _hs.rank(story) == 4, f"Cyllene: the fourth star ({story.badges.get('HISUI')})")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m11"), "Kamado: the next mission (11)")
print(f"##### {len(fails)} failures")
