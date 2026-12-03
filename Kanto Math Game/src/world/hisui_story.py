"""Hisui's own story conditions and events (12-01, the pilot; kanto_handoff/ROADMAP_HISUI.md), through main's region
hook: condition "world:hisui_story:<arg>", event {"world": "hisui_story", ...}.

Conditions:
- "female_player" / "male_player": the Survey Corps partner is Rei for a girl and Akari for a boy (PLA's own rule; our
  characters by look, unova_story.female).
- "caught:<id>": that species caught (in the Pokedex as caught), anywhere.
- "caught_all:<id>,<id>,...": every one of them caught (Kamado's entry trial: Bidoof, Starly, Shinx).
- "laventon_three": all three of Laventon's runaways caught back on Prelude Beach.
- "dex_complete": every Hisui Pokedex entry caught (REGION_START.HISUI.dex_list, Hisuian forms by their own ids), bar
  Phione / Manaphy / Darkrai / Shaymin - the Azure Flute's mission (batch 7).
- "banished": Kamado has banished you (hi_banished) and you're not yet taken back (hi_reinstated) - Jubilife shut.
- "rank:<n>": the Galaxy Team star rank reached (story.badges["HISUI"] holds "STAR_1".."STAR_10").
- "weather:<rain|snow|sun|clear>": the weather where you are now (src/world/seasons.py: Hisui's climate, a story's
  storm; hisui-2, batch 8).

Events:
- {"world": "hisui_story", "press": [door, mark]}: a mark pressed on one of Snowpoint Temple's doors (SEALS): the door
  opens (flag hi_door_<door>) once the whole order is pressed right; a wrong mark starts it again.
- {"world": "hisui_story", "runaway": <species>}: one of Laventon's three caught back (Prelude Beach) - a flag each.
- {"world": "hisui_story", "rank": <n>}: the Galaxy Team rank goes up to n stars (Cyllene; the obedience level and the
  badge case's star page follow: REGION_START "ranks" / "obey_levels").
"""
from src.world.unova_story import female

RUNAWAYS = (722, 155, 501)
DEX_EXTRAS = {489, 490, 491, 492, 493}   # (and Arceus itself: the Azure Flute is how you meet it - 12-02, the encyclopedia's #14)   # (Phione, Manaphy, Darkrai, Shaymin: not needed for "dex_complete" - batch 7's Arceus)
# Snowpoint Temple's great doors (2F): the titans' marks in order, as the statues before each show (PLA's own orders)
SEALS = {"d1": ("ROCK", "STEEL", "ICE"), "d2": ("ICE", "ROCK", "STEEL", "ROCK", "ICE"),
         "d3": ("STEEL", "ICE", "ROCK", "ICE", "STEEL", "ROCK")}   # (Rowlet, Cyndaquil, Oshawott: Laventon's three, lost on Prelude Beach)


def caught_ids(story):
    dex = story.game.data.data.get("pokedex", {}) or {}
    return {v.get("id") for v in dex.values() if isinstance(v, dict) and v.get("caught", True)}


def rank(story):
    return sum(1 for b in (story.badges.get("HISUI") or []) if str(b).startswith("STAR_"))


def condition(story, arg):
    if arg == "female_player":
        return female(story)
    if arg == "male_player":
        return not female(story)
    if arg.startswith("caught_all:"):
        have = caught_ids(story)
        return all(int(x) in have for x in arg[11:].split(","))
    if arg.startswith("caught:"):
        return int(arg[7:]) in caught_ids(story)
    if arg == "laventon_three":
        return all((story.story_flags or {}).get("hi_runaway_%d" % s) for s in RUNAWAYS)
    if arg == "dex_complete":   # (every Hisui Pokedex entry caught, bar the four PLA gives only from other games' saves)
        want = set(story.get_region_start("HISUI").get("dex_list") or []) - DEX_EXTRAS
        return bool(want) and want <= caught_ids(story)
    if arg == "banished":   # (Kamado's banishment, batch 6: Jubilife shut to you till you're taken back)
        flags = story.story_flags or {}
        return bool(flags.get("hi_banished")) and not flags.get("hi_reinstated")
    if arg.startswith("rank:"):
        return rank(story) >= int(arg[5:])
    if arg.startswith("weather:"):
        from src.world import seasons
        now = seasons.area_weather(story.game, story.current_area_key)
        return (now or "CLEAR") == arg[8:].upper()
    return False


# (12-02: what of a world event this module sees to itself - common._run_story_event does the rest: Mai's flute and the ranks: set here)
EVENT_HANDLES = ("flag", "gift_item")


def press(story, door, mark):
    """A mark pressed on a temple door (SEALS): right so far, all of it, or wrong - start again. -> what it says."""
    want = SEALS[door]
    seq = list(story.story_flags.get("hi_seq_" + door) or []) + [mark]
    if tuple(seq) != want[:len(seq)]:
        story.story_flags["hi_seq_" + door] = []
        return "The panels flash... and go dark. (Start again from the first mark.)"
    if len(seq) == len(want):
        story.story_flags["hi_seq_" + door] = []
        story.story_flags["hi_door_" + door] = True
        return "The panels glow - and the great door grinds open!"
    story.story_flags["hi_seq_" + door] = seq
    return "The %s panel lights up. (%d of %d)" % (mark.title(), len(seq), len(want))


def event(state, ev, lines, show):
    story = state.game.story_manager
    out = list(lines or [])
    # (the story-event runner hands a "world" event straight here, before its own "flag" / "gift_item" handling - so set
    #  them here: Mai's Celestica Flute and Mind Plate, Cyllene's rank flags; 12-02)
    if ev.get("flag"):
        story.story_flags[ev["flag"]] = True
    for _k, _n in (ev.get("gift_item") or {}).items():
        story.add_item(_k, int(_n))
    if ev.get("runaway"):
        sid = int(ev["runaway"])
        story.story_flags["hi_runaway_%d" % sid] = True
        left = sum(1 for s in RUNAWAYS if not story.story_flags.get("hi_runaway_%d" % s))
        out.append("Laventon: Splendid! Only %d more to go!" % left if left else
                   "Laventon: That's all three! Come, come - back to me, if you would!")
    if ev.get("press"):   # (a mark pressed on a temple door: right so far, all of it, or wrong - start again)
        out.append(press(story, *ev["press"]))
    if ev.get("panel"):   # (a temple door's three panels: pick the one to press - one person on the map, a pick of three; a map
        door = ev["panel"]   #  spot can't hold three people at once, 12-02)
        from src.states.systems.pick_list import PickListState
        game = state.game

        def pushed(mark):
            if mark:
                show([press(story, door, mark)])
        pick = PickListState(game, state, "PRESS WHICH MARK?", [(m.title(), m) for m in ("ROCK", "STEEL", "ICE")], pushed)
        pick.panel_door = door   # (which door's panels: the checks read it)
        game.change_state(pick)
        return
    if ev.get("mount") is not None:   # (a ride given: you're on it - src/world/hisui_rides.py)
        story.story_flags["hi_mount"] = ev["mount"]
    if ev.get("rank"):
        n = int(ev["rank"])
        have = story.badges.setdefault("HISUI", [])
        for i in range(1, n + 1):
            if "STAR_%d" % i not in have:
                have.append("STAR_%d" % i)
        story.story_flags["unlocked_hisui_badges"] = True
        out.append("{player_name} is now a %d-star member of the Galaxy Team!" % n)
    if out:
        show([s.replace("{player_name}", state.game.player_name) for s in out])
