"""Atticus Emporium (Paldea sign-off 7, Jordan 12-15): once Team Star and The Indigo Disk are behind you, Atticus has a stall at
the side of Porto Marinada's market. In Scarlet he auctions replica clothes at $100,000 up; here he sells two ninja suits, a man's
and a woman's, that fit every character you can be (dungeon_sprites.json "players_ninja", the Sprites lane's sheets).

Event {"world": "paldea_ninja"}. story_flags["pd_ninja"] = the suits you own; worn, it's "player_look" {character: sheet}
(dungeon.player_sheet), as Kalos's boutiques dress you; off, whatever you wore from those is back on."""
OWNED = "pd_ninja"
PRICE = 100000
SUITS = (("male", "Ninja Suit (M)"), ("female", "Ninja Suit (F)"))


def sheets(game):
    """{"male": sheet, "female": sheet}: the suits there are sheets for."""
    import os
    from src.core.sprite_paths import char_sheet
    from src.states.overworld.dungeon import sprite_map
    got = sprite_map(game).get("players_ninja") or {}
    return {k: got[k] for k, _n in SUITS if got.get(k) and os.path.exists(char_sheet(game, got[k]))}


def _char(game):
    return str(getattr(game, "player_character", "") or "red").lower()


def worn(game):
    """Which suit you have on, or None."""
    look = (game.story_manager.story_flags.get("player_look") or {}).get(_char(game))
    return next((k for k, s in sheets(game).items() if s == look), None)


def wear(game, kind):
    """Put a suit on (None: take it off)."""
    from src.world import kalos_outfits
    story, char = game.story_manager, _char(game)
    looks = story.story_flags.setdefault("player_look", {})
    if kind:
        looks[char] = sheets(game)[kind]
        return
    looks.pop(char, None)
    if kalos_outfits.hero(game):   # (a boutique's outfit under it is on again)
        kalos_outfits.wear(game, *kalos_outfits.worn(story, char))


def event(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story, flags = game.story_manager, game.story_manager.story_flags
    stock, on = sheets(game), worn(game)
    if not stock:
        return show(["Atticus: Mine needle still labors. Return anon."])
    rows = []
    for kind, name in SUITS:
        if kind not in stock:
            continue
        if kind not in (flags.get(OWNED) or []):
            rows.append(("BUY %s  $%s" % (name.upper(), format(PRICE, ",")), ("buy", kind, name)))
        elif kind != on:
            rows.append(("WEAR %s" % name.upper(), ("wear", kind, name)))
    if on:
        rows.append(("WEAR YOUR OWN CLOTHES", ("off", None, "")))

    def picked(v):
        game.change_state(state)
        if v is None:
            return None
        what, kind, name = v
        if what == "off":
            wear(game, None)
            return _say_then(state, ["(You changed back into your own clothes.)"], lambda: None)
        if what == "buy":
            if story.money < PRICE:
                return _say_then(state, ["Atticus: Thy purse is too light. Such craft demandeth $%s." % format(PRICE, ",")], lambda: None)
            story.money -= PRICE
            flags[OWNED] = list(flags.get(OWNED) or []) + [kind]
        wear(game, kind)
        return _say_then(state, (["You got the %s!" % name] if what == "buy" else []) +
                         ["(You slipped into the %s.)" % name, "Atticus: A shadow among shadows. It suiteth thee well!"], lambda: None)
    _say_then(state, list(lines or []) or ["Atticus: Welcome to Atticus Emporium. Garb of the shadows, sewn by mine own hand."],
              lambda: game.change_state(PickListState(game, state, "ATTICUS EMPORIUM", rows, picked)))
    return True
