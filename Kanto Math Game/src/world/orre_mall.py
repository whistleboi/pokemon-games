"""Orre's Shopping Mall (canon gaps G7c, 12-14: the fan game Pokemon Orre 2.1.1's own Mall - its maps 140 and 141, by bike from
Orre's towns). Its plain shelves are "SHOP" options with their own stock (the area data); this hook is for the Mall's people
the Mart has no part for:
    {"world": "orre_mall", "sell": "starters" | "fossils"}   a Pokemon for $3,000 (the fan game's sets: level, moves, nature)
    {"world": "orre_mall", "shiny": true}                     makes a party Pokemon Shiny for $3,000
    {"world": "orre_mall", "mega": true}                      the Mega Stone for a party Pokemon that has one, $50,000;
                                                             the first visit: a Mega Ring, free (Jordan 12-15: ours - nobody
                                                             in Orre had a Key Stone to use the stones with)
Moves the game doesn't know are left out of a set (its own level-up moves stay)."""
PRICE = 3000          # (the fan game's: each Pokemon, and the shiny-maker)
MEGA_PRICE = 50000

# (species, level, moves, nature) - the fan game's two sellers, as sold
SETS = {
    "starters": [(1, 10, ["SLEEP-POWDER", "LEECH-SEED", "ENERGY-BALL", "SLUDGE-BOMB"], "MODEST"),
                 (4, 10, ["FLAMETHROWER", "DRAGON-PULSE", "FOCUS-BLAST", "ANCIENT-POWER"], "MODEST"),
                 (7, 10, ["ICY-WIND", "FAKE-OUT", "TOXIC", "PROTECT"], "BOLD"),
                 (152, 10, ["GROWTH", "SOLAR-BEAM", "SYNTHESIS", "WEATHER-BALL"], "CALM"),
                 (155, 10, ["FLAMETHROWER", "OVERHEAT", "ERUPTION", "EXTRASENSORY"], "MODEST"),
                 (158, 10, ["SUPERPOWER", "WATERFALL", "ICE-PUNCH", "ROCK-SLIDE"], "ADAMANT"),
                 (252, 10, ["SUBSTITUTE", "ENDEAVOR", "LEAF-STORM", "LEECH-SEED"], "TIMID"),
                 (255, 10, ["FLARE-BLITZ", "ROCK-SLIDE", "SUBSTITUTE", "REVERSAL"], "ADAMANT"),
                 (258, 10, ["WATERFALL", "PROTECT", "ICY-WIND", "ROCK-SLIDE"], "ADAMANT")],
    "fossils": [(138, 30, ["HYDRO-PUMP", "ICE-BEAM", "ANCIENT-POWER", "SPIKES"], "MODEST"),
                (140, 30, ["SWORDS-DANCE", "ROCK-SLIDE", "WATERFALL", "STEALTH-ROCK"], "ADAMANT"),
                (142, 30, ["ROCK-SLIDE", "EARTHQUAKE", "AERIAL-ACE", "DOUBLE-EDGE"], "JOLLY"),
                (345, 30, ["RECOVER", "ENERGY-BALL", "ANCIENT-POWER", "INGRAIN"], "MODEST"),
                (347, 30, ["ROCK-BLAST", "SWORDS-DANCE", "X-SCISSOR", "KNOCK-OFF"], "ADAMANT")],
}
WHO = {"starters": "Breeder", "fossils": "Fossil Collector"}


def condition(story, arg):
    return False


def _money(story):
    return int(getattr(story, "money", 0) or 0)


def _name(game, pid):
    raw = game.loader.fetch_specific(int(pid)) or {}
    return str(raw.get("name", pid)).replace("-", " ").title()


def _known(game, moves):
    from src.pokemon import moves as movelib
    known = movelib.table(game) or {}
    return [m for m in moves if not known or m in known]


def _sell(state, kind, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import story_events
    game, story = state.game, state.game.story_manager
    who = WHO[kind]
    sets = {pid: (lv, moves, nature) for pid, lv, moves, nature in SETS[kind]}

    def chose(pid):
        game.change_state(state)
        if pid is None:
            return show([f"{who}: Come again!"])
        if _money(story) < PRICE:
            return show([f"{who}: That's ${PRICE:,}. You're a little short."])
        lv, moves, nature = sets[pid]
        before = len(story.player_team)
        story.money -= PRICE
        said = story_events.gift_pokemon(game, pid, lv)
        mon = story.player_team[-1] if len(story.player_team) > before else next(
            (p for p in reversed(story.pc_pokemon) if p and p.id == pid), None)
        if mon is not None:
            mon.moves = _known(game, moves) or mon.moves
            mon.nature = nature
        show([said, f"{who}: Raise it well!"])
    rows = [(f"{_name(game, pid)} Lv {lv} - ${PRICE:,}", pid) for pid, lv, _m, _n in SETS[kind]]
    _say_then(state, list(lines or [f"{who}: Each one's ${PRICE:,}. Which would you like?"]),
              lambda: game.change_state(PickListState(game, state, f"${_money(story):,}", rows, chose)))


def _party_pick(state, title, rows, chose, lines):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, list(lines), lambda: game.change_state(PickListState(game, state, title, rows, chose)))


def _shiny(state, lines, show):
    game, story = state.game, state.game.story_manager
    team = [p for p in story.player_team if p]
    rows = [(f"{_name(game, p.id)} Lv {p.level}" + (" (Shiny)" if getattr(p, "is_shiny", False) else ""), i)
            for i, p in enumerate(team)]

    def chose(i):
        game.change_state(state)
        if i is None:
            return show(["Stylist: Ok. Come again!"])
        p = team[i]
        if getattr(p, "is_shiny", False):
            return show(["Stylist: That one already sparkles!"])
        if _money(story) < PRICE:
            return show([f"Stylist: That's ${PRICE:,}. You'll need a little more."])
        story.money -= PRICE
        p.is_shiny = True
        show([f"Stylist: There you go! {_name(game, p.id)} is Shiny now."])
    _party_pick(state, f"${PRICE:,} - WHICH POKEMON?", rows, chose,
                list(lines or [f"Stylist: Shall I make one of your Pokemon Shiny? Just ${PRICE:,}."]))


def _stones(game, pid):
    from src.pokemon import forms
    return [f["item"] for f in forms.forms_for(game.assets, pid) if f.get("item") and f.get("form") != "primal"]


def _mega(state, lines, show):
    game, story = state.game, state.game.story_manager
    from src.pokemon import forms
    if not forms.has_key_stone(story.inventory):
        story.add_item("MEGA_RING", 1)
        return show(["Mega Dealer: You've no Key Stone? Then the finest Mega Stone in Orre is only a pretty marble!",
                     "Mega Dealer: Here, a Mega Ring, on the house. It's good for business.", "You received a MEGA RING!",
                     "Mega Dealer: With it, a Pokemon can Mega Evolve once a battle, if you have its Mega Stone. Now, shall we talk stones?"])
    team = [p for p in story.player_team if p]
    rows = [(f"{_name(game, p.id)} Lv {p.level}", i) for i, p in enumerate(team)]
    label = lambda k: k.replace("_", " ").title()

    def sell(stone):
        game.change_state(state)
        if stone is None:
            return show(["Mega Dealer: Maybe another time."])
        if story.inventory.get(stone, 0) > 0:
            return show([f"Mega Dealer: You already own the {label(stone)}."])
        if _money(story) < MEGA_PRICE:
            return show(["Mega Dealer: You don't have enough money."])
        story.money -= MEGA_PRICE
        story.inventory[stone] = 1
        show([f"You bought the {label(stone)} for ${MEGA_PRICE:,}!", "Mega Dealer: A fine choice."])

    def chose(i):
        game.change_state(state)
        if i is None:
            return show(["Mega Dealer: Maybe another time."])
        stones = _stones(game, team[i].id)
        if not stones:
            return show([f"Mega Dealer: {_name(game, team[i].id)} has no Mega Evolution, I'm afraid."])
        if len(stones) == 1:
            return _party_pick(state, f"${MEGA_PRICE:,}", [(label(stones[0]), stones[0])], sell,
                               [f"Mega Dealer: This Pokemon has a Mega Evolution. The {label(stones[0])}, ${MEGA_PRICE:,}. Deal?"])
        _party_pick(state, f"${MEGA_PRICE:,}", [(label(s), s) for s in stones], sell,
                    ["Mega Dealer: This Pokemon has more than one Mega Evolution. Which Mega Stone?"])
    _party_pick(state, "WHICH POKEMON?", rows, chose,
                list(lines or [f"Mega Dealer: Show me a Pokemon and I'll find its Mega Stone. ${MEGA_PRICE:,} each."]))


def event(state, ev, lines, show):
    if ev.get("sell"):
        return _sell(state, ev["sell"], lines, show)
    if ev.get("shiny"):
        return _shiny(state, lines, show)
    if ev.get("mega"):
        return _mega(state, lines, show)
    if lines:
        show(lines)
