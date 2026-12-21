# Galar's Sword / Shield pick (12-06, Jordan: "a Sword/Shield choice at the start of a new Galar game, like the other
# regions"): src/world/galar_version.py, the pick screen src/states/version_pick.py (a new game's pick: galar_story part 1).
# Both picks reach their own Gym Leaders - Sword: Bea at Stow-on-Side, Gordie at Circhester, in their own halls (the rooms
# "become" theirs), their Gym Trainers, teams, badges and TMs; Shield: Allister (galar_story_2) and Melony. Old saves stay
# Shield; each side's own wild Pokemon (pools, the Wild Area's parts); the Weald's altar and the finals by version.
# Starts from part 2's save (galar_story_2: after Ballonlea) - galar_story_lib.py says how.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_version
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
from src.world import galar_version as _gv, gym_swaps as _gsw, version_pools as _vp
_gs_from = gs_load_save(2)
print("== " + _gs_from, flush=True)
_saved = json.loads(json.dumps(g.data.data, default=str))


def fresh(side):   # (part 2's save again, on this side; Stow-on-Side's Gym not yet beaten on Sword)
    global story, flags
    g.data.data = json.loads(json.dumps(_saved))
    g.load_game_data()
    g.player_name, g.player_character = g.player_name or "Ash", g.player_character or "red"
    story = g.story_manager
    flags = story.story_flags
    g.rival_name = "Hop"; g.rival_character = "hop"
    flags.pop("galar_version", None)   # (as a save from before the pick: part 2's now carries part 1's Shield)
    check(not _gv.needs_choice(story) and flags.get("galar_version") == "SHIELD",
          "a save from before the pick: no question, it stays Shield")
    flags["galar_version"] = side
    _gsw.apply(g)


def gym_run(area, leader_room, signup_room, trainers, want_team, badge, tm):
    t = town(area, (13, 12), room="gym_front"); settle(300)
    t = g.current_state
    check(getattr(t, "room", None) == "gym_front" + leader_room, f"{area}: the door opens on its hall ({getattr(t, 'room', None)})")
    ok = talk(t, "Gym Trainer"); settle(300)
    check(ok and getattr(g.current_state, "room", None) == "gym" + leader_room,
          f"signed up: into the mission ({getattr(g.current_state, 'room', None)}, {said[-1:]})")
    for _nm, _want in trainers:
        t = g.current_state
        ok = talk(t, _nm)
        cur = until(BATTLES, 900)
        check(ok and [p for p, _l in team_of(cur)] == _want, f"{_nm} ({team_of(cur)})")
        if type(cur).__name__ in BATTLES:
            win(cur)
        settle(200)
    t = town(area, signup_room[0], room="gym"); settle(500)
    t = g.current_state
    check(getattr(t, "room", None) == "gym_pitch" + leader_room, f"the mission's end: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
    check(talk(t, "Gym"), "the Leader waits at the centre circle")
    settle(200)
    if hasattr(g.current_state, "on_done"):
        g.current_state.on_done(True)
    cur = until(BATTLES, 900)
    check(team_of(cur) == want_team, f"the Leader's team ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    check(badge in story.badges.get("GALAR", []) and story.inventory.get(tm, 0) > 0,
          f"the {badge.title()} Badge and its TM {tm} ({story.badges.get('GALAR')}, {story.inventory.get(tm)})")


print("40) the pick: a new game asks (part 1); old saves stay Shield; the screen")
from src.states.version_pick import VersionState
fl = {}


class _S:   # (a story without Galar progress / with it)
    story_flags = fl
    def get_current_region(self): return "GALAR"


check(_gv.needs_choice(_S()) and _gv.version(_S()) == "SHIELD", "a new Galar game: asked (and Shield till it picks)")
fl["gl_woke"] = True
check(not _gv.needs_choice(_S()) and fl.get("galar_version") == "SHIELD", "a Galar save from before the pick: Shield, no question")
st = VersionState(g, "GALAR", lambda: g.current_state)
check(set(st.versions) == {"SWORD", "SHIELD"} and len(st.page.cards) == 2 and all(c["img"] is not None for c in st.page.cards), "the screen: Zacian and Zamazenta")
check(_gv.VERSIONS["SWORD"]["legend_id"] == 888 and _gv.VERSIONS["SHIELD"]["legend_id"] == 889, "Sword's Zacian, Shield's Zamazenta")

print("41) Sword: Bea at Stow-on-Side (her hall, Gym Trainers, team, the Fighting Badge, TM42 Revenge)")
fresh("SWORD")
prog = g.loader.area_data["STORY_PROGRESSION"]
check(prog["STOW_ON_SIDE"]["gym"]["leader"]["name"] == "Bea" and prog["CIRCHESTER"]["gym"]["leader"]["name"] == "Gordie",
      "the Gyms on a Sword save: Bea, Gordie")
check(story.get_region_gym_badges("GALAR")[3:6] == ["FIGHTING", "FAIRY", "ROCK"], f"Galar's badges: {story.get_region_gym_badges('GALAR')}")
story.badges["GALAR"] = [b for b in story.badges.get("GALAR", []) if b != "GHOST"]
for _k in [k for k in flags if k.startswith("gym_trainer_STOW_ON_SIDE") or k in ("gl_st_field", f"gym_progress_STOW_ON_SIDE")]:
    flags.pop(_k, None)
gym_run("STOW_ON_SIDE", "_sw", [(15, 13)], [("Gym Trainer Ian", [759, 760]), ("Gym Trainer Claire", [2024]),
                                            ("Gym Trainer Simon", [106, 107])],
        [(237, 34), (675, 34), (865, 35), (68, 36)], "FIGHTING", "TM243")
shot("v41_bea")

print("42) Sword: Gordie at Circhester (Hop gives his card; his hall, Gym Trainers, team, the Rock Badge, TM48 Rock Tomb)")
said.clear()
t = town("CIRCHESTER", (13, 14), room="gym_front"); settle(500)
check(flags.get("gl_ci_hop") and "Gordie" in heard(), f"Hop lost to Gordie: his League Card ({said[-1:]})")
gym_run("CIRCHESTER", "_sw", [(12, 6)], [("Gym Trainer Abigail", [525]), ("Gym Trainer Kiera", [558]),
                                         ("Gym Trainer Oliver", [838]), ("Gym Trainer Wendy", [185])],
        [(689, 40), (213, 40), (874, 41), (839, 42)], "ROCK", "TM036")
shot("v42_gordie")

print("43) Sword's world: its wild Pokemon, the Weald's altar, the finals")
ad = prog["GALAR_ROUTE_2"]
check(_vp.pool_name(story, ad, "GALAR_ROUTE_2_PERCENTAGES") == "GALAR_ROUTE_2_SWORD_PERCENTAGES"
      and "273" in g.loader.area_data["GALAR_ROUTE_2_SWORD_PERCENTAGES"] and "270" not in g.loader.area_data["GALAR_ROUTE_2_SWORD_PERCENTAGES"],
      "Route 2 on Sword: Seedot, no Lotad")
wa = prog["WILD_AREA"]
_rain = [s[0] for s in wa["wild_parts_sword"]["tables"]["1"]["RAIN"]["grass"]]
check(274 in _rain and 270 not in _rain, f"the Wild Area's Rolling Fields in the rain on Sword: Nuzleaf, Sword's own table ({_rain})")   # (G6 12-14: the file's encount_k)
_opt = lambda key, room=None, area="SLUMBERING_WEALD": [c for m in [(_tm[area].get("rooms") or {}).get(room) if room else _tm[area]]
                                                        for o in m["people"] for c in _opts(o) if isinstance(c, dict)
                                                        and c.get("_from_event") == key]
check(bool(_opt("galar_wd_rusted_sw", "shrine")) and bool(_opt("galar_wy_bea", "pitch", "WYNDON")),
      "the altar's Rusted Sword and Bea in the finals are there for Sword")

print("44) Shield: Melony at Circhester (the plain rooms, her team, the Ice Badge)")
fresh("SHIELD")
check(prog["CIRCHESTER"]["gym"]["leader"]["name"] == "Melony" and prog["STOW_ON_SIDE"]["gym"]["leader"]["name"] == "Allister",
      "the Gyms on a Shield save: Allister, Melony")
said.clear()
t = town("CIRCHESTER", (13, 14), room="gym_front"); settle(500)
check(flags.get("gl_ci_hop") and "Melony" in heard(), f"Hop lost to Melony: her League Card ({said[-1:]})")
gym_run("CIRCHESTER", "", [(12, 6)], [("Gym Trainer Lewis", [872]), ("Gym Trainer Liana", [91]),
                                      ("Gym Trainer Alexander", [614]), ("Gym Trainer Micah", [713])],
        [(873, 40), (2035, 40), (875, 41), (131, 42)], "ICE", "TM034")
check(_vp.pool_name(story, ad, "GALAR_ROUTE_2_PERCENTAGES") == "GALAR_ROUTE_2_SHIELD_PERCENTAGES", "Route 2 on Shield: its own pool")
print(f"##### {len(fails)} failures", flush=True)
