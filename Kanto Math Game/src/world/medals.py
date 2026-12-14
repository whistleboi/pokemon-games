"""The Medal Rally, a starter set (11-20, Jordan: "Starter set"): Black 2 / White 2's Medal Box and Mr. Medal.

Mr. Medal gives you the MEDAL_BOX in Floccesy Town (after Alder's training). As you play, you earn medals for things the
game already keeps count of; Mr. Medal in a Pokemon Center hands over the ones you've earned (as in B2W2, where he hands
them out). The Medal Box (the Bag) shows what you have. More medals can be added to MEDALS later: each is (key, name,
how it's earned, test(story)). Received medals are story flags "medal_<key>"."""


def _caught(story):
    return sum(int(v) for v in (story.catch_counts or {}).values() if isinstance(v, (int, float)))


def _trainers(story):
    return sum(len(v) for v in (story.defeated_trainers or {}).values())


def _flags(story, prefix):
    return sum(1 for k, v in (story.story_flags or {}).items() if v and str(k).startswith(prefix))


def _badges(story):
    return len((story.badges or {}).get("UNOVA", []) or [])


def _right(story):
    return int((story.math_stats or {}).get("right", 0))


MEDALS = [
    ("first_catch", "First Catch", "Catch a wild Pokemon.", lambda s: _caught(s) >= 1),
    ("catch_10", "Capture Starter", "Catch 10 Pokemon.", lambda s: _caught(s) >= 10),
    ("catch_50", "Capture Fan", "Catch 50 Pokemon.", lambda s: _caught(s) >= 50),
    ("catch_100", "Capture Expert", "Catch 100 Pokemon.", lambda s: _caught(s) >= 100),
    ("trainer_10", "Battle Starter", "Beat 10 Trainers.", lambda s: _trainers(s) >= 10),
    ("trainer_50", "Battle Fan", "Beat 50 Trainers.", lambda s: _trainers(s) >= 50),
    ("trainer_100", "Battle Expert", "Beat 100 Trainers.", lambda s: _trainers(s) >= 100),
    ("hidden_1", "Dowsing Beginner", "Find a hidden item.", lambda s: _flags(s, "hidden_") >= 1),
    ("hidden_10", "Dowsing Specialist", "Find 10 hidden items.", lambda s: _flags(s, "hidden_") >= 10),
    ("visit_10", "Wanderer", "Visit 10 places.", lambda s: _flags(s, "visited_") >= 10),
    ("visit_30", "Globetrotter", "Visit 30 places.", lambda s: _flags(s, "visited_") >= 30),
    ("badge_1", "Basic Badge Holder", "Win a Unova Gym Badge.", lambda s: _badges(s) >= 1),
    ("badge_4", "Halfway There", "Win four Unova Gym Badges.", lambda s: _badges(s) >= 4),
    ("badge_8", "Badge Collector", "Win all eight Unova Gym Badges.", lambda s: _badges(s) >= 8),
    ("math_100", "Quick Thinker", "Answer 100 questions right.", lambda s: _right(s) >= 100),
    ("math_500", "Math Whiz", "Answer 500 questions right.", lambda s: _right(s) >= 500),
    # (batch 2, 11-20: Pokestar Studios, src/states/pokestar.py)
    ("film_1", "New Face Hero", "Shoot your first film at Pokestar Studios.", lambda s: int(s.story_flags.get("pokestar_films", 0) or 0) >= 1),
    ("film_happy", "Happy Ending", "Get a happy ending at Pokestar Studios.", lambda s: _flags(s, "pokestar_happy_") >= 1),
    ("film_10", "Silver Screen", "Shoot 10 films at Pokestar Studios.", lambda s: int(s.story_flags.get("pokestar_films", 0) or 0) >= 10),
    ("star_10", "Pokestar Legend", "Reach the top Star Level.", lambda s: int(s.story_flags.get("pokestar_points", 0) or 0) >= 95),
    # (batch 3a, 11-20: Castelia's Back Street, under the Sewers: Ricky, Jean-Paul, then Tina)
    ("castelia_boss", "Castelia Boss", "Beat all three Trainers on Castelia's Back Street.",
     lambda s: all(s.story_flags.get(f) for f in ("b2_back_ricky", "b2_back_jean_paul", "b2_back_tina"))),
]

# ---- beyond the starter set (11-25, for Unova's roadmap): Black 2's own Medal Rally (Bulbapedia's list), every Medal our
# game can count, in our own words. Left out: link trades and battles, Join Avenue, Funfest, Entree Forest, the Union Room,
# Tag Mode, Pass Powers, Game Sync, Memory Link, the Xtransceiver minigames, vending machines, TV, signboards and other
# one-off spots, the Battle Subway / Black Tower counts, the PWT's per-tournament wins: nothing counts them yet.
MYTHICAL = {151, 251, 385, 386, 489, 490, 491, 492, 493, 494, 647, 648, 649}
TYPES = ["Normal", "Fire", "Water", "Electric", "Grass", "Ice", "Fighting", "Poison", "Ground", "Flying", "Psychic", "Bug",
         "Rock", "Ghost", "Dragon", "Dark", "Steel"]
UNOVA_TOWNS = ["ASPERTIA_CITY", "FLOCCESY_TOWN", "VIRBANK_CITY", "CASTELIA_CITY", "NIMBASA_CITY", "DRIFTVEIL_CITY",
               "MISTRALTON_CITY", "LENTIMAS_TOWN", "UNDELLA_TOWN", "LACUNOSA_TOWN", "OPELUCID_CITY", "HUMILAU_CITY",
               "ICIRRUS_CITY", "NUVEMA_TOWN", "ACCUMULA_TOWN", "STRIATON_CITY", "NACRENE_CITY", "ANVILLE_TOWN",
               "BLACK_CITY", "UNITY_TOWER"]
BRIDGES = ["SKYARROW_BRIDGE", "DRIFTVEIL_DRAWBRIDGE", "TUBELINE_BRIDGE", "VILLAGE_BRIDGE", "MARVELOUS_BRIDGE"]


def _count(story, kind):
    """A Unova count kept as you play (src/world/feats.py note(): steps, fish, evolved, heals, purchases, spent...)."""
    return int(((getattr(story, "feat_counts", {}) or {}).get("UNOVA") or {}).get(kind, 0) or 0)


def _mons(story):
    return [p for p in list(story.player_team or []) + list(getattr(story, "pc_pokemon", []) or []) if p is not None]


def _pc(story):
    return len(getattr(story, "pc_pokemon", []) or [])


def _unova_dex(story):
    from src.world import feats
    return feats._dex_ids(story, "UNOVA") - MYTHICAL


def _caught_unova(story):
    from src.world import feats
    return feats.caught_in(story, "UNOVA")


def _type_done(story, t):
    sets = story.game.assets.movesets
    want = {i for i in _unova_dex(story) if t.upper() in [str(x).upper() for x in ((sets.get(str(i), {}) or {}).get("types") or [])]}
    return bool(want) and want <= _caught_unova(story)


def _national_done(story):
    from src.world import feats
    return set(range(1, 650)) - MYTHICAL <= feats._owned_ids(story)


def _visited(story, keys):
    return all(story.story_flags.get("visited_" + k) for k in keys)


def _league_wins(story):
    return [r for r in (story.story_flags.get("hall_of_fame_records") or []) if str(r.get("region")).upper() == "UNOVA"]


def _mono(story, t):
    """Won Unova's League with only t-type Pokemon (the Hall of Fame's record of the team)."""
    sets = story.game.assets.movesets
    return any(r.get("team") and all(t.upper() in [str(x).upper() for x in ((sets.get(str(m.get("id")), {}) or {}).get("types") or [])]
                                       for m in r["team"])
               for r in _league_wins(story))


def _spree(story):
    """50 Pokemon caught on one day (their catch dates: src/pokemon/data.py caught_date)."""
    from collections import Counter
    days = Counter(getattr(p, "caught_date", None) for p in _mons(story))
    days.pop(None, None)
    return max(days.values(), default=0) >= 50


def _rank_count(story):
    return sum(1 for m in MEDALS if story.story_flags.get("medal_" + m[0]) and not m[0].startswith("rank_"))


def _n(kind, goal):
    return lambda s: _count(s, kind) >= goal


MEDALS += [
    ("first_step", "First Step", "Get the Medal Box.", lambda s: have_box(s)),
    ("rank_rookie", "Rookie Medalist", "Collect 50 Medals.", lambda s: _rank_count(s) >= 50),
    ("rank_elite", "Elite Medalist", "Collect 100 Medals.", lambda s: _rank_count(s) >= 100),
    ("walk_5000", "Light Walker", "Take 5,000 steps in Unova.", _n("steps", 5000)),
    ("walk_10000", "Middle Walker", "Take 10,000 steps in Unova.", _n("steps", 10000)),
    ("walk_20000", "Heavy Walker", "Take 20,000 steps in Unova.", _n("steps", 20000)),
    ("walk_100000", "Honored Footprints", "Take 100,000 steps in Unova.", _n("steps", 100000)),
    ("center_10", "Pokemon Center Fan", "Rest your team at a Pokemon Center 10 times.", _n("heals", 10)),
    ("fish_1", "Old Rod Fisherman", "Reel in a Pokemon.", _n("fish", 1)),
    ("fish_10", "Good Rod Fisherman", "Reel in 10 Pokemon.", _n("fish", 10)),
    ("fish_50", "Super Rod Fisherman", "Reel in 50 Pokemon.", _n("fish", 50)),
    ("fish_100", "Mighty Fisher", "Reel in 100 Pokemon.", _n("fish", 100)),
] + [("type_" + t.lower(), t + "-type Catcher", "Catch every %s-type Pokemon in the Unova Pokedex." % t,
      (lambda s, t=t: _type_done(s, t))) for t in TYPES] + [
    ("unova_dex", "Unova Catcher", "Complete the Unova Pokedex.", lambda s: _unova_dex(s) <= _caught_unova(s)),
    ("national_dex", "National Catcher", "Complete the National Pokedex.", _national_done),
    ("box_30", "30 Boxed", "Have 30 Pokemon in your PC Boxes.", lambda s: _pc(s) >= 30),
    ("box_120", "120 Boxed", "Have 120 Pokemon in your PC Boxes.", lambda s: _pc(s) >= 120),
    ("box_360", "360 Boxed", "Have 360 Pokemon in your PC Boxes.", lambda s: _pc(s) >= 360),
    ("box_720", "Boxes Max", "Have 720 Pokemon in your PC Boxes.", lambda s: _pc(s) >= 720),
    ("spree_50", "Capturing Spree", "Catch 50 Pokemon in one day.", _spree),
    ("evolve_1", "Evolution Hopeful", "Evolve a Pokemon.", _n("evolved", 1)),
    ("evolve_10", "Evolution Tech", "Evolve Pokemon 10 times.", _n("evolved", 10)),
    ("evolve_50", "Evolution Expert", "Evolve Pokemon 50 times.", _n("evolved", 50)),
    ("evolve_100", "Evolution Authority", "Evolve Pokemon 100 times.", _n("evolved", 100)),
    ("hidden_50", "Dowsing Collector", "Find 50 hidden items.", lambda s: _flags(s, "hidden_") >= 50),
    ("hidden_150", "Dowsing Wizard", "Find 150 hidden items.", lambda s: _flags(s, "hidden_") >= 150),
    ("shop_100", "Regular Customer", "Buy things at shops 100 times.", _n("purchases", 100)),
    ("spend_10k", "Moderate Customer", "Spend $10,000 at shops.", _n("spent", 10000)),
    ("spend_100k", "Great Customer", "Spend $100,000 at shops.", _n("spent", 100000)),
    ("spend_1m", "Indulgent Customer", "Spend $1,000,000 at shops.", _n("spent", 1000000)),
    ("spend_10m", "Super Rich", "Spend $10,000,000 at shops.", _n("spent", 10000000)),
    ("premier", "Smart Shopper", "Buy enough Poke Balls at once for a bonus Premier Ball.", _n("premier", 1)),
    ("lucky_color", "Lucky Color", "Have a Shiny Pokemon.", lambda s: any(getattr(p, "is_shiny", False) for p in _mons(s))),
    ("locator_10", "Superb Locator", "Meet 10 Pokemon in rustling grass, rippling water or dust clouds.", _n("phenomena", 10)),
    ("musical_10", "Talented Cast Member", "Take part in 10 Pokemon Musicals.", _n("musicals", 10)),
    ("bridges", "Bridge Enthusiast", "Visit every bridge in Unova.", lambda s: _visited(s, BRIDGES)),
    ("around_unova", "Around Unova", "Visit every city and town in Unova.", lambda s: _visited(s, UNOVA_TOWNS)),
] + [("champ_" + t.lower(), t + "-type Champ", "Win the Pokemon League with only %s-type Pokemon." % t,
      (lambda s, t=t: _mono(s, t))) for t in TYPES] + [
    ("champ_one", "One and Only", "Win the Pokemon League with only one Pokemon.",
     lambda s: any(len(r.get("team") or []) == 1 for r in _league_wins(s))),
]


# ---- the rest of Black 2's Medal Rally that our game keeps count of (12-13, Jordan: "all 255, wherever our game tracks
# the thing"). Counts kept as you play (feats.note): saves, bike, fly, boulders, nicknames, eggs, daycare, fossils,
# battles, splash, struggle, noeffect, supereff, subway_runs, bp, sports, cruises, tower_wins, ja_guided, ja_shops.
# Not here, nothing in our game to count: link trades and battles, Mail, Friend Codes, the Union Room, Tag Mode, the
# Dream World, Game Sync, TV, trash cans in Unova, rest at home, vending machines' bonus drink, Pokerus, the face board,
# the Heavy Machinery quiz, Icirrus's diamond dust, Route 2's graffiti, Join Avenue's souvenirs and naming, the
# Xtransceiver minigames, the Battle Institute, the towers' step counts. Pass Powers and Funfest come with their batch.
def note_exp(story, n):
    """Exp. Points earned today (Black 2's Exp. Millionaire: 1,000,000 in a day)."""
    import datetime
    today = datetime.date.today().isoformat()
    day = story.story_flags.get("b2_exp_day") or [today, 0]
    if day[0] != today:
        day = [today, 0]
    day = [today, int(day[1]) + int(n or 0)]
    story.story_flags["b2_exp_day"] = day
    if day[1] >= 1000000:
        story.story_flags["b2_exp_million"] = True


def _all(story, keys):
    return all(story.story_flags.get(k) for k in keys)


def _ferris_all(story):
    names = {k[len("b2_ferris_"):-2] for k, v in story.story_flags.items() if v and k.startswith("b2_ferris_") and k.endswith("_1")}
    return len(names) >= 8


def _cars_all(story):
    from src.world import anville
    return all(story.story_flags.get("b2_car_" + anville.car_key(c[1])) for c in anville.CARS)


def _grottoes_all(story):
    from src.world import grottoes
    seen = story.story_flags.get("grottoes") or {}
    return len(seen) >= max(1, len(grottoes.table(story)))


def _props_all(story):
    from src.world import musical
    try:
        return len(set(story.story_flags.get("b2_props") or [])) >= len(musical.data()["props"])
    except Exception:
        return False


def _followers(story):
    from src.world import musical
    return musical.fan_count(int(story.story_flags.get("b2_musical_score", 0) or 0)) >= 10


def _pwt_types(story):
    import json, os
    try:
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "data", "b2_pwt.json")
        kinds = {str(x.get("type")).lower() for x in json.load(open(p, encoding="utf-8"))["trainers"].values() if x.get("type")}
    except Exception:
        return False
    return bool(kinds) and all(story.story_flags.get("b2_pwt_type_" + k) for k in kinds)


def _tower(story, t, n):
    from src.world import unova_city
    return unova_city.cleared(story, t) >= n


def _films(story, series=None, kind="shot"):
    from src.world import pokestar_films as pf
    films = [f for f in pf.FILMS if series is None or f["series"] == series]
    return all(story.story_flags.get("pokestar_%s_%s" % (kind, f["key"])) for f in films)


def _f(flag):
    return lambda s: bool(s.story_flags.get(flag))


def _fn(flag, goal):
    return lambda s: int(s.story_flags.get(flag, 0) or 0) >= goal


ADVENTURE = ["save_10", "save_20", "save_50", "save_100", "tips_5", "tips_15", "bike_1", "bike_30", "bike_100", "bike_500",
             "fly_20", "boulder_20", "nickname_10", "grottoes", "egg_1", "egg_10", "egg_50", "egg_100", "daycare_100",
             "fossil", "pure_youth", "rail", "wailord", "ruins"]
BATTLE = ["battle_100", "battle_200", "battle_400", "battle_2000", "splash", "struggle", "noeffect", "supereff_100",
          "subway_1", "subway_10", "subway_50", "subway_100", "sub_single", "sub_double", "sub_multi", "exp_million", "bp_100",
          "sports_30", "cruise_10", "pwt_driftveil", "pwt_rental", "pwt_mix", "pwt_unova", "pwt_kanto", "pwt_johto", "pwt_hoenn",
          "pwt_sinnoh", "pwt_world", "pwt_champions", "pwt_rental_master", "pwt_mix_master", "pwt_types", "tower_b5", "tower_b10",
          "tower_w5", "tower_w10", "tower_win_20", "tower_win_50", "tower_win_100", "tower_win_1000", "undefeated_easy",
          "undefeated_hard", "pinpoint_easy", "pinpoint_hard"]
PWT = [("driftveil", "Driftveil Mightiest", "Driftveil Tournament"), ("rental", "Rental Champ", "Rental Tournament"),
       ("mix", "Mix Champ", "Mix Tournament"), ("unova", "Unova Mightiest", "Unova Leaders Tournament"),
       ("kanto", "Kanto Mightiest", "Kanto Leaders Tournament"), ("johto", "Johto Mightiest", "Johto Leaders Tournament"),
       ("hoenn", "Hoenn Mightiest", "Hoenn Leaders Tournament"), ("sinnoh", "Sinnoh Mightiest", "Sinnoh Leaders Tournament"),
       ("world", "Mightiest Leader", "World Leaders Tournament"), ("champions", "World's Mightiest", "Champions Tournament"),
       ("rental_master", "Rental Master", "Rental Master Tournament"), ("mix_master", "Mix Master", "Mix Master Tournament")]
FILM_SERIES = [("brycen", "Hero Movie Star", "Brycen-Man"), ("cop", "Cop Movie Master", "Full Metal Cop"),
               ("invaders", "UFO Movie Master", "Invaders"), ("monster", "Monster Movie Master", "Big Monster"),
               ("timegate", "Sci-Fi Movie Master", "Timegate Traveler"), ("love", "Romantic Movie Star", "Love and Battles"),
               ("doors", "Fantasy Movie Master", "Mystery Doors of the Magical Land"),
               ("giant", "Comedic Movie Star", "The Giant Woman!"), ("fog", "Horror Movie Star", "Red Fog of Terror"),
               ("memories", "Robot Movie Master", "Everlasting Memories"), ("ghost", "Ghost Movie Master", "Ghost Eraser")]


def _series_shot(story, series):
    from src.world import pokestar_films as pf
    films = [f for f in pf.FILMS if f["series"] == series and f["key"] != "brycen_man_4"]
    return all(story.story_flags.get("pokestar_shot_" + f["key"]) for f in films)


MEDALS += [
    ("participation", "Participation Prize", "Collect 50 Medals.", lambda s: _rank_count(s) >= 50),
    ("rank_master", "Master Medalist", "Collect 150 Medals.", lambda s: _rank_count(s) >= 150),
    ("rank_legend", "Legend Medalist", "Collect 200 Medals.", lambda s: _rank_count(s) >= 200),
    # (Adventure)
    ("save_10", "Step-by-Step Saver", "Save 10 times in Unova.", _n("saves", 10)),
    ("save_20", "Busy Saver", "Save 20 times in Unova.", _n("saves", 20)),
    ("save_50", "Experienced Saver", "Save 50 times in Unova.", _n("saves", 50)),
    ("save_100", "Wonder Writer", "Save 100 times in Unova.", _n("saves", 100)),
    ("tips_5", "Signboard Starter", "Read 5 different Trainer Tips signs.", lambda s: _flags(s, "tips_read_") >= 5),
    ("tips_15", "Signboard Savvy", "Read 15 different Trainer Tips signs.", lambda s: _flags(s, "tips_read_") >= 15),
    ("bike_1", "Starter Cycling", "Ride your Bicycle.", _n("bike", 1)),
    ("bike_30", "Easy Cycling", "Ride your Bicycle 30 times.", _n("bike", 30)),
    ("bike_100", "Hard Cycling", "Ride your Bicycle 100 times.", _n("bike", 100)),
    ("bike_500", "Pedaling Legend", "Ride your Bicycle 500 times.", _n("bike", 500)),
    ("fly_20", "Ace Pilot", "Fly 20 times in Unova.", _n("fly", 20)),
    ("boulder_20", "Hustle Muscle", "Drop 20 boulders through holes with Strength.", _n("boulders", 20)),
    ("nickname_10", "Naming Champ", "Nickname Pokemon 10 times.", _n("nicknames", 10)),
    ("grottoes", "Hidden Grotto Adept", "Find every Hidden Grotto.", _grottoes_all),
    ("egg_1", "Egg Beginner", "Hatch an Egg in Unova.", _n("eggs", 1)),
    ("egg_10", "Egg Breeder", "Hatch 10 Eggs in Unova.", _n("eggs", 10)),
    ("egg_50", "Egg Elite", "Hatch 50 Eggs in Unova.", _n("eggs", 50)),
    ("egg_100", "Hatching Aficionado", "Hatch 100 Eggs in Unova.", _n("eggs", 100)),
    ("daycare_100", "Day-Care Faithful", "Leave 100 Pokemon at the Day Care.", _n("daycare", 100)),
    ("fossil", "Archeology Lover", "Have a Fossil restored.", _n("fossils", 1)),
    ("pure_youth", "Pure Youth", "Catch one of N's Pokemon.", lambda s: _flags(s, "b2_ns_caught_") >= 1),
    ("rail", "Rail Enthusiast", "See every train car on Anville Town's turntable.", _cars_all),
    ("wailord", "Wailord Watcher", "See a Wailord from the Marine Tube.", _f("b2_tube_wailord")),
    ("ruins", "Ruins Raider", "Reach the deepest part of the Abyssal Ruins.", _f("b2_ar_4f")),
    ("adventurer", "Great Adventurer", "Collect every Adventure Medal here.", lambda s: _all(s, ["medal_" + k for k in ADVENTURE])),
    # (Battle)
    ("battle_100", "Battle Learner", "Fight 100 battles in Unova.", _n("battles", 100)),
    ("battle_200", "Battle Teacher", "Fight 200 battles in Unova.", _n("battles", 200)),
    ("battle_400", "Battle Veteran", "Fight 400 battles in Unova.", _n("battles", 400)),
    ("battle_2000", "Battle Virtuoso", "Fight 2,000 battles in Unova.", _n("battles", 2000)),
    ("splash", "Magikarp Award", "Use Splash in battle.", _n("splash", 1)),
    ("struggle", "Never Give Up", "Use Struggle in battle.", _n("struggle", 1)),
    ("noeffect", "Noneffective Artist", "Use a move that has no effect.", _n("noeffect", 1)),
    ("supereff_100", "Supereffective Savant", "Land 100 super-effective hits in Unova.", _n("supereff", 100)),
    ("subway_1", "Subway Low Gear", "Take on the Battle Subway.", _n("subway_runs", 1)),
    ("subway_10", "Subway Accelerator", "Take on the Battle Subway 10 times.", _n("subway_runs", 10)),
    ("subway_50", "Subway Top Gear", "Take on the Battle Subway 50 times.", _n("subway_runs", 50)),
    ("subway_100", "Runaway Express", "Take on the Battle Subway 100 times.", _n("subway_runs", 100)),
    ("sub_single", "Single Express", "Beat the Subway Boss on a Single Train.", _f("b2_sub_single_boss")),
    ("sub_double", "Double Express", "Beat the Subway Boss on a Double Train.", _f("b2_sub_double_boss")),
    ("sub_multi", "Multi Express", "Beat the Subway Boss on a Multi Train.", _f("b2_sub_multi_boss")),
    ("exp_million", "Exp. Millionaire", "Earn 1,000,000 Exp. Points in one day.", _f("b2_exp_million")),
    ("bp_100", "BP Wealthy", "Earn 100 BP in Unova.", _n("bp", 100)),
    ("sports_30", "Battle Repeater", "Battle 30 Trainers at the Big Stadium and Small Court.", _n("sports", 30)),
    ("cruise_10", "Cruise Connoisseur", "Sail on the Royal Unova 10 times.", _n("cruises", 10)),
] + [("pwt_" + k, name, "Win the PWT's %s." % t, _fn("b2_pwt_won_" + k, 1)) for k, name, t in PWT] + [
    ("pwt_types", "All Types Champ", "Win every Type Expert Tournament in the PWT.", _pwt_types),
    ("tower_b5", "Tower Junior", "Clear Area 5 of the Black Tower.", lambda s: _tower(s, "BLACK", 5)),
    ("tower_b10", "Tower Master", "Clear Area 10 of the Black Tower.", lambda s: _tower(s, "BLACK", 10)),
    ("tower_w5", "Treehollow Junior", "Clear Area 5 of the White Treehollow.", lambda s: _tower(s, "WHITE", 5)),
    ("tower_w10", "Treehollow Master", "Clear Area 10 of the White Treehollow.", lambda s: _tower(s, "WHITE", 10)),
    ("tower_win_20", "20 Victories", "Beat 20 Trainers in the Black Tower or White Treehollow.", _n("tower_wins", 20)),
    ("tower_win_50", "50 Victories", "Beat 50 Trainers in the Black Tower or White Treehollow.", _n("tower_wins", 50)),
    ("tower_win_100", "100 Victories", "Beat 100 Trainers in the Black Tower or White Treehollow.", _n("tower_wins", 100)),
    ("tower_win_1000", "1,000 Wins", "Beat 1,000 Trainers in the Black Tower or White Treehollow.", _n("tower_wins", 1000)),
    ("undefeated_easy", "Undefeated: Easy", "Beat every Trainer in one of Areas 2-5, then clear it.", _f("b2_bt_undefeated_easy")),
    ("undefeated_hard", "Undefeated: Hard", "Beat every Trainer in one of Areas 6-10, then clear it.", _f("b2_bt_undefeated_hard")),
    ("pinpoint_easy", "Pinpoint: Easy", "Clear one of Areas 2-5 in four battles or fewer.", _f("b2_bt_pinpoint_easy")),
    ("pinpoint_hard", "Pinpoint: Hard", "Clear one of Areas 6-10 in six battles or fewer.", _f("b2_bt_pinpoint_hard")),
    ("battle_guru", "Battle Guru", "Collect every Battle Medal here.", lambda s: _all(s, ["medal_" + k for k in BATTLE])),
    # (Entertainment)
    ("musical_win_1", "Rising Star", "Get a good review in a Musical.", _fn("b2_musical_wins", 1)),
    ("musical_win_5", "Big Star", "Get 5 good reviews in Musicals.", _fn("b2_musical_wins", 5)),
    ("musical_win_10", "Superstar", "Get 10 good reviews in Musicals.", _fn("b2_musical_wins", 10)),
    ("musical_win_30", "Musical Star", "Get 30 good reviews in Musicals.", _fn("b2_musical_wins", 30)),
    ("props_all", "Trendsetter", "Collect every Musical prop.", _props_all),
    ("followers_10", "10 Followers", "Have ten fans waiting after a Musical.", _followers),
    ("ferris", "Ferris Wheel Fan", "Ride the Ferris wheel with every guest.", _ferris_all),
    ("guide_10", "New Guide", "Guide 10 visitors in Join Avenue.", _n("ja_guided", 10)),
    ("guide_20", "Elite Guide", "Guide 20 visitors in Join Avenue.", _n("ja_guided", 20)),
    ("guide_50", "Veteran Guide", "Guide 50 visitors in Join Avenue.", _n("ja_guided", 50)),
    ("guide_100", "Guiding Champ", "Guide 100 visitors in Join Avenue.", _n("ja_guided", 100)),
    ("ja_shop_5", "Shop Starter", "Open 5 shops in Join Avenue.", _n("ja_shops", 5)),
    ("ja_shop_10", "Shop Builder", "Open 10 shops in Join Avenue.", _n("ja_shops", 10)),
    ("ja_shop_20", "Shop Constructor", "Open 20 shops in Join Avenue.", _n("ja_shops", 20)),
    ("ja_shop_50", "Extreme Developer", "Open 50 shops in Join Avenue.", _n("ja_shops", 50)),
] + [("films_" + k, name, "Release every %s film." % t, (lambda s, k=k: _series_shot(s, k))) for k, name, t in FILM_SERIES] + [
    ("film_harder", "Hero Ending", "Release Brycen-Man Strikes Back Harder.", _f("pokestar_shot_brycen_man_4")),
    ("films_all", "Popular Movie Star", "Release every film at Pokestar Studios.", lambda s: _films(s)),
    ("films_happy", "Masterpiece Star", "Release every film with a happy ending.", lambda s: _films(s, kind="happy")),
    ("box_100", "Blockbuster Star", "Take $100 billion at the box office.", _fn("pokestar_box", 100)),
    ("film_odd", "First Cult Classic", "Release a film with a strange ending.", lambda s: _flags(s, "pokestar_odd_") >= 1),
    ("films_odd", "Cult Classic Star", "Release every film with a strange ending.", lambda s: _films(s, kind="odd")),
    ("memory_1", "Beginning of Memory", "See Unova two years ago.", _f("unova_past")),
    # (Challenge)
    ("supreme", "Supreme Challenger", "Collect every Challenge Medal.",
     lambda s: _all(s, ["medal_champ_" + t.lower() for t in TYPES] + ["medal_champ_one"])),
]


def _ff_complete(story):
    from src.world import funfest
    return funfest.complete(story)[0]


# ---- Funfest Missions and Pass Powers (12-13, Jordan's gap card 5: src/world/funfest.py). Left out: the 10 / 30 People
# Funfest Medals (link play only).
MEDALS += [
    ("pp_1", "Pass Power Beginner", "Use a Pass Power.", _fn("pp_used", 1)),
    ("pp_10", "Pass Power Intermediate", "Use 10 Pass Powers.", _fn("pp_used", 10)),
    ("pp_50", "Pass Power Advanced", "Use 50 Pass Powers.", _fn("pp_used", 50)),
    ("pp_100", "Pass Power Master", "Use 100 Pass Powers.", _fn("pp_used", 100)),
    ("ff_host_10", "Mission Host Lv. 1", "Host 10 Funfest Missions.", _fn("ff_hosted", 10)),
    ("ff_host_50", "Mission Host Lv. 2", "Host 50 Funfest Missions.", _fn("ff_hosted", 50)),
    ("ff_join_1", "Mission Participant Lv. 1", "Join a visiting adventurer's Funfest Mission.", _fn("ff_joined", 1)),
    ("ff_join_10", "Mission Participant Lv. 2", "Join 10 visiting adventurers' Funfest Missions.", _fn("ff_joined", 10)),
    ("ff_clear_30", "Mission Achiever Lv. 1", "Clear 30 Funfest Missions.", _fn("ff_cleared", 30)),
    ("ff_clear_100", "Mission Achiever Lv. 2", "Clear 100 Funfest Missions.", _fn("ff_cleared", 100)),
    ("ff_complete", "Funfest Complete", "Clear every Funfest Mission of your version.", _ff_complete),
    ("ff_score_100", "Scored 100", "Score 100 in Funfest Missions, all told.", _fn("ff_total", 100)),
    ("ff_score_1000", "Scored 1,000", "Score 1,000 in Funfest Missions, all told.", _fn("ff_total", 1000)),
]
ENTERTAINMENT = ([k for k, *_r in MEDALS if k.startswith(("musical_", "guide_", "ja_shop_", "films_", "film_"))]
                 + ["props_all", "followers_10", "ferris", "box_100", "memory_1"])
MEDALS += [
    ("entertainer", "Entertainment Master", "Collect every Entertainment Medal here.",
     lambda s: _all(s, ["medal_" + k for k in ENTERTAINMENT])),
    ("top", "Top Medalist", "Collect every other Medal.",
     lambda s: all(s.story_flags.get("medal_" + m[0]) for m in MEDALS if m[0] != "top")),
]


def have_box(story):
    return (story.inventory or {}).get("MEDAL_BOX", 0) > 0


def received(story):
    return [m for m in MEDALS if story.story_flags.get("medal_" + m[0])]


def waiting(story):
    """Earned, not handed over yet."""
    out = []
    for key, name, how, test in MEDALS:
        if story.story_flags.get("medal_" + key):
            continue
        try:
            if test(story):
                out.append((key, name, how, test))
        except Exception:
            continue
    return out


def hand_out(story):
    """Mr. Medal at a Pokemon Center: the medals you've earned. Returns his lines."""
    if not have_box(story):
        return ["Mr. Medal: Hello! You don't have a Medal Box? Find me in Floccesy Town!"]
    new = waiting(story)
    if not new:
        return ["Mr. Medal: No new Medals for now. Keep at it, and come and see me again!",
                "Mr. Medal: You have %d of %d Medals." % (len(received(story)), len(MEDALS))]
    lines = ["Mr. Medal: Ah! You've earned %s!" % ("a Medal" if len(new) == 1 else "%d Medals" % len(new))]
    for key, name, how, _t in new:
        story.story_flags["medal_" + key] = True
        lines.append("You received the %s Medal! (%s)" % (name, how))
    lines.append("Mr. Medal: That makes %d of %d. Splendid!" % (len(received(story)), len(MEDALS)))
    from src.world import feats as _feats
    _feats.note(story, "medals", len(new))   # (a Feat: Medals received)
    return lines


def summary(story):
    """The Medal Box, opened."""
    got = received(story)
    lines = ["MEDAL BOX: %d of %d Medals." % (len(got), len(MEDALS))]
    if got:
        lines.append(", ".join(m[1] for m in got) + ".")
    left = len(waiting(story))
    if left:
        lines.append("%d more earned! Mr. Medal at a Pokemon Center will hand them over." % left)
    return lines
