"""Field moves used from the party screen (Jordan's canon-gap cards, 12-13): Dig, Teleport and Sweet Scent, in every
region, as in the games. Tap a Pokemon that knows one (party_menu.py) and its button is in the menu beside it.

- DIG: out of a cave or building to the last Pokemon Center you used, like an Escape Rope (none used up).
- TELEPORT: from outdoors, back to the last Pokemon Center you used (not from inside a cave or building).
- SWEET SCENT: on a walked route, draws in wild Pokemon now - a horde where the area has hordes (src/world/hordes.py),
  else the route's three-Pokemon catch (the map's use_scent, as Honey does). With a Repel or no wild Pokemon: nothing.

The moves need no badge, as in every game (they were never HMs). A fainted Pokemon can't use one.
"""

FIELD = ("DIG", "TELEPORT", "SWEET-SCENT")
LABEL = {"DIG": "DIG", "TELEPORT": "TELEPORT", "SWEET-SCENT": "SWEET SCENT"}


def _key(move):
    return str(move or "").upper().replace(" ", "-").replace("_", "-")


def known(pokemon):
    """The field moves this Pokemon knows (of its four), in FIELD order."""
    if pokemon is None or getattr(pokemon, "is_egg", False):
        return []
    have = {_key(m) for m in (getattr(pokemon, "moves", None) or [])}
    return [m for m in FIELD if m in have]


def _inside(story):
    area = story.get_current_area_data() or {}
    return area.get("area_type") == "dungeon" or area.get("battle_type") in ("cave", "indoor", "mountain")


def _walk(game):
    """The walked map you're on (where Sweet Scent works), or None."""
    story = game.story_manager
    walk = getattr(game, "dungeon_state", None)
    if walk is None or getattr(walk, "area_key", None) != story.current_area_key or not hasattr(walk, "use_scent"):
        return None
    return walk


def check(game, pokemon, move):
    """(ok, line): can it use this move here? line says why not."""
    move = _key(move)
    story = game.story_manager
    if move not in known(pokemon):
        return False, "It doesn't know that move."
    if pokemon.current_hp <= 0:
        return False, f"{pokemon.display_name.upper()} has no energy left!"
    if move == "DIG":
        if not _inside(story):
            return False, "Dig only works in a cave or a building."
        return True, ""
    if move == "TELEPORT":
        if _inside(story):
            return False, "Teleport can't be used in a cave or a building."
        dest, _ = story.whiteout_destination()
        if dest == story.current_area_key:
            return False, "You're already at the last Pokemon Center you used."
        return True, ""
    walk = _walk(game)   # SWEET SCENT
    if walk is None or not walk._get_wild_pool(walk.area_data):
        return False, "Looks like there's nothing here..."
    if getattr(story, "repel_routes", 0) > 0:
        return False, "A Repel is working: no wild Pokemon came."
    if getattr(walk, "contest", None):
        return False, "Not during the contest!"
    return True, ""


def use(game, pokemon, move, back):
    """Use it (after check): back() returns to where you were if it can't go on."""
    move = _key(move)
    story = game.story_manager
    who = pokemon.display_name.upper()
    if move in ("DIG", "TELEPORT"):
        dest, _ = story.whiteout_destination()
        from src.states.overworld import AreaTransitionState
        from src.coop import travel

        def go():
            from src.vfx import area_changes   # (Dig's fade is the Escape Rope's; Teleport's Fly's)
            area_changes.note_leave(game, story.current_area_key, kind="escape" if move == "DIG" else "fly")
            line = f"{who} used DIG!" if move == "DIG" else f"{who} used TELEPORT!"
            game.change_state(AreaTransitionState(game, dest, initial_message=line))
        if not travel.held(game, travel.area_name(game, dest), go):
            go()
        return
    walk = _walk(game)
    game.change_state(walk)
    from src.world import hordes
    if hordes.rate(game, walk.area_data) > 0 and _horde(game, walk, who):
        return
    walk.use_scent("SWEET SCENT")


def _horde(game, walk, who):
    """Sweet Scent where hordes live: a horde comes, as in X / Y and ORAS. False if none could be made."""
    from src.world import hordes
    horde = hordes.make(game, walk.area_key, walk.area_data)
    if not horde:
        return False
    import pygame
    from src.states.battle_horde import HordeBattleState

    def fight():
        battle = HordeBattleState(game, horde, walk.area_key, background_image=walk._get_battle_background_for_area())
        battle.play_state_data = walk._play_data()
        pygame.event.clear()
        game.change_state(battle)
    walk.say([f"{who} used SWEET SCENT!", "A sweet scent drifted through the air...", "A horde of Pokemon appeared!"],
             then=fight)
    return True
