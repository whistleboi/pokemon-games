"""Galar follows Pokemon Sword or Pokemon Shield, chosen when the region starts (story flag `galar_version`; Jordan 12-06:
"a Sword/Shield choice at the start of a new Galar game, like the other regions" - replacing the 12-03 plan of a Shield
base with Sword extras). Built once for both, as Kalos (src/world/kalos_version.py).

What the pick changes (Bulbapedia, Sword and Shield's version differences; the Sword tables from Shield's own file:
kanto_handoff/galar_rom_tools/swcontent.py, encount_k / encount_symbol_k):
- Stow-on-Side's Gym: Bea (Fighting, Sword) or Allister (Ghost, Shield); Circhester's: Gordie (Rock, Sword) or Melony
  (Ice, Shield) - each with their own Gym, Gym Trainers, team, badge and TM.
- The wild Pokemon: each side's exclusives (pools ending _SWORD_ / _SHIELD_, swapped by "version_pools":
  src/world/version_pools.py; the Wild Area's zones by "wild_parts_sword").
- The legends: the Slumbering Weald's fog and the hero you catch - Zacian (Sword) or Zamazenta (Shield); after the
  Champion, Sordward (Sword) or Shielbert (Shield) is the brother you fight.
Conditions: "world:galar_story:version_sword" / "world:galar_story:version_shield".
Saves from before the pick (Shield only, batches 1-8) count as Shield: version() says SHIELD when no flag is set, and
needs_choice() writes it for a save that already has Galar progress.
"""

VERSIONS = {
    "SWORD": {"key": "SWORD", "title": "POKEMON SWORD", "legend": "Zacian", "legend_id": 888, "other_legend": "Zamazenta",
              "other_legend_id": 889, "crowned_id": 8001, "brother": "Sordward", "accent": (40, 110, 220)},
    "SHIELD": {"key": "SHIELD", "title": "POKEMON SHIELD", "legend": "Zamazenta", "legend_id": 889, "other_legend": "Zacian",
               "other_legend_id": 888, "crowned_id": 8002, "brother": "Shielbert", "accent": (210, 40, 80)},
}
DEFAULT = "SHIELD"


def version(story):
    return (story.story_flags or {}).get("galar_version") or DEFAULT


def info(story):
    return VERSIONS[version(story)]


def _started(flags):
    return any(str(k).startswith("gl_") and v for k, v in flags.items())


def needs_choice(story):
    if story.get_current_region() != "GALAR":
        return False
    flags = story.story_flags if story.story_flags is not None else {}
    if flags.get("galar_version"):
        return False
    if _started(flags):   # (an old Shield save: it stays Shield)
        flags["galar_version"] = DEFAULT
        return False
    return True


def words(story):
    v = info(story)
    return {"legend": v["legend"], "other_legend": v["other_legend"], "version": v["title"].title(),
            "brother": v["brother"]}
