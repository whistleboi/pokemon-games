"""The Fame Checker as a Journal page (FireRed; Jordan 12-13, canon gaps, Kanto G10: "A Fame Checker page in the Journal").
FireRed's Fame Checker keeps notes on Kanto's sixteen famous people, a note filled in as you hear about them or meet them.
Here: the Journal's FAME tab in Kanto and Sevii (src/states/systems/journal.py), one row a person once you've met them,
their notes filled in as the story goes on (what you've seen, the badges, the places). Words are our own.
    on(game) -> the tab shows;  rows(game) -> [{"key", "name", "role", "facts": [(known, text)]}]"""

# Each fact unlocks on a condition: "badge:NAME", "flag:story_flag", "visited:AREA_KEY", "item:ITEM", "champ" (Kanto's
# Champion), or a list of them (all needed). A person shows once their first fact is known.
PEOPLE = [
    ("OAK", "Professor Oak", "Pokemon Professor", [
        ("visited:PALLET_TOWN", "Kanto's Pokemon Professor. His lab is in Pallet Town."),
        ("flag:got_oaks_parcel", "He asked you to fill the Pokedex with every Pokemon in Kanto."),
        ("visited:KANTO_ROUTE_1", "Once a great Trainer himself, people say."),
        ("champ", "He came to the League to see the new Champion crowned."),
    ]),
    ("DAISY", "Daisy", "Your rival's sister", [
        ("visited:PALLET_TOWN", "Lives in Pallet Town, next door to Professor Oak's lab."),
        ("item:TOWN_MAP", "She always likes to know where her brother has got to on the map."),
        ("champ", "She grooms Pokemon so well they come back happier."),
    ]),
    ("BROCK", "Brock", "Pewter Gym Leader", [
        ("visited:PEWTER_CITY", "The Pewter City Gym Leader. A rock-solid Trainer."),
        ("badge:BOULDER", "Beaten! He gave you the Boulder Badge."),
        ("badge:CASCADE", "He dreams of being a great Pokemon breeder one day."),
    ]),
    ("MISTY", "Misty", "Cerulean Gym Leader", [
        ("visited:CERULEAN_CITY", "The Cerulean City Gym Leader. She loves Water-type Pokemon."),
        ("badge:CASCADE", "Beaten! She gave you the Cascade Badge."),
        ("flag:misty_date_done", "Caught out on a date at Cerulean Cape. Don't tell anyone."),
    ]),
    ("SURGE", "Lt. Surge", "Vermilion Gym Leader", [
        ("visited:VERMILLION_CITY", "The Vermilion City Gym Leader. The Lightning American."),
        ("badge:THUNDER", "Beaten! He gave you the Thunder Badge."),
        ("badge:THUNDER", "His Gym door is locked behind trash cans and switches."),
    ]),
    ("ERIKA", "Erika", "Celadon Gym Leader", [
        ("visited:CELADON_CITY", "The Celadon City Gym Leader. The nature-loving princess."),
        ("badge:RAINBOW", "Beaten! She gave you the Rainbow Badge."),
        ("badge:RAINBOW", "She teaches flower arranging, and dozes off in the sun."),
    ]),
    ("KOGA", "Koga", "Fuchsia Gym Leader", [
        ("visited:FUCHSIA_CITY", "The Fuchsia City Gym Leader. A master of poison and ninja tricks."),
        ("badge:SOUL", "Beaten! He gave you the Soul Badge."),
        ("badge:SOUL", "His Gym is a maze of walls you can't see."),
    ]),
    ("SABRINA", "Sabrina", "Saffron Gym Leader", [
        ("visited:SAFFRON_CITY", "The Saffron City Gym Leader. Her Psychic powers awoke as a child."),
        ("badge:MARSH", "Beaten! She gave you the Marsh Badge."),
        ("badge:MARSH", "The Karate dojo next door lost its Gym title to her."),
    ]),
    ("BLAINE", "Blaine", "Cinnabar Gym Leader", [
        ("visited:CINNABAR_ISLAND", "The Cinnabar Island Gym Leader. The hotheaded quiz master."),
        ("badge:VOLCANO", "Beaten! He gave you the Volcano Badge."),
        ("badge:VOLCANO", "He once worked at the mansion where Mewtwo was made."),
    ]),
    ("GIOVANNI", "Giovanni", "Team Rocket's boss", [
        ("flag:hideout_giovanni_defeated", "The boss of Team Rocket. You beat him in the Game Corner's hideout."),
        ("flag:silph_co_cleared", "He took over Silph Co. for its Master Ball - and lost to you there."),
        ("badge:EARTH", "He was the Viridian City Gym Leader all along. Beaten for the Earth Badge."),
    ]),
    ("BILL", "Bill", "Pokemaniac", [
        ("flag:got_ss_ticket_bill", "A Pokemaniac who lives by Cerulean Cape, past Route 25. He made the Pokemon PC."),
        ("flag:got_ss_ticket_bill", "His teleporter went wrong, and he was stuck as a Pokemon! You helped him out."),
        ("visited:ONE_ISLAND", "He took you to the Sevii Islands, where his old friend Celio works."),
    ]),
    ("FUJI", "Mr. Fuji", "Lavender's kind old man", [
        ("visited:LAVENDER_TOWN", "A kind old man in Lavender Town who looks after lost Pokemon."),
        ("flag:fuji_rescued", "Team Rocket held him at the top of the Pokemon Tower. You rescued him."),
        ("flag:fuji_rescued", "He gave you the Poke Flute, to wake sleeping Pokemon."),
    ]),
    ("LORELEI", "Lorelei", "Elite Four", [
        ("badge:EARTH", "The first of the Elite Four. She uses Ice-type Pokemon."),
        ("champ", "Beaten! She's from Four Island in the Sevii Islands."),
        ("visited:FOUR_ISLAND", "Back on Four Island, she keeps a room full of dolls."),
    ]),
    ("BRUNO", "Bruno", "Elite Four", [
        ("badge:EARTH", "The second of the Elite Four. He trains with Fighting-type Pokemon."),
        ("champ", "Beaten! He says Pokemon and people grow strong by training together."),
    ]),
    ("AGATHA", "Agatha", "Elite Four", [
        ("badge:EARTH", "The third of the Elite Four. She uses Ghost-type Pokemon."),
        ("champ", "Beaten! She and Professor Oak were rivals once."),
    ]),
    ("LANCE", "Lance", "Elite Four", [
        ("badge:EARTH", "The last of the Elite Four. The Dragon master."),
        ("champ", "Beaten! He leads the Elite Four with his dragons."),
    ]),
]


def _ok(story, cond):
    if isinstance(cond, (list, tuple)):
        return all(_ok(story, c) for c in cond)
    kind, _, arg = str(cond).partition(":")
    flags = story.story_flags
    if kind == "badge":
        return bool(story.has_badge(arg))
    if kind == "flag":
        return bool(flags.get(arg))
    if kind == "visited":
        return bool(flags.get(f"visited_{arg}"))
    if kind == "item":
        return bool((story.inventory or {}).get(arg))
    if kind == "champ":
        return bool(story.is_region_champion("KANTO"))
    return False


def on(game):
    return str(game.story_manager.get_current_region() or "").upper() in ("KANTO", "SEVII")


def rows(game):
    """The people you've heard of, in FireRed's order, with their notes (known or not yet)."""
    story = game.story_manager
    out = []
    for key, name, role, facts in PEOPLE:
        known = [(_ok(story, c), text) for c, text in facts]
        if known and known[0][0]:
            out.append({"key": key, "name": name, "role": role, "facts": known})
    return out
