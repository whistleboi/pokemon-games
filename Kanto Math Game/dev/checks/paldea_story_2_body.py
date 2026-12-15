# Paldea's walked story, part 2 (12-07): batch 1 - Area One North (Nemona's second battle, her Pawmi Terastallized),
# Mesagoza (her welcome inside the south gate), the Academy's great stairs (Penny and two Team Star Grunts, Nemona's
# Tera Orb), inside the Academy (Clavell in the Entrance Hall, Jacq's Homeroom, Geeta and Nemona in the Staff Room,
# Arven in the Cafeteria, Cassiopeia's call, the Director's call to the Professor, your dorm room and three days' rest),
# the Treasure Hunt before the doors and Nemona and Arven at the top of the stairs. From part 1's save (Violet, Quaxly).
# Maps: dev/builders/town_maps/paldea.py (Batch 1); events src/world/story_events.py (paldea_*).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_2
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(1)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)


def where():
    t = g.current_state
    return (type(t).__name__, getattr(t, "area_key", None) or story.current_area_key, getattr(t, "room", None),
            getattr(getattr(t, "run", None), "player", None) or getattr(t, "player", None))


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    return cur


print("9) the maps: Area One North, Mesagoza in three, the Academy and its rooms")
for key in ("PALDEA_AREA_ONE_NORTH", "PALDEA_MESAGOZA", "PALDEA_MESAGOZA_WEST", "PALDEA_MESAGOZA_EAST", "PALDEA_ACADEMY"):
    m = _tm.get(key) or {}
    check(bool(m.get("art")) and m["roofs"]["_picture"]["f"].startswith("sv_ground/"), f"{key} {len(m['art'][0])}x{len(m['art'])}")
check(sorted(r for r in _tm["PALDEA_ACADEMY"]["rooms"] if not r.startswith("shop_")) == sorted(["entrance", "homeroom", "director", "dorm", "cafeteria", "store", "schoolyard",
                                                                                                   "infirmary", "art", "home_ec", "lab"]),   # (G7 12-15: the teachers' rooms)
      f"the Academy's eleven rooms, and street shops {sorted(_tm['PALDEA_ACADEMY']['rooms'])}")

print("10) Area One North: Nemona's second battle, Pawmi Terastallized")
t = walked("PALDEA_AREA_ONE_NORTH", (71, 26)); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(909, 8), (921, 9)], f"Nemona: Fuecoco Lv8, Pawmi Lv9 ({team_of(cur)}) {said[:2]}")
_b = getattr(cur, "next_state", None) or cur
_paw = [p for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == 921]
check(_paw and getattr(_paw[0], "_story_tera", False) and _paw[0].tera_type == "ELECTRIC", "her Pawmi Terastallizes: Electric")
if hasattr(_b, "foe_tera_on_entry") and _paw:
    check("terastallized" in " ".join(_b.foe_tera_on_entry(_paw[0])), "Pawmi terastallized as it came out")
    from src.states.battle_gimmicks import end_battle as _eb
    _eb(_paw[0])
r0 = story.inventory.get("REVIVE", 0)
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("pd_nemona_2") and story.inventory.get("REVIVE", 0) >= r0 + 3, f"beat Nemona: 3 Revives ({story.inventory.get('REVIVE', 0)})")
check(not story.inventory.get("TERA_ORB"), "no Tera Orb yet")
shot("p7_area_one_north")

print("11) Mesagoza: Nemona's welcome")
t = town("PALDEA_MESAGOZA", (29, 129)); settle(600)
check(flags.get("pd_mesagoza_welcome") or flags.get("pd_mz_welcome"), f"welcome to Mesagoza {said[:2]} {where()}")
shot("p8_mesagoza")

print("12) the great stairs: Penny, Team Star, the Tera Orb")
t = town("PALDEA_ACADEMY", (47, 107)); settle(400)
battle([(944, 8)])
check(flags.get("pd_star_1"), "beat the first Grunt (Shroodle)")
t = town("PALDEA_ACADEMY", (47, 107)); settle(600)
check(flags.get("pd_tera_orb") and story.inventory.get("TERA_ORB"), f"Nemona's Tera Orb {said[-3:]}")
if not flags.get("pd_star_2"):
    cur = until(BATTLES, 300)
    if type(cur).__name__ not in BATTLES:
        t = town("PALDEA_ACADEMY", (47, 106)); settle(300)
battle([(734, 9)])
check(flags.get("pd_star_2"), "beat the second Grunt (Yungoos)")
t = town("PALDEA_ACADEMY", (47, 107)); settle(900)
check(flags.get("pd_star_done"), f"the Grunts run, Penny thanks you {said[-3:]}")
shot("p9_team_star")

print("13) inside: Clavell, Homeroom, the Staff Room, the Cafeteria")
t = town("PALDEA_ACADEMY", (46, 56), room="entrance"); settle(900)
check(flags.get("pd_hall"), f"Clavell in the Entrance Hall {said[:3]}")
settle(300)
check(flags.get("pd_homeroom") or where()[2] == "homeroom", f"to Homeroom {where()}")
if not flags.get("pd_homeroom"):
    t = town("PALDEA_ACADEMY", (9, 14), room="homeroom"); settle(900)
check(flags.get("pd_homeroom"), f"Jacq's Homeroom {said[:3]}")
shot("p10_homeroom")
t = town("PALDEA_ACADEMY", (7, 18), room="director"); settle(300)
t = town("PALDEA_ACADEMY", (7, 16), room="director"); settle(900)
if not flags.get("pd_geeta"):
    talk(g.current_state, "Nemona"); settle(200)
check(flags.get("pd_geeta"), f"Geeta and Nemona: Victory Road {said[-3:]}")
t = town("PALDEA_ACADEMY", (8, 8), room="cafeteria"); settle(200)
check(talk(t, "Arven") and flags.get("pd_arven_cafe") and story.inventory.get("STARDUST"), f"Arven: Herba Mystica, Stardust {said[:2]}")
t = town("PALDEA_ACADEMY", (14, 14), room="cafeteria"); settle(600)
check(flags.get("pd_cassiopeia_1"), f"Cassiopeia's call {said[:2]}")
t = town("PALDEA_ACADEMY", (46, 56), room="entrance"); settle(300)
check(flags.get("pd_pa") and "Director" in heard(), f"the call to the Director's Office {said[:1]}")

print("14) the Director's Office, your dorm room, three days")
t = town("PALDEA_ACADEMY", (7, 19), room="director"); settle(1200)
check(flags.get("pd_professor") and "Turo" in heard(), f"Clavell's call: Violet's Professor Turo {said[:3]}")
settle(300)
if where()[2] != "dorm":
    t = town("PALDEA_ACADEMY", (11, 10), room="dorm")
settle(600)
check(where()[2] == "dorm", f"to your dorm room {where()}")
check(talk(g.current_state, "Your bed"), "your bed"); settle(400)
check(flags.get("pd_rested"), f"three days' rest {said[-2:]}")
shot("p11_dorm")

print("15) the Treasure Hunt")
t = town("PALDEA_ACADEMY", (47, 57)); settle(900)
check(flags.get("pd_ceremony"), f"Clavell: the Treasure Hunt {said[:3]}")
t = town("PALDEA_ACADEMY", (47, 89)); settle(1500)
check(flags.get("pd_treasure_hunt"), f"Nemona and Arven at the stairs' top, Cassiopeia {said[-3:]}")
shot("p12_treasure_hunt")
gs_write_save(2)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
