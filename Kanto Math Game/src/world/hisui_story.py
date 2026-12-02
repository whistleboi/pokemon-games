"""Hisui's own story conditions and events (12-01, the pilot; kanto_handoff/ROADMAP_HISUI.md), through main's region
hook: condition "world:hisui_story:<arg>", event {"world": "hisui_story", ...}.

Conditions:
- "female_player" / "male_player": the Survey Corps partner is Rei for a girl and Akari for a boy (PLA's own rule; our
  characters by look, unova_story.female).
- "caught:<id>": that species caught (in the Pokedex as caught), anywhere.
- "caught_all:<id>,<id>,...": every one of them caught (Kamado's entry trial: Bidoof, Starly, Shinx).
- "laventon_three": all three of Laventon's runaways caught back on Prelude Beach.
- "banished": Kamado has banished you (hi_banished) and you're not yet taken back (hi_reinstated) - Jubilife shut.
- "rank:<n>": the Galaxy Team star rank reached (story.badges["HISUI"] holds "STAR_1".."STAR_10").

Events:
- {"world": "hisui_story", "press": [door, mark]}: a mark pressed on one of Snowpoint Temple's doors (SEALS): the door
  opens (flag hi_door_<door>) once the whole order is pressed right; a wrong mark starts it again.
- {"world": "hisui_story", "runaway": <species>}: one of Laventon's three caught back (Prelude Beach) - a flag each.
- {"world": "hisui_story", "rank": <n>}: the Galaxy Team rank goes up to n stars (Cyllene; the obedience level and the
  badge case's star page follow: REGION_START "ranks" / "obey_levels").
"""
from src.world.unova_story import female

RUNAWAYS = (722, 155, 501)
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
    if arg == "banished":   # (Kamado's banishment, batch 6: Jubilife shut to you till you're taken back)
        flags = story.story_flags or {}
        return bool(flags.get("hi_banished")) and not flags.get("hi_reinstated")
    if arg.startswith("rank:"):
        return rank(story) >= int(arg[5:])
    return False


def _legend(state, ev, lines):
    """{"world": "hisui_story", "legend": {"id", "name", "level", "victory_flag", "noble"?: {"gauge", "balm"}}}: Dialga or
    Palkia at the Temple of Sinnoh (batch 6) - a wild boss battle you can catch it in; with "noble", the frenzied Origin
    Forme as a Noble battle (src/world/noble.py: balms and math, no catching - the Origin Ball settles it after). Then
    back to the map."""
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    from src.world import noble
    b, game = ev["legend"], state.game
    raw = game.loader.fetch_specific(int(b["id"]), b.get("form") or "normal")
    raw["name"] = raw["display_name"] = b.get("name") or raw.get("name")
    mon = Pokemon(raw, game.assets, size_mult=2.0)
    mon.level = int(b["level"])
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = WildBattleState(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key,
                                 is_boss_battle=True)
        battle.victory_flag = b["victory_flag"]
        battle.back_to_town = True
        if b.get("noble"):
            battle.noble = noble.setup(b["noble"])
            battle.no_catch = True
            battle.setup_action_menu()
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


def event(state, ev, lines, show):
    story = state.game.story_manager
    out = list(lines or [])
    if ev.get("runaway"):
        sid = int(ev["runaway"])
        story.story_flags["hi_runaway_%d" % sid] = True
        left = sum(1 for s in RUNAWAYS if not story.story_flags.get("hi_runaway_%d" % s))
        out.append("Laventon: Splendid! Only %d more to go!" % left if left else
                   "Laventon: That's all three! Come, come - back to me, if you would!")
    if ev.get("legend"):   # (a legend met at the Temple of Sinnoh: a boss battle - a Noble one with balms when it has "noble")
        return _legend(state, ev, out)
    if ev.get("press"):   # (a mark pressed on a temple door: right so far, all of it, or wrong - start again)
        door, mark = ev["press"]
        want = SEALS[door]
        seq = list(story.story_flags.get("hi_seq_" + door) or []) + [mark]
        if tuple(seq) != want[:len(seq)]:
            story.story_flags["hi_seq_" + door] = []
            out.append("The panels flash... and go dark. (Start again from the first mark.)")
        elif len(seq) == len(want):
            story.story_flags["hi_seq_" + door] = []
            story.story_flags["hi_door_" + door] = True
            out.append("The panels glow - and the great door grinds open!")
        else:
            story.story_flags["hi_seq_" + door] = seq
            out.append("The %s panel lights up. (%d of %d)" % (mark.title(), len(seq), len(want)))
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
