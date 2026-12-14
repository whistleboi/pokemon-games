"""The Underground's counters (Sinnoh, 12-13 G1; the Underground itself is G7). The Hallowed Tower on Route 209 wakes
Spiritomb once the Odd Keystone is set in it and you've talked with 32 people in the Underground (Platinum's rule:
story_flags["underground_talks"], counted by G7's Underground).

Conditions ("world:underground:<arg>"): "talks:<n>" (at least n Underground talks)."""

TALKS = "underground_talks"


def talks(story):
    return int(story.story_flags.get(TALKS) or 0)


def talked(story, n=1):
    """One more Underground talk (G7 calls this)."""
    story.story_flags[TALKS] = talks(story) + n


def condition(story, arg):
    if arg.startswith("talks:"):
        return talks(story) >= int(arg.split(":", 1)[1])
    return False
