"""Plays the cooking mini-games (src/ui/cook_games.py) in the checks, by their real keys: cook_play(state) well, cook_play(state,
False) doing nothing. The clock is ours, 25 ms a step. Returns the game played."""


def cook_play(state, well=True, step=25, each=None):
    import pygame
    from src.ui.cook_games import FanGame, HeartGame, StirGame
    game, held, guard = state.game_on, None, 0
    key = lambda kind, k: state.handle_events([pygame.event.Event(kind, key=k, unicode="", mod=0)])
    while state.game_on is game and guard < 4000:
        guard += 1
        if well and isinstance(game, StirGame):
            k = pygame.K_RIGHT if game.way > 0 else pygame.K_LEFT
            want = game.spoon.spin * game.way < sum(game.band) / 2
            if want and held != k:
                key(pygame.KEYDOWN, k); held = k
            elif not want and held:
                key(pygame.KEYUP, held); held = None
        elif well and isinstance(game, FanGame):
            if game.heat < 0.6:
                key(pygame.KEYDOWN, pygame.K_SPACE)
        elif well and isinstance(game, HeartGame):
            if abs(game.t % game.LOOP - game.LOOP * game.HIT) <= step:
                key(pygame.KEYDOWN, pygame.K_RETURN)
        elif well and game.off() <= 6:      # (the Berry Blender)
            key(pygame.KEYDOWN, pygame.K_SPACE)
        if each:
            each(game, guard)
        if state.game_on is game:
            state.tick_game(step)
    if held:
        key(pygame.KEYUP, held)
    return game
