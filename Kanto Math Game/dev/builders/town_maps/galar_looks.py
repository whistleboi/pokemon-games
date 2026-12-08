"""Galar's trainer classes and their 2D battle pictures (12-07, the region checklist's trainer battle portraits; Jordan picked
2D fan-made Gen 8 sprites over renders of Shield's models): Pokemon Showdown's credited trainer sprites, saved as
assets/sprites/trainers/sd_<name>.png by dev/builders/galar_portraits.py. galar.py's _class_portraits gives every trainer of
a class its class's picture.

CLASSES: class -> (man's sprite, woman's sprite), Showdown's names; one serves both where there's one. Classes Showdown has no
Gen 8 sprite for keep the closest older-game 2D one: Gym Trainers (the Gyms' own picks by type, left as they are), Macro
Cosmos staff (office workers), the Isle of Armor's dojo students (Black Belt / Battle Girl). NAMED: people with their own."""

CLASSES = {
    "TEAM_YELL": ("yellgrunt", "yellgruntf"),
    "LEAGUE_STAFF": ("leaguestaff", "leaguestafff"),
    "POKE_KID": ("pokekid-gen8", "pokekidf-gen8"),
    "YOUNGSTER": ("youngster-gen8", "youngster-gen8"),
    "LASS": ("lass-gen8", "lass-gen8"),
    "SCHOOLBOY": ("schoolkid-gen8", "schoolkidf-gen8"),
    "SCHOOLGIRL": ("schoolkid-gen8", "schoolkidf-gen8"),
    "OFFICE_WORKER": ("officeworker", "officeworkerf"),
    "MACRO_COSMOSS": ("officeworker", "officeworkerf"),
    "COOK": ("chef", "chef"),
    "DOCTOR": ("doctor-gen8", "doctorf-gen8"),
    "POLICE_OFFICER": ("policeman-gen8", "policeman-gen8"),
    "WORKER": ("worker-gen8", "workerf-gen8"),
    "HIKER": ("hiker-gen8", "hiker-gen8"),
    "BREEDER": ("pokemonbreeder-gen8", "pokemonbreederf-gen8"),
    "POKEMON_BREEDER": ("pokemonbreeder-gen8", "pokemonbreederf-gen8"),
    "ARTIST": ("artist-gen8", "artist-gen8"),
    "BACKPACKER": ("backpacker-gen8", "backpackerf"),
    "GENTLEMAN": ("gentleman-gen8", "gentleman-gen8"),
    "MADAME": ("madame-gen8", "madame-gen8"),
    "FISHER": ("fisher-gen8", "fisher-gen8"),
    "FISHERMAN": ("fisher-gen8", "fisher-gen8"),
    "BLACK_BELT": ("blackbelt-gen8", "blackbelt-gen8"),
    "BEAUTY": ("beauty-gen8", "beauty-gen8"),
    "MODEL": ("model-gen8", "model-gen8"),
    "SWIMMER": ("swimmer-gen8", "swimmerf-gen8"),
    "MUSICIAN": ("musician-gen8", "musician-gen8"),
    "DANCER": ("dancer-gen8", "dancer-gen8"),
    "POSTMAN": ("postman", "postman"),
    "CABBIE": ("cabbie", "cabbie"),
    "RAIL_STAFF": ("railstaff", "railstaff"),
    "REPORTER": ("reporter-gen8", "reporter-gen8"),
    "INTERVIEWERS": ("reporter-gen8", "reporter-gen8"),
    "DOJO_STUDENT": ("blackbelt-gen8", "battlegirl-gen6"),
}
NAMED = {"Avery": "avery", "Klara": "klara", "Allister": "allister", "Melony": "melony"}   # (Allister and Melony wore
#  Bea's and Gordie's pictures before: theirs were never there)
# The borrowed pictures that were women (the stand-ins' own), to keep each trainer's sex when they move to their class's.
WOMEN = {"acetrainer_f.png", "battle_girl.png", "lass.png", "swimmer_f.png", "exdy_swimmer_f.png", "pt_skier_f.png", "beauty.png",
         "school_kid_f.png", "pokefan_f.png", "exdy_fairytalegirl.png", "hex_maniac.png", "exdy_pokemonbreeder_f.png",
         "b2_dancer.png", "exdy_backpacker.png"}


def sprites():
    return sorted({s for pair in CLASSES.values() for s in pair} | set(NAMED.values()))


def picture(name):
    return "sd_%s.png" % name
