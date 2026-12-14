"""The Orange Crew's anime trials before and during their battles (Jordan's cards, 12-13).

Rudy (Trovita Island's cliff), as in "Misty Meets Her Match":
  1. the speedboat target test first (src/minigames/orange.py RudyBoatTest);
  2. then three one-on-one rounds, each matched by type: Electric against his Electabuzz, Grass against Exeggutor,
     Water against Starmie. Win two rounds for the Spike Shell Badge. Each round you battle with one Pokemon: your
     healthy one of the round's type you haven't sent yet (else any of that type, else any healthy one you haven't sent,
     with a line saying so). No switching. A lost round with others still able is no white-out (battle.py's
     "type_round", as a Sky Battle); two rounds lost and the rounds start over.
Danny (the top of Navel Mountain), as in "Navel Maneuvers": the sled race, best of three heats
  (src/minigames/orange.py DannySledRace), then his battle as before.

A region hook (common.py: event {"world": "orange_gyms", ...}: a trial before a leader's own event, or Rudy's rounds;
written into Orange's data by kanto_handoff/orange_rom_tools/ogyms.py, kept by odata and the drift check). Rudy's test
is in his Gym, before he sends you outside; Danny's race at the summit, right before his battle. The rounds' "flag"
(the badge flag) is set by the battle that wins it, not here (EVENT_HANDLES).
"""
EVENT_HANDLES = ("flag", "gift_item")

RUDY_ROUND, RUDY_WINS, RUDY_LOSSES, RUDY_SENT = "orange_rudy_round", "orange_rudy_wins", "orange_rudy_losses", "orange_rudy_sent"
ROUND_TYPES = ("ELECTRIC", "GRASS", "WATER")


def _back(state):
    def done(_won):
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        state.game.change_state(state)
    return done


def _minigame(state, cls, lines, flag, won_lines, show, leader, then=None):
    """Play a trial; won: its flag set, the won lines shown back on the map, then `then` (the leader's own event)."""
    from src.states.overworld.common import _say_then, _resolve_lines
    game = state.game
    story = game.story_manager
    lead = next((p for p in story.player_team or [] if p is not None and p.current_hp > 0), None)

    def done(won):
        _back(state)(won)
        if won:
            story.story_flags[flag] = True
            if then and won_lines:
                from src.states.overworld.common import _say_then
                _say_then(state, _resolve_lines(game, won_lines), then)
            elif then:
                then()
            else:
                show(_resolve_lines(game, won_lines))
    level = len((story.badges or {}).get("ORANGE", []))
    _say_then(state, _resolve_lines(game, lines),
              lambda: game.change_state(cls(game, done, level=level, leader=leader, partner=getattr(lead, "id", 25))))


def _types(mon):
    return [str(t).upper() for t in (getattr(mon, "types", None) or [])]


def pick(team, kind, sent):
    """(index, why) of the Pokemon for a round of `kind`: a healthy one of that type not sent yet, else any healthy
    one of that type, else any healthy one not sent, else any healthy one; why is None when it's of the type."""
    healthy = [(i, p) for i, p in enumerate(team or []) if p is not None and p.current_hp > 0 and not getattr(p, "is_egg", False)]
    for pool, why in (([x for x in healthy if kind in _types(x[1]) and x[0] not in sent]), None), \
                     (([x for x in healthy if kind in _types(x[1])]), None), \
                     (([x for x in healthy if x[0] not in sent]), "none"), (healthy, "none"):
        if pool:
            return pool[0][0], why
    return None, None


def _rudy_round(state, ev, show):
    from src.states.overworld.common import _start_event_battle, _say_then, _resolve_lines
    game = state.game
    story = game.story_manager
    f = story.story_flags
    battle = dict(ev["battle"])
    r, wins, losses = int(f.get(RUDY_ROUND, 0) or 0), int(f.get(RUDY_WINS, 0) or 0), int(f.get(RUDY_LOSSES, 0) or 0)
    sent = list(f.get(RUDY_SENT) or [])
    kind = list(ev.get("rounds") or ROUND_TYPES)[r % 3]
    team = list(story.player_team or [])
    i, why = pick(team, kind, sent)
    if i is None:
        show(_resolve_lines(game, ["Rudy: Your Pokemon are worn out! Heal them up, then come back to the cliff."]))
        return
    mon = team[i]
    word = kind.title()
    say = [f"Rudy: Round {r + 1}! {word} against {word}!"] if r else list(ev.get("lines") or []) + [
        "Rudy: Here's how we battle on Trovita: three rounds, one Pokemon each, matched by type. Win two and the badge is yours!",
        f"Rudy: Round 1! {word} against {word}!"]
    nick = str(getattr(mon, "nickname", None) or getattr(mon, "display_name", None) or getattr(mon, "name", "your Pokemon"))
    say.append(f"You have no {word}-type Pokemon that can battle, so {nick} steps up!" if why else f"{nick} steps up for round {r + 1}!")
    deciding = wins >= 1
    t = {k: battle[k] for k in ("name", "class", "sprite", "oi_trainer", "is_boss_battle") if k in battle}
    for k in ("team", "levels", "team_moves", "held"):
        if battle.get(k):
            t[k] = [battle[k][r]] if r < len(battle[k]) else battle[k][-1:]
    t.pop("oi_trainer", None)   # (its moves are already sliced in: team_moves)
    t["battle_options"] = {"type_round": kind, "no_switch": "One Pokemon a round on Trovita's cliff: no switching!"}
    dlg = dict(battle.get("dialogue") or {})
    if deciding:
        t.update(rewards=battle.get("rewards") or {"balls": 5}, badge_reward=battle.get("badge_reward"))
        t["dialogue"] = {"player_won": [f"Rudy: That's two rounds to you!"] + list(dlg.get("player_won") or []),
                         "player_lost": [f"Rudy: Round {r + 1} goes to me!"]}
    else:
        t["rewards"] = {"balls": 0}
        t["dialogue"] = {"player_won": [f"Rudy: Round {r + 1} goes to you! Nicely done."],
                         "player_lost": [f"Rudy: Round {r + 1} goes to me!"]}
    full = team
    story.player_team = [mon]   # (one Pokemon a round; the rest wait out of it: battle.py _sky_restore gives them back)
    intro = _start_event_battle(game, story.current_area_key, t, ev.get("flag") if deciding else None)
    b = intro.next_state
    b._sky_saved = full

    def after(_battle, won):
        sent2 = sorted(set(sent) | {i})
        nr, nw, nl = r + 1, wins + (1 if won else 0), losses + (0 if won else 1)
        if nw >= 2 or nl >= 2:   # (decided: won - the badge came with this battle; lost - the rounds start over)
            for k in (RUDY_ROUND, RUDY_WINS, RUDY_LOSSES, RUDY_SENT):
                f.pop(k, None)
            if nl >= 2:
                f["orange_rudy_rounds_lost"] = True   # (Rudy says so when you talk to him next)
            return
        f[RUDY_ROUND], f[RUDY_WINS], f[RUDY_LOSSES], f[RUDY_SENT] = nr, nw, nl, sent2
    b.after_battle = after
    _say_then(state, _resolve_lines(game, say), lambda: game.change_state(intro))


def event(state, ev, lines, show):
    """{"trial": minigame class, "trial_flag", "test_lines", "won_lines", "first": the leader's own event} - the trial
    first, then (won, or done before) their own event; {"rounds": [types], "battle", "lines", "flag"} - Rudy's rounds."""
    from src.states.overworld.common import _resolve_lines, _run_story_event
    game = state.game
    f = game.story_manager.story_flags
    if ev.get("trial"):
        first = ev.get("first") or {"lines": ["..."]}
        if f.get(ev["trial_flag"]):
            _run_story_event(state, first, _check(state), show)
            return
        _minigame(state, _cls(ev["trial"]), list(ev.get("test_lines") or []), ev["trial_flag"],
                  list(ev.get("won_lines") or []), show, ev.get("battle") or {},
                  then=lambda: _run_story_event(state, first, _check(state), show))
        return
    if ev.get("rounds"):
        if f.pop("orange_rudy_rounds_lost", None):
            show(_resolve_lines(game, ["Rudy: Two rounds to me last time! Heal up, and we'll start all three rounds again."]))
            return
        _rudy_round(state, ev, show)
        return
    show(_resolve_lines(game, ev.get("lines") or ["..."]))


def _check(state):
    if hasattr(state, "_check_route_condition"):
        return lambda c: state._check_route_condition(c, False)
    return state._check_menu_condition


def _cls(name):
    from src.minigames import orange
    return getattr(orange, name)
