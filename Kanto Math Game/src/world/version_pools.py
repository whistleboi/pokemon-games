"""Wild Pokemon by version side (main card clean-main-alola-version-wild, 11-30; Jordan: per side, questions/ALOLA.md 1).

An area may carry "version_pools": {side: {pool name: that side's pool name}} - e.g. Alola's
    "version_pools": {"SUN": {"ALOLA_ROUTE_1_PERCENTAGES": "ALOLA_ROUTE_1_SUN_PERCENTAGES", ...},
                      "MOON": {"ALOLA_ROUTE_1_PERCENTAGES": "ALOLA_ROUTE_1_MOON_PERCENTAGES", ...}}
Wherever the area's pools are looked up (day / night / all day, a floor's own, the surf's...), the name is swapped for
the save's side's, so each side meets its own game's Pokemon; with no side picked yet (or none listed) the shared pool
stands. The side: the region's own version flag - Alola's alola_version (SUN / MOON: Sun + Ultra Sun, Moon + Ultra
Moon), Kalos's kalos_version (X / Y), Galar's galar_version (SWORD / SHIELD; dev/builders/galar_version_pools.py). Alola's tables: dev/builders/alola_wild.py.
"""


def side(story):
    """The save's side for its current region (None: none picked, or a region without sides)."""
    region = story.get_current_region() if hasattr(story, "get_current_region") else None
    if region == "ALOLA":
        from src.world import alola_version
        return alola_version.version(story)
    if region == "KALOS":
        from src.world import kalos_version
        return kalos_version.version(story)
    if region == "GALAR":
        from src.world import galar_version
        return galar_version.version(story)
    if region == "PALDEA":
        from src.world import paldea_version
        return paldea_version.version(story)
    return None


def early(story, area_data):
    """The area's "early" visit while its flag isn't set yet, else None: {"until": flag, "level": n, "pools": {pool name:
    the early pool}} - Shield's Slumbering Weald is Lv 2-3 in the fog and Lv 45-47 after the title (Jordan 12-07)."""
    e = (area_data or {}).get("early")
    if not e or story is None or (getattr(story, "story_flags", None) or {}).get(e.get("until")):
        return None
    return e


def pool_name(story, area_data, name):
    """name, or the area's pool for this side in its place (or for an early visit: early)."""
    if not name:
        return name
    _e = early(story, area_data)
    if _e and name in (_e.get("pools") or {}):
        name = _e["pools"][name]   # (12-09 Paldea: an early pool may have its own per-side pools too - Area Zero before the ending)
    up = (area_data or {}).get("upgrades")   # (12-10 the Terarium: {"flag", "pools"} - once the flag is set, the upgraded
    if up and story is not None and (getattr(story, "story_flags", None) or {}).get(up.get("flag")):   # pool (Blueberry's
        name = (up.get("pools") or {}).get(name, name)                                                 # Club Room upgrades)
    vp = (area_data or {}).get("version_pools")
    if not vp:
        return name
    return (vp.get(side(story) or "") or {}).get(name, name)
