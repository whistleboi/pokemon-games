# Galar's walked story, part 5 (12-06): batch 9, the post-game - home (Magnolia's Master Ball, Leon's Charmander), the
# Weald's altar (Hop, Sonia, Shielbert), Sonia's lab, the stadiums' Dynamax Pokemon (Turffield, Hulbury, Motostoke; Stow,
# Ballonlea's Bede, Circhester, Hammerlocke), the lab's Multi Battle, the Energy Plant (Shielbert), the roof (Zacian,
# Zamazenta), Hop's last battle; the Battle Tower (Rose Tower's lobby becomes it), Hulbury's deliveries, Marnie. Then
# Sword's side (section 41, from part 4's save on Sword): Sordward, Bea's Conkeldurr, Gordie's Gigalith, Zamazenta maddened,
# Zacian crowned, Hop's Zamazenta.
# Starts from part 4's save (galar_story_4) - galar_story_lib.py says how. New batches go here; keep it under ~90 s.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_5
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
_gs_from = gs_load_save(4)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
flags["move_offer_galar"] = True   # (Mom's call after the title, where to move next: heard - the player stays in Galar)


def calm(key, flag, want_id, catch=False):   # (a stadium's Dynamax Pokemon, or a legend: a battle you can't run from)
    check(talk_ev(g.current_state, key), key)
    b = until(("BossBattle",), 600)
    pid = int(getattr(getattr(b, "opponent_pokemon", None), "id", 0) or 0)
    ok = type(b).__name__ == "BossBattle" and pid == want_id and bool(getattr(b, "no_catch", True)) != catch
    check(ok, f"{key}: {want_id}, {'you may catch it' if catch else 'no catching'} ({type(b).__name__}, {pid})")
    if type(b).__name__ == "BossBattle":
        if catch:   # (the catch itself is the battle's own: here the flag it leaves)
            flags[flag] = True
        else:
            b.trigger_outro(True); b._on_catch_exit()
        settle(300)
    check(flags.get(flag), f"{flag} set")


print("36) home: Magnolia's Master Ball; Leon's Charmander at Hop's")
from src.world import story_events as _se
_hd = next((int(k.split(",")[0]), int(k.split(",")[1])) for k, v in _tm["POSTWICK"]["inside"].items() if v == "home")
t = town("POSTWICK", (_hd[0], _hd[1] + 1))
check(talk_ev(t, "galar_pg_master") and story.inventory.get("MASTER_BALL"), f"Magnolia: a Master Ball ({said[-1:]})")
t = town("POSTWICK", (10, 5), room="hop_2f")
check(talk_ev(t, "galar_pg_charmander") and any(int(getattr(p, "id", 0)) == 4 for p in story.player_team
      + [p for p in story.pc_pokemon if p]), "Leon's present: a Charmander")

print("37) the Weald's altar: Hop; Sonia the Professor; Shielbert takes the shield")
t = walked("SLUMBERING_WEALD", (4, 14), floor=1); settle(200)
check(talk_ev(g.current_state, "galar_pg_hop1"), "Hop at the altar")
got, kind = fight()
check(got[:5] == [832, 823, 871, 143, 845] and len(got) == 6, f"Hop: Dubwool, Corviknight, Pincurchin, Snorlax, Cramorant, starter ({got})")
check(talk_ev(g.current_state, "galar_pg_shielbert_1"), "Sonia; the brothers")
got, kind = fight()
check(got == [865, 437, 870, 601] and flags.get("gl_pg_brother1"), f"Shielbert: Sirfetch'd, Bronzong, Falinks, Klinklang ({got})")

print("38) Sonia's lab; Turffield, Hulbury, Motostoke's Dynamax Pokemon; the brothers' Multi Battle")
t = town("WEDGEHURST", (14, 15), room="lab")
check(talk_ev(t, "galar_pg_lab1"), f"the Power Spot Detector: Turffield ({said[-1:]})")
for _area, _room, _key, _fl, _id in (("TURFFIELD", "stadium", "galar_pg_turffield", "gl_pg_turffield", 763),
                                     ("HULBURY", "stadium", "galar_pg_hulbury", "gl_pg_hulbury", 130),
                                     ("MOTOSTOKE", "stadium", "galar_pg_motostoke", "gl_pg_motostoke", 324)):
    t = town(_area, (12, 20), room=_room)
    calm(_key, _fl, _id)
t = town("WEDGEHURST", (14, 15), room="lab")
check(talk_ev(t, "galar_pg_lab2"), "the brothers at the lab")
got, kind = fight()
check({768, 680, 625, 437, 870, 601} <= set(got) and kind == "DoubleBattleState" and flags.get("gl_pg_lab2"),
      f"a Multi Battle with Hop: Sordward and Shielbert ({got}, {kind})")
shot("p38_lab")

print("39) Stow-on-Side, Ballonlea (Bede), Circhester, Hammerlocke; the Energy Plant; the roof; Hop's last battle")
for _area, _room, _key, _fl, _id in (("STOW_ON_SIDE", "gym_front", "galar_pg_stow", "gl_pg_stow", 477),
                                     ("CIRCHESTER", "gym_front", "galar_pg_circhester", "gl_pg_circhester", 478),
                                     ("HAMMERLOCKE", "stadium", "galar_pg_hammerlocke", "gl_pg_hammerlocke", 612)):
    t = town(_area, (7, 20) if _area == "HAMMERLOCKE" else (12, 20), room=_room)
    calm(_key, _fl, _id)
t = town("BALLONLEA", (12, 20), room="stadium")
check(talk_ev(t, "galar_pg_bede"), "Bede at Ballonlea")
got, kind = fight()
check(got == [303, 282, 2021, 858] and flags.get("gl_pg_ballonlea"), f"Bede: Mawile, Gardevoir, G.Rapidash, Hatterene ({got})")
t = town("HAMMERLOCKE", (7, 10), room="stadium")
check(talk_ev(t, "galar_pg_plant"), "Sonia's Yamper opens the lift")
settle(300)
check(getattr(g.current_state, "room", None) == "energy_plant", f"down to the Energy Plant ({getattr(g.current_state, 'room', None)})")
check(talk_ev(g.current_state, "galar_pg_shielbert_2"), "Shielbert again")
got, kind = fight()
check(got == [865, 437, 870, 601], f"Shielbert, Lv 64 ({got})")
check(talk_ev(g.current_state, "galar_pg_roof"), "up to the roof")
settle(300)
check(getattr(g.current_state, "room", None) == "summit", f"the roof ({getattr(g.current_state, 'room', None)})")
calm("galar_pg_zacian", "gl_pg_mad", 888)
calm("galar_pg_zamazenta", "gl_pg_crowned", 8002, catch=True)
t = town("HAMMERLOCKE", (15, 20), room="summit")
check(talk_ev(t, "galar_pg_piers"), "Piers takes the brothers; Hop calls")
t = walked("SLUMBERING_WEALD", (4, 14), floor=1); settle(200)
check(talk_ev(g.current_state, "galar_pg_hop_final"), "Hop and Zacian at the altar")
got, kind = fight()
check(got[:4] == [832, 143, 871, 823] and got[-1] == 888 and len(got) == 6, f"Hop: ... his starter, Zacian ({got})")
check(flags.get("gl_pg_hop_final"), f"Hop will be a Professor ({said[-1:]})")
shot("p39_hop")

print("40) after it: Marnie in Spikemuth; Hulbury's deliveries; the Battle Tower")
_sc = next((int(k.split(",")[0]), int(k.split(",")[1])) for k, v in _tm["SPIKEMUTH"]["inside"].items() if v == "center")
t = town("SPIKEMUTH", (_sc[0], _sc[1] + 1))
check(talk_ev(t, "galar_pg_marnie"), "Marnie outside the Center")
got, kind = fight()
check(got == [510, 454, 560, 877, 861], f"Marnie: Liepard, Toxicroak, Scrafty, Morpeko, Grimmsnarl ({got})")
for _room, _fl, _gift in (("restaurant", "gl_hb_d1", None), ("house_7", "gl_hb_d1_done", "EXP_CANDY_L"),
                          ("restaurant", "gl_hb_d2", "NUGGET"), ("house_4", "gl_hb_d2_done", None),
                          ("restaurant", "gl_hb_d3", "BIG_NUGGET"), (None, "gl_hb_d3_done", None),
                          ("restaurant", "gl_hb_lucky", "LUCKY_EGG")):
    t = town("HULBURY", (28, 37)) if _room is None else town("HULBURY", (8, 10), room=_room)
    check(talk_ev(t, _fl) and flags.get(_fl) and (not _gift or story.inventory.get(_gift)), f"the deliveries: {_fl} ({said[-1:]})")
t = town("WYNDON", (20, 31), room="plaza")
t._leave("ROOM:rose_lobby"); settle(120)
t = g.current_state
check(getattr(t, "room", None) == "battle_tower", f"Rose Tower's lobby is the Battle Tower now ({getattr(t, 'room', None)})")
check(talk_ev(t, "galar_pg_type_null") and any(int(getattr(p, "id", 0)) == 772 for p in story.player_team
      + [p for p in story.pc_pokemon if p]), "Type: Null")
from src.world import battle_points as _bp
_was = _bp.bp(story)
check(talk(g.current_state, "Receptionist: singles"), "the singles desk")
cur = until(BATTLES, 900)
_fac = (getattr(getattr(cur, "next_state", None) or cur, "facility", None) or {}).get("world")   # (G4 12-14: SwSh's ranked tower)
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(_fac == "galar_tower" and _bp.bp(story) > _was, f"a Battle Tower win: BP ({_fac}, {_was} -> {_bp.bp(story)})")
check("swsh_tower" in _bp.SHOPS and any(o.get("shop") == "swsh_tower" for o in _tm["WYNDON"]["rooms"]["battle_tower"]["people"]
      if isinstance(o, dict)), "the tower's BP shop")
_tms = [p for o in _tm["WYNDON"]["rooms"]["battle_tower"]["people"] for p in (o if isinstance(o, list) else [o])
        if p.get("text") == "Battle Tower: TMs"]
check(len(_tms) == 1 and len(_tms[0]["stock"]) == 10 and "TM161$50000" in _tms[0]["stock"], "the tower's TM seller (Bulbapedia's ten)")
shot("p40_battle_tower")
gs_write_save(5)

if not GS_MAKING:
    print("41) Sword's post-game: Sordward, Bea's and Gordie's stadiums, Zamazenta maddened, Zacian crowned, Hop's Zamazenta")
    from src.world import gym_swaps as _gsw
    gs_load_save(4)
    flags["galar_version"] = "SWORD"; flags["move_offer_galar"] = True
    _gsw.apply(g)
    flags.update({k: True for k in ("gl_pg_master", "gl_pg_charmander", "gl_pg_hop1")})
    t = walked("SLUMBERING_WEALD", (4, 14), floor=1); settle(200)
    check(not talk_ev(g.current_state, "galar_pg_shielbert_1") and talk_ev(g.current_state, "galar_pg_brother1_sw"),
          "Sword: Sonia; the brothers (not Shield's Shielbert)")
    got, kind = fight()
    check(got == [865, 768, 680, 625] and flags.get("gl_pg_brother1"), f"Sordward: Sirfetch'd, Golisopod, Doublade, Bisharp ({got})")
    flags.update({k: True for k in ("gl_pg_lab1", "gl_pg_turffield", "gl_pg_hulbury", "gl_pg_motostoke", "gl_pg_lab2")})
    for _area, _key, _fl, _id in (("STOW_ON_SIDE", "galar_pg_stow_sw", "gl_pg_stow", 534),
                                  ("CIRCHESTER", "galar_pg_circhester_sw", "gl_pg_circhester", 526)):
        t = town(_area, (12, 20), room="gym_front")
        check(getattr(g.current_state, "room", None) == "gym_front_sw", f"{_area}: the Sword hall ({getattr(g.current_state, 'room', None)})")
        calm(_key, _fl, _id)
    flags.update({k: True for k in ("gl_pg_ballonlea", "gl_pg_hammerlocke", "gl_pg_plant")})
    t = town("HAMMERLOCKE", (9, 24), room="energy_plant")
    check(talk_ev(t, "galar_pg_brother2_sw"), "the Energy Plant: Sordward")
    got, kind = fight()
    check(got == [865, 768, 680, 625] and flags.get("gl_pg_brother2"), f"Sordward, Lv 64 ({got})")
    t = town("HAMMERLOCKE", (15, 20), room="summit")
    calm("galar_pg_mad_sw", "gl_pg_mad", 889)
    calm("galar_pg_crowned_sw", "gl_pg_crowned", 8001, catch=True)
    flags["gl_pg_piers"] = True
    t = walked("SLUMBERING_WEALD", (4, 14), floor=1); settle(200)
    check(talk_ev(g.current_state, "galar_pg_hop_final_sw"), "Hop and Zamazenta at the altar")
    got, kind = fight()
    check(got[-1] == 889 and len(got) == 6 and flags.get("gl_pg_hop_final"), f"Hop's last team ends with Zamazenta ({got})")
    print(f"##### {len(fails)} failures")
