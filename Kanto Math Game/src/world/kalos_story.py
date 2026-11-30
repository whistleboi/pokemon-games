"""Kalos's own story conditions and events (11-29, the pilot), through main's region hook: "world:kalos_story:<arg>".

- "female_player" / "male_player": X / Y's rival is Serena for a boy and Calem for a girl (our characters, by look:
  unova_story.female).
- "version_x" / "version_y": the version picked at the start (src/world/kalos_version.py)."""
from src.world.unova_story import female


def condition(story, arg):
    if arg == "female_player":
        return female(story)
    if arg == "male_player":
        return not female(story)
    if arg in ("version_x", "version_y"):   # (the version picked at the start: src/world/kalos_version.py)
        return (story.story_flags or {}).get("kalos_version") == arg[-1].upper()
    return False


def event(state, ev, lines, show):
    return False
