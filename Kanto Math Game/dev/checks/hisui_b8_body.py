# Hisui batch 8 (12-02, hisui-2): Daybreak - PLA's requests 201-258 from the game file's own text: Mai's chain (the Zorua
# pack, the massive mass outbreaks area by area, the Zorua's trick, the sunrise), Ress, Adaman / Irida with your lone
# Dialga / Palkia, Kochika's alpha Onix. (The outbreak spots, the Training Grounds' formats and the Reverie: the Hisui
# session's engine.)
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_b8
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
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
flags = story.story_flags


def opts(m, text=None):
    return [c for o in m.get("people", []) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and (text is None or c.get("text") == text)]


def ev(m, flag):
    return next((c for c in opts(m) if (c.get("event") or {}).get("flag") == flag), None)


def _holds(x):
    neg = x.startswith("not:")
    k = x[4:] if neg else x
    v = story.special_condition(k)
    v = bool(flags.get(k)) if v is None else bool(v)
    return v != neg


def live(c):
    return c is not None and all(_holds(x) for x in c.get("condition") or [])


def boss(key):
    story.current_area_key = key
    b = story.get_current_area_data().get("area_boss") or {}
    return b.get("id"), b.get("name"), b.get("level"), b.get("victory_flag"), b.get("condition")


J = _tm["HISUI_JUBILIFE"]
for _f in ("received_starter_hisui", "hi_credits", "beat_hisui_champion"):
    flags[_f] = True

print("1) 201: Mai, the Zorua pack, Cyllene's orders")
check(live(ev(J, "hi_db_anomaly")), "Mai's new anomaly after the credits")
flags["hi_db_anomaly"] = True
check(live(ev(_tm["RAMANAS_ISLAND"], "hi_db_zorua_seen")), "the Zorua pack on Ramanas Island")
flags["hi_db_zorua_seen"] = True
check(live(ev(J, "hi_db_mai_report")), "back to Mai")
flags["hi_db_mai_report"] = True
check(live(ev(J["rooms"]["hall_3f"], "hi_db_orders")), "Cyllene names the massive mass outbreaks")
flags["hi_db_orders"] = True

print("2) 202-207: area by area with Mai")
CAMP = {"ha_area01": "ASPIRATION_HILL", "ha_area02": "GOLDEN_LOWLANDS", "ha_area03": "GINKGO_LANDING",
        "ha_area04": "WAYWARD_WOOD", "ha_area05": "WHITEOUT_VALLEY"}
for i, (area, camp) in enumerate(CAMP.items(), 1):
    done = "hi_db_mmo%d" % i
    go = ev(J, done + "_go")
    check(live(go) and go["event"]["travel"] == camp, f"{area}: Mai takes you from the gate to {camp}")
    flags[done + "_go"] = True
    br = ev(_tm[camp], done + "_brief")
    check(live(br), f"{area}: Mai's brief at the camp")
    flags[done + "_brief"] = True
    fin = ev(_tm[camp], done)
    check(fin is not None and not live(fin), f"{area}: the report waits on the outbreaks (hi_mmo_done_{area})")
    flags["hi_mmo_done_" + area] = True
    check(live(fin), f"{area}: report once three outbreaks are done")
    flags[done] = True
    if i == 1:
        check(live(ev(J, "hi_db_arezu")), "Arezu's rumour opens the Mirelands")
        flags["hi_db_arezu"] = True
    if i == 2:
        check(ev(_tm[camp], "hi_db_mmo2_brief")["event"].get("gift_item") == {"AGUAV_BERRY": 10}, "Melli's Aguav Berries")
    if i == 3:
        sr = [c for c in opts(_tm["GINKGO_LANDING"]) if (c.get("event") or {}).get("flag") == "hi_db_senior"]
        check(len(sr) == 2 and sr[0]["event"]["battle"]["team"] == [35, 122, 398, 25]
              and sr[0]["event"]["battle"]["levels"] == [61, 62, 62, 63], "your senior's battle at Ginkgo Landing")
        flags["hi_db_senior"] = True
        check(live(ev(J, "hi_db_trick_task")), "205: \"Mai\" asks you to the Secret Hollow")
        flags["hi_db_trick_task"] = True
        check(live(ev(_tm["SECRET_HOLLOW"], "hi_db_trick")), "the Zorua's trick in the Secret Hollow")
        flags["hi_db_trick"] = True
        check(live(ev(J, "hi_db_lian_gift")), "Lian's better berries")
        flags["hi_db_lian_gift"] = True
        check(live(ev(J, "hi_db_mai_real")), "the real Mai: the Highlands next")
        flags["hi_db_mai_real"] = True

print("3) 208: Daybreak")
dg = ev(J, "hi_db_dawn_go")
check(live(dg) and dg["event"]["travel"] == "ASPIRATION_HILL", "Irida takes you to Aspiration Hill")
flags["hi_db_dawn_go"] = True
check(live(ev(_tm["ASPIRATION_HILL"], "hi_daybreak")), "the sunrise with Adaman, Irida and Mai")
flags["hi_daybreak"] = True

print("4) Ress, Adaman, Irida, Kochika")
check(live(ev(J, "hi_db_ress_task")), "250: Zisu's secret weapon")
flags["hi_db_ress_task"] = True
rs = ev(J, "hi_db_ress")
check(live(rs) and rs["event"]["battle"]["team"] == [399, 396, 403] and rs["event"]["battle"]["levels"] == [62] * 3,
      "Ress at the gate: Bidoof, Starly, Shinx 62")
for key, task, flag, team in (("CELESTICA_RUINS", "hi_db_adaman_task", "hi_db_adaman_hope", [470, 197, 134]),
                              ("DIAMOND_SETTLEMENT", "hi_db_irida_task", "hi_db_irida_wish", [471, 196, 136])):
    check(live(ev(_tm[key], task)), f"{flag}: asked after Daybreak")
    flags[task] = True
    b = ev(_tm[key], flag)
    lone = 483 if "adaman" in flag else 484
    check(b is not None and "party_only:%d" % lone in b["condition"] and b["event"]["battle"]["team"] == team,
          f"{flag}: only with your lone {'Dialga' if lone == 483 else 'Palkia'}; the file's team")
ko = [c for c in opts(_tm["OREBURROW_TUNNEL"], "Kochika")]
check(len(ko) == 2, "258: Kochika in Oreburrow Tunnel")
check(boss("OREBURROW_TUNNEL") == (95, "Alpha Onix", 70, "hi_db_onix_calmed", "hi_db_onix_task"), "the alpha Onix, Lv. 70")

print("5) the massive mass outbreaks (src/world/hisui_outbreaks.py)")
from src.world import hisui_outbreaks as MO, seasons as _se
OB = g.loader.area_data.get("HISUI_OUTBREAKS", {}).get("areas", {})
check(sorted(OB) == list(MO.AREAS) and all(len(v["spots"]) >= 20 and len(v["groups"]["common"]) >= 20 for v in OB.values()),
      "every area's spots and packs from the file (%s)" % {k: len(v["spots"]) for k, v in OB.items()})
spot_people = [c["event"]["spot"] for m in _tm.values() if isinstance(m, dict) for c in opts(m)
               if isinstance(c, dict) and (c.get("event") or {}).get("world") == "hisui_outbreaks" and c["event"].get("spot")]
check(len(spot_people) >= 120, f"the spots stand on the maps ({len(spot_people)})")
for k in list(flags):
    if k.startswith(("hi_db_mmo", "hi_mmo_")):
        del flags[k]
_real = _se.area_weather
_se.area_weather = lambda game, key, date=None: None
check(not MO.on(g, "ha_area01"), "no outbreak before Mai's step, in clear weather")
flags["hi_db_mmo1_brief"] = True
check(MO.on(g, "ha_area01"), "Mai's investigation: the Fieldlands' outbreak is on (the story's storm)")
story.current_area_key = "DEERTRACK_HEIGHTS"
check(_se.story_weather(g, "DEERTRACK_HEIGHTS")["weather"] == "RAIN", "the story's rainstorm over the Fieldlands")
spots = MO.today(g, "ha_area01")
check(len(spots) == MO.SPOTS and all(MO.spot_on(g, f) for f in spots), f"today: {MO.SPOTS} spots with packs")
shown = []
class _St:   # (no map here: the event says what gathered)
    game = g
for f in list(spots)[:MO.DONE]:
    for _ in range(MO.PACK):
        MO.event(_St(), {"world": "hisui_outbreaks", "spot": f}, [], shown.append)
check(not any(MO.spot_on(g, f) for f in list(spots)[:MO.DONE]) and flags.get("hi_mmo_done_ha_area01"),
      "three spots cleared -> hi_mmo_done_ha_area01 (Mai's report)")
check(all(l[0].startswith("A pack of ") for l in shown), f"each walk-up meets one of the pack ({shown[0]})")
flags["hi_db_mmo1"] = True
check(not MO.on(g, "ha_area01"), "after the step: none on a clear day")
_se.area_weather = lambda game, key, date=None: "RAIN"
check(MO.on(g, "ha_area01"), "...and one whenever it rains (PLA's rule)")
from src.world import hisui_story as _hs
check(_hs.condition(story, "weather:rain") and not _hs.condition(story, "weather:snow"), "hisui_story's weather:<w>")
story.inventory["AGUAV_BERRY"] = 1
shown.clear()
MO.event(_St(), {"world": "hisui_outbreaks", "aguav": True}, [], shown.append)
check(story.inventory["AGUAV_BERRY"] == 0 and len(shown[0]) >= 2, f"an Aguav Berry: Munchlax tells the outbreaks ({shown[0][1:3]})")
_se.area_weather = _real
print(f"##### {len(fails)} failures")
