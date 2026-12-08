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
# The routes' trainers by first name where their old stand-in didn't show it (an engineer for Worker Yvonne, a girl for
# Poke Kid Shane): Shield's own trainers.
WOMEN_NAMES = {"Yvonne", "Georgia", "Sandra", "Jane", "Carla", "Adalyn", "Joanna", "Barbara", "Diane", "Ruth", "Chloe",
               "Debra", "Denise", "Hannah", "Kayleigh", "Mia", "Sunny", "Gabrielle", "Scarlett", "Layla"}
MEN_NAMES = {"Francis", "Keith", "Russel", "Elijah", "Mateo", "Kevin", "Shane", "Rhys", "Bradley", "Adrian", "Marvin",
             "Peter", "Graham", "Ronald", "Jacob", "Logan"}


# Each battle sprite's walking sheet on the maps (assets/dungeon_sprites.json "trainers_GALAR", written by
# dev/builders/galar_portraits.py): Jordan's Sword / Shield sheets (gl_, dev/builders/galar_people.py) where he has one, else
# the closest older-game trainer class (Jordan 12-07: "suitable stand-in overworld trainer classes from older gens"; the
# multiregional list of who still needs their own is kanto_handoff/PEOPLE_SHEETS_NEEDED.md).
WALK = {
    "yellgrunt": "gl_yell_m", "yellgruntf": "gl_yell_f", "leaguestaff": "gl_league_staff", "leaguestafff": "kx_worker_1",
    "pokekid-gen8": "kx_preschooler_m", "pokekidf-gen8": "kx_preschooler_f", "youngster-gen8": "kx_youngster",
    "lass-gen8": "kx_lass", "schoolkid-gen8": "kx_schoolboy", "schoolkidf-gen8": "kx_schoolgirl", "officeworker": "hg_suit",
    "officeworkerf": "pt_pcwoman1", "chef": "kx_butler", "doctor-gen8": "gl_doctor_m", "doctorf-gen8": "gl_doctor_f",
    "policeman-gen8": "pt_policeman", "worker-gen8": "pt_workman", "workerf-gen8": "kx_worker_2", "hiker-gen8": "kx_hiker",
    "pokemonbreeder-gen8": "gl_breeder_m", "pokemonbreederf-gen8": "gl_breeder_f", "artist-gen8": "kx_artist_m",
    "backpacker-gen8": "kx_backpacker", "backpackerf": "kx_backpacker", "gentleman-gen8": "gl_gentleman",
    "madame-gen8": "gl_madame", "fisher-gen8": "kx_fisher", "blackbelt-gen8": "kx_blackbelt", "battlegirl-gen6": "kx_battle_girl",
    "beauty-gen8": "kx_beauty", "model-gen8": "gl_model", "swimmer-gen8": "kx_swimmer_m", "swimmerf-gen8": "kx_swimmer_f",
    "musician-gen8": "kx_rising_star_m", "dancer-gen8": "gl_dancer_f", "postman": "gl_postman", "cabbie": "kx_man_1",
    "railstaff": "kx_worker_2", "reporter-gen8": "gl_reporter", "avery": "gl_avery", "klara": "gl_klara",
    "allister": "gl_allister", "melony": "gl_melony",
}
OLDER = {"acetrainer_m.png": "kx_ace_m", "acetrainer_f.png": "kx_ace_f"}   # (the Cup's Challengers, older-game sprites)


def pick(cls, name, old):
    """A trainer's 2D battle sprite by class (and their own, for NAMED people); None to leave it as it is."""
    name = str(name or "")
    last = name.split()[-1] if name.split() else ""
    if last in NAMED:
        return picture(NAMED[last])
    if cls == "HIKER" and name.startswith("Worker"):
        cls = "WORKER"
    if cls == "PKMN_TRAINER" and name.startswith("Police Officer"):
        cls = "POLICE_OFFICER"
    if cls not in CLASSES:
        return None
    if old in {picture(s) for s in CLASSES[cls]}:
        return old   # (already its class's: run again, nothing moves)
    first = name.split()[-1] if name.split() else ""
    woman = first in WOMEN_NAMES or (first not in MEN_NAMES and old in WOMEN)
    return picture(CLASSES[cls][1 if woman else 0])


def walk_sheets():
    """battle sprite file -> walking sheet file, every one this table names."""
    out = {picture(k): v + ".png" for k, v in WALK.items()}
    out.update({k: v + ".png" for k, v in OLDER.items()})
    return out


def sprites():
    return sorted({s for pair in CLASSES.values() for s in pair} | set(NAMED.values()))


def picture(name):
    return "sd_%s.png" % name
