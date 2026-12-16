"""XD's Battle Bingo (Orre canon gaps G4, Jordan's cards 12-13; the cards as Bulbapedia's "Battle Bingo" page lists them,
Serebii's /xd/bingo/ for the rules). Played at the Battle Bingo desk in Realgam Tower's lobby, in Part 2.

A card is a 4x4 grid: 13 Pokemon panels and three "?" panels (a Master Ball, +1 EP, +2 EP). You start with the card's own
Pokemon (2 EP), two Master Balls and room for four. Every Pokemon here is a loan with ONE move, at one level (BINGO_LEVEL: the
pages give none), and nothing you catch is kept. The first panel can be any; after that, only a panel next to one you've
cleared (up, down, left, right). Each challenge costs the Pokemon you send 1 EP (a "?" panel too). A Pokemon panel is
cleared by knocking its Pokemon out in a single battle, or with a Master Ball (a sure catch, no battle): the caught Pokemon
joins with 2 EP. A lost battle keeps its EP spent and the panel stays. Each line of four (rows, columns, diagonals: ten)
gives the Pokemon that finished it 1 EP. The card ends when nobody has EP, every panel is cleared, or you stop.

Pay (Poke Coupons, src/world/orre_coupons.py; G5b): the tier's rate per line, a full card's bonus for EP and Master Balls left, and the
card's item the first time it's cleared. Novice cards are open at first; Regular once every Novice card is cleared, Expert
after Regular, Extra after Expert; the Special Bonsly Card once Bonsly is home (xd_bonsly_home). Not built: 1-Panel Mode.

The run is kept in story_flags[KEY] (saved): the card, the cleared panels, your Pokemon [species, move, EP], the balls.
    event(state, ev, lines, show)  -> the desk: play / go on / stop
    after_battle(game, battle, won) -> lines (src/states/battle.py, as a Battle CD's)"""
KEY = "_bingo"
COST = 500
BINGO_LEVEL = 30
MB, EP1, EP2 = "MB", "EP1", "EP2"
TIERS = {"NOVICE": (20, "ETHER", 2), "REGULAR": (40, "MAX_ETHER", 1), "EXPERT": (80, "ELIXIR", 1),
         "EXTRA": (200, "MAX_ELIXIR", 1), "SPECIAL": (40, "MAX_REVIVE", 1)}   # (coupons per line, ten lines = the page's low band;
                                                                              #  first clear's item, how many)
ORDER = ("NOVICE", "REGULAR", "EXPERT", "EXTRA")


def _c(name, tier, start, rows):
    return {"name": name, "tier": tier, "start": start, "panels": [p for r in rows for p in r]}


# (species, move); MB / EP1 / EP2 are the "?" panels
CARDS = [
    _c("Dragonair Card", "NOVICE", (148, "OUTRAGE"), [
        [(4, "FLAMETHROWER"), MB, (258, "SURF"), (60, "SURF")],
        [(252, "GIGA-DRAIN"), (255, "FLAMETHROWER"), (315, "GIGA-DRAIN"), (152, "GIGA-DRAIN")],
        [(155, "FLAMETHROWER"), (7, "SURF"), EP2, (158, "SURF")],
        [EP1, (1, "GIGA-DRAIN"), (223, "SURF"), (37, "FLAMETHROWER")]]),
    _c("3-Type Card", "NOVICE", (33, "SLUDGE-BOMB"), [
        [(114, "MEGA-DRAIN"), (336, "SLUDGE-BOMB"), (191, "GIGA-DRAIN"), (231, "EARTHQUAKE")],
        [(95, "EARTHQUAKE"), MB, (152, "GIGA-DRAIN"), (316, "SLUDGE-BOMB")],
        [(252, "GIGA-DRAIN"), (88, "SLUDGE-BOMB"), (23, "SLUDGE-BOMB"), EP1],
        [(273, "GIGA-DRAIN"), EP2, (76, "EARTHQUAKE"), (27, "EARTHQUAKE")]]),
    _c("4-Type Card", "NOVICE", (270, "GIGA-DRAIN"), [
        [EP1, (83, "AERIAL-ACE"), (104, "FOCUS-PUNCH"), EP2],
        [(27, "EARTHQUAKE"), (81, "SPARK"), (231, "EARTHQUAKE"), (125, "SHOCK-WAVE")],
        [(21, "AERIAL-ACE"), MB, (84, "AERIAL-ACE"), (273, "GIGA-DRAIN")],
        [(331, "NEEDLE-ARM"), (100, "THUNDERBOLT"), (102, "GIGA-DRAIN"), (16, "WING-ATTACK")]]),
    _c("Charmander Card", "REGULAR", (4, "FLAMETHROWER"), [
        [(231, "EARTHQUAKE"), (255, "FLAMETHROWER"), EP1, (16, "AERIAL-ACE")],
        [(361, "ICE-BEAM"), (276, "AERIAL-ACE"), (50, "EARTHQUAKE"), (56, "BRICK-BREAK")],
        [EP2, (66, "BRICK-BREAK"), (21, "DRILL-PECK"), (58, "FLAMETHROWER")],
        [(104, "EARTHQUAKE"), MB, (363, "ICE-BEAM"), (296, "BRICK-BREAK")]]),
    _c("Pikachu Card", "REGULAR", (25, "THUNDERBOLT"), [
        [(50, "EARTHQUAKE"), (114, "MEGA-DRAIN"), (299, "ROCK-THROW"), (325, "PSYCHIC")],
        [EP1, (88, "SLUDGE-BOMB"), (17, "WING-ATTACK"), (56, "BRICK-BREAK")],
        [(37, "FLAMETHROWER"), MB, (60, "SURF"), (261, "CRUNCH")],
        [(12, "SILVER-WIND"), (361, "ICE-BEAM"), (353, "SHADOW-BALL"), EP2]]),
    _c("Rock vs Flying Card", "REGULAR", (185, "ROCK-THROW"), [
        [(22, "DRILL-PECK"), EP2, (226, "SURF"), (6, "FLAMETHROWER")],
        [(123, "SILVER-WIND"), (227, "STEEL-WING"), MB, (178, "PSYCHIC")],
        [EP1, (169, "SLUDGE-BOMB"), (207, "EARTHQUAKE"), (198, "FEINT-ATTACK")],
        [(334, "DRAGON-BREATH"), (142, "HYPER-BEAM"), (225, "ICE-BEAM"), (357, "MAGICAL-LEAF")]]),
    _c("SOS Magikarp Card", "EXPERT", (129, "SPLASH"), [
        [(94, "PSYCHIC"), (310, "THUNDERBOLT"), (195, "EARTHQUAKE"), (332, "NEEDLE-ARM")],
        [EP2, (105, "ROCK-TOMB"), (171, "SURF"), MB],
        [(101, "THUNDERBOLT"), (24, "SLUDGE-BOMB"), (76, "ROCK-THROW"), (82, "THUNDERBOLT")],
        [(71, "RAZOR-LEAF"), (73, "WATER-PULSE"), EP1, (110, "SLUDGE-BOMB")]]),
    _c("Waterproof Card", "EXPERT", (55, "BRICK-BREAK"), [
        [(342, "CRUNCH"), (260, "EARTHQUAKE"), (279, "AERIAL-ACE"), (283, "SHADOW-BALL")],
        [(73, "SLUDGE-BOMB"), (230, "DRAGON-BREATH"), (224, "FLAMETHROWER"), (171, "SHOCK-WAVE")],
        [(121, "PSYCHIC"), (369, "ROCK-SLIDE"), (131, "ICE-BEAM"), EP1],
        [MB, (272, "MEGA-DRAIN"), EP2, (62, "BRICK-BREAK")]]),
    _c("Counter Card", "EXPERT", (123, "AERIAL-ACE"), [
        [(45, "PETAL-DANCE"), (195, "EARTHQUAKE"), (362, "ICE-BEAM"), (101, "THUNDERBOLT")],
        [(171, "SURF"), MB, EP2, (297, "ROCK-SLIDE")],
        [(352, "STRENGTH"), (130, "FLAMETHROWER"), (272, "SURF"), (6, "FLAMETHROWER")],
        [(26, "THUNDERBOLT"), (295, "HYPER-VOICE"), (76, "ROCK-SLIDE"), EP1]]),
    _c("Psychic Card", "EXTRA", (229, "CRUNCH"), [
        [(308, "HIGH-JUMP-KICK"), (358, "SHADOW-BALL"), MB, (124, "ICE-BEAM")],
        [(103, "GIGA-DRAIN"), (338, "FLAMETHROWER"), (203, "THUNDERBOLT"), EP1],
        [(80, "SURF"), (326, "PSYCHIC"), (344, "EARTHQUAKE"), (178, "DRILL-PECK")],
        [(376, "PSYCHIC"), EP2, (337, "ROCK-SLIDE"), (199, "BRICK-BREAK")]]),
    _c("Bonsly Card", "SPECIAL", (438, "ROCK-SLIDE"), [
        [EP1, (325, "PSYBEAM"), (165, "SILVER-WIND"), MB],
        [(63, "FIRE-PUNCH"), (276, "AERIAL-ACE"), (281, "PSYCHIC"), (74, "COUNTER")],
        [(56, "KARATE-CHOP"), (292, "SILVER-WIND"), EP2, (66, "KARATE-CHOP")],
        [(283, "SHADOW-BALL"), (296, "VITAL-THROW"), (304, "ROCK-SLIDE"), (246, "ROCK-SLIDE")]]),
]
LINES = ([[r * 4 + c for c in range(4)] for r in range(4)] + [[r * 4 + c for r in range(4)] for c in range(4)]
         + [[0, 5, 10, 15], [3, 6, 9, 12]])


def _cleared_card(story, i):
    return bool(story.story_flags.get(f"bingo_card_{i + 1}"))


def is_open(story, i):
    tier = CARDS[i]["tier"]
    if tier == "SPECIAL":
        return bool(story.story_flags.get("xd_bonsly_home"))
    before = ORDER[:ORDER.index(tier)]
    return all(_cleared_card(story, j) for j, c in enumerate(CARDS) if c["tier"] in before)


def run(story):
    return story.story_flags.get(KEY)


def new_run(story, i):
    s, mv = CARDS[i]["start"]
    story.story_flags[KEY] = {"card": i, "done": [], "mons": [[s, mv, 2]], "balls": 2, "lines": 0}
    return story.story_flags[KEY]


def can_pick(r, p):
    """A panel you may challenge now: not cleared, and (after the first) next to a cleared one."""
    if p in r["done"]:
        return False
    if not r["done"]:
        return True
    row, col = divmod(p, 4)
    return any(q in r["done"] for q in ((p - 4) if row else -1, (p + 4) if row < 3 else -1,
                                        (p - 1) if col else -1, (p + 1) if col < 3 else -1) if q >= 0)


def _name(game, pid):
    from src.pokemon import forms
    try:
        return game.loader.fetch_specific(int(pid))["name"].upper()
    except Exception:
        return forms.item_label(str(pid)).upper()


def _label(game, panel):
    if panel == MB:
        return "?"
    if panel in (EP1, EP2):
        return "?"
    return _name(game, panel[0])


def _new_lines(r):
    return sum(all(p in r["done"] for p in ln) for ln in LINES)


def _clear(game, r, p, who):
    """Panel p cleared by your Pokemon number `who`: lines finished give it 1 EP each. Returns lines to say."""
    before = r["lines"]
    r["done"].append(p)
    r["lines"] = _new_lines(r)
    out = []
    if r["lines"] > before:
        n = r["lines"] - before
        r["mons"][who][2] += n
        out.append(f"BINGO! {n} line{'s' if n > 1 else ''} done - {_name(game, r['mons'][who][0])} got {n} EP!")
    return out


def has_ep(r):
    return any(m[2] > 0 for m in r["mons"])


def finished(r):
    return len(r["done"]) >= 16 or not has_ep(r)


def payout(game, r):
    """The card is over: the pay, and the first clear's item."""
    story = game.story_manager
    card = CARDS[r["card"]]
    rate, item, n = TIERS[card["tier"]]
    pay = rate * r["lines"]
    out = [f"{card['name']}: {r['lines']} of 10 lines."]
    if len(r["done"]) >= 16:
        pay += rate * (sum(m[2] for m in r["mons"]) + 2 * r["balls"])
        out.append("Every panel cleared! A bonus for the EP and Master Balls left.")
        if not _cleared_card(story, r["card"]):
            story.story_flags[f"bingo_card_{r['card'] + 1}"] = story.story_flags["bingo_any"] = True   # (the Journal's page: J14 12-15)
            story.add_item(item, n)
            from src.pokemon import forms
            out.append(f"{getattr(game, 'player_name', 'You')} received {n} {forms.item_label(item).upper()}{'S' if n > 1 else ''}!")
    from src.world import orre_coupons
    orre_coupons.add(story, pay)
    out.append(f"You earned {pay:,} Poke Coupons.")
    story.story_flags.pop(KEY, None)
    return out


# ------------------------------------------------------------------ the desk
def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    r = run(story)

    def pick(title, rows, done):
        game.change_state(PickListState(game, state, title, rows, done))

    def board_lines(r):
        card = CARDS[r["card"]]
        grid = []
        for row in range(4):
            cells = []
            for col in range(4):
                p = row * 4 + col
                cells.append("[ X ]" if p in r["done"] else f"[{_label(game, card['panels'][p])[:5]:^5}]")
            grid.append(" ".join(cells))
        mons = ", ".join(f"{_name(game, m[0])} {m[2]} EP" for m in r["mons"])
        return [f"{card['name']} - {r['lines']} lines, {r['balls']} Master Ball{'s' if r['balls'] != 1 else ''}."] + grid + [mons]

    def stop():
        _say_then(state, payout(game, r), lambda: None)

    def menu(r):
        if finished(r):
            stop()
            return
        card = CARDS[r["card"]]
        rows = [(f"PANEL {p + 1}: {_label(game, card['panels'][p])}", p) for p in range(16) if can_pick(r, p)]
        rows.append(("STOP HERE (paid for your lines)", "stop"))

        def chose(p):
            if p is None:
                show(["Come back to carry on - your card waits."])
                return
            if p == "stop":
                stop()
                return
            send(r, p)
        _say_then(state, board_lines(r), lambda: pick("WHICH PANEL?", rows, chose))

    def send(r, p):
        rows = [(f"{_name(game, m[0])} ({m[1].replace('-', ' ')}, {m[2]} EP)", i) for i, m in enumerate(r["mons"]) if m[2] > 0]

        def who_chose(i):
            if i is None:
                menu(r)
                return
            panel = CARDS[r["card"]]["panels"][p]
            r["mons"][i][2] -= 1
            if panel in (MB, EP1, EP2):
                said = [f"{_name(game, r['mons'][i][0])} opened the ? panel..."]
                if panel == MB:
                    r["balls"] += 1
                    said.append("A Master Ball!")
                else:
                    k = 1 if panel == EP1 else 2
                    r["mons"][i][2] += k
                    said.append(f"{_name(game, r['mons'][i][0])} got {k} EP!")
                said += _clear(game, r, p, i)
                _say_then(state, said, lambda: menu(r))
                return
            if r["balls"] > 0 and len(r["mons"]) < 4:
                pick(f"{_name(game, panel[0])}: BATTLE OR BALL?", [("BATTLE IT", "battle"), (f"THROW A MASTER BALL ({r['balls']} left)", "ball")],
                     lambda how: (ball(r, p, i) if how == "ball" else battle(r, p, i)) if how else (r["mons"][i].__setitem__(2, r["mons"][i][2] + 1), menu(r)))
                return
            battle(r, p, i)
        pick("WHO GOES?", rows, who_chose)

    def ball(r, p, i):
        panel = CARDS[r["card"]]["panels"][p]
        r["balls"] -= 1
        r["mons"].append([panel[0], panel[1], 2])
        said = [f"{getattr(game, 'player_name', 'You')} threw a Master Ball!", f"{_name(game, panel[0])} joined the card with 2 EP!"]
        said += _clear(game, r, p, i)
        _say_then(state, said, lambda: menu(r))

    def battle(r, p, i):
        game.change_state(start_battle(game, r, p, i))

    if r:
        menu(r)
        return
    open_cards = [i for i in range(len(CARDS)) if is_open(story, i)]
    rows = [(f"{CARDS[i]['name']} ({CARDS[i]['tier'].title()})" + (" - cleared" if _cleared_card(story, i) else ""), i) for i in open_cards]

    def card_chose(i):
        if i is None:
            show(["Come back any time!"])
            return
        if story.money < COST:
            show([f"Clerk: A card is ${COST}. Come back when you have it!"])
            return
        story.money -= COST
        menu(new_run(story, i))
    said = list(lines or []) + [f"Clerk: Battle Bingo! ${COST} a card. Clear panels next to each other; every line of four pays."]
    _say_then(state, said, lambda: pick("WHICH CARD?", rows, card_chose))


# ------------------------------------------------------------------ a panel's battle
def _loan(game, pid, move):
    from src.pokemon.data import Pokemon
    mon = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=2.5)
    mon.level = BINGO_LEVEL
    mon.moves = [move]
    mon.current_hp = mon.get_max_hp()
    mon.battle_cd_loan = True
    return mon


def start_battle(game, r, p, i):
    """Your Pokemon number i against panel p: your team swapped for it alone until the battle ends."""
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    panel = CARDS[r["card"]]["panels"][p]
    if getattr(story, "_battle_cd", None) is None:
        story._battle_cd = {"key": "bingo", "team": story.player_team}
    mine = r["mons"][i]
    story.player_team = [_loan(game, mine[0], mine[1])]
    info = {"name": "Battle Bingo", "class": "SIM_TRAINER", "sprite": "orre_scientist.png", "team": [panel[0]],
            "levels": [BINGO_LEVEL], "team_moves": [[panel[1]]], "double": False, "rewards": {"balls": 0, "money": 0},
            "_intro_lines": [f"Panel {p + 1}: {_name(game, panel[0])}!"],
            "dialogue": {"player_won": ["Panel cleared!"], "player_lost": ["The panel holds..."]}}
    intro = _start_event_battle(game, story.current_area_key, info, None)
    b = intro.next_state
    b.frontier = "battle_cd"   # (no whiting out: a loan battle, as a Battle CD's)
    b.bingo = {"panel": p, "who": i}
    for m in b.opponent_team:   # (one move, as the card says: no top-up from its learnset)
        if m is not None:
            m.moves = [panel[1]]
    return intro


def restore(game):
    """Your own team back, as you left it (no free heal: a Battle CD's restore heals)."""
    story = game.story_manager
    saved = getattr(story, "_battle_cd", None)
    if saved is not None and saved.get("key") == "bingo":
        story.player_team = saved["team"]
        story._battle_cd = None


def after_battle(game, battle, won):
    restore(game)
    story = game.story_manager
    r = run(story)
    info = getattr(battle, "bingo", None) or {}
    if not r:
        return []
    if won:
        said = ["Panel cleared!"] + _clear(game, r, info["panel"], info["who"])
    else:
        said = ["The panel held. Its EP is spent - try it again."]
    if finished(r):
        return said + payout(game, r)
    return said + ["Talk to the Battle Bingo clerk to pick your next panel."]
