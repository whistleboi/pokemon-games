"""Route 212's Pokemon Mansion (Sinnoh, 11-29; Jordan: "Build both next", questions/SINNOH.md Q8), as Platinum's
(pret/pokeplatinum res/field/maps/pokemon_mansion*, src/overlay006/trophy_garden_daily_encounters.c):

Mr. Backlot's Trophy Garden: once you have the National Pokedex (Platinum's; 12-13), once a day, talking to him adds a new Pokemon to his garden - one of Platinum's sixteen
(arc/encdata_ex.narc member 8), never one of the two already there; the newest takes the first slot, the one before it the
second (TrophyGarden_AddNewMon / ShiftSlotsForNewMon). In the garden's grass the two are in Platinum's two 10% slots: each
is a tenth of the garden's encounters (adjust(), called with today's swarm in route_encounters.py). Before any talk:
none. Story flags: trophy_garden_slots [newest, older], trophy_garden_day (the day he last added one).

The 5-Maid Knockout Exact-Turn Challenge (the maid at the hall's west end): a target of 5-9 turns a day (Platinum's
GetRandom 5 + 5); beat the five Trainer maids in a row (Platinum's trainers 897-901), then if your turns add up to the
target exactly, Master Liam or Lady Celeste battles you (892, 893; Platinum picks by your gender, ours by the day). Lose and the challenge ends; done
for the day once swept. A battle's turns come from battle.py's facility hook (info["turns"]).

Map side: kanto_handoff/sinnoh_map_tools/s_clean_mansion.py - Mr. Backlot's event {"world": "pokemon_mansion",
"backlot": true}, his butler's {"world": "pokemon_mansion", "butler": true}, the challenge maid's {"world":
"pokemon_mansion", "maids": true}."""
import datetime
import random

SPECIES = [133, 438, 440, 52, 173, 35, 174, 311, 39, 132, 351, 312, 439, 183, 113, 298]   # (Platinum's sixteen, in its order)
SLOTS, DAY = "trophy_garden_slots", "trophy_garden_day"
SHARE = 0.10   # (each of the two: Platinum's land slots 6 and 7, 10% apiece)
GARDEN = "TROPHY_GARDEN"
TARGET, TARGET_DAY, SWEPT_DAY = "mansion_maids_target", "mansion_maids_target_day", "mansion_maids_swept_day"

MAIDS = [  # (name, Platinum trainer, intro, after)
    ("Maid Belinda", {"team": [35], "levels": [25], "movesets": {"35": ["METRONOME", "MINIMIZE", "METEOR-MASH", "ENDURE"]}},
     ["First up! My favorite color is blue! I'll open the proceedings!"], ["The next maid is quite strong, really."]),
    ("Maid Sophie", {"team": [35], "levels": [27], "movesets": {"35": ["METRONOME", "SING", "METEOR-MASH", "ENDURE"]}},
     ["A pleasure to battle you. My best color is green!"], ["I was number two, and a little tough! The next maid is tougher still!"]),
    ("Maid Emily", {"team": [35], "levels": [29], "movesets": {"35": ["METRONOME", "ENCORE", "METEOR-MASH", "ENDURE"]}},
     ["My lucky color is yellow! The sunshine girl, that's me!"], ["The next maid is a wee bit stronger than me."]),
    ("Maid Elena", {"team": [35], "levels": [31], "movesets": {"35": ["METRONOME", "SWAGGER", "METEOR-MASH", "ENDURE"]}},
     ["Pink is the color I can't do without! I'm fourth in line!"], ["Th-the next maid up is really strong!"]),
    ("Maid Clare", {"team": [35], "levels": [33], "movesets": {"35": ["METRONOME", "BOUNCE", "METEOR-MASH", "ENDURE"]}},
     ["My color is red! Get ready for number five!"], ["You knocked out all five of us! How splendid!"]),
]
PRODIGY = {"boy": ("Rich Boy Liam", {"team": [242], "levels": [35]}, "pt_rich_boy.png",
                   ["A Trainer, here to battle me? I never expected it, but I may as well enjoy it."],
                   ["Wonderful! You're a marvel of a Trainer! ...And please don't pry into what I do at the back of the mansion."]),
           "girl": ("Lady Celeste", {"team": [242], "levels": [35], "movesets": {"242": ["FLING", "SOFT-BOILED", "EGG-BOMB", "PSYCHIC"]}},
                    "pt_lady.png", ["Oh my... You must be very good, for the maids to call me out."],
                    ["Oh, my! Your technique was most enchanting. I'll take my leave now. Giggle..."])}


def _today():
    return datetime.date.today().isoformat()


def _name(game, sp):
    try:
        return str(game.loader.fetch_specific(int(sp)).get("name", sp)).title()
    except Exception:
        return str(sp)


def slots(story):
    return [int(s) for s in (story.story_flags.get(SLOTS) or []) if s]


def add_new(story, rng=None):
    """Mr. Backlot's daily new Pokemon: not one of the two there now; the newest first. -> the new species."""
    have = slots(story)
    rng = rng or random.Random()
    new = rng.choice([s for s in SPECIES if s not in have])
    story.story_flags[SLOTS] = [new] + have[:1]
    story.story_flags[DAY] = _today()
    return new


def adjust(game, pool, area_key):
    """The Trophy Garden's grass with Mr. Backlot's two in it, a tenth of the encounters each."""
    if area_key != GARDEN or not pool:
        return pool
    two = slots(game.story_manager)
    if not two:
        return pool
    pool = dict(pool)
    rest = sum(v for k, v in pool.items() if int(k) not in two)
    for sp in two:
        pool[str(sp)] = max(1, round(rest * SHARE / (1 - SHARE * len(two))))
    return pool


def _target(story):
    if story.story_flags.get(TARGET_DAY) != _today():
        story.story_flags[TARGET] = random.randint(5, 9)
        story.story_flags[TARGET_DAY] = _today()
    return int(story.story_flags[TARGET])


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    if ev.get("backlot"):
        if not story.story_flags.get("unlocked_national_dex"):   # (Platinum: his daily Pokemon start with the National
            return show(["Backlot: Hello, hello! Welcome to my opulent mansion!",   #  Pokedex - Sinnoh G2, 12-13)
                         "Backlot: My pride and joy is the Trophy Garden out back! Wonderful Pokemon will come to it one day, I'm sure of it!"])
        if story.story_flags.get(DAY) == _today() and slots(story):
            return show(["Backlot: ...It's true, I tell you! No fibs ever leave these lips!",
                         f"Backlot: There really are cute {_name(game, slots(story)[0])} in my Trophy Garden! Honest truth!"])
        new = add_new(story)
        return show(["Backlot: Hello, hello! Welcome to my opulent mansion!",
                     "Backlot: There's plenty here to be proud of, inside and out... but my pride and joy is the Trophy Garden out back!",
                     "Backlot: Why travel far and wide when Pokemon come running to me? Muhohoho! You're envious, I bet!",
                     f"Backlot: Why, this very morning a cute-eyed {_name(game, new)} came running up to me in the garden!",
                     "Butler: M-Master! That Pokemon you mentioned... it isn't in the garden...",
                     "Backlot: Wha... Erm... Mutter, mutter... whisper, whisper...",
                     "Butler: Yes, Master! Right away, sir!",
                     f"(A {_name(game, new)} can be found in the Trophy Garden now!)"])
    if ev.get("butler"):
        two = slots(story)
        if story.story_flags.get(DAY) == _today() and two:
            return show([f"Butler: Did you see them? There were some {_name(game, two[0])}, weren't there?",
                         "Butler: But that's only to be expected. It's Master's Trophy Garden."])
        return show(["Butler: Master is a truly generous person. On his orders, his garden is open to all - Trainers too."])
    if ev.get("maids"):
        if story.story_flags.get(SWEPT_DAY) == _today():
            return show(["Maid: Please visit again tomorrow."])
        target = _target(story)
        from src.states.overworld.common import _say_then
        from src.states.systems.pick_list import PickListState

        def answer(v):
            if not v:
                return show(["Maid: Oh, how disappointing... Please take the challenge sometime."])
            _battle(game, 0, 0)

        _say_then(state, ["Maid: Welcome. Here, you may challenge the mansion's pride - the five Trainer maids.",
                          "Maid: Beat all five of us in a row without a break. Match today's number of turns exactly, and a special gift awaits!",
                          f"Maid: The 5-Maid Knockout Exact-Turn Challenge! Today's target is {target} turns. Will you try?"],
                  lambda: game.change_state(PickListState(game, state, "Take the challenge?", [("Yes", True), ("No", False)], answer)))
        return None


def _battle(game, n, turns, prodigy=None, pre=None):
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    if prodigy:
        name, team, sprite, intro, after = PRODIGY[prodigy]
        info = dict(team, name=name, sprite=sprite, rewards={"RARE_CANDY": 1}, _intro_lines=list(pre or []) + intro, dialogue={"player_won": after})
    else:
        name, team, intro, after = MAIDS[n]
        info = dict(team, name=name, sprite="pt_maid.png", rewards={"balls": 1}, _intro_lines=intro, dialogue={"player_won": after})
    intro_state = _start_event_battle(game, story.current_area_key, info, None)
    b = getattr(intro_state, "next_state", None) or intro_state
    b.facility = {"world": "pokemon_mansion", "n": n, "turns": turns, "prodigy": prodigy}
    game.change_state(intro_state)


def after_battle(game, info, won):
    """battle.py's facility hook: lines to say back on the map, or a function that goes on itself."""
    story = game.story_manager
    if not won:
        return ["Maid: Oh, what a shame... The challenge is over. Please try again!"]
    if info.get("prodigy"):
        who = PRODIGY[info["prodigy"]][0]
        return [f"Maid: Your splendor is authentic! To sweep the five maids, then triumph over even {who.split(' ', 2)[-1]}!"]
    total = int(info.get("turns_before", info.get("turns", 0)) or 0) + int(info.get("battle_turns", 0) or 0)
    n = int(info.get("n", 0))
    if n < len(MAIDS) - 1:
        return lambda: _battle(game, n + 1, total)
    story.story_flags[SWEPT_DAY] = _today()
    target = _target(story)
    said = [f"Maid: Congratulations on your sweep! The target was {target} turns, and you needed {total}."]
    if total != target:
        return said + ["Maid: How disappointing for you... but sweeping all five maids is plenty to be proud of!"]
    kind = random.Random("mansion@" + _today()).choice(["boy", "girl"])   # (Platinum picks by the player's gender; ours has none: the day picks)
    said = said + ["Maid: How splendid! You hit the target! As a special gift, a battle with our very own prodigy!"]
    return lambda: _battle(game, 0, total, prodigy=kind, pre=said)
