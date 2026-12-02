"""Hisui's ride Pokemon (12-02, Jordan: "riding systems"; Pokemon Legends: Arceus). Each ride is a warden's gift (its
story flag, src/world/hms.py RIDE_FLAGS for what it opens). The Celestica Flute in the Bag picks which land ride carries
you (or none: on foot; never picked = Wyrdeer); on the water Basculegion carries you on its own. Riding is drawn by
Systems' src/world/rides.py (active(): Hisui's land ride from current() here, in the wild areas).

- Wyrdeer, Ursaluna, Sneasler: land rides - any of them goes at running speed (dungeon.skating).
- Ursaluna: its nose finds buried things - while you ride it, the map's hidden items (Hisui's: the game's own dig spots,
  dev/builders/town_maps/hisui.py) show on its panel and are dug up when you step on them; on foot they stay buried.
- Sneasler: climbs the rock walls (hms HM_ROCK_CLIMB, whichever ride you're on).
- Basculegion: the water (hms HM_SURF), drawn under you instead of the shared surfing Pokemon.
- Braviary (batch 5): the glide.
The current ride is story_flags["hi_mount"] (a name below, or "" on foot).
"""
REGION = "HISUI"
LAND = (   # (name, species id, the flag that gives it, its name to show)
    ("wyrdeer", 899, "hi_ride_wyrdeer", "Wyrdeer"),
    ("ursaluna", 901, "hi_ride_ursaluna", "Ursaluna"),
    ("sneasler", 903, "hi_ride_sneasler", "Sneasler"),
)
WATER = (902, "hi_ride_basculegion", "Basculegion")


def _here(story):
    try:
        return str(story.get_current_region()).upper() == REGION
    except Exception:
        return False


def owned(story):
    """The land rides you have: [(name, id, label)]."""
    flags = story.story_flags or {}
    return [(n, pid, label) for n, pid, flag, label in LAND if flags.get(flag)]


def current(story):
    """The land ride carrying you now (its name), or None - on foot, or not in Hisui."""
    if not _here(story):
        return None
    name = (story.story_flags or {}).get("hi_mount")
    if name is None:   # (never picked: Wyrdeer, the first ride - "" is on foot, picked)
        name = "wyrdeer"
    return name if any(n == name for n, _pid, _label in owned(story)) else None


def species(name):
    return next((pid for n, pid, _f, _l in LAND if n == name), WATER[0] if name == "basculegion" else None)


def water_id(story):
    """Basculegion's species id when it carries you on the water (Hisui, its ride given), else None."""
    return WATER[0] if _here(story) and (story.story_flags or {}).get(WATER[1]) else None


def set_mount(story, name):
    """Ride name (or "" / None: get down). Returns the line to show."""
    story.story_flags["hi_mount"] = name or ""
    if not name:
        return "You get down and go on foot."
    label = next((label for n, _pid, label in owned(story) if n == name), name.title())
    words = {"wyrdeer": "Wyrdeer bounds over - hop on!", "ursaluna": "Ursaluna lumbers over, sniffing the ground.",
             "sneasler": "Sneasler leaps down from somewhere high - hold on tight!"}
    return "You play the Celestica Flute... " + words.get(name, label + " comes to carry you!")


def digs(story):
    """Riding Ursaluna: buried things show and get dug up."""
    return current(story) == "ursaluna"
