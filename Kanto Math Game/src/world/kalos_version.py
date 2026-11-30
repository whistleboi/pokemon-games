"""Kalos follows Pokemon X or Pokemon Y, chosen when the region starts (story flag `kalos_version`; Jordan 11-29: "Kalos
should be X and Y like Hoenn is Ruby or Sapphire"). Built once for both, as Hoenn and Unova (src/world/unova_version.py).

What the two files differ in (kanto_handoff/kalos_check/XY_DIFFS.md, read from Jordan's X and Y files 11-29): only the
wild tables of 26 places - merged into one table, so the version never changes the wild Pokemon - and the story's
legend (Xerneas / Yveltal: the lines that name it are in Dendemille, Anistar and Team Flare's HQ, batches 8-10).
Conditions: "world:kalos_story:version_x" / "world:kalos_story:version_y" (src/world/kalos_story.py).
"""

VERSIONS = {
    "X": {"key": "X", "title": "POKEMON X", "legend": "Xerneas", "legend_id": 716, "other_legend": "Yveltal",
          "other_legend_id": 717, "accent": (60, 120, 230)},
    "Y": {"key": "Y", "title": "POKEMON Y", "legend": "Yveltal", "legend_id": 717, "other_legend": "Xerneas",
          "other_legend_id": 716, "accent": (220, 50, 60)},
}
NEUTRAL = {"legend": "the legendary Pokemon", "other_legend": "the other legendary Pokemon", "version": "Kalos"}


def version(story):
    return (story.story_flags or {}).get("kalos_version")


def info(story):
    return VERSIONS.get(version(story))


def needs_choice(story):
    return story.get_current_region() == "KALOS" and not version(story)


def words(story):
    v = info(story)
    if not v:
        return dict(NEUTRAL)
    return {"legend": v["legend"], "other_legend": v["other_legend"], "version": v["title"].title()}
