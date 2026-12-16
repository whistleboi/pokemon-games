"""The teachers' own stories (Paldea gap G7, 12-15): after their classes, Tyme, Raifort, Salvatore, Hassel, Saguaro and
Dendra each have a short story of their own, met in the Academy's rooms as you get further in their subject, and the
school nurse Miriam has one that follows your Gym badges. Each ends with a gift: Serebii's "Befriending Teachers" table
(Galarian Meowth, 10 Max Revives, TM140, a Slowpoke Cup, 50 Rock Tera Shards, 50 Dragon Tera Shards, 10 Protein).
Where each step happens and what starts it come from the teachers' Quotes pages on Bulbapedia ("In the cafeteria, after
taking four math classes"); the words are ours. Miriam's badge counts are ours (Scarlet's are not listed).

Director Clavell's own (G14 12-15, Jordan: instead of a get-together): four talks in his office - during the Treasure Hunt,
after two and after four of Team Star's bosses, and once Starfall Street is done, his Big Nugget (Bulbapedia's Clavell
Quotes page; "every couple of bosses": Gamer Journalist's guide). Where the main story has him busy, it comes first.

A teacher stands in one room at a time: the room of their next step once it has started, else their own room
(Tyme, Raifort and Salvatore the Staff Room, Hassel the Art Room, Saguaro the Home Ec Room, Dendra the Schoolyard,
Miriam the Infirmary). Each teacher has an option in every room they can stand in (paldea.py), shown by
"world:paldea_teachers:<who>:<room>".

story_flags["pd_teachers"] = {who: steps done}."""
FLAG = "pd_teachers"

HOME = {"tyme": "director", "raifort": "director", "salvatore": "director", "hassel": "art", "saguaro": "home_ec",
        "dendra": "schoolyard", "miriam": "infirmary", "clavell": "director"}
NAMES = {"tyme": "Ms. Tyme", "raifort": "Ms. Raifort", "salvatore": "Mr. Salvatore", "hassel": "Mr. Hassel",
         "saguaro": "Mr. Saguaro", "dendra": "Ms. Dendra", "miriam": "Nurse Miriam", "clavell": "Director Clavell"}
SHEETS = {"tyme": "pd_tyme.png", "raifort": "pd_raifort.png", "salvatore": "pd_salvatore.png", "hassel": "pd_hassel.png",
          "saguaro": "pd_saguaro.png", "dendra": "g5_dendra.png", "miriam": "g5_miriam.png",
          "clavell": {"scarlet": "pd_clavell_scarlet.png", "violet": "pd_clavell_violet.png"}}   # (his tie by your academy)
IDLE = {"tyme": "Come ask me anything, any time. Numbers are friends!",
        "raifort": "You wish to converse with me? How very curious of you.",
        "salvatore": "Bonjour, mon ami! Communication is everything!",
        "hassel": "What is the true meaning of strength, I wonder...?",
        "saguaro": "Please, relax and unwind. Pay me no mind.",
        "dendra": "Osu, new kid! Getting your training in?",
        "miriam": "Tired? Lie down for a bit - I'll patch your team up!",
        "clavell": "Do go wherever your heart takes you. My door is always open."}


def S(room, need, lines, gift=None, ask=None, take=None, heal=False, mon=None):
    """One step: where, what starts it, the lines (ask: (question, choices, right or None, [reply per choice])
    after the first half; split at the "|" line), the gift."""
    return {"room": room, "need": need, "lines": lines, "gift": gift or {}, "ask": ask, "take": take, "heal": heal,
            "mon": mon}


STORIES = {
    "tyme": [
        S("director", ("lessons", "math", 1),
          ["Ms. Tyme: Oh, my - it's you! No questions about class? Then you won't mind a little quiz.", "|",
           "Ms. Tyme: Ask me in class or out of it - I always have time for numbers!"],
          ask=("Rock moves are strong against Flying types. What happens to a Rock move's damage on a Flying type?",
               ["It stays the same", "It's doubled", "It's multiplied by 100"], 1,
               ["Not quite - it's doubled! But thank you for trying.", "That's right - it's doubled!",
                "Oh, my! Only doubled, I'm afraid."])),
        S("entrance", ("lessons", "math", 3),
          ["Ms. Tyme: Ah, it's you. Forgive me - were you watching me from over there just now?",
           "Ms. Tyme: Lately I feel eyes on me wherever I go. My sister says it's no ghost - and she would know!",
           "Ms. Tyme: Perhaps it's a shy student, waiting to ask a question. How strange..."]),
        S("cafeteria", ("lessons", "math", 4),
          ["Ms. Tyme: Oh! You startled me! I'm not here for the food, I promise.",
           "Ms. Tyme: I felt that gaze in the hall again, so I ducked in here - the cafeteria has only one way in.",
           "Ms. Tyme: Ah! That girl who just came in... I've seen her many times. Next time, I'll speak to her myself!"]),
        S("schoolyard", ("final", "math"),
          ["Ms. Tyme: Shh! Keep watch with me - I've set a little ambush for the girl who keeps staring!",
           "Ms. Tyme: ...There she is! You've been watching me, haven't you? Is there something you wanted to ask?",
           "(The student mumbles her question, red in the face, and hurries away.)",
           "Ms. Tyme: Oh, my! Was that all? She was simply too shy to ask. I feel rather silly now!",
           "Ms. Tyme: Thank you for keeping me company. Please take these, with my thanks!"],
          gift={"ROCK_TERA_SHARD": 50}),
    ],
    "raifort": [
        S("director", ("lessons", "history", 1),
          ["Ms. Raifort: You, from Class 1-A. Your answers in my class... pique my interest.", "|",
           "Ms. Raifort: Yes. You may yet prove useful to me."],
          ask=("Tell me: which do you prefer? Things of old, or things that are new?",
               ["New things", "Old things"], None,
               ["New things! To your history teacher! Ha - you really are a curious one.",
                "Ah, the past. The potential I saw in you was real after all."])),
        S("entrance", ("lessons", "history", 4),
          ["Ms. Raifort: Curious about the rest of that old tale from class? Of course you are.",
           "Ms. Raifort: A vessel, a sword, tablets and beads... the king's castle fell after he took them. Why?",
           "Ms. Raifort: Because the four treasures were Pokemon! I am looking into it. Await my report."]),
        S("entrance", ("final", "history"),
          ["Ms. Raifort: The time has come! The four Pokemon of ruin - they exist!",
           "Ms. Raifort: Sealed in four shrines, each kept shut by eight stakes driven into the ground nearby.",
           "Ms. Raifort: Pull a shrine's stakes, and its Pokemon is free... Find them for me, if you dare."]),
        S("entrance", ("ruin",),
          ["Ms. Raifort: All four treasures of ruin, caught by you. I never thought you'd go so far.",
           "Ms. Raifort: I dreamed of finding them myself... but perhaps it took a pure heart. Keep them, for now.",
           "Ms. Raifort: And take this, as my thanks."],
          gift={"TM140": 1}),
    ],
    "salvatore": [
        S("director", ("lessons", "languages", 1),
          ["Mr. Salvatore: You came all the way to the Staff Room to see me? Tres bien!",
           "Mr. Salvatore: If anything troubles you, in class or out, come tell your friend Salvatore!"]),
        S("schoolyard", ("lessons", "languages", 3),
          ["Mr. Salvatore: Help! This Pawmi can barely stand! What do I do?!",
           "Mr. Salvatore: A Potion! Do you have one? ...Potion power, go!",
           "Mr. Salvatore: Phew - it's perking up. It's wild, but I can't leave it alone. I'll look after it!"],
          take={"POTION": 1}),
        S("lab", ("lessons", "languages", 4),
          ["Mr. Salvatore: Look how much better Pawmi is - thanks to you!",
           "Mr. Salvatore: But it never makes a sound. A wild Pokemon chased it here; maybe it's still frightened."]),
        S("director", ("final", "languages"),
          ["Mr. Salvatore: Pawmi's as healthy as can be! But it's so quiet... a wild Pokemon needs its voice.", "|",
           "Mr. Salvatore: Then it's decided - Pawmi stays with me! And there's someone I'd like you to look after...",
           "Mr. Salvatore: This Meowth from Galar was in my care. I think it'll be happiest travelling with you!"],
          ask=("Where do you think Pawmi belongs?", ["Here, at the Academy", "With you, Mr. Salvatore"], None,
               ["Here? With all of us? Oui!", "With me?! I didn't expect to hear mon nom!"]),
          mon=(52, "galarian")),
    ],
    "hassel": [
        S("art", ("lessons", "art", 1),
          ["Mr. Hassel: Ah, you. Do you find my class difficult? I hope not.",
           "Mr. Hassel: You chose the Gyms for your Treasure Hunt - you must enjoy battles. One grows strong at what one loves.",
           "Mr. Hassel: Forgive me. I find myself pondering the nature of strength these days..."]),
        S("schoolyard", ("lessons", "art", 3),
          ["Mr. Hassel: I come out here to watch the young ones. Their energy makes an old man feel alive.",
           "Mr. Hassel: ...You! I've told you not to bother me here at the Academy.",
           "Mr. Hassel: Excuse me - something important has come up. We'll talk elsewhere."]),
        S("entrance", ("lessons", "art", 4),
          ["Mr. Hassel: Ah - forgive me for leaving so suddenly in the schoolyard.",
           "Mr. Hassel: That was a Dragon Tamer, and family. My family trains Dragon types, and I was to lead it.",
           "Mr. Hassel: Instead, I ran off to make music - and became an art teacher! Now they want me home."]),
        S("art", ("final", "art"),
          ["Mr. Hassel: You always appear at the crucial moment. I have made up my mind.",
           "Mr. Hassel: I will keep teaching here! Look at this room - young talent growing freely. That's my priority.",
           "Mr. Hassel: Your words gave me strength. Please, take this - a small part of my thanks."],
          gift={"DRAGON_TERA_SHARD": 50}),
    ],
    "saguaro": [
        S("home_ec", ("lessons", "home_ec", 1),
          ["Mr. Saguaro: Welcome to the Home Economics room - my very own castle.",
           "Mr. Saguaro: Students come here to rest and share gossip. You come up quite often, I must say."]),
        S("cafeteria", ("lessons", "home_ec", 3),
          ["Mr. Saguaro: Here to eat as well? I am surveying the cafeteria's nutrition. Purely professional.",
           "Mr. Saguaro: The Peanut Butter Sandwich interests me. It is sweet... Ahem. One Five-Alarm Sandwich, please."]),
        S("director", ("lessons", "home_ec", 4),
          ["Mr. Saguaro: Master or Miss Student. I must ask - quietly - for your help.",
           "Mr. Saguaro: There is said to be an incredibly sweet condiment in Paldea. I must taste it.",
           "Mr. Saguaro: But I cannot search for it myself. The students' image of me would crumble."]),
        S("home_ec", ("final", "home_ec"),
          ["Mr. Saguaro: I have its name: Herba Mystica. If your Treasure Hunt finds one, I'd be grateful to share it."]),
        S("home_ec", ("item", "HERBA_MYSTICA"),
          ["Mr. Saguaro: Is that... a Herba Mystica? May I? I must make something at once!",
           "Mr. Saguaro: Ahh... SO SWEET! Like Honey times a hundred! ...You saw nothing.",
           "Mr. Saguaro: ...You think a sweet tooth is cool? Perhaps I needn't hide it after all. Thank you. Take this."],
          take={"HERBA_MYSTICA": 1}, gift={"SLOWPOKE_CUP": 1}),
    ],
    "dendra": [
        S("schoolyard", ("lessons", "battle", 1),
          ["Ms. Dendra: Osu, new kid! Out here for some training? Let's run a few laps together!",
           "Ms. Dendra: Phew! You've got good legs! Training makes a body hungry - take some of my snacks!"],
          gift={"POTION": 2}),
        S("home_ec", ("lessons", "battle", 3),
          ["Ms. Dendra: Osu, new kid! What a coincidence! ...Fine, I'm here for intensive sandwich training.",
           "Ms. Dendra: Try this! Prosciutto, bacon and chorizo! ...Too much meat? Back to training!"]),
        S("infirmary", ("lessons", "battle", 4),
          ["Ms. Dendra: Great timing, new kid! Nurse Miriam won't try my sandwich!",
           "Nurse Miriam: The last one was meat with meat for bread! ...Fine. One bite. ...It's not bad?",
           "Ms. Dendra: My training paid off! Woo-hoo!"]),
        S("store", ("final", "battle"),
          ["Ms. Dendra: Osu, new kid! I'm checking the store's sandwiches - great taste, great balance!",
           "Ms. Dendra: I reached my goal, so I'm taking a break from making them. Thanks for helping me train!",
           "Ms. Dendra: Here - fuel for your muscles!"],
          gift={"PROTEIN": 10}),
    ],
    "miriam": [
        S("infirmary", ("badges", 0),
          ["Nurse Miriam: Come on in! Everyone's welcome in the nurse's office!",
           "Nurse Miriam: You're the new student everyone's talking about! Come tell me about your Treasure Hunt!"],
          heal=True),
        S("infirmary", ("badges", 3),
          ["Nurse Miriam: Hey, you've toughened up! Tell me everything you've been up to.",
           "Nurse Miriam: You kids try something new every day. I always wanted to be a teacher... but I'm just the nurse."],
          heal=True),
        S("entrance", ("badges", 5),
          ["Nurse Miriam: Oh, hey! Your Pokemon look scraped up - here, a little first aid.",
           "Nurse Miriam: Me, out of the office? I'm studying. I'm taking the health teacher exam one more time!"],
          heal=True),
        S("infirmary", ("badges", 7),
          ["Nurse Miriam: Guess what? I passed the health teacher exam!",
           "Nurse Miriam: Watching you push yourself on your Treasure Hunt gave me the push to try again. Thank you!",
           "Nurse Miriam: No room for new classes this year, so I'm still Nurse Miriam for now. Here - for your team!"],
          heal=True, gift={"MAX_REVIVE": 10}),
    ],
    "clavell": [
        S("director", ("flag", "pd_treasure_hunt"),
          ["Director Clavell: Why, hello! I trust your Treasure Hunt is full of adventures?",
           "Director Clavell: There is no set course, remember. Follow your heart, and you shall do splendidly.",
           "Director Clavell: As it happens, I could use your expertise. I overheard a word I cannot make sense of. Slang, I believe.", "|",
           "Director Clavell: The words young people use are often beyond me. But each one I learn brings me a little closer to my students.",
           "Director Clavell: You have my sincere thanks."],
          ask=("Tell me - what does 'cheugy' mean?",
               ["Something super cool", "Outdated and uncool", "A really chewy gumball"], None,
               ["I see! So I might say, 'Today's lesson was the cheugiest!' Is that right?",
                "Ah... I believe I understand. Not a word one hopes to hear about oneself.",
                "A gumball? Then I simply must try one of these 'cheugies' for myself."])),
        S("director", ("stars", 2),
          ["Director Clavell: Ah, how kind of you to stop by. Travel is a fine teacher, but it is good to see you on school grounds.",
           "Director Clavell: There is something I have been meaning to ask you.", "|",
           "Director Clavell: We are truly blessed in our staff. No one is more devoted to our students than they are.",
           "Director Clavell: Thank you for sharing your thoughts with me."],
          ask=("Which member of our faculty has made the best impression on you?",
               ["Mr. Jacq", "Ms. Tyme", "Ms. Raifort", "Mr. Salvatore", "Ms. Dendra", "Mr. Hassel", "Mr. Saguaro", "Nurse Miriam", "Director Clavell"],
               None,
               ["Oho, Mr. Jacq! A most earnest and hardworking fellow.", "Oho, Ms. Tyme! As warm as she is clever with numbers.",
                "Oho, Ms. Raifort! Extremely... particular in her interests.", "Oho, Mr. Salvatore! He has never met a stranger, that one.",
                "Oho, Ms. Dendra! Such energy. I am tired just watching her.", "Oho, Mr. Hassel! A passionate soul. Do keep a handkerchief ready.",
                "Oho, Mr. Saguaro! A calm and steady hand.", "Oho, Nurse Miriam! A kind and gentle soul.",
                "M-me?! I suspect you are being diplomatic... but if you mean it, I am most happy to hear it."])),
        S("director", ("stars", 4),
          ["Director Clavell: Thank you for coming. A good friend of mine has been telling me of your exploits.",
           "Director Clavell: Who? Ha ha... I shall leave that to your imagination.",
           "Director Clavell: Now, there is another matter on which I would value your opinion.", "|",
           "Director Clavell: Could the pompadour have had its day, then? Perhaps I ought to change my wig...",
           "Director Clavell: Ah. That is to say... never mind! Most enlightening. Thank you."],
          ask=("What sort of gentleman's hairstyle do the young consider cool these days?",
               ["Short styles", "Two-block cuts", "Bowl cuts", "Long locks", "Giant pompadours"], None,
               ["Is that so? I suppose I have seen a few of our students wearing theirs short.",
                "Is that so? Yes, I do believe I have seen that one in the halls.",
                "Is that so? How reassuring. I wore one myself, once.",
                "Is that so? I suppose I have seen a few of our students with long hair.",
                "Oho! I suspected as much! Though I can't recall any of our students wearing one..."])),
        S("director", ("flag", "starfall_street_complete"),
          ["Director Clavell: Thank you again for your outstanding work on Operation Starfall.",
           "Director Clavell: I cannot tell you how relieved I am that we could help Miss Penny. She is grateful to you as well, I know.",
           "Director Clavell: I have one more request. It is a delicate one.", "|",
           "Director Clavell: I am truly glad to have you as one of my students. Please accept this small token of my appreciation.",
           "Director Clavell: May you always stay just as you are now."],
          ask=("Would you go on being a good friend to Miss Penny?",
               ["You bet!", "Of course - we're best buds!"], None,
               ["Splendid. I had hoped you would say so.", "Best buds! How wonderful. I am delighted to hear it."]),
          gift={"BIG_NUGGET": 1}),
    ],
}
ORDER = list(STORIES)
RUIN_FLAG = "pd_ruin_legends_caught"
STARS = ("pd_giacomo", "pd_mela", "pd_atticus", "pd_ortega", "pd_eri")


def done(story):
    k = story.story_flags.get(FLAG)
    if not isinstance(k, dict):
        k = story.story_flags[FLAG] = {}
    return k


def met(story, need):
    kind = need[0]
    if kind == "lessons":
        from src.world import paldea_classes
        return int(paldea_classes.kept(story).get(need[1], 0) or 0) >= need[2]
    if kind == "final":
        from src.world import paldea_classes
        return bool(paldea_classes.kept(story).get(need[1] + "_fin"))
    if kind == "badges":
        return len((getattr(story, "badges", None) or {}).get("PALDEA", []) or []) >= need[1]
    if kind == "flag":
        return bool(story.story_flags.get(need[1]))
    if kind == "stars":   # (Team Star's bosses beaten)
        return sum(1 for f in STARS if story.story_flags.get(f)) >= need[1]
    if kind == "ruin":
        return bool(story.story_flags.get(RUIN_FLAG))
    if kind == "item":
        if need[1] == "HERBA_MYSTICA":   # (any flavour: Scarlet's five, G9 12-15 - src/world/paldea_sandwich.py)
            from src.world import paldea_sandwich
            return story.inventory.get(need[1], 0) > 0 or bool(paldea_sandwich.herbs_owned(story))
        return story.inventory.get(need[1], 0) > 0
    return False


def step_now(story, who):
    """The teacher's next step, if it has started (its need met); else None."""
    n = int(done(story).get(who, 0) or 0)
    steps = STORIES[who]
    if n < len(steps) and met(story, steps[n]["need"]):
        return steps[n]
    return None


def _clavell_busy(story, s):
    """The main story has him standing elsewhere in his office (or out of it): no talk now."""
    f = story.story_flags
    if not f.get("pd_treasure_hunt") or (f.get("pd_zero_home") and not f.get("beat_paldea_champion")) or (
            f.get("pd_star_gather") and not f.get("pd_star_office")):
        return True
    return bool(s is None and f.get("beat_paldea_champion") and not f.get("pd_other_starters"))   # (the Gym inspections: his own lines)


def where(story, who):
    s = step_now(story, who)
    if who == "clavell" and _clavell_busy(story, s):
        return None
    return s["room"] if s else HOME[who]


def rooms_of(who):
    return sorted({HOME[who]} | {s["room"] for s in STORIES[who]})


def condition(story, arg):
    """"world:paldea_teachers:<who>:<room>": that teacher stands in that room now ("ready:<who>:<room>": with something new
    to say - the Journal's way-points; J14 12-15)."""
    if str(arg).startswith("ready:"):
        arg = str(arg)[6:]
        if not step_now(story, arg.partition(":")[0]):
            return False
    who, _, room = str(arg).partition(":")
    return who in STORIES and where(story, who) == room


def _give_mon(game, pid, form):
    """A gift in its regional form (story_events.gift_pokemon makes the plain one): party, or the PC when it's full."""
    from src.pokemon.data import Pokemon
    from src.world import levels
    story = game.story_manager
    mon = Pokemon(game.loader.fetch_specific(int(pid), form=form or "normal"), game.assets, size_mult=2.5).max_ivs()
    mon.caught_region = story.get_current_region()
    levels.set_wild(game, mon, story.current_area_key)
    if len(story.player_team) < 6:
        story.player_team.append(mon)
        where = "joined your team"
    else:
        slot = next((i for i, p in enumerate(story.pc_pokemon) if p is None), None)
        if slot is None:
            story.pc_pokemon.append(mon)
        else:
            story.pc_pokemon[slot] = mon
        where = "was sent to the PC"
    game.data.mark_seen(mon.id)
    game.data.add_pokemon(mon)
    return f"{mon.name.upper()} {where}!"


def play(state, who):
    """Talking to a teacher: their next step, or a word if none has started."""
    from src.states.overworld.common import _say_then, _give_items
    game = state.game
    story = game.story_manager
    s = step_now(story, who)
    if s is None:
        if who == "miriam":
            from src.states.overworld.area_transition import heal_team
            heal_team(game)
        return _say_then(state, ["%s: %s" % (NAMES[who], IDLE[who])], lambda: None)
    if s.get("take"):
        for k, n in s["take"].items():
            if k == "POTION" and story.inventory.get(k, 0) <= 0:
                continue   # (no Potion of yours: he finds one himself)
            if k == "HERBA_MYSTICA" and story.inventory.get(k, 0) <= 0:   # (one of the five flavours, G9)
                from src.world import paldea_sandwich
                paldea_sandwich.take_a_herb(story)
                continue
            story.inventory[k] = max(0, story.inventory.get(k, 0) - n)
    lines = list(s["lines"])
    cut = lines.index("|") if "|" in lines else len(lines)
    first, rest = lines[:cut], lines[cut + 1:]

    def finish(reply=None):
        out = ([reply] if reply else []) + rest
        if s.get("heal"):
            from src.states.overworld.area_transition import heal_team
            heal_team(game)
            out.append("Your Pokemon were healed.")
        _give_items(game, story, {"gift_item": s["gift"]}, out)
        if s.get("mon"):
            out.append(_give_mon(game, *s["mon"]))
        done(story)[who] = int(done(story).get(who, 0) or 0) + 1
        _say_then(state, out, lambda: None)

    if not s.get("ask"):
        return _say_then(state, first, finish)
    q, choices, right, replies = s["ask"]

    def chose(v):
        game.change_state(state)
        v = 0 if v is None else v
        finish("%s: %s" % (NAMES[who], replies[v]))
    from src.states.systems.pick_list import PickListState
    _say_then(state, first + ["%s: %s" % (NAMES[who], q)], lambda: game.change_state(
        PickListState(game, state, "YOUR ANSWER", [(c, j) for j, c in enumerate(choices)], chose)))


def event(state, ev, lines, show):
    if ev.get("teacher") in STORIES:
        play(state, ev["teacher"])
        return True
    return False
