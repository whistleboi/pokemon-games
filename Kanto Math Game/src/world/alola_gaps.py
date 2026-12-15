"""Alola's gap batches (the 12-14 audit, kanto_handoff/ALOLA_GAPS_12-14.md; Jordan's answers in GAP_DECISIONS_1213.md).
The region hook {"world": "alola_gaps", <key>: ...}; the map people are dev/builders/town_maps/alola_gaps.py.

G1 (Tip A):
    hyper        Mr. Hyper in Hau'oli's Shopping Mall (USUM: after the title): a Bottle Cap trains one stat of a Lv. 100
                 Pokemon to the top, a Gold Bottle Cap every stat. (The Bag's own use of the caps stays: it's shared with
                 the regions that give them.)
    totem_gift   {"id", "level"}: Samson Oak's prize, a Totem-sized Pokemon (Pokemon.make_totem).
    photo        the Alola Photo Club's studio: a Pokemon, a backdrop and a pose; the photo is shown and saved as a picture
                 (src/states/photo_club.py).
"""
STATS = (("HP", "HP"), ("ATTACK", "Attack"), ("DEFENSE", "Defense"), ("SPATK", "Sp. Atk"), ("SPDEF", "Sp. Def"),
         ("SPEED", "Speed"))
HYPER_LEVEL = 100


def _ivs(p):
    return p.__dict__.get("ivs") or {k: 15 for k, _l in STATS}


def _pick(state, title, rows, chose, lines):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, list(lines), lambda: game.change_state(PickListState(game, state, title, rows, chose)))


def _hyper(state, ev, lines, show):
    game, story = state.game, state.game.story_manager
    who = "Mr. Hyper"
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    rows = [(f"{p.display_name} Lv {p.level}", i) for i, p in enumerate(team)]

    def train(p, stat):
        inv = story.inventory
        ivs = dict(_ivs(p))
        before = p.get_max_hp()
        if stat == "ALL":
            inv["GOLD_BOTTLE_CAP"] = inv.get("GOLD_BOTTLE_CAP", 0) - 1
            ivs = {k: 31 for k in ivs}
            said = f"{p.display_name}'s every stat is as strong as it can be!"
        else:
            inv["BOTTLE_CAP"] = inv.get("BOTTLE_CAP", 0) - 1
            ivs[stat] = 31
            said = f"{p.display_name}'s {dict(STATS)[stat]} is as strong as it can be!"
        for k in ("BOTTLE_CAP", "GOLD_BOTTLE_CAP"):
            if inv.get(k, 0) <= 0:
                inv.pop(k, None)
        p.ivs = ivs
        p.current_hp = min(p.get_max_hp(), p.current_hp + max(0, p.get_max_hp() - before))
        show([f"{who}: HYPER TRAINING! Hup! Hup! HUUUP!", said, f"{who}: Hyper Training complete!"])

    def chose(i):
        if i is None:
            return show([f"{who}: Come back when you're ready for some HYPER training!"])
        p = team[i]
        if int(p.level) < HYPER_LEVEL:
            return show([f"{who}: {p.display_name} isn't Lv. {HYPER_LEVEL} yet! Hyper Training is only for Pokemon at the top!"])
        ivs = _ivs(p)
        if all(v >= 31 for v in ivs.values()):
            return show([f"{who}: {p.display_name} is already as strong as it can be! Nothing left to train!"])
        bc, gc = story.inventory.get("BOTTLE_CAP", 0), story.inventory.get("GOLD_BOTTLE_CAP", 0)
        if bc <= 0 and gc <= 0:
            return show([f"{who}: No Bottle Caps? No HYPER training! Bring me a Bottle Cap!"])
        opts = [(f"{label} - Bottle Cap", k) for k, label in STATS if ivs.get(k, 0) < 31] if bc > 0 else []
        if gc > 0:
            opts.append(("Every stat - Gold Bottle Cap", "ALL"))
        _pick(state, "WHICH STAT?", opts, lambda s: show([f"{who}: Changed your mind?"]) if s is None else train(p, s),
              [f"{who}: Which stat shall we take to the top?"])

    _pick(state, "WHICH POKEMON?", rows, chose,
          list(lines or [f"{who}: I am Mr. Hyper! Give me a Bottle Cap and I'll HYPER train a Lv. {HYPER_LEVEL} Pokemon!"]))


def _totem_gift(state, ev, lines, show):
    from src.world import story_events
    game, story = state.game, state.game.story_manager
    g = ev["totem_gift"]
    before, pc_before = len(story.player_team), list(story.pc_pokemon)
    said = story_events.gift_pokemon(game, int(g["id"]), g.get("level"))
    if len(story.player_team) > before:
        mon = story.player_team[-1]
    else:
        mon = next((p for p in story.pc_pokemon if p is not None and not any(p is q for q in pc_before)), None)
    if mon is not None:
        mon.make_totem()
    show(list(lines or []) + [said])


def _photo(state, ev, lines, show):
    from src.states import photo_club
    game, story = state.game, state.game.story_manager
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    who = "Photographer"

    def chose(i):
        if i is None:
            return show([f"{who}: Come back any time - the studio's always open!"])
        p = team[i]
        _pick(state, "BACKDROP", [(name, key) for key, name in photo_club.BACKDROPS], lambda bg: pose(p, bg),
              [f"{who}: {p.display_name}, what a star! Now, a backdrop."])

    def pose(p, bg):
        if bg is None:
            return show([f"{who}: Maybe another time!"])
        _pick(state, "POSE", [(name, key) for key, name in photo_club.POSES], lambda ps: snap(p, bg, ps),
              [f"{who}: And how will you two pose?"])

    def snap(p, bg, ps):
        if ps is None:
            return show([f"{who}: Maybe another time!"])
        pic = photo_club.compose(game, p, bg, ps)
        path = photo_club.save(game, pic)
        story.story_flags["al_photos"] = int(story.story_flags.get("al_photos", 0) or 0) + 1
        done = [f"{who}: Say 'Alola'! ... Wonderful!"] + ([f"(The photo was saved: {path})"] if path else [])
        game.change_state(photo_club.PhotoState(game, state, pic, lambda: show(done)))

    _pick(state, "WHICH POKEMON?", [(f"{p.display_name} Lv {p.level}", i) for i, p in enumerate(team)], chose,
          list(lines or [f"{who}: Welcome to the Alola Photo Club! Who's in the photo with you today?"]))


# ---------------------------------------------------------------- G2: the Battle Royal Dome's ranks (Bulbapedia's Dome page)
# Four ranks - Normal, Super, Hyper, Master; first place opens the next. Three Pokemon each: yours (exactly three in the
# party, no two of one species or held item, no special Pokemon - the Battle Tree's rules) at Lv. 50 (USUM: Lv. 30 in
# Normal Rank), and three Trainers with three Pokemon each from the Tree's sets (Ultra Moon's, assets/data/alola_tree.json:
# its Trainers weakest first, a quarter of the list a rank - the Dome's own lists aren't read from the file). BP by place
# and rank, as the page's table. Five Master wins in a row bring the Masked Royal (his six, three of them a battle).
RANKS = (("Normal", 30, (2, 1, 1, 1)), ("Super", 50, (3, 2, 1, 1)), ("Hyper", 50, (4, 3, 2, 1)), ("Master", 50, (5, 3, 2, 1)))
RANK_FLAG, STREAK_FLAG = "al_royal_ranks", "al_royal_master_streak"
ROYAL_EVERY = 5
ROYAL_TEAM = {2007: (["ICE-BEAM", "MOONBLAST", "PROTECT", "NASTY-PLOT"], "FOCUS_SASH"),
              143: (["RETURN", "PROTECT", "CURSE", "SELF-DESTRUCT"], "SITRUS_BERRY"),
              462: (["FLASH-CANNON", "THUNDERBOLT", "VOLT-SWITCH", "DISCHARGE"], "CHOICE_SPECS"),
              628: (["BRAVE-BIRD", "ROCK-SLIDE", "SUPERPOWER", "PROTECT"], "ADRENALINE_ORB"),
              740: (["ICE-HAMMER", "CLOSE-COMBAT", "PURSUIT", "PROTECT"], "QUICK_CLAW"),
              745: (["COUNTER", "STONE-EDGE", "SNARL", "PROTECT"], "LIFE_ORB")}


def ranks_open(story):
    return max(1, min(len(RANKS), int(story.story_flags.get(RANK_FLAG, 1) or 1)))


def royal_problem(game):
    """Why your party can't enter (lines), else None."""
    from src.world import battle_tree
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if len(team) != 3:
        return [f"A Battle Royal takes exactly three Pokemon. You have {len(team)} with you.",
                "Leave the rest in the PC - there's one in the Pokemon Center next door."]
    kinds = [battle_tree._species(game, getattr(p, "id", 0)) for p in team]
    if len(set(kinds)) < 3:
        return ["You can't enter two of the same Pokemon."]
    items = [p.held_item for p in team if getattr(p, "held_item", None)]
    if len(set(items)) < len(items):
        return ["Two of your Pokemon hold the same item. Each must hold a different one (or none)."]
    if any(k in battle_tree.BANNED for k in kinds):
        return ["Special Pokemon such as legends and mythical Pokemon can't enter a Battle Royal."]
    return None


def royal_foes(game, rank, royal=False):
    """Three Trainers' infos for this rank (the Masked Royal first, when it's his turn)."""
    import random
    from src.world import battle_tree
    pool = battle_tree.tree_data(game)["trainers"]
    q = len(pool) // len(RANKS)
    window = pool[rank * q:(rank + 1) * q] or pool
    lv = RANKS[rank][1]
    out = []
    if royal:
        ids = random.sample(sorted(ROYAL_TEAM), 3)
        out.append({"name": "The Royal", "class": "PRO_WRESTLER", "sprite": "sm_theroyal.png", "team": ids,
                    "movesets": {str(i): ROYAL_TEAM[i][0] for i in ids}, "held": [ROYAL_TEAM[i][1] for i in ids]})
    for t in random.sample(window, 3 - len(out)):
        out.append(battle_tree._info(game, t, 3))
    for info in out:
        info["levels"] = [lv] * len(info["team"])
        info.pop("rewards", None)
    return out


def _royal_rank(state, ev, lines, show):
    from src.states.overworld.common import _say_then, _start_event_battle
    game, story = state.game, state.game.story_manager
    who = "Receptionist"
    rows = [(f"{name} Rank (Lv. {lv})", i) for i, (name, lv, _bp) in enumerate(RANKS[:ranks_open(story)])]

    def chose(rank):
        if rank is None:
            return show([f"{who}: We hope to see you in the ring soon!"])
        problem = royal_problem(game)
        if problem:
            return show(problem)
        royal = rank == len(RANKS) - 1 and int(story.story_flags.get(STREAK_FLAG, 0) or 0) >= ROYAL_EVERY
        foes = royal_foes(game, rank, royal)
        first = dict(foes[0])
        first["battle_options"] = {"royal": foes[1:], "level_cap": RANKS[rank][1]}
        first["rewards"] = {"balls": 0}
        for p in story.player_team:   # (everyone in fine shape before a round, as the Dome does)
            if p is not None:
                p.current_hp, p.status = p.get_max_hp(), None
        facility = {"world": "alola_gaps", "royal": rank, "masked": royal}
        intro = _start_event_battle(game, story.current_area_key, dict(first, _intro_lines=["..."]), None)
        battle = getattr(intro, "next_state", None) or intro
        battle.facility = facility
        battle.after_battle = lambda b, won: facility.update(place=int(getattr(b, "royal_place", 4) or 4))
        say = [f"{who}: {RANKS[rank][0]} Rank! Your Pokemon above Lv. {RANKS[rank][1]} battle at Lv. {RANKS[rank][1]}."]
        if royal:
            say = ["The Royal: WOOOO! Five Master Rank wins in a row?! Then you face ME, cousin!"] + say
        _say_then(state, say + [f"{who}: Into the ring! Good luck!"], lambda: game.change_state(intro))

    _pick(state, "WHICH RANK?", rows, chose,
          list(lines or [f"{who}: Welcome to the Battle Royal Dome! Three Pokemon each, four Trainers - which rank?"]))


def after_battle(game, info, won):
    """A Dome round over: BP by place and rank, the next rank opened by a first place, the Master Rank's streak and
    ribbon. Returns the lines to say back in the lobby."""
    from src.world import alola_ribbons, battle_points
    story = game.story_manager
    if "royal" not in info:
        return None
    rank, place = int(info["royal"]), int(info.get("place", 4) or 4)
    name, _lv, table = RANKS[rank]
    got = battle_points.add_bp(story, table[min(place, 4) - 1])
    lines = [f"Receptionist: {name} Rank, place {place}! You earned {got} BP."]
    if place == 1 and rank + 1 < len(RANKS) and ranks_open(story) <= rank + 1:
        story.story_flags[RANK_FLAG] = rank + 2
        lines.append(f"Receptionist: The {RANKS[rank + 1][0]} Rank is open to you now!")
    if rank == len(RANKS) - 1:
        if info.get("masked"):
            story.story_flags[STREAK_FLAG] = 0   # (win or lose, the streak starts again after the Royal)
        else:
            story.story_flags[STREAK_FLAG] = int(story.story_flags.get(STREAK_FLAG, 0) or 0) + 1 if place == 1 else 0
        if place == 1 and alola_ribbons.give(alola_ribbons.team(story), "BATTLE_ROYAL_MASTER"):
            lines.append(f"Your team received the {alola_ribbons.label('BATTLE_ROYAL_MASTER')}!")
    return lines


KEYS = {"hyper": _hyper, "totem_gift": _totem_gift, "photo": _photo, "royal_rank": _royal_rank}


def event(state, ev, lines, show):
    for key, fn in KEYS.items():
        if ev.get(key):
            return fn(state, ev, lines, show)
    return show(list(lines or ["..."]))


def condition(story, arg):
    return False
