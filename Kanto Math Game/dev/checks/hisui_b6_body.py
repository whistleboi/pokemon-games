# Hisui batch 6 (12-02, hisui-2): the red sky to the credits - missions 13-18 on the maps hisui-2 built (the Ancient
# Retreat and Cogita's home, the lake caverns, the Stone Portal and the summit path, the temple stairway and the Temple
# of Sinnoh under the red sky). The red sky, Kamado's banishment, Cyllene's escort, Lian and Mai, Volo's hideaway, Cogita,
# Adaman or Irida, the three lake trials (alphas, Mesprit / Azelf / Uxie's riddle), the Red Chain, back in the Galaxy
# Team, Beni, Kamado, Dialga or Palkia, the Origin Ore (Charm), the Origin Ball, the Origin Forme, the festival.
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_b6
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
_sp = g.loader.area_data["STORY_PROGRESSION"]
flags = story.story_flags
LATE = ["ANCIENT_RETREAT", "HISUI_VERITY_CAVERN", "HISUI_VALOR_CAVERN", "HISUI_ACUITY_CAVERN", "STONE_PORTAL",
        "TEMPLE_OF_SINNOH", "TEMPLE_STAIRWAY", "TEMPLE_STAIRWAY_TOP", "TEMPLE_OF_SINNOH_SKY"]


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


def ev_of(m, text, flag):
    return next((c["event"] for c in opts(m, text) if (c.get("event") or {}).get("flag") == flag), {})


def battle_of(m, text):
    b = [c for c in opts(m, text) if (c.get("event") or {}).get("battle")]
    return b[0]["event"]["battle"] if b else {}


print("1) the late maps: walked, joined where the game walks, reached by the story where it lifts you")
for key in LATE:
    m, a = _tm.get(key) or {}, _sp.get(key) or {}
    check(bool(m.get("art")) and a.get("region") == "HISUI", f"{key}: {a.get('route_name')}, {len(m.get('exits', {}))} ways out")
for cv, lake in (("HISUI_VERITY_CAVERN", "HISUI_LAKE_VERITY"), ("HISUI_VALOR_CAVERN", "HISUI_LAKE_VALOR"),
                 ("HISUI_ACUITY_CAVERN", "HISUI_LAKE_ACUITY")):
    check(lake in _tm[cv]["exits"].values() and cv in _tm[lake]["exits"].values(), f"{cv} opens off {lake}, both ways")
check({"CELESTICA_RUINS", "TEMPLE_OF_SINNOH"} <= set(_tm["STONE_PORTAL"]["exits"].values())
      and "STONE_PORTAL" in _tm["CELESTICA_RUINS"]["exits"].values(), "the Stone Portal: Celestica Ruins <-> the summit path")
check("home" in _tm["ANCIENT_RETREAT"].get("rooms", {}) and _tm["ANCIENT_RETREAT"].get("landings"),
      "the Ancient Retreat: Cogita's home a room off it, reached by Volo's lift")
check("TEMPLE_STAIRWAY_TOP" in _tm["TEMPLE_STAIRWAY"]["exits"].values() and _tm["TEMPLE_OF_SINNOH_SKY"].get("landings"),
      "the stairway's two halves joined; the sky temple reached from the stairway's top")

print("2) mission 13: the red sky, the banishment, the Ancient Retreat")
for _f in ("hi_met_laventon", "hi_to_village", "hi_kamado_met", "hi_rested", "received_starter_hisui", "hi_joined",
           "received_pokedex_hisui", "hi_ride_wyrdeer", "hi_ride_ursaluna", "hi_ride_basculegion", "hi_ride_sneasler",
           "hi_ride_braviary", "hi_kleavor_calmed", "hi_lilligant_calmed", "hi_arcanine_calmed", "hi_electrode_calmed",
           "hi_avalugg_calmed", "hi_m11", "hi_m12", "hi_m13", "hi_rank6", "hi_cyllene_set", "hi_buizel_shown",
           "hi_trial_caught", "hi_zisu_lesson", "hi_senior_battled", "hi_m6", "hi_m8", "hi_m9", "hi_m10", "hi_adaman4_battled",
           "hi_cyllene_ingo", "hi_rank1", "hi_rank2", "hi_rank3", "hi_rank4", "hi_rank5"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 7)]
t = town("HISUI_JUBILIFE", (45, 28))
check(talk(t, "Professor Laventon") and flags.get("hi_red_sky"), f"Laventon: the red sky ({said[:1]})")
t = town("HISUI_JUBILIFE", (10, 17), room="hall_3f")
check(talk(t, "Commander Kamado") and flags.get("hi_banished"), "Kamado: you came from the rift - banished")
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
talk(t, "Cyllene")
st = until(("DungeonState",), 300)
check(flags.get("hi_escorted") and getattr(st, "area_key", None) == "ASPIRATION_HILL",
      f"Cyllene sees you out to the Fieldlands Camp ({getattr(st, 'area_key', None)})")
check(bool(ev_of(_tm["GRANDTREE_ARENA"], "Warden Lian", "hi_lian6")) and bool(ev_of(_tm["OBSIDIAN_FALLS"], "Warden Mai", "hi_mai6"))
      and (ev_of(_tm["OBSIDIAN_FALLS"], "Volo", "hi_retreat").get("travel") == "ANCIENT_RETREAT"),
      "Lian at Grandtree Arena, Mai at the Worn Bridge, Volo's lift to the Ancient Retreat")
ar = _tm["ANCIENT_RETREAT"]
check(bool(ev_of(ar, "Cogita", "hi_cogita_duty")) and bool(ev_of(ar, "Adaman", "hi_ally_adaman"))
      and bool(ev_of(ar, "Irida", "hi_ally_irida")), "Cogita's duty; Adaman or Irida")
lifts = [c["event"].get("travel") for c in opts(ar, "To Lake Verity") + opts(ar, "To Lake Valor") + opts(ar, "To Lake Acuity")]
check(lifts == ["HISUI_LAKE_VERITY", "HISUI_LAKE_VALOR", "HISUI_LAKE_ACUITY"], f"Volo's lifts to the three lakes ({lifts})")

print("3) missions 14-16: the lake trials")
for cv, sid, flag, item in (("HISUI_VERITY_CAVERN", 2052, "hi_mesprit_plume", "MESPRIT_PLUME"),
                            ("HISUI_VALOR_CAVERN", 904, "hi_azelf_fang", "AZELF_FANG"),
                            ("HISUI_ACUITY_CAVERN", 2049, "hi_uxie_claw", "UXIE_CLAW")):
    b = _sp[cv]["area_boss"]
    gifts = [c["event"].get("gift_item") for o in _tm[cv]["people"] for c in (o if isinstance(o, list) else [o])
             if (c.get("event") or {}).get("flag") == flag]
    check(b["id"] == sid and b["level"] == 58 and not b.get("no_catch") and _tm[cv].get("boss_spot") and gifts == [{item: 1}],
          f"{cv}: {b['name']} Lv. 58 (catchable), then the guardian's gift {item}")
uxie = [c["text"] for o in _tm["HISUI_ACUITY_CAVERN"]["people"] for c in (o if isinstance(o, list) else [o])
        if c.get("_look") == "mon:480"]
check(sorted(uxie) == ["50131", "60131", "60213"], f"Uxie's riddle: three answers to pick from ({uxie})")
flags.update({"hi_lian6": True, "hi_mai6": True, "hi_retreat": True, "hi_cogita_duty": True, "hi_ally_adaman": True})
story.game.data.data.setdefault("bag", {})
cv = _tm["HISUI_VERITY_CAVERN"]
bx, by = cv["boss_spot"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if cv["art"][by + dy][bx + dx] in set('.",s'))
walked("HISUI_VERITY_CAVERN", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState",), 300)
check(type(cur).__name__ == "WildBattleState", f"walking up to the alpha Goodra: a battle ({type(cur).__name__})")

print("4) the Red Chain, back in the Galaxy Team, missions 17-18")
flags.update({"hi_goodra_beaten": True, "hi_mesprit_plume": True, "hi_overqwil_beaten": True, "hi_azelf_fang": True,
              "hi_zoroark_beaten": True, "hi_uxie_claw": True})
ds = _tm["DIAMOND_SETTLEMENT"]
check(ev_of(ds, "Cogita", "hi_red_chain").get("gift_item") == {"RED_CHAIN": 1}, "the Red Chain at the Shrouded Ruins")
flags["hi_red_chain"] = True
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
check(talk(t, "Cyllene") and flags.get("hi_reinstated"), "Cyllene: back in the Galaxy Team - to the summit")
be, ka = battle_of(_tm["STONE_PORTAL"], "Beni"), battle_of(_tm["TEMPLE_OF_SINNOH"], "Commander Kamado")
check(be.get("team") == [429, 903, 282, 475] and be.get("levels") == [59, 59, 60, 60],
      "Beni in the Stone Portal: Mismagius 59, Sneasler 59, Gardevoir 60, Gallade 60")
check(ka.get("team") == [2050, 76, 36, 143] and ka.get("levels") == [61, 61, 61, 62],
      "Kamado at the temple steps: Hisuian Braviary 61, Golem 61, Clefable 61, Snorlax 62")
sky = _tm["TEMPLE_OF_SINNOH_SKY"]
leg = {(c["event"]["legend"]["id"], c["event"]["legend"]["victory_flag"], tuple(c["condition"]))
       for o in sky["people"] for c in (o if isinstance(o, list) else [o]) if (c.get("event") or {}).get("legend")}
check({(483, "hi_legend1"), (484, "hi_legend1"), (484, "hi_origin_calmed"), (483, "hi_origin_calmed")}
      == {(i, f) for i, f, _c in leg} and all(("hi_ally_adaman" in c) != ("hi_ally_irida" in c) for _i, _f, c in leg),
      "the altar: Dialga or Palkia first (by your ally), then the other's Origin Forme")
ch = battle_of(_tm["CELESTICA_TRAIL"], "Charm")
check(ch.get("team") == [112, 94] and ch.get("levels") == [61, 62]
      and ev_of(_tm["CELESTICA_TRAIL"], "Warden Lian", "hi_origin_ore").get("gift_item") == {"ORIGIN_ORE": 1},
      "Primeval Grotto: Charm (Rhydon 61, Gengar 62), then Lian's Origin Ore")
flags.update({"hi_volo_summit": True, "hi_beni_battled": True, "hi_kamado_battled": True, "hi_ultra_balls": True,
              "hi_legend1": True, "hi_m18": True, "hi_ore_task": True, "hi_charm6_battled": True, "hi_origin_ore": True})
t = town("HISUI_JUBILIFE", (35, 10), room="hall_1f")
check(talk(t, "Cyllene") and flags.get("hi_origin_ball") and story.inventory.get("ORIGIN_BALL"),
      "the Origin Ball crafted in the Galaxy Hall")
check(bool(ev_of(sky, "Commander Kamado", "hi_credits")), "after the Origin Forme: the festival (hi_credits)")

print("4) the end (Hisui session): the Origin Noble battle, the credits, the portal, the banishment")
_org = [c for c in opts(sky, "The rift") if ((c.get("event") or {}).get("legend") or {}).get("victory_flag") == "hi_origin_calmed"]
check(len(_org) == 2 and all(c["event"]["legend"].get("noble", {}).get("balm") in ("TIME_BALM", "SPACE_BALM") for c in _org)
      and all(c["event"].get("world") == "hisui_story" for c in _org), "the Origin Forme: a Noble battle with Time / Space Balms")
from src.world import hisui_story as _hs6


class _S6:
    pass


_s6 = _S6(); _s6.game = g; _s6.area_key = "TEMPLE_OF_SINNOH_SKY"
story.inventory["SPACE_BALM"] = 5
_hs6.event(_s6, dict(_org[0]["event"]), [], lambda l: None)
cur = until(("WildBattleState",), 200)
check(type(cur).__name__ == "WildBattleState" and bool(getattr(cur, "noble", None)) and getattr(cur, "no_catch", False),
      f"walking into it: a Noble battle, balms not balls ({type(cur).__name__})")
_cred = [c for c in opts(sky, "Commander Kamado") if (c.get("event") or {}).get("flag") == "hi_credits"]
check(len(_cred) == 2 and {c["event"]["gift_pokemon"] for c in _cred} == {483, 484}, "the Origin Ball: Dialga or Palkia is yours")
_hof = [c for c in opts(sky, "Commander Kamado") if (c.get("event") or {}).get("scene") == "hall_of_fame"]
check(bool(_hof) and _hof[0]["event"]["flag"] == "beat_hisui_champion" and _hof[0]["event"]["call"] is False
      and _hof[0]["event"]["travel"] == "PRELUDE_BEACH", "the festival: Hisui's Hall of Fame, then Prelude Beach")
_port = [c for c in opts(_tm["PRELUDE_BEACH"], "Professor Laventon") if (c.get("event") or {}).get("world") == "region_portal"]
check(bool(_port) and "beat_hisui_champion" in _port[0]["condition"], "Prelude Beach: the rift, every region not yet played")
_asp = _tm["ASPIRATION_HILL"]
_bar = [b for b in _asp.get("barred", []) if "not:world:hisui_story:banished" in b["until"]["condition"]]
check(bool(_bar), "banished: Aspiration Hill's road into Jubilife barred")
_home = [c for k in ("GOLDEN_LOWLANDS", "WHITEOUT_VALLEY") for c in opts(_tm[k], "Back to Jubilife")]
check(_home and all("not:world:hisui_story:banished" in c["condition"] for c in _home), "banished: no camp takes you home")
_tr = [t for t in _sp["ASPIRATION_HILL"]["travel_options"] if t["target_area"] == "HISUI_JUBILIFE"]
check(_tr and "not:world:hisui_story:banished" in _tr[0]["condition"], "banished: the route menu's way home shut too")
flags.update({"hi_banished": True}); flags.pop("hi_reinstated", None)
_bt = tuple(_bar[0]["tiles"][0])
st = walked("ASPIRATION_HILL", (58, 61))
check(not st.run.floor.walkable(*_bt), "banished: the edge into the village won't let you through")
flags["hi_reinstated"] = True
st = walked("ASPIRATION_HILL", (58, 61))
check(_bt in st.run.floor.exits or st.run.floor.walkable(*_bt), "taken back: the road home open again")
print(f"##### {len(fails)} failures")
