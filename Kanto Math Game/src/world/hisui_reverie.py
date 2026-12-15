"""The Eternal Battle Reverie (Legends: Arceus 1.1, after Daybreak; Hisui batch 8, hisui-2, 12-02 - the Hisui session's OK).

After Daybreak, a night in your quarters: a voice calls - Arceus's endless test. Each round it offers three challenges
(the file's own 44 themes, message/English script/arceus_challenge: the eighteen types, "Strong offense", "Space and
time", "Pokemon of the lakes"...), each a lone Pokemon of that theme, worth its points. Win and go on; lose and the
Reverie ends. Your team is healed only as you enter (and by a wish).
- Levels: Lv. 60 at the first battle, +2 a win, Lv. 100 from the 20th win on (PLA: Lv. 60-100, Lv. 100 from 20).
- The 50th battle is Arceus itself, Lv. 100 (PLA: at a 50-win streak); beating it: flag "hi_rev_arceus".
- Points: the theme's (PLA's 3-12), spent on wishes - PLA's own, each dearer every time it's used (canon gaps G9,
  12-15; Bulbapedia's table): restore a Pokemon's HP (10, +10), all PP (30, +10), new challenges (10, +5), change your
  lead (2), double points for 20% of a Pokemon's HP (2), and one status a round, at random, put on the next foe even if
  its type would stop it: poison / frostbite / burn (2, +2), paralysis / drowsiness (5, +3).
- Prizes when a Reverie ends: an Exp. Candy L for every 5 wins; 5 / 5 / 10 more at 30 / 40 / 50 wins (PLA's extra prizes at
  those streaks); the best streak is kept ("hi_rev_best"). (PLA's Exp. Candy, Grit items, Seeds of Mastery: Exp. Candy L,
  Nuggets here.)
The themes' Pokemon: our pick from the Hisui Pokedex (the file keeps its lists in script bytecode) - area data
"HISUI_REVERIE" (dev/builders/hisui_areas.py reverie()).

Conditions "world:hisui_reverie:<arg>": "in_run" (a Reverie on), "open" (after Daybreak, none on).
Events {"world": "hisui_reverie", ...}: "enter"; "hear"; "pick": 0-2; "wish": "heal" | "reroll"; "leave".
"""
import random

RUN = "hi_rev_run"
WON = "hi_rev_won"
BEST = "hi_rev_best"
ARCEUS_AT = 50
WISHES = {"heal": (10, 10), "pp": (30, 10), "reroll": (10, 5), "lead": (2, 0), "double": (2, 0),
          "poison": (2, 2), "freeze": (2, 2), "burn": (2, 2), "paralysis": (5, 3), "sleep": (5, 3)}
WISH_NAME = {"heal": "Restore a Pokemon's HP", "pp": "Restore all PP", "reroll": "New challenges", "lead": "Change your lead",
             "double": "Double points (20% HP)", "poison": "Poison the foe", "freeze": "Frostbite on the foe",
             "burn": "Burn the foe", "paralysis": "Paralyse the foe", "sleep": "Drowsiness on the foe"}
STATUSES = ("poison", "freeze", "burn", "paralysis", "sleep")


def cost(run, wish):
    base, more = WISHES[wish]
    return base + more * int((run.get("used") or {}).get(wish, 0))


def _new_round(run, rng=None):
    """Each round one status wish is on offer, at random (PLA)."""
    run["status"] = (rng or random).choice(STATUSES)
MILESTONES = {30: 5, 40: 5, 50: 10}


def data(game):
    return game.loader.area_data.get("HISUI_REVERIE") or {}


def _flags(game):
    return game.story_manager.story_flags


def _run(game):
    r = _flags(game).get(RUN)
    return r if isinstance(r, dict) else None


def condition(story, arg):
    r = story.story_flags.get(RUN)
    if arg == "in_run":
        return isinstance(r, dict)
    if arg == "open":
        return bool(story.story_flags.get("hi_daybreak")) and not isinstance(r, dict)
    return False


def level(wins):
    return 100 if wins >= 20 else min(100, 60 + 2 * wins)


def offers(game, run, rng=None):
    """Three challenges: [theme index, species, points] - or Arceus alone at the 50th battle."""
    rng = rng or random.Random()
    themes = data(game).get("themes") or []
    if run["wins"] + 1 == ARCEUS_AT:
        return [[-1, 493, 20]]
    out = []
    for i in rng.sample(range(len(themes)), min(3, len(themes))):
        t = themes[i]
        out.append([i, rng.choice(t["pool"]), t["points"]])
    return out


def _name(game, i):
    return "Arceus" if i < 0 else (data(game).get("themes") or [])[i]["name"]


def _resolve(game):
    """After a battle: a win goes on (points, new challenges); a loss ends the Reverie. Returns lines, or None."""
    run = _run(game)
    if not run or not run.get("pending"):
        return None
    f = _flags(game)
    won = bool(f.pop(WON, False))
    pend = run.pop("pending")
    if not won:
        return _end(game, ["It is a pity, but thy challenge hath come to an end."])
    run["wins"] += 1
    won_pts = int(pend[2]) * (2 if run.pop("double", False) else 1)
    run["points"] += won_pts
    f[BEST] = max(int(f.get(BEST) or 0), run["wins"])
    out = ["In battle number %d, victory is thine. I grant thee %d points." % (run["wins"], won_pts)]
    if pend[0] < 0:
        f["hi_rev_arceus"] = True
        out.append("Thou hast bested me. So long as thou hast the will to fight, I shall be thine opponent.")
    run["offers"] = offers(game, run)
    _new_round(run)
    return out


def _end(game, out):
    f = _flags(game)
    run = f.pop(RUN, None) or {}
    wins = int(run.get("wins") or 0)
    prize = wins // 5 + sum(n for at, n in MILESTONES.items() if wins >= at)
    if prize:
        game.story_manager.add_item("EXP_CANDY_L", prize)
    if wins >= 10:
        game.story_manager.add_item("NUGGET", wins // 10)
    return out + ["Thy victories this time number %d." % wins] + (
        ["{player_name} received %d Exp. Candy L%s%s." % (prize, "",
                                                         " and %d Nugget%s" % (wins // 10, "" if wins // 10 == 1 else "s")
                                                         if wins >= 10 else "")] if prize else []) + [
        "Fare thee well. Until we meet again. (You wake in your bed.)"]


def hear(game):
    run = _run(game)
    return ["Battle number %d is upon thee. Thou hast %d points." % (run["wins"] + 1, run["points"])] + [
        "%s: %s - %d points." % (("First", "Second", "Third")[n], _name(game, o[0]), o[2]) for n, o in enumerate(run["offers"])]


def _battle(state, game, run, o, lines):
    from src.states.overworld.common import _say_then, _start_event_battle
    lv = 100 if o[0] < 0 else level(run["wins"])
    info = {"name": "Arceus" if o[0] < 0 else "Arceus's trial", "class": "LEGEND", "sprite": "mon:493",   # (Arceus itself, not a trainer picture)
            "team": [int(o[1])], "levels": [lv], "rewards": {"balls": 0},
            "dialogue": {"player_won": ["Thou art truly skilled."]}}
    _flags(game).pop(WON, None)
    run["pending"] = o
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), WON)
    st = run.pop("inflict", None)
    if st:   # (a wish's status on the foe, whatever its type)
        b = getattr(intro, "next_state", None) or intro
        for mon in [m for m in (getattr(b, "opponent_team", None) or [getattr(b, "opponent_pokemon", None)]) if m is not None]:
            mon.status = st
            if st == "sleep":
                mon.sleep_turns = 3
    _say_then(state, [s.replace("{player_name}", game.player_name) for s in lines], lambda: game.change_state(intro))


def event(state, ev, lines, show):
    game = state.game
    f = _flags(game)

    def say(ls):
        show([s.replace("{player_name}", game.player_name) for s in list(lines or []) + list(ls)])

    if ev.get("enter"):
        if _run(game):
            return say(hear(game))
        from src.world import frontier
        frontier.heal(game)
        run = {"wins": 0, "points": 0, "used": {}}
        run["offers"] = offers(game, run)
        _new_round(run)
        f[RUN] = run
        return say(["Welcome to the Eternal Battle Reverie.",
                    "I bestow upon thee this test of skill and luck. See how long thou canst remain victorious."]
                   + hear(game))
    told = _resolve(game)
    run = _run(game)
    if run is None:
        return say(told or ["(Only a quiet room. The voice is gone.)"])
    if ev.get("leave"):
        return say((told or []) + _end(game, ["Understood. I look forward to thy future efforts."]))
    if ev.get("wish"):
        if told:
            return say(told + hear(game))
        return wish_menu(state, game, run, say, ev["wish"])
    if ev.get("pick") is not None:
        if told:   # (a battle just ended: hear the new challenges first)
            return say(told + hear(game))
        n = int(ev["pick"])
        if n >= len(run["offers"]):
            return say(hear(game))
        o = run["offers"][n]
        return _battle(state, game, run, o, list(lines or []) + ["%s! Demonstrate thy power." % _name(game, o[0])])
    say((told or []) + hear(game))


def wishes_now(run):
    """The wishes on offer this round: [(wish, cost)]."""
    out = [(w, cost(run, w)) for w in ("heal", "pp", "reroll", "lead", "double")]
    st = run.get("status")
    if st in STATUSES:
        out.insert(3, (st, cost(run, st)))
    return out


def wish_menu(state, game, run, say, pick="menu"):
    """Make a wish: the list with this round's costs, then the Pokemon it's for where it needs one."""
    from src.states.systems.pick_list import PickListState
    story = game.story_manager
    now = dict(wishes_now(run))

    def grant(w, i=None):
        c = now[w]
        if run["points"] < c:
            return say(["Thou hast not sufficient points. (%d needed, %d held)" % (c, run["points"])])
        team = story.player_team
        mon = team[i] if i is not None else None
        if w == "heal":
            mon.current_hp = mon.get_max_hp()
            if hasattr(mon, "cure_status"):
                mon.cure_status()
        elif w == "pp":
            for p in team:
                if p is not None:
                    p.pp = {}
        elif w == "reroll":
            run["offers"] = offers(game, run)
        elif w == "lead":
            team.insert(0, team.pop(i))
        elif w == "double":
            mon.current_hp = max(1, mon.current_hp - mon.get_max_hp() // 5)
            run["double"] = True
        elif w in STATUSES:
            run["inflict"] = w
        run["points"] -= c
        run.setdefault("used", {})[w] = int(run["used"].get(w, 0)) + 1
        say(["I have granted thy wish."] + hear(game))

    def chose(w):
        if w is None or w not in now:
            return say(hear(game))
        if w in ("heal", "lead", "double"):
            mons = [(p.display_name.upper() + ("  %d/%d" % (p.current_hp, p.get_max_hp())), i)
                    for i, p in enumerate(story.player_team) if p is not None and (w != "double" or p.current_hp > p.get_max_hp() // 5)]
            if not mons:
                return say(["None of thy Pokemon can bear that."])
            return game.change_state(PickListState(game, state, WISH_NAME[w].upper(), mons,
                                                   lambda i: say(hear(game)) if i is None else grant(w, i)))
        grant(w)
    if pick in now:
        return chose(pick)
    game.change_state(PickListState(game, state, "WISHES - %d POINTS" % run["points"],
                                    [("%s (%d)" % (WISH_NAME[w], c), w) for w, c in wishes_now(run)], chose))
