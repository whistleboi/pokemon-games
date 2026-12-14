# Sinnoh's canon gaps, part C (12-14): G9, Platinum's Battle Frontier - each facility's own rules (ROADMAP_SINNOH.md "Canon
# gaps"). Its own suite because it walks into the Frontier (a map load); sinnoh_gaps_b stays map-free.
#   bash dev/checks/run.sh sinnoh_gaps_c
from src.states.overworld import PlayState as _PS
from src.states.battle import TrainerIntroState as _TIS
from src.states.systems.pick_list import PickListState as _PLS
from src.world import frontier as _fr

fails = 0
g.dungeon_routes = True
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def tap(st, n=600):
    for _ in range(n):
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible:
            st.dialogue_box.advance()
        else:
            return
        st.update()


def frames(n):
    for i in range(n):
        g.current_state.update()
        if i == n - 1:
            g.current_state.draw()


def attendant(fac):
    """Into Sinnoh's Frontier from the Fight Area, to the floor with this facility's attendant."""
    story.current_area_key, story.last_area_key = "SINNOH_BATTLE_FRONTIER", "FIGHT_AREA"
    g.walk_town_pos = g.walk_town_room = None
    t = _PS(g); g.change_state(t)
    for i in range(t.run.n_floors):
        if t.run.index != i:
            t._warp(i, 1, 1)
        t.update()
        figs = [m for m in t.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("facility") == fac]
        if figs:
            return t, figs[0].payload
    return t, None


def run_counter(t, payload, pick=None):
    """Talk to the attendant and answer every list (the first row, or pick(state)); stops at the battle's intro."""
    t._get_route_callback(payload)()
    seen = []
    for _ in range(30):
        tap(g.current_state); frames(1)
        cur = g.current_state
        if isinstance(cur, _PLS):
            seen.append((cur.title, [c[0] if isinstance(c, tuple) else c for c in cur.choices]))
            first = cur.choices[0]
            cur.pick(pick(cur) if pick else (first[1] if isinstance(first, tuple) else first))
        elif isinstance(cur, _TIS):
            return seen, cur
    return seen, None


story.starting_region = "SINNOH"
g.live3d_headless = True
story.story_flags["received_starter_sinnoh"] = True
story.player_team = [mk(392), mk(395), mk(389)]
for _p in story.player_team:
    _p.level = 70
_own = [p.id for p in story.player_team]

print("G9-1: the Battle Factory - rentals, Lv 50, a swap after each win")
for _k in [k for k in story.story_flags if k.startswith("frontier_sfactory")]:
    story.story_flags.pop(_k)
t, pay = attendant("sfactory")
check(pay is not None and _fr.RULE_OF.get("sfactory") == "factory" and _fr.RULE_OF.get("jfactory") is None,
      "Sinnoh's Factory battles by the Factory's rules (Johto's keeps its own)")
seen, intro = run_counter(t, pay)
rent = story.story_flags.get("frontier_sfactory_rentals") or []
check(len(seen) == 3 and len(seen[0][1]) == 6 and len(seen[2][1]) == 4 and len(rent) == 3,
      f"choose 3 of the 6 rentals offered ({rent})")
b = intro.next_state if intro else None
lv = ({p.level for p in story.player_team if p} | {p.level for p in b.opponent_team}) if b else set()
check(b is not None and [p.id for p in story.player_team if p] == rent and b.battle_options.get("no_bag") and lv == {50},
      f"the battle: your rentals, not your own team, every Pokemon Lv 50 as Platinum's Level 50 room ({lv})")
foes = [p.id for p in b.opponent_team] if b else []
if b:
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check([p.id for p in story.player_team if p] == _own and _fr.wins(g, "sfactory") == 1, "after the battle: your own team back, 1 win")
seen, intro = run_counter(g.current_state, pay)
rent2 = story.story_flags.get("frontier_sfactory_rentals") or []
check([s[0] for s in seen] == ["TAKE WHICH? (CANCEL: KEEP YOURS)", "GIVE WHICH?"] and rent2[:1] == foes[:1] and rent2[1:] == rent[1:],
      f"after a win: swap one rental for one of the beaten Trainer's ({rent2})")
b = intro.next_state if intro else None
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(not story.story_flags.get("frontier_sfactory_rentals") and [p.id for p in story.player_team if p] == _own and _fr.wins(g, "sfactory") == 0,
      "a loss: the streak ends and the rentals go back")
story.story_flags["frontier_sfactory_wins"] = _fr.goal(g, "sfactory")
_th = _fr.next_trainer(g, "sfactory")
check(_th["name"] == "Factory Head Thorton" and _th["levels"] == [50] * len(_th["team"]) and _th["battle_options"].get("flat_level") == 50,
      f"Factory Head Thorton at the end of the streak, at Lv 50 too ({_th['team']})")

print(f"##### {fails} failures")
