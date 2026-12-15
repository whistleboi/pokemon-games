# Paldea's walked story, part 5 (12-07): batch 4 - Levincia (Iono's Gym Test on her livestream: sign up at the lobby, find
# Mr. Walksabout in the crowd three times round town, a fan battle after rounds 1 and 2, back to the lobby, then Iono on the
# bridge court for the Electric Badge and TM048), the Schedar base (a grunt's Star Barrage, then Mela and her Starmobile,
# Tera Fire, for TM038) and the Lurking Steel Titan (Orthworm, twice, with Arven). From part 4's save.
# Maps: dev/builders/town_maps/paldea.py (Batch 4 story); events src/world/story_events.py (paldea_iono_fan_1/2, _iono,
# _mela, _schedar_starmobile, _orthworm_1/2).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_5
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(4)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
LV, SC, E3 = "PALDEA_LEVINCIA", "PALDEA_SCHEDAR_BASE", "PALDEA_EAST_THREE"
_B4 = json.load(open("dev/builders/town_maps/paldea_batch4_spots.json", encoding="utf-8"))
_IO = _B4["LEVINCIA"]
from src.states.overworld import stream_overlay as _so


def no_evolve(n=300):
    """Past any evolution the battle's XP brought (the barrage's XP evolves your starter): not now, keep the story's teams."""
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "EvolutionState":
            st.evolve_no()
        settle(1)


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    return cur


def heal():
    for p in story.player_team:
        if p:
            p.current_hp = p.get_max_hp()


def shown_spots(st, text):
    return [k for k, o in st.people.items() for c in _opts(o)
            if isinstance(c, dict) and c.get("text") == text and st._shown(c)]


def run_barrage(n=40000):
    """Play the Star Barrage: every math problem answered right, till it's over."""
    for _ in range(n):
        st = g.current_state
        sw = getattr(st, "_sw", None)
        if sw and sw["phase"] == "ASK" and not st._wu_talking():
            st._sw_answer(st.options.index(st.correct_ans))
        settle(1)
        if not getattr(st, "_barrage", None) and not getattr(st, "_sw", None) and not getattr(st, "_wu", None) and st.mode == "MAP":
            return True
    return False


HIM = ("sheet:pd_clavell_scarlet.png", "sheet:pd_clavell_violet.png")   # (Mr. Walksabout: Clavell's own sheet, F13 12-12)


def walksabout(st):
    return [k for k, o in st.people.items() for c in _opts(o)
            if isinstance(c, dict) and c.get("text") == "Passerby" and c.get("_look") in HIM and st._shown(c)]


def crowd(st):
    return [k for k, o in st.people.items() for c in _opts(o)
            if isinstance(c, dict) and c.get("text") in ("Passerby", "Pokemon") and c.get("_look") not in HIM
            and st._shown(c)]


print("28) the maps: Levincia's stream, the Schedar base, the Steel den")
m = _tm.get(LV) or {}
s = m.get("stream") or {}
check(s.get("need") == 3 and s.get("flags") == ["pd_walksabout_1", "pd_walksabout_2", "pd_walksabout_3"] and len(s.get("hints") or []) == 3,
      f"Levincia's stream: three rounds, a hint each ({s.get('need')}, {len(s.get('hints') or [])})")
check(all(k in _tm for k in (LV, SC, E3, "PALDEA_ZAPAPICO", "PALDEA_EAST_ONE", "PALDEA_EAST_TWO")), "batch 4's six maps")

print("29) Levincia: Iono's Gym Test, Mr. Walksabout on stream")
IC = tuple(_IO["iono"]["stand"])
t = town(LV, (IC[0], IC[1] + 2)); settle(100)
check(type(t).__name__ == "WalkTownState", f"Levincia walks ({type(t).__name__})")
check(talk(t, "Iono") and "test" in heard() and not flags.get("pd_iono"), f"Iono: the test first {said[:1]}")
check(_so.spec(t) is None and not walksabout(t) and not crowd(t), "no stream, no crowd before signing up")
t = town(LV, (6, 12), room="gym"); settle(60)
check(talk(t, "Nemona"), f"Nemona in the lobby before the test {said[:1]}")   # (the third Gym: 12-08)
cur = until(BATTLES, 900)
_tm3 = team_of(cur)
check(len(_tm3) == 3 and _tm3[:2] == [(744, 21), (921, 21)] and _tm3[2][1] == 22, f"Nemona's team by your starter {_tm3}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_nemona_3") and story.inventory.get("FULL_HEAL", 0) >= 3, f"Nemona's Full Heals ({story.inventory.get('FULL_HEAL')})")
heal()
check(talk(t, "Receptionist") and flags.get("pd_iono_signup"), f"signed up at the lobby {said[:1]}")
# Iono on the court goes live: her camera and a cursor (src/world/iono_hunt.py, F10 12-13)
t = town(LV, (IC[0], IC[1] + 2)); settle(100)
check(talk(t, "Iono"), f"Iono on the court goes live {said[:1]}")
ih = until(("IonoHuntState",), 300)
check(type(ih).__name__ == "IonoHuntState", "her camera over the crowd opens")
if type(ih).__name__ == "IonoHuntState":
    ih.draw(); settle(2)
    _him = next(s for s, h in ih.folk if h)
    _not = next(s for s, h in ih.folk if not h)
    ih.folk_all, ih.folk = ih.folk, [(_not, False)]
    ih.focus = [float(_not[0]), float(_not[1])]; _bx = ih._box(_not)
    check(_bx is not None and ih.spot_at(_bx.center) == (_not, False), f"the cursor finds who's under it ({_bx})")
    ih.pick(_bx.center)
    check(ih.misses == 1 and g.current_state is ih, "the wrong one: a miss counted")
    ih.give_up(); settle(40)
    check(type(g.current_state).__name__ == "WalkTownState" and not flags.get("pd_walksabout_1"), "GIVE UP: back on the court")
    t = g.current_state
    talk(t, "Iono"); ih = until(("IonoHuntState",), 300)
    ih.focus = [float(_him[0]), float(_him[1])]; _bx = ih._box(_him)
    ih.folk = [(_him, True)]
    said.clear(); ih.pick(_bx.center); settle(100)
    battle([(602, 22), (180, 22)])
    check(flags.get("pd_walksabout_1"), f"round 1 found on camera {said[-2:]}")
for r in (2, 3):
    heal()
    wk = tuple(_IO["rounds"]["round_%d" % r]["walksabout"]["stand"])
    t = town(LV, (wk[0], wk[1] + 2)); settle(100)
    check(_so.spec(t) is not None and _so.hint(t, _so.spec(t)).startswith("Round %d" % r), f"round {r}: on stream, its hint ({_so.hint(t, _so.spec(t))[:30]!r})")
    cw, ws = crowd(t), walksabout(t)
    check(len(cw) >= 4 and len(ws) == 1, f"round {r}: a crowd and one Mr. Walksabout ({len(cw)}, {len(ws)})")
    if cw:
        said.clear(); t._talk(cw[0]); settle(80); t = g.current_state
        check("not him" in heard().lower() or "wrong" in heard().lower() or "not him" in heard(), f"round {r}: the wrong one {said[-1:]}")
        check(not flags.get("pd_walksabout_%d" % r), f"round {r}: not found yet")
    if ws:
        said.clear(); t._talk(ws[0]); settle(100)
    if r == 2:
        battle([(81, 22), (702, 22)])
    t = g.current_state
    check(flags.get("pd_walksabout_%d" % r), f"round {r}: found him {said[-2:]}")
    if r == 2:
        shot("p21_iono_stream")
check(_so.hint(t, _so.spec(t) or {}) .startswith("All found") if _so.spec(t) else False, "all three: the done line")
t = town(LV, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_iono_test"), f"back to the lobby: test passed {said[:1]}")
t = town(LV, (IC[0], IC[1] + 2)); settle(100)
check(_so.spec(t) is None and not walksabout(t), "the stream's over")
heal()
talk(t, "Iono")
cur = until(BATTLES, 900)
check(team_of(cur) == [(940, 23), (939, 23), (404, 23), (429, 24)], f"Iono: Wattrel, Bellibolt, Luxio, Mismagius ({team_of(cur)}) {said[:1]}")
_b = getattr(cur, "next_state", None) or cur
_mis = [p for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == 429]
check(_mis and getattr(_mis[0], "_story_tera", False) and _mis[0].tera_type == "ELECTRIC", "her Mismagius Terastallizes: Electric")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_iono") and "ELECTRIC" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Electric Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM048"), "TM048 Volt Switch")
shot("p22_iono")

print("30) the Schedar base: the Star Barrage, Mela and the Starmobile")
heal()
_SCH = _B4["SCHEDAR_BASE"]
_pl = tuple(_SCH["event_pos_ajito_honoo_010_player"]["stand"])
t = town(SC, _pl); settle(100)
check(type(t).__name__ == "WalkTownState", f"the base walks ({type(t).__name__})")
_gr = min(shown_spots(t, "Team Star Grunt"), key=lambda s: abs(s[0] - _pl[0]) + abs(s[1] - _pl[1]))
said.clear(); t._talk(_gr); settle(200)
t = g.current_state
left = t.barrage_left() if hasattr(t, "barrage_left") else None
check(left is not None and left[1] == 30 and left[2] > 590, f"the Star Barrage: 30 to knock out, ten minutes ({left}) {said[:2]}")
check(run_barrage() and flags.get("pd_schedar_barrage"), f"Star Barrage cleared {said[-2:]}")
no_evolve(100)
_mp = tuple(_SCH["event_pos_ajito_honoo_030_player"]["stand"])
heal()
t = town(SC, _mp); settle(400)
battle([(324, 27)])
check(flags.get("pd_mela_1"), f"beat Mela's Torkoal {said[-2:]}")
cur = until(BATTLES, 900)
check(team_of(cur) == [(966, 27)], f"the Starmobile: Revavroom Lv27 ({team_of(cur)}) {said[:2]}")
_b = getattr(cur, "next_state", None) or cur
_rev = (getattr(_b, "opponent_team", None) or [None])[0]
check(_rev is not None and getattr(_rev, "_story_tera", False) and _rev.tera_type == "FIRE", "the Starmobile Terastallizes: Fire")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_mela") and story.inventory.get("TM038"), f"Schedar Squad beaten: TM038 Flame Charge {said[-2:]}")
_m0 = flags.get("league_points", 0)   # (Cassiopeia's LP after the base, 12-08)
check(talk(g.current_state, "Mela") and flags.get("pd_schedar_lp") and flags.get("league_points", 0) - _m0 == 6000, f"Mela: Cassiopeia's 6,000 LP ({flags.get('league_points', 0) - _m0}) {said[-1:]}")
shot("p23_mela")

print("31) the Lurking Steel Titan: Orthworm, with Arven")
heal()
_ow = _B4["EAST_THREE"]
t = walked(E3, tuple(_ow["nushi_first_battle_point"]["stand"])); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(968, 29)] and "Orthworm" in heard(), f"Arven in the valley; Orthworm Lv29 ({team_of(cur)}) {said[:2]}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_orthworm_1") and not flags.get("pd_orthworm"), f"Orthworm tunnels off {said[-2:]}")
t = walked(E3, tuple(_ow["nushi_hagane_fp_1048_020"]["stand"])); settle(400)
cur = until(BATTLES, 900)
_b = getattr(cur, "next_state", None) or cur
check(team_of(cur) == [(968, 29)] and getattr(_b, "totem", None), f"the Herba Mystica: Orthworm again, with a Titan's aura ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve(400)
check(flags.get("pd_orthworm"), f"Orthworm beaten ({type(g.current_state).__name__}) {said[-2:]}")
shot("p24_orthworm")
gs_write_save(5)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
