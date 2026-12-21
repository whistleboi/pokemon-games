"""Alola follows the Sun side or the Moon side, chosen when the region starts (story flag `alola_version`; Jordan 11-30,
kanto_handoff/questions/ALOLA.md 1): each side merges Sun / Moon with its Ultra game - Sun + Ultra Sun, Moon + Ultra
Moon - for wild tables and exclusives; the legend is Solgaleo or Lunala (Dusk Mane / Dawn Wings Necrozma later); the
Moon side's clock runs twelve hours apart, as in Moon. Built once for both, as Kalos (src/world/kalos_version.py).
"""

VERSIONS = {
    "SUN": {"key": "SUN", "title": "SUN", "legend": "Solgaleo", "legend_id": 791, "other_legend": "Lunala",
            "other_legend_id": 792, "accent": (230, 130, 40), "clock_shift": 0},
    "MOON": {"key": "MOON", "title": "MOON", "legend": "Lunala", "legend_id": 792, "other_legend": "Solgaleo",
             "other_legend_id": 791, "accent": (110, 70, 200), "clock_shift": 12},
}
NEUTRAL = {"legend": "the legendary Pokemon", "other_legend": "the other legendary Pokemon", "version": "Alola"}


def version(story):
    return (story.story_flags or {}).get("alola_version")


def info(story):
    return VERSIONS.get(version(story))


def needs_choice(story):
    return story.get_current_region() == "ALOLA" and not version(story)


def words(story):
    v = info(story)
    if not v:
        return dict(NEUTRAL)
    return {"legend": v["legend"], "other_legend": v["other_legend"], "version": v["title"].title()}


def map_name(story, name):
    """The name the Town Map writes there on your side (12-21): the Sun side has the Altar of the Sunne and walks to the Lake of the
    Moone; the Moon side has the Altar of the Moone and walks to the Lake of the Sunne (your own side's lake is through the wormhole)."""
    sun = version(story) == "SUN"
    if name == "Altar of the Sunne":
        return name if sun else "Altar of the Moone"
    if name == "Lake of the Sunne":
        return "Lake of the Moone" if sun else name
    return name
