# Galar's walked story (12-06): Sword / Shield's opening on Shield's own maps (2 m a tile, rooms 1 m, live 3D), from a
# new game. The pilot: you wake in Postwick (Mum), Hop outside, Route 1 to Wedgehurst for Leon's arrival, back to Hop's
# garden for the starter, Hop's first battle; Wedgehurst's Center, shop and rooms. Batch 1: the crash, the Slumbering
# Weald (three wild Pokemon, the mist battle you can't win or lose, Leon), Sonia's Pokedex, Route 2 (Leon's Poke Balls,
# its trainers, Hop's second battle at Magnolia's), the Dynamax Band, Hop's TM, the train. Batch 2: the Wild Area Station,
# Sonia and Hop, the Wild Area's parts (their own Pokemon), Motostoke (Sonia, Leon's present, sign-up, Bede), Team Yell at
# the Budew Drop Inn (Hop's tag battle, Marnie), the opening ceremony, Hop's battle by Route 3. Batch 3: the joins (Route 3, the mine's
# doors, Route 4, Turffield), Bede in the Galar Mine, Milo on Route 4, Turffield's Gym (sign-up, the field, the Leader's game,
# Milo, the Grass Badge back on the pitch). Batch 4: Route 5 (Team Yell, the bike, Hop), Hulbury (Rose, Nessa, her Gym,
# dinner), Galar Mine No. 2 (Bede, Team Yell with Hop, Kabu). Batch 5: the joins (the Outskirts, the Wild Area north,
# Hammerlocke), Marnie at the inn, Kabu's Gym (sign-up, the mission's three Gym Trainers, Kabu), Bede at the Hills stairs,
# Hammerlocke (Rose, Oleana, Bede; Sonia in the Vault).
# Maps: dev/builders/town_maps/galar.py; events src/world/story_events.py (galar_*), src/world/galar_story.py.
# Screenshots dev/checks/out/galar_p*. Only what galar_playthrough can't show, once it exists (Checks, 12-06).
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())


def _busy(st):   # (anything still going on: words up, a scene playing or someone walking off, a step, a screen change)
    sc = getattr(st, "scenes", None) or getattr(st, "_scene_run", None)
    box = getattr(st, "dialogue_box", None)
    return (getattr(st, "npc_active", False) or (box is not None and getattr(box, "visible", False))
            or (sc is not None and (sc.playing or sc.departing)) or getattr(st, "anim", 0) or getattr(g, "transitioning", False))


def settle(n=60):   # (unova_lib's, drawing only every 8th frame and the last - the game moves on in update, not draw - and
    quiet, last = 0, None   #  done early once nothing has moved for 45 frames: most waits were idle frames, 12-06)
    for i in range(n):
        st = g.current_state
        box = getattr(st, "npc_dialogue", None) if getattr(st, "npc_active", False) else getattr(st, "dialogue_box", None)
        if box is not None and getattr(box, "visible", True):
            for line in getattr(box, "text_lines", []) or []:
                if not said or said[-1] != line:
                    said.append(line)
        db = getattr(st, "dialogue_box", None)
        if db is not None and getattr(db, "visible", False):
            db.advance()
        elif getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        st.update()
        now = (id(g.current_state), tuple(getattr(getattr(g.current_state, "run", None), "player", None)
                                          or getattr(g.current_state, "player", None) or ()), getattr(g.current_state, "room", None))
        quiet = quiet + 1 if now == last and not _busy(g.current_state) else 0
        last = now
        if i % 8 == 7 or i == n - 1 or quiet >= 45:
            g.current_state.draw()
        if quiet >= 45:
            break


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
flags = story.story_flags
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")


def shot(name):
    if isinstance(g.current_state, _WTS) or hasattr(g.current_state, "draw"):
        g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/galar_{name}.png")


print("1) the maps: Shield's own ground, live; the rooms")
for key in ("POSTWICK", "GALAR_ROUTE_1", "WEDGEHURST", "GALAR_ROUTE_2", "GALAR_ROUTE_2_LAKESIDE", "SLUMBERING_WEALD"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(bool(m.get("art")) and pic.startswith("sw_ground/"), f"{key}: {len(m.get('art', [''])[0])} x {len(m.get('art', []))}, scene {pic}")
check(_tm["POSTWICK"]["exits"].get("^") == "GALAR_ROUTE_1" and _tm["GALAR_ROUTE_1"]["exits"].get("^") == "WEDGEHURST",
      "Postwick - Route 1 - Wedgehurst, edge to edge")
check(set(_tm["POSTWICK"].get("rooms", {})) == {"home", "hop_house", "hop_2f"}
      and set(_tm["WEDGEHURST"].get("rooms", {})) == {"center", "lab", "station", "boutique", "house_1", "house_2"},
      "the nine rooms: your house, Hop's two floors; Wedgehurst's Center, lab, station, boutique, two houses")
check(_tm["WEDGEHURST"]["exits"].get(">") == "GALAR_ROUTE_2" and _tm["GALAR_ROUTE_2"]["exits"].get("<") == "WEDGEHURST"
      and _tm["POSTWICK"]["exits"].get("g") == "SLUMBERING_WEALD" and _tm["SLUMBERING_WEALD"]["exits"].get("g") == "POSTWICK"
      and set(_tm["GALAR_ROUTE_2"].get("rooms", {})) == {"magnolia", "magnolia_2"},
      "batch 1's joins: Wedgehurst - Route 2 (its lakeside), Postwick - the Weald; Magnolia's house and back room")
check(_tm["WILD_AREA"]["exits"].get("m") == "MOTOSTOKE" and _tm["MOTOSTOKE"]["exits"].get("m") == "WILD_AREA"
      and set(_tm["MOTOSTOKE"].get("rooms", {})) >= {"center", "center_2", "stadium", "inn", "inn_hall", "pitch", "station"}
      and set(_tm["WILD_AREA"].get("rooms", {})) == {"station"},
      "batch 2's joins: the Wild Area (its station) - Motostoke (Centers, stadium, pitch, inn and its rooms, station...)")

print("2) a new game in Galar: your room, Mum")
from src.states.menus import StarterSelectionState as _SSS, region_opening_state
for _f in [k for k in flags if k.startswith("gl_") or k.endswith("_galar")]:
    flags.pop(_f, None)
story.player_team = []
story.current_area_key = None
g.walk_town_pos = None; g.walk_town_room = None
story.starting_region = "GALAR"
g.rival_name = "Hop"; g.rival_character = "hop"
st = region_opening_state(g, "GALAR")
g.change_state(st)
until(("WalkTownState",), 1500); settle(200)
t = g.current_state
check(getattr(t, "area_key", None) == "POSTWICK" and getattr(t, "room", None) == "home",
      f"you wake at home in Postwick ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)}, {getattr(t, 'player', None)})")
check(flags.get("gl_woke"), "the morning scene")
shot("p1_home")
t = town("POSTWICK", (16, 9), room="home")
check(talk(t, "Mum") and "Hop" in " ".join(said), f"Mum sends you out to Hop ({said[:1]})")

print("3) Postwick: Hop; Route 1; Wedgehurst - Leon's arrival")
hd = [int(v) for v in next(k for k, r in _tm["POSTWICK"]["inside"].items() if r == "home").split(",")]
t = town("POSTWICK", (hd[0], hd[1] + 1)); settle(400)
check(flags.get("gl_hop_met"), f"Hop's waiting outside your house ({said[:1]})")
shot("p2_postwick")
t = walked("GALAR_ROUTE_1", (2, 20))
check(getattr(g.current_state, "area_key", None) == "GALAR_ROUTE_1", f"out on Route 1 ({type(g.current_state).__name__})")
pool = g.loader.area_data.get("GALAR_ROUTE_1_PERCENTAGES", {})
check(pool.get("819") == 47 and pool.get("821") == 21 and g.loader.area_data["STORY_PROGRESSION"]["GALAR_ROUTE_1"].get(
    "grass_pool_percentages") == "GALAR_ROUTE_1_PERCENTAGES", f"Route 1's wild Pokemon as Shield's file has them, in its grass ({pool})")
shot("p3_route1")
t = town("WEDGEHURST", (9, 32), face=(0, -1)); settle(600)
check(flags.get("gl_leon_arrived"), f"Leon steps off the train at Wedgehurst ({said[:2]})")
shot("p4_wedgehurst")

print("4) Hop's garden: the starters, Hop's battle")
t = town("POSTWICK", (28, 11)); settle(400)
s = until(("StarterSelectionState",), 600)
if not isinstance(s, _SSS):
    t = town("POSTWICK", (28, 11))
    talk(t, "Leon")
    s = until(("StarterSelectionState",), 300)
check(isinstance(s, _SSS) and s.region == "GALAR", f"Leon's three: the starter screen ({type(s).__name__})")
if isinstance(s, _SSS):
    s.load_starters()
    check(sorted(p.id for p in s.starters) == [810, 813, 816], f"Grookey, Scorbunny, Sobble ({[p.id for p in s.starters]})")
    s.selected_idx = [p.id for p in s.starters].index(813); s.complete_selection()
    if getattr(s, "dialogue_box", None) is not None and s.dialogue_box.callback:
        s.dialogue_box.callback()
settle(300)
check(flags.get("received_starter_galar") and story.player_team and story.player_team[0].id == 813
      and story.player_team[0].level == 5, f"Scorbunny, Lv. 5 ({[(p.id, p.level) for p in story.player_team if p]})")
cur = until(BATTLES, 900)
if type(cur).__name__ not in BATTLES:
    t = town("POSTWICK", (24, 13))
    talk(t, "Hop")
    cur = until(BATTLES, 300)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(831, 3), (810, 5)],
      f"Hop battles you with Wooloo, then Grookey - the one weak to Scorbunny ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("gl_hop_battled"), "Hop's battle done")
t = town("POSTWICK", (28, 12)); settle(400)
check(flags.get("gl_weald_open"), "the crash: the Weald's gate is open, the Wooloo gone in")

print("5) Wedgehurst: the Center, the shop, the rooms; the gates")
t = town("WEDGEHURST", (9, 10), room="center")
opts = [c for o in t.people.values() for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
check(any(c.get("action") == "HEAL" for c in opts) and any(c.get("action") == "SHOP" for c in opts),
      "the Pokemon Center heals, and its counter sells")
shot("p5_center")
for rm, (x, y) in {"lab": (11, 19), "station": (10, 5), "boutique": (8, 9), "house_1": (3, 6), "house_2": (3, 6)}.items():
    t = town("WEDGEHURST", (x, y), room=rm)
    check(isinstance(t, _WTS) and getattr(t, "room", None) == rm, f"Wedgehurst's {rm}")
wb = _tm["WEDGEHURST"]["barred"][0]
check(wb["until"]["condition"] == ["gl_pokedex"], "Route 2 opens once Sonia's given you the Pokedex")
pb = _tm["POSTWICK"]["barred"][0]
check(pb["until"]["condition"] == ["gl_weald_open"] and [2, 26] in pb["tiles"], "the Slumbering Weald's gate: shut till the crash")

print("6) the Slumbering Weald: Hop, three wild Pokemon, the Pokemon in the mist, Leon")
from src.world import galar_story as _gs
t = walked("SLUMBERING_WEALD", (64, 108)); settle(300)
check(flags.get("gl_weald_in"), f"in through the gate after the Wooloo ({said[:1]})")
shot("p6_weald")
for n, (xy, want) in enumerate((((56, 113), (819, 3)), ((41, 124), (821, 4)), ((31, 127), (819, 4))), 1):
    t = walked("SLUMBERING_WEALD", xy); settle(200)
    b = until(("WildBattleState",), 600)
    ok = type(b).__name__ == "WildBattleState" and (int(b.opponent_pokemon.id), int(b.opponent_pokemon.level)) == want
    check(ok and flags.get("gl_weald_w%d" % n), f"wild Pokemon {n} jumps out: {want} ({type(b).__name__})")
    if hasattr(b, "on_flee_complete"):
        b.on_flee_complete(); settle(100)
t = walked("SLUMBERING_WEALD", (24, 95)); settle(200)
b = until(("MistBattle",), 600)
check(type(b).__name__ == "MistBattle" and int(b.opponent_pokemon.id) == 889 and b.opponent_pokemon.display_name == "?????",
      f"the Pokemon in the mist: Shield's Zamazenta, shown as ????? ({type(b).__name__})")
if type(b).__name__ == "MistBattle":
    hp = b.opponent_hp
    dmg, lines, _ = b._use_move(b.player_pokemon, b.opponent_pokemon, "TACKLE", "YOU", "FOE", b.opp_max_hp, b.opponent_hp)
    dmg2, lines2, _ = b._use_move(b.opponent_pokemon, b.player_pokemon, "TACKLE", "FOE", "YOU", b.player_max_hp, b.player_hp)
    check(dmg == 0 and dmg2 == 0 and "mist" in " ".join(lines), f"your moves pass through it; it only howls ({lines[-1:]}, {lines2[:1]})")
    b.handle_run()
    check("escape" in " ".join(b.dialogue_box.text_lines or []), "no running from it")
    b.dialogue_box.callback = None
    b.turn_count = b.mist_turns - 1
    b.chosen_move = b._battle_moves(b.player_pokemon)[0]
    b.resolve_turn(True)
    check(b._mist_over in b.turn_actions, "after three turns the mist ends it")
    b.turn_actions.clear(); b._mist_over(); settle(5)
    b.dialogue_box.callback and b.dialogue_box.callback()
    settle(500)
t = g.current_state
check(flags.get("gl_weald_mist") and flags.get("gl_weald_done") and getattr(t, "area_key", None) == "POSTWICK"
      and getattr(t, "room", None) == "home", f"Leon finds you and takes you home ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)}, {said[-1:]})")

print("7) Wedgehurst: Leon and Sonia at the lab - the Pokedex; Route 2 opens")
t = town("WEDGEHURST", (9, 32)); settle(400)
check(flags.get("gl_wh_lab"), f"Hop points you to the lab ({said[:1]})")
t = town("WEDGEHURST", (24, 25), room="lab"); settle(600)
check(flags.get("gl_pokedex"), f"Sonia's Pokedex ({said[-2:]})")

print("8) Route 2: Leon's Poke Balls, the trainers, Hop's second battle, the endorsement, the Dynamax Band")
balls = getattr(story, "balls_left", 0)
t = walked("GALAR_ROUTE_2", (4, 90)); settle(500)
check(flags.get("gl_r2_balls") and getattr(story, "balls_left", 0) >= balls + 20, f"Leon's 20 Poke Balls ({balls} -> {getattr(story, 'balls_left', 0)})")
shot("p8_route2")
pool = {tr["name"]: tr for tr in g.loader.area_data["STORY_PROGRESSION"]["GALAR_ROUTE_2"]["trainer_pool"]}
check(sorted(_tm["GALAR_ROUTE_2"]["trainer_spots"]) == ["Lass Lauren", "Youngster Benjamin", "Youngster Jake"]
      and all(n in pool for n in _tm["GALAR_ROUTE_2"]["trainer_spots"]), "Route 2's three trainers stand on the route")
t = walked("GALAR_ROUTE_2", (50, 39)); settle(300)
cur = until(BATTLES, 900)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(831, 6), (821, 5), (810, 8)],
      f"Hop's second battle: Wooloo, Rookidee, Grookey Lv 8 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(600)
check(flags.get("gl_hop_battle_2") and flags.get("gl_dynamax_band") and story.inventory.get("DYNAMAX_BAND"),
      f"Leon's endorsement, the Wishing Stars, the Dynamax Band next morning ({said[-2:]})")
t = town("GALAR_ROUTE_2", (24, 9), room="magnolia")
check(isinstance(t, _WTS) and getattr(t, "room", None) == "magnolia" and talk(t, "Professor Magnolia"), "Magnolia's house")
shot("p8_magnolia")

print("9) Wedgehurst station: Hop's TM, Mum, the train")
t = town("WEDGEHURST", (7, 28)); settle(400)
check(flags.get("gl_swift") and story.inventory.get("TM032"), f"Hop's TM (Swift) ({said[-1:]})")
t = town("WEDGEHURST", (7, 24), room="station")
check(talk(t, "Mum"), "Mum sees you off")
t = town("WEDGEHURST", (7, 24), room="station")
talk(t, "Station staff"); settle(300)
check(story.current_area_key == "WILD_AREA", f"the train to the Wild Area ({story.current_area_key})")


print("10) the Wild Area: the train stops at its station; Sonia and Hop; each part's own wild Pokemon")
t = g.current_state
check(flags.get("gl_train") and flags.get("gl_wa_station") and getattr(getattr(t, "run", None), "index", None) == 1,
      f"the train stops at the Wild Area Station - Wooloo on the tracks ({said[-2:]})")
shot("p10_station")
wp = g.loader.area_data["STORY_PROGRESSION"]["WILD_AREA"]["wild_parts"]
t = walked("WILD_AREA", (156, 247)); settle(400)
check(flags.get("gl_wa_met") and flags.get("gl_box_link"), f"Sonia and Hop where the fields begin: the Box Link ({said[-2:]})")
shot("p10_wild_area")
import random as _rnd
got = {}
for (x, y) in ((140, 225), (136, 100)):   # (tall grass in Rolling Fields and in East Lake Axewell)
    c = wp["rows"][y][x]
    t.run.player = [x, y]
    tb = t._part_tables() or {}
    mon = t._from_wild_tables(_rnd.Random(1))
    got[wp["names"].get(c, c)] = (sorted({s[0] for s in tb.get("ALL", {}).get("grass", [])}), getattr(mon, "id", None))
vals = list(got.values())
check(len(vals) == 2 and all(v[0] and v[1] in v[0] for v in vals) and vals[0][0] != vals[1][0],
      f"each part of the Wild Area has its own wild Pokemon, from Shield's tables ({got})")

print("11) Motostoke: Sonia, the Pokemon Center, Leon's present, signing up (Bede)")
t = town("MOTOSTOKE", (56, 104)); settle(400)
check(flags.get("gl_moto_in"), f"Sonia meets you at the gate ({said[:1]})")
shot("p11_motostoke")
t = town("MOTOSTOKE", (9, 11), room="center"); settle(400)
check(flags.get("gl_moto_center"), f"Sonia at the Pokemon Center ({said[-1:]})")
t = town("MOTOSTOKE", (56, 53)); settle(400)
check(flags.get("gl_leon_item") and story.inventory.get("CHARCOAL"), f"Leon by the lift: Charcoal for Scorbunny ({said[-1:]})")
t = town("MOTOSTOKE", (23, 25), room="stadium"); settle(400)
check(flags.get("gl_bede_met") and talk(t, "Receptionist") and flags.get("gl_registered"),
      f"a rude boy on his way out; signed up for the Gym Challenge ({said[-1:]})")

print("12) the Budew Drop Inn: Team Yell, Hop's tag battle, Marnie, the night")
t = town("MOTOSTOKE", (9, 23), room="inn"); settle(300)
seen = []
for flag in ("gl_yell_1", "gl_yell_2", "gl_yell_3"):
    cur = until(BATTLES, 900)
    b = getattr(cur, "next_state", None) or cur
    seen.append((team_of(cur), bool((getattr(b, "battle_options", None) or {}).get("partner"))))
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
check([x[0][:1] for x in seen] == [[(2032, 9)], [(827, 9)], [(2032, 9)]] and seen[2][1] and not seen[0][1],
      f"two Team Yell grunts, then two more with Hop at your side ({seen})")
settle(300)
check(flags.get("gl_yell_done") and getattr(g.current_state, "room", None) == "inn", f"Marnie sends her fans off ({said[-1:]})")
shot("p12_inn")
t = town("MOTOSTOKE", (9, 23), room="inn")
check(talk(t, "Receptionist") and flags.get("gl_inn_night"), "a night at the inn")

print("13) the opening ceremony on the pitch; Hop's battle by Route 3")
t = town("MOTOSTOKE", (23, 20), room="stadium"); settle(300)
check(getattr(g.current_state, "room", None) == "pitch" or flags.get("gl_ceremony"), f"out onto the pitch ({said[-1:]})")
shot("p13_pitch")
settle(600)
t = g.current_state
check(flags.get("gl_ceremony") and getattr(t, "area_key", None) == "MOTOSTOKE" and getattr(t, "room", None) is None,
      f"Rose, Leon, the crowd; back out in front of the stadium ({getattr(t, 'room', None)}, {said[-1:]})")
t = town("MOTOSTOKE", (6, 42)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(831, 11), (821, 12), (810, 14)], f"Hop's battle: Wooloo, Rookidee, Grookey Lv 14 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("gl_hop_battle_3"), "Hop beaten, Route 3 ahead")
print("14) batch 3's joins: Route 3 - Motostoke, the Galar Mine's doors, Route 4 - Turffield")
r3, gm, r4, tf = (_tm[k] for k in ("GALAR_ROUTE_3", "GALAR_MINE", "GALAR_ROUTE_4", "TURFFIELD"))
check(r3["exits"].get(">") == "MOTOSTOKE" and _tm["MOTOSTOKE"]["exits"].get("<") == "GALAR_ROUTE_3"
      and _tm["MOTOSTOKE"]["barred"][0]["until"]["condition"] == ["gl_hop_battle_3"], "Route 3 west of Motostoke, open after Hop")
check(gm["edge_to"].get("29,61") == [9, 1] and gm["edge_to"].get("16,65") == [2, 9] and r3["edge_to"].get("2,9") == [16, 65]
      and gm["exits"].get("q") == "GALAR_ROUTE_4" and r4["exits"].get("^") == "TURFFIELD", "the mine's doors each lead back by their own")
_pools = g.loader.area_data["STORY_PROGRESSION"]
check(all(n in {t["name"] for t in _pools[k]["trainer_pool"]} for k in ("GALAR_ROUTE_3", "GALAR_MINE", "GALAR_ROUTE_4")
          for n in _tm[k]["trainer_spots"]) and len(r3["trainer_spots"]) == 6 and len(gm["trainer_spots"]) == 4
      and len(r4["trainer_spots"]) == 6 and not _pools["GALAR_MINE"].get("on_enter_event"),
      "Shield's trainers where the file stands them, each from the area's own list")

print("15) the Galar Mine: Bede at the far end")
t = walked("GALAR_MINE", (5, 12)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(577, 13), (574, 15), (856, 16)], f"Bede at the mine's far end: Solosis, Gothita, Hatenna ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("gl_bede_mine"), "Bede beaten")
shot("p15_mine")

print("16) Route 4: Milo; Turffield: the Gym mission, Milo on the pitch")
t = walked("GALAR_ROUTE_4", (12, 11)); settle(400)
check(flags.get("gl_r4_milo"), f"Milo after his Wooloo ({said[-1:]})")
t = town("TURFFIELD", (32, 28)); settle(60)
shot("p16_turffield")
t = town("TURFFIELD", (18, 11), room="stadium")
ok = talk(t, "Receptionist"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: out onto the mission field ({said[-1:]})")
shot("p16_field")
t = town("TURFFIELD", (33, 22), room="gym"); settle(400)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"mission cleared: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Milo waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):   # (the Leader's game before the battle, every Gym: counted as won)
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(829, 19), (830, 20)], f"Milo: Gossifleur, Eldegoss ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("GRASS" in story.badges.get("GALAR", []) and getattr(g.current_state, "room", None) == "gym_pitch",
      f"the Grass Badge, back on the pitch ({story.badges.get('GALAR')}, {getattr(g.current_state, 'room', None)})")
shot("p16_pitch")
print("17) Route 5: Team Yell and the doctor's bike, Hop on the viaduct")
r5, hu, m2 = (_tm[k] for k in ("GALAR_ROUTE_5", "HULBURY", "GALAR_MINE_NO_2"))
check(tf["exits"].get(">") == "GALAR_ROUTE_5" and r5["exits"].get("<") == "TURFFIELD" and r5["exits"].get("k") == "HULBURY"
      and hu["exits"].get("k") == "GALAR_ROUTE_5" and hu["exits"].get("g") == "GALAR_MINE_NO_2" and m2["exits"].get("h") == "HULBURY"
      and tf["barred"][0]["until"]["condition"] == ["has_grass_badge"]
      and all(n in {t["name"] for t in _pools[k]["trainer_pool"]} for k in ("GALAR_ROUTE_5", "GALAR_MINE_NO_2")
              for n in _tm[k]["trainer_spots"]),
      "batch 4's joins: Turffield - Route 5 (after the badge) - Hulbury - Galar Mine No. 2; Shield's trainers")
t = walked("GALAR_ROUTE_5", (37, 34)); settle(300)
for _team, _fl in (([(2032, 17), (828, 18)], "gl_r5_yell_1"), ([(302, 18)], "gl_r5_yell_2")):
    cur = until(BATTLES, 900)
    check(team_of(cur) == _team, f"a Team Yell grunt: {_team} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
check(flags.get("gl_r5_bike"), f"the doctor's bike ({said[-2:]})")
shot("p17_route5")
t = walked("GALAR_ROUTE_5", (77, 34)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(831, 18), (822, 19), (811, 21)], f"Hop on the viaduct: Wooloo, Corvisquire, Thwackey ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("gl_hop_battle_4"), "Hop beaten")

print("18) Hulbury: Rose in disguise, Nessa at the lighthouse, the Gym mission, Nessa on the pitch, dinner")
t = town("HULBURY", (8, 35)); settle(1200)
check(flags.get("gl_hu_rose"), f"the Chairman in disguise, Bede, Hop ({said[-1:]})")
shot("p18_hulbury")
t = town("HULBURY", (62, 22))
check(talk(t, "Nessa") and flags.get("gl_hu_nessa"), f"Nessa at the lighthouse ({said[-1:]})")
t = town("HULBURY", (18, 10), room="stadium")
ok = talk(t, "Receptionist"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: into the water Gym ({said[-1:]})")
shot("p18_gym")
t = town("HULBURY", (24, 20), room="gym"); settle(400)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"mission cleared: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Nessa waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(118, 22), (846, 23), (834, 24)], f"Nessa: Goldeen, Arrokuda, Drednaw ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("WATER" in story.badges.get("GALAR", []), f"the Water Badge ({story.badges.get('GALAR')})")
t = town("HULBURY", (10, 5), room="restaurant")
check(talk(t, "Sonia") and flags.get("gl_hu_dinner"), f"dinner at the Captain's Table: Sonia's TM ({said[-1:]})")

print("19) Galar Mine No. 2: Bede, Team Yell with Hop, Kabu")
t = walked("GALAR_MINE_NO_2", (33, 7)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(577, 21), (574, 22), (2020, 22), (856, 23)], f"Bede: Solosis, Gothita, Ponyta, Hatenna ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
t = walked("GALAR_MINE_NO_2", (29, 31)); settle(300)
cur = until(BATTLES, 900)
check(type(cur).__name__ in BATTLES, f"Team Yell side by side with Hop ({type(cur).__name__}, {team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("gl_m2_yell"), "the grunts beaten")
shot("p19_mine2")
t = walked("GALAR_MINE_NO_2", (18, 48)); settle(400)
check(flags.get("gl_m2_kabu"), f"Kabu sends the grunts off ({said[-1:]})")
print("20) the Outskirts; Marnie at the inn; Kabu's Gym: sign-up, the mission, Kabu on the pitch")
moo, wn, hl = (_tm[k] for k in ("MOTOSTOKE_OUTSKIRTS", "WILD_AREA_NORTH", "HAMMERLOCKE"))
mo = _tm["MOTOSTOKE"]
check(mo["exits"].get(">") == "MOTOSTOKE_OUTSKIRTS" and moo["exits"].get("<") == "MOTOSTOKE"
      and moo["exits"].get("g") == "GALAR_MINE_NO_2" and m2["exits"].get("i") == "MOTOSTOKE_OUTSKIRTS"
      and _tm["WILD_AREA"]["exits"].get("^") == "WILD_AREA_NORTH" and wn["exits"].get("v") == "WILD_AREA"
      and wn["exits"].get("h") == "HAMMERLOCKE" and hl["exits"].get("h") == "WILD_AREA_NORTH"
      and all(n in {t["name"] for t in _pools[k]["trainer_pool"]} for k in ("MOTOSTOKE_OUTSKIRTS", "WILD_AREA_NORTH")
              for n in _tm[k]["trainer_spots"]),
      "batch 5's joins: Mine No. 2 - the Outskirts - Motostoke; the Wild Area's halves; the Hills stairs - Hammerlocke")
t = town("MOTOSTOKE", (9, 21), room="inn"); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(453, 24), (559, 24), (877, 26)], f"Marnie at the inn: Croagunk, Scraggy, Morpeko ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("defeated_marnie_motostoke"), f"Marnie beaten ({said[-2:]})")
t = town("MOTOSTOKE", (7, 4), room="gym_front")
ok = talk(t, "Gym Trainer"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: into Kabu's mission ({said[-1:]})")
shot("p20_gym")
for _nm in ("Gym Trainer Darren", "Gym Trainer Chaka", "Gym Trainer Elle"):
    t = g.current_state
    ok = talk(t, _nm)
    cur = until(BATTLES, 900)
    check(ok and type(cur).__name__ in BATTLES, f"{_nm} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
settle(400)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"mission cleared: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Kabu waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(38, 25), (59, 25), (851, 27)], f"Kabu: Ninetales, Arcanine, Centiskorch ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("FIRE" in story.badges.get("GALAR", []), f"the Fire Badge ({story.badges.get('GALAR')})")

print("21) the Wild Area's north half: Bede at the Hammerlocke Hills stairs")
t = walked("WILD_AREA_NORTH", (178, 44)); settle(400)
check(flags.get("gl_wn_bede"), f"Bede gloats about beating Hop ({said[-1:]})")
shot("p21_wild_north")

print("22) Hammerlocke: Rose, Oleana and Bede; Sonia in the Vault (the stadium tour and Leon: galar_playthrough)")
t = town("HAMMERLOCKE", (85, 42)); settle(1200)
check(flags.get("gl_hl_rose"), f"Bede reports to Rose; Rose asks you to the stadium ({said[-1:]})")
shot("p22_hammerlocke")
t = town("HAMMERLOCKE", (9, 10), room="vault")
check(talk(t, "Sonia") and flags.get("gl_hl_sonia"), f"Sonia in the Vault: 2 Revives ({said[-1:]})")
print(f"##### {len(fails)} failures")
