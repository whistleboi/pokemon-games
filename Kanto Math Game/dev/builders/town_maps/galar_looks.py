"""Galar's trainer classes and their 2D battle pictures (12-07, the region checklist's trainer battle portraits; Jordan picked
2D fan-made Gen 8 sprites over renders of Shield's models): Pokemon Showdown's credited trainer sprites, saved as
assets/graphics/sprites/trainers/sd_<name>.png by dev/builders/galar_portraits.py. galar.py's _class_portraits gives every trainer of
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
    "DANCER": ("b2_dancer.png", "dancer-gen8"),   # (12-08: no Gen 8 man Dancer: Black 2's)
    "POSTMAN": ("postman", "postman"),
    "CABBIE": ("cabbie", "cabbie"),
    "RAIL_STAFF": ("railstaff", "railstaff"),
    "REPORTER": ("reporter-gen8", "reporter-gen8"),
    "INTERVIEWERS": ("reporter-gen8", "reporter-gen8"),
    "DOJO_STUDENT": ("blackbelt-gen8", "b2_battle_girl.png"),   # (12-08: Black 2's, not X / Y's)
    "DARING_COUPLE": ("g5_daring_couple.png", "g5_daring_couple.png"),   # (12-13 SP2: dev/builders/sp2_portraits.py)
}
NAMED = {"Avery": "avery", "Klara": "klara", "Allister": "allister", "Melony": "melony", "Rose": "rose.png",
         "Oleana": "oleana.png"}   # (Allister and Melony wore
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
             "Peter", "Graham", "Ronald", "Jacob", "Logan", "Mathis"}


# Each battle sprite's walking sheet on the maps (assets/data/dungeon_sprites.json "trainers_GALAR", written by
# dev/builders/galar_portraits.py): Jordan's Sword / Shield sheets (gl_, dev/builders/galar_people.py) where he has one, else
# Black 2's own class (Jordan 12-08: Gen 5 for every basic class Galar has no art for; before, the closest older-game
# trainer class, Jordan 12-07: "suitable stand-in overworld trainer classes from older gens"; the
# multiregional list of who still needs their own is kanto_handoff/PEOPLE_SHEETS_NEEDED.md).
WALK = {
    "yellgrunt": "gl_yell_m", "yellgruntf": "gl_yell_f", "leaguestaff": "gl_league_staff", "leaguestafff": "pt_bfsw1",
    "pokekid-gen8": "b2_c153", "pokekidf-gen8": "b2_c154", "youngster-gen8": "b2_c11",
    "lass-gen8": "b2_c15", "schoolkid-gen8": "b2_c12", "schoolkidf-gen8": "b2_c16", "officeworker": "b2_c52",
    "officeworkerf": "b2_c53", "chef": "b2_c66", "doctor-gen8": "gl_doctor_m", "doctorf-gen8": "gl_doctor_f",
    "policeman-gen8": "b2_c72", "worker-gen8": "b2_c67", "workerf-gen8": "b2_c67", "hiker-gen8": "b2_c64",
    "pokemonbreeder-gen8": "gl_breeder_m", "pokemonbreederf-gen8": "gl_breeder_f", "artist-gen8": "b2_c28",
    "backpacker-gen8": "b2_c48", "backpackerf": "b2_c49", "gentleman-gen8": "gl_gentleman",
    "madame-gen8": "gl_madame", "fisher-gen8": "b2_c63", "blackbelt-gen8": "b2_c46", "battlegirl-gen6": "b2_c47",
    "beauty-gen8": "b2_c17", "model-gen8": "gl_model", "swimmer-gen8": "b2_c38", "swimmerf-gen8": "b2_c39",
    "musician-gen8": "b2_c132", "dancer-gen8": "gl_dancer_f", "postman": "gl_postman", "cabbie": "b2_c19",
    "railstaff": "b2_c71", "reporter-gen8": "gl_reporter", "avery": "gl_avery", "klara": "gl_klara",
    "allister": "gl_allister", "melony": "gl_melony",
}
OLDER = {"acetrainer_m.png": "b2_c30", "acetrainer_f.png": "b2_c31",
         # (12-08: Black 2's own class pictures, galar.py _b2_pass / galar_area_data, walk in Black 2's own sheets)
         "b2_ace_trainer_m.png": "b2_c30", "b2_ace_trainer_f.png": "b2_c31", "b2_veteran_m.png": "b2_c32",
         "b2_dancer.png": "b2_c55", "b2_psychic_m.png": "b2_c183", "b2_psychic_f.png": "b2_c184",
         "b2_parasol_lady.png": "b2_c84", "g5_daring_couple.png": "b2_c13", "b2_battle_girl.png": "b2_c47", "b2_roughneck.png": "b2_c372"}   # (the Cup's Challengers, older-game sprites)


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
    return name if name.endswith(".png") else "sd_%s.png" % name
