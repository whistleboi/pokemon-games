"""Alola's own story conditions (11-30; the region hook "world:alola_story:<arg>", as kalos_story's):
    version_sun / version_moon   the side picked at the start (src/world/alola_version.py holds it: one place) -
                                 Totem Gumshoos / Raticate, the Ultra Recon Squad's Dulse / Soliera...
"""
from src.world import alola_version as _av


def condition(story, arg):
    if arg == "version_sun":
        return _av.version(story) == "SUN"
    if arg == "version_moon":
        return _av.version(story) == "MOON"
    return False
