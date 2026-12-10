# Orre R6 final checks (11-29, kanto_handoff/ROADMAP_ORRE.md R6): the Orre League's rematch after the title, played on the
# walked arena - the host signs you up again, the Elite Four and Eldes walk in at their own rematch levels (at least Lv 70,
# never raised to yours: Jordan 11-21), healed between, and the title and Hall of Fame stay as they were won; and saves
# loaded at three points of the story - a Part 1 save, a Part 2 save and a save from before the story rework - each with the
# right Gym at Realgam Tower (gym_swaps on load) and the Journal step it should show.
# bash dev/checks/run.sh orre_r6
import json as _json
from src.states.overworld import CityState as _CS, PlayState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.pokemon import catching
from src.world import shadow

fails = []
g.dungeon_routes = True
g.walk_towns = True
said = []


exec(open("dev/checks/orre_lib.py", encoding="utf-8").read())   # (meet, _fight, route, step_into_zone, town, _note, frames, check, mine: shared, Checks C5)


def play(n=3000):
    quiet = 0
    for _ in range(n):
        st = g.current_state
        name = type(st).__name__
        if name == "PokemonPartyMenuState" and getattr(st, "on_select", None):   # (one fainted: send in the next able)
            nxt = next((i for i, p in enumerate(story.player_team) if p and p.current_hp > 0 and p is not getattr(getattr(st, "previous_state", None), "player_pokemon", None)), 0)
            st.on_select(nxt)
            continue
        if name == "EvolutionState":
            st.evolve_no(); quiet = 0
            continue
        if name == "HallOfFameState":   # (tap on, as a player does)
            seen.add("hall")
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); quiet = 0
        elif hasattr(st, "math_ui") and hasattr(st, "phase"):
            _fight(st); quiet = 0
        elif getattr(st, "npc_active", False):
            _note(st)
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); quiet = 0
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            _note(st); st.dialogue_box.advance(); quiet = 0
        elif getattr(getattr(st, "scenes", None), "playing", None):
            quiet = 0
        else:
            quiet += 1
            if quiet > 40:
                return
        st.update(); st.draw()


_MV = _json.load(open("assets/data/moves.json", encoding="utf-8"))
from src.world import gym_swaps as _gsw, guide
from src.pokemon.data import Pokemon as _TP
from src.world import levels as _tlv
from src.states import battle as _bt
from src.states.overworld import gym_lobby as _gl

SP = g.loader.area_data["STORY_PROGRESSION"]
RT = "REALGAM_TOWER"
LEAGUE = [t["name"] for t in SP[RT]["gym_league"]["trainers"]] + [SP[RT]["gym_league"]["leader"]["name"]]
BADGES = ["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "CITADARK", "REALGAM"]
seen = set()
met = []   # (who walked in, their levels)
_ri = _bt.TrainerBattleState.__init__


def _spy(self, game, opponent_data, *a, **k):
    for q in story.player_team:   # (healed between encounters: the run is under test, not the math)
        if q:
            q.heal_full(); q.pp = {}
    r = _ri(self, game, opponent_data, *a, **k)
    who = k.get("trainer_name") or (a[4] if len(a) > 4 else None)
    met.append((str(who), [int(getattr(p, "level", 0) or 0) for p in (opponent_data or []) if p is not None and hasattr(p, "level")]))
    return r


_bt.TrainerBattleState.__init__ = _spy


def part2_story():
    story.story_flags = {k: True for k in ("orre_opening_seen", "orre_beat_willie", "orre_rui_joined", "got_snag_machine",
                                            "received_starter_orre", "orre_power_on", "orre_part2", "col_gonzap_realgam",
                                            "orre_evice_beaten", "move_offer_orre")}
    story.badges = {"ORRE": list(BADGES)}
    story.inventory = {"SNAG_MACHINE": 1, "POKE_BALL": 99}
    team = []
    for pid in (248, 6, 9, 3, 65, 149):
        p_ = _TP(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
        _tlv.set_team([p_], [100], exact=True)
        p_.heal_full()
        team.append(p_)
    story.player_team = team
    _gsw.apply(g)


def league_run():
    """Into Realgam's sky Colosseum, talk to the host, and play the run out. -> the host's words."""
    t = town(RT, "PHENAC_CITY")
    t._go("realgam", "OUT:31,7"); frames(2)
    t._go("colosseum", "ROOM:realgam"); frames(3)
    play()   # (an arena scene waiting for you plays first, as it does for a player walking in)
    met.clear()
    meet(g.current_state, "Realgam Tower: Orre League")
    heard = list(said)
    for _ in range(6):
        play(4000)
        heard += said
        if len(met) >= len(LEAGUE) and not getattr(g.current_state, "math_ui", None):
            break
    return heard


print("1) The League, won: the title and the Hall of Fame")
part2_story()
F = story.story_flags
check(SP[RT]["gym"]["leader"]["name"] == LEAGUE[-1], f"Part 2: Realgam's Gym is the League ({SP[RT]['gym']['leader']['name']})")
league_run()
F = story.story_flags
check([w for w, _ in met] == LEAGUE, f"the Elite Four, then the Champion: {[w for w, _ in met]}")
check(bool(F.get("beat_orre_champion")), "beating Eldes gives the title")
recs = [r for r in F.get("hall_of_fame_records") or [] if r.get("region") == "ORRE"]
check(len(recs) == 1 and len(recs[0].get("team") or []) == 6, f"the Hall of Fame keeps the team ({len(recs)} entry)")
first = [lv for _, lvs in met for lv in lvs]
check(first and max(first) <= 63, f"the first run at the League's own levels (top Lv {max(first or [0])})")

print("2) The rematch after the title")
said.clear()
league_run()
F = story.story_flags
check([w for w, _ in met] == LEAGUE, f"the rematch: the same five, in order ({[w for w, _ in met]})")
lvs = [lv for _, l in met for lv in l]
check(lvs and min(lvs) >= _gl.LEAGUE_REMATCH_MIN, f"every rematch Pokemon at least Lv {_gl.LEAGUE_REMATCH_MIN} (lowest {min(lvs or [0])})")
check(lvs and max(lvs) < 100, f"never raised to your Lv 100 team (top Lv {max(lvs or [0])})")
check(bool(F.get("beat_orre_champion")), "still the Champion after the rematch")
recs2 = [r for r in F.get("hall_of_fame_records") or [] if r.get("region") == "ORRE"]
check(len(recs2) >= 1 and recs2[0] == recs[0], "the first Hall of Fame entry is kept as it was")
t = town(RT, "PHENAC_CITY")   # (back in the arena: its title scene plays and closes the run - 11-29, it waits for your next
t._go("realgam", "OUT:31,7"); frames(2)   #  walk-in rather than playing before the Hall of Fame)
t._go("colosseum", "ROOM:realgam"); frames(3)
said.clear()
play()
F = story.story_flags
check(int(F.get("gym_progress_REALGAM_TOWER", 0) or 0) == 0 and not F.get("orre_tourney_REALGAM_TOWER"),
      f"walking back in, the run is over: no round left waiting ({[x for x in said if 'Host' in x][:1]})")
t = g.current_state
t._go("realgam", "ROOM:colosseum"); frames(2)
t._go("colosseum", "ROOM:realgam"); frames(3)
said.clear()
play()
check(not [x for x in said if "new Champion" in x], "and the title scene plays once, not every time you walk in")

print("3) Saves loaded at three points of the story")


def round_trip(flags, badges, area):
    """Save a game at that point (the save file's own story block) and load it back as Continue does."""
    story.story_flags = dict(flags)
    story.badges = {"ORRE": list(badges)}
    story.current_area_key = area
    g.last_spot = None
    g.update_save_data()
    blob = _json.loads(_json.dumps(g.data.data["story"]))   # (as written to disk)
    g.data.data["story"] = blob
    ok = g.load_game_data()
    return ok, g.story_manager


base_leader = (SP[RT].get("_gym_base") or SP[RT]["gym"])["leader"]["name"]
league_leader = SP[RT]["gym_league"]["leader"]["name"]

ok, st1 = round_trip({"orre_opening_seen": True, "received_starter_orre": True, "got_snag_machine": True, "orre_rui_joined": True,
                      "orre_beat_willie": True, "orre_power_on": True}, ["PHENAC", "PYRITE"], "PYRITE_TOWN")
story = g.story_manager
check(ok and st1.current_area_key == "PYRITE_TOWN", "a Part 1 save loads where it was saved")
check(SP[RT]["gym"]["leader"]["name"] == base_leader, f"Part 1: Realgam's Gym is Evice's run ({SP[RT]['gym']['leader']['name']})")
m1 = guide.tracked_mission(g)
check(bool(m1) and m1.get("region") == "ORRE", f"Part 1: the Journal leads on ({(m1 or {}).get('id')}: {(m1 or {}).get('title')})")

ok, st2 = round_trip({"orre_opening_seen": True, "received_starter_orre": True, "got_snag_machine": True, "orre_part2": True,
                      "col_gonzap_realgam": True, "orre_evice_beaten": True}, BADGES[:5], "GATEON_PORT")
story = g.story_manager
check(ok and st2.current_area_key == "GATEON_PORT", "a Part 2 save loads where it was saved")
check(SP[RT]["gym"]["leader"]["name"] == league_leader, f"Part 2: Realgam's Gym is the League ({SP[RT]['gym']['leader']['name']})")
m2 = guide.tracked_mission(g)
check(bool(m2) and m2.get("region") == "ORRE" and m2.get("id") != (m1 or {}).get("id"),
      f"Part 2: the Journal shows a Part 2 step ({(m2 or {}).get('id')}: {(m2 or {}).get('title')})")

ok, st3 = round_trip({"orre_opening_seen": True, "received_starter_orre": True, "got_snag_machine": True, "orre_rui_joined": True,
                      "has_pyrite_badge": True, "has_under_badge": True, "has_phenac_badge": True, "has_orre_badge": True,
                      "beat_gonzap": True, "xd_gorigan_beaten": True}, ["PYRITE", "UNDER", "PHENAC", "ORRE"], "ORRE_COLOSSEUM")
story = g.story_manager
check(ok and st3.current_area_key in SP, f"a save from before the story rework loads ({st3.current_area_key})")
check(SP[RT]["gym"]["leader"]["name"] == base_leader, "pre-rework (no Part 2 flag): Realgam's Gym goes back to Evice's run")
m3 = guide.tracked_mission(g)
check(bool(m3) and m3.get("region") == "ORRE", f"pre-rework: the Journal still leads somewhere in Orre ({(m3 or {}).get('id')})")
t = town(st3.current_area_key, "PHENAC_CITY")
check(isinstance(g.current_state, _WTS), f"pre-rework: its place's walked map opens ({type(g.current_state).__name__})")

print(f"##### {len(fails)} failures")
for f in fails:
    print("  ", f)
