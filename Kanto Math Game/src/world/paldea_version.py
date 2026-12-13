"""Paldea follows Pokemon Scarlet or Pokemon Violet, chosen when the region starts (story flag `paldea_version`; Jordan
12-06, kanto_handoff/questions/PALDEA.md 7: "do the story selection at the start like other regions, but that would be
for characters and stories. each version should be able to get a full dex on a single playthrough").

The side decides the story's people and names - the dragon (Koraidon / Miraidon), the Academy (Naranja / Uva), the
professor (Sada / Turo), the Paradox Pokemon (ancient / future) - and, through src/world/version_pools.py, the wild
tables. Either side can still complete the Paldea dex in one playthrough (the other side's exclusives are placed in
reach: ROADMAP_PALDEA, Agreed 7). Built once for both, as Kalos and Alola (src/world/kalos_version.py).
Scarlet is the game file we have; Violet's differences come from the walkthroughs in sources\\paldea.
"""

VERSIONS = {
    "SCARLET": {"key": "SCARLET", "title": "POKEMON SCARLET", "legend": "Koraidon", "legend_id": 1007,
                "other_legend": "Miraidon", "other_legend_id": 1008, "academy": "Naranja Academy",
                "professor": "Professor Sada", "paradox": "ancient", "accent": (210, 50, 40)},
    "VIOLET": {"key": "VIOLET", "title": "POKEMON VIOLET", "legend": "Miraidon", "legend_id": 1008,
               "other_legend": "Koraidon", "other_legend_id": 1007, "academy": "Uva Academy",
               "professor": "Professor Turo", "paradox": "future", "accent": (120, 60, 190)},
}
NEUTRAL = {"legend": "the legendary Pokemon", "other_legend": "the other legendary Pokemon", "version": "Paldea",
           "academy": "the Academy", "professor": "the Professor", "paradox": "Paradox"}


# Violet's looks (F7, 12-12): the people who dress by version, their Scarlet battle picture -> Violet's (Showdown's sprites)
VIOLET_LOOKS = {"arven.png": "sd_arven-v.png", "nemona.png": "sd_nemona-v.png", "sd_stargrunt-s.png": "sd_stargrunt-v.png",
                "sd_stargruntf-s.png": "sd_stargruntf-v.png",
                # (the Academy's students: only Naranja's orange uniform is drawn, and its artist asks for no recolours, 12-12)
                "sd_florian-s.png": "exdy_schoolboy.png", "sd_juliana-s.png": "exdy_schoolgirl.png"}


def portrait(story, name):
    """A trainer's battle picture for this save: Violet's look for those who have one, else as named."""
    return VIOLET_LOOKS.get(name, name) if name in VIOLET_LOOKS and version(story) == "VIOLET" else name


def version(story):
    return (story.story_flags or {}).get("paldea_version")


def info(story):
    return VERSIONS.get(version(story))


def needs_choice(story):
    return story.get_current_region() == "PALDEA" and not version(story)


def words(story):
    """Names for story text: {legend}, {other_legend}, {version}, {academy}, {professor}, {paradox}."""
    v = info(story)
    if not v:
        return dict(NEUTRAL)
    return {"legend": v["legend"], "other_legend": v["other_legend"], "version": v["title"].title(),
            "academy": v["academy"], "professor": v["professor"], "paradox": v["paradox"]}
