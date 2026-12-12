"""Paldea's trainers and their 2D battle pictures (the final pass's F7, 12-12; Jordan's pick: Pokemon Showdown's Gen 9 trainer
sprites, as Galar's Gen 8 ones): Showdown's credited sprites, saved as assets/graphics/sprites/trainers/sd_<name>.png by
dev/builders/paldea_portraits.py (CREDITS.md). paldea.py's last pass gives every trainer of a class its class's picture; the
story's battles (src/world/story_events.py) name theirs. The named people's pictures (nemona.png, iono.png ...) were Showdown's
Gen 9 ones already, under their own names: KEPT, Showdown's name for each.

Scarlet stands one model per class, so one picture serves (its Hikers, Dragon Tamers, Musicians, Artists and Chefs are women).
Classes Showdown has no Gen 9 sprite for (Students, Kitakami's festival children and villagers, Blueberry's League Club, the
Gyms' own trainers) keep their stand-ins: dev/paldea/SKIPPED_TO_VERIFY.md, F7."""

CLASSES = {   # trainer class -> Showdown's sprite
    "ARTIST": "artist-gen9", "BACKPACKER": "backpacker-gen9", "BLACK BELT": "blackbelt-gen9", "BUSINESSMAN": "officeworker-gen9",
    "OFFICE_LADY": "officeworkerf-gen9", "CHEF": "cook-gen9", "COURIER": "courier", "DRIVER": "cabbie-gen9",
    "DELINQUENT": "delinquentf2-gen9", "DRAGON TAMER": "dragontamer-gen9", "HIKER": "hiker-gen9", "JANITOR": "janitor-gen9",
    "MODEL": "beauty-gen9", "GLITTERATI": "beauty-gen9",   # (O'Nare is Scarlet's Model's model)
    "MUSICIAN": "musician-gen9", "OGRE CLAN": "ogreclan", "POKEMANIAC": "pokemaniac-gen9", "RUFFIAN": "ruffian",
    "SCIENTIST": "scientist-gen9", "WAITER": "waiter-gen9", "WAITRESS": "waitress-gen9", "WORKER": "worker-gen9",
    "YOUNGSTER": "youngster-gen9",
}
# The story's own, beside the classes: the AI Professors, Team Star's grunts (Scarlet's look), Kieran with his hair tied
# back (the Indigo Disk), Hideko and Yukito in one picture; and Violet's looks, which the game swaps in for a Violet save
# (src/world/paldea_version.py VIOLET_LOOKS).
STORY = ("sada-ai", "turo-ai", "stargrunt-s", "stargruntf-s", "kieran-champion", "yukito-hideko",
         "arven-v", "nemona-v", "stargrunt-v", "stargruntf-v")
# The pictures already here under their own names -> Showdown's name (byte-for-byte the same picture, checked 12-12)
KEPT = {n: n for n in ("penny geeta rika poppy hassel larry brassius grusha iono katy kofu ryme tulip giacomo mela atticus ortega "
                       "eri kieran carmine drayton lacey crispin amarys cyrano perrin jacq dendra miriam raifort saguaro salvatore "
                       "tyme").split()}
KEPT.update({"arven": "arven-s", "nemona": "nemona-s", "clavell": "clavell-s"})


def picture(name):
    return "sd_%s.png" % name


def sprites():
    return sorted(set(CLASSES.values()) | set(STORY))


def portraits(o):
    """Every trainer battle in a map (tag partners and second trainers too): its class's picture."""
    if isinstance(o, dict):
        if o.get("class") in CLASSES and isinstance(o.get("sprite"), str) and "team" in o:
            o["sprite"] = picture(CLASSES[o["class"]])
        for v in o.values():
            portraits(v)
    elif isinstance(o, list):
        for v in o:
            portraits(v)
