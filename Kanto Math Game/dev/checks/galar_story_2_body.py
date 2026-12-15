# Galar's walked story, part 2 of 3 (Checks 12-06): batch 4 - Route 5 (Team Yell, the bike, Hop), Hulbury (Rose,
# Nessa, her Gym, dinner), Galar Mine No. 2 (Bede, Team Yell with Hop, Kabu); batch 5 - the joins (the Outskirts, the
# Wild Area north, Hammerlocke), Marnie at the inn, Kabu's Gym, Bede at the Hills stairs, Hammerlocke (Rose, Oleana,
# Bede; Sonia in the Vault); batch 6 - Route 6 (Team Yell, Hop, Opal), Stow-on-Side (Hop, Allister's Gym, Bede at
# the mural), Ballonlea (Opal's three-room Gym, her ride to Hammerlocke). Starts from part 1's save (galar_story); ends
# by writing the save part 3 (galar_story_3) starts from - galar_story_lib.py says how. Batch 7 on: galar_story_3.
# The Gym missions' puzzles (Hulbury's pipes, Motostoke's scoring, Stow's cup ride) are walked in galar_story_2b, from
# this part's save (Checks 12-09: split for time); here each is cleared by its flag.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_2
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
_gs_from = gs_load_save(1)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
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
flags["gl_hu_pipes"] = "g"   # (the pipes puzzle itself: galar_story_2b - here, solved)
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
flags["gl_mo_points"], flags["gl_mo_cleared"] = 5, True   # (the mission's scoring itself: galar_story_2b - here, cleared)
t = town("MOTOSTOKE", (21, 44), room="gym")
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


def turn_quiz(cur, pick, stat):   # (Opal's question at a turn's end, as in Shield, 12-10: play turns till it's up, answer
    from src.states.battle import TrainerIntroState   #  with button pick; returns the battle and your Pokemon's stat stage)
    b = cur
    if isinstance(b, TrainerIntroState) and getattr(b, "next_state", None) is not None:
        b = b.next_state; g.change_state(b)
    for _turn in range(6):
        for _ in range(1500):
            if getattr(b, "phase", None) == "QUIZ_PROMPT" or g.current_state is not b or                     getattr(b, "phase", None) == "MENU" and getattr(b, "player_pokemon", None) and b.player_hp > 0 and _ > 5:
                break
            settle(1)
        if getattr(b, "phase", None) == "QUIZ_PROMPT" or g.current_state is not b:
            break
        if not getattr(b, "player_pokemon", None) or b.player_hp <= 0:
            settle(1); continue
        b.chosen_move = b._battle_moves(b.player_pokemon)[0]
        b._ai_choose = lambda *a: "SPLASH"   # (the save's team is far weaker than Opal's: the foe holds back while we ask)
        b._ai_switch_choice = lambda *a: None
        b.resolve_turn(True)
    if getattr(b, "phase", None) != "QUIZ_PROMPT":
        return b, None, None
    q = b.dialogue_box.text if hasattr(b.dialogue_box, "text") else None
    (b.btn_yes, b.btn_no)[pick].callback(); settle(5)
    return b, q, b.stages(b.player_pokemon).get(stat)


for _rm, _nm, _pick, _stat, _want in (("gym", "Gym Trainer Annette", 0, "ATTACK", 1),
                                      ("gym_2", "Gym Trainer Teresa", 0, "SPEED", -1),
                                      ("gym_3", "Gym Trainer Theodora", 1, "DEFENSE", 1)):
    if getattr(g.current_state, "room", None) != _rm:
        town("BALLONLEA", (20, 22), room=_rm); settle(100)
    t = g.current_state
    ok = talk(t, _nm)
    cur = until(BATTLES, 900)
    check(ok and type(cur).__name__ in BATTLES, f"{_rm}: {_nm} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        cur, _q, _st = turn_quiz(cur, _pick, _stat)
        check(_st == _want, f"{_rm}: Opal's question at the turn's end; {'right' if _want > 0 else 'wrong'} - {_stat} {_want:+d} ({_st})")
        win(cur)
    settle(400)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(g.current_state, "Gym"), "Opal waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(2025, 36), (303, 36), (468, 37), (869, 38)], f"Opal: G.Weezing, Mawile, Togekiss, Alcremie ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    cur, _q, _st = turn_quiz(cur, 1, "SPEED")
    check(_st == 2, f"Opal asks mid-battle: 'The wizard' is right - Speed +2 ({_st})")
    win(cur)
check("FAIRY" in story.badges.get("GALAR", []), f"the Fairy Badge ({story.badges.get('GALAR')})")
settle(200)
t = town("BALLONLEA", (16, 9)); settle(1500)
check(flags.get("gl_bl_ride") and flags.get("gl_hl_opal"), f"Opal flies you to Hammerlocke; Bede, Sonia, Leon, Hop ({said[-2:]})")
shot("p25_hammerlocke")
gs_write_save(2)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
