# Hoenn's played checks (11-24, Dev Map clean-hoenn-hoenn-played; Johto's johto_played made Hoenn's): what the other Hoenn
# suites only read or win the quick way, played as a player would, battles fought turn by turn (the first move, the right
# answer to each sum: kanto_maps' _fight), on the walked maps.
#   1. a Hoenn save made by an earlier run of the story (hoenn_playthrough's own save, the game's save data) loads on the
#      walked map where it was saved (Jordan has no Hoenn save of his own yet)
#   2. every Gym: walked into, its Leader's game won, then the Leader fought turn by turn: the badge and the Leader's own TM
#   3. the Elite Four and Steven, room by room
#   4. after the title: the League rematch (ORAS's rematch teams; ORAS has no Gym Leader rematches)
#   4b. G3 (12-13): trainers' own moves / held items / levels, ORAS's rematch teams, Match Call, Emerald's Leader rematches
#   4c. G5 (12-13): Emerald's ash and fog, the Soot Sack and the Glass Workshop's flutes for ash
#   4d. G5b (12-14): Rydel's Mach and Acro Bikes, his swap, what each rides over
#   5. Emerald's own music (assets/audio/music/hoenn, kanto_handoff/hoenn_rom_tools/hmusic.py; Dev Map clean-hoenn-music):
#      each place's theme, its rooms', the battles
#        bash dev/checks/run.sh hoenn_played
import json, os, copy, glob
_hg = open("dev/checks/hoenn_gates_body.py", encoding="utf-8").read()
exec(_hg[_hg.index("import json"):_hg.index("def g01():")])   # (a Hoenn game, Omega Ruby; at(step): the story just before / after a step)
_km = open("dev/checks/kanto_maps_body.py", encoding="utf-8").read()
exec(_km[_km.index("def _fight(b, n=8000):"):_km.index("# ---- the Hall of Fame")])   # (a battle fought as a player would)
import pygame
from src.states.overworld.gym_lobby import GymLobbyState
from src.minigames.base import Minigame as _MG
from src.pokemon.data import Pokemon

FOUGHT = []


def _fight_out(b):
    """One trainer battle, fought turn by turn (a fainted Pokemon swapped for the next): what was fought, its levels."""
    name = getattr(b, "trainer_name", None) or getattr(b, "trainer_class", "?")
    lv = [getattr(p, "level", None) for p in (getattr(b, "opponent_team", None) or [])]
    ids = [getattr(p, "id", None) for p in (getattr(b, "opponent_team", None) or [])]
    FOUGHT.append((name, lv, ids))
    for _round in range(8):
        _fight(b)
        st = g.current_state
        if type(st).__name__ == "PokemonPartyMenuState" and getattr(st, "context", None) == "forced_switch":
            nxt = next((i for i, p in enumerate(story.player_team) if p and getattr(p, "current_hp", 0) > 0 and p is not getattr(b, "player_pokemon", None)), None)
            if nxt is None:
                break
            st.on_select(nxt)
            if g.current_state is not b:
                g.change_state(b)
            continue
        break
    if g.current_state is b:   # (it didn't finish: say so, then end it)
        FOUGHT[-1] = (name + " (UNFINISHED)", lv, ids)
        b.player_won = True
        b.exit_battle()


def drive(limit=6000):
    """Play on as a player would - each battle fought turn by turn, a Leader's game won, every line tapped - till you're
    back on the walked map with nothing happening."""
    quiet = 0
    for _ in range(limit):
        st = g.current_state
        if isinstance(st, TrainerBattleState):
            _fight_out(st)
            continue
        if isinstance(st, _MG) and not getattr(st, "done", False):
            st.on_done(True)
            continue
        if isinstance(st, GymLobbyState):
            if st.is_cleared or not st.next_opponent:
                st.exit_gym()
                continue
            st.challenge_gym()
            if g.current_state is st:
                st.exit_gym()
            continue
        if getattr(st, "npc_active", False):   # (a walked map's own text box: tap it on)
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            st.update(); st.draw()
            quiet = 0
            continue
        if _is_map(st) and _settled():
            quiet += 1
            if quiet > 240:   # (the map's been quiet a while: whatever was coming - a battle after its intro - has been and gone)
                return st
        else:
            quiet = 0
        if getattr(getattr(st, "dialogue_box", None), "visible", False):
            st.dialogue_box.advance()
        elif hasattr(st, "handle_events") and not _is_map(st):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        st.update()
        st.draw()
    return g.current_state


def ace():
    a = Pokemon(g.loader.fetch_specific(150), g.assets, size_mult=2.5)
    a.level = 100
    a.moves = ["ICE-BEAM", "PSYCHIC", "THUNDERBOLT", "FLAMETHROWER"]
    if hasattr(a, "recalculate_stats"):
        a.recalculate_stats()
    a.heal_full()
    return a


def tm_moves():
    return {k: q for k, q in story.inventory.items() if str(k).startswith("TM") and q}


# ================================================================================ 1. a saved game
print("1) a Hoenn save made by an earlier run of the story loads on the walked map where it was saved")
_saves = sorted(glob.glob(os.path.join("dev", "checks", "out", "hoenn_playthrough_saves", "hoenn_m1[0-9].json")))
_new_game, _story0 = copy.deepcopy(g.data.data), g.story_manager
if not _saves:
    print("   --   no saved game yet (bash dev/checks/run.sh hoenn_playthrough makes them)")
for _p in _saves[:1]:
    _sv = json.load(open(_p, encoding="utf-8"))
    g.data.data = copy.deepcopy(_sv["data"])
    try:
        ok = g.load_game_data()
        story = g.story_manager
        st = settle()
        check(ok and _is_map(st) and story.current_area_key == _sv["data"]["story"].get("current_area_key") and story.player_team,
              f"{os.path.basename(_p)} (saved at {_sv.get('commit')}): Continue lands on the walked map where it was saved "
              f"({story.current_area_key}, {type(st).__name__}, {len(story.player_team)} in the party, {len(story.badges.get('HOENN', []))} badges)")
    except Exception as ex:
        import traceback
        check(False, f"{os.path.basename(_p)}: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
g.data.data = _new_game
g.story_manager = story = _story0
g.dungeon_routes = True
g.walk_towns = True

# ================================================================================ 1b. older saves, kept frozen
# (Region Checklist "old saves loaded in a check", 11-29: part 1's saves are remade by every playthrough run, so they are
#  never old. These three are copies of that run's saves from main ec4f4f0d5 (11-25), before the Frontier rebuild, the
#  Team Hideout's per-version items and Wallace's sail way-points; kept in dev/checks/old_saves/hoenn, never remade.
#  Jordan has no Hoenn save of his own yet. Early (1 badge), middle (5) and late (Victory Road, 8 badges).)
print("1b) older Hoenn saves (frozen copies from main ec4f4f0d5, 11-25) load and play on")
_new_game, _story0 = copy.deepcopy(g.data.data), g.story_manager
_old = sorted(glob.glob(os.path.join("dev", "checks", "old_saves", "hoenn", "hoenn_m*.json")))
check(len(_old) >= 3, f"the frozen old saves are there ({len(_old)})")
_ems = {}
exec(open("dev/builders/town_maps/emerald.py", encoding="utf-8").read(), _ems)
_hkeys = set(_ems["HOENN"])
for _p in _old:
    _sv = json.load(open(_p, encoding="utf-8"))
    g.data.data = copy.deepcopy(_sv["data"])
    _nm = os.path.basename(_p)
    try:
        ok = g.load_game_data()
        story = g.story_manager
        st = settle()
        check(ok and _is_map(st) and story.current_area_key == _sv["data"]["story"].get("current_area_key") and story.player_team,
              f"{_nm}: Continue lands on the walked map where it was saved ({story.current_area_key}, {type(st).__name__}, "
              f"{len(story.player_team)} in the party, {len(story.badges.get('HOENN', []))} badges)")
        for _ in range(60):   # (plays on: a second of the map running and drawn)
            g.current_state.update(); g.current_state.draw()
        check(_is_map(g.current_state), f"...the map runs on ({type(g.current_state).__name__})")
        g.data.save = lambda *a, **k: None
        exec(open("dev/checks/reach_lib.py", encoding="utf-8").read())
        _had = {k[8:] for k, v in story.story_flags.items() if k.startswith("visited_") and v and k[8:] in _hkeys}
        _seen, _gyms = reach(story.current_area_key)
        _lost = sorted(_had - set(_seen))
        check(_had and not _lost, f"...every Hoenn place it had been to is still reachable through today's gates ({len(_had)} visited; cut off: {_lost})")
    except Exception as ex:
        import traceback
        check(False, f"{_nm}: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
g.data.data = _new_game
g.story_manager = story = _story0
g.dungeon_routes = True
g.walk_towns = True

# ================================================================================ 2. the Gyms
print("\n2) every Gym: walked in, its Leader's game won, then the Leader fought turn by turn (the badge and the Leader's own TM)")
from src import minigames as _mg
GYMS = [("RUSTBORO_CITY", "HOENN_ROUTE_104", "stone", "STONE"), ("DEWFORD_TOWN", "HOENN_ROUTE_106", "knuckle", "KNUCKLE"),
        ("MAUVILLE_CITY", "HOENN_ROUTE_110", "dynamo", "DYNAMO"), ("LAVARIDGE_TOWN", "HOENN_JAGGED_PASS", "heat", "HEAT"),
        ("PETALBURG_CITY", "HOENN_ROUTE_102", "balance", "BALANCE"), ("FORTREE_CITY", "HOENN_ROUTE_119", "feather", "FEATHER"),
        ("MOSSDEEP_CITY", "HOENN_ROUTE_124", "mind", "MIND"), ("SOOTOPOLIS_CITY", "SOOTOPOLIS_CITY", "rain", "RAIN")]
for _town, _came, _step, _b in GYMS:
    at(_step)
    story.story_flags.pop(_mg.done_flag(_town), None)
    story.player_team = [ace(), ace()]
    _ld = _area[_town]["gym"]["leader"]
    _tm = next((k for k in (_ld.get("rewards") or {}) if str(k).startswith("TM")), None)
    _tms0 = tm_moves()
    FOUGHT.clear()
    try:
        st = open_map(_town, _came)
        _rooms = [r for r in (st.town_map.get("rooms") or {}) if r.startswith("gym")]
        st._go(_rooms[-1] if _rooms else "gym", "")
        frames(2)
        g.transitioning = False
        st.start_gym_battle()
        drive()
    except Exception as ex:
        import traceback
        check(False, f"{_town}: crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
        continue
    _got = {k: q for k, q in tm_moves().items() if q > _tms0.get(k, 0)}
    _lead = [f for f in FOUGHT if str(f[0]).startswith(_ld["name"])]
    check(bool(_lead) and not any(str(f[0]).endswith("(UNFINISHED)") for f in FOUGHT) and _b in story.badges.get("HOENN", [])
          and (not _tm or _tm in _got),
          f"{_town}: {_ld['name']} fought turn by turn ({[(f[0], f[1]) for f in FOUGHT][-2:]}): "
          f"{'the ' + _b.title() + ' Badge' if _b in story.badges.get('HOENN', []) else 'NO badge'} and {sorted(_got) or 'no TM'} (wants {_tm})")
    g.gym_room_return = None

# ================================================================================ 3. the Elite Four and Steven
print("\n3) the Elite Four and Steven, room by room (battles fought turn by turn)")
LEAGUE = (("league_sidney", "Sidney"), ("league_phoebe", "Phoebe"), ("league_glacia", "Glacia"), ("league_drake", "Drake"),
          ("league_champion", "Steven"))


def league_round():
    out = []
    for _i, (_room, _who) in enumerate(LEAGUE, 1):
        st = open_map("EVER_GRANDE_CITY", "HOENN_VICTORY_ROAD")
        st._go(_room, "")
        frames(2)
        for _p in story.player_team:
            _p.heal_full()
        FOUGHT.clear()
        _o = next((v for v in st.people.values() if isinstance(v, dict) and v.get("text") == _who), None)
        if _o is None:
            out.append((_who + f" (not in {_room})", None, None, False))
            break
        g.transitioning = False
        st._get_callback_for_option(_o)()
        drive()
        g.gym_room_return = None
        _won = story.story_flags.get("beat_hoenn_champion" if _i == 5 else f"league_won_EVER_GRANDE_CITY_{_i}")
        out.append((FOUGHT[0] if FOUGHT else (_who, None, None)) + (_won,))
    return out


at("league")
story.player_team = [ace(), ace()]
story.story_flags["gym_progress_EVER_GRANDE_CITY"] = 0
for _k in [k for k in story.story_flags if k.startswith("league_won_EVER_GRANDE_CITY")] + ["beat_hoenn_champion", "beat_hoenn_elite_four"]:
    story.story_flags.pop(_k, None)
_l = league_round()
for (_room, _who), _r in zip(LEAGUE, _l):
    check(_r[1] is not None and not str(_r[0]).endswith("(UNFINISHED)") and _r[-1],
          f"{_who}: fought turn by turn and beaten ({_r[0]}, {_r[1]}; won: {_r[-1]})")
check(story.story_flags.get("beat_hoenn_champion") and len(_l) == 5, "...the title: the Elite Four and Steven beaten")

# ================================================================================ 4. the League rematch
print("\n4) after the title: the League rematch (ORAS's rematch teams; ORAS has no Gym Leader rematches)")
at("champion", also=True)
story.player_team = [ace() for _ in range(6)]   # (a full six: three sometimes lost to Glacia's Lv 72-74 rematch team, 11-24)
_league = _area["EVER_GRANDE_CITY"]["gym"]
_want = [t.get("rematch") for t in _league.get("trainers", [])] + [_league["leader"].get("rematch")]
story.story_flags["gym_progress_EVER_GRANDE_CITY"] = 0
for _k in [k for k in story.story_flags if k.startswith("league_won_EVER_GRANDE_CITY")]:
    story.story_flags.pop(_k, None)
_rm = league_round()
_match = [bool(w) and r[2] == w.get("team") and r[1] == [max(70, int(x)) for x in w.get("levels")] for r, w in zip(_rm, _want)]
check(len(_rm) == 5 and all(_match) and not any(str(r[0]).endswith("(UNFINISHED)") for r in _rm),
      f"the League rematch: all five fought again with ORAS's rematch teams, every Pokemon at least Lv 70 (Jordan's League rematch rule) "
      f"({[(r[0], r[1]) for r in _rm]}; as the data: {_match})")

# ================================================================================ 4b. G3: trainers as Omega Ruby has them
# (12-13, Jordan's cards; kanto_handoff/hoenn_rom_tools/h_g3_trainers.py from the Omega Ruby file: set moves and held items,
#  levels for every trainer, ORAS's rematch teams, Emerald's Leader rematches; Match Call on the PokeNav, src/world/phone.py)
print("\n4b) G3: trainers' own moves and held items, levels, ORAS's rematch teams, Emerald's Leader rematches, Match Call")
from src.pokemon import forms as _forms
from src.world import phone as _phone, vs_seeker as _vsk
_rox = _area["RUSTBORO_CITY"]["gym"]["leader"]
_rt = [Pokemon(g.loader.fetch_specific(i), g.assets) for i in _rox["team"]]
_forms.mark_trainer_team(_rt, _rox)
check([getattr(p, "preset_moves", None) for p in _rt] == [["TACKLE", "DEFENSE-CURL", "ROCK-TOMB"], ["TACKLE", "HARDEN", "ROCK-TOMB"]],
      f"Roxanne's Geodude and Nosepass have Omega Ruby's own moves ({[getattr(p, 'preset_moves', None) for p in _rt]})")
_mig = next(t for t in _area["HOENN_ROUTE_103"]["trainer_pool"] if "Miguel" in str(t.get("name")))
_mt = [Pokemon(g.loader.fetch_specific(i), g.assets) for i in _mig["team"]]
_forms.mark_trainer_team(_mt, _mig)
check([getattr(p, "held_item", None) for p in _mt] == ["ORAN_BERRY"], f"Poke Fan Miguel's Skitty holds its Oran Berry ({[getattr(p, 'held_item', None) for p in _mt]})")
_nolv = [(k, t.get("name")) for k, a in _area.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "HOENN"
         for t in a.get("trainer_pool") or [] if isinstance(t, dict) and t.get("team") and not t.get("levels")
         and not t.get("levels_by_version") and not t.get("team_by_version") and not t.get("party_level") and not t.get("facility")]   # (party_level: the Trainer Hill's, at your team's level as Emerald)
check(len(_nolv) <= 1, f"every Hoenn trainer has set levels (was 41 on the area's level; left: {_nolv})")
_sid = _area["EVER_GRANDE_CITY"]["gym"]["trainers"][0]["rematch"]
check(_sid["team"][0] == 560 and _sid.get("movesets", {}).get("560"), f"Sidney's second round: ORAS's Scrafty, with its moves ({_sid['team']})")
_amy = next(t for t in _area["HOENN_ROUTE_103"]["trainer_pool"] if "Amy & Liv" in str(t.get("name")))
_ar = _amy.get("rematch") or {}
check(_ar.get("source") == "ORAS" and [max(x["levels"]) for x in _ar.get("tiers", [])] == [26, 33, 40, 50]
      and [x.get("unlock") for x in _ar["tiers"]] == ["badge:HEAT", "badge:FEATHER", "badge:MIND", "beat_hoenn_champion"],
      f"Twins Amy & Liv: ORAS's four rematch teams (Lv 26/33/40/50), each from a badge on ({[x.get('unlock') for x in _ar.get('tiers', [])]})")
_nrm = sum(1 for a in _area.values() if isinstance(a, dict) for t in a.get("trainer_pool") or []
           if isinstance(t, dict) and (t.get("rematch") or {}).get("source") == "ORAS")
check(_nrm >= 39, f"ORAS's rematch teams in place of Emerald's ({_nrm} trainers)")
# Match Call: a rematch trainer beaten with the PokeNav asks for your number; once a team is ready it calls; met again, it
# battles with that team and its own moves
_ai = _area["HOENN_ROUTE_103"]["trainer_pool"].index(_amy)
story.inventory["POKE_NAV"] = 1
story.story_flags.pop("phone_contacts", None)
story.mark_trainer_defeated("HOENN_ROUTE_103", _ai)
_reg = _phone.register_after_win(g, "HOENN_ROUTE_103", _amy)
check(_reg and "Match Call" in _reg[-1], f"beaten with the PokeNav, Amy & Liv register in Match Call ({_reg})")
_calls = [c for c in _phone.STORY_CALLS if c[0] == "HOENN"]
for _c in _calls:   # (rung already as the maps were walked above, with the PokeNav: again, in order)
    story.story_flags.pop(_c[2], None)
_first = _phone.ring(g, "HOENN_ROUTE_103")
check(_first and "Match Call" in _first[0] and _first[1].startswith("Mom:") and len(_calls) >= 4,
      f"Hoenn's story calls ring on the PokeNav, Mom's first ({_first[1:2]}; {len(_calls)} calls)")
for _c in _calls:
    story.story_flags[_c[2]] = True
_ring = _phone.ring(g, "HOENN_ROUTE_103")
check(_ring and "Match Call" in _ring[0] and "Amy" in " ".join(_ring), f"...and call when a team is ready (after the title: {_ring[:2]})")
_ri = _phone.rematch_info(g, "HOENN_ROUTE_103", _ai, _amy)
check(_ri.get("levels") == _ar["tiers"][-1]["levels"] and _ri.get("team") == _ar["tiers"][-1]["team"],
      f"...met again, they battle with their best ready team ({_ri.get('team')} Lv {_ri.get('levels')})")
_lc = _phone.ring(g, "HOENN_ROUTE_103")
check(_lc and "Gym" in " ".join(_lc), f"...and the Gym Leaders call for their rematches ({_lc[1:2]})")
# Emerald's Leader rematch: Roxanne in her room, a double battle with her first rematch team, then her second next time
_rr = _rox["rematch"]
check(_rr.get("source") == "Emerald" and len(_rr["tiers"]) == 4 and all(t.get("double") for t in _rr["tiers"]),
      f"Roxanne has Emerald's four rematch teams, double battles ({[max(t['levels']) for t in _rr['tiers']]})")
for _n in range(2):
    story.player_team = [ace() for _ in range(6)]
    FOUGHT.clear()
    try:
        st = open_map("RUSTBORO_CITY", "HOENN_ROUTE_104")
        _rooms = [r for r in (st.town_map.get("rooms") or {}) if r.startswith("gym")]
        st._go(_rooms[-1] if _rooms else "gym", "")
        frames(2)
        g.transitioning = False
        st.start_gym_battle()
        drive()
    except Exception as ex:
        import traceback
        check(False, f"Roxanne's rematch {_n + 1}: crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
        break
    _f = next((f for f in FOUGHT if str(f[0]).startswith("Roxanne")), None)
    check(_f and _f[2] == _rr["tiers"][_n]["team"] and story.story_flags.get(f"leader_rematch_won_RUSTBORO_CITY_{_n}"),
          f"Roxanne's rematch {_n + 1}: Emerald's team {_rr['tiers'][_n]['team']} fought and beaten ({_f})")
    g.gym_room_return = None

print("\n4c) G5: Emerald's ash and fog (its map headers); the Soot Sack and the Glass Workshop's flutes for ash")
from src.world import weather_fx as _wfx, ash as _ash
from src.dungeon import core as _core5
from src.states.overworld.common import _run_story_event as _rse5
g.weather_fx = True
check(_wfx.map_fx(g, "HOENN_ROUTE_113", floor=0, pos=(40, 6)) == "ASH" and _wfx.map_fx(g, "HOENN_ROUTE_113", floor=0, pos=(5, 6)) is None
      and _wfx.map_fx(g, "HOENN_MT_CHIMNEY", floor=0, pos=(3, 3)) == "ASH",
      "ash falls on Route 113 between x 19 and 84 (its script's stretch) and on Mt. Chimney")
check(_wfx.map_fx(g, "LAVARIDGE_TOWN", room="gym") == "FOG" and _wfx.map_fx(g, "LAVARIDGE_TOWN") is None
      and _wfx.map_fx(g, "HOENN_MT_PYRE", floor=1) == "FOG" and _wfx.map_fx(g, "HOENN_MT_PYRE", floor=0) is None
      and _wfx.map_fx(g, "HOENN_SEAFLOOR_CAVERN", floor=9) == "FOG" and _wfx.map_fx(g, "HOENN_RUSTURF_TUNNEL", floor=0) == "FOG",
      "fog in Lavaridge Gym's steam, on Mt. Pyre's summit, in Seafloor Cavern's last chamber and Rusturf Tunnel (not outside them)")
_drawn5 = {}
for _fx5 in ("ASH", "FOG"):
    _s5 = pygame.Surface((240, 160), pygame.SRCALPHA)
    _wfx.draw_fx(_s5, _s5.get_rect(), _fx5, 1000)
    _drawn5[_fx5] = len({tuple(_s5.get_at((x, y))) for x in range(0, 240, 6) for y in range(0, 160, 6)})
check(all(n >= 2 for n in _drawn5.values()) and _s5.get_at((0, 0))[3] > 0,
      f"both drawn over the map: a grey cast with falling flakes, a pale drifting mist (colours seen {_drawn5})")
g.weather_fx = False
story.inventory.pop("SOOT_SACK", None)
story.story_flags.pop("soot_ash", None)
r5 = route("HOENN_ROUTE_113", "FALLARBOR_TOWN")
_ev5 = next(o for o in _area["HOENN_ROUTE_113"]["route_menu"] if isinstance(o, dict) and o.get("text") == "GLASS WORKSHOP")["event"]
_said5 = []
_rse5(r5, _ev5, lambda c: True, lambda ls: _said5.extend(ls))
check(story.inventory.get("SOOT_SACK") and any("SOOT SACK" in l for l in _said5), f"the Glass Workshop's owner gives the Soot Sack ({_said5[2:3]})")
_g5 = [(x, y) for y in range(r5.run.floor.h) for x in range(19, min(85, r5.run.floor.w))
       if r5.run.floor.tile(x, y) == _core5.GRASS and r5.run.floor.walkable(x, y)]
_out5 = [(x, y) for y in range(r5.run.floor.h) for x in range(0, 19) if r5.run.floor.tile(x, y) == _core5.GRASS]
for _t in _g5[:3] + _g5[:1] + _out5[:2]:
    r5.run.player = _t
    _ash.on_step(r5)
check(len(_g5) >= 3 and _ash.ash(story) == 3, f"walking the ash-covered grass fills it: 1 ash a patch, each once a visit, none outside the ash ({_ash.ash(story)})")
story.story_flags["soot_ash"] = 260
_rse5(r5, _ev5, lambda c: True, lambda ls: None)
_cs5 = g.current_state
_ok5 = type(_cs5).__name__ == "AshShopState"
if _ok5:
    _cs5.buy(_cs5.list[0]); _m1 = _cs5.message
    _cs5.buy(_cs5.list[1]); _m2 = _cs5.message
check(_ok5 and story.inventory.get("BLUE_FLUTE") and _ash.ash(story) == 10 and "need" in _m2.lower(),
      f"...then his flutes for ash: a Blue Flute for 250; a Yellow (500) waits for more ({_m1} / {_m2})")
g.change_state(r5)
story.inventory.pop("BLUE_FLUTE", None)

print("\n4d) G5b: Rydel's Mach and Acro Bikes (Emerald): pick one, swap any time; slopes and cracked floors for the Mach, stones and rails for the Acro")
from src.world import bikes as _bk
from src.states.systems.pick_list import PickListState as _PLS5
_inv5 = {k: story.inventory.pop(k) for k in ("BICYCLE", "MACH_BIKE", "ACRO_BIKE") if k in story.inventory}
_fl5 = story.story_flags.pop("got_bike_hoenn", None)


def _rydel(value):
    """Talk to Rydel (his story event, as his map figure runs it), wait out his words, pick value (None: back out)."""
    v = route("HOENN_ROUTE_110", "MAUVILLE_CITY")   # (any walked map: his words go on its dialogue box)
    said = []
    _rse5(v, {"world": "bikes"}, lambda c: True, lambda ls: said.extend(ls))
    for _ in range(40):
        s = g.current_state
        if isinstance(s, _PLS5):
            rows = [val for _l, val in s.choices] if hasattr(s, "choices") else []
            s.pick(value)
            return rows, said
        box = getattr(s, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False) and getattr(box, "callback", None):
            cb, box.callback = box.callback, None
            cb()
            continue
        frames(1)
    return None, said


_rows5, _s5 = _rydel("ACRO_BIKE")
check(_rows5 == ["MACH_BIKE", "ACRO_BIKE"] and story.inventory.get("ACRO_BIKE") and not story.inventory.get("BICYCLE")
      and story.story_flags.get("got_bike_hoenn"), f"Rydel lets you pick the Mach Bike or the Acro Bike ({_rows5}; {_s5[-2:-1]})")
check(not _bk.can(story, "slope") and _bk.can(story, "stones") and not _bk.can(story, "crack"),
      "the Acro Bike hops the stones and rails, but not up muddy slopes or over cracked floors")
_r5 = route("HOENN_JAGGED_PASS", "LAVARIDGE_TOWN")
_up5 = not any(str(v).startswith("stones:") for v in _r5.run.floor.decor.values())
_rows5b, _s5b = _rydel("MACH_BIKE")
check(_rows5b == ["MACH_BIKE"] and story.inventory.get("MACH_BIKE") and not story.inventory.get("ACRO_BIKE"),
      f"back at Rydel's, he swaps it for the other ({_rows5b}; {_s5b[-1:]})")
_r5 = route("HOENN_JAGGED_PASS", "LAVARIDGE_TOWN")
_up5m = not any(str(v).startswith("stones:") for v in _r5.run.floor.decor.values())
check(_up5 and not _up5m, f"Jagged Pass's bumpy slope up from Lavaridge: the Acro Bike hops it, the Mach Bike can't ({_up5}, {_up5m})")
_r5 = route("HOENN_ROUTE_111", "MAUVILLE_CITY")
check(_bk.can(story, "slope") and _bk.can(story, "crack") and not _bk.can(story, "stones")
      and not any(str(v).startswith("slope:") for v in _r5.run.floor.decor.values()),
      "the Mach Bike climbs the muddy slopes (Route 111's) and races over Sky Pillar's cracked floors")
_r5 = route("HOENN_SAFARI_ZONE", "HOENN_ROUTE_121")
_w5 = _bk.blocked_words(story, "stones")
check(any(str(v).startswith("stones:") for v in _r5.run.floor.decor.values()) and _w5 and "ACRO BIKE" in _w5[0] and "Rydel" in _w5[1],
      f"the Safari Zone's rails wait for the Acro Bike; the wrong bike says which one would do, and that Rydel swaps ({_w5[:1]})")
for k in ("BICYCLE", "MACH_BIKE", "ACRO_BIKE"):
    story.inventory.pop(k, None)
story.inventory.update(_inv5)
if _fl5 is not None:
    story.story_flags["got_bike_hoenn"] = _fl5
g.change_state(_r5)

print("\n5) Emerald's own music (assets/audio/music/hoenn, hoenn_rom_tools/hmusic.py): each place's theme, its rooms', the battles")
_mt = json.load(open("assets/audio/music/hoenn/music.json", encoding="utf-8"))
_names = {v for v in list(_mt["areas"].values()) + list(_mt["rooms"].values()) + list(_mt["kinds"].values()) if isinstance(v, str)}
_missing = sorted(n for n in _names if not os.path.isfile(os.path.join("assets", "audio", "music", "hoenn", n + ".ogg")))
check(not _missing and len(_mt["areas"]) >= 80, f"every track named is there ({len(_names)} tracks, {len(_mt['areas'])} places; missing {_missing})")
_m = g.music
story.current_area_key = "LITTLEROOT_TOWN"
g.walk_town_room = None
_t = _m.region_track("town", "HOENN")
check(bool(_t) and _t.endswith("em_405.ogg"), f"Littleroot Town plays its own Emerald theme ({_t and os.path.basename(_t)})")
story.current_area_key = "HOENN_ROUTE_101"
_t = _m.region_track("route", "HOENN")
check(bool(_t) and _t.endswith("em_359.ogg"), f"...Route 101 its own ({_t and os.path.basename(_t)})")
_k = {k: (_m.region_track(k, "HOENN") or "") for k in ("wild", "trainer", "gym", "final", "villain", "center", "victory")}
check(all(_k.values()) and _k["wild"].endswith("em_474.ogg") and _k["gym"].endswith("em_477.ogg") and _k["final"].endswith("em_482.ogg"),
      f"...and the battles Emerald's: {[(k, os.path.basename(v)) for k, v in _k.items()]}")

print(f"##### {len(fails)} failures")
for m in fails:
    print("   FAIL " + m)
