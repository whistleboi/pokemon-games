# The Orange Islands after the title, PLAYED (11-23, Jordan: "to make sure everything is good"): every legendary battled on
# its map (Lugia, Moltres, Zapdos, Articuno, Mewtwo, Ho-Oh, Celebi), the Master Ball picked up, and the rematches the
# game offers (Cissy's Gym hall, Drake's Stadium) fought, their levels read off the battle (main's rule: + the canon
# League boost; the League floor 70). Helpers: events_lib.py + orange_events_lib.py (shared, Checks 12-06).
#   bash dev/checks/run_par.sh orange_postgame
import json, os
from src.states.overworld import PlayState, CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.pokemon import moves as _mv

fails = 0
g.dungeon_routes = True
g.walk_towns = True
g.player_character = "red"   # (any look will do)
said = []


exec(open("dev/checks/events_lib.py", encoding="utf-8").read())   # (check, frames, _note, town, place, team, ace, meet, play, _fight, route: shared, Checks C5 / 12-06)
exec(open("dev/checks/orange_events_lib.py", encoding="utf-8").read())   # (Orange's setup, place, _came, meet, _learner: shared, Checks 12-06)


# ---------------------------------------------------------------- after the title
from src.world import levels as _lv
TEAMS = []
_fight0 = _fight


CATCH = {"on": False}


def _fight(b, n=8000):   # (as the helpers' _fight, writing down the foe's team first; with CATCH on, throw at the catch window)
    TEAMS.append([(int(getattr(p, "id", 0)), int(getattr(p, "level", 0))) for p in (getattr(b, "opponent_team", None) or [])])
    if not CATCH["on"]:
        return _fight0(b, n)
    for _k in range(n):
        if g.current_state is not b:
            return
        if b.phase == "CATCH_PROMPT":
            b.catch_yes()
        elif b.phase == "MENU" and not b.dialogue_box.visible:
            b.open_move_menu()
            b.choose_move(b.move_buttons[0].text.replace(" ", "-"))
            b.math_ui.on_click(b.options.index(b.correct_ans))
        elif b.dialogue_box.visible:
            _note(b)
            b.dialogue_box.is_finished = True
            if b.phase in ("OUTRO", "VICTORY_TEXT", "REWARD_TEXT"):
                b.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            elif b.dialogue_box.callback:
                cb = b.dialogue_box.callback; b.dialogue_box.callback = None; cb()
        b.feedback_timer = 0
        b.update(); b.draw()


def lobby_run(n=40):
    """A Gym lobby or the League's hall screen: CHALLENGE, fight it out, then leave."""
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "GymLobbyState":
            if TEAMS and getattr(st, "_pt_done", False):
                st.exit_gym(); play(); return
            st._pt_done = True
            st.challenge_gym()
        play(n=4000, until=lambda: type(g.current_state).__name__ == "GymLobbyState")
        if type(g.current_state).__name__ != "GymLobbyState":
            return


story.badges["ORANGE"] = ["CORAL_EYE", "SEA_RUBY", "SPIKE_SHELL", "JADE_STAR", "WINNERS_TROPHY"]
story.story_flags.update({"beat_orange_champion": True, "heard_shamouti_legend": True, "shamouti_fire_sphere": True,
                          "shamouti_palace_taken": True, "shamouti_palace_crash": True, "shamouti_lightning_sphere": True,
                          "shamouti_lightning_done": True, "shamouti_lugia_rose": True, "shamouti_ice_sphere": True,
                          "shamouti_lugia_song": True, "orange_drake_met": True, "move_offer_orange": True})
for _it in ("HM_SURF", "CLIMB_KIT", "WHIRLPULLER", "PICKAXE", "SCUBA_GEAR"):
    story.inventory[_it] = 1

print("1) The legendaries after Lugia's song (and Ho-Oh and Celebi after the title): walk up, battle, win")
LEGENDS = [("FIRE_ISLAND", "SHAMOUTI_ISLAND", "MOLTRES", "shamouti_moltres_caught"),
           ("LIGHTNING_ISLAND", "SHAMOUTI_ISLAND", "ZAPDOS", "shamouti_zapdos_caught"),
           ("ICE_ISLAND", "SHAMOUTI_ISLAND", "ARTICUNO", "shamouti_articuno_caught"),
           ("ICE_ISLAND", "SHAMOUTI_ISLAND", "LUGIA", "shamouti_lugia_caught"),
           ("NEW_ISLAND", "HAMLIN_ISLAND", "MEWTWO", "orange_mewtwo_caught"),
           ("ORANGE_ROUTE_50", "TANGELO_ISLAND", "HO-OH", "orange_hooh_met"),
           ("ORANGE_ROUTE_73", "PUMMELO_ISLAND", "CELEBI", "orange_celebi_met")]
for area, came, who, flag in LEGENDS:
    story.story_flags.pop(flag, None)
    story.story_flags.pop(f"{area}_boss_defeated", None)
    for k in [k for k in story.defeated_trainers if k == area]:
        pass
    ace()
    n0 = len(TEAMS)
    st = place(area, came)
    w = meet(st, who)
    foe = TEAMS[n0] if len(TEAMS) > n0 else None
    check(w is not None and foe is not None and story.story_flags.get(flag),
          f"{area}: {who} - found on the map, battled ({foe}), and done ({flag}: {story.story_flags.get(flag)}) ({(w or [])[:1]})")

print("1b) Catching one: Ho-Oh, knocked down to the catch window, a Master Ball thrown, and it joins you")
story.story_flags.pop("orange_hooh_met", None)
ace()
story.inventory["MASTER_BALL"] = 1
story.selected_ball = "MASTER_BALL"
CATCH["on"] = True
w = meet(place("ORANGE_ROUTE_50", "TANGELO_ISLAND"), "HO-OH")
CATCH["on"] = False
ids = [p.id for p in story.player_team] + [p.id for p in (getattr(story, "pc_storage", None) or []) if hasattr(p, "id")]
check(250 in [p.id for p in story.player_team] or story.story_flags.get("caught_250") or any("caught" in l.lower() and "ho-oh" in l.lower() for l in said),
      f"...Ho-Oh is caught ({[p.id for p in story.player_team]}; {[l for l in said if 'caught' in l.lower()][:2]}) and gone from Route 50 ({story.story_flags.get('orange_hooh_met')})")

print("2) New Island's Master Ball, picked up where it lies")
story.story_flags.pop("got_master_ball_new_island", None)
story.inventory.pop("MASTER_BALL", None)
w = meet(place("NEW_ISLAND", "HAMLIN_ISLAND"), "MASTER BALL")
check(story.inventory.get("MASTER_BALL") == 1, f"...the Master Ball is in the Bag ({(w or [])[:1]})")

print("3) Rematches after the title, at main's rule (the canon League boost, the League's floor of 70)")
boost = _lv.canon_league_boost(g) if hasattr(_lv, "canon_league_boost") else None
ace()
n0 = len(TEAMS)
t = town("MIKAN_ISLAND", "ORANGE_ROUTE_53", "gym")
meet(t, "Gym")
lobby_run()
cissy = next((tm for tm in TEAMS[n0:] if tm and tm[0][0] == 117), None)
check(boost and cissy and cissy[-1][1] == 22 + boost,
      f"Mikan's Gym hall: Cissy again, her Blastoise at 22 + {boost} ({cissy}; all: {TEAMS[n0:]})")
ace()
n0 = len(TEAMS)
t = town("PUMMELO_ISLAND", "ORANGE_ROUTE_72", "league")
meet(t, "Drake")
lobby_run()
drake = next((tm for tm in TEAMS[n0:] if tm and tm[0][0] == 132), None)
check(drake and drake[-1][1] == max(70, 52 + (boost or 0)),
      f"Pummelo Stadium: Drake again, his Dragonite at max(70, 52 + {boost}) ({drake}; all: {TEAMS[n0:]})")

print("4) Rudy, Luana and Danny battle again after the title (Jordan 11-23; src/world/orange_rematch.py): 5.7's team at + the boost")
story.story_flags.update({"orange_rudy_outside": True, "orange_rudy_flew": True, "orange_rudy_badge": True, "orange_rudy_down": True,
                          "orange_luana_met": True, "orange_luana_hotel": True, "orange_luana_badge": True,
                          "orange_danny_met": True, "orange_danny_badge": True})
for area, came, room, who, first_id, first_lv in (("TROVITA_ISLAND", "ORANGE_ROUTE_65", "gym", "Rudy  ", 125, 40),
                                                  ("KUMQUAT_ISLAND", "ORANGE_ROUTE_69", "arena", "Luana  ", 105, 46),
                                                  ("MT_NAVEL", "NAVEL_ISLAND", None, "Danny", None, None)):
    story.story_flags["beat_orange_champion"] = False
    ace()
    n0 = len(TEAMS)
    st = place(area, came) if room is None else town(area, came, room)
    w0 = meet(st, who)
    no_fight = len(TEAMS) == n0
    story.story_flags["beat_orange_champion"] = True
    ace()
    st = place(area, came) if room is None else town(area, came, room)
    w = meet(st, who)
    tm = TEAMS[-1] if len(TEAMS) > n0 else None
    want = [lv + boost for lv in (next((o for o in (_P[area].get("explore_options") or []) + (_P[area].get("route_menu") or [])
                                       if o.get("text") == who), {}).get("event", {}).get("rematch", {}).get("levels") or [])]
    check(no_fight and tm is not None and [lv for _i, lv in tm] == want,
          f"{area}: before the title {who.strip()} only talks ({(w0 or [])[:1]}); after it a rematch at + {boost} ({tm}, want {want}) ({(w or [])[:1]})")

story.story_flags.clear(); story.story_flags.update(_flags0)
story.inventory.clear(); story.inventory.update(_inv0)
story.player_team, story.money = _team0, _money0
print(f"##### {fails} failures")
