# Galar's walked story, part 2 of 2 (Checks 12-06): batch 4 on - Route 5 (Team Yell, the bike, Hop), Hulbury (Rose,
# Nessa, her Gym, dinner), Galar Mine No. 2 (Bede, Team Yell with Hop, Kabu); batch 5 - the joins (the Outskirts, the
# Wild Area north, Hammerlocke), Marnie at the inn, Kabu's Gym, Bede at the Hills stairs, Hammerlocke (Rose, Oleana,
# Bede; Sonia in the Vault); batch 6 - Route 6 (Team Yell, Hop, Opal), Stow-on-Side (Hop, Allister's Gym, Bede at
# the mural), Ballonlea (Opal's three-room Gym, her ride to Hammerlocke); batch 7 - Route 7 (Hop), Circhester (Hop,
# Melony's Gym, the restaurant, the Hero's Bath, Hop), Route 9 (Team Yell, the bike's water mode), Outer Spikemuth
# (Marnie), Spikemuth (the street Gym, Piers), Leon. Starts from the save galar_story (part 1)
# writes at its end - galar_story_lib.py says how.
# New batches go here; keep it under ~90 s (then a part 3 from this part's save).
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_2
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the save: shared with part 1)
print("== " + gs_load_save(), flush=True)
tf, _pools = _tm["TURFFIELD"], g.loader.area_data["STORY_PROGRESSION"]   # (part 1's, used below)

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
settle(200)

print("23) batch 6's joins; Route 6: two grunts, Hop, Opal")
r6, st, tg, bl = (_tm[k] for k in ("GALAR_ROUTE_6", "STOW_ON_SIDE", "GLIMWOOD_TANGLE", "BALLONLEA"))
check(hl["exits"].get("w") == "GALAR_ROUTE_6" and r6["exits"].get("h") == "HAMMERLOCKE"
      and st["exits"].get(">") == "GALAR_ROUTE_6" and r6["exits"].get("<") == "STOW_ON_SIDE"
      and st["exits"].get("t") == "GLIMWOOD_TANGLE" and tg["exits"].get("s") == "STOW_ON_SIDE"
      and tg["exits"].get("b") == "BALLONLEA" and bl["exits"].get("t") == "GLIMWOOD_TANGLE"
      and all(n in {t["name"] for t in _pools[k]["trainer_pool"]} for k in ("GALAR_ROUTE_6", "STOW_ON_SIDE", "GLIMWOOD_TANGLE")
              for n in _tm[k]["trainer_spots"]),
      "batch 6's joins: Hammerlocke - Route 6 - Stow-on-Side - Glimwood Tangle - Ballonlea; trainers in their pools")
t = walked("GALAR_ROUTE_6", (20, 53)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(434, 29), (2033, 30)], f"the first grunt: Stunky, Galarian Linoone ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(510, 30)], f"the second grunt: Liepard ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(900)
check(flags.get("gl_r6_opal"), f"Hop goes past; Opal's League Card ({said[-2:]})")
shot("p23_route6")

print("24) Stow-on-Side: Hop, Opal; Allister's Gym; Bede at the mural")
t = town("STOW_ON_SIDE", (25, 48)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) and [p for p, _l in team_of(cur)][:3] == [845, 848, 843], f"Hop's new team ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(600)
check(flags.get("defeated_hop_stow") and flags.get("gl_st_opal"), f"Hop beaten; Opal with Allister's card ({said[-1:]})")
shot("p24_stow")
t = town("STOW_ON_SIDE", (13, 12), room="gym_front")
ok = talk(t, "Gym Trainer"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: into Allister's mission ({said[-1:]})")
for _nm in ("Gym Trainer Clive", "Gym Trainer Lynne", "Gym Trainer Roy"):
    t = g.current_state
    ok = talk(t, _nm)
    cur = until(BATTLES, 900)
    check(ok and type(cur).__name__ in BATTLES, f"{_nm} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
t = town("STOW_ON_SIDE", (15, 13), room="gym"); settle(500)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"the hall's end: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Allister waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(2037, 34), (778, 34), (864, 35), (94, 36)], f"Allister: G.Yamask, Mimikyu, Cursola, Gengar ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("GHOST" in story.badges.get("GALAR", []), f"the Ghost Badge ({story.badges.get('GALAR')})")
settle(200)
t = town("STOW_ON_SIDE", (12, 16)); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(578, 32), (575, 32), (2020, 33), (857, 35)], f"Bede at the mural ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(900)
check(flags.get("saw_stow_murals"), f"Rose disqualifies Bede; the statues; Sonia ({said[-2:]})")
shot("p24_mural")

print("25) Ballonlea: Opal's Gym (three rooms, the pitch); Opal's ride to Hammerlocke")
t = town("BALLONLEA", (13, 12), room="stadium")
ok = talk(t, "Gym Trainer"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: into Opal's Gym ({said[-1:]})")
for _rm, _nm in (("gym", "Gym Trainer Annette"), ("gym_2", "Gym Trainer Teresa"), ("gym_3", "Gym Trainer Theodora")):
    if getattr(g.current_state, "room", None) != _rm:
        town("BALLONLEA", (20, 22), room=_rm); settle(100)
    t = g.current_state
    ok = talk(t, _nm)
    cur = until(BATTLES, 900)
    check(ok and type(cur).__name__ in BATTLES, f"{_rm}: {_nm} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(400)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Opal waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(2025, 36), (303, 36), (468, 37), (869, 38)], f"Opal: G.Weezing, Mawile, Togekiss, Alcremie ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("FAIRY" in story.badges.get("GALAR", []), f"the Fairy Badge ({story.badges.get('GALAR')})")
settle(200)
t = town("BALLONLEA", (16, 9)); settle(1500)
check(flags.get("gl_bl_ride") and flags.get("gl_hl_opal"), f"Opal flies you to Hammerlocke; Bede, Sonia, Leon, Hop ({said[-2:]})")
shot("p25_hammerlocke")
print("26) Route 7 (Hop on the bridge), Route 8, Steamdrift Way: batch 7's joins")
r7, r8, sw, ci, by, os_, sp, tu = (_tm[k] for k in ("GALAR_ROUTE_7", "GALAR_ROUTE_8", "STEAMDRIFT_WAY", "CIRCHESTER",
                                                    "GALAR_ROUTE_9", "OUTER_SPIKEMUTH", "SPIKEMUTH", "GALAR_ROUTE_9_TUNNEL"))
check(_tm["HAMMERLOCKE"]["exits"].get("r") == "GALAR_ROUTE_7" and r7["exits"] == {"h": "HAMMERLOCKE", "k": "GALAR_ROUTE_8",
      "t": "GALAR_ROUTE_9_TUNNEL"} and r8["exits"] == {"j": "GALAR_ROUTE_7", "k": "STEAMDRIFT_WAY"}
      and sw["exits"] == {"j": "GALAR_ROUTE_8", "^": "CIRCHESTER", "w": "GALAR_ROUTE_9"} and ci["exits"] == {"v": "STEAMDRIFT_WAY"}
      and by["exits"] == {"u": "STEAMDRIFT_WAY", "v": "OUTER_SPIKEMUTH"}
      and os_["exits"] == {"^": "GALAR_ROUTE_9", "s": "SPIKEMUTH", "b": "SPIKEMUTH", "h": "GALAR_ROUTE_9_TUNNEL"}
      and sp["exits"] == {"s": "OUTER_SPIKEMUTH", "b": "OUTER_SPIKEMUTH"} and tu["exits"] == {"h": "GALAR_ROUTE_7", "t": "OUTER_SPIKEMUTH"}
      and {"gl_hl_opal"} <= {c for b in _tm["HAMMERLOCKE"]["barred"] for c in b["until"]["condition"]}
      and ci["barred"][0]["until"]["condition"] == ["defeated_hop_circhester"]
      and [b["until"]["condition"] for b in os_["barred"]] == [["has_dark_badge"], ["defeated_marnie_route9"], ["has_dark_badge"]]
      and all(n in {t["name"] for t in _pools[k]["trainer_pool"]} for k in ("GALAR_ROUTE_7", "GALAR_ROUTE_8",
              "STEAMDRIFT_WAY", "GALAR_ROUTE_9", "OUTER_SPIKEMUTH") for n in _tm[k]["trainer_spots"]),
      "Hammerlocke (after Opal) - Route 7 - Route 8 - Steamdrift Way - Circhester; Route 9 by water to Outer Spikemuth;"
      " the shutters, the back alley, the tunnel; Shield's trainers")
t = walked("GALAR_ROUTE_7", (24, 20)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) and [p for p, _l in team_of(cur)][:4] == [709, 631, 143, 836], f"Hop on Route 7's bridge ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("defeated_hop_route7"), "Hop beaten: a promise of Circhester")
shot("p26_route7")

print("27) Circhester: Hop's lost to Melony; her Gym (the mission, the pitch); the restaurant, the Hero's Bath, Hop")
t = town("CIRCHESTER", (13, 14), room="gym_front"); settle(600)
check(flags.get("gl_ci_hop"), f"Hop in the stadium hall: Melony's League Card ({said[-1:]})")
t = g.current_state
ok = talk(t, "Gym Trainer"); settle(300)
check(ok and getattr(g.current_state, "room", None) == "gym", f"signed up: into Melony's mission ({said[-1:]})")
for _nm, _want in (("Gym Trainer Lewis", [(872, 38)]), ("Gym Trainer Liana", [(91, 38)]),
                   ("Gym Trainer Alexander", [(614, 39)]), ("Gym Trainer Micah", [(713, 39)])):
    t = g.current_state
    ok = talk(t, _nm)
    cur = until(BATTLES, 900)
    check(ok and team_of(cur) == _want, f"{_nm} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
t = town("CIRCHESTER", (12, 6), room="gym"); settle(500)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"the fields' end: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Melony waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(873, 40), (2036, 40), (875, 41), (131, 42)], f"Melony: Frosmoth, G.Darmanitan, Eiscue, Lapras ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("ICE" in story.badges.get("GALAR", []), f"the Ice Badge ({story.badges.get('GALAR')})")
settle(200)
t = town("CIRCHESTER", (6, 13), room="restaurant"); settle(600)
check(flags.get("gl_ci_restaurant"), f"Bob's Your Uncle: Sonia and Hop ({said[-1:]})")
t = town("CIRCHESTER", (21, 16)); settle(600)
cur = until(BATTLES, 900)
check(flags.get("saw_circhester_monument") and team_of(cur) and [p for p, _l in team_of(cur)][:4] == [832, 823, 871, 143],
      f"the Hero's Bath; Hop's battle ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("defeated_hop_circhester"), "Hop beaten: Route 9 opens")
shot("p27_circhester")

print("28) Route 9: Team Yell and the bike doctor (the water mode); Outer Spikemuth: Marnie")
from src.world import hms as _hms
check(not _hms.field(story, "HM_SURF"), "no surfing before the bike's upgrade")
t = walked("STEAMDRIFT_WAY", (44, 45)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(2033, 39), (675, 40)], f"the Team Yell grunts: G.Linoone, Pangoro ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(900)
check(flags.get("gl_bike_water") and _hms.field(story, "HM_SURF"), f"the doctor: the Rotom Bike rides on water ({said[-2:]})")
shot("p28_route9")
t = walked("OUTER_SPIKEMUTH", (20, 14)); settle(300)
cur = until(BATTLES, 900)
check(team_of(cur) == [(510, 42), (454, 43), (560, 43), (877, 44)], f"Marnie: Liepard, Toxicroak, Scrafty, Morpeko ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("defeated_marnie_route9"), "Marnie beaten: round the back way")

print("29) Spikemuth: Marnie, the street (Team Yell, Joshua), Piers; Leon outside")
t = town("SPIKEMUTH", (15, 11))
check(talk(t, "Marnie") and flags.get("gl_sp_marnie"), f"Marnie: Piers's League Card ({said[-1:]})")
for _i, _want in enumerate(([(2033, 42)], [(828, 42)], [(560, 42)], [(461, 43)], [(510, 43), (452, 43)])):
    t = g.current_state
    _fl = "gym_trainer_SPIKEMUTH_%d" % _i
    spot = next((k for k, o in t.people.items() for c in _opts(o)
                 if isinstance(c, dict) and (c.get("event") or {}).get("flag") == _fl), None)
    if spot is not None:
        said.clear(); t._talk(spot); settle(80)
    cur = until(BATTLES, 900)
    check(team_of(cur) == _want, f"the street, Trainer {_i + 1} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
check(all(flags.get("gym_trainer_SPIKEMUTH_%d" % i) for i in range(5)), "every Mr. Mime out of the way")
t = town("SPIKEMUTH", (104, 9))
check(talk(t, "Gym"), "Piers on the stage")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(560, 44), (687, 45), (435, 45), (862, 46)], f"Piers: Scrafty, Malamar, Skuntank, Obstagoon ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check("DARK" in story.badges.get("GALAR", []), f"the Dark Badge ({story.badges.get('GALAR')})")
settle(200)
shot("p29_spikemuth")
t = walked("OUTER_SPIKEMUTH", (20, 14)); settle(600)
check(flags.get("gl_os_leon"), f"Leon outside: off to the Route 9 Tunnel ({said[-1:]})")
print(f"##### {len(fails)} failures")
