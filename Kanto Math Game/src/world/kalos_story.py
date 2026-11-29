"""Kalos's own story conditions and events (11-29, the pilot), through main's region hook: "world:kalos_story:<arg>".

- "female_player" / "male_player": X / Y's rival is Serena for a boy and Calem for a girl (our characters, by look:
  unova_story.female)."""
from src.world.unova_story import female


def condition(story, arg):
    if arg == "female_player":
        return female(story)
    if arg == "male_player":
        return not female(story)
    return False


def event(state, ev, lines, show):
    return False
