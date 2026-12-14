"""Pokestar Studios' films (12-13, Jordan: "every film series with sequels, each as a script in our own words").

Black 2 / White 2's 11 series, 40 films (Bulbapedia's "Pokestar Studios" and its series pages: titles, plots, casts, the rental
Pokemon, the unlock rules). Each film is shot as src/states/pokestar.py plays it: your co-star's line, then you pick one of
three - the script's line (good), a wrong one (bad), an odd one (strange). The lines and endings are our own words.

Unlocks, as the game has them: a series' next film opens on a happy ending of the one before (a strange ending doesn't).
Brycen-Man opens first; its 2nd and 3rd films after the Hall of Fame; "Brycen-Man Strikes Back Harder" once every other film
has had a happy ending. Invaders, Timegate Traveler, Mystery Doors of the Magical Land and Red Fog of Terror open after
Brycen-Man's first film; Big Monster, Love and Battles and Ghost Eraser after the Hall of Fame; The Giant Woman! at Star
Level 3, Everlasting Memories at Star Level 4; Full Metal Cop once a single film takes $500 billion at the box office.
Star points as the game gives them: a happy ending +3, a sad one +1, a strange one +15; Star Levels at 20, 40, 70, 95."""

STAR_LEVELS = [0, 20, 40, 70, 95]   # (points for Star Levels 1-5)
POINTS = {"good": 3, "bad": 1, "odd": 15}
HOF = "beat_unova_champion"


def _f(key, series, n, title, costar, pic, mon, sky, intro, beats, good, bad, odd):
    return {"key": key, "series": series, "n": n, "title": title, "costar": costar, "pic": pic, "mon": mon, "sky": sky,
            "intro": intro, "beats": [{"say": s, "choices": [(g, "good"), (b, "bad"), (o, "odd")]} for s, g, b, o in beats],
            "endings": {"good": good, "bad": bad, "odd": odd}}


NIGHT, CITY, SPACE, BEACH, PARK, MAGIC, FOG, LAB, VILLAGE = (
    ((40, 30, 70), (120, 70, 140)), ((20, 30, 50), (70, 110, 140)), ((8, 8, 30), (60, 40, 110)), ((60, 120, 190), (230, 210, 160)),
    ((250, 170, 120), (250, 230, 200)), ((60, 20, 80), (180, 120, 200)), ((60, 10, 10), (150, 60, 60)), ((30, 50, 60), (150, 190, 200)),
    ((10, 10, 20), (50, 40, 80)))

FILMS = [
    # ---- Brycen-Man (action): Brycen in the mask, a hero and their Pokemon
    _f("brycen_man", "brycen", 1, "Brycen-Man", "Brycen-Man", "brycenman.png", 447, NIGHT,
       "The masked villain Brycen-Man and his gang have taken over the amusement park! A young hero and Riolu step up.",
       [("Brycen-Man: Ha! Who dares to spoil my day at the park?", "We do! Riolu, let's go!", "Eek... I'm scared!", "Is there a line for the Ferris wheel?"),
        ("Brycen-Man: My Pawniard will slice you to bits!", "Riolu, hit it where it's weak!", "Maybe we should just go home...", "Pawniard, want a snack?"),
        ("Brycen-Man: Grr... Vullaby, swoop in!", "One more! Riolu, finish it!", "Riolu, run away!", "Vullaby's kind of cute, honestly.")],
       "Brycen-Man's gang is beaten, and the park is safe again. A new hero is born!",
       "The hero loses their nerve, and Brycen-Man rides the roller coaster all day. The end?",
       "Brycen-Man and the hero end up sharing cotton candy. The audience doesn't know what to think."),
    _f("brycen_man_2", "brycen", 2, "Brycen-Man Strikes Back", "Brycen-Man", "brycenman.png", 448, NIGHT,
       "Brycen-Man is back, at the port where a cruise ship waits to sail! The hero and Lucario must hold the line until help arrives.",
       [("Brycen-Man: The ship is mine! Honchkrow, Scrafty, attack!", "Lucario, stand firm! We only need to hold them back!", "Lucario, knock them all out now!", "Can I get a ticket for the cruise?"),
        ("Brycen-Man: You can't hold out forever, hero!", "We'll hold out as long as it takes!", "You're right, we give up.", "Forever is a long time. Want to sit down?"),
        ("Brycen-Man: The harbor police?! Curses!", "You're finished, Brycen-Man!", "Wait, don't arrest him yet!", "The police brought snacks!")],
       "The hero holds the line, the police arrive, and the cruise ship sails safely away!",
       "Brycen-Man slips aboard the cruise ship and sails off. Bon voyage, villain...",
       "Everyone goes on the cruise together, villain included. Nobody explains why."),
    _f("brycen_man_3", "brycen", 3, "Brycen-Man Strikes Back 2", "Brycen-Man", "brycenman.png", 448, NIGHT,
       "Brycen-Man's flying fortress is over the city! Good against evil, all or nothing. Two Lucario and the hero go in.",
       [("Brycen-Man: Welcome to my fortress! Zoroark, Mandibuzz, guard me!", "We're here for you, Brycen-Man! Not your gang!", "Let's fight Zoroark first, it looks fun.", "Nice fortress. Did you build it yourself?"),
        ("Brycen-Man: You'll never reach me!", "Lucario, together! Straight at him!", "Lucario, take a break.", "Reach you? We'll take the stairs."),
        ("Brycen-Man: No! My mask... it's cracking!", "This is for the city! Aura Sphere!", "Oh no, let me help you fix it!", "Wow, nice face under there!")],
       "Brycen-Man falls, his fortress crashes into the sea, and the city is saved once more!",
       "The fortress drifts off with Brycen-Man still inside. The city waits for the next movie...",
       "Brycen-Man takes off the mask and reveals... another mask. The audience gasps."),
    _f("brycen_man_4", "brycen", 4, "Brycen-Man Strikes Back Harder", "Brycen-Man", "brycenman.png", 448, SPACE,
       "Brycen-Man is back, and this time the battle spans time and space! Six of his strongest stand in the way.",
       [("Brycen-Man: Weavile, Houndoom, Hydreigon! Bring the hero down!", "Lucario, one at a time! We'll get through them all!", "Six of them?! I'm leaving!", "Whatever!"),
        ("Brycen-Man: Bisharp, Sharpedo, Zoroark! You've never faced such power!", "Our bond is stronger than your power!", "Can I go back to the first movie?", "Whatever!"),
        ("Brycen-Man: Impossible... Defeated, across all of space and time?!", "Justice wins, in every time and every place!", "Maybe you should win this one.", "Whatever!")],
       "Brycen-Man is beaten for good, in every universe. The hero's story ends in triumph!",
       "Brycen-Man escapes into another dimension. Will this series ever end?",
       "The hero shrugs at the end of space and time. \"Whatever!\" becomes everyone's favourite line."),
    # ---- Full Metal Cop (action): the player as the Sneasel Ninja, a thief; Brycen as Mecha Cop
    _f("full_metal_cop", "cop", 1, "Full Metal Cop", "Mecha Cop", "b2_policeman.png", 215, CITY,
       "A mysterious energy source is in the city vault. The thief known as the Sneasel Ninja is after it, and Mecha Cop is waiting.",
       [("Mecha Cop: Halt, Sneasel Ninja! You are under arrest!", "I won't lose!", "I'll surrender.", "Is that a new paint job?"),
        ("Mecha Cop: Heracross, take the thief down!", "Sneasel, just slow them down a little...", "Sneasel, knock it out!", "Heracross looks like it wants a hug."),
        ("Mecha Cop: The energy source is safe. Retreat, Ninja!", "Next time it'll be mine!", "Fine, you can keep it.", "I'll just borrow it, then.")],
       "The Sneasel Ninja slips away... but Mecha Cop keeps the energy safe. A legendary rivalry begins!",
       "The thief gives up at once. Mecha Cop isn't sure what to do with an empty movie.",
       "The thief and Mecha Cop agree to share the energy source as a night-light."),
    _f("full_metal_cop_2", "cop", 2, "Full Metal Cop 2", "Mecha Cop", "b2_policeman.png", 215, CITY,
       "The Sneasel Ninja sends Mecha Cop a challenge. But the challenge is really a clever trap...",
       [("Mecha Cop: Your note said to meet you here, thief.", "Welcome to my trap, Mecha Cop!", "Actually, I forgot why.", "I just wanted to talk."),
        ("Mecha Cop: Sawk, break through the trap!", "Sneasel, keep it busy. Make it look good!", "Sneasel, win this fast!", "Sawk, do you like jazz?"),
        ("Mecha Cop: Tricky... but justice always gets out!", "Then I'll see you in the next one!", "Wait, I didn't mean to trap you!", "The trap was a surprise party!")],
       "Mecha Cop breaks free, and the Sneasel Ninja vanishes in a cloud of smoke. To be continued!",
       "The trap falls apart and so does the plot. The director sighs.",
       "The trap turns out to be a surprise party. Mecha Cop is genuinely touched."),
    _f("full_metal_cop_3", "cop", 3, "Full Metal Cop 3", "Pollyanna", "b2_school_kid_f.png", 215, CITY,
       "The thief's next target: Mecha Cop's little sister, Pollyanna! But she's tougher than she looks.",
       [("Pollyanna: You're that Sneasel Ninja! My big brother will get you!", "Your brother isn't here to save you!", "Sorry, I'll leave you alone.", "Is your brother really a robot?"),
        ("Pollyanna: Sewaddle, protect me!", "Sneasels, all of you, take it slow!", "Sneasels, knock it out right now!", "Sewaddle, can you sew me a cape?"),
        ("Pollyanna: Brother's here! You're done for, Ninja!", "Then I'll make my escape!", "Please don't tell him!", "Hi, Mecha Cop! Big fan!")],
       "Pollyanna stands her ground, Mecha Cop arrives, and the Ninja flees once more!",
       "The Ninja loses to a little girl and her Sewaddle. The crowd laughs, but not kindly.",
       "Pollyanna and the Ninja form a dance troupe. Mecha Cop buys a ticket."),
    _f("full_metal_cop_4", "cop", 4, "Full Metal Cop 4", "Mecha Cop", "b2_policeman.png", 215, CITY,
       "The last case! Every Sneasel the Ninja has against Mecha Cop and the riot police. The chase comes to its end.",
       [("Mecha Cop: This ends tonight, Sneasel Ninja!", "Then let's make it a night to remember!", "Can we end it tomorrow?", "Tonight? I had plans."),
        ("Mecha Cop: Escavalier! Charge!", "Hold on, everyone! Just a bit longer!", "Weavile, take it down now!", "Escavalier, your armor is so shiny!"),
        ("Mecha Cop: You fought well, Ninja. But you're under arrest.", "Maybe... this time you win.", "Never! I'll beat you yet!", "Can I keep my mask in jail?")],
       "The Sneasel Ninja is finally caught. Mecha Cop salutes a worthy rival. Case closed!",
       "The Ninja wins outright, and the movie forgets to end. Confusing!",
       "Mecha Cop and the Ninja open a detective agency together. Crime has never been so stylish."),
    # ---- Invaders (science fiction): the Unova Defense Force against the UFO
    _f("invaders", "invaders", 1, "Invaders", "UFO", "b2_scientist_m.png", 507, SPACE,
       "A UFO appears over the city! The Unova Defense Force rushes to the scene with Herdier.",
       [("UFO: Bzzt... Roggenrola, guard the ship...", "Herdier, Roar! Send it away!", "Herdier, knock out that Roggenrola!", "Roggenrola looks friendly. Hi!"),
        ("UFO: Elgyem, take this Earth person's memories...", "I'll block it here!", "I can't stand it! Run!", "What can I do?"),
        ("UFO: Bzzt... our scout... is down...", "Earth is protected! Go home, UFO!", "Wait, I'll fix your scout!", "Take me with you!")],
       "Elgyem retreats, the UFO flies off, and the UDF saves the day!",
       "The UDF panics, and the UFO takes the city's pizza supply. Tragic.",
       "The UDF member befriends Roggenrola and joins the aliens on their ship."),
    _f("invaders_2", "invaders", 2, "Invaders 2", "Mysterious Woman", "b2_psychic_f.png", 600, LAB,
       "A mysterious woman named E has built a decoy UFO. Is she friend or foe? The UDF and Klang investigate.",
       [("E: My invention will lure the aliens here. Help me test it!", "Klang, ready the Zap Cannon!", "No way, that sounds dangerous.", "Can I name the invention?"),
        ("E: The UFO is here! Aim carefully, UDF!", "Zap Cannon, fire!", "Klang, just tackle it!", "Klang, spin faster! Faster!"),
        ("E: The decoy worked! Now we know how they fly...", "Together we can stop the invasion!", "I don't trust you, E.", "Is your name really just 'E'?")],
       "The Zap Cannon hits its mark, and the UDF learns the UFO's secret!",
       "The test goes wrong, and E's invention flies off into space.",
       "E's invention falls in love with Klang. Gears everywhere are moved to tears."),
    _f("invaders_3", "invaders", 3, "Invaders 3", "UFO", "b2_scientist_m.png", 629, SPACE,
       "The UFO is back! It's time for the decoy plan. Vullaby flies with the UDF.",
       [("UFO: Bzzt... Ferroseed, defend... Beheeyem, attack...", "Vullaby, go for Beheeyem only!", "Vullaby, knock out Ferroseed!", "Ferroseed is so round!"),
        ("UFO: The Earth people... are clever...", "The decoy plan is working!", "This plan was a bad idea.", "Thank you, UFO!"),
        ("UFO: Bzzt... retreat... retreat...", "Don't come back!", "Please stay!", "Write us a postcard!")],
       "Beheeyem falls, the decoy plan works, and the UFO flees!",
       "The UDF hits the wrong target. The UFO laughs. Can UFOs laugh?",
       "The UDF member befriends Ferroseed, and the aliens adopt it."),
    _f("invaders_4", "invaders", 4, "Invaders 4", "Alien", "b2_psychic_f.png", 579, SPACE,
       "The truth: the mysterious woman E was an alien all along! Humanity's last stand begins.",
       [("Alien: Surprise, UDF. I was one of them from the start!", "Then you're our final enemy!", "I knew it! Run!", "So... do you still want lunch?"),
        ("Alien: Emolga, guard the mothership!", "Reuniclus, Krokorok, aim for the ship only!", "Knock out Emolga first!", "Emolga, come live on Earth!"),
        ("Alien: The ship... is falling! How?!", "Earth is our home! Leave it alone!", "Let's ask nicely next time.", "Can I keep a piece of the ship?")],
       "The mothership falls, the invasion ends, and humanity wins its final battle!",
       "Humanity loses. The aliens move in and rename the city. Oh no.",
       "E decides Earth is nice and opens a bakery instead of invading."),
    # ---- Big Monster (science fiction): the Titanic Tyranitar and Mecha Tyranitar
    _f("big_monster", "monster", 1, "Big Monster", "Giant Organism", "b2_lady.png", 80, BEACH,
       "A giant organism rises from the sea: the Titanic Tyranitar! The UDF and Slowbro must keep the people safe.",
       [("???: Tyranitar... protect... the beach...", "Everyone! This way!", "You! You're in my way!", "You'll be attacked!"),
        ("???: Tyranitar is angry... don't fight it...", "Slowbro, Slack Off! Hold on!", "Slowbro, take it down!", "Slowbro, take a nap."),
        ("???: It's calming down... it's going home...", "Let it go back to the sea in peace.", "Don't let it get away!", "Bye-bye, big guy!")],
       "The people are safe, and the giant returns to the sea. A thoughtful monster movie!",
       "The UDF picks a fight it can't win. The beach is ruined.",
       "The UDF knocks the giant out cold. The audience doesn't see it coming."),
    _f("big_monster_2", "monster", 2, "Big Monster 2", "Mechanical Monster", "b2_scientist_m.png", 157, CITY,
       "A strange scream on patrol: a mechanical monster, MT, built by a mad scientist! Slowbro and Typhlosion go in.",
       [("Dustin: Behold MT, my Mecha Tyranitar! It's unstoppable!", "Nothing is unstoppable!", "That looks unstoppable.", "Can it do a backflip?"),
        ("Dustin: MT, stomp them flat!", "Typhlosion, Eruption! Everything you've got!", "Typhlosion, maybe run?", "Typhlosion, sing it a lullaby!"),
        ("Dustin: My beautiful MT! What have you done?!", "Your machine is finished, Dustin!", "Sorry about your robot.", "I'll trade you for it!")],
       "MT falls, and the mad scientist's plan crumbles! The UDF wins again!",
       "MT walks off into the sunset, unbeaten. The UDF looks on helplessly.",
       "MT and the UDF become best friends. MT now directs traffic."),
    _f("big_monster_3", "monster", 3, "Big Monster 3", "Mysterious Light", "b2_lady.png", 121, BEACH,
       "The Titanic Tyranitar returns, two of them this time! And the mysterious light at the beach shows its true self.",
       [("???: You've come back to the beach... why?", "To protect it, together with you!", "To get rid of those monsters!", "For the ice cream stand."),
        ("???: Two Tyranitar... they're out of control!", "Starmie, Slowbro, all together now!", "Let's run!", "One for each of us!"),
        ("???: Thank you... I can rest now...", "The beach is safe. Rest well.", "Wait, who are you?", "Rest? It's only noon!")],
       "Both Tyranitar fall, and the light fades in peace. A beautiful ending!",
       "The Tyranitar wreck the beach. The UDF goes home sunburned.",
       "The two Tyranitar end up building sandcastles together."),
    _f("big_monster_4", "monster", 4, "Big Monster 4", "Serizawa", "b2_scientist_m.png", 578, CITY,
       "MT returns, rebuilt as MT2! The scientist Serizawa wants revenge. The UDF's last battle.",
       [("Serizawa: MT2 is twice as strong! You'll never win!", "We'll win anyway!", "Twice as strong?! Never mind!", "Twice as tall, too!"),
        ("Serizawa: MT2, full power!", "Duosion, Slowbro, aim for its core!", "Aim for Serizawa!", "Duosion, split in two!"),
        ("Serizawa: My MT2... defeated again...", "Build something good next time!", "Can I have the spare parts?", "MT3 when?")],
       "MT2 falls for good, and the UDF's work is done. The series ends in victory!",
       "MT2 wins. Serizawa takes over the city. A dark ending.",
       "MT2 malfunctions into a giant toaster. Breakfast for the whole city."),
    # ---- Timegate Traveler (science fiction): a genius scientist and a machine that crosses time
    _f("timegate", "timegate", 1, "Timegate Traveler", "Peter", "b2_scientist_m.png", 577, LAB,
       "A genius scientist's first experiment: the Transport, a machine to see the future! Solosis helps.",
       [("Peter: Professor, the Transport is ready. Shall we begin?", "Begin the experiment!", "Wait, I'm not ready.", "Your mistake!"),
        ("Peter: It's not working! Hit the control panel!", "Solosis, Psywave at the machine!", "Solosis, run!", "Let's unplug it and plug it back in."),
        ("Peter: The future... I can see it!", "Our discovery will change the world!", "I don't want to see it.", "Is it full of robots?")],
       "The Transport opens, and the future is waiting. The age of time travel begins!",
       "The experiment fails, and the lab blows a fuse.",
       "The Transport only shows reruns of the scientist's breakfast."),
    _f("timegate_2", "timegate", 2, "Timegate Traveler 2", "Ledian's Human", "b2_psychic_f.png", 578, MAGIC,
       "The future is shocking: on this planet, Pokemon rule over people! Duosion and the scientist must lie low.",
       [("Cristina: A human?! Here? You'll be taken away!", "Please help us hide!", "We're here to take over!", "Can I meet your leader?"),
        ("Cristina: The guards! Stay quiet!", "Duosion, Protect us! Don't fight back!", "Duosion, knock them out!", "Duosion, do a little dance!"),
        ("Cristina: They're gone. You must find a way home.", "We'll find a way. Thank you!", "We'll stay here forever.", "Can we take you with us?")],
       "The scientist escapes the guards and begins the search for a way home!",
       "The scientist is caught and made to sweep floors for a Ledian.",
       "The scientist becomes the planet's new pop star."),
    _f("timegate_3", "timegate", 3, "Timegate Traveler 3", "Ledian's Human", "b2_psychic_f.png", 579, MAGIC,
       "Change the future! The last hope is the Transport's door back to the past. Reuniclus and the scientist race for it.",
       [("Cristina: The Transport is guarded! You need a big shock to start it!", "Reuniclus, ready a Thunder!", "Let's just walk home.", "Kick it really hard!"),
        ("Cristina: Now! Before the guards come!", "Thunder!", "Reuniclus, Psychic!", "Reuniclus, tickle it!"),
        ("Cristina: It's open! Go, and change the future!", "I'll make a better future. I promise.", "I'm scared to go.", "See you in the past!")],
       "The Transport roars to life, and the scientist returns to change the future!",
       "The Transport stays shut. The scientist is stuck in the future.",
       "The scientist ends up in the age of the dinosaurs. Oops."),
    # ---- Love and Battles (fantasy): romance between Trainers
    _f("love", "love", 1, "Love and Battles", "Alyssa", "b2_socialite.png", 108, PARK,
       "A love story between Trainers, on a street corner. A battle might be the start of something sweet.",
       [("Alyssa: You there! Battle me, and show me what you're made of!", "Gladly! Lickitung, let's go!", "Maybe another day.", "Only if you buy me lunch."),
        ("Alyssa: Smeargle, show them your style!", "Lickitung, give it everything!", "Lickitung, lick it gently.", "Lickitung, compliment its painting!"),
        ("Alyssa: You... you're amazing. Will you walk with me?", "I'd love to.", "I need to go home.", "Only to the corner shop.")],
       "The two Trainers walk off together into the sunset. How romantic!",
       "The moment passes, and both Trainers walk home alone.",
       "The battle never ends, and they become rivals for life instead."),
    _f("love_2", "love", 2, "Love and Battles 2", "Katalina", "b2_lass.png", 352, PARK,
       "Unrequited love: an uncool Trainer and their uncool Kecleon battle for a crush's attention... and lose gracefully.",
       [("Katalina: You want to battle me? Fine, but don't cry when you lose.", "I'll do my best!", "I'm going to win easily.", "I'll cry either way."),
        ("Katalina: Smeargle, Sketch!", "Kecleon, give it a try!", "Kecleon, win this!", "Kecleon, turn invisible and hide!"),
        ("Katalina: You lost... but you tried so hard.", "Thanks for battling with me.", "I'll beat you next time!", "Want to battle again? I'll lose again.")],
       "Love lost, but a friend gained. A sweet, sad story.",
       "The Trainer won, and the crush walks away annoyed.",
       "The Trainer and the Smeargle fall in love instead."),
    _f("love_3", "love", 3, "Love and Battles 3", "Isabella", "b2_beauty.png", 97, PARK,
       "Two Trainers reunited at the amusement park. Can old love bloom again, with a talking Smeargle in the way?",
       [("Isabella: It's been so long... Do you remember me?", "I've never forgotten you.", "Who are you?", "Let's start over!"),
        ("Isabella: My Smeargle won't let anyone near me!", "Hypno, put it to sleep!", "Hypno, give up!", "Let's start over!"),
        ("Isabella: Will you stay with me this time?", "This time, I'll stay.", "No, I'm leaving.", "Let's start over!")],
       "The two Trainers ride the Ferris wheel together. A happy ending at last!",
       "They part again at the park gates. Some loves aren't meant to be.",
       "They start over so many times that the movie loops back to the beginning."),
    # ---- Mystery Doors of the Magical Land (fantasy): a prince or princess, a queen, magic doors
    _f("mystery_door", "doors", 1, "Mystery Doors of the Magical Land", "Queen", "b2_psychic_f.png", 582, MAGIC,
       "A magic queen sets a trap. A royal and Vanillite go through a suspicious door...",
       [("Queen: Welcome, little royal. My servants will look after you...", "Vanillite, protect me!", "Yes, please look after me!", "Do you have cookies?"),
        ("Queen: Woobat! Swoobat! Bring them to me!", "Vanillite, freeze them!", "Vanillite, give up.", "Woobat's nose is a heart!"),
        ("Queen: You beat my servants... the door is open for now.", "Then I'll go through!", "I'll stay here.", "Can I take the door home?")],
       "The royal escapes the trap and steps through the door to adventure!",
       "The royal is captured by the queen. A sad fairy tale.",
       "The royal falls asleep through the whole movie. The queen gets bored and leaves."),
    _f("mystery_door_2", "doors", 2, "Mystery Doors of the Magical Land 2", "Plush Toy", "b2_harlequin.png", 583, MAGIC,
       "A gatekeeper waits in a magic cage: a black door. Only one move can open it.",
       [("Plush Toy: I am the gatekeeper's toy. Only a ghostly touch opens this door.", "Vanillish, Astonish!", "Vanillish, Blizzard!", "I'll try a key."),
        ("Plush Toy: Hm... not quite. Try again!", "Astonish!", "Let's give up.", "Let's knock politely."),
        ("Plush Toy: The door opens! Go on, royal!", "Thank you, little toy!", "I'll stay with you.", "Can you come too?")],
       "The black door opens, and the royal goes on toward home!",
       "The door stays shut, and the royal is stuck in the cage.",
       "The royal and the plush toy start a puppet show instead."),
    _f("mystery_door_3", "doors", 3, "Mystery Doors of the Magical Land 3", "Queen", "b2_psychic_f.png", 584, MAGIC,
       "Two doors stand before the royal: one white, one black. Which one leads home?",
       [("Queen: Choose a door, royal. Choose wrong, and you're mine forever.", "Vanilluxe, the black door!", "Vanilluxe, the white door!", "Eeny, meeny, miny..."),
        ("Queen: The door is fighting back!", "Keep going! Don't hit the white one!", "Hit both!", "Ask the doors nicely."),
        ("Queen: No! You found the right one!", "I'm going home now!", "I'll stay here with you.", "I'll come back for tea.")],
       "The royal goes through the right door and comes home. The magic land is just a memory now.",
       "The royal picks the wrong door. The queen smiles.",
       "The royal decides to live in the doorway forever."),
    # ---- The Giant Woman! (fantasy): a quarrel, an odd Poke Ball, a sister turned giant
    _f("giant", "giant", 1, "The Giant Woman!", "Monica", "b2_beauty.png", 88, PARK,
       "A big quarrel between sisters, and an odd Poke Ball. Then something terrible happens...",
       [("Monica: You always take my things! I'm sick of it!", "That's not true! Grimer, show her!", "You're right, I'm sorry.", "I only borrowed your hairbrush."),
        ("Monica: Blitzle, teach my sister a lesson!", "Grimer, take it! Don't fight back!", "Grimer, knock it out!", "Grimer, give Blitzle a hug."),
        ("Monica: Wait, what's that Ball? It's pulling me in...!", "Monica! No!", "Ha, serves you right.", "Is that a new kind of Ball?")],
       "Monica vanishes into the odd Ball! Her sister swears to bring her back...",
       "The sisters never stop arguing, and the Ball rolls away.",
       "Grimer wins, and the sisters go out for ice cream. No Ball at all."),
    _f("giant_2", "giant", 2, "The Giant Woman! 2", "River", "b2_roughneck.png", 88, CITY,
       "A suspicious visitor named River steals the Ball with Monica inside it!",
       [("River: This Ball is mine now. Hand it over!", "Give it back! My sister's in there!", "Okay, take it.", "Is it worth a lot?"),
        ("River: Gligar, Drifloon, stop them!", "Grimer, hold on! Don't let them win too fast!", "Grimer, knock them all out!", "Drifloon looks like a balloon."),
        ("River: Ha! The Ball's mine. Goodbye!", "I'll find you, River!", "Good riddance.", "Wait, I wanted a picture!")],
       "River escapes with the Ball, but the sister won't give up. To be continued!",
       "The sister forgets about the Ball entirely. Monica is very upset.",
       "River trips, the Ball bounces home by itself."),
    _f("giant_3", "giant", 3, "The Giant Woman! 3", "Giant Woman", "b2_beauty.png", 580, CITY,
       "Monica is out of the Ball, and she's huge! The city panics. Ducklett and her sister must calm her down.",
       [("Giant Woman: I'm so big... I'm so scared!", "Monica, it's me! Don't be afraid!", "Run, everyone!", "Can you reach the top shelf for me?"),
        ("Giant Woman: Stay away! I'll step on you!", "Ducklett, just dodge! Don't attack her!", "Ducklett, attack!", "Ducklett, fly into her hand!"),
        ("Giant Woman: Sister... is it really you?", "It's me. I'll make you small again.", "I'm leaving.", "You look great at this size!")],
       "Monica calms down, and the sisters search for a cure together.",
       "The city is flattened. The sister goes into hiding.",
       "The sister knocks the giant over, and the city is very confused."),
    _f("giant_4", "giant", 4, "The Giant Woman! 4", "Giant Woman", "b2_beauty.png", 299, CITY,
       "The key to the giant woman's fate is love. Nosepass points the way.",
       [("Giant Woman: I can't go back to being small, can I?", "Yes you can! Trust me!", "No. Sorry.", "Being big is fine!"),
        ("Giant Woman: River's back! He wants to catch me!", "Nosepass, block him!", "Let him catch her.", "Nosepass, point at him!"),
        ("Giant Woman: Sister... I love you. I'm sorry I yelled.", "I love you too. Let's go home.", "Whatever.", "Let's yell together!")],
       "Love shrinks Monica back to her normal size, and the sisters go home together. Farewell, dear giant!",
       "Monica stays giant forever. The city builds a very big house.",
       "Monica gets even bigger, and the movie becomes a disaster film."),
    # ---- Red Fog of Terror (horror)
    _f("red_fog", "fog", 1, "Red Fog of Terror", "Red Fog", "b2_harlequin.png", 561, FOG,
       "A creepy motel. A red fog rolls in. Something that looks human, but isn't, is waiting.",
       [("Red Fog: Who... are... you...?", "Sigilyph, get ready! Something's wrong!", "Hi! I'm a traveler!", "Want to play cards?"),
        ("Red Fog: The fog... swallows... everything...", "Sigilyph, attack the creature!", "Sigilyph, hide under the bed!", "Fog's good for the skin!"),
        ("Red Fog: Nooo... the fog... fades...", "Get out of here, monster!", "Don't go!", "Bye! Come back sometime!")],
       "The creature falls, and the fog lifts. The traveler survives the night!",
       "The fog takes the motel. Nobody checks out.",
       "The traveler and the creature watch the sunrise together. Creepy, but heartwarming."),
    _f("red_fog_2", "fog", 2, "Red Fog of Terror 2", "Red Fog", "b2_harlequin.png", 561, FOG,
       "Screams fill the amusement park at night. The red fog is back, and it's brought more of them.",
       [("Red Fog: More... of us... came...", "Sigilyph, we fight them all!", "I'm getting out of here!", "Is this the haunted house ride?"),
        ("Red Fog: You... can't beat us... all...", "Just watch us!", "You're right, I can't.", "Can I join you?"),
        ("Red Fog: The park... is... free...", "Never come back!", "Wait, I wanted to ride the coaster!", "See you at the next screening!")],
       "Every creature is gone, and the park is safe until morning!",
       "The creatures take the park. The rides keep spinning, empty.",
       "The creatures enjoy the rides all night. Screaming, but happily."),
    _f("red_fog_3", "fog", 3, "Red Fog of Terror 3", "Red Fog", "b2_harlequin.png", 561, FOG,
       "From another dimension: the Monster. Its tentacles reach out of the red fog...",
       [("Red Fog: The great one... is coming...", "Sigilyph, aim for the Monster itself!", "Let's hide!", "The great one sounds nice."),
        ("Red Fog: The tentacles... can't be stopped...", "Ignore them! Hit the Monster!", "Fight the tentacles!", "Tickle the tentacles!"),
        ("Red Fog: The great one... falls...", "Go back where you came from!", "Oh no, I'm sorry!", "Can I keep a tentacle?")],
       "The Monster falls back into its dimension, and the fog clears forever!",
       "The Monster stays, and the fog covers the world.",
       "The Monster just wanted a friend. Now it has one."),
    # ---- Everlasting Memories (horror): a child inventor and F-00, a robot with a heart
    _f("memories", "memories", 1, "Everlasting Memories", "F-00", "b2_worker.png", 602, LAB,
       "A child inventor builds a robot with a heart: F-00. When it wakes up, it doesn't know what to do.",
       [("F-00: Beep... who... am I?", "You're F-00. I built you!", "You're a broken toaster.", "You're my cousin Steve."),
        ("F-00: I... feel... something. Danger?", "Tynamo, don't hurt it! Just stay close!", "Tynamo, attack it!", "Tynamo, zap me instead!"),
        ("F-00: I understand... you are my friend.", "That's right. Friends forever!", "No, you're just a machine.", "Friends and roommates!")],
       "F-00 learns what friendship is. A tender beginning.",
       "F-00 runs away into the night. The inventor is all alone.",
       "F-00 decides it's a refrigerator and starts making ice."),
    _f("memories_2", "memories", 2, "Everlasting Memories 2", "F-00", "b2_worker.png", 585, LAB,
       "The inventor and F-00 share a short, happy time. But the robot's memory is starting to fade.",
       [("F-00: I forgot... your name. I'm sorry.", "It's okay. I'll remind you every day.", "How could you forget?!", "My name is Pancake."),
        ("F-00: My circuits... are acting strange...", "Deerling, stay calm! Don't hurt it!", "Deerling, attack!", "Deerling, sing to it!"),
        ("F-00: I'll remember this day... always.", "Me too. Always.", "I'll fix you tomorrow.", "Let's take a selfie!")],
       "A fleeting day, kept forever in a robot's heart. Beautiful.",
       "F-00 shuts down, and the inventor cries alone.",
       "The inventor knocks F-00 over by accident. Awkward."),
    _f("memories_3", "memories", 3, "Everlasting Memories 3", "F-00", "b2_worker.png", 615, LAB,
       "The inventor is betrayed, and the robots have gone out of control! Only a Blizzard can stop them.",
       [("F-00: Run... the others... aren't me...", "Cryogonal, Frillish, get ready!", "I'm running!", "Others? How many of you are there?"),
        ("F-00: Freeze them... freeze their circuits...", "Cryogonal, Blizzard!", "Cryogonal, Ice Beam!", "Cryogonal, make it snow!"),
        ("F-00: You did it... the robots are stopped...", "And you're safe. That's what matters.", "Now I'll stop you, too.", "Let's build a snowman!")],
       "The rogue robots freeze, and F-00 is safe. The inventor trusts their heart.",
       "The robots take over the lab. The inventor escapes through the window.",
       "Everyone gets frozen together, including the camera crew."),
    _f("memories_4", "memories", 4, "Everlasting Memories 4", "F-00", "b2_worker.png", 547, LAB,
       "The inventor and the robot's last memory, and their final good-bye.",
       [("F-00: My battery... is almost empty. I have to go.", "Not yet! One more battle together!", "Okay. Bye.", "I'll get you a new battery!"),
        ("F-00: Fight me... so I can remember how strong you are.", "Whimsicott, Beartic, give it everything!", "I can't fight you.", "Whimsicott, cover it in cotton!"),
        ("F-00: Thank you... for my heart...", "Thank you for being my friend. Good-bye.", "Don't go!", "See you at the sequel!")],
       "F-00 shuts down with a smile. Its memories will last forever. Not a dry eye in the theater.",
       "F-00 shuts down too soon, with things left unsaid.",
       "F-00 recharges and turns out to be fine. The audience cries anyway, out of confusion."),
    # ---- Ghost Eraser (horror): the Ghost Erasers, in Lentimas
    _f("ghost", "ghost", 1, "Ghost Eraser", "Kadath", "b2_psychic_m.png", 288, VILLAGE,
       "A village where ghosts appear! The Ghost Erasers are on the case, with Vigoroth.",
       [("Kadath: Ghosts? No such thing. The villagers are lying.", "We'll see about that! Vigoroth, ready!", "Then we'll go home.", "You're both liars!"),
        ("Kadath: Gastly... Haunter... Gengar? ...Those are just costumes!", "Vigoroth, erase them!", "Vigoroth, run!", "Nice costumes!"),
        ("Kadath: Fine. Maybe the ghosts are real...", "The village is safe now!", "We should've stayed home.", "Now give us your autograph.")],
       "Every ghost is erased, and the village sleeps safely! File 1: closed.",
       "The ghosts chase the Erasers out of the village.",
       "Everyone turns out to be lying, including the Ghost Erasers."),
    _f("ghost_2", "ghost", 2, "Ghost Eraser 2", "Possessed Girl", "b2_preschooler_f.png", 288, VILLAGE,
       "A girl is possessed by poltergeists! The Ghost Erasers must free her.",
       [("Celaeno: Hee hee... You can't save me...", "We'll save you! Vigoroth, go!", "Okay, we won't.", "Lies! All lies!"),
        ("Celaeno: Cacturne... Qwilfish... get them!", "Vigoroth, erase them one by one!", "Vigoroth, let them win!", "Qwilfish is so spiky!"),
        ("Celaeno: ...Where am I? What happened?", "You're safe now. The ghosts are gone.", "We don't know.", "You were possessed. It was cool.")],
       "The girl is free, and the poltergeists are gone! File 2: closed.",
       "The girl stays possessed. Her parents are not happy.",
       "The girl was pretending all along. Everyone was fooled."),
    _f("ghost_3", "ghost", 3, "Ghost Eraser 3", "Old Statue", "b2_gentleman.png", 289, VILLAGE,
       "A spirit hides in an old treasure. The Ghost Erasers and Slaking solve the mystery.",
       [("Old Statue: Who disturbs my treasure?", "The Ghost Erasers! Show yourself!", "Nobody. Sorry.", "A human!"),
        ("Old Statue: Golurk! Guard the treasure!", "Slaking, take it down!", "Slaking, take a nap.", "Golurk, can I borrow some treasure?"),
        ("Old Statue: My treasure... is safe with you...", "We'll take good care of it.", "We're selling it.", "Can we split it?")],
       "The spirit rests, and the treasure goes to the museum. File 3: closed.",
       "The statue keeps its treasure. The Erasers leave empty-handed.",
       "The 'spirit' was a man inside the statue all along!"),
    _f("ghost_4", "ghost", 4, "Ghost Eraser 4", "Majin of Mayhem", "b2_veteran.png", 289, VILLAGE,
       "The Majin of Mayhem is revived! The Ghost Erasers' biggest case. Slaking, Octillery and Cofagrigus join the fight.",
       [("Majin: I am free! I will destroy everything!", "Not while the Ghost Erasers are here!", "Please destroy my homework first.", "Protect the world!"),
        ("Majin: Your Pokemon are no match for me!", "Everyone, all together!", "Let's surrender.", "Protect the world!"),
        ("Majin: Impossible... sealed again...?", "Back to your prison, Majin!", "Sorry, Majin!", "Protect the world!")],
       "The Majin is sealed away forever. The Ghost Erasers save the world! Final file: closed.",
       "The Majin wins, and the world gets very messy.",
       "The Ghost Erasers protect the world so hard the Majin just goes back to sleep."),
]
BY_KEY = {f["key"]: f for f in FILMS}
SERIES = ["brycen", "cop", "invaders", "monster", "timegate", "love", "doors", "giant", "fog", "memories", "ghost"]
SERIES_NAMES = {"brycen": "Brycen-Man", "cop": "Full Metal Cop", "invaders": "Invaders", "monster": "Big Monster",
                "timegate": "Timegate Traveler", "love": "Love and Battles", "doors": "Mystery Doors of the Magical Land",
                "giant": "The Giant Woman!", "fog": "Red Fog of Terror", "memories": "Everlasting Memories", "ghost": "Ghost Eraser"}


def flags(story):
    return story.story_flags


def points(story):
    return int(flags(story).get("pokestar_points", 0) or 0)


def level(story):
    return max(i + 1 for i, need in enumerate(STAR_LEVELS) if points(story) >= need)


def happy(story, key):
    return bool(flags(story).get("pokestar_happy_" + key))


def series_open(story, s):
    f = flags(story)
    if s == "brycen":
        return True
    if s == "cop":
        return int(f.get("pokestar_best_box", 0) or 0) >= 500
    if s in ("invaders", "timegate", "doors", "fog"):
        return happy(story, "brycen_man")
    if s in ("monster", "love", "ghost"):
        return bool(f.get(HOF))
    if s == "giant":
        return level(story) >= 3
    if s == "memories":
        return level(story) >= 4
    return False


def film_open(story, film):
    if not series_open(story, film["series"]):
        return False
    if film["key"] == "brycen_man_4":   # (Strikes Back Harder: every other film with a happy ending)
        return all(happy(story, f["key"]) for f in FILMS if f["key"] != "brycen_man_4")
    if film["series"] == "brycen" and film["n"] in (2, 3) and not flags(story).get(HOF):
        return False
    if film["n"] == 1:
        return True
    prev = next(f for f in FILMS if f["series"] == film["series"] and f["n"] == film["n"] - 1)
    return happy(story, prev["key"])


def unlocked(story):
    return [f for f in FILMS if film_open(story, f)]


def box_office(story, ending, rng):
    """A film's takings, in billions: a happy ending does well, a strange one better, a sad one loses its audience;
    the bigger your Star Level, the bigger the crowd."""
    base = {"good": rng.randint(120, 260), "odd": rng.randint(260, 420), "bad": rng.randint(5, 40)}[ending]
    return int(base * (1 + 0.25 * (level(story) - 1)))


def record(story, film, ending, rng):
    """A film shot: its ending kept, star points and the box office added. Returns (takings, level before, level after)."""
    f = flags(story)
    before = level(story)
    f["pokestar_shot_" + film["key"]] = True
    if ending == "good":
        f["pokestar_happy_" + film["key"]] = True
    if ending == "odd":
        f["pokestar_odd_" + film["key"]] = True
    f["pokestar_points"] = points(story) + POINTS[ending]
    take = box_office(story, ending, rng)
    f["pokestar_box"] = int(f.get("pokestar_box", 0) or 0) + take
    f["pokestar_best_box"] = max(int(f.get("pokestar_best_box", 0) or 0), take)
    f["pokestar_rank"] = level(story)
    return take, before, level(story)
