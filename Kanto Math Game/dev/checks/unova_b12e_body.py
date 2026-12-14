# Unova batch 12e (12-13): unova_b12c's third part, split off for time (Checks' ~90 s limit) - BW's own scenes, the
# Dragon Skull, the past's extras, legends and last checks (41e2-47, 32, 33). Its first lines as unova_b12c's.
#   bash dev/checks/run.sh unova_b12e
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
for k in ("beat_unova_champion", "b2_hall_of_fame", "move_offer_unova", "visited_ASPERTIA_CITY", "visited_NUVEMA_TOWN"):
    flags[k] = True
said = []
tmaps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
prog = json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))
SP = prog["STORY_PROGRESSION"]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())

# (12-13: what unova_b12c's first half leaves set - the past, its badges)
for k in ("past_badge_basic", "past_badge_bolt", "past_badge_freeze", "past_badge_insect", "past_badge_jet",
          "past_badge_legend", "past_badge_quake", "past_badge_trio", "past_beat_alder", "past_hall_of_fame",
          "unlocked_unova_badges", "unova_past", "visited_PAST_CASTELIA_CITY", "visited_PAST_CELESTIAL_TOWER_ROOF",
          "visited_PAST_COLD_STORAGE", "visited_PAST_DRIFTVEIL_CITY", "visited_PAST_ICIRRUS_CITY",
          "visited_PAST_MISTRALTON_CITY", "visited_PAST_NACRENE_CITY", "visited_PAST_NIMBASA_CITY",
          "visited_PAST_NUVEMA_TOWN", "visited_PAST_N_CASTLE", "visited_PAST_OPELUCID_CITY", "visited_PAST_POKEMON_LEAGUE",
          "visited_PAST_STRIATON_CITY", "w1_cas_called", "w1_cas_munna", "w1_cas_pier", "w1_cas_trio", "w1_cas_yache",
          "w1_castle_rose", "w1_castle_sages", "w1_cs_patton", "w1_dark_stone", "w1_e4_shauntal", "w1_ghetsis_beaten",
          "w1_gym_chandra", "w1_gym_grant", "w1_gym_isaac", "w1_gym_kendrew", "w1_gym_mikiko", "w1_gym_miriam",
          "w1_gym_thomas", "w1_icirrus_curve_0", "w1_lab_deerling", "w1_n_beaten", "w1_nacrene_book", "w1_ope_drayden_met",
          "w1_throne_talked", "w1_zekrom_awakened"):
    flags[k] = True
flags["starter_unova"] = 495
flags["w1_lab_deerling_seen"] = 'SPRING,SUMMER,AUTUMN,WINTER'
story.current_area_key = "ASPERTIA_CITY"

BATTLE = ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState")

def story_fight(area, at, room_, who, want, flag, why):
    flags.pop(flag, None)
    st = town(area, at, room_, face=(0, -1))
    ok = talk(st, who)
    cur = until(BATTLE, 800)
    t = team_of(cur)
    check(ok and (t == want if want is not None else bool(t) and t[0] == (442, 75)), f"{why} ({t})")
    if type(cur).__name__ in BATTLE:
        win(cur)
    settle(300)
    check(flags.get(flag), f"...and won ({flag})")


print("41e2) BW's own scenes (12-13 gap cards): Cold Storage's Plasma, Chargestone's web and B1F, Twist Mountain's")
for k in [k for k in flags if k.startswith(("w1_cs_", "w1_cc_", "w1_tw_", "w1_tm_alder", "w1_drift_release"))]:
    flags.pop(k, None)
flags["past_badge_quake"] = False
st = walked("PAST_COLD_STORAGE", (3, 16), 2)   # (the container: the route map's third floor, after the store)
got = []
for want in range(4):
    cur = until(BATTLE, 600)
    got.append(team_of(cur)[:1])
    if type(cur).__name__ in BATTLE:
        win(cur)
check([t[0] if t else None for t in got] == [(551, 23), (505, 23), (568, 24), (510, 24)],
      f"the container: Zinzolin's Grunts, your four one after another, White's teams ({got})")
settle(400)
check(flags.get("w1_cs_plasma"), "...then Cheren has his four and Clay's Workers take them away (w1_cs_plasma)")
_in = tmaps["PAST_COLD_STORAGE"]["rooms"]["inner"]["people"]
_in = [c for c in _in for c in (c if isinstance(c, list) else [c]) if isinstance(c, dict)]
check(sum(1 for c in _in if str(c.get("text", "")).startswith("Plasma Grunt") and "not:w1_cs_plasma" in c.get("condition", [])) == 8
      and any(c.get("text") == "Zinzolin" and "w1_cs_plasma" in c.get("condition", []) for c in _in),
      "eight Grunts round Zinzolin till then; afterwards only Zinzolin, for the post-game")
st = town("PAST_DRIFTVEIL_CITY", (6, 14), "gym", face=(0, -1)); settle(300)
check(flags.get("w1_drift_release") and "Ghetsis" in heard(), f"Driftveil's Gym: Ghetsis has Clay let them go ({heard()[:60]})")
flags["past_badge_quake"] = True
st = walked("PAST_CHARGESTONE_CAVE_ENTRANCE", (8, 30)); settle(300)
check(flags.get("w1_cc_web"), "Chargestone's mouth: Clay and Krokorok clear the Galvantula web")
check(any(sc.get("flag") == "w1_cc_klink" for sc in tmaps["PAST_CHARGESTONE_CAVE"].get("scenes", [])),
      "1F: Bianca and Juniper catch up further north - more about Klink")
_b1 = tmaps["PAST_CHARGESTONE_CAVE_B1F"]
_gr = [c for c in _b1["people"] for c in (c if isinstance(c, list) else [c]) if isinstance(c, dict)
       and str(c.get("text", "")).startswith("Plasma Grunt")]
check(len(_gr) == 7 and all(c["event"]["battle"]["name"] == "Team Plasma Grunt" for c in _gr),
      f"B1F: Team Plasma's seven Grunts where White stands them ({len(_gr)})")
_ng = [c for c in _b1["people"] for c in (c if isinstance(c, list) else [c]) if isinstance(c, dict)
       and str(c.get("text", "")).startswith("Nugget brother")]
check(len(_ng) == 2 and all(c["event"]["gift_item"] == {"NUGGET": 1} for c in _ng), "...and the Nugget brothers, a Nugget each")
flags["past_badge_jet"] = True; flags["w1_tm_cheren"] = True
story.inventory.pop("HM_SURF", None)
st = walked("PAST_TWIST_MOUNTAIN_ENTRANCE", (16, 24)); settle(400)
check(flags.get("w1_tm_alder") and story.inventory.get("HM_SURF"), "Twist Mountain's steps: Alder jumps down after Cheren's battle - HM03 Surf")
st = walked("PAST_TWIST_MOUNTAIN", (5, 47)); settle(400)
check(flags.get("w1_tw_clay"), "inside: Clay checking the mines, Cheren heads on in")
st = walked("PAST_TWIST_MOUNTAIN_NORTH", (51, 14))
go(1, 0); settle(400)
check(flags.get("w1_tw_grunts"), "the way out to Icirrus: Cheren and the Grunts - \"that item\" is found, and they're gone")

print("41f) the Dragon Skull: Nacrene's museum and Pinwheel Forest (part 29)")
for k in ("w1_skull_stolen", "w1_pw_g1", "w1_pw_g2", "w1_pw_g3", "w1_pw_skull", "w1_pw_moon"):
    flags.pop(k, None)
flags["past_badge_basic"] = True
st = town("PAST_NACRENE_CITY", (36, 6), "museum"); settle(200)
check(flags.get("w1_skull_stolen"), "the museum: Team Plasma takes the Dragon Skull once you have the Basic Badge")
_pwm = tmaps["PAST_PINWHEEL_FOREST"]
check(any(b.get("until", {}).get("flag_condition") == "w1_pw_skull" for b in _pwm.get("barred", [])),
      "Pinwheel Forest's way out to Skyarrow Bridge barred till the skull is back")
st = town("PAST_PINWHEEL_FOREST", (43, 30), None, face=(0, -1))
check(not talk(st, "Grunt with the skull"), "the Grunt with the skull waits till the other three are beaten")
for flag, who, want in (("w1_pw_g1", "Grunt in the woods", [(551, 16)]), ("w1_pw_g2", "Grunt by the stream", [(509, 16)]),
                        ("w1_pw_g3", "Grunt on the path", [(504, 16)]),
                        ("w1_pw_skull", "Grunt with the skull", [(504, 14), (504, 14), (551, 14)])):
    st = town("PAST_PINWHEEL_FOREST", (43, 30), None, face=(0, -1))
    ok = talk(st, who)
    cur = until(BATTLE, 800)
    t = team_of(cur)
    check(ok and t == want, f"a Pinwheel Grunt ({flag}): {t}")
    if type(cur).__name__ in BATTLE:
        win(cur)
    settle(300)
    check(flags.get(flag), f"...beaten ({flag})")
story.inventory.pop("MOON_STONE", None)
st = town("PAST_PINWHEEL_FOREST", (43, 38), None, face=(0, -1))
talk(st, "Lenora"); settle(200)
check(story.inventory.get("MOON_STONE"), "Gorm turned back by Burgh and Lenora; Lenora's Moon Stone")
st = town("PAST_PINWHEEL_FOREST", (43, 36), None, face=(0, 1))
check(not talk(st, "Lenora"), "...and she leaves: her spot is the one-tile way back south (the Journal's PT_FULL, 11-29)")

print("41g) the past's extras (part 30): Route 17's currents, Rood, the Rare Bone buyer, Village Bridge, Undella's villas")
_r17 = "".join(tmaps["PAST_UNOVA_ROUTE_17"]["art"])
check(sum(_r17.count(c) for c in "[]{}") == 621 and all(_r17.count(c) for c in "[]{}"),
      "Route 17: White's 621 current tiles, all four ways (unova_w1_currents.json)")
flags["past_hall_of_fame"] = True; flags["w1_looker_met"] = True   # (Rood is part of Looker's Sage hunt, part 31)
story.inventory.pop("TM275", None); flags.pop("w1_rood_tm", None)
st = town("PAST_UNOVA_ROUTE_18", (8, 55), None, face=(0, -1))
talk(st, "Rood"); settle(200)
check(story.inventory.get("TM275"), "Route 18: Rood, after Ghetsis's fall, gives TM275 Double Team (BW's TM32)")
story.inventory["RARE_BONE"] = 1
_m0 = story.money
st = town("PAST_UNOVA_ROUTE_18", (7, 4), "house", face=(0, -1))
talk(st, "Shady man"); settle(200)
check(story.inventory.get("RARE_BONE", 0) == 0 and story.money == _m0 + 10000, "the shady man pays $10000 for a Rare Bone")
_vb = tmaps["PAST_VILLAGE_BRIDGE"]["rooms"]
check({"moving", "under"} <= set(_vb), "Village Bridge: the moving-in house 260 and the room under the bridge 262")
for k in range(6):
    flags.pop("w1_riches_%d" % k, None)
st = town("PAST_UNDELLA_TOWN", (8, 13), "riches", face=(0, -1))
check(not talk(st, "Susan"), "the Riches: Susan waits till Draco's beaten")
story_fight("PAST_UNDELLA_TOWN", (8, 13), "riches", "Draco", [(418, 60)], "w1_riches_0", "the Riches' villa: Draco's Buizel")
story_fight("PAST_UNDELLA_TOWN", (8, 13), "riches", "Susan", [(216, 61), (428, 61)], "w1_riches_1", "...then Susan")
flags.pop("w1_cynthia_beaten", None)
story_fight("PAST_UNDELLA_TOWN", (6, 6), "caitlin", "Cynthia", None, "w1_cynthia_beaten", "Caitlin's villa: Cynthia")

print("41h) Looker's Sage hunt (part 31): Looker in your house after the Hall of Fame, six Sages, each a TM")
flags["past_hall_of_fame"] = True
for k in ("w1_looker_met", "w1_sage_gorm", "w1_sage_zinzolin", "w1_sage_bronius", "w1_sage_giallo", "w1_sage_ryoku", "w1_rood_tm"):
    flags.pop(k, None)
story.inventory.pop("SUPER_ROD", None)
st = town("PAST_DREAMYARD", (54, 53), None)
check(not talk(st, "Gorm"), "no Sage before Looker asks you")
st = town("PAST_NUVEMA_TOWN", (6, 7), "hero", face=(0, -1))
talk(st, "Looker"); settle(200)
check(flags.get("w1_looker_met") and story.inventory.get("SUPER_ROD"), "Looker (in Mom's clothes) asks you to find the Sages; a Super Rod")
for area, at, rm, who, tm, flag in (("PAST_DREAMYARD", (54, 53), None, "Gorm", "TM088", "w1_sage_gorm"),
                                    ("PAST_COLD_STORAGE", (4, 9), "inner", "Zinzolin", "TM289", "w1_sage_zinzolin"),
                                    ("PAST_CHARGESTONE_CAVE_B2F", (15, 49), None, "Bronius", "TM282", "w1_sage_bronius"),
                                    ("PAST_UNOVA_ROUTE_14", (34, 31), None, "Giallo", "TM064", "w1_sage_giallo"),
                                    ("PAST_RELIC_CASTLE", (6, 3), "r181", "Ryoku", "TM129", "w1_sage_ryoku"),
                                    ("PAST_UNOVA_ROUTE_18", (8, 55), None, "Rood", "TM275", "w1_rood_tm")):
    story.inventory.pop(tm, None)
    st = town(area, at, rm, face=(0, -1))
    ok = talk(st, who); settle(200)
    check(ok and flags.get(flag) and story.inventory.get(tm), f"{who}: found, a {tm}, and off with Looker")
    st = town(area, at, rm, face=(0, -1))
    check(not talk(st, who), f"...{who} gone")
st = town("PAST_NUVEMA_TOWN", (6, 7), "hero", face=(0, -1))
_lk = [c for c in st.people.values() for c in (c.get("any", [c]) if isinstance(c, dict) else c) if isinstance(c, dict)
       and str(c.get("text", "")).rstrip() == "Looker" and st._shown(c)]
check(_lk and "N" in " ".join(_lk[0]["event"]["lines"]), "all six found: Looker has news of N and a dragon")
flags.pop("w1_sages_news", None)
st = town("PAST_NUVEMA_TOWN", (6, 7), "hero", face=(0, -1))
talk(st, "Looker"); settle(300)
check(flags.get("w1_sages_news"), "...and that talk sets w1_sages_news (the Journal's last step)")
st = town("PAST_NUVEMA_TOWN", (6, 7), "hero", face=(0, -1))
check(not talk(st, "Looker"), "...then Looker's off to look into it")

print("42) the Dark Stone and Relic Castle's depths (part 32): Dragonspiral's top, Relic Castle B5F, the museum, Tubeline")
for k in ("w1_dt_reshiram", "w1_rc_ghetsis", "w1_dark_stone", "w1_tl_ghetsis"):
    flags.pop(k, None)
story.inventory.pop("DARK_STONE", None)
_rc = tmaps["PAST_RELIC_CASTLE"]["rooms"]
check({"r%d" % z for z in range(162, 191)} <= set(_rc), "Relic Castle: White's 162-190, B2F to the deepest room and the far way out")
check(any(b.get("until", {}).get("flag_condition") == "w1_dt_reshiram" for b in _rc["b1f"].get("barred", [])),
      "B1F's stairs down: sand till N has left Dragonspiral")
import collections as _co
_b1 = _rc["b1f"]["art"]
_st = [(x, y) for y in range(len(_b1)) for x in range(len(_b1[0])) if _b1[y][x] == "v"]
_sn, _q = set(_st), _co.deque(_st)
while _q:
    _x, _y = _q.popleft()
    for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        _n = (_x + _dx, _y + _dy)
        if 0 <= _n[1] < len(_b1) and 0 <= _n[0] < len(_b1[0]) and _n not in _sn and _b1[_n[1]][_n[0]] in '.N"+':
            _sn.add(_n); _q.append(_n)
check(any(_b1[y][x] == "+" for x, y in _sn), "B1F: from the way you come in, on foot to the stairs down (the Journal's PT_FULL, 11-29)")


def _doors_joined(m):
    """[(door, the ways out it can't reach on foot)] - ledges one way (down), as the dungeon walks them."""
    a, ex = m["art"], m["exits"]
    H, W = len(a), len(a[0])
    doors = [(x, y) for y in range(H) for x in range(W) if a[y][x] in ex]
    out = []
    for d in doors:
        seen, q = {d}, _co.deque([d])
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and (a[n[1]][n[0]] in '.N"b()' or a[n[1]][n[0]] in ex
                                                                          or (a[n[1]][n[0]] == "_" and dy == 1)):
                    seen.add(n); q.append(n)
        miss = {ex[a[y][x]] for x, y in doors} - {ex[a[y][x]] for x, y in doors if (x, y) in seen}
        if miss:
            out.append((d, sorted(miss)))
    return out


_stuck = {k: v for k, v in ((k, _doors_joined(_rc[k])) for k in ["r%d" % z for z in range(162, 191)]) if v}
check(not _stuck, f"every depth room: each door reaches its others on foot ({list(_stuck.items())[:2]})")
_seen, _todo = {"b1f"}, ["b1f"]   # (walked by the rooms' own stairs, as the dungeon builds its floors - the Journal's PT_FULL, 11-29)
while _todo:
    for _v in _rc[_todo.pop()]["exits"].values():
        if isinstance(_v, str) and _v.startswith("ROOM:") and _v[5:] not in _seen and _v[5:] in _rc:
            _seen.add(_v[5:]); _todo.append(_v[5:])
check({"r165", "r181", "r182", "r190"} <= _seen, f"down B1F's stairs, room by room: B5F, Ryoku's chamber, the deepest room ({len(_seen)} rooms)")
st = town("PAST_DRAGONSPIRAL_TOWER", (16, 14), "top"); settle(300)
check(flags.get("w1_dt_reshiram"), "Dragonspiral's top: N wakes Reshiram and flies off; Alder sends you to Relic Castle")
st = town("PAST_RELIC_CASTLE", (14, 16), "r165"); settle(300)
check(flags.get("w1_rc_ghetsis"), "Relic Castle B5F: Ghetsis taunts Alder - the Dark Stone isn't here")
st = town("PAST_NACRENE_CITY", (15, 12), "museum", face=(0, -1))
talk(st, "Lenora"); settle(300)
check(flags.get("w1_dark_stone") and story.inventory.get("DARK_STONE"), "the Nacrene Museum: Lenora and Alder give you the Dark Stone")
st = town("PAST_TUBELINE_BRIDGE", (10, 30), None); settle(300)
check(flags.get("w1_tl_ghetsis"), "Tubeline Bridge: the Shadow Triad bring you to Ghetsis")
_v = [c for c in _rc["r182"]["people"] for c in (c if isinstance(c, list) else [c]) if isinstance(c, dict) and c.get("action") == "BOSS"]
check(_v and _v[0]["boss"]["id"] == 637 and _v[0]["boss"]["level"] == 70 and _v[0]["boss"].get("is_shiny"),
      "the deepest room: Volcarona, Lv 70, shiny (Jordan 11-29: every legend two years ago is there too, shiny)")
_z = [c for o in tmaps["PAST_N_CASTLE"]["rooms"]["throne"]["people"] for c in (o if isinstance(o, list) else [o])
      if isinstance(c, dict) and c.get("action") == "BOSS"]
check(_z and _z[0]["boss"].get("is_shiny") and "w1_dark_stone" in _z[0]["condition"], "N's Castle: Zekrom shiny, from your Dark Stone")

print("43) the past's legends, shiny (part 33; Jordan 11-29: two of each): Kyurem, Virizion, Thundurus roaming, Landorus")


def _boss(m):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and c.get("action") == "BOSS"]


_ky = _boss(tmaps["PAST_GIANT_CHASM_FOREST"]["rooms"]["kyurem"])
check(_ky and _ky[0]["boss"]["id"] == 646 and _ky[0]["boss"]["level"] == 75 and _ky[0]["boss"].get("is_shiny"),
      "Giant Chasm's inner cave: Kyurem, Lv 75, shiny")
_vz = _boss(tmaps["PAST_PINWHEEL_FOREST"]["rooms"]["field"])
check(_vz and _vz[0]["boss"]["id"] == 640 and _vz[0]["boss"].get("is_shiny") and "past_hall_of_fame" in _vz[0]["condition"],
      "the Rumination Field: Virizion, Lv 42, shiny, after the Hall of Fame")
_th = {k: _boss(tmaps[k]) for k in ("PAST_UNOVA_ROUTE_6", "PAST_UNOVA_ROUTE_7", "PAST_UNOVA_ROUTE_12", "PAST_UNOVA_ROUTE_14",
                                    "PAST_UNOVA_ROUTE_16")}
check(all(v and v[0]["boss"]["id"] == 642 and v[0]["boss"].get("is_shiny") for v in _th.values())
      and sorted(next(c for c in v[0]["condition"] if c.startswith("daily_pick:")) for v in _th.values())
      == ["daily_pick:thundurus:5:1:%d" % i for i in range(5)], "Thundurus roams: one of five routes a day, shiny")
flags["past_badge_legend"] = True; flags.pop("w1_thundurus_free", None)
st = town("PAST_UNOVA_ROUTE_7", (23, 33), None); settle(300)
check(flags.get("w1_thundurus_free"), "Route 7's storm after the Legend Badge sets Thundurus loose")
_alt = [c for k in _th for o in tmaps[k]["people"] for c in (o if isinstance(o, list) else [o])
        if isinstance(c, dict) and c.get("action") == "BOSS" and c["boss"]["id"] == 641]
check(len(_alt) == 5 and all("unova_version:WHITE_2" in c["condition"] for c in _alt)
      and all("not:unova_version:WHITE_2" in v[0]["condition"] for v in _th.values()),
      "Tornadus roams in Thundurus's place for a White 2 player (Pokemon Black's past)")
_ld = _boss(tmaps["PAST_ABUNDANT_SHRINE"])
check(_ld and _ld[0]["boss"]["id"] == 645 and "party_has:642" in _ld[0]["condition"] and _ld[0]["boss"].get("is_shiny"),
      "the Abundant Shrine: Landorus, Lv 70, shiny, when Thundurus is with you")

print("44) Cobalion and Terrakion (part 34): Mistralton Cave's Guidance Chamber, Victory Road's Trial Chamber")
_r6 = tmaps["PAST_UNOVA_ROUTE_6"]["rooms"]
check({"mc1", "mc2", "guidance"} <= set(_r6) and _r6["mc1"]["exits"].get("^") == "ROOM:mc2"
      and "ROOM:guidance" in _r6["mc2"]["exits"].values(), "Route 6 -> Mistralton Cave 1F -> 2F -> the Guidance Chamber")
_co = _boss(_r6["guidance"])
check(_co and _co[0]["boss"]["id"] == 638 and _co[0]["boss"]["level"] == 42 and _co[0]["boss"].get("is_shiny"),
      "the Guidance Chamber: Cobalion, Lv 42, shiny, after the Hall of Fame")
_vr = tmaps["PAST_VICTORY_ROAD"]["rooms"]
check("ROOM:cave229" in _vr["cave226"]["exits"].values() and "cave229" in _vr, "Victory Road's cave 226 -> the Trial Chamber")
_te = _boss(_vr["cave229"])
check(_te and _te[0]["boss"]["id"] == 639 and _te[0]["boss"]["level"] == 42 and _te[0]["boss"].get("is_shiny"),
      "the Trial Chamber: Terrakion, Lv 42, shiny, after the Hall of Fame")

print("45) Liberty Garden two years ago (part 35): the boat after the Hall of Fame, Team Plasma, Victini shiny")
_cp = tmaps["PAST_CASTELIA_CITY"]["rooms"]["liberty_pier"]
_sl = [c for o in _cp["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)
       and (c.get("event") or {}).get("travel") == "PAST_LIBERTY_GARDEN"]
check(_sl and "past_badge_insect" in _sl[0]["condition"], "Castelia's Liberty Pier: the boat to Liberty Garden once Burgh's badge is won (BW's Liberty Pass is early, 12-01)")
_lg = tmaps["PAST_LIBERTY_GARDEN"]
check({"tower", "below"} <= set(_lg["rooms"]) and SP["PAST_LIBERTY_GARDEN"].get("era") == "past",
      "Liberty Garden: the island, the lighthouse, the room below - an area of the past")
for k in ("w1_lg_553", "w1_lg_554", "w1_lg_555", "w1_lg_556", "w1_lg_cleared"):
    flags.pop(k, None)
for who, tid, rm in (("Grunt by the lighthouse", 553, None), ("Grunt on the east path", 554, None), ("Grunt by the stairs", 555, None),
                     ("Grunt in the lighthouse", 556, "tower")):
    st = town("PAST_LIBERTY_GARDEN", (8, 12), rm) if rm is None else town("PAST_LIBERTY_GARDEN", (4, 22), rm, face=(0, -1))
    ok = talk(st, who)
    cur = until(BATTLE, 800)
    if type(cur).__name__ in BATTLE:
        win(cur)
    settle(300)
    check(ok and flags.get("w1_lg_%d" % tid), f"{who}: beaten")
st = town("PAST_LIBERTY_GARDEN", (8, 12), None); settle(300)
check(flags.get("w1_lg_cleared"), "all four beaten: the police round up Team Plasma")
_vi = _boss(_lg["rooms"]["below"])
check(_vi and _vi[0]["boss"]["id"] == 494 and _vi[0]["boss"]["level"] == 15 and _vi[0]["boss"].get("is_shiny"),
      "below the lighthouse: Victini, Lv 15, shiny")

print("46) the past's last extras (part 37): the pocketed balls reached, the Riches' father buys Relic Gold")


def _balls(m):
    return {(c.get("event") or {}).get("flag") or c.get("flag") for o in m["people"] for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict)}


_pk = {"PAST_GIANT_CHASM_CAVE": {"w1_gc_star_piece", "w1_gc_star_piece_2", "w1_gc_comet_shard"},
       "PAST_UNOVA_ROUTE_13": {"w1_r13_tm120"}, "PAST_UNOVA_ROUTE_18": {"w1_r18_max_elixir"}}
check(all(v <= _balls(tmaps[k]) for k, v in _pk.items()),
      f"Giant Chasm's three balls, Route 13's TM120, Route 18's Max Elixir - placed, and the map build reaches each "
      f"({ {k: sorted(v - _balls(tmaps[k])) for k, v in _pk.items()} })")
flags["past_hall_of_fame"] = True
story.inventory["RELIC_GOLD"] = 1
_m0 = story.money
st = town("PAST_UNDELLA_TOWN", (6, 4), "riches", face=(0, -1))
talk(st, "Riches' father"); settle(200)
check(story.inventory.get("RELIC_GOLD", 0) == 0 and story.money == _m0 + 20000, "the Riches' father buys Relic Gold")

print("47) the desert's own way into Relic Castle's far end (part 38)")
from src.states.overworld.dungeon import with_rooms as _wr
_ds = tmaps["PAST_DESERT_RESORT"].get("sign_events", {}).get("27,31") or {}
_rf = _wr(json.loads(json.dumps(tmaps["PAST_RELIC_CASTLE"])))
_fl = _ds.get("event", {}).get("land_floor") or [None, 0, 0]
check(_ds.get("event", {}).get("travel") == "PAST_RELIC_CASTLE" and _fl[0] == _rf["room_floors"].get("r190")
      and _rf["floors"][_fl[0]]["art"][_fl[2]][_fl[1]] in '."', f"the desert's door (27, 31): into the far room 190, floor {_fl[0]}")

flags["starter_unova"] = 501
_c = [c for c in tmaps["PAST_NUVEMA_TOWN"]["rooms"]["hero_2f"]["people"] for c in (c if isinstance(c, list) else [c])
      if isinstance(c, dict) and c.get("text") == "Cheren" and "world:unova_story:starter:501" in (c.get("condition") or [])]
check(_c and _c[0]["event"]["battle"]["team"] == [495], "with Oshawott, Cheren takes Snivy (his pick by your partner)")
flags["starter_unova"] = 495

print("32) every past town lets you out its ways out (walk_town._leave wants a travel option: the Journal's PT_FULL, 11-26)")
shut = []
for k, a_ in SP.items():
    if not k.startswith("PAST_") or a_.get("area_type") != "town" or k not in tmaps:
        continue
    m = tmaps[k]
    ways = {v for v in m.get("exits", {}).values() if isinstance(v, str) and v in SP}
    ways |= {v for r in (m.get("rooms") or {}).values() for v in (r.get("exits") or {}).values()
             if isinstance(v, str) and not v.startswith(("OUT:", "ROOM:")) and v in SP}
    have = {o.get("target_area") for o in a_.get("travel_options") or []}
    shut += [(k, w) for w in sorted(ways - have)]
check(not shut, f"every past town's ways out have their travel options (dev: kanto_handoff/unova_check/past_travel.py) ({shut[:4]})")

print("33) Celestial Tower's roof: the bell read from below, the stairs up onto the roof (the Journal's PT_FULL, 11-26)")
for k in ("CELESTIAL_TOWER_ROOF", "PAST_CELESTIAL_TOWER_ROOF"):
    rf = tmaps[k]["art"]
    check(rf[10][16] == "!" and rf[11][16] != "c" and all(rf[y][x] == "c" for y in range(9, 14) for x in range(20, 24)),
          f"{k}: the bell a sign at (16, 10), read from (16, 11); the dead-end pocket north of the stairs walled")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
