# [REF-0001: System Imports]
import pygame

# [REF-0002: Constants & Configuration]
DEFAULT_BASE_STATS = {
    "HP": 50,
    "ATTACK": 50,
    "DEFENSE": 50,
    "SPATK": 50,
    "SPDEF": 50,
    "SPEED": 50,
}

# [REF-0060: Base64-encoded placeholder font]
POKEMON_GSC_BASE64 = (
    "AAAAAAAAAAAAAAICAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFB"
    "QUFBQUFBQUFBQUFBQUFBQUFBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAwMCAgEBAQEC"
    "AQEBAQAAAAABAQEBAAEAAAABAAEBAQABAgABAQEBAgEBAQEBAQAAAQEAAAIBAgMCAAAAA"
    "QICAgAAAAAAAwAAAAEAAQABAQADAQIAAQEBAQEBAAIBAAEBAAIAAAAAAgEBAAEAAAEBAA"
    "ABAQEAAQEAAAAAAQECAwACAQMBAQEAAAABAAACAQIAAAIAAgIBAAEBAAEAAgEBAAEBAQA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
)

LIGHT_GRAY = (200, 200, 200)


# [REF-0061: Pygame Initialization with Optimized Audio Settings]
pygame.mixer.pre_init(44100, -16, 2, 4096)
pygame.init()
try:
    pygame.mixer.init()
except pygame.error:  # (no sound device: the game carries on, silent)
    pass

# [REF-0062: Global Constants for Game Configuration]
FPS = 25
VOLUME = 0.5
AUDIO_LEVELS = {"music": 5, "sfx": 5}  # Options: 0-10 (12-17, Jordan: 10 is full volume, 5 half - it was 0.1 to 0.2, too quiet)


def music_volume():
    return AUDIO_LEVELS["music"] / 10


def sfx_volume():
    return AUDIO_LEVELS["sfx"] / 10


def speech_volume():
    """Read-aloud's loudness, 0-100 (12-17: it was always 100, far over the music): the sound effects level."""
    return int(AUDIO_LEVELS["sfx"] * 7)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (255, 50, 50)
BLUE = (70, 100, 240)
GOLD = (255, 215, 0)
ORANGE = (255, 165, 0)
DARK_RED = (139, 0, 0)
PURPLE = (128, 0, 128)
NEON_BLUE = (0, 255, 255)
AMBER = (255, 191, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)

GB_PANEL = (224, 192, 104)
GB_PANEL_DARK = (184, 152, 64)
GB_BORDER = (0, 0, 0)
GB_TEXT = (0, 0, 0)
GB_HIGHLIGHT = (255, 255, 200)

# Events
MUSIC_ENDED_EVENT = pygame.USEREVENT + 2
LOGICAL_W, LOGICAL_H = 1280, 720  # the game's fixed canvas; SDL scales it to the window
