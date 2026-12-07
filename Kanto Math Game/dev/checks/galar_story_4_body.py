# Galar's walked story, part 4 (12-06): batch 8 - Route 7's east (Hop at the tunnel), Hammerlocke (Magnolia, Raihan's Vault
# of Double Battles, Raihan's doubles, Sonia's coat), Route 10, Wyndon (the semi-finals: Marnie, Hop; the monorail key: Eric
# three times; Rose Tower: Elijah, three Multi Battles with Hop, Oleana), the finals (Bede, Nessa, Allister, Raihan), the
# Darkest Day (Postwick, the Weald's shrine, the Energy Plant: Rose; Eternatus twice, the catch), Leon. Starts from part 3's
# save (galar_story_3) - galar_story_lib.py says how. New batches go here; keep it under ~90 s (then a part 5).
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_4
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
_gs_from = gs_load_save(3)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
_pools = g.loader.area_data["STORY_PROGRESSION"]
r7 = _tm["GALAR_ROUTE_7"]

print("30) Route 7's east (Hop at the tunnel); Hammerlocke: Magnolia, Raihan's Vault (three Double Battles), Raihan's doubles")


def talk_ev(st, key):   # (the person whose option is story_events[key], shown now; on a route, its figure)
    if not hasattr(st, "people"):
        m = next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)
                  and key in (m.payload.get("_from_event"), (m.payload.get("event") or {}).get("flag"))), None)
        if m is None:
            return False
        said.clear(); st._use_figure(m); settle(80)
        return True
    spot = next((k for k, o in st.people.items() for c in _opts(o)
                 if isinstance(c, dict) and key in (c.get("_from_event"), (c.get("event") or {}).get("flag")) and st._shown(c)), None)
    if spot is None:
        return False
    said.clear(); st._talk(spot); settle(80)
    return True


def fight(want=None, n=900):   # (the battle that's starting: its team's ids, then won)
    cur = until(BATTLES, n)
    got = [p for p, _l in team_of(cur)]
    kind = type(getattr(cur, "next_state", None) or cur).__name__
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return got, kind


_t7 = next((x, y) for y, row in enumerate(r7["art"]) for x, c in enumerate(row) if c == "t")
t = walked("GALAR_ROUTE_7", (_t7[0] - 2, _t7[1])); settle(400)
check(flags.get("gl_r7_hop2"), f"Hop at the Route 9 Tunnel's mouth, then off ({said[-1:]})")
t = town("HAMMERLOCKE", (85, 42)); settle(1200)
check(flags.get("gl_hl_magnolia"), f"Magnolia at the stadium: the red lights, the Darkest Day ({said[-1:]})")
t = town("HAMMERLOCKE", (5, 18), room="stadium")
check(talk(t, "Receptionist"), "the stadium desk: Raihan's Gym")
settle(300)
check(getattr(g.current_state, "room", None) == "gym", f"into the Vault ({getattr(g.current_state, 'room', None)})")
for _nm, _want in (("Gym Trainer Sebastian", [279, 705]), ("Gym Trainer Camilla", [38, 776]), ("Gym Trainer Aria", [460, 783])):
    check(talk(g.current_state, _nm), f"{_nm} in the Vault")
    got, kind = fight()
    check(got == _want and kind == "DoubleBattleState", f"{_nm}: a Double Battle ({got}, {kind})")
t = town("HAMMERLOCKE", (9, 6), room="gym"); settle(600)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"the Vault cleared: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Raihan on the pitch")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
got, kind = fight()
check(got == [526, 330, 844, 884] and kind == "DoubleBattleState", f"Raihan, two at a time: Gigalith, Flygon, Sandaconda, Duraludon ({got}, {kind})")
check("DRAGON" in story.badges.get("GALAR", []) and story.inventory.get("TM222"), f"the Dragon Badge; TM99 Breaking Swipe ({story.badges.get('GALAR')})")
shot("p30_raihan")
t = town("HAMMERLOCKE", (85, 42)); settle(1200)
check(flags.get("gl_hl_coat"), f"Magnolia gives Sonia her lab coat ({said[-1:]})")
t = town("HAMMERLOCKE", (12, 8), room="station")
check(talk(t, "Station staff"), "the train north")
settle(400)
check(flags.get("gl_r10_in") and story.current_area_key == "GALAR_ROUTE_10", f"off at White Hill Station ({story.current_area_key})")

print("31) Route 10 (snow): Hop runs ahead; Shield's trainers; on to Wyndon")
r10, wy = _tm["GALAR_ROUTE_10"], _tm["WYNDON"]
check(r10["exits"].get("k") == "WYNDON" and wy["exits"].get("j") == "GALAR_ROUTE_10" and r10.get("weather") == "SNOW"
      and set(r10["trainer_spots"]) <= {t_["name"] for t_ in _pools["GALAR_ROUTE_10"]["trainer_pool"]}
      and any(t_.get("double") for t_ in _pools["GALAR_ROUTE_10"]["trainer_pool"])
      and _pools["HAMMERLOCKE"]["gym"]["leader"].get("battle_options") == {"double": True},
      "Route 10 - Wyndon; snow; its trainers (the Interviewers two at a time); Raihan's Gym is doubles")
t = walked("GALAR_ROUTE_10", (27, 118)); settle(400)
check(flags.get("gl_r10_hop"), f"Hop: race you to Wyndon ({said[-1:]})")
shot("p31_route10")

print("32) Wyndon Stadium: the semi-finals (Marnie, Hop); Leon; the hotel")
t = town("WYNDON", (15, 7), room="stadium")
check(talk_ev(t, "galar_wy_semis"), "the desk: the semi-finals")
settle(300)
check(getattr(g.current_state, "room", None) == "locker", f"the locker room ({getattr(g.current_state, 'room', None)})")
check(talk_ev(g.current_state, "galar_wy_to_pitch"), "out to the pitch")
settle(300)
check(talk_ev(g.current_state, "galar_wy_marnie"), "Marnie on the pitch")
got, kind = fight()
check(got == [510, 454, 560, 877, 861], f"Marnie: Liepard, Toxicroak, Scrafty, Morpeko, Grimmsnarl ({got})")
check(talk_ev(g.current_state, "galar_wy_hop"), "Hop next")
got, kind = fight()
check(got[:4] == [832, 823, 871, 143] and len(got) == 5, f"Hop: Dubwool, Corviknight, Pincurchin, Snorlax, his starter ({got})")
check(talk_ev(g.current_state, "galar_wy_after_semis"), "Leon after the semis")
settle(600)
check(flags.get("gl_wy_dinner") and getattr(g.current_state, "room", "x") is None, f"dinner; Leon's off to Rose Tower ({said[-1:]})")
shot("p32_semis")

print("33) the monorail key: Piers, Oleana, Macro Cosmos's Eric three times; Rose Tower (Elijah, three Multi Battles with Hop,"
      " Oleana); the Chairman")
t = g.current_state
check(talk_ev(t, "galar_wy_oleana"), "Piers outside the hotel")
settle(300)
check(flags.get("gl_wy_oleana"), f"Oleana: only a key opens the monorail ({said[-1:]})")
for _i, _want in enumerate(([2019, 632], [303, 530], [597, 208]), 1):
    check(talk_ev(g.current_state, "galar_wy_eric_%d" % _i), f"Eric, time {_i}")
    got, kind = fight()
    check(got == _want and flags.get("gl_wy_eric_%d" % _i), f"Eric {_i}: {_want} ({got})")
t = town("WYNDON", (12, 10), room="station"); settle(900)
check(flags.get("gl_wy_key"), f"Piers sings; the key ({said[-1:]})")
t = g.current_state
check(talk_ev(t, "galar_wy_monorail"), "the monorail")
settle(300)
check(getattr(g.current_state, "room", None) == "plaza", f"up to Rose Tower's plaza ({getattr(g.current_state, 'room', None)})")
t = town("WYNDON", (21, 8), room="rose_lobby")
check(talk_ev(t, "galar_rt_elijah"), "Elijah in the lobby")
got, kind = fight()
check(got == [632], f"Elijah: Durant ({got})")
check(talk_ev(g.current_state, "galar_rt_up"), "the lift")
settle(300)
check(getattr(g.current_state, "room", None) == "rose_office", f"the lift rides up ({getattr(g.current_state, 'room', None)})")
for _i, _ab in enumerate(((878, 437), (600, 303), (208, 2038)), 1):
    check(talk_ev(g.current_state, "gl_rt_multi_%d" % _i), f"Multi Battle {_i}")
    cur = until(BATTLES, 900)
    _b = getattr(cur, "next_state", None) or cur
    _pt = getattr(_b, "partner_team", None) or getattr(_b, "ally_team", None)
    got, kind = fight()
    check(set(_ab) <= set(got) and kind == "DoubleBattleState" and flags.get("gl_rt_multi_%d" % _i), f"Multi {_i} with Hop: {_ab} ({got}, {kind})")
check(talk_ev(g.current_state, "galar_rt_top"), "the lift to the top")
settle(300)
check(talk_ev(g.current_state, "galar_rt_oleana"), "Oleana at the top")
got, kind = fight()
check(got == [478, 763, 758, 350, 569], f"Oleana: Froslass, Tsareena, Salazzle, Milotic, Garbodor ({got})")
check(talk_ev(g.current_state, "galar_rt_rose"), "Rose and Leon")
settle(600)
check(flags.get("gl_rt_done") and getattr(g.current_state, "room", None) == "hotel", f"after the final, says Leon; back to the hotel ({said[-1:]})")
shot("p33_rose_tower")

print("34) the finals: Bede, Nessa, Allister, Raihan; Rose's Darkest Day")
check(talk_ev(g.current_state, "galar_wy_finals"), "the morning of the finals")
settle(300)
check(talk_ev(g.current_state, "galar_wy_to_pitch"), "the locker room: out to the pitch")
settle(300)
for _key, _fl, _want in (("galar_wy_bede", "defeated_bede_finals", [303, 282, 2021, 858]),
                         ("galar_wy_nessa", "defeated_nessa_finals", [768, 279, 847, 119, 834]),
                         ("galar_wy_allister", "defeated_allister_finals", [477, 609, 864, 855, 94]),
                         ("galar_wy_raihan", "defeated_raihan_finals", [324, 706, 776, 330, 884])):
    check(talk_ev(g.current_state, _key), _key)
    got, kind = fight()
    check(got == _want and flags.get(_fl), f"{_key[9:]}: {_want} ({got})")
check(talk_ev(g.current_state, "galar_wy_darkest"), "Leon: the Championship Match")
settle(1200)
check(flags.get("gl_wy_darkest") and flags.get("gl_pw_sonia"), f"the Darkest Day; home to Postwick: Mum and Sonia ({said[-1:]})")
shot("p34_finals")

print("35) the Weald's shrine (the Rusted Shield); Hammerlocke's Energy Plant (Rose); Eternatus, twice; the catch; Leon")
t = walked("SLUMBERING_WEALD", (3, 18), floor=1); settle(900)
check(flags.get("gl_wd_dogs"), f"two Pokemon in the fog ({said[-1:]})")
t = g.current_state
check(talk_ev(t, "galar_wd_rusted"), "the altar")
settle(1200)
check(flags.get("gl_wd_rusted") and story.inventory.get("RUSTED_SHIELD") and flags.get("gl_hl_plant"),
      f"the Rusted Shield; the taxi to Hammerlocke; Raihan and Oleana ({said[-1:]})")
check(getattr(g.current_state, "room", None) == "energy_plant", f"down to the Energy Plant ({getattr(g.current_state, 'room', None)})")
check(talk_ev(g.current_state, "galar_ep_rose"), "Chairman Rose")
got, kind = fight()
check(got == [589, 598, 863, 601, 879], f"Rose: Escavalier, Ferrothorn, Perrserker, Klinklang, Copperajah ({got})")
check(talk_ev(g.current_state, "galar_ep_lift"), "the lift to the roof")
settle(300)
check(getattr(g.current_state, "room", None) == "summit", f"the roof ({getattr(g.current_state, 'room', None)})")
for _key, _fl, _id in (("galar_eternatus_1", "gl_eternatus_1", 890), ("galar_eternatus_2", "gl_eternatus_2", 8003)):
    check(talk_ev(g.current_state, _key), _key)
    b = until(("BossBattle",), 600)
    ok = type(b).__name__ == "BossBattle" and getattr(b, "no_catch", False) and int(b.opponent_pokemon.level) == 60
    check(ok, f"{_key}: a battle you can't run from or catch in ({type(b).__name__}, {getattr(getattr(b, 'opponent_pokemon', None), 'id', None)})")
    if type(b).__name__ == "BossBattle":
        b.trigger_outro(True); b._on_catch_exit(); settle(300)
    check(flags.get(_fl), f"{_fl} set")
check(talk_ev(g.current_state, "galar_eternatus_catch"), "Eternatus, worn out")
settle(600)
_mons = [int(getattr(p, "id", 0)) for p in list(story.player_team) + [p for p in story.pc_pokemon if p]]
check(flags.get("gl_eternatus") and 890 in _mons, f"Eternatus caught; three days on, at the hotel ({said[-1:]})")
check(talk_ev(g.current_state, "galar_wy_champ_day"), "Hop: Leon's waiting")
settle(200)
t = town("WYNDON", (15, 7), room="stadium")
check(talk_ev(t, "galar_wy_to_final"), "the desk: the Championship Match")
settle(300)
check(talk_ev(g.current_state, "galar_wy_leon"), "Leon on the pitch")
got, kind = fight()
check(got[:3] == [681, 887, 612] and got[-1] == 6 and len(got) == 6, f"Leon: Aegislash, Dragapult, Haxorus ... Charizard ({got})")
settle(600)
check(flags.get("beat_galar_champion"), f"the new Champion ({type(g.current_state).__name__})")
shot("p35_champion")
gs_write_save(4)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
