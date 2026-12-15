"""Jubilife's Training Grounds after Daybreak (Legends: Arceus 1.1; Hisui batch 8, hisui-2, 12-02 - the Hisui session's OK).

The teams: area data "HISUI_TRAINING" (dev/builders/hisui_areas.py, from kanto_handoff/hisui_rom_tools/pltraining.py:
the file's trainer files). Ingo runs it, as PLA's battle portal:
- Regular battles: Bren, Wenton, Zisu, your senior, Kamado, Beni, Ingo, Ingo tougher, Mai, Sabi, Ress, Ingo with alphas
  - healed first, any number of times, no flag (PLA's own list; Ingo's alphas fight as alphas).
- The Path of Tenacity: three battles in a row against one group - the Galaxy Team (Zisu, Beni, Kamado); the Diamond Clan
  (Arezu, Melli, Adaman) after Adaman's Hope; the Pearl Clan (Lian, Gaeric, Irida) after Irida's Wish. Healed before
  the first only. As in PLA (canon gaps G9, 12-15): the three are chained - win one and the next steps up at once, no
  talking in between - and each sends out all its Pokemon at once (Systems' S10 "many": {"out": "all"}). Win all three
  and see Ingo: the group's team tier goes up (the file's five) and a prize.
- The Path of Solitude: your one Pokemon (only it with you) against the file's set foe for its species; a win marks it
  ("hi_solo_<id>"); each first win 3 Exp. Candy L, and Ingo's prizes at 10, 100 and every species - PLA's own
  (Exp. Candy L, then XL). Gared asks for the fifteen he names (PLA's requests 261-275).

Conditions "world:hisui_training:<arg>": "clan:<galaxy|diamond|pearl>" open; "solo:<id>" that species' mark;
"gared_done" all fifteen marked.
Events {"world": "hisui_training", ...}: "regular": key; "tenacity": clan; "solitude": true; "gared": true.
"""
RUN = "hi_ten_run"
WON = "hi_ten_won"
PAID = "hi_solo_paid"
CLANS = {"galaxy": None, "diamond": "hi_db_adaman_hope", "pearl": "hi_db_irida_wish"}
CLAN_NAME = {"galaxy": "the Galaxy Team", "diamond": "the Diamond Clan", "pearl": "the Pearl Clan"}
GARED = (399, 413, 900, 411, 265, 479, 129, 2047, 133, 401, 63, 315, 215, 242, 407)   # (PLA 261-275; Lilligant: Hisui's)
MILESTONES = {10: ("EXP_CANDY_L", 1), 100: ("EXP_CANDY_XL", 2), 242: ("EXP_CANDY_XL", 10)}   # (PLA's: 10, 100, all)


def data(game):
    return game.loader.area_data.get("HISUI_TRAINING") or {}


def _flags(game):
    return game.story_manager.story_flags


def condition(story, arg):
    f = story.story_flags
    if arg.startswith("clan:"):
        need = CLANS.get(arg[5:], "?")
        return need is None or bool(f.get(need))
    if arg.startswith("solo:"):
        return bool(f.get("hi_solo_" + arg[5:]))
    if arg == "gared_done":
        return all(f.get("hi_solo_%d" % s) for s in GARED)
    return False


def tier(game, clan):
    return int(_flags(game).get("hi_ten_tier_" + clan) or 1)


def _senior_name(game):
    from src.world import hisui_story
    return "Akari" if hisui_story.condition(game.story_manager, "male_player") else "Rei"


def battle_info(game, e, name=None, sprite=None):
    """A battle dict (src/states/overworld/common.py _start_event_battle) from one of the file's teams."""
    return {"name": name or e.get("name"), "class": "GALAXY_TEAM", "sprite": sprite or e.get("sprite"),
            "team": list(e["team"]), "levels": list(e["levels"]), "movesets": dict(e.get("moves") or {}),
            "rewards": {"balls": 3}, "dialogue": {"player_won": ["A fine battle!"]},
            "alpha": list(e.get("alpha") or [])}   # (the file's alphas fight as alphas: Ingo's three, Jordan 12-02)


def regular_info(game, key):
    e = dict((data(game).get("regular") or {})[key])
    if key == "senior":
        name = _senior_name(game)
        from src.world.hisui_story import RUNAWAYS   # (the starter line with you picks the team, as PLA)
        party = {getattr(p, "id", None) for p in game.story_manager.player_team if p}
        evo = {722: (722, 723, 724, 2054), 155: (155, 156, 157, 2043), 501: (501, 502, 503, 2046)}
        pick = str(game.story_manager.story_flags.get("starter_hisui") or "") or None   # (the starter screen's pick)
        if pick not in ("722", "155", "501"):   # (an old save: the starter line with you)
            pick = next((str(s) for s in RUNAWAYS if party & set(evo[s])), None)
        if pick and e.get("by_starter", {}).get(pick):
            e.update(e["by_starter"][pick])
        return battle_info(game, e, name=name, sprite=name.lower() + ".png")
    return battle_info(game, e)


def _go(state, info, flag, lines):
    from src.states.overworld.common import _say_then, _start_event_battle
    game = state.game
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), flag)
    lines = [str(s).replace("{player_name}", game.player_name) for s in (lines or ["Ingo: All aboard!"])]
    _say_then(state, lines, lambda: game.change_state(intro))


def _heal(game):
    from src.world import frontier
    frontier.heal(game)


def tenacity(state, clan, show):
    game = state.game
    f = _flags(game)
    run = f.get(RUN) if isinstance(f.get(RUN), dict) else None
    group = (data(game).get("tenacity") or {}).get(clan) or []
    if run and run.get("clan") == clan and run.get("step", 0) > 0:
        won = bool(f.pop(WON, False))
        if not won:
            f.pop(RUN, None)
            return show(["Ingo: Your Path of Tenacity ends here... but never your strength. Please ride again!"])
        if run["step"] >= len(group):
            f.pop(RUN, None)
            t = tier(game, clan)
            f["hi_ten_tier_" + clan] = min(5, t + 1)
            game.story_manager.add_item("EXP_CANDY_L", t)
            return show(["Ingo: Bravo! Excellent! You've pushed through the whole Path of Tenacity against %s!" % CLAN_NAME[clan]]
                        + (["They'll come at you harder next time."] if t < 5 else ["The very best they have - beaten!"])
                        + ["{player_name} received %d Exp. Candy L!" % t])
        run["step"] += 1   # (an old save mid-Path: the next battle from here)
    else:
        if not condition(game.story_manager, "clan:" + clan):
            return show(["Ingo: That group isn't riding with us yet."])
        _heal(game)
        run = {"clan": clan, "step": 1}
        f[RUN] = run
    f.pop(WON, None)
    from src.states.overworld.common import _say_then
    intro = _tenacity_battle(game, clan, run, group)
    _say_then(state, ["Ingo: The Path of Tenacity - %s, three in a row! No rest between stations. All aboard!"
                      % CLAN_NAME[clan]], lambda: game.change_state(intro))


def tenacity_info(game, clan, step, group=None):
    """Battle step (1-3) of a clan's Path: all its Pokemon out at once."""
    group = group or (data(game).get("tenacity") or {}).get(clan) or []
    who = group[step - 1]
    e = who["tiers"][tier(game, clan) - 1]
    info = battle_info(game, e, name=who["name"], sprite=who["sprite"])
    info["battle_options"] = {"many": {"out": "all"}}
    return info


def _tenacity_battle(game, clan, run, group):
    """The battle for this step, and once it's won the next one at once (back on the map only at the end, or a loss)."""
    from src.states.overworld.common import _start_event_battle
    info = tenacity_info(game, clan, run["step"], group)
    lines = ["Battle %d of %d: %s!" % (run["step"], len(group), info["name"])]
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=lines), WON)
    battle = getattr(intro, "next_state", None) or intro
    back = battle._back_to_map

    def _next():
        f = _flags(game)
        if f.get(WON) and getattr(battle, "player_won", True) and run["step"] < len(group) and f.get(RUN) is run:
            back()   # (the battle's own wrap-up: prizes, flags)
            f.pop(WON, None)
            run["step"] += 1
            return _tenacity_battle(game, clan, run, group)
        return back()
    battle._back_to_map = _next
    return intro


def solitude(state, show):
    game = state.game
    f = _flags(game)
    team = [p for p in game.story_manager.player_team if p and not getattr(p, "is_egg", False)]
    out = _pay(game)
    if len(team) != 1:
        return show(out + ["Ingo: The Path of Solitude is walked by one Pokemon alone. Leave the others in storage, then"
                           " come back with your chosen partner."])
    sid = str(team[0].id)
    e = (data(game).get("solitude") or {}).get(sid)
    if not e:
        return show(out + ["Ingo: Hmm... no path is laid for that Pokemon. Try another!"])
    _heal(game)
    _go(state, battle_info(game, e, name="Ingo", sprite="ingo_hisui.png"), "hi_solo_" + sid,
        out + ["Ingo: Let %s's Path of Solitude begin! All aboard!" % team[0].name])


def _pay(game):
    """Prizes for Path of Solitude wins not yet paid: 3 Exp. Candy L each, and the milestones."""
    f = _flags(game)
    paid = set(f.get(PAID) or [])
    won = {k[8:] for k, v in f.items() if k.startswith("hi_solo_") and k[8:].isdigit() and v}
    new = sorted(won - paid)
    if not new:
        return []
    story = game.story_manager
    story.add_item("EXP_CANDY_L", 3 * len(new))
    out = ["Ingo: Most splendid! I've marked %d new Pokemon in your Pokedex for the Path of Solitude." % len(new),
           "{player_name} received %d Exp. Candy L!" % (3 * len(new))]
    for n, (item, prize) in MILESTONES.items():
        if len(paid) < n <= len(won):
            story.add_item(item, prize)
            out.append("And for %d different Pokemon: %d %s!" % (n, prize, item.replace("EXP_CANDY_", "Exp. Candy ")))
    f[PAID] = sorted(won)
    return out


def gared(state, show):
    game = state.game
    f = _flags(game)
    have = [s for s in GARED if f.get("hi_solo_%d" % s)]
    if len(have) < len(GARED):
        return show(["Gared: Path of Solitude, with the fifteen I told you about! %d of %d so far - keep going!"
                     % (len(have), len(GARED))])
    if f.get("hi_gared_paid"):
        return show(["Gared: Keep enjoying the Path of Solitude - it stretches forever onward!"])
    f["hi_gared_paid"] = True
    game.story_manager.add_item("EXP_CANDY_L", 5)
    show(["Gared: All fifteen! What battles! Please, take these.", "{player_name} received 5 Exp. Candies!"])


def event(state, ev, lines, show):
    game = state.game

    def say(ls):
        show([s.replace("{player_name}", game.player_name) for s in list(lines or []) + list(ls)])

    if ev.get("regular"):
        _heal(game)
        info = regular_info(game, ev["regular"])
        return _go(state, info, None, list(lines or []) + ["Ingo: %s is aboard! All aboard!" % info["name"]])
    if ev.get("tenacity"):
        return tenacity(state, ev["tenacity"], say)
    if ev.get("solitude"):
        return solitude(state, say)
    if ev.get("gared"):
        return gared(state, say)
