"""The Eternal Battle Reverie (Legends: Arceus 1.1, after Daybreak; Hisui batch 8, hisui-2, 12-02 - the Hisui session's OK).

After Daybreak, a night in your quarters: a voice calls - Arceus's endless test. Each round it offers three challenges
(the file's own 44 themes, message/English script/arceus_challenge: the eighteen types, "Strong offense", "Space and
time", "Pokemon of the lakes"...), each a lone Pokemon of that theme, worth its points. Win and go on; lose and the
Reverie ends. Your team is healed only as you enter (and by a wish).
- Levels: Lv. 60 at the first battle, +2 a win, Lv. 100 from the 20th win on (PLA: Lv. 60-100, Lv. 100 from 20).
- The 50th battle is Arceus itself, Lv. 100 (PLA: at a 50-win streak); beating it: flag "hi_rev_arceus".
- Points: the theme's (PLA's 3-12), spent on wishes: restore your team (10), new challenges (10). (PLA's other wishes -
  change your lead, a status on the foe, HP for double points - aren't in.)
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
WISHES = {"heal": 10, "reroll": 10}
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
    run["points"] += int(pend[2])
    f[BEST] = max(int(f.get(BEST) or 0), run["wins"])
    out = ["In battle number %d, victory is thine. I grant thee %d points." % (run["wins"], pend[2])]
    if pend[0] < 0:
        f["hi_rev_arceus"] = True
        out.append("Thou hast bested me. So long as thou hast the will to fight, I shall be thine opponent.")
    run["offers"] = offers(game, run)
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
        run = {"wins": 0, "points": 0}
        run["offers"] = offers(game, run)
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
        w = ev["wish"]
        cost = WISHES.get(w, 999)
        if run["points"] < cost:
            return say((told or []) + ["Thou hast not sufficient points. (%d needed, %d held)" % (cost, run["points"])])
        run["points"] -= cost
        if w == "heal":
            from src.world import frontier
            frontier.heal(game)
        else:
            run["offers"] = offers(game, run)
        return say((told or []) + ["I have granted thy wish."] + hear(game))
    if ev.get("pick") is not None:
        if told:   # (a battle just ended: hear the new challenges first)
            return say(told + hear(game))
        n = int(ev["pick"])
        if n >= len(run["offers"]):
            return say(hear(game))
        o = run["offers"][n]
        return _battle(state, game, run, o, list(lines or []) + ["%s! Demonstrate thy power." % _name(game, o[0])])
    say((told or []) + hear(game))
