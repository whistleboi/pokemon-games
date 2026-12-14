"""Mysterious Shards for Ramanas Park's slates (Sinnoh G11, 12-14). NOT CANON: in Brilliant Diamond / Shining Pearl the
shards are dug up in the Grand Underground, which our Sinnoh doesn't have yet (G7). Until it does, after Sinnoh's Hall of
Fame a hidden-item spot already emptied in one of Sinnoh's caves may sparkle again: one shard, once a day, about half the
spots each day (1 in 10 a large one). The hub's call while Jordan slept (12-14); on the end-of-region verify list.

To take this out once the Underground exists: delete this file and its one call in dungeon.py's _hidden_item."""
import datetime
import random

CAVES = {"WAYWARD_CAVE", "MT_CORONET_BASE", "IRON_ISLAND", "SOLACEON_RUINS", "VICTORY_ROAD_SINNOH", "STARK_MOUNTAIN"}
SHARD_S, SHARD_L = "MYSTERIOUS_SHARD_S", "MYSTERIOUS_SHARD_L"
CHANCE, LARGE = 0.5, 0.1


def _day():
    return datetime.date.today().toordinal()


def pick(story, area, flag):
    """The shard on this emptied spot today, or None."""
    if area not in CAVES:
        return None
    from src.world import battleground
    if battleground.hof_entries(story) < 1 or story.story_flags.get("shard_" + flag) == _day():
        return None
    rng = random.Random(f"{flag}@{_day()}")
    if rng.random() >= CHANCE:
        return None
    return SHARD_L if rng.random() < LARGE else SHARD_S


def find(state_, story, area, flag):
    """Called on stepping onto an emptied hidden-item spot: True if a shard was found there."""
    item = pick(story, area, flag)
    if not item:
        return False
    story.story_flags["shard_" + flag] = _day()
    story.add_item(item)
    from src.pokemon import forms
    state_.walk_goal = None
    state_.say([f"Something glints on the ground... You found a {forms.item_label(item).upper()}!"])
    return True
