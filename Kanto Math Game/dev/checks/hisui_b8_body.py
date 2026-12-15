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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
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
        flags["starter_hisui"] = 722
        lv8 = [c for c in sr if live(c)]
        check(len(sr) == 8 and len(lv8) == 1 and lv8[0]["event"]["battle"]["team"] == [35, 122, 398, 389, 25]
              and lv8[0]["event"]["battle"]["levels"] == [61, 62, 62, 63, 63],
              f"your senior's battle at Ginkgo Landing: with Rowlet picked, their Torterra (Jordan 12-02) ({len(sr)}, {len(lv8)})")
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
check(MO.SPOTS_MIN <= len(spots) <= MO.SPOTS_MAX and all(MO.spot_on(g, f) for f in spots)
      and all(MO.WAVE1[0] <= v["left"] <= MO.WAVE1[1] for v in spots.values()),
      f"today: PLA's 11-15 spots with packs of 8-10 ({len(spots)})")
shown = []
class _St:   # (no map here: the event says what gathered)
    game = g
for f in list(spots)[:MO.DONE]:
    for _ in range(40):   # (both waves, if it has a second)
        if MO.spot_on(g, f):
            MO.event(_St(), {"world": "hisui_outbreaks", "spot": f}, [], shown.append)
check(not any(MO.spot_on(g, f) for f in list(spots)[:MO.DONE]) and flags.get("hi_mmo_done_ha_area01"),
      "three spots cleared -> hi_mmo_done_ha_area01 (Mai's report)")
check(all(l[-1].startswith("A pack of ") for l in shown), f"each walk-up meets one of the pack ({shown[0]})")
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

print("6) the Training Grounds (src/world/hisui_training.py)")
from src.world import hisui_training as TG
TD = g.loader.area_data.get("HISUI_TRAINING", {})
check(len(TD.get("regular", {})) == 12 and sorted(TD.get("tenacity", {})) == ["diamond", "galaxy", "pearl"]
      and len(TD.get("solitude", {})) == 242, "Ingo's 12 regular battles, three Tenacity groups, 242 Solitude foes")
check(TD["solitude"]["63"]["team"] == [122] and TD["solitude"]["63"]["moves"]["122"] == ["MIMIC"]
      and TD["solitude"]["399"]["team"] == [133] and TD["solitude"]["399"]["levels"] == [50],
      "Solitude: Abra meets the Mimic-only Mr. Mime 84 (Gared's hint); Bidoof an Eevee 50 (Serebii)")
ing = [c for c in opts(J) if (c.get("event") or {}).get("world") == "hisui_training"]
check(len(ing) == 3 + 1 + 12 + 1 and all("hi_db_training" in c["condition"] for c in ing),
      f"Ingo (3 paths + Solitude), the two boards (12 battles), Gared - after Kamado's word ({len(ing)})")
check(live(ev(J, "hi_db_training")), "Kamado sends you to the Training Grounds after Daybreak")
flags["hi_db_training"] = True
went = []
_go0 = TG._go
TG._go = lambda state, info, flag, lines: went.append((info["name"], info["team"], info["levels"], flag))
_tb0 = TG._tenacity_battle   # (the Path's battles, chained since G9 12-15: each step's battle recorded, not started)
TG._tenacity_battle = lambda game, clan, run, group: went.append(
    (lambda i: (i["name"], i["team"], i["levels"], TG.WON))(TG.tenacity_info(game, clan, run["step"], group)))
class _St2:
    game = g
    def show_message(self, lines, callback=None):
        pass
said2 = []
for k in [k for k in flags if k.startswith(("hi_ten_", "hi_solo_", "hi_db_adaman_hope"))]:
    del flags[k]
TG.event(_St2(), {"world": "hisui_training", "tenacity": "diamond"}, [], said2.append)
check(not went and "isn't riding" in said2[-1][-1], "the Diamond Clan's path waits on Adaman's Hope")
TG.event(_St2(), {"world": "hisui_training", "tenacity": "galaxy"}, [], said2.append)
for _ in range(3):
    flags[TG.WON] = True
    TG.event(_St2(), {"world": "hisui_training", "tenacity": "galaxy"}, [], said2.append)
check([w[0] for w in went] == ["Zisu", "Beni", "Commander Kamado"] and went[0][1:3] == ([78, 428, 392], [62, 62, 63])
      and TG.tier(g, "galaxy") == 2, f"Tenacity: Zisu, Beni, Kamado in a row (tier 1: the file's), then tier 2 ({went[0]})")
went.clear()
TG.event(_St2(), {"world": "hisui_training", "tenacity": "galaxy"}, [], said2.append)
TG.event(_St2(), {"world": "hisui_training", "tenacity": "galaxy"}, [], said2.append)   # (lost: no win flag)
check(len(went) == 1 and went[0][2] == [64, 65, 65] and "ends here" in said2[-1][-1] and not flags.get(TG.RUN),
      "a loss ends the run; tier 2 is the file's _02 team")
team0 = list(story.player_team)
from src.pokemon.data import Pokemon
abra = Pokemon(g.loader.fetch_specific(63), g.assets, size_mult=3.125); abra.level = 30
story.player_team[:] = [abra]
went.clear()
TG.event(_St2(), {"world": "hisui_training", "solitude": True}, [], said2.append)
check(went and went[0][1:] == ([122], [84], "hi_solo_63"), f"Solitude with a lone Abra: Mr. Mime 84, mark hi_solo_63 ({went})")
flags["hi_solo_63"] = True
c0 = story.inventory.get("EXP_CANDY_L", 0)
TG.event(_St2(), {"world": "hisui_training", "solitude": True}, [], said2.append)
check(story.inventory.get("EXP_CANDY_L", 0) == c0 + 3, "a first Solitude win pays 3 Exp. Candy L (PLA's), once")
story.player_team[:] = team0
for s_ in TG.GARED:
    flags["hi_solo_%d" % s_] = True
TG.event(_St2(), {"world": "hisui_training", "gared": True}, [], said2.append)
check(flags.get("hi_gared_paid") and TG.condition(story, "gared_done"), "Gared's fifteen: his prize")

print("7) in the game: Ingo's board on Jubilife's map, an outbreak spot on a walked map")
TG._go = _go0
TG._tenacity_battle = _tb0
flags["move_offer_hisui"] = True   # (the Champion's move offer: not this check's)
st = town("HISUI_JUBILIFE", (20, 18))
ok = talk(st, "Battle Bren")
_btn = next((x for x in getattr(st, "hover_buttons", []) if "Bren" in str(getattr(x, "text", ""))), None)
if _btn is not None:   # (six battles on the board: the pick menu - press Bren's)
    _btn.callback(); settle(80)
b = until({"TrainerIntroState", "TrainerBattleState"})
check(ok and team_of(b) == [(413, 55), (700, 55), (423, 56)], f"Ingo's board: Bren's file team ({ok}, {team_of(b)}, {type(b).__name__}, {said[-3:]})")
flags["hi_db_mmo1_brief"] = True
flags.pop("hi_mmo_done_ha_area01", None)
flags.pop("hi_db_mmo1", None)
flags[MO.STATE] = {}
spots = MO.today(g, "ha_area01")
area_spots = {s_[3]: s_ for s_ in OB["ha_area01"]["spots"]}
fl = next(f for f in spots if area_spots[f][0] in _tm)
mk = area_spots[fl][0]
spot = next(c for c in opts(_tm[mk]) if (c.get("event") or {}).get("spot") == fl)
x, y = spot["event"]["at"]
st = walked(mk, (x, y + 1))
pk = MO.pack(g, fl)["waves"][0]["species"]
MO.event(st, spot["event"], [], lambda ls: said.extend(ls))
enc = getattr(st, "encounter", None)
check(enc is not None and int(enc.payload.id) == int(pk) and getattr(st, "mode", "") == "CHOICE",
      f"walking up to {fl} on {mk}: one of its pack meets you on the map ({pk}, {getattr(enc, 'payload', None) and enc.payload.id})")

print("8) the Eternal Battle Reverie (src/world/hisui_reverie.py)")
from src.world import hisui_reverie as RV
from src.states.overworld import common as _cm
RD = g.loader.area_data.get("HISUI_REVERIE", {})
check(len(RD.get("themes", [])) == 44 and RD["themes"][0]["name"] == "Normal-type" and RD["themes"][-1]["name"] == "Therian Pokemon",
      "the file's 44 challenge themes, in its order, each with Pokemon")
Q = J["rooms"]["quarters"]
bed = next((c for c in opts(Q) if (c.get("event") or {}).get("enter")), None)
check(bed is not None and {"hi_daybreak", "time:night", "world:hisui_reverie:open"} <= set(bed["condition"]),
      "your bed after Daybreak, at night: the voice calls")
rec = []
_s0, _b0 = _cm._say_then, _cm._start_event_battle
_cm._say_then = lambda st_, ls, cb: None
_cm._start_event_battle = lambda game, area, info, flag: rec.append((info["team"], info["levels"], flag))
flags.pop(RV.RUN, None)
heard_r = []
RV.event(_St2(), {"world": "hisui_reverie", "enter": True}, [], heard_r.append)
run = flags.get(RV.RUN)
check(run and len(run["offers"]) == 3 and "Battle number 1" in " ".join(heard_r[-1]), f"entering: three challenges ({heard_r[-1][-3:]})")
RV.event(_St2(), {"world": "hisui_reverie", "pick": 0}, [], heard_r.append)
check(rec and rec[-1][1] == [60] and rec[-1][2] == RV.WON, f"the first challenge: one Pokemon, Lv. 60 ({rec[-1]})")
pts = run["offers"][0][2]
flags[RV.WON] = True
RV.event(_St2(), {"world": "hisui_reverie", "pick": 1}, [], heard_r.append)
check(run["wins"] == 1 and run["points"] == pts and "victory is thine" in heard_r[-1][0], "a win: points, new challenges")
run["points"] = 10
RV.event(_St2(), {"world": "hisui_reverie", "wish": "reroll"}, [], heard_r.append)   # (PLA's wishes since G9: hisui_gaps 14)
check(run["points"] == 0 and "granted" in " ".join(heard_r[-1]), "a wish: new challenges for 10 points")
run["wins"] = 48
run["offers"] = RV.offers(g, run)
RV.event(_St2(), {"world": "hisui_reverie", "pick": 0}, [], heard_r.append)
flags[RV.WON] = True
RV.event(_St2(), {"world": "hisui_reverie", "hear": True}, [], heard_r.append)
check(run["wins"] == 49 and run["offers"] == [[-1, 493, 20]], "the 50th battle: Arceus alone")
RV.event(_St2(), {"world": "hisui_reverie", "pick": 0}, [], heard_r.append)
check(rec[-1][:2] == ([493], [100]), f"Arceus, Lv. 100 ({rec[-1]})")
flags[RV.WON] = True
RV.event(_St2(), {"world": "hisui_reverie", "hear": True}, [], heard_r.append)
check(flags.get("hi_rev_arceus") and run["wins"] == 50, "Arceus beaten at 50: its mark")
c0 = story.inventory.get("EXP_CANDY_L", 0)
RV.event(_St2(), {"world": "hisui_reverie", "pick": 0}, [], heard_r.append)
RV.event(_St2(), {"world": "hisui_reverie", "hear": True}, [], heard_r.append)   # (that one lost)
check(not flags.get(RV.RUN) and story.inventory.get("EXP_CANDY_L", 0) == c0 + 10 + 20 and flags.get(RV.BEST) == 50,
      f"a loss ends it: 50 wins -> 10 + 5 + 5 + 10 Exp. Candy L, best 50 ({heard_r[-1][-2:]})")
_cm._say_then, _cm._start_event_battle = _s0, _b0
flags[RV.RUN] = {"wins": 3, "points": 0, "offers": [[0, 399, 3], [1, 155, 3], [2, 54, 3]]}
st = town("HISUI_JUBILIFE", (4, 11), room="quarters")
ok = talk(st, "First challenge")
_btn = next((x for x in getattr(st, "hover_buttons", []) if "First challenge" in str(getattr(x, "text", ""))), None)
if _btn is not None:
    _btn.callback(); settle(80)
b = until({"TrainerIntroState", "TrainerBattleState"})
check(ok and team_of(b) == [(399, 66)], f"in your quarters: Arceus's menu, the first challenge - a Bidoof, Lv. 66 at 3 wins ({team_of(b)})")
flags.pop(RV.RUN, None)
print(f"##### {len(fails)} failures")
