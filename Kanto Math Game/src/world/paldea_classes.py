"""The Academy's classes (Paldea gap G6, 12-15): seven subjects, each six lessons, a midterm after the third and a final
after the sixth, as in Scarlet (Serebii's "Academy Classes" page; Bulbapedia's teachers' Quotes pages for each lesson's
topic). You sign up at the Entrance Hall's front desk; the class is held in the Homeroom, the teacher walking up to the
front (a scene: dev/builders/town_maps/paldea.py), then the lesson runs here: the teacher's talk and its question, and in
Ms. Tyme's Math a worked sum of your own on top. The exams are five questions: 3 right passes the midterm, 4 the final
(Serebii). Passing: 5 Exp. Candy S for a midterm, 5 Exp. Candy M for a final, and 5 Exp. Candy L once every class and exam
is cleared (Bulbapedia's Naranja Academy items). Later lessons open with Gym badges, as Scarlet's do (when: ours).

The lessons' words are ours, retelling each class's topic; the questions are Scarlet's, reworded where the original
needs the Switch (its buttons, a Pikachu cry to listen to) or Scarlet's own words to ask.

story_flags["pd_classes"] = {subject: lessons done (0-6), subject + "_mid": True, subject + "_fin": True}
story_flags["pd_class_now"] = the subject whose class you're on your way to (the Homeroom's scene reads it)."""
import random

FLAG, NOW, ALL_DONE = "pd_classes", "pd_class_now", "pd_classes_all"
# Lesson n opens with this many Gym badges (ours: Scarlet opens more classes as you beat more Gyms).
BADGES_FOR = {1: 0, 2: 0, 3: 1, 4: 3, 5: 4, 6: 5}
MID_PASS, FIN_PASS = 3, 4

# subject: (teacher, sheet, title)
SUBJECTS = {
    "math": ("Ms. Tyme", "pd_tyme.png", "Math"),
    "biology": ("Mr. Jacq", "g5_jacq.png", "Biology"),
    "history": ("Ms. Raifort", "pd_raifort.png", "History"),
    "languages": ("Mr. Salvatore", "pd_salvatore.png", "Languages"),
    "art": ("Mr. Hassel", "pd_hassel.png", "Art"),
    "home_ec": ("Mr. Saguaro", "pd_saguaro.png", "Home Economics"),
    "battle": ("Ms. Dendra", "g5_dendra.png", "Battle Studies"),
}
ORDER = list(SUBJECTS)


def Q(question, choices, right, why=""):
    return {"q": question, "choices": list(choices), "right": right, "why": why}


# Each lesson: (the teacher's talk, its question). Ours in words; Scarlet's in topic.
LESSONS = {
    "math": [
        (["Today: numbers in battle! A move hits a Pokemon weak to its type for double damage, and one that resists it for half."],
         Q("Water is strong against Fire. If Water Gun hits a Fire-type Pokemon, what happens to its damage?",
           ["It's halved", "It stays the same", "It's doubled"], 2, "Super effective: the damage is doubled!")),
        (["Let's go shopping! Poke Balls are $200 each - and buy ten of one kind, and the Mart adds a Premier Ball for free."],
         Q("With $2,000, buying as many $200 Poke Balls as you can, how many balls do you walk out with?",
           ["Nine", "Ten", "Eleven"], 2, "Ten bought, plus a free Premier Ball: eleven!")),
        (["Luck can be counted too. A critical hit does one and a half times the damage. Next class: the midterm!"],
         Q("About how often does an attack land a critical hit?", ["About 1 in 100", "About 4 in 100", "About 12 in 100"], 1,
           "1 in 24 - about 4 percent. Stone Edge and Shadow Claw land one about 12 percent of the time.")),
        (["Stat stages: each one up adds half again to the damage. Swords Dance raises Attack two stages at once."],
         Q("After two Swords Dances (four stages up), how much damage do its physical moves do?",
           ["Double", "Triple", "Quadruple"], 1, "Four halves on top of the whole: 100% + 200% = triple.")),
        (["Probability! A move's accuracy is its chance to hit. Hypnosis, at 60, misses 40 times in 100."],
         Q("Surf (power 90, accuracy 100) or Hydro Pump (power 110, accuracy 80): which would you use?",
           ["Surf", "Hydro Pump", "It depends on the battle"], None, "There's no wrong answer - it's a matter of taste!")),
        (["Last lesson! A Pokemon using a move of its own type gets one and a half times the power. Next class: the final!"],
         Q("A power 100 move from a Pokemon of its type hits a foe weak to it. What is its power now?",
           ["150", "200", "300"], 2, "x1.5 for its own type, then x2: 300!")),
    ],
    "biology": [
        (["Welcome to Biology! Pokemon live all over Paldea - fields, caves, lakes, even the sky."],
         Q("Where in Paldea won't you meet wild Pokemon?", ["In tall grass", "In the water", "Inside buildings"], 2)),
        (["Where do new Pokemon come from? Pokemon Eggs! Keep one with you, and walking around warms it up until it hatches."],
         Q("What's an effective way to warm up a Pokemon Egg?", ["Going to sleep", "Walking around", "Battling"], 1)),
        (["Catching! A Pokemon that's weak, asleep or paralysed, or that you surprise from behind, is easier to catch."],
         Q("Which of these does NOT make a Pokemon easier to catch?",
           ["Giving it a Berry", "Surprising it from behind", "Inflicting it with a status condition", "Using a fitting Poke Ball"], 0)),
        (["Evolution! An Everstone stops a Pokemon evolving as it levels - but an evolution stone still works on it."],
         Q("A Pokemon holding an Everstone is given a Fire Stone it can use. Does it evolve?", ["Yes, it does", "No, it doesn't"], 0)),
        (["Shiny Pokemon have different colours, and they're very rare. Next class: the midterm. ...Ahem, I mean the final!"],
         Q("About how rare is a Shiny Pokemon?", ["1 in 400", "1 in 4,000", "1 in 40,000"], 1, "About 1 in 4,000 - keep your eyes open!")),
        (["Some Pokemon change forms. Oricorio's form depends on the nectar it drinks."],
         Q("How many forms does Oricorio have?", ["Two", "Three", "Four"], 2)),
    ],
    "history": [
        (["Paldea's heart is a vast crater, so deep no one has reached the bottom - well, almost no one."],
         Q("What is the huge formation in the centre of Paldea called?",
           ["The Great Crater of Paldea", "The Centre of Paldea", "The Paldean Valley Floor"], 0)),
        (["For centuries, people told stories of what lay at the bottom of the crater."],
         Q("What was long believed to rest in the depths of Area Zero?", ["A mysterious Pokemon", "A school", "Treasure"], 2)),
        (["The Paldean Empire ruled this land long ago, and this Academy is one of its oldest buildings."],
         Q("How long ago was this Academy built?", ["805 years ago", "806 years ago", "807 years ago"], 0)),
        (["The crater's inside has a name all its own - you'll hear it again, I promise."],
         Q("What is the area within the Great Crater of Paldea called?", ["The Core Area", "Area Zero", "The Crater Area"], 1)),
        (["An old Paldean tale tells of four treasures, sealed away for causing ruin."],
         Q("Which of these was NOT one of the four treasures in the tale?", ["A vessel", "A folding fan", "A set of tablets", "A set of beads"], 1)),
        (["An expedition once went into Area Zero, and one of its members wrote down everything it did."],
         Q("Which member of the Area Zero expedition wrote its record?", ["Leif", "Thief", "Heath"], 2)),
    ],
    "languages": [
        (["Bonjour, my friends! Words in many languages can mean just the same thing."],
         Q("Gracias, merci, xiexie and arigato all mean the same. What?", ["Thank you", "Good-bye", "Good night"], 0)),
        (["Food is the best teacher of words! In French, something tasty is 'delicieux'."],
         Q("Which of these means 'delicious'?", ["Au revoir", "Delicieux", "Nihao"], 1)),
        (["Before any language: a kind word first. That's how talking to someone starts well."],
         Q("What is the first step to talking smoothly with someone?", ["Compliment them", "Get mad at them", "Bury them in flattery"], 0)),
        (["'Je t'aime', 'Ich liebe dich', 'Te amo' - three ways to say the same warm thing."],
         Q("What do 'Je t'aime' and 'Ich liebe dich' mean?", ["Time to eat", "I love you", "I'm going home"], 1)),
        (["Greetings! In Chinese, you say hello with 'nihao'."],
         Q("What does 'nihao' mean?", ["Hello", "Thank you", "Delicious"], 0)),
        (["Our last lesson - and a little test of the most important word of all: my name!"],
         Q("What is your beloved teacher's name?", ["Theodore", "Leonore", "Salvatore", "Salvador"], 2)),
    ],
    "art": [
        (["Terastallizing crowns a Pokemon with a gleaming gem. Art is all around us!"],
         Q("What is the gem that glows over a Terastallized Pokemon's head called?", ["Tera Jewel", "Tera Rock", "Tera Stone"], 0)),
        (["Each Tera Jewel's shape shows its type. Look closely at the next one you see."],
         Q("A Tera Jewel shaped like flowers shows which type?", ["Grass", "Fire", "Water"], 0)),
        (["Nature's art: snowflakes, for one, share a shape. Next class: the midterm."],
         Q("What shape are most snowflakes?", ["Square", "Hexagon", "Octagon"], 1)),
        (["Brassius, the Artazon Gym Leader, makes art you can walk through."],
         Q("What is Brassius's famous installation called?", ["Sensitive Sunflora", "Sobbing Sunflora", "Surrendering Sunflora"], 2)),
        (["Paldea's Ten Sights - places as beautiful as any painting. Two of them are waterfalls."],
         Q("Where is the Million Volt Skyline?", ["Cabo Poco", "Levincia", "Medali"], 1)),
        (["And what makes a thing beautiful? That's the question every artist asks."],
         Q("What makes something beautiful?", ["Its shape and colour", "The eye of the beholder", "I don't know", "There's no single answer"], 3)),
    ],
    "home_ec": [
        (["Welcome to Home Economics! A good meal gives Meal Powers - and what you put in decides which."],
         Q("What decides the Meal Powers a meal gives?", ["Its fillings and condiments", "How fast you make it", "The colour of the plate"], 0)),
        (["Out in the wild with no way to heal? Keep your eyes on the ground."],
         Q("What should you look for when you can't heal your Pokemon?", ["A place with water", "A teacher", "Items on the ground"], 2)),
        (["Moves have PP. Run out on all of them and your Pokemon will flail away with Struggle."],
         Q("A Pokemon has no PP left for any move. What can it do?", ["Nothing at all", "Struggle", "Run away"], 1)),
        (["A meal is better shared. Cooking with friends makes Meal Powers stronger."],
         Q("What makes Meal Powers more effective?", ["Making food more often", "Making food with others", "Making food at home"], 1)),
        (["A tidy Pokemon is a happy Pokemon. When one gets muddy, give it a wash!"],
         Q("What should you do when your Pokemon gets dirty?", ["Clean it up", "Pat it on the head", "Nothing"], 0)),
        (["Lastly: some Berries heal. An Oran Berry held by a Pokemon is eaten when it needs it."],
         Q("Which of these Berries restores HP?", ["Pecha Berry", "Cheri Berry", "Oran Berry"], 2)),
    ],
    "battle": [
        (["Battle Studies! Defence guards against physical moves, Sp. Def against special ones."],
         Q("The higher a Pokemon's Sp. Def, the less damage it takes from what kind of attack?", ["Physical", "Special", "Terastal"], 1)),
        (["Damage comes from a move's power, its type and who uses it - never from its name!"],
         Q("Which of these has no effect on a move's damage?", ["Its type", "Its power", "Its name"], 2)),
        (["Tera Raids! A crystal's boss raises a shield; Terastallize and attack to break it. Next class: the midterm!"],
         Q("What's the best way to break a Tera Raid boss's shield?", ["Switching Pokemon", "Terastallizing and attacking", "Cheering"], 1)),
        (["Cheer in a raid! 'Go all out!' raises everyone's Attack and Sp. Atk."],
         Q("Which cheer boosts Attack and Sp. Atk in a Tera Raid?", ["Go all out!", "Go all in!", "Out we go!"], 0)),
        (["League Points buy TMs - and you get them by trading in the materials Pokemon drop."],
         Q("How do you get League Points?", ["Take on Gyms", "Trade in materials", "Hack the system"], 1)),
        (["And remember: my favourite type is the one that never gives up!"],
         Q("What is Ms. Dendra's favourite type?", ["Fighting", "Fire", "Psychic"], 0)),
    ],
}

# The exams: Scarlet's five questions each (Serebii), reworded where needed.
EXAMS = {
    "math": (
        [Q("How much damage does Water Gun do to a Fire-type Pokemon?", ["Half", "Normal", "Double"], 2),
         Q("How much damage does Razor Leaf do to a Fire-type Pokemon?", ["Half", "Normal", "Double"], 0),
         Q("With $2,000, how many $200 Poke Balls do you get (bonus included)?", ["Nine", "Ten", "Eleven"], 2),
         Q("What chance does a Pokemon usually have to land a critical hit?", ["About 1 percent", "About 4 percent", "About 12 percent"], 1),
         Q("How much damage does a critical hit deal?", ["Half as much", "One and a half times as much", "Twice as much"], 1)],
        [Q("How many $600 Great Balls can you buy with $3,000?", ["Five", "Six", "Seven"], 0),
         Q("A power 100 Water move lands a critical hit on a Grass-type. What is its power?", ["50", "75", "100"], 1),
         Q("What chance does Stone Edge have to land a critical hit?", ["About 1 percent", "About 4 percent", "About 12 percent"], 2),
         Q("After two Swords Dances, how much damage do its physical moves do?", ["Double", "Triple", "Quadruple"], 1),
         Q("A Rock-type with a Rock Tera Type Terastallizes. Its Rock moves' power is multiplied by?", ["0.5", "1.5", "2"], 2)]),
    "biology": (
        [Q("Which of your Pokemon walks along behind you?", ["The last in your party", "The first in your party", "A random one"], 1),
         Q("Where are Pokemon Eggs found in Paldea?", ["In tall grass", "In your picnic basket", "At the Pokemon Center"], 1),
         Q("What's an effective way to warm up an Egg?", ["Going to sleep", "Walking around", "Battling"], 1),
         Q("What will NOT make a Pokemon easier to catch?", ["Giving it a Berry", "Surprising it from behind", "Poisoning it", "Certain Poke Balls"], 0),
         Q("What makes it easier to catch Pokemon of higher and higher levels?", ["Certificates", "League Points", "Gym Badges"], 2)],
        [Q("How many of these make catching easier: paralysis, a Poke Toy, a Berry, a surprise from behind?", ["One", "Two", "Three", "Four"], 1),
         Q("True or false: you can only get new Pokemon by catching or trading.", ["True", "False"], 1),
         Q("Will a Fire Stone evolve a Pokemon holding an Everstone?", ["Yes, it will", "No, it won't"], 0),
         Q("What are the odds of meeting a Shiny Pokemon?", ["1 in 2,000", "1 in 4,000", "1 in 6,000"], 1),
         Q("True or false: Oricorio has three forms.", ["True", "False"], 1)]),
    "history": (
        [Q("What is the formation in the centre of Paldea called?", ["The Great Crater of Paldea", "The Centre of Paldea", "The Paldean Valley Floor"], 0),
         Q("What was long believed to rest in the depths of Area Zero?", ["A mysterious Pokemon", "A school", "Treasure"], 2),
         Q("How long ago did the Paldean Empire begin to rule?", ["About 1,000 years ago", "About 2,000 years ago", "About 3,000 years ago"], 1),
         Q("How many years ago was this Academy built?", ["805", "806", "807"], 0),
         Q("Those seeking ______ need look no further than the oranges of Paldea.", ["Power", "Courage", "Knowledge"], 2)],
        [Q("What is the area within the Great Crater called?", ["The Core Area", "Area Zero", "The Crater Area"], 1),
         Q("How many years ago was this Academy founded?", ["805", "806", "807"], 0),
         Q("Which was not one of the tale's four treasures?", ["A vessel", "A folding fan", "A set of tablets", "A set of beads"], 1),
         Q("Which expedition member wrote its record?", ["Leif", "Thief", "Heath"], 2),
         Q("How many years ago did Professor Sada invent Tera Orbs?", ["20", "15", "10"], 2)]),
    "languages": (
        [Q("Gracias, arigato, merci and xiexie all mean what?", ["Thank you", "Good-bye", "Good night"], 0),
         Q("Which of these means 'delicious'?", ["Au revoir", "Delicieux", "Nihao"], 1),
         Q("Which of these phrases doesn't belong?", ["Ich liebe dich", "Je t'aime", "Te amo", "Time to eat"], 3),
         Q("What is the first step to smooth communication?", ["Compliment them", "Get mad at them", "Bury them in flattery"], 0),
         Q("What is your beloved teacher's name?", ["Theodore", "Leonore", "Salvatore", "Salvador"], 2)],
        [Q("Which of these means 'delicious'?", ["Gracias", "Delicieux", "Merci"], 1),
         Q("What do 'Je t'aime' and 'Ich liebe dich' mean?", ["Time to eat", "I love you", "I'm going home"], 1),
         Q("Which of these means 'good-bye'?", ["Au revoir", "Merci", "Delicieux"], 0),
         Q("What does 'nihao' mean?", ["Hello", "Thank you", "Delicious"], 0),
         Q("What is your beloved teacher's name?", ["Amador", "Labrador", "Isadore", "Salvatore"], 3)]),
    "art": (
        [Q("What is the gem over a Terastallized Pokemon's head called?", ["Tera Jewel", "Tera Rock", "Tera Stone"], 0),
         Q("A Tera Jewel shaped like flowers represents which type?", ["Grass", "Fire", "Water"], 0),
         Q("What shape are most snowflakes?", ["Square", "Hexagon", "Octagon"], 1),
         Q("Where is the eatery that changes a Pokemon's Tera Type?", ["Cabo Poco", "Levincia", "Medali"], 2),
         Q("What makes something beautiful?", ["Its shape and colour", "The eye of the beholder", "I don't know", "There's no single answer"], 3)],
        [Q("What is the restaurant that changes Tera Types called?", ["The Treasury", "The Treasure Eatery", "The Treasure Trove"], 1),
         Q("What is Brassius's signature art installation?", ["Sensitive Sunflora", "Sobbing Sunflora", "Surrendering Sunflora"], 2),
         Q("How many waterfalls are among the Ten Sights of Paldea?", ["Two", "Three", "Four"], 0),
         Q("Where is the Million Volt Skyline?", ["Cabo Poco", "Levincia", "Medali"], 1),
         Q("True or false: a Pokemon's marks are there when you meet it, and none can be added later.", ["True", "False"], 1)]),
    "home_ec": (
        [Q("Which is NOT an effect of a picnic meal?", ["Restoring HP", "Curing poison", "Raising Speed", "Meal Powers"], 2),
         Q("What decides the Meal Powers a meal gives?", ["Fillings and condiments", "How many eat it", "The utensils' colour"], 0),
         Q("Which of these Berries restores HP?", ["Pecha Berry", "Cheri Berry", "Oran Berry"], 2),
         Q("True or false: a Pokemon holding an Oran Berry eats it by itself when it needs to.", ["True", "False"], 0),
         Q("True or false: a Pokemon out of PP for every move can only sit there.", ["True", "False"], 1)],
        [Q("Which Meal Power makes Shiny Pokemon easier to find?", ["Sparkling Power", "Encounter Power", "Catching Power"], 0),
         Q("Which is NOT an effect of Egg Power?", ["Eggs hatch faster", "Stronger Pokemon hatch", "Eggs are easier to find"], 1),
         Q("A simple way to make Meal Powers more effective?", ["Make food more often", "Make food at home", "Make food with others"], 2),
         Q("What should you do when your Pokemon get dirty?", ["Pokemon Wash", "Pokemon Dash", "Pokemon Wish"], 0),
         Q("Academy rules: must your uniform match the season?", ["Yes, it must", "It doesn't matter"], 1)]),
    "battle": (
        [Q("The higher a Pokemon's Sp. Def, the less damage it takes from ____ attacks.", ["Physical", "Special", "Terastal"], 1),
         Q("Which has no effect on a move's damage?", ["The move's type", "The move's power", "The move's name"], 2),
         Q("How many Trainers make up a Tera Raid team?", ["Three", "Four", "Eight"], 1),
         Q("What's an effective way to break a Tera Shield?", ["Switching Pokemon", "Terastallizing and attacking", "Cheering"], 1),
         Q("What is Ms. Dendra's favourite type?", ["Fighting", "Fire", "Psychic"], 0)],
        [Q("Which cheer boosts Attack and Sp. Atk for all allies in a Tera Raid?", ["Go all out!", "Go all in!", "Out we go!"], 0),
         Q("What are the battles your Pokemon fight on their own out in the field called?", ["You-Can-Do-It Battles", "Auto Fights", "Auto Battles"], 2),
         Q("How should you get League Points?", ["Take on Gyms", "Trade in materials", "Hack the system"], 1),
         Q("Under Flat Rules, high-level Pokemon are adjusted to what level?", ["Lv. 50", "Lv. 60", "Lv. 100"], 0),
         Q("True or false: Normal Rules allow two of the same species and the same held item.", ["True", "False"], 0)]),
}


# ------------------------------------------------------------------------------------------- progress
def kept(story):
    k = story.story_flags.get(FLAG)
    if not isinstance(k, dict):
        k = story.story_flags[FLAG] = {}
    return k


def badges(story):
    return len((getattr(story, "badges", None) or {}).get("PALDEA", []) or [])


def next_step(story, subject):
    """What's next in a subject: ("lesson", n), ("midterm", 0), ("final", 0), ("locked", n) or ("done", 0)."""
    k = kept(story)
    n = int(k.get(subject, 0) or 0)
    if n >= 3 and not k.get(subject + "_mid"):
        return "midterm", 0
    if n >= 6:
        return ("done", 0) if k.get(subject + "_fin") else ("final", 0)
    lesson = n + 1
    if badges(story) < BADGES_FOR[lesson]:
        return "locked", lesson
    return "lesson", lesson


def condition(story, arg):
    """"world:paldea_classes:<subject>": you're on your way to that subject's class."""
    return story.story_flags.get(NOW) == arg


def all_done(story):
    k = kept(story)
    return all(k.get(s + "_fin") for s in ORDER)


# ------------------------------------------------------------------------------------------- the maths (Ms. Tyme)
def sum_for(lesson, rng=random):
    """A worked sum on the lesson's topic -> (question, choices, right index). Our own: the maths game's part."""
    if lesson == 2:
        price, n = rng.choice([(200, 0), (600, 0), (800, 0), (300, 0)])[0], rng.randint(3, 9)
        right = price * n
        q = f"Your own sum: {n} items at ${price} each. How much do they cost?"
    elif lesson in (1, 6):
        power = rng.choice([40, 60, 80, 90, 100, 120])
        right = power * 2 if lesson == 1 else power * 3
        q = (f"Your own sum: a power {power} move hits a Pokemon weak to it. What is its power now?" if lesson == 1 else
             f"Your own sum: a power {power} move, from a Pokemon of its type, hits a foe weak to it. Its power now?")
    elif lesson == 3:
        dmg = rng.choice([20, 40, 60, 80, 100])
        right = dmg * 3 // 2
        q = f"Your own sum: an attack would do {dmg} damage. As a critical hit, how much does it do?"
    elif lesson == 4:
        dmg = rng.choice([30, 40, 50, 60])
        right = dmg * 2
        q = f"Your own sum: after one Swords Dance (double damage), a {dmg}-damage attack does how much?"
    else:
        uses = rng.choice([10, 20, 50, 100])
        right = uses * 80 // 100
        q = f"Your own sum: Hydro Pump hits 80 times in 100. Used {uses} times, how many hits would you expect?"
    wrong = sorted({right + d for d in (-right // 4 or -1, right // 3 or 1, right // 2 or 2)} - {right})[:2]
    choices = [right] + wrong
    rng.shuffle(choices)
    return q, [str(c) for c in choices], choices.index(right)


# ------------------------------------------------------------------------------------------- asking
def _ask_all(state, who, questions, done, rng=random):
    """Asks each question in turn (a pick list); done(right count) at the end."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    right = [0]

    def one(i):
        if i >= len(questions):
            game.change_state(state)
            return done(right[0])
        q = questions[i]

        def answered(v):
            game.change_state(state)
            said = []
            if q["right"] is None or v == q["right"]:
                right[0] += 1
                said.append(f"{who}: " + ("That's right!" if q["right"] is not None else "A fine answer!"))
            elif v is not None:
                said.append(f"{who}: Not quite - it's \"{q['choices'][q['right']]}\".")
            if q.get("why") and q.get("lesson"):
                said.append(f"{who}: {q['why']}")
            _say_then(state, said, lambda: one(i + 1))
        _say_then(state, [f"{who}: {q['q']}"], lambda: game.change_state(
            PickListState(game, state, "QUESTION %d" % (i + 1) if len(questions) > 1 else "YOUR ANSWER",
                          [(c, j) for j, c in enumerate(q["choices"])], answered)))
    one(0)


def lesson(state, subject, rng=random):
    """The class itself (after the Homeroom's scene): the lesson, the midterm or the final."""
    from src.states.overworld.common import _say_then
    story = state.game.story_manager
    story.story_flags.pop(NOW, None)
    who, _sheet, title = SUBJECTS[subject]
    k = kept(story)
    step, n = next_step(story, subject)
    if step == "lesson":
        talk, q = LESSONS[subject][n - 1]
        qs = [dict(q, lesson=True)]
        if subject == "math":
            sq, ch, r = sum_for(n, rng)
            qs.append({"q": sq, "choices": ch, "right": r, "why": "", "lesson": True})

        def done(_right):
            k[subject] = n
            more = (["Next class is the midterm!"] if n == 3 else ["Next class is the final exam!"] if n == 6 else [])
            _say_then(state, [f"(The bell rings.) {who}: That's all for today - {title} lesson {n} of 6 done!"] + [f"{who}: {m}" for m in more], lambda: None)
        _say_then(state, [f"{who}: {line}" for line in talk], lambda: _ask_all(state, who, qs, done, rng))
        return True
    if step in ("midterm", "final"):
        mid = step == "midterm"
        qs = list(EXAMS[subject][0 if mid else 1])
        need = MID_PASS if mid else FIN_PASS

        def marked(right):
            said = [f"{who}: Time's up! Pencils down. ...You got {right} of 5 right."]
            if right >= need:
                k[subject + ("_mid" if mid else "_fin")] = True
                item = "EXP_CANDY_S" if mid else "EXP_CANDY_M"
                story.add_item(item, 5)
                said += [f"{who}: You passed the {title} {'midterm' if mid else 'final'}!", f"You received 5 Exp. Candy {'S' if mid else 'M'}!"]
                if not mid and all_done(story) and not story.story_flags.get(ALL_DONE):
                    story.story_flags[ALL_DONE] = True
                    story.add_item("EXP_CANDY_L", 5)
                    said += ["Every class and every exam passed! The front desk sends a reward: 5 Exp. Candy L!"]
            else:
                said += [f"{who}: You need {need} to pass. Review your notes and take it again - sign up at the front desk."]
            _say_then(state, said, lambda: None)
        _say_then(state, [f"{who}: It's time for the {title} {'midterm' if mid else 'final exam'}! Five questions. Good luck!"],
                  lambda: _ask_all(state, who, [dict(q) for q in qs], marked, rng))
        return True
    return False


def desk(state, lines, show):
    """The front desk: sign up for a class (and, once you're Champion, the Ace Tournament)."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    rows = []
    for s in ORDER:
        step, n = next_step(story, s)
        label = {"lesson": f"lesson {n}/6", "midterm": "midterm", "final": "final exam", "done": "all passed",
                 "locked": f"lesson {n}: {BADGES_FOR[n]} badges"}[step]
        rows.append((f"{SUBJECTS[s][2]} - {label}", s))
    if story.story_flags.get("beat_paldea_champion"):
        rows.append(("Academy Ace Tournament", "ace"))

    def chose(v):
        game.change_state(state)
        if v is None:
            return show(["Receptionist: Come back any time!"])
        if v == "ace":
            from src.world import paldea_ace
            return paldea_ace.event(state, {"desk": True, "lines": []}, [], show)
        step, n = next_step(story, v)
        who = SUBJECTS[v][0]
        if step == "done":
            return show([f"Receptionist: You've passed every {SUBJECTS[v][2]} class and exam. Well done!"])
        if step == "locked":
            return show([f"Receptionist: {SUBJECTS[v][2]} lesson {n} opens once you have {BADGES_FOR[n]} Gym badges."])
        story.story_flags[NOW] = v
        what = f"lesson {n}" if step == "lesson" else ("the midterm" if step == "midterm" else "the final exam")
        _say_then(state, [f"Receptionist: {SUBJECTS[v][2]}, {what} - {who}'s class. It's in the Homeroom. Off you go!"],
                  lambda: _to_class(state))
    _say_then(state, list(lines or []) + ["Receptionist: Welcome to the front desk! Which class would you like to take?"],
              lambda: game.change_state(PickListState(game, state, "CLASSES", rows, chose)))
    return True


SEAT = (9, 10)   # (your seat in the Homeroom: the second row, as Jacq says)


def _to_class(state):
    room = getattr(state, "npc_room", None)
    if room:
        room("homeroom", *SEAT)


def event(state, ev, lines, show):
    if ev.get("desk"):
        return desk(state, lines, show)
    if ev.get("lesson"):
        return lesson(state, ev["lesson"])
    return False
