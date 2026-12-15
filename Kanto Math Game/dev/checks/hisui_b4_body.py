# Hisui batch 4 (12-02, hisui-2): the Coronet Highlands walked (9 maps on Jordan's 3 x 3 cut, joined edge to edge;
# Wayward Cave by its two mouths; three camps) and mission 12: Kamado with Adaman and Melli, Adaman's battle outside the
# hall, Cyllene and Ingo at the Training Grounds, Ingo and Melli by Wayward Cave, the torches, Melli's first battle, Volo
# in the Ancient Quarry, Ingo's battle and Sneasler's ride, Melli at Moonview Arena, the Mountain Balms, the Noble
# Electrode, the fifth star. Glue after harness_head.py:  bash dev/checks/run.sh hisui_b4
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
HIGH = ["MOONVIEW_ARENA", "CELESTICA_RUINS", "CLAMBERCLAW_CLIFFS", "SACRED_PLAZA", "CELESTICA_TRAIL", "SONOROUS_PATH",
        "FABLED_SPRING", "ANCIENT_QUARRY", "WAYWARD_WOOD", "HISUI_WAYWARD_CAVE"]


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


def battle_of(m, text):
    b = [c for c in opts(m, text) if (c.get("event") or {}).get("battle")]
    return b[0]["event"]["battle"] if b else {}


print("1) the Highlands: 9 maps + Wayward Cave, joined, wild Pokemon from the game")
for key in HIGH:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    pool = g.loader.area_data.get(a.get("wild_pool_percentages", ""), {})
    back = all(key in (_tm.get(t) or {}).get("exits", {}).values() for t in m.get("exits", {}).values()
               if not str(t).startswith(("OUT:", "ROOM:")))
    check(bool(m.get("art")) and a.get("region") == "HISUI" and bool(pool) and back,
          f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out (each leads back), {len(pool)} species")
wc = _tm["HISUI_WAYWARD_CAVE"]
check(wc.get("theme") == "cave" and set(wc["exits"].values()) == {"WAYWARD_WOOD", "SONOROUS_PATH"},
      f"Wayward Cave: a cave between Wayward Wood and Sonorous Path ({sorted(set(wc['exits'].values()))})")
check(set(_tm.get("TEMPLE_OF_SINNOH", {}).get("exits", {}).values()) <= {"STONE_PORTAL"},
      "the Temple of Sinnoh's summit path: reached only through the Stone Portal (batch 6 opens it)")

print("2) travel: Jubilife's front gate and the three camps")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_trial_caught",
           "hi_joined", "hi_cyllene_set", "received_pokedex_hisui", "hi_buizel_shown", "hi_zisu_lesson", "hi_senior_battled",
           "hi_m6", "hi_mai_met", "hi_lian_battled", "hi_irida_battled", "hi_kleavor_calmed", "hi_ride_wyrdeer", "hi_m8",
           "hi_mire_senior", "hi_arezu_met", "hi_volo2_battled", "hi_calaba_task", "hi_ursaluna_calmed", "hi_ride_ursaluna",
           "hi_lilligant_calmed", "hi_m9", "hi_coin_battled", "hi_m10", "hi_irida3_battled", "hi_palina_met",
           "hi_iscan_task", "hi_basculegion_food", "hi_ride_basculegion", "hi_fs_coin", "hi_fs_charm", "hi_fs_sisters",
           "hi_volcano_balms", "hi_arcanine_calmed", "hi_rank4", "hi_m11"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_1", "STAR_2", "STAR_3", "STAR_4"]
gate = opts(_tm["HISUI_JUBILIFE"], "To Coronet Highlands")
check(bool(gate) and gate[0]["event"]["travel"] == "WAYWARD_WOOD" and "world:hisui_story:rank:4" in gate[0]["condition"],
      "the gate guard: to the Coronet Highlands at four stars (the Highlands Camp)")
check(all(opts(_tm[k], "Back to Jubilife") for k in ("WAYWARD_WOOD", "SONOROUS_PATH", "MOONVIEW_ARENA"))
      and all(opts(_tm[k], c) for k, c in (("WAYWARD_WOOD", "Highlands Camp"), ("SONOROUS_PATH", "Mountain Camp"),
                                           ("MOONVIEW_ARENA", "Summit Camp"))),
      "the Highlands, Mountain and Summit Camps: rest, and back to Jubilife")

print("2b) Sneasler's climb walls: steep rock faces ('/', plagrid's climb rule) stop you till Ingo's ride")
_cl = {k: sum(r.count("/") for r in _tm[k]["art"]) for k in HIGH if k != "HISUI_WAYWARD_CAVE"}
check(all(5 <= n <= 250 for n in _cl.values()), f"every Highlands map has its climb walls ({_cl})")
_ww = _tm["WAYWARD_WOOD"]["art"]
_spot = next(((x, y, dx, dy) for y, r in enumerate(_ww) for x, c in enumerate(r) if c == "/"
              for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
              if 0 <= y - dy < len(_ww) and 0 <= x - dx < len(_ww[0]) and _ww[y - dy][x - dx] in OPEN_T), None)
if _spot:
    _x, _y, _dx, _dy = _spot
    flags.pop("hi_ride_sneasler", None)
    walked("WAYWARD_WOOD", (_x - _dx, _y - _dy))
    go(_dx, _dy)
    _p1 = tuple(g.current_state.run.player)
    flags["hi_ride_sneasler"] = True
    walked("WAYWARD_WOOD", (_x - _dx, _y - _dy))
    go(_dx, _dy)
    _p2 = tuple(g.current_state.run.player)
    flags.pop("hi_ride_sneasler", None)
    check(_p1 == (_x - _dx, _y - _dy) and _p2 == (_x, _y),
          f"Wayward Wood's climb wall at ({_x}, {_y}): stops you without Sneasler ({_p1}), climbed with it ({_p2})")
else:
    check(False, "Wayward Wood has a climb wall beside open ground")

print("3) mission 12")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m12"), f"Kamado, Adaman and Melli: Lord Electrode ({said[:1]})")
ad = battle_of(_tm["HISUI_JUBILIFE"], "Adaman")
check(ad.get("team") == [470, 133] and ad.get("levels") == [36, 18], f"Adaman outside the hall: Leafeon 36, Eevee 18 ({ad.get('team')})")
flags["hi_adaman4_battled"] = True
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
check(talk(t, "Cyllene") and flags.get("hi_cyllene_ingo"), "Cyllene: a guide at the Training Grounds")
check(bool(opts(_tm["HISUI_JUBILIFE"], "Ingo")) and bool(opts(_tm["WAYWARD_WOOD"], "Ingo"))
      and bool(opts(_tm["HISUI_WAYWARD_CAVE"], "Ingo")) and bool(opts(_tm["WAYWARD_WOOD"], "Professor Laventon")),
      "Ingo at the Training Grounds, by Wayward Cave and inside it; Laventon at the Highlands Camp")
m1, m2 = battle_of(_tm["SONOROUS_PATH"], "Warden Melli"), battle_of(_tm["MOONVIEW_ARENA"], "Warden Melli")
check(m1.get("team") == [435] and m1.get("levels") == [40] and m2.get("team") == [435, 41, 451]
      and m2.get("levels") == [44, 22, 22], "Melli: Skuntank 40 past the cave; Skuntank 44, Zubat 22, Skorupi 22 at Moonview")
ig = battle_of(_tm["CLAMBERCLAW_CLIFFS"], "Ingo")
ride = [c for c in opts(_tm["CLAMBERCLAW_CLIFFS"], "Ingo") if (c.get("event") or {}).get("flag") == "hi_ride_sneasler"]
check(ig.get("team") == [67, 114, 472] and ig.get("levels") == [41, 41, 42] and bool(ride)
      and ride[0]["event"].get("gift_item") == {"TOXIC_PLATE": 1},
      "Ingo at Clamberclaw Cliffs: Machoke 41, Tangela 41, Gliscor 42; then Sneasler's ride and the Toxic Plate")
check(bool(opts(_tm["ANCIENT_QUARRY"], "Volo")), "Volo in the Ancient Quarry")
from src.world import hms as _hms
check(_hms.RIDE_FLAGS["HISUI"]["HM_ROCK_CLIMB"] == "hi_ride_sneasler", "Sneasler's flag is the Highlands' rock climb")
mv = _tm["MOONVIEW_ARENA"]
b = _sp["MOONVIEW_ARENA"]["area_boss"]
check(b["id"] == 2042 and b["level"] == 46 and b["condition"] == "hi_mountain_balms" and b["noble"]["balm"] == "MOUNTAIN_BALM"
      and mv.get("boss_spot"), f"Moonview Arena: {b['name']} Lv. 46 (Hisuian Electrode), a Noble battle with Mountain Balms")
flags.update({"hi_ingo_met": True, "hi_wayward_brief": True, "hi_wayward_lit": True, "hi_melli1_battled": True,
              "hi_volo4_met": True, "hi_ingo_battled": True, "hi_ride_sneasler": True, "hi_melli2_battled": True,
              "hi_mountain_balms": True})
story.game.data.data.setdefault("bag", {})
bx, by = mv["boss_spot"]
_art = mv["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in OPEN_T)
t = walked("MOONVIEW_ARENA", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState" and bool(getattr(cur, "noble", None)) and cur.noble["balm"] == "MOUNTAIN_BALM",
      f"walking up to Electrode: a Noble battle with Mountain Balms ({type(cur).__name__})")
flags.update({"hi_electrode_calmed": True})
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
from src.world import hisui_story as _hs
check(talk(t, "Cyllene") and _hs.rank(story) == 5, f"Cyllene: the fifth star ({story.badges.get('HISUI')})")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_m13"), "Kamado: the next mission (13, the Icelands)")
print(f"##### {len(fails)} failures")
