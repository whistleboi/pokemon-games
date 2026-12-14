"""The Kaizo House: the fan game Pokemon Orre 2.1.1's hardest door, behind the Battle Frontier's "CAREFUL!!!" sign (Orre
canon gaps G7b, 12-14; the maps are ORRE_BATTLE_FRONTIER's floors 4-11, kanto_handoff/orre_map_tools/towns.py, and their
people and scenes dev/builders/town_maps/orre_story.py _g7b).

As in the fan game:
- each of the six rooms' trainer fights you as you come in: a double battle, no Bag, every Pokemon at your best Pokemon's
  level + 1 (to 100; the Lv 5 Endeavor ones stay at 5). Channeler Liz has three teams and Pokemaniac Glaz two: one at random.
- lose any of them and the run starts over: all six fight again (the fan's variable 120 back to 0).
- hidden Lv 100 Pokemon wait on some tiles (Regirock, Registeel, Regieleki, Wailord, Tentacruel) and a Lv 5 Kangaskhan
  with Endeavor and a Focus Sash; you can't run. Here each is gone once beaten or caught.
- beat all six and the man at the door gives you a Lv 100 Shedinja (Endeavor, ExtremeSpeed, Odor Sleuth, Safeguard).

event(): {"world": "orre_kaizo", "kaizo": "room", "room": n} | {"kaizo": "trap", "trap": name} | {"kaizo": "prize"}
condition(): "world:orre_kaizo:room<n>" (that room's trainer not yet beaten this run), "world:orre_kaizo:prize"."""
import random

FLAG = "orre_kaizo_%d"
PENDING = "orre_kaizo_pending"   # (the room whose battle began last: no win flag after it means you lost)
PRIZE = "orre_kaizo_prize"
EVENT_HANDLES = ("flag",)


def P(pid, moves, item=None, nature=None, level=None):
    return {"id": pid, "moves": moves, "item": item, "nature": nature, "level": level}


# The fan game's own teams (its trainers.dat; all Lv 100 there, scaled to you as its events do)
ROOMS = {
    1: {"name": "Liz", "class": "CHANNELER", "sprite": "channeler.png", "teams": [
        [P(356, ["PROTECT", "CONFUSE-RAY", "REST", "SPITE"], "EVIOLITE", "CALM"),
         P(245, ["REST", "PROTECT", "REFLECT", "SHEER-COLD"], "LEFTOVERS", "BOLD"),
         P(145, ["PROTECT", "ROOST", "LIGHT-SCREEN", "THUNDER-WAVE"], "MENTAL_HERB"),
         P(144, ["PROTECT", "ROOST", "LIGHT-SCREEN", "SHEER-COLD"], "LEFTOVERS"),
         P(321, ["REST", "PROTECT", "GROWL", "AMNESIA"], "LEFTOVERS"),
         P(477, ["PROTECT", "CONFUSE-RAY", "REST", "SPITE"], "MENTAL_HERB")],
        [P(302, ["PROTECT", "CONFUSE-RAY", "DOUBLE-TEAM"], "BRIGHT_POWDER"),
         P(198, ["PROTECT", "CONFUSE-RAY", "THUNDER-WAVE", "DOUBLE-TEAM"], "EVIOLITE"),
         P(313, ["PROTECT", "CONFUSE-RAY", "THUNDER-WAVE", "DOUBLE-TEAM"], "FOCUS_SASH"),
         P(314, ["PROTECT", "CONFUSE-RAY", "THUNDER-WAVE", "DOUBLE-TEAM"], "FOCUS_SASH"),
         P(113, ["MINIMIZE", "SOFT-BOILED", "THUNDER-WAVE", "CHARM"], "EVIOLITE"),
         P(304, ["ENDEAVOR"], "BERRY_JUICE", level=5)],
        [P(110, ["SMOKESCREEN", "DOUBLE-TEAM", "PROTECT", "PAIN-SPLIT"], "BRIGHT_POWDER"),
         P(189, ["SLEEP-POWDER", "DOUBLE-TEAM", "PROTECT", "LEECH-SEED"], "FOCUS_SASH"),
         P(286, ["SPORE", "DOUBLE-TEAM", "PROTECT", "LEECH-SEED"], "FOCUS_SASH"),
         P(465, ["SLEEP-POWDER", "DOUBLE-TEAM", "PROTECT", "PAIN-SPLIT"], "MENTAL_HERB"),
         P(49, ["SLEEP-POWDER", "DOUBLE-TEAM", "PROTECT", "SUPERSONIC"], "FOCUS_SASH"),
         P(114, ["SLEEP-POWDER", "DOUBLE-TEAM", "PROTECT", "PAIN-SPLIT"], "EVIOLITE")]],
        "intro": ["Liz: The spirits whisper that you won't get past this room...", "Liz: Let's see how long you can last!"],
        "won": ["Liz: The spirits were wrong... Go on, the next room is waiting."]},
    2: {"name": "Glaz", "class": "POKEMANIAC", "sprite": "pokemaniac.png", "teams": [
        [P(356, ["PROTECT", "CONFUSE-RAY", "REST", "SPITE"], "EVIOLITE"),
         P(376, ["EXPLOSION"], "CHOICE_BAND"), P(143, ["SELF-DESTRUCT"], "CHOICE_BAND"),
         P(103, ["EXPLOSION", "SLEEP-POWDER", "LEECH-SEED"], "FOCUS_SASH"),
         P(477, ["PROTECT", "CONFUSE-RAY", "REST", "SPITE"], "MENTAL_HERB"),
         P(115, ["ENDEAVOR"], "FOCUS_SASH", "JOLLY", level=5)],
        [P(202, ["COUNTER", "MIRROR-COAT"], "LEFTOVERS"), P(202, ["COUNTER", "MIRROR-COAT"], "LEFTOVERS"),
         P(202, ["COUNTER", "MIRROR-COAT"], "LEFTOVERS"),
         P(200, ["PERISH-SONG", "REST", "PROTECT"], "EVIOLITE"),
         P(94, ["PERISH-SONG", "DESTINY-BOND", "PROTECT"], "FOCUS_SASH"),
         P(251, ["PERISH-SONG", "RECOVER", "PROTECT", "REST"], "MENTAL_HERB")]],
        "intro": ["Glaz: Boom! That's what my Pokemon do best!", "Glaz: Hope your team likes surprises!"],
        "won": ["Glaz: Not one boom was enough... Fine, go on through."]},
    3: {"name": "Hidez", "class": "FISHERMAN", "sprite": "fisherman.png", "teams": [
        [P(131, ["CONFUSE-RAY", "SHEER-COLD", "SCALD", "BODY-SLAM"], "LEFTOVERS"),
         P(258, ["ENDEAVOR"], "FOCUS_SASH", level=5),
         P(91, ["SHELL-SMASH", "EXPLOSION"], "FOCUS_SASH"),
         P(121, ["THUNDER-WAVE", "SCALD"], "FOCUS_SASH"),
         P(230, ["DRAGON-BREATH", "SCALD", "PROTECT"], "LEFTOVERS"),
         P(171, ["THUNDER-WAVE", "SCALD"], "FOCUS_SASH")]],
        "intro": ["Hidez: The water here runs deep, and so does my team!", "Hidez: Reel 'em in!"],
        "won": ["Hidez: The one that got away... that's you. On you go."]},
    4: {"name": "Manni", "class": "HIKER", "sprite": "hiker.png", "teams": [
        [P(332, ["DOUBLE-TEAM", "LEECH-SEED", "SEISMIC-TOSS", "SPIKY-SHIELD"], "BRIGHT_POWDER"),
         P(472, ["DOUBLE-TEAM", "TOXIC", "KNOCK-OFF", "PROTECT"], "BRIGHT_POWDER"),
         P(28, ["DOUBLE-TEAM", "TOXIC", "KNOCK-OFF", "PROTECT"], "BRIGHT_POWDER"),
         P(232, ["DOUBLE-TEAM", "TOXIC", "KNOCK-OFF", "PROTECT"], "BRIGHT_POWDER"),
         P(76, ["DOUBLE-TEAM", "TOXIC", "SEISMIC-TOSS", "PROTECT"]),
         P(51, ["DOUBLE-TEAM", "TOXIC", "SUBSTITUTE", "PROTECT"])]],
        "intro": ["Manni: Feel that sand? It's going to blow for a long, long time!", "Manni: Can you even see us in there?"],
        "won": ["Manni: The sand settles... You've earned the next room."]},
    5: {"name": "Tel", "class": "PSYCHIC", "sprite": "psychic_m.png", "teams": [
        [P(205, ["DOUBLE-TEAM", "PROTECT", "EXPLOSION", "LIGHT-SCREEN"], "LEFTOVERS"),
         P(245, ["REST", "PROTECT", "ROAR", "SHEER-COLD"]),
         P(227, ["DOUBLE-TEAM", "PROTECT", "WHIRLWIND", "ROOST"]),
         P(145, ["HURRICANE", "PROTECT", "WHIRLWIND", "ROOST"]),
         P(315, ["DOUBLE-TEAM", "PROTECT", "LEECH-SEED", "SYNTHESIS"], "EVIOLITE"),
         P(144, ["ROOST", "PROTECT", "ROAR", "SHEER-COLD"])]],
        "intro": ["Tel: I saw you coming... and I saw you lose.", "Tel: Let's make it come true!"],
        "won": ["Tel: My vision was clouded... The last room is yours to face."]},
    6: {"name": "Chaz", "class": "COOLTRAINER", "sprite": "acetrainer_m.png", "teams": [
        [P(227, ["TOXIC", "PROTECT", "BRAVE-BIRD", "ROOST"], None, "IMPISH"),
         P(59, ["FLARE-BLITZ", "ROAR", "CLOSE-COMBAT"], "ASSAULT_VEST"),
         P(149, ["DRAGON-CLAW", "EXTREME-SPEED", "AQUA-TAIL", "THUNDER-WAVE"], "YACHE_BERRY"),
         P(243, ["THUNDERBOLT", "AURA-SPHERE", "CALM-MIND", "EXTRASENSORY"], "AIR_BALLOON"),
         P(385, ["IRON-HEAD", "BODY-SLAM", "ICE-PUNCH", "FIRE-PUNCH"], "ASSAULT_VEST"),
         P(381, ["PSYCHIC", "DRACO-METEOR", "ICE-BEAM", "RECOVER"], "SOUL_DEW")]],
        "intro": ["Chaz: Nobody's made it this far in a long time.", "Chaz: No tricks from me. Just the strongest team I've got!"],
        "won": ["Chaz: ...You did it. You really beat the Kaizo House!", "Chaz: Go back to the start. Someone there wants to see you."]},
}

# The hidden ones (the fan's touch events): Lv 100 unless said, you can't run
TRAPS = {
    "regirock": {"id": 377, "name": "Regirock", "level": 100, "moves": ["THUNDER-WAVE", "EXPLOSION"], "mint": "ADAMANT"},
    "registeel": {"id": 379, "name": "Registeel", "level": 100, "moves": ["THUNDER-WAVE", "EXPLOSION"], "mint": "ADAMANT"},
    "regieleki": {"id": 894, "name": "Regieleki", "level": 100, "moves": ["THUNDER-WAVE", "EXPLOSION"], "mint": "JOLLY"},
    "wailord": {"id": 321, "name": "Wailord", "level": 100, "moves": ["PROTECT", "EXPLOSION", "SCALD"], "mint": "ADAMANT"},
    "tentacruel": {"id": 73, "name": "Tentacruel", "level": 100, "moves": ["PROTECT", "TOXIC", "SCALD", "SUPERSONIC"], "mint": "CALM"},
    "kangaskhan": {"id": 115, "name": "Kangaskhan", "level": 5, "moves": ["ENDEAVOR"], "mint": "JOLLY", "item": "FOCUS_SASH"},
}


def trap_flag(name):
    return f"orre_kaizo_trap_{name}"


def _flags(story):
    return story.story_flags


def top_level(story):
    return max((int(p.level) for p in (getattr(story, "player_team", None) or []) if p), default=5)


def check_loss(story):
    """The last Kaizo battle ended with no win: the run starts over (the fan's variable 120 back to 0)."""
    f = _flags(story)
    n = f.get(PENDING)
    if n and not f.get(FLAG % int(n)):
        for i in ROOMS:
            f.pop(FLAG % i, None)
        f.pop(PENDING, None)
        return True
    if n:
        f.pop(PENDING, None)
    return False


def condition(story, arg):
    check_loss(story)
    f = _flags(story)
    arg = str(arg)
    if arg.startswith("room"):
        return not f.get(FLAG % int(arg[4:]))
    if arg == "prize":
        return all(f.get(FLAG % i) for i in ROOMS) and not f.get(PRIZE)
    if arg.startswith("trap:"):
        return not f.get(trap_flag(arg[5:]))
    return False


def team_info(story, n, rng=random):
    """Room n's trainer as a story battle: one of its teams, at your best level + 1."""
    r = ROOMS[n]
    team = rng.choice(r["teams"])
    lv = min(100, top_level(story) + 1)
    info = {"name": r["name"], "class": r["class"], "sprite": r["sprite"],
            "team": [p["id"] for p in team], "levels": [p["level"] or lv for p in team],
            "team_moves": [p["moves"] for p in team], "team_items": [p["item"] for p in team],
            "team_natures": [p["nature"] for p in team],
            "double": True, "no_bag": True, "rewards": {"balls": 0},
            "dialogue": {"player_won": list(r["won"])}}
    return info


def _room(state, ev, lines, show):
    from src.states.overworld.common import _start_event_battle, _say_then
    game, story = state.game, state.game.story_manager
    n = int(ev["room"])
    check_loss(story)
    if _flags(story).get(FLAG % n):
        show(list(ROOMS[n]["won"]))
        return
    info = team_info(story, n)

    def go():
        _flags(story)[PENDING] = n
        game.change_state(_start_event_battle(game, story.current_area_key, dict(info, _intro_lines=list(ROOMS[n]["intro"])), FLAG % n))
    _say_then(state, list(lines or []), go) if lines else go()


def _trap(state, ev, lines, show):
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    game = state.game
    name = ev["trap"]
    t = TRAPS[name]
    raw = game.loader.fetch_specific(int(t["id"]), "normal")
    mon = Pokemon(raw, game.assets, size_mult=2.0)
    mon.level = int(t["level"])
    mon.moves = list(t["moves"])
    mon.mint = t["mint"]
    if t.get("item"):
        mon.held_item = t["item"]
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = WildBattleState(game, mon, game.story_manager.current_area_key, is_boss_battle=True)
        battle.victory_flag = trap_flag(name)
        game.change_state(battle)
    _say_then(state, list(lines or []) or [f"Huh?! A wild {t['name']} was hiding here!"], go)


def _prize(state, ev, lines, show):
    from src.world import story_events
    game, story = state.game, state.game.story_manager
    f = _flags(story)
    if f.get(PRIZE) or not all(f.get(FLAG % i) for i in ROOMS):
        return
    before = len(story.player_team)
    said = story_events.gift_pokemon(game, 292, 100, "LUM_BERRY", None, True)
    mon = story.player_team[-1] if len(story.player_team) > before else next(
        (p for p in reversed(story.pc_pokemon) if p and p.id == 292 and int(p.level) == 100), None)
    if mon is not None:
        mon.moves = ["ENDEAVOR", "EXTREME-SPEED", "ODOR-SLEUTH", "SAFEGUARD"]
        mon.mint = "JOLLY"
    f[PRIZE] = True
    show(list(lines or []) + [said])


def event(state, ev, lines, show):
    kind = ev.get("kaizo")
    if kind == "room":
        _room(state, ev, lines, show)
    elif kind == "trap":
        _trap(state, ev, lines, show)
    elif kind == "prize":
        _prize(state, ev, lines, show)
    else:
        show(list(lines or []))
    return True
