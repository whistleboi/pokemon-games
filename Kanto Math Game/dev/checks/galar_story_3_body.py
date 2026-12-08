# Galar's walked story, part 3 (Checks 12-06): batch 7 - Route 7 (Hop on the bridge), Route 8, Steamdrift Way,
# Circhester (Hop, Melony's Gym, the restaurant, the Hero's Bath, Hop), Route 9 (Team Yell, the bike's water mode),
# Outer Spikemuth (Marnie), Spikemuth (the street Gym, Piers), Leon. Starts from part 2's save (galar_story_2) -
# galar_story_lib.py says how. Writes the save part 4 (galar_story_4) starts from.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_3
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
_gs_from = gs_load_save(2)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
_pools = g.loader.area_data["STORY_PROGRESSION"]   # (part 1's, used below)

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
_ca = ci["rooms"]["gym"]["art"]   # (12-07, Jordan: build the pitfalls - Shield's own holes, hidden; fall, and back to that field's start)
_pits = [(x, y) for y, row in enumerate(_ca) for x, c in enumerate(row) if c == "m"]
_pit = next(((x, y) for x, y in _pits if 74 <= y <= 109 and _ca[y + 1][x] == "."), None)
check(len(_pits) >= 40 and _pit, f"Shield's pitfalls in the hall ({len(_pits)}; one in the second field: {_pit})")
if _pit:
    t = town("CIRCHESTER", (_pit[0], _pit[1] + 1), room="gym"); settle(100)
    g.current_state.step(0, -1); settle(200)
    check(tuple(g.current_state.player) == (12, 109) and any("pitfall" in str(l) for l in said[-3:]),
          f"step on one: you fall, and climb back to the second field's start ({tuple(g.current_state.player)}, {said[-2:]})")
t = town("CIRCHESTER", (12, 6), room="gym"); settle(500)
t = g.current_state
check(getattr(t, "room", None) == "gym_pitch", f"the fields' end: on to the pitch ({getattr(t, 'room', None)}, {said[-1:]})")
check(talk(t, "Gym"), "Melony waits at the centre circle")
settle(200)
if hasattr(g.current_state, "on_done"):
    g.current_state.on_done(True)
cur = until(BATTLES, 900)
check(team_of(cur) == [(873, 40), (2035, 40), (875, 41), (131, 42)], f"Melony: Frosmoth, G.Darmanitan, Eiscue, Lapras ({team_of(cur)})")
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
gs_write_save(3)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
