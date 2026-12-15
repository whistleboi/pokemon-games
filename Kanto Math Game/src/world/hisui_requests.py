"""Hisui's side requests (Legends: Arceus's requests 1-94; Hisui batch 9, hisui-2, 12-02): the pieces the plain map events
can't do. The requests themselves are people in dev/builders/town_maps/hisui.py's "batch 9: requests" block (flags
hi_rq<number>_task / _done; the game's own shown request numbers).

Conditions "world:hisui_requests:<arg>":
- "item:<KEY>:<n>": at least n of an item (Poke Balls: the story's ball count, "POKE_BALLS").
- "gender:<id>:<M|F>": a Pokemon of that species and gender with you.
- "move_type:<TYPE>": a Pokemon with you knows a move of that type (#42: a Water-type move).
- "form:<id>:<form>": a Pokemon of that species and form with you ("normal" = its plain form: West Sea Shellos).
- "size_over:<id>:<n>": a Pokemon of that species bigger than n (its 0-255 size; #4 Dorian's Buizel).
- "caught_in:<id>:<AREA>": a Pokemon of that species caught in that area (#57 Almous's Combee).
- "fresh:<flag>": a daily meeting not had today (a "meet" with "daily": the flag holds the day it was last met).
- "starter:<id>": the Hisui starter you picked was that one (the starter screen's flag "starter_hisui").
Events {"world": "hisui_requests", ...}:
- "give": <species>, "flag", "gift", "lines": hand over one of that species from your team (never your last Pokemon).
- "take": {item: n}, "flag", "gift", "also_flags", "lines": hand over items (Poke Balls: the story's ball count).
- "meet": <species>, "level", "flag", "at", "shiny": a set Pokemon at a spot meets you on the map (once: the flag).
- "douse": n, "of": count, "prefix", "done": one of a ring of fires put out with mud (flag prefix + n); all `of` out ->
  the "done" flag (Heatran's fire barrier in the Lava Dome Sanctum, Jordan 12-02).
- "horde": [species, ...], "level", "flag": several wild Pokemon at once (src/states/battle_horde.py) - Seaside Hollow's
  three Phione (Jordan 12-02).
"""


def _count(story, key):
    if key == "POKE_BALLS":
        return int(getattr(story, "balls_left", 0) or 0)
    return int((story.inventory or {}).get(key, 0) or 0)


def condition(story, arg):
    if arg.startswith("item:"):
        _, key, n = arg.split(":")
        return _count(story, key) >= int(n)
    if arg.startswith("move_type:"):
        want = arg[10:].upper()
        moves = story.game.assets.moves if hasattr(story.game.assets, "moves") else {}
        if not moves:
            import json, os
            moves = json.load(open(os.path.join("assets", "data", "moves.json"), encoding="utf-8"))
        return any(p and any(str((moves.get(str(m).upper()) or {}).get("type", "")).upper() == want
                             for m in (getattr(p, "moves", None) or [])) for p in story.player_team)
    if arg.startswith("form:"):
        _, sid, form = arg.split(":")
        return any(p and int(p.id) == int(sid) and str(getattr(p, "form", "normal") or "normal").lower() == form.lower()
                   for p in story.player_team)
    if arg.startswith("size_over:"):
        _, sid, n = arg.split(":")
        return any(p and int(p.id) == int(sid) and int(getattr(p, "size", 0) or 0) > int(n) for p in story.player_team)
    if arg.startswith("caught_in:"):
        _, sid, area = arg.split(":")
        return any(p and int(p.id) == int(sid) and getattr(p, "caught_area", None) == area for p in story.player_team)
    if arg.startswith("fresh:"):
        import datetime
        return story.story_flags.get(arg[6:]) != datetime.date.today().isoformat()
    if arg.startswith("starter:"):
        return int(story.story_flags.get("starter_hisui") or 0) == int(arg[8:])
    if arg.startswith("gender:"):
        _, sid, g = arg.split(":")
        return any(p and int(p.id) == int(sid) and str(getattr(p, "gender", "")).upper() == g.upper()
                   for p in story.player_team)
    return False


def _gift(game, gift, out):
    story = game.story_manager
    for item, qty in (gift or {}).items():
        story.add_item(item, qty)
        out.append("%s received %s%s!" % (game.player_name, "" if qty == 1 else "%d " % qty,
                                          item.replace("_", " ").title() + ("s" if qty > 1 and not item.endswith("S") else "")))


EVENT_HANDLES = ("flag", "gift_item")   # (its events' flag is set only when the request succeeds: common.py leaves it here)


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    out = [s.replace("{player_name}", game.player_name) for s in (lines or [])]
    if ev.get("give"):
        sid = int(ev["give"])
        team = [p for p in story.player_team if p]
        big = int(ev.get("min_size", -1))   # (a size it must beat: #4)
        mon = next((p for p in reversed(team) if int(p.id) == sid and int(getattr(p, "size", 0) or 0) > big), None)
        if mon is None or len(team) < 2:
            return show(out[:0] + ["(You need a %s with you - and someone else to keep you company.)"
                                   % game.loader.fetch_specific(sid).get("name", "Pokemon").title()])
        story.player_team[story.player_team.index(mon)] = None
        story.player_team[:] = [p for p in story.player_team if p is not None]
        out.append("You handed over %s." % getattr(mon, "name", "the Pokemon"))
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        _gift(game, ev.get("gift"), out)
        return show(out)
    if ev.get("take"):   # (items handed over - Poke Balls from the story's ball count)
        for key, qty in ev["take"].items():
            if _count(story, key) < int(qty):
                return show(["(You need %d %s.)" % (int(qty), key.replace("_", " ").title())])
        for key, qty in ev["take"].items():
            if key == "POKE_BALLS":
                story.balls_left = int(getattr(story, "balls_left", 0) or 0) - int(qty)
            else:
                story.inventory[key] = story.inventory.get(key, 0) - int(qty)
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        for f in ev.get("also_flags") or []:
            story.story_flags[f] = True
        _gift(game, ev.get("gift"), out)
        return show(out)
    if ev.get("douse"):
        f = story.story_flags
        f[ev["prefix"] + str(ev["douse"])] = True
        left = sum(1 for i in range(1, int(ev["of"]) + 1) if not f.get(ev["prefix"] + str(i)))
        out.append("You scoop up wet mud and hurl it - the flames hiss out!")
        if left:
            out.append("(%d fire%s still burning around Heatran.)" % (left, "" if left == 1 else "s"))
        else:
            f[ev["done"]] = True
            out.append("The last fire dies. Heatran stirs - nothing stands between you now!")
        return show(out)
    if ev.get("horde"):
        from src.pokemon.data import Pokemon
        from src.states.battle_horde import HordeBattleState
        mons = []
        for sid in ev["horde"]:
            p = Pokemon(game.loader.fetch_specific(int(sid)), game.assets, size_mult=3.125)
            p.level = int(ev.get("level") or 20)
            p.current_hp = p.get_max_hp()
            mons.append(p)
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        battle = HordeBattleState(game, mons, story.current_area_key)
        if out:
            from src.states.overworld.common import _say_then
            return _say_then(state, out, lambda: game.change_state(battle))
        return game.change_state(battle)
    if ev.get("meet"):
        if ev.get("flag"):
            import datetime
            story.story_flags[ev["flag"]] = datetime.date.today().isoformat() if ev.get("daily") else True
        from src.pokemon.data import Pokemon
        raw = game.loader.fetch_specific(int(ev["meet"]), is_shiny=bool(ev.get("shiny")))
        p = Pokemon(raw, game.assets, size_mult=3.125)
        p.level = int(ev.get("level") or 20)
        if ev.get("shiny"):
            p.is_shiny = True
        p.current_hp = p.get_max_hp()
        if not hasattr(state, "_meet_wild"):
            return show(out + ["A %s appears!" % getattr(p, "name", "Pokemon")])
        from src.dungeon.core import Mover
        x, y = ev.get("at") or (0, 0)
        m = Mover("wild", int(x), int(y) + 1, p)
        state.run.floor.movers.append(m)
        if hasattr(state, "_sync_figures"):
            state._sync_figures()
        state._meet_wild(m)
