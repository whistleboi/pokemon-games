# Hisui batch 2 (12-01): the Crimson Mirelands walked (12 maps on Jordan's 3 x 4 cut, the Diamond tents, the Solaceon
# Ruins' cave) and missions 8-9: Kamado, your senior at the Mirelands Camp, Arezu, Volo at the ruins, Coin, Calaba and
# her Ursaluna (calmed with Marsh Balms), the ride, the Noble Lilligant at Brava Arena, the third star. Travel between
# the areas from Jubilife's front gate and the camps. Glue after harness_head.py:  bash dev/checks/run.sh hisui_b2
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
MIRE = ["CLOUDPOOL_RIDGE", "DIAMOND_SETTLEMENT", "HISUI_LAKE_VALOR", "GOLDEN_LOWLANDS", "HISUI_SOLACEON_RUINS",
        "BOLDEROLL_SLOPE", "GAPEJAW_BOG", "SCARLET_BOG", "DRONING_MEADOW", "HOLM_OF_TRIALS", "SLUDGE_MOUND", "URSAS_RING",
        "SOLACEON_RUINS_INSIDE"]


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


print("1) the Mirelands: 12 maps + the ruins' cave, joined, wild Pokemon from the game")
for key in MIRE:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    pool = g.loader.area_data.get(a.get("wild_pool_percentages", ""), {})
    back = all(key in (_tm.get(t) or {}).get("exits", {}).values() for t in m.get("exits", {}).values()
               if not str(t).startswith(("OUT:", "ROOM:")))
    check(bool(m.get("art")) and a.get("region") == "HISUI" and bool(pool) and back,
          f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out (each leads back), {len(pool)} species")
check(set(_tm["DIAMOND_SETTLEMENT"].get("rooms", {})) == {"tent", "tent_b", "tent_c"}
      and set(_tm["HISUI_SOLACEON_RUINS"].get("rooms", {})) == {"tent_a", "tent_d"}, "the Diamond Clan's five tents")

print("2) travel: Jubilife's front gate and the camps")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_trial_caught",
           "hi_joined", "hi_cyllene_set", "received_pokedex_hisui", "hi_buizel_shown", "hi_zisu_lesson", "hi_senior_battled",
           "hi_m6", "hi_mai_met", "hi_lian_battled", "hi_irida_battled", "hi_kleavor_calmed", "hi_ride_wyrdeer"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_1", "STAR_2"]
gate = opts(_tm["HISUI_JUBILIFE"], "To Crimson Mirelands")
check(bool(gate) and gate[0]["event"]["travel"] == "GOLDEN_LOWLANDS" and "world:hisui_story:rank:2" in gate[0]["condition"],
      "the gate guard: to the Crimson Mirelands at two stars (its camp)")
check(bool(opts(_tm["GOLDEN_LOWLANDS"], "Back to Jubilife")) and bool(opts(_tm["SCARLET_BOG"], "Back to Jubilife")),
      "both Mirelands camps: back to Jubilife")

print("3) missions 8-9")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m8"), f"Kamado: Lilligant's frenzy ({said[:1]})")
sen = [c for c in opts(_tm["GOLDEN_LOWLANDS"], "Akari") + opts(_tm["GOLDEN_LOWLANDS"], "Rei") if (c.get("event") or {}).get("battle")]
check(bool(sen) and sen[0]["event"]["battle"]["team"] == [439, 25] and sen[0]["event"]["battle"]["levels"] == [19, 20],
      "your senior at the Mirelands Camp: Mime Jr. 19, Pikachu 20")
coin = [c for c in opts(_tm["GOLDEN_LOWLANDS"], "Coin") if (c.get("event") or {}).get("battle")]
check(bool(coin) and coin[0]["event"]["battle"]["team"] == [454] and coin[0]["event"]["battle"]["levels"] == [23], "Coin: Toxicroak 23")
volo = [c for c in opts(_tm["HISUI_SOLACEON_RUINS"], "Volo") if (c.get("event") or {}).get("battle")]
check(bool(volo) and volo[0]["event"]["battle"]["team"] == [175, 443] and volo[0]["event"]["battle"]["levels"] == [22, 22]
      and volo[0]["event"].get("gift_item", {}).get("WALL_FRAGMENT"), "Volo at the ruins: Togepi, Gible 22; the wall fragment")
check(bool(opts(_tm["DIAMOND_SETTLEMENT"], "Warden Arezu")) and bool(opts(_tm["SLUDGE_MOUND"], "Warden Calaba")),
      "Arezu at the settlement, Calaba at Sludge Mound")
for key, sid, lv, cond in (("URSAS_RING", 901, 26, "hi_calaba_task"), ("DIAMOND_SETTLEMENT", 2047, 30, "hi_ride_ursaluna")):
    b = _sp[key]["area_boss"]
    check(b["id"] == sid and b["level"] == lv and b["condition"] == cond and b.get("noble") and _tm[key].get("boss_spot"),
          f"{key}: {b['name']} Lv. {lv}, a Noble battle (gauge {b['noble']['gauge']}, {b['noble']['balm']})")
flags.update({"hi_m8": True, "hi_mire_senior": True, "hi_arezu_met": True, "hi_volo2_battled": True, "hi_calaba_task": True})
bx, by = _tm["URSAS_RING"]["boss_spot"]
_art = _tm["URSAS_RING"]["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in OPEN_T)
t = walked("URSAS_RING", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState" and bool(getattr(cur, "noble", None)) and cur.noble["balm"] == "MARSH_BALM",
      f"walking up to Ursaluna: a Noble battle with Marsh Balms ({type(cur).__name__})")
flags.update({"hi_ursaluna_calmed": True, "hi_ride_ursaluna": True, "hi_lilligant_calmed": True})
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
from src.world import hisui_story as _hs
check(talk(t, "Cyllene") and _hs.rank(story) == 3, f"Cyllene: the third star ({story.badges.get('HISUI')})")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m9"), "Kamado: the next mission (9)")
print(f"##### {len(fails)} failures")
