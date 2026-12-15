"""Kalos's own story conditions and events (11-29, the pilot), through main's region hook: "world:kalos_story:<arg>".

- "female_player" / "male_player": X / Y's rival is Serena for a boy and Calem for a girl (our characters, by look:
  unova_story.female).
- "version_x" / "version_y": the version picked at the start (src/world/kalos_version.py)."""
import random
import time

from src.world.unova_story import female


def condition(story, arg):
    if arg == "female_player":
        return female(story)
    if arg == "male_player":
        return not female(story)
    if arg.startswith("item:"):   # (an item in the Bag: a Fossil to restore, Ambrette's lab)
        return (getattr(story, "inventory", {}) or {}).get(arg[5:], 0) > 0
    if arg.startswith("style:"):   # (X's style score at least this much: Lumiose's shops and doors, batch 7c)
        return style(story) >= int(arg[6:])
    if arg.startswith("starter:"):   # (your first partner's line: the Kanto bird that comes to the Sea Spirit's Den, batch 13)
        sid = (story.story_flags or {}).get("starter_kalos") or next((p.id for p in (story.player_team or []) if p), None)
        line = {650: 650, 651: 650, 652: 650, 653: 653, 654: 653, 655: 653, 656: 656, 657: 656, 658: 656}
        return line.get(int(sid or 0)) == int(arg[8:])
    if arg.startswith("za_starter:"):   # (your Legends Z-A starter: Chikorita / Tepig / Totodile, batch 14)
        return (story.story_flags or {}).get("za_starter") == int(arg[11:])
    if arg.startswith("mountain_seen:"):   # (at least this many of the Mountain Kalos Pokedex seen: Dendemille's Shell Bell, X)
        return len(mountain_seen(story)) >= int(arg[14:])
    if arg.startswith("za_partner:"):   # (your Team MZ partner, picked at the Lumiose start: taunie / urbain - 12-01;
        r = (getattr(story, "region_rivals", None) or {}).get("LUMIOSE") or {}   #  no pick yet: by look, as Z-A)
        who = str(r.get("character") or ("sd_urbain" if female(story) else "sd_taunie"))
        return who == "sd_" + arg[11:]
    if arg.startswith("wz_alpha:"):   # (a Wild Zone's fixed Alpha not met today, wz_alpha:<zone>:<k> - gap G10)
        from src.world import kalos_wild_zones as _wz
        _a, n, k = arg.split(":")
        return not (story.story_flags or {}).get(_wz.alpha_flag(int(n), int(k)))
    if arg == "za_mode":   # (Legends Z-A on the Lumiose maps: the Lumiose City region is being played - 12-01)
        return bool((story.story_flags or {}).get("lumiose_active"))
    if arg.startswith("plot:"):   # (a Berry plot's stage, plot:<n>:<stage>: its look, Route 7's Berry fields - Batch 15)
        from src.world import berry_farm
        _p, n, st = arg.split(":")
        return berry_farm.stage(story, int(n)) == st
    if arg.startswith("weekday:"):   # (that day of the week by the real clock, 0 Monday: the hotels' ribbon Tourists, Batch 15)
        import datetime
        return datetime.date.today().weekday() == int(arg[8:])
    if arg == "e4_again":   # (all four Elite Four beaten in this round of League rematches: Diantha's rematch opens, 12-01)
        return all((story.story_flags or {}).get("xy_e4r_" + n) for n in ("malva", "siebold", "wikstrom", "drasna"))
    if arg.startswith("hof_with:"):   # (a Kalos Hall of Fame team with this species in it: Sycamore's other Charizardite, 12-01)
        want = int(arg[9:])
        return any(str(r.get("region")).upper() == "KALOS" and any(int(p.get("id") or 0) == want for p in r.get("team") or [])
                   for r in (story.story_flags or {}).get("hall_of_fame_records") or [])
    if arg in ("version_x", "version_y"):   # (the version picked at the start: src/world/kalos_version.py)
        return (story.story_flags or {}).get("kalos_version") == arg[-1].upper()
    return False


MOUNTAIN_FROM = 306   # (X's Kalos Pokedex in our dex_list: Central, then Coastal (to Moltres), then the Mountain dex's 151)


def mountain_seen(story):
    """The Mountain Kalos Pokedex's Pokemon you've seen or caught."""
    from src.ui import theme
    game = theme.GAME
    dex = (story.get_region_start("KALOS") or {}).get("dex_list") or []
    data = getattr(getattr(game, "data", None), "data", None) or {}
    have = {int(v) for v in data.get("seen_pokemon", []) or [] if str(v).isdigit()}
    have |= {int(v.get("id", 0)) for v in (data.get("pokedex") or {}).values() if isinstance(v, dict)}
    return [p for p in dex[MOUNTAIN_FROM:] if p in have]


KANTO = {1: ("Bulbasaur", "VENUSAURITE"), 4: ("Charmander", None), 7: ("Squirtle", "BLASTOISINITE")}


def _stone(story, pid):
    if pid == 4:   # (Charizardite X in X, Y in Y: Sycamore's gift by the version)
        return "CHARIZARDITE_Y" if (story.story_flags or {}).get("kalos_version") == "Y" else "CHARIZARDITE_X"
    return KANTO[pid][1]


# (12-02: what of a world event this module sees to itself - common._run_story_event does the rest: a Sky Trainer's flag is the battle's, set when you win; the Star Piece lady's when she gives it)
EVENT_HANDLES = ("flag",)


def event(state, ev, lines, show):
    """{"world": "kalos_story", "kanto_starter": true}: Sycamore's second Pokemon, chosen from Bulbasaur, Charmander and
    Squirtle at Lv. 10, and its Mega Stone (X / Y, the Lab's third floor; Bulbapedia's walkthrough, part 3)."""
    if ev.get("show_ability"):
        return _show_ability(state, ev, show)
    if ev.get("galette"):
        return _galette(state, show)
    for key, fn in (("buttons", _buttons), ("cab", _cab), ("loto", _loto), ("juice", _juice), ("hotel_job", _hotel_job), ("style_door", _style_door)):
        if ev.get(key):
            return fn(state, ev, lines, show)
    if ev.get("za_starter"):
        return _za_starter(state, ev, lines, show)
    if ev.get("course"):
        return _course(state, ev, lines, show)
    if ev.get("legend"):
        from src.world import walked_legend
        return walked_legend.event(state, ev, lines, show)
    if ev.get("rift"):
        return _rift(state, ev, show)
    if ev.get("restaurant"):
        return _restaurant_seat(state, ev["restaurant"], lines, show)
    if ev.get("maison_multi"):   # (true: Kalos's; "hmaison_multi": Hoenn's, with ORAS's partners - G6)
        return _maison_multi(state, ev["maison_multi"] if isinstance(ev["maison_multi"], str) else MAISON_MULTI)
    if ev.get("maison_girl"):
        return show(maison_girl(state.game))
    if ev.get("maison"):
        return _maison(state, ev)
    if ev.get("inverse"):
        return _inverse(state, show)
    if ev.get("sky"):
        return _sky(state, ev, show)
    if ev.get("groom"):
        return _groom(state, show)
    if ev.get("ribbon") is not None:
        return _ribbon(state, ev, lines, show)
    if ev.get("safari"):
        return _safari(state, show)
    if ev.get("wild_zone") is not None:
        return _wild_zone(state, int(ev["wild_zone"]), show)
    if ev.get("royale_zone"):
        return _royale_zone(state, ev["royale_zone"], show)
    if ev.get("royale_app"):
        from src.world import kalos_royale
        return show(kalos_royale.status_lines(state.game.story_manager)) or True
    if ev.get("bench"):
        return _bench(state, show)
    if ev.get("battle_test"):
        return _battle_test(state, show)
    if ev.get("plot") is not None:
        return _plot(state, int(ev["plot"]), show)
    if ev.get("composter"):
        return _composter(state, show)
    if ev.get("blend"):
        return _blend(state, show)
    if ev.get("wild"):
        return _wild(state, ev, lines, show)
    if ev.get("kanto_others"):
        return _kanto_others(state, show)
    if ev.get("toggle"):   # (a switch that flips a flag each press: Snowbelle Gym's turning platforms, batch 15)
        flags = state.game.story_manager.story_flags
        flags[ev["toggle"]] = not flags.get(ev["toggle"])
        if lines:
            show(lines)
        return
    if not ev.get("kanto_starter"):
        return False
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import story_events
    from src.pokemon import forms
    game = state.game
    story = game.story_manager
    if story.story_flags.get("xy_kanto_starter"):
        show(["Sycamore: Take good care of it! Mega Evolution is waiting to be understood."])
        return True

    def picked(v):
        if v is None:
            show(["Sycamore: Take your time! They'll wait for you."])
            return
        story.story_flags["xy_kanto_starter"] = int(v)
        got = [story_events.gift_pokemon(game, int(v), 10, None)]
        stone = _stone(story, int(v))
        story.inventory[stone] = story.inventory.get(stone, 0) + 1
        got += ["Sycamore: Since you chose %s, take this Mega Stone too." % KANTO[int(v)][0],
                "%s received the %s!" % (getattr(game, "player_name", "You"), forms.item_label(stone).upper())]
        show(got)
    rows = [(name.upper(), pid) for pid, (name, _s) in KANTO.items()]
    _say_then(state, list(lines or []), lambda: game.change_state(PickListState(game, state, "WHICH POKEMON?", rows, picked)))
    return True


ZA = {152: "Chikorita", 498: "Tepig", 158: "Totodile"}


def _kanto_others(state, show):
    """{"world": "kalos_story", "kanto_others": true}: once you're Champion, Sycamore gives the two Kanto Pokemon you didn't
    pick (Jordan 11-30, questions/KALOS.md: X gives one; as Elm does in our Johto), Lv. 10, so the Kalos Pokedex can be
    finished in one playthrough."""
    from src.world import story_events
    game = state.game
    story = game.story_manager
    if story.story_flags.get("xy_kanto_others"):
        show(["Sycamore: How are they getting along with you? Splendidly, I'd wager."])
        return True
    mine = story.story_flags.get("xy_kanto_starter")
    rest = [pid for pid in KANTO if pid != mine] if mine else list(KANTO)[1:]
    got = ["Sycamore: Champion! Then you'll take good care of these two as well - the Kanto Pokemon you didn't choose."]
    for pid in rest:
        got.append(story_events.gift_pokemon(game, pid, 10, None))
    story.story_flags["xy_kanto_others"] = True
    show(got)
    return True


def _wild(state, ev, lines, show):
    """{"world": "kalos_story", "wild": [[species, share, lo, hi], ...], "weekday": n?, "quiet": [...]}: a wild Pokemon met
    at a spot on a map, X's way (the Lost Hotel's shaking trash cans, a cave's ceiling, Route 6's rustling bush): a wild
    battle you can catch it in, again each time. "weekday" (0 Monday): only that day (X's Rotom, Tuesdays); other days,
    the "quiet" lines."""
    import datetime
    import random
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    game = state.game
    if ev.get("weekday") is not None and datetime.date.today().weekday() != int(ev["weekday"]):
        show(list(ev.get("quiet") or ["Nothing happens."]))
        return True
    rows = ev["wild"]
    pid, _share, lo, hi = random.choices(rows, weights=[r[1] for r in rows])[0]
    mon = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=3.125)
    mon.level = random.randint(int(lo), int(hi))
    mon.current_hp = mon.get_max_hp()
    if ev.get("alpha"):   # (a Wild Zone's fixed Alpha, gap G10: stronger, bigger - Pokemon.make_alpha)
        mon.make_alpha()
    if ev.get("shiny"):   # (one met Shiny: Z-A's Side Mission 017, the Shiny Mareep - 12-14 gap G9)
        mon.is_shiny = True
    if ev.get("flag"):    # (once only, met then gone)
        game.story_manager.story_flags[ev["flag"]] = True
    if ev.get("wz_alpha"):   # (a Wild Zone Alpha: gone for today once met, back tomorrow)
        from src.world import kalos_wild_zones as _wz
        game.story_manager.story_flags[_wz.alpha_flag(*ev["wz_alpha"])] = True

    def go():
        battle = WildBattleState(game, mon, game.story_manager.current_area_key)
        if hasattr(state, "_play_data"):   # (a walked route or cave: back to it as it was)
            battle.play_state_data = state._play_data()
        else:
            battle.back_to_town = True
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


# Lumiose's restaurants (12-11, Jordan: "Maison + restaurants"): as X, you pick the battle style when you're seated - Le Yeah
# serves Triple and Rotation Battles, Le Wow and Sushi High Roller Double, Triple and Rotation (Le Nah only doubles: its
# host still seats you straight away). The courses are town people's options in kalos.py (_restaurant), one per style.
RESTAURANT_STYLES = {"double": ("Double Battle", 2), "triple": ("Triple Battle", 3), "rotation": ("Rotation Battle", 3)}


def restaurant_style_flag(key, style):
    return "xy_%s_%s" % (key, style)


def _restaurant_seat(state, r, lines, show):
    """{"world": "kalos_story", "restaurant": {"key", "fee", "styles", "seated", "clear"}}: the host's table - pick the
    battle style, pay the fee, and the first course comes."""
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    fee = int(r.get("fee") or 0)
    rows = [(f"{RESTAURANT_STYLES[st][0]}s", st) for st in r.get("styles") or [] if st in RESTAURANT_STYLES]

    def picked(style):
        if style is None:
            return show(["Do come again!"])
        name, need = RESTAURANT_STYLES[style]
        able = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False) and p.current_hp > 0]
        if len(able) < need:
            return show([f"A {name} takes at least {need} Pokemon ready to battle. Do come back with more!"])
        if story.money < fee:
            return show([f"I'm terribly sorry - a table is ${fee:,}."])
        story.money -= fee
        for c in r.get("clear") or []:
            story.story_flags.pop(c, None)
        story.story_flags[r["seated"]] = True
        story.story_flags[restaurant_style_flag(r["key"], style)] = True
        show([f"{name}s it is! Please, take your seat. Your first course will be right with you."])

    _say_then(state, list(lines or []) or [f"Welcome! A table for you? That's ${fee:,}, and your Pokemon battle with every course."],
              lambda: game.change_state(PickListState(game, state, "WHICH BATTLE STYLE?", rows, picked)))
    return True


def _maison(state, ev):
    """{"world": "kalos_story", "maison": "kmaison" | "kmaison2" | "kmaison3" | "kmaison4"}: Kiloude's Battle Maison receptionist
    (singles, doubles, Dana's triples, Morgan's rotations) - the streak's next battle (src/world/frontier.py's Kalos facilities,
    X's rules: 20 to the Chatelaine, then Super - 12-11), from a walked town (towns have no FRONTIER button): healed first,
    no whiting out, BP for each win. Once the format's Chatelaine is beaten, the counter asks: Normal or Super."""
    from src.world import frontier
    from src.states.overworld.common import _say_then
    game, fac = state.game, ev["maison"]
    able = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if fac in frontier.DOUBLES and len(able) < 2:
        return _say_then(state, ["Double battles take at least two Pokemon. Bring more, then come back."], lambda: None) or True
    if (fac in frontier.TRIPLES or fac in frontier.ROTATIONS) and len(able) < 3:
        return _say_then(state, [f"{frontier.battle_word(fac).capitalize()} Battles take at least three Pokemon. Bring more, then come back."],
                         lambda: None) or True
    _normal_or_super(state, fac, lambda f: _maison_go(state, f))
    return True


def _normal_or_super(state, fac, go):
    """The counter's question once the format's Super challenge is open: Normal or Super (each its own streak)."""
    from src.world import frontier
    from src.states.systems.pick_list import PickListState
    game = state.game
    if not frontier.kmaison_super_open(game, fac):
        return go(fac)
    sup = frontier.KMAISON_SUPER[fac]
    rows = [(f"Normal ({frontier.wins(game, fac)} in a row)", fac), (f"Super ({frontier.wins(game, sup)} in a row)", sup)]
    game.change_state(PickListState(game, state, "NORMAL OR SUPER?", rows, lambda f: go(f) if f else None))


def _maison_go(state, fac):
    from src.world import frontier
    from src.states.overworld.common import _say_then, _start_event_battle
    game = state.game
    frontier.heal(game)
    info = frontier.next_trainer(game, fac)
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), None)
    battle = getattr(intro, "next_state", None) or intro
    battle.frontier = fac
    _maison_arena(game, battle)
    _say_then(game.current_state, frontier.intro_lines(game, fac), lambda: game.change_state(intro))


def _maison_arena(game, battle):
    """The streak's battles in X's Maison arena (battle_bg's KALOS index, "facility")."""
    try:
        import os as _os
        import pygame as _pg
        from src.world import battle_bg as _bbg
        from src.utils import Utils as _U
        _pic = (_bbg.index(game, "KALOS") or {}).get("facility", {}).get("maison")
        if _pic:
            _raw = _pg.image.load(_os.path.join(_bbg.folder(game, "KALOS"), _pic)).convert()
            battle.background = _pg.transform.scale(_raw, (game.width, _U.get_full_dialogue_rect(game).top))
    except Exception:
        pass


# The Maison's Multi Battles (12-11, Jordan): X's sets, from Bulbapedia's Battle Maison page (saved in sources/kalos).
# Each set: (species, held item, moves). Your partners use the same two every time (X); the sisters bring two of their
# team, picked at random - Evelyn with Dana or Morgan at the first streak's end (Normal teams), Nita with Dana or Morgan
# after that (Super teams). Its streak is frontier.py's "kmaison_multi" (BP for each win, the sisters at its end).
MAISON_MULTI = "kmaison_multi"
MAISON_PARTNER = "xy_maison_partner"
MAISON_PARTNERS = {
    "Shauna": ("shauna.png", [(700, "LEFTOVERS", ["MISTY-TERRAIN", "TAIL-WHIP", "HELPING-HAND", "DAZZLING-GLEAM"]),
                              (706, "LUM_BERRY", ["AQUA-TAIL", "BODY-SLAM", "EARTHQUAKE", "OUTRAGE"])]),
    "Tierno": ("tierno.png", [(701, "SALAC_BERRY", ["ACROBATICS", "HIGH-JUMP-KICK", "FEATHER-DANCE", "TAUNT"]),
                              (663, "SITRUS_BERRY", ["BRAVE-BIRD", "FLARE-BLITZ", "QUICK-ATTACK", "SWORDS-DANCE"])]),
    "Trevor": ("trevor.png", [(697, "LEFTOVERS", ["CRUNCH", "CHARM", "SANDSTORM", "DRAGON-CLAW"]),
                              (699, "EXPERT_BELT", ["GIGA-IMPACT", "EARTHQUAKE", "STONE-EDGE", "FROST-BREATH"])]),
}
MAISON_PAIRS = {"Shauna": "Sylveon, Goodra", "Tierno": "Hawlucha, Talonflame", "Trevor": "Tyrantrum, Aurorus"}
# Hoenn's Maison (G6, 12-14): ORAS's own partners, Bulbapedia's Battle Maison page - your rival (Brendan or May: the one
# you're not), Wally, Maxie in Omega Ruby / Archie in Alpha Sapphire, and Steven; their Mega Stones held, as ORAS.
_RIVAL_SETS = [(344, "LIGHT_CLAY", ["LIGHT-SCREEN", "REFLECT", "EARTH-POWER", "PSYCHIC"]),
               (295, "ASSAULT_VEST", ["HYPER-VOICE", "FIRE-BLAST", "BLIZZARD", "SHADOW-BALL"])]
MAISON_PARTNERS_HOENN = {
    "Brendan": ("{rival_character}", _RIVAL_SETS), "May": ("{rival_character}", _RIVAL_SETS),   # (your rival's own picture)
    "Wally": ("em_tp_70.png", [(475, "GALLADITE", ["PSYCHO-CUT", "CLOSE-COMBAT", "LEAF-BLADE", "SWORDS-DANCE"]),
                            (462, "AIR_BALLOON", ["THUNDER-WAVE", "THUNDER", "REFLECT", "FLASH-CANNON"])]),
    "Maxie": ("maxie.png", [(323, "CAMERUPTITE", ["EARTH-POWER", "FIRE-BLAST", "FLASH-CANNON", "YAWN"]),
                            (169, "LIFE_ORB", ["CROSS-POISON", "BRAVE-BIRD", "SUPER-FANG", "ROOST"])]),
    "Archie": ("archie.png", [(319, "SHARPEDONITE", ["CRUNCH", "AQUA-JET", "POISON-FANG", "WATERFALL"]),
                              (169, "LIFE_ORB", ["CROSS-POISON", "BRAVE-BIRD", "SUPER-FANG", "ROOST"])]),
    "Steven": ("steven.png", [(142, "FOCUS_SASH", ["ROCK-SLIDE", "ICE-FANG", "THUNDER-FANG", "FIRE-FANG"]),
                              (376, "METAGROSSITE", ["METEOR-MASH", "BULLET-PUNCH", "ZEN-HEADBUTT", "HAMMER-ARM"])]),
}
MAISON_PAIRS.update({"Brendan": "Claydol, Exploud", "May": "Claydol, Exploud", "Wally": "Gallade, Magnezone",
                     "Maxie": "Camerupt, Crobat", "Archie": "Sharpedo, Crobat", "Steven": "Aerodactyl, Metagross"})


def maison_partners(game, fac=MAISON_MULTI):
    """The Multi partners at this Maison: X's three in Kalos; in Hoenn ORAS's four (your rival, Wally, the version's
    villain boss, Steven)."""
    if not str(fac).startswith("hmaison"):
        return MAISON_PARTNERS
    rival = "Brendan" if str(getattr(game, "rival_character", "") or "").lower().startswith("brendan") else "May"
    from src.world import hoenn as _hoenn
    boss = "Archie" if _hoenn.version(game.story_manager) == "ALPHA_SAPPHIRE" else "Maxie"
    return {k: MAISON_PARTNERS_HOENN[k] for k in (rival, "Wally", boss, "Steven")}
CHATELAINES = {   # name: (sprite, Normal team, Super team)
    "Nita": ("sd_nita.png", [], [
        (641, "YACHE_BERRY", ["SUBSTITUTE", "DOUBLE-TEAM", "FOCUS-BLAST", "HURRICANE"]),
        (642, "SITRUS_BERRY", ["WILD-CHARGE", "U-TURN", "CRUNCH", "SKY-DROP"]),
        (645, "CHOICE_SCARF", ["EARTH-POWER", "EXTRASENSORY", "FOCUS-BLAST", "GRASS-KNOT"])]),
    "Evelyn": ("sd_evelyn.png", [
        (57, "SCOPE_LENS", ["CROSS-CHOP", "STONE-EDGE", "RETALIATE", "EARTHQUAKE"]),
        (53, "LIFE_ORB", ["ROUND", "FAKE-OUT", "POWER-GEM", "DARK-PULSE"]),
        (417, "SITRUS_BERRY", ["VOLT-SWITCH", "U-TURN", "SUPER-FANG", "LIGHT-SCREEN"]),
        (457, "EXPERT_BELT", ["RAIN-DANCE", "SURF", "ICE-BEAM", "SILVER-WIND"])], []),
    "Dana": ("sd_dana.png", [
        (221, "PERSIM_BERRY", ["BLIZZARD", "THRASH", "EARTHQUAKE", "HAIL"]),
        (691, "BRIGHT_POWDER", ["WATERFALL", "FACADE", "DOUBLE-TEAM", "POISON-TAIL"]),
        (547, "SITRUS_BERRY", ["ENERGY-BALL", "MOONBLAST", "LEECH-SEED", "TAILWIND"]),
        (82, "SHUCA_BERRY", ["THUNDERBOLT", "FLASH-CANNON", "SCREECH", "METAL-SOUND"]),
        (203, "COLBUR_BERRY", ["PSYCHIC", "THUNDERBOLT", "ENERGY-BALL", "DAZZLING-GLEAM"]),
        (219, "WHITE_HERB", ["OVERHEAT", "EARTH-POWER", "GYRO-BALL", "BODY-SLAM"])], [
        (144, "CHARTI_BERRY", ["FROST-BREATH", "REFLECT", "STEEL-WING", "U-TURN"]),
        (145, "PETAYA_BERRY", ["THUNDER", "LIGHT-SCREEN", "RAIN-DANCE", "DRILL-PECK"]),
        (146, "WHITE_HERB", ["OVERHEAT", "AIR-SLASH", "TAILWIND", "WILL-O-WISP"]),
        (377, "LUMINOUS_MOSS", ["ICE-PUNCH", "ROCK-SLIDE", "DRAIN-PUNCH", "EARTHQUAKE"]),
        (378, "ZOOM_LENS", ["THUNDER", "BLIZZARD", "FOCUS-BLAST", "THUNDER-WAVE"]),
        (379, "KINGS_ROCK", ["ROCK-POLISH", "EARTHQUAKE", "IRON-HEAD", "THUNDER-PUNCH"])]),
    "Morgan": ("sd_morgan.png", [
        (226, "WACAN_BERRY", ["AIR-SLASH", "SCALD", "WIDE-GUARD", "AQUA-RING"]),
        (586, "SHELL_BELL", ["HORN-LEECH", "DOUBLE-EDGE", "MEGAHORN", "LEECH-SEED"]),
        (317, "BLACK_SLUDGE", ["STOCKPILE", "TOXIC", "PROTECT", "EARTHQUAKE"]),
        (707, "APICOT_BERRY", ["FLASH-CANNON", "RECYCLE", "DRAINING-KISS", "METAL-SOUND"])], [
        (638, "MARANGA_BERRY", ["METAL-BURST", "SACRED-SWORD", "QUICK-ATTACK", "IRON-HEAD"]),
        (639, "SITRUS_BERRY", ["SWORDS-DANCE", "SACRED-SWORD", "EARTHQUAKE", "ROCK-SLIDE"]),
        (640, "COBA_BERRY", ["LEAF-BLADE", "STONE-EDGE", "SACRED-SWORD", "PROTECT"]),
        (380, "LAX_INCENSE", ["CALM-MIND", "MIST-BALL", "DRAGON-PULSE", "RECOVER"])]),
}


def _sets_info(name, cls, sprite, sets):
    return {"name": name, "class": cls, "sprite": sprite, "team": [p for p, _h, _m in sets],
            "held": [h for _p, h, _m in sets], "movesets": {str(p): list(m) for p, _h, m in sets}}


def maison_partner(game):
    """Your Multi partner (picked at the counter): their trainer info, X's two Pokemon."""
    who = (game.story_manager.story_flags or {}).get(MAISON_PARTNER)
    table = dict(MAISON_PARTNERS, **MAISON_PARTNERS_HOENN)
    if who not in table:
        return None
    sprite, sets = table[who]
    return _sets_info(who, "PKMN_TRAINER", sprite, sets)


def _chatelaine(who, super_team):
    sprite, normal, sup = CHATELAINES[who]
    info = _sets_info("Chatelaine " + who, "FRONTIER_BRAIN", sprite, random.sample(sup if super_team else normal, 2))
    info.update({"is_boss_battle": True, "rewards": {"balls": 5}})
    return info


def maison_multi_next(game, fac=MAISON_MULTI):
    """The Multi streak's next battle (fac: the Normal "kmaison_multi" or the Super "kmaison_multi_super"): two of X's Maison
    Trainers, two Pokemon each (or two Chatelaines at the Chatelaine's battle), your partner beside you, all at Lv. 50."""
    from src.world import frontier
    if frontier.brain_next(game, fac):
        gold = frontier.kmaison_super(fac)
        first = _chatelaine("Nita" if gold else "Evelyn", gold)
        second = _chatelaine(random.choice(["Dana", "Morgan"]), gold)
    else:
        first, second = frontier.kmaison_trainer(game, fac, 2), frontier.kmaison_trainer(game, fac, 2)
        while second["name"] == first["name"]:
            second = frontier.kmaison_trainer(game, fac, 2)
    partner = maison_partner(game)
    for t in (first, second, partner):
        if t:
            t["levels"] = [frontier.KMAISON_LEVEL] * len(t["team"])
            t.pop("battle_options", None)
    first["double"] = True
    first["battle_options"] = {"double": True, "partner": partner, "second_trainer": second, "level_cap": frontier.KMAISON_LEVEL}
    return first


def maison_multi_intro(game, fac=MAISON_MULTI):
    from src.world import frontier
    w, g = frontier.wins(game, fac), frontier.goal(game, fac)
    if frontier.brain_next(game, fac):
        two = "Nita" if frontier.kmaison_super(fac) else "Evelyn"
        return [f"{w} wins in a row! Two of the Chatelaines - {two} and one of her sisters - will battle you together!"]
    if w == 0:
        return [f"Welcome to the {'Super ' if frontier.kmaison_super(fac) else ''}Multi Battles! You and your partner take on two "
                f"Trainers at once. Win {g} in a row and two of the Chatelaines will battle you together.",
                "Every Pokemon battles at Lv. 50 at most. Your team will be healed before every battle."]
    left = f" Battle {w + 1} of {g}." if g < 10 ** 9 else f" Battle {w + 1}."
    return [f"Your streak: {w} win{'s' if w != 1 else ''}.{left} Your team has been healed. Good luck!"]


def maison_multi_problem(game):
    """Why your party can't enter the Multi Battles (lines), else None: two Pokemon each, as X."""
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if len(team) != 2:
        return [f"Multi Battles take exactly 2 Pokemon each. You have {len(team)} with you.",
                "Leave the rest in a PC, then come back."]
    return None


MAISON_GIRL_GIFTS = ((100, "LANSAT_BERRY", "xy_maison_lansat"), (200, "STARF_BERRY", "xy_maison_starf"))


def maison_best(game):
    """The longest streak of wins in a row in any of the Maison's challenges, Normal or Super."""
    from src.world import frontier
    return max(frontier.best(game, f) for f in frontier.KMAISON if not f.startswith("hmaison"))   # (Kalos's own: Hoenn's girl is G6's)


def maison_girl(game):
    """The little girl in the Maison's lobby (X's, at (4, 13)): a Lansat Berry for 100 wins in a row, a Starf Berry for 200."""
    story, best = game.story_manager, maison_best(game)
    for need, item, flag in MAISON_GIRL_GIFTS:
        if best >= need and not story.story_flags.get(flag):
            story.story_flags[flag] = True
            story.add_item(item, 1)
            return [f"Little girl: {need} wins in a row?! You're amazing! Here, you can have my favourite Berry!",
                    f"{getattr(game, 'player_name', 'You')} received the {item.replace('_', ' ')}!"]
    if story.story_flags.get("xy_maison_starf"):
        return ["Little girl: I tell everyone about you! Nobody has won as many in a row as you!"]
    need = next(n for n, _i, f in MAISON_GIRL_GIFTS if not story.story_flags.get(f))
    return [f"Little girl: If you ever win {need} battles in a row here, I'll give you something special!"]


def _maison_multi(state, multi=MAISON_MULTI):
    """{"world": "kalos_story", "maison_multi": true}: the Multi Battle receptionist - pick your partner, then the streak's
    next battle (healed first, no whiting out, BP for each win, two Chatelaines at the streak's end)."""
    from src.world import frontier
    from src.states.overworld.common import _say_then, _start_event_battle
    from src.states.systems.pick_list import PickListState
    game = state.game
    problem = maison_multi_problem(game)
    if problem:
        return _say_then(state, problem, lambda: None) or True

    def partner(fac):
        def go(who):
            if not who:
                return
            game.story_manager.story_flags[MAISON_PARTNER] = who
            frontier.heal(game)
            info = maison_multi_next(game, fac)
            intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), None)
            battle = getattr(intro, "next_state", None) or intro
            battle.frontier = fac
            _maison_arena(game, battle)
            _say_then(game.current_state, [f"{who} will battle beside you."] + maison_multi_intro(game, fac),
                      lambda: game.change_state(intro))

        rows = [(f"{who} ({MAISON_PAIRS[who]})", who) for who in maison_partners(game, multi)]
        game.change_state(PickListState(game, state, "PICK YOUR PARTNER", rows, go))

    _normal_or_super(state, multi, partner)
    return True


# Rintaro's Full Course of Battles (Z-A's side missions 029 / 060 / 094 at Le Nah; 12-14 gap G1, as Z-A): the Gourmets
# one after another with no healing between - each win goes straight on to the next course; a loss ends the meal (your
# team is healed, as any facility's) and the next try starts again from the first course.
# {"world": "kalos_story", "course": {"flag", "title", "stages": [battle info, ...], "lines": [[intro], ...]}, "flag"}
def _course_battle(game, course, i):
    from src.states.overworld.common import _start_event_battle
    info = dict(course["stages"][i], _intro_lines=list(course["lines"][i]))
    intro = _start_event_battle(game, game.story_manager.current_area_key, info, None)
    battle = getattr(intro, "next_state", None) or intro
    battle.facility = {"world": "kalos_story", "course": course, "i": i}
    return intro


def _course(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, list(lines or ["Rintaro: Your table is ready."]),
              lambda: game.change_state(_course_battle(game, ev["course"], 0)))
    return True


def _royale_zone(state, rz, show):
    """{"world": "kalos_story", "royale_zone": {"gate", "k"}}: a night Battle Zone Trainer (Z-A Royale; gap G11,
    src/world/kalos_royale.py) - a battle for points."""
    from src.world import kalos_royale
    from src.states.overworld.common import _start_event_battle
    game = state.game
    story = game.story_manager
    g, k = int(rz["gate"]), int(rz["k"])
    if not kalos_royale.stands(story, g, k):
        return show(["(The Battle Zone's quiet here now.)"]) or True
    lead = next((p for p in story.player_team or [] if p and p.current_hp > 0), None)
    lead_types = [str(t).upper() for t in (getattr(lead, "types", None) or [])]
    intro = _start_event_battle(game, story.current_area_key, kalos_royale.battle_info(story, g, k), None)
    battle = getattr(intro, "next_state", None) or intro
    battle.facility = {"world": "kalos_story", "royale": {"gate": g, "k": k, "lead_types": lead_types}}
    game.change_state(intro)
    return True


def _bench(state, show):
    """{"world": "kalos_story", "bench": true}: rest on a Lumiose bench (Z-A) - on to nightfall by day, to morning by night;
    Lumiose's own clock moves (src/world/game_clock.rest_until; Jordan 12-14)."""
    from src.world import kalos_royale
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    to_night = kalos_royale.night_id() is None
    rows = [("REST UNTIL " + ("NIGHTFALL" if to_night else "MORNING"), True), ("NOT NOW", False)]

    def picked(v):
        if not v:
            return show(["(You get up again.)"])
        return show(kalos_royale.rest(story, to_night))
    game.change_state(PickListState(game, state, "A BENCH", rows, picked))
    return True


def after_battle(game, info, won):
    """A facility battle of Kalos's own (battle.facility {"world": "kalos_story"}): the Full Course's courses, the Battle
    Zone's Trainers."""
    rz = info.get("royale")
    if rz:
        from src.world import kalos_royale
        if not won:
            return ["(Your team's been looked after. The Battle Zone's still open - try again!)"]
        story = game.story_manager
        fainted = any(p and p.current_hp <= 0 for p in story.player_team or [])
        return kalos_royale.win(story, rz["gate"], rz["k"], rz.get("lead_types") or [], fainted)
    course = info.get("course")
    if not course:
        return []
    i = int(info.get("i", 0))
    if not won:   # (a course's own words for a loss: the Feisty Chespin's three rounds, G9)
        return list(course.get("lost") or ["Rintaro: Ah... the meal ends here, I'm afraid. Your team has been looked after.",
                                           "Rintaro: Come back hungry - the full course starts again from the first plate."])
    if i + 1 < len(course["stages"]):
        return lambda: game.change_state(_course_battle(game, course, i + 1))
    game.story_manager.story_flags[course["flag"]] = True
    return list(course.get("done") or ["Rintaro: The full course, finished. Bravo."])


# The Holo Caster (X; 12-14 gap G2): you start with it, and it keeps the Holo Clips you've been sent to watch again -
# each clip's own lines from its scene on the map (found by its flag), in story order.
HOLO_CLIPS = [("xy_holo_clip", "Professor Sycamore - Route 11", None),
              ("xy_coumarine_call", "Your rival - Coumarine City", None),
              ("xy_lysandre_clip", "Lysandre - Coumarine City", None),
              ("xy_r15_clip", "Lysandre - Route 15", None),
              ("xy_r17_clip", "Your rival - Route 17", None),
              ("xy_lysandre_broadcast", "Lysandre - to all of Kalos", None),
              ("xy_az_crater", "Professor Sycamore - after the weapon", [
                  "Sycamore: It's over... The ultimate weapon is gone, and Kalos is safe. Thank you, truly.",
                  "Sycamore: There's something I want to talk to you about. Come and meet me in Couriway Town."]),
              ("xy_looker_0", "Someone who won't give a name", None)]


def _clip_scene(maps, flag):
    def walk(o):
        if isinstance(o, dict):
            if o.get("flag") == flag and ("call" in o or "cast" in o):
                return o
            for v in o.values():
                got = walk(v)
                if got:
                    return got
        elif isinstance(o, list):
            for v in o:
                got = walk(v)
                if got:
                    return got
        return None
    return walk(maps)


def clip_lines(game, flag, own=None):
    """A clip's lines to play again: its scene's call and cast lines, the chime itself left out."""
    if own:
        return list(own)
    from src.states.overworld import walk_town
    maps = walk_town.custom(game)
    sc = _clip_scene({k: v for k, v in maps.items() if not k.startswith(("KANTO", "JOHTO"))}, flag) or {}
    out = [ln for ln in (sc.get("call") or []) if "chime" not in ln]
    for c in sc.get("cast") or []:
        out += [ln for ln in (c.get("lines") or []) if "chime" not in ln]
    return out or ["(The clip has faded.)"]


def holo_caster(bag, back_to_bag):
    from src.states.overworld.common import _fill_names
    from src.states.systems.pick_list import PickListState
    game = bag.game
    flags = game.story_manager.story_flags
    have = [(title, i) for i, (flag, title, _own) in enumerate(HOLO_CLIPS) if flags.get(flag)]
    if not have:
        back_to_bag(["The Holo Caster: no Holo Clips yet."])
        return

    def chose(i):
        if i is None:
            back_to_bag(["You put the Holo Caster away."])
            return
        flag, title, own = HOLO_CLIPS[i]
        back_to_bag(["(Holo Clip: %s)" % title] + [_fill_names(game, ln) for ln in clip_lines(game, flag, own)])
    game.change_state(PickListState(game, bag, "HOLO CASTER", have, chose))


# Inver's Inverse Battles (Route 18's house; X, Batch 15 - Bulbapedia's Inver page, 12-01): once a day, three of his pool
# with their held items at Lv. 55 (65 after the Hall of Fame); his reward goes by how you battled - super effective hits
# less not very effective ones - three of it if none of yours fainted, else one.
INVER_POOL = [(105, "THICK_CLUB"), (122, "LIGHT_CLAY"), (134, "CHOICE_SPECS"), (135, "MAGNET"), (136, "MUSCLE_BAND"),
              (143, "LIFE_ORB"), (184, "LUM_BERRY"), (208, "WIDE_LENS"), (210, "EXPERT_BELT"), (219, "LAX_INCENSE"),
              (229, "CHARCOAL"), (284, "QUICK_CLAW"), (292, "SAFETY_GOGGLES"), (308, "ASSAULT_VEST"), (326, "SITRUS_BERRY"),
              (330, "KINGS_ROCK"), (334, "PETAYA_BERRY"), (352, "RED_CARD"), (435, "RAZOR_CLAW"), (460, "ICY_ROCK"),
              (461, "CHOICE_SCARF"), (464, "BRIGHT_POWDER"), (476, "ORAN_BERRY"), (539, "WEAKNESS_POLICY"),
              (558, "SCOPE_LENS"), (587, "RAZOR_FANG"), (591, "BLACK_SLUDGE"), (598, "LEFTOVERS"), (623, "CHOICE_BAND"),
              (625, "FOCUS_SASH"), (663, "SHELL_BELL"), (668, "WHITE_HERB"), (673, "LIECHI_BERRY"), (695, "WISE_GLASSES"),
              (701, "SALAC_BERRY"), (709, "BIG_ROOT"), (711, "ROCKY_HELMET")]
INVER_TYPE_BERRIES = ["OCCA_BERRY", "PASSHO_BERRY", "WACAN_BERRY", "RINDO_BERRY", "YACHE_BERRY", "CHOPLE_BERRY", "KEBIA_BERRY",
                      "SHUCA_BERRY", "COBA_BERRY", "PAYAPA_BERRY", "TANGA_BERRY", "CHARTI_BERRY", "KASIB_BERRY", "HABAN_BERRY",
                      "COLBUR_BERRY", "BABIRI_BERRY", "CHILAN_BERRY", "ROSELI_BERRY"]
INVER_STONES = ["FIRE_STONE", "WATER_STONE", "LEAF_STONE", "THUNDER_STONE", "MOON_STONE", "SUN_STONE", "SHINY_STONE",
                "DUSK_STONE", "DAWN_STONE", "EVERSTONE"]
INVER_DAY, INVER_DUE = "xy_inver_day", "xy_inver_due"


def inver_reward(score, rng=None):
    """(Inver's word, the item) for a score."""
    import random as _r
    rng = rng or _r
    if score >= 10:
        return "You're an expert at Inverse Battles. I'm no match for you.", "RARE_CANDY"
    if score >= 7:
        return "You understand Inverse Battles perfectly.", rng.choice(INVER_STONES)
    if score >= 4:
        return "You understand Inverse Battles pretty well.", rng.choice(INVER_TYPE_BERRIES)
    if score >= 1:
        return "You understand Inverse Battles...", "SITRUS_BERRY"
    return "I'm not sure if you understand Inverse Battles...", "ORAN_BERRY"


def _inverse_after(battle, won):
    if not won:   # (lost: try again today - only a win uses up the day; the encyclopedia, 12-01)
        return
    import datetime
    story = battle.game.story_manager
    story.story_flags[INVER_DAY] = datetime.date.today().isoformat()
    word, item = inver_reward(int(getattr(battle, "inverse_score", 0)))
    whole = all(p is None or p.current_hp > 0 for p in (story.player_team or []))
    story.story_flags[INVER_DUE] = {"word": word, "item": item, "n": 3 if whole else 1}


def _inverse(state, show):
    """{"world": "kalos_story", "inverse": true}: Psychic Inver's Inverse Battle - every type matchup turned over (the battle's
    "inverse" option: src/pokemon/mechanics.py) - once a day, then his reward when you talk to him after."""
    import datetime
    import random as _r
    from src.pokemon import forms
    from src.states.overworld.common import _say_then, _start_event_battle
    game = state.game
    story = game.story_manager
    due = story.story_flags.pop(INVER_DUE, None)
    if isinstance(due, dict):
        story.add_item(due["item"], int(due["n"]))
        name = forms.item_label(due["item"])
        show(["Inver: " + due["word"], "%s received %s%s!" % (getattr(game, "player_name", "You"),
                                                              "%d " % due["n"] if due["n"] > 1 else "", name)])
        return True
    today = datetime.date.today().isoformat()
    if story.story_flags.get(INVER_DAY) == today:
        show(["Inver: This strange power that reverses type matchups... Unfortunately, I can't use it very often.",
              "Please come back tomorrow."])
        return True
    picks = _r.sample(INVER_POOL, 3)
    lv = 65 if story.story_flags.get("xy_hall_of_fame") else 55
    info = {"name": "Psychic Inver", "class": "PSYCHIC", "sprite": "exdy_psychic_m.png",
            "team": [p for p, _i in picks], "levels": [lv] * 3, "held": [i for _p, i in picks],
            "battle_options": {"inverse": True}, "rewards": {"balls": 3},
            "dialogue": {"player_won": ["That battle may have tired me out even more than my Pokemon..."]},
            "_intro_lines": ["Inver: With my mysterious power, I will reverse type matchups for a while...",
                             "Super effective moves will not be very effective, and moves that are not very effective will be super effective."]}
    intro = _start_event_battle(game, getattr(state, "area_key", None) or story.current_area_key, info, None)
    battle = getattr(intro, "next_state", None) or intro
    battle.after_battle = _inverse_after
    _say_then(state, ["Inver: Shall we have a rather strange Pokemon battle? I call it an Inverse Battle."],
              lambda: game.change_state(intro))
    return True


# Friseur Furfrou (Vernal Avenue; X, Batch 15 - Bulbapedia, 12-01; Jordan: "salon as X"): a trim for $500, Heart / Star /
# Diamond to begin with, La Reine / Kabuki / Pharaoh at 10 style, Debutante / Matron / Dandy at 50; it grows back after
# five days (story._load_pokemon). The nine trims' art: Everlasting X Devastating Y's (FORM_MAP 6006-6014).
TRIMS = [("heart", "Heart", 0), ("star", "Star", 0), ("diamond", "Diamond", 0), ("la_reine", "La Reine", 10),
         ("kabuki", "Kabuki", 10), ("pharaoh", "Pharaoh", 10), ("debutante", "Debutante", 50), ("matron", "Matron", 50),
         ("dandy", "Dandy", 50)]
TRIM_COST, TRIM_DAYS = 500, 5


def trims_open(story):
    return [(k, n) for k, n, need in TRIMS if style(story) >= need]


def trim(game, slot, form):
    """Give the Furfrou in party slot its trim ("normal": its natural look back); returns its name or None."""
    import datetime
    story = game.story_manager
    p = story.player_team[slot] if 0 <= slot < len(story.player_team) else None
    if p is None or int(getattr(p, "id", 0) or 0) != 676 and int(getattr(p, "meta_id", 0) or 0) != 676:
        return None
    rec = story._pokemon_record(p)
    rec["form"] = form
    rec["counters"] = dict(rec.get("counters") or {}, trim_until=datetime.date.today().toordinal() + TRIM_DAYS)
    story.player_team[slot] = story._load_pokemon(rec, game.loader)
    return story.player_team[slot].display_name


def _groom(state, show):
    """{"world": "kalos_story", "groom": true}: Friseur Furfrou's stylist - pick a Furfrou, then a trim (X)."""
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    furs = [i for i, p in enumerate(story.player_team) if p is not None and 676 in (int(getattr(p, "id", 0) or 0), int(getattr(p, "meta_id", 0) or 0))]
    if not furs:
        show(["Stylist: Bienvenue to Friseur Furfrou! Bring a Furfrou in your party and we'll give it a trim to remember."])
        return True
    rows = [("%s TRIM" % n.upper(), k) for k, n in trims_open(story)] + [("NATURAL LOOK", "normal")]

    def picked(form):
        if form is None:
            return show(["Stylist: Come back whenever you like!"])
        if form != "normal" and not _pay(story, TRIM_COST):
            return show(["Stylist: A trim is $%d, I'm afraid." % TRIM_COST])
        name = trim(game, furs[0], form)
        if form == "normal":
            return show(["Stylist: Back to its natural look. Tres naturel!"])
        add_style(story, 1)
        show(["Stylist: Voila! %s's new trim is magnifique!" % name, "A trim lasts about five days before it grows out."])
    _pick(state, ["Stylist: Bienvenue! Shall we give your Furfrou a new trim? It's $%d." % TRIM_COST], "WHICH TRIM?", rows, picked)
    return True


def _wild_zone(state, gate, show):
    """{"world": "kalos_story", "wild_zone": gate}: a Wild Zone gate on Lumiose's streets (Legends Z-A; gap G10) - today's
    zone of the gate's four, into its fenced park (src/world/kalos_wild_zones.py)."""
    from src.world import kalos_wild_zones as wz
    from src.states.overworld import AreaTransitionState
    game = state.game
    n = wz.today(game.story_manager, gate)
    if n is None:
        return show(["(The Wild Zone gate is shut. A sign: OPENING SOON - Pokemon Research Lab.)"])
    game.arrive_floor = (wz.area(n), 0, list(wz.ENTRY[n]))
    game.change_state(AreaTransitionState(game, wz.area(n), initial_message=[
        "(The gate opens on Wild Zone %d until %s. Pokemon roam free inside - watch out for Alphas!)" % (n, wz.until())]))
    return True


def _safari(state, show):
    """{"world": "kalos_story", "safari": true}: the Friend Safari's receptionist (Kiloude, after the League; Batch 15) - pick
    one of today's three friends' Safaris and walk into its field (src/world/friend_safari.py)."""
    from src.world import friend_safari
    from src.states.overworld import AreaTransitionState
    game = state.game
    sf = friend_safari.today()
    rows = [(s["label"], i) for i, s in enumerate(sf)]

    def picked(i):
        if i is None:
            return show(["Receptionist: Please come again! Your friends' Safaris change every day."])
        friend_safari.choose(game, i)
        game.arrive_floor = ("FRIEND_SAFARI", 0, [20, 24])
        game.change_state(AreaTransitionState(game, "FRIEND_SAFARI", initial_message=[
            "Receptionist: Enjoy the %s! The Pokemon there are all Lv. %d." % (sf[i]["label"].title(), friend_safari.LEVEL)]))
    _pick(state, ["Receptionist: Welcome to the Friend Safari! Three of your friends' Safaris are open today.",
                  "Which one would you like to visit?"], "WHICH SAFARI?", rows, picked)
    return True


# Ribbons (X, Batch 15 - Serebii's X / Y ribbons, Bulbapedia's towns, 12-01): a female Tourist in the second room of each
# town's hotel on her day gives your lead Pokemon that day's Ribbon (Ambrette Monday's Alert, Camphrier Tuesday's Shock,
# Geosenge Wednesday's Downcast, Coumarine Thursday's Careless and Sunday's Smile, Couriway Friday's Relax, Cyllage
# Saturday's Snooze); Laverre's Fan Club the Effort Ribbon (the full 510 effort points); Shalour the Footprint Ribbon (a
# lead Pokemon 30 levels or more above the level you met it at).
FOOTPRINT_LEVELS = 30


def _ribbon(state, ev, lines, show):
    from src.world import sinnoh_gifts as sg
    story = state.game.story_manager
    lead = sg._lead(story)
    kind = ev["ribbon"]
    if isinstance(kind, int):
        rib = sg.WEEKDAY[kind]
        if lead is None:
            return show(list(lines or ["..."])) or True
        if rib in (getattr(lead, "ribbons", None) or []):
            return show(list(lines or []) + ["Tourist: Your %s already has one. What a well-travelled Pokemon." % lead.display_name]) or True
        lead.ribbons.append(rib)
        return show(list(lines or []) + ["Tourist: Here - a little something to remember today by.",
                                         "%s received the %s!" % (lead.display_name, sg._label(rib))]) or True
    if kind == "effort":
        sg.event(state, {"effort": True}, list(lines or []), show)
        return True
    if kind == "footprint":
        grown = int(getattr(lead, "level", 0) or 0) - int(getattr(lead, "caught_level", None) or getattr(lead, "level", 0) or 0) if lead else 0
        if lead is not None and grown >= FOOTPRINT_LEVELS and "FOOTPRINT" not in (getattr(lead, "ribbons", None) or []):
            lead.ribbons.append("FOOTPRINT")
            return show(list(lines or []) + ["My, how your %s has grown since you met it! Such strong footprints." % lead.display_name,
                                             "%s received the %s!" % (lead.display_name, sg._label("FOOTPRINT"))]) or True
        return show(list(lines or []) + ["Show me a Pokemon that's grown a great deal since you met it, and I'll show you something special."]) or True
    return False


def _battle_test(state, show):
    """{"world": "kalos_story", "battle_test": true}: the Battle Institute's receptionist (after the League; X) - a Battle
    Test of single or double battles (src/world/battle_test.py)."""
    from src.world import battle_test
    game = state.game
    story = game.story_manager
    able = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    best = story.story_flags.get(battle_test.FLAG) or {}
    rows = [("SINGLE BATTLES (3)", "single"), ("DOUBLE BATTLES (4)", "double")]

    def picked(mode):
        if mode is None:
            return show(["Receptionist: Please come again."])
        need = 4 if mode == "double" else 3
        if len(able) < need:
            return show(["Receptionist: The %s Battle Test needs %d Pokemon. Please bring more." % (mode, need)])
        battle_test.start(game, mode)
    hello = ["Receptionist: The master returns!" if story.story_flags.get(battle_test.FLAG + "_master")
             else "Receptionist: Welcome to the Battle Institute! Would you like to take a Battle Test?",
             "Five battles in a row, every Pokemon at Lv. 50. Your best: singles %d, doubles %d points."
             % (int(best.get("single", 0) or 0), int(best.get("double", 0) or 0))]
    _pick(state, hello, "WHICH TEST?", rows, picked)
    return True


def _label(item):
    from src.pokemon import forms
    return forms.item_label(item)


def _plot(state, i, show):
    """A Berry plot in Route 7's fields (src/world/berry_farm.py): plant, water, weed, shoo a bug, or pick (X)."""
    from src.world import berry_farm as bf
    game = state.game
    story = game.story_manager
    bf._tick(story, i)
    st = bf.stage(story, i)
    p = bf.plots(story).get(str(i))
    if st == "empty":
        seeds = bf.bag_berries(story, plantable=True)
        if not seeds:
            return show(["It's soft, loamy soil. You have no Berries to plant."]) or True

        def chosen(item):
            if item is None:
                return show(["You left the soil as it was."])
            mulch = [m for m in bf.MULCH if story.inventory.get(m, 0) > 0]

            def put(m):
                bf.plant(story, i, item, None if m in (None, "none") else m)
                show(["You planted a %s%s." % (_label(item), "" if m in (None, "none") else " with %s" % _label(m)),
                      "It'll grow in about %d hours. Keep the soil watered!" % bf.BERRIES[bf.berry_key(item)][0]])
            if mulch:
                return _pick(state, ["Use some Mulch?"], "MULCH?", [("NO MULCH", "none")] + [(_label(m).upper(), m) for m in mulch], put)
            put(None)
        return _pick(state, ["It's soft, loamy soil. Plant a Berry?"], "WHICH BERRY?",
                     [("%s x%d" % (_label(b).upper(), story.inventory.get(b, 0)), b) for b in seeds], chosen) or True
    name = _label(bf.item_of(p["berry"]))
    if st == "ripe":
        got = bf.harvest(story, i)
        lines = ["You picked %d %s!" % (got[0][1], name)]
        if len(got) > 1:
            lines.append("Something new grew beside it... %d %s!" % (got[1][1], _label(got[1][0])))
        return show(lines) or True
    if p.get("pest"):
        from src.pokemon.data import Pokemon
        from src.states.battle import WildBattleState
        pid = bf.PESTS[bf.BERRIES[p["berry"]][3]]
        raw = game.loader.fetch_specific(pid, "plant" if pid == 412 else "normal")
        mon = Pokemon(raw, game.assets, size_mult=2.0)
        mon.level = random.choice((14, 15))
        mon.current_hp = mon.get_max_hp()
        bf.care(story, i, "pest")
        from src.states.overworld.common import _say_then
        _say_then(state, ["A wild Pokemon is nibbling at the %s plant!" % name],
                  lambda: game.change_state(WildBattleState(game, mon, getattr(state, "area_key", None) or story.current_area_key)))
        return True
    lines = []
    if p.get("weeds"):
        bf.care(story, i, "weeds")
        lines.append("You pulled the weeds round the %s plant." % name)
    if bf.dry(story, i) and story.inventory.get("SPRINKLOTAD"):
        bf.care(story, i, "water")
        lines.append("You watered the %s plant with the Sprinklotad." % name)
    elif bf.dry(story, i):   # (12-01, the encyclopedia: no watering without the Sprinklotad - the fields' owner gives it)
        lines.append("The soil is dry. Something to water it with would help.")
    left = max(0, bf.BERRIES[p["berry"]][0] * 3600 - (time.time() - p["planted"]))
    lines.append("The %s plant is %s. About %d hours to go." % (name, "sprouting" if st == "sprout" else "growing well", int(left // 3600) + 1))
    return show(lines) or True


def _composter(state, show):
    """The Berry fields' composter (X): three Berries -> three Mulch."""
    from src.world import berry_farm as bf
    story = state.game.story_manager
    picked = []

    def one(item):
        if item is None:
            return show(["You left the composter alone."])
        picked.append(item)
        if len(picked) < 3:
            return ask()
        kind = bf.compost(story, picked)
        show(["The composter whirred... You got 3 %s!" % _label(kind)] if kind else ["You don't have those Berries."])

    def ask():
        have = [b for b in bf.bag_berries(story) if story.inventory.get(b, 0) - picked.count(b) > 0]
        if len(have) == 0:
            return show(["You need three Berries to make Mulch."])
        _pick(state, ["Berry %d of 3 for the composter:" % (len(picked) + 1)], "WHICH BERRY?",
              [("%s x%d" % (_label(b).upper(), story.inventory.get(b, 0) - picked.count(b)), b) for b in have], one)
    if sum(story.inventory.get(b, 0) for b in bf.bag_berries(story)) < 3:
        show(["A composter. Three Berries in, three Mulch out - you need three Berries."])
        return True
    ask()
    return True


def _blend(state, show):
    """The Juice Shoppe's blender (X): two of your Berries into a juice, drunk at once - once a day."""
    from src.world import berry_farm as bf
    game = state.game
    story = game.story_manager
    if story.story_flags.get("xy_blend_day") == bf.today():
        show(["One fresh blend a day - come back tomorrow!"])
        return True
    team = [p for p in story.player_team if p and not getattr(p, "is_egg", False)]
    picked = []

    def one(item):
        if item is None:
            return show(["Come back with some Berries!"])
        picked.append(item)
        if len(picked) < 2:
            return ask()
        juice = bf.blend(*picked)

        def give(k):
            if k is None:
                return show(["Another time, then!"])
            for b in picked:
                story.inventory[b] -= 1
            story.story_flags["xy_blend_day"] = bf.today()
            add_style(story, 2)
            show(["One %s, freshly blended!" % juice[0], bf.drink(team[k], juice)])
        _pick(state, ["That makes a %s! Who drinks it?" % juice[0]], "WHO DRINKS IT?",
              [(getattr(p, "display_name", "?"), n) for n, p in enumerate(team)], give)

    def ask():
        have = [b for b in bf.bag_berries(story) if story.inventory.get(b, 0) - picked.count(b) > 0]
        if not have:
            return show(["You'll need two Berries for a blend."])
        _pick(state, ["Berry %d of 2 for the blender:" % (len(picked) + 1)], "WHICH BERRY?",
              [("%s x%d" % (_label(b).upper(), story.inventory.get(b, 0) - picked.count(b)), b) for b in have], one)
    if sum(story.inventory.get(b, 0) for b in bf.bag_berries(story)) < 2:
        show(["I blend juice from two of your Berries - bring me two!"])
        return True
    ask()
    return True


def _sky(state, ev, show):
    """{"world": "kalos_story", "sky": {trainer}, "flag": ...}: a Sky Trainer's Sky Battle (X; Batch 15) - only Pokemon that
    can fly or float take part (src/world/sky_battle.py); with none of yours able, they say so."""
    from src.world import sky_battle
    from src.states.overworld.common import _say_then, _start_event_battle
    game, t = state.game, ev["sky"]
    who = t["name"].replace("Sky Trainer ", "")
    if not sky_battle.ready(game):
        show(["%s: Let's have a Sky Battle! ...Oh. None of your Pokemon can fly or float." % who,
              "Only Pokemon that can take to the air can battle up here. Come back with one."])
        return True
    info = dict(t, battle_options={"sky": True}, _intro_lines=["%s: Up here, it's a Sky Battle!" % who])
    intro = _start_event_battle(game, getattr(state, "area_key", None) or game.story_manager.current_area_key, info, ev.get("flag"))
    _say_then(state, ["%s: You there! How about a Sky Battle? Only Pokemon that can fly or float may take part." % who],
              lambda: game.change_state(intro))
    return True


def _rift(state, ev, show):
    """{"rift": area}: one of Hyperspace Lumiose's five rift portals (Jordan 12-01, the walked hub): it opens for the donut
    of its taste with the stars it needs (donuts.zone_for), and in you go - hyperspace.py eats the donut on the way in."""
    from src.world import donuts
    game = state.game
    key = ev["rift"]
    area = donuts.themes(game).get(key) or {}
    hs = area.get("hyperspace") or {}
    theme, taste, stars = hs.get("theme", "rift"), str(hs.get("taste", "")).lower(), int(hs.get("stars", 0))
    donut = game.story_manager.story_flags.get(donuts.FLAG) or None
    need = "a %s donut" % taste + (" with %d star%s" % (stars, "" if stars == 1 else "s") if stars else "")
    if not donut:
        show(["(A swirling rift: the %s. It smells %s...)" % (theme, taste),
              "(It needs %s to open. Ansha's Donut Shop is right here.)" % need])
        return True
    if donuts.zone_for(game, donut) != key:
        show(["(The %s shimmers, but your %s doesn't open it.)" % (theme, donut.get("name", "donut")),
              "(It needs %s.)" % need])
        return True
    name = donut.get("name", "donut")
    start = donuts.start_run(game, key, donut)   # (12-01: one Hyperspace Lumiose, the rift its theme; find its core)
    state.go_to_area(start, "You took a bite of the %s... the %s opens up around you! Find the rift core!" % (name, theme))
    return True


def _za_starter(state, ev, lines, show):
    """{"za_starter": true, "level": n}: Legends Z-A's first partner (batch 14, five years later): your Team MZ partner lends
    you one of the three that chased the Pancham, at the chapter's level (Jordan 11-30: no cakewalk)."""
    from src.world import story_events
    game = state.game
    story = game.story_manager
    if story.story_flags.get("za_starter"):
        show(["Go on - get your bag back!"])
        return True

    def picked(v):
        if v is None:
            show(["Take your time - but that Pancham's getting away!"])
            return
        story.story_flags["za_starter"] = int(v)
        story.story_flags["received_starter_lumiose"] = True   # (the Lumiose City region's first partner, 12-01)
        show([story_events.gift_pokemon(game, int(v), int(ev.get("level") or 60), None)])
    _pick(state, lines, "WHICH POKEMON?", [(name.upper(), pid) for pid, name in ZA.items()], picked)
    return True


def _show_ability(state, ev, show):
    """{"show_ability": [ability keys], "gift", "flag", "ask", "thanks", "done"}: someone who wants to see a Pokemon with
    one of these Abilities in your party, and thanks you once (Lumiose's office scientist: a Star Piece for a Veil, X)."""
    from src.pokemon import abilities
    game = state.game
    story = game.story_manager
    if story.story_flags.get(ev["flag"]):
        show(list(ev.get("done") or ["Thank you again!"]))
        return True
    want = set(ev["show_ability"])
    mon = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)
                and str(abilities.ability(game, p) or "").upper().replace("_", "").replace("-", "") in want), None)
    if mon is None:
        show(list(ev.get("ask") or ["..."]))
        return True
    story.inventory[ev["gift"]] = story.inventory.get(ev["gift"], 0) + 1
    story.story_flags[ev["flag"]] = True
    from src.pokemon import forms
    show(list(ev.get("thanks") or []) + ["%s received a %s!" % (getattr(game, "player_name", "You"), forms.item_label(ev["gift"]))])
    return True


def _galette(state, show):
    """North Boulevard's Galette stand (X): Lumiose Galettes for sale, and a free Moomoo Milk once a day."""
    import datetime
    from src.states.overworld.common import _say_then
    from src.states.systems import PokeMartState
    game = state.game
    story = game.story_manager
    today = datetime.date.today().isoformat()
    lines = ["Lumiose's famous flavour, baked right here! Won't you try a Lumiose Galette - or a dozen?"]
    add_style(story, 1)
    if story.story_flags.get("xy_galette_milk_day") != today:
        story.story_flags["xy_galette_milk_day"] = today
        story.inventory["MOOMOO_MILK"] = story.inventory.get("MOOMOO_MILK", 0) + 1
        lines += ["You came right in the middle of our special! Here's a free Moomoo Milk - perfect with a galette!",
                  "%s received a Moomoo Milk!" % getattr(game, "player_name", "You")]
    _say_then(state, lines, lambda: game.change_state(PokeMartState(game, state, stock=["LUMIOSE_GALETTE"])))
    return True


# ------------------------------------------------------------------------------------------- Lumiose's systems (batch 7c)
# Jordan 11-30 (questions/KALOS.md 13-16): X's style score, the Lumi Cabs, the Loto-ID, the Juice Shoppe and Hotel
# Richissime's part-time jobs - each a small, self-contained piece here, driven by events in kalos.py.
STYLE_MAX = 200


def style(story):
    """X's hidden style score (0-200): it rises as you spend and do things in Lumiose."""
    return int((story.story_flags or {}).get("xy_style", 0))


def add_style(story, n):
    story.story_flags["xy_style"] = min(STYLE_MAX, style(story) + int(n))


def _pay(story, cost):
    if getattr(story, "money", 0) < cost:
        return False
    story.money -= cost
    return True


def _pick(state, lines, title, rows, done):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    _say_then(state, list(lines or []), lambda: game.change_state(PickListState(game, state, title, rows, done)))


def _cab(state, ev, lines, show):
    """{"cab": [[label, area, x, y], ...], "fare": base}: a Lumi Cab (X): pick a stop, pay the fare - a stop on another
    street costs more, a gate more again, and half with 140 style (Bulbapedia) - and the cab sets you down there.
    "free": Alexa's rides from Lumiose Press. "flat": one fare to any stop - the Gogoat Shuttle ($200 along one boulevard,
    batch 15), its stops the boulevard's own."""
    from src.states.overworld import AreaTransitionState
    game = state.game
    story = game.story_manager
    here = getattr(state, "area_key", None) or story.current_area_key
    stops = list(ev["cab"])

    def fare(s):
        if ev.get("free"):
            return 0
        if ev.get("flat"):
            return int(ev["flat"])
        f = int(ev.get("fare", 100)) * (1 if s[1] == here else 3 if "gate" in str(s[0]).lower() else 2)   # (a Route gate stop, by its name: every stop's area is a boulevard; 12-01)
        return f // 2 if style(story) >= 140 else f
    rows = [("%s  $%d" % (s[0], fare(s)) if fare(s) else s[0], i) for i, s in enumerate(stops)][:12]

    def go(i):
        game.change_state(state)
        if i is None:
            show(["Another time, then!"])
            return
        s = stops[i]
        if not _pay(story, fare(s)):
            show(["Driver: Hmm, that's not enough for the fare. Come back when you've got it!"])
            return
        add_style(story, 1)
        game.walk_town_pos = (s[1], (int(s[2]), int(s[3])), (0, 1))
        game.walk_town_room = None
        game.change_state(AreaTransitionState(game, s[1], initial_message=[
            ("The Gogoat trotted along the boulevard to %s." if ev.get("flat") else "You were set down: %s.") % s[0]]))
    _pick(state, lines or ["Driver: Lumi Cab, at your service! Where to?"], "WHERE TO?", rows, go)
    return True


LOTO_PRIZES = [(5, "MASTER_BALL"), (4, "RARE_CANDY"), (3, "PP_MAX"), (2, "PP_UP"), (1, "MOOMOO_MILK")]


def _loto(state, ev, lines, show):
    """The Loto-ID Center (X): one draw a day; the more of its last digits match your ID No., the better the prize."""
    import datetime
    import random
    game = state.game
    story = game.story_manager
    today = datetime.date.today().isoformat()
    if story.story_flags.get("xy_loto_day") == today:
        show(["You've already drawn today. Come back tomorrow - that's the Loto-ID way!"])
        return True
    story.story_flags["xy_loto_day"] = today
    draw = "%05d" % random.Random(today + str(story.trainer_id)).randint(0, 99999)
    mine = "%05d" % (int(story.trainer_id) % 100000)
    n = next((k for k in range(5, 0, -1) if draw[-k:] == mine[-k:]), 0)
    out = list(lines or []) + ["Today's number is %s! Your ID No. is %s..." % (draw, mine)]
    prize = next((it for k, it in LOTO_PRIZES if n >= k), None)
    if prize:
        from src.pokemon import forms
        story.inventory[prize] = story.inventory.get(prize, 0) + 1
        out += ["%d digit%s match! You win: %s!" % (n, "s" if n > 1 else "", forms.item_label(prize))]
    else:
        out += ["No match today... Try your luck again tomorrow!"]
    show(out)
    return True


JUICES = [("Colorful Shake", "friend", 20, 300), ("Pink Juice", "friend", 10, 200), ("Rare Soda", "level", 1, 3000)]


def _juice(state, ev, lines, show):
    """The Juice Shoppe (X): one drink a day for a Pokemon with you - a shake it loves (friendship) or a Rare Soda (a
    level). X's Berry blends and EV juices wait for EVs."""
    import datetime
    game = state.game
    story = game.story_manager
    today = datetime.date.today().isoformat()
    if story.story_flags.get("xy_juice_day") == today:
        show(["One drink a day - fresh ones tomorrow!"])
        return True
    team = [p for p in story.player_team if p and not getattr(p, "is_egg", False)]

    def drink(j):
        game.change_state(state)
        if j is None:
            show(["Come back when you're thirsty!"])
            return
        name, kind, amt, cost = JUICES[j]

        def give(k):
            game.change_state(state)
            if k is None:
                show(["Another time, then!"])
                return
            if not _pay(story, cost):
                show(["That's not enough money, I'm afraid!"])
                return
            mon = team[k]
            story.story_flags["xy_juice_day"] = today
            add_style(story, 2)
            if kind == "friend":
                mon.friendship = min(255, int(getattr(mon, "friendship", 0) or 0) + amt)
                show(["%s drank the %s! It looks so happy." % (getattr(mon, "name", "It"), name)])
            else:
                mon.level_up(amt)   # (as a Rare Candy does)
                show(["%s drank the %s! It grew to Lv. %d!" % (getattr(mon, "name", "It"), name, mon.level)])
        _pick(state, [], "WHO DRINKS IT?", [(getattr(p, "name", "?"), i) for i, p in enumerate(team)], give)
    _pick(state, lines or ["Welcome to the Juice Shoppe! Today's drinks:"], "WHICH DRINK?",
          [("%s  $%d" % (n, c), i) for i, (n, _k, _a, c) in enumerate(JUICES)], drink)
    return True


ORDERS = [["galette", "croissant", "macaron", "crepe"], ["with tea", "with coffee", "with milk", "with juice"],
          ["to room 202", "to room 305", "to room 410", "to room 501"], ["right away", "in an hour", "at dawn", "at noon"]]
HIDE = {"under the bed": "I was lying down when I last had it...", "in the wardrobe": "I was hanging up my coat...",
        "behind the curtain": "I was looking out of the window...", "by the lamp": "I was reading late at night...",
        "in the bathroom": "I was washing my hands..."}


def _hotel_job(state, ev, lines, show):
    """Hotel Richissime's part-time jobs (X: three a day): room service - repeat a guest's order to the concierge part by
    part; making beds - the four rooms in the order the attendant calls them; lost and found - where the guest left it,
    from their clue. Pay: X's starting rates ($650 to $2,000), more the more you get right."""
    import datetime
    import random
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    today = datetime.date.today().isoformat()
    done = [k for k in ("room", "beds", "lost") if story.story_flags.get("xy_job_%s" % k) == today]
    if len(done) == 3:
        show(["That's all three of today's jobs - thank you! Come back tomorrow."])
        return True
    rnd = random.Random()

    def paid(job, right, of, top):
        story.story_flags["xy_job_%s" % job] = today
        cash = 650 + (top - 650) * right // of if right else 0
        story.money = getattr(story, "money", 0) + cash
        add_style(story, 3 if right == of else 1)
        game.change_state(state)
        show(["You got %d of %d right." % (right, of),
              ("Here's your pay: $%d. Thank you!" % cash) if cash else "No pay this time, I'm afraid..."])

    def room_service():
        order = [rnd.choice(o) for o in ORDERS]
        got = []

        def ask(i):
            def picked(v):
                if v is None:
                    return paid("room", 0, len(ORDERS), 2000)
                got.append(v)
                if len(got) == len(ORDERS):
                    return paid("room", sum(a == b for a, b in zip(got, order)), len(ORDERS), 2000)
                ask(i + 1)
            opts = list(ORDERS[i])
            rnd.shuffle(opts)
            game.change_state(state)
            _pick(state, [], "THE ORDER: PART %d" % (i + 1), [(o, o) for o in opts], picked)
        game.change_state(state)
        _say_then(state, ["Guest: I'd like a %s %s, %s, %s. Got that?" % tuple(order),
                          "(Now repeat the order to the concierge, Stew!)"], lambda: ask(0))

    def beds():
        rooms = ["Room 1", "Room 2", "Room 3", "Room 4"]
        call = rooms[:]
        rnd.shuffle(call)
        got = []

        def nxt(v):
            if v is None:
                return paid("beds", sum(a == b for a, b in zip(got, call)), 4, 1500)
            got.append(v)
            if len(got) == 4:
                return paid("beds", sum(a == b for a, b in zip(got, call)), 4, 1500)
            game.change_state(state)
            _pick(state, [], "WHICH ROOM NEXT?", [(r, r) for r in rooms], nxt)
        game.change_state(state)
        _say_then(state, ["Attendant Ward: Quick! Change the sheets in this order: %s!" % ", ".join(call)],
                  lambda: _pick(state, [], "WHICH ROOM FIRST?", [(r, r) for r in rooms], nxt))

    def lost():
        spot = rnd.choice(sorted(HIDE))

        def found(v):
            paid("lost", int(v == spot), 1, 1200)
        game.change_state(state)
        _pick(state, ["Maid Esse: A guest lost a brooch. They said: \"%s\" Mind you don't step on it!" % HIDE[spot]],
              "WHERE IS IT?", [(h.capitalize(), h) for h in sorted(HIDE)], found)

    left = [(n, k) for n, k in (("Room service", "room"), ("Making beds", "beds"), ("Lost and found", "lost")) if k not in done]

    def start(k):
        if k is None:
            game.change_state(state)
            show(["Another time, then!"])
            return
        {"room": room_service, "beds": beds, "lost": lost}[k]()
    _pick(state, lines or ["Looking for part-time work? Today's jobs:"], "WHICH JOB?", left, start)
    return True


def _style_door(state, ev, lines, show):
    """{"style_door": n}: Boutique Couture's doorman (X): he lets you in once you're stylish enough."""
    story = state.game.story_manager
    if style(story) >= int(ev["style_door"]):
        show(["Doorman: Why, look at that style! Please, do come in!"])
    else:
        show(["Doorman: I'm so sorry - this boutique is for the most stylish customers only.",
              "Try all sorts of things around Lumiose City, and your style will shine!"])
    return True


def _buttons(state, ev, lines, show):
    """Xerosic's red and blue buttons (X, Lysandre Labs B3F): either way, the ultimate weapon rises in Geosenge."""
    game = state.game
    story = game.story_manager

    def push(c):
        game.change_state(state)
        if c is None:
            show(["Xerosic: Come on! Push one! The research awaits!"])
            return
        story.story_flags["lysandre_labs_cleared"] = True
        story.story_flags["xy_button"] = c
        said = (["You pushed the red button.", "Xerosic: Oh ho ho! The red one! Too bad - that one wakes the weapon!"] if c == "red" else
                ["You pushed the blue button.", "Xerosic: The blue one! Winner, winner! ...But I'll wake the weapon anyway!",
                 "(Xerosic presses a remote.)"])
        show(said + ["Xerosic: Look at the monitor! The ultimate weapon is reborn - the poisonous flower has bloomed in Geosenge Town!",
                     "Xerosic: All shall perish - except Team Flare!"])
    _pick(state, ["Xerosic: Behind me are a red button and a blue button. One wakes the ultimate weapon.",
                  "Xerosic: Push one! Come on, push one!"], "WHICH BUTTON?", [("Red button", "red"), ("Blue button", "blue")], push)
    return True
