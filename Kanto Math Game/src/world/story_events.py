"""Story NPC buttons in towns and routes: dialogue, an optional battle, gifts and the story flag.

Each entry is keyed by the button's "target". Fields (all optional):
  lines     GAME_TEXT key(s) or literal lines shown first
  requires  menu conditions that must all hold (flags, "has_<x>_badge", ...)
  fail      lines shown when a requirement is missing
  done      lines shown once the event's flag is already set
  flag      story flag set when the event finishes (the battle's victory flag)
  battle    trainer: name, class, sprite, team, team_choice (by the region starter),
            dialogue {player_won, player_lost}, rewards {item: qty, "POKEMON_<id>": 1},
            level (the ace's level; otherwise from the area)
  gift_item {item: qty} given straight away ("balls" adds Poke Balls)
  gift_pokemon  species id, or {starter id: species id}; a list gives each (Birch's two unpicked starters)
  gift_level    the gift's level (default: the area's wild level)
  gift_egg  a species (a list: one at random - Jacq's Sinnoh Egg): its Egg joins your party (requires room: "party_room")
  trade     {"want": species, "give": species, "item": held}: your first Pokemon they want, for theirs (same level)
  daily_gift  {"key", "items", "order", "wait"}: one of these a day (in turn, or at random)
  swap      {item: item}: trade the first of these you have for its pair (the Treasure Hunter's Shards), any number of times
  craft     {"needs": {item: count}, "gives": item}: made from what you bring (Shoal Cave's Shell Bell)
  tutor     {"move", "like"}: teaches the move to the first Pokemon that could (like: a TM move with the same learners)
  friend_tm a record key: once a week, TM Return (a first Pokemon that likes you) or TM Frustration
  badges    true: says which of this region's badges you have (Mossdeep's Hex Maniac)
  pay       money handed over first, before any gift (the Day Care Annex's lady borrows $100 for TM87 Swagger)
  judge     true: the Judge rates your first Pokemon's potential from its IVs, ORAS's words (overall, and its best stat)
  block_taste  true: the Pokeblock colour your first Pokemon likes, from its type
  memory    true: the Memory Girl reads your first Pokemon's journey (where you met, its wins, catches, ribbons)
  place     [x, y]: in town, you stand there after (Lavaridge's hot springs, out behind the Center)
  travel    an area: after the lines you're taken there (Fallarbor's rival, back to Mauville with you)
  clear     [flags]: story flags unset (the Hall of Fame's "due" flag, once your team is recorded)
"""

GRUNT_G = {"name": "Galactic Grunt", "class": "GRUNT", "sprite": "galactic_grunt.png"}
GRUNT_P = {"name": "Plasma Grunt", "class": "GRUNT", "sprite": "plasma_grunt.png"}


def _t(base, **kw):
    out = dict(base)
    out.update(kw)
    return out


EVENTS = {
    "giant_volcano_fall": {"scene": "giant_volcano_fall"},  # (the Giant Volcano easter egg: src/world/mystery_dungeon.py)
    # ---------------- Kanto: the Hall of Fame (FireRed 1.80), after the Champion: your team recorded, then home
    "kanto_hall_of_fame": {"scene": "hall_of_fame", "lines": ["You returned home to share your victory!"],
                           "clear": ["hall_of_fame_due_INDIGO_PLATEAU"], "travel": "PALLET_TOWN"},
    # ---------------- Johto: the Hall of Fame at the Silver League (SoulSilver's T10R0701), after Champion Lance: home to New Bark
    "sinnoh_rowan_tm27": {"lines": ["Rowan: Hm! Before you go - take this. Return grows stronger the more your Pokemon trusts you.",
                                    "Rowan: Treat your Pokemon well, and it will give everything for you."],
                          "gift_item": {"TM274": 1}, "flag": "got_tm274_sandgem"},   # (s_s8_gifts.py: Platinum's TM27 Return)
    "sinnoh_hall_of_fame": {"scene": "hall_of_fame", "lines": ["You returned home to share your victory!"],
                            "clear": ["hall_of_fame_due_SINNOH_POKEMON_LEAGUE", "turnback_giratina_done"], "travel": "TWINLEAF_TOWN"},   # (s_s6_league.py)
    "johto_hall_of_fame": {"scene": "hall_of_fame", "lines": ["You returned home to share your victory!"],
                           "clear": ["hall_of_fame_due_SILVER_LEAGUE_PLATEAU"], "travel": "NEW_BARK_TOWN"},
    # ---------------- Johto (HGSS's opening and early story, Jordan 11-15: "ensure the johto region starts the same as the games")
    "johto_elm_starter": {"starter": "JOHTO"},
    # ---------------- Kalos (Pokemon X / Y's opening, the walked pilot 11-29: Vaniville, Aquacorde, Route 2; the scenes:
    # dev/builders/town_maps/kalos.py; X's own teams and levels, kanto_handoff/kalos_map_tools/xcontent.py)
    "xy_starter": {"starter": "KALOS"},
    # ---------------- Galar (Sword / Shield's opening, the walked pilot 12-06: Postwick, Route 1, Wedgehurst; the scenes:
    # dev/builders/town_maps/galar.py; Shield's own teams and levels, kanto_handoff/galar_rom_tools/swcontent.py)
    "galar_starter": {"starter": "GALAR"},
    "galar_hop_battle": {"flag": "gl_hop_battled", "heal": True, "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [831, 810], "levels": [3, 5],
        "team_choice": {"810": [831, 816], "813": [831, 810], "816": [831, 813]},   # (Wooloo first, then the one weak to yours: Bulbapedia's walkthrough, part 1)
        "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Hop: Aw, no way! You're a natural - Lee was right about you!"],
                     "player_lost": ["Hop: Yes! My first win! Don't worry, mate - you'll get me next time."]}}},
    # (Galar batch 1, 12-06: the Slumbering Weald, Sonia's Pokedex, Route 2, Magnolia, Hop's second battle; src/world/galar_story.py)
    "galar_weald_wild_1": {"world": "galar_story", "wild_fixed": [819, 3], "flag": "gl_weald_w1"},
    "galar_weald_wild_2": {"world": "galar_story", "wild_fixed": [821, 4], "flag": "gl_weald_w2"},
    "galar_weald_wild_3": {"world": "galar_story", "wild_fixed": [819, 4], "flag": "gl_weald_w3"},
    "galar_weald_mist": {"world": "galar_story", "mist": {"id": 889, "level": 70}, "flag": "gl_weald_mist"},   # (Shield's: Zamazenta; Sword's Zacian)
    "galar_weald_home": {"lines": ["(You wake up in your own bed. Leon carried you both home.)",
                                   "(Mum says Leon will be waiting at the research lab in Wedgehurst.)"],
                         "flag": "gl_weald_done", "heal": True, "travel": "POSTWICK", "land": ["home", 24, 9]},
    "galar_pokedex": {"lines": ["{player_name}'s Rotom Phone got the Pokedex app!"], "flag": "gl_pokedex"},
    "galar_r2_balls": {"gift_item": {"balls": 20}, "flag": "gl_r2_balls"},
    "galar_hop_battle_2": {"flag": "gl_hop_battle_2", "heal": True, "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [831, 821, 816], "levels": [6, 5, 8],
        "team_choice": {"810": [831, 821, 816], "813": [831, 821, 810], "816": [831, 821, 813]},   # (Bulbapedia, part 2)
        "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Hop: Aw, man! You're the real deal, mate!"],
                     "player_lost": ["Hop: Yes! See, Lee? I'm ready for the Gym Challenge!"]}}},
    "galar_band": {"lines": ["(The next morning...)",
                             "Professor Magnolia: Good morning! I set to work on those Wishing Stars the moment they fell.",

                             "Professor Magnolia: With that band, your Pokemon can Dynamax wherever there's Galar particles -"
                             " in the stadiums and the Wild Area's dens."],
                   "gift_item": {"DYNAMAX_BAND": 1}, "flag": "gl_dynamax_band", "heal": True},
    "galar_swift": {"gift_item": {"TM032": 1}, "flag": "gl_swift"},
    "galar_train": {"lines": ["(All aboard for Motostoke! The train rattles out of Wedgehurst...)",
                              "(...then brakes hard, and stops at a little station in the middle of the fields.)"],
                    "travel": "WILD_AREA", "land_floor": [1, 10, 5], "flag": "gl_train"},
    # (Galar batch 2, 12-06: the Wild Area south, Motostoke, the opening ceremony; Bulbapedia's walkthrough parts 3-4)
    "galar_box_link": {"lines": ["{player_name}'s Rotom Phone got the Pokemon Box Link!",
                                 "(Your boxed Pokemon are a few taps away, wherever you are.)"], "flag": "gl_box_link"},
    "galar_moto_center": {"lines": ["(Sonia shows you the Rotomi in the corner: your boxes, League Cards and more.)"],
                          "flag": "gl_moto_center"},
    "galar_leon_item": {"world": "galar_story", "starter_item": {"810": "MIRACLE_SEED", "813": "CHARCOAL",
                                                                 "816": "MYSTIC_WATER"}, "flag": "gl_leon_item"},
    "galar_registered": {"lines": ["(You hand over your endorsement. The receptionist taps a screen...)",
                                   "Receptionist: You're all signed up for the Gym Challenge! The opening ceremony's here"
                                   " tomorrow morning. Challengers stay at the Budew Drop Inn - just west of here."],
                         "flag": "gl_registered"},
    "galar_yell_1": {"flag": "gl_yell_1", "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [2032], "levels": [9],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Oi! That's not how it's meant to go!"],
                                              "player_lost": ["Grunt: Ha! Go home, Challenger!"]}}},
    "galar_yell_2": {"flag": "gl_yell_2", "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [827], "levels": [9],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Wha-? You beat me?!"],
                                              "player_lost": ["Grunt: Team Yell's got this inn sorted!"]}}},
    "galar_yell_3": {"flag": "gl_yell_3", "heal": True, "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [2032], "levels": [9],
        "rewards": {"balls": 2}, "battle_options": {
            "double": True,
            "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}",
                        "team": [831, 821, 816], "levels": [9, 9, 11],
                        "team_choice": {"810": [831, 821, 816], "813": [831, 821, 810], "816": [831, 821, 813]}},
            "second_trainer": {"name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [827],
                               "levels": [9]}},
        "dialogue": {"player_won": ["Grunts: Nooo! Not in front of everyone!"],
                     "player_lost": ["Grunts: Team Yell wins! Again!"]}}},
    "galar_inn_night": {"lines": ["Receptionist: Welcome to the Budew Drop Inn! Your room's ready, Challenger.",
                                  "(You fall asleep the moment your head hits the pillow...)", "(The next morning...)"],
                        "flag": "gl_inn_night", "heal": True},
    "galar_to_pitch": {"lines": ["League staff: Challengers, this way! Out onto the pitch - the crowd's waiting!"],
                       "travel": "MOTOSTOKE", "land": ["pitch", 102, 75]},
    "galar_ceremony_done": {"lines": ["(The ceremony ends to a roar from the stands.)",
                                      "League staff: Every Challenger can use the Flying Taxi now - anywhere you've been!"],
                            "flag": "gl_ceremony", "travel": "MOTOSTOKE", "land": [None, 56, 36]},
    "galar_hop_battle_3": {"flag": "gl_hop_battle_3", "heal": True, "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [831, 821, 816], "levels": [11, 12, 14],
        "team_choice": {"810": [831, 821, 816], "813": [831, 821, 810], "816": [831, 821, 813]},   # (Bulbapedia, part 4)
        "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Hop: Gah! Beaten again! Right - Turffield's Gym is mine first, you'll see!"],
                     "player_lost": ["Hop: Yes! The Gym Challenge has started and I'm already ahead!"]}}},
    "galar_bede_mine": {"flag": "gl_bede_mine", "heal": True, "battle": {
        "name": "Bede", "class": "PKMN_TRAINER", "sprite": "bede.png", "is_boss_battle": True, "team": [577, 574, 856],
        "levels": [13, 15, 16], "rewards": {"balls": 6},   # (Bulbapedia, part 5)
        "dialogue": {"player_won": ["Bede: ...Hmph. A fluke. The Chairman chose me, and I won't forget it."],
                     "player_lost": ["Bede: As expected. Out of my way."]}}},
    "galar_tf_mission": {"lines": ["Receptionist: Welcome to the Turffield Stadium! Milo's Gym mission is about to start.",
                                   "Receptionist: Change into your uniform, and out you go onto the field!"],
                         "travel": "TURFFIELD", "land": ["gym", 53, 284]},
    "galar_tf_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "TURFFIELD", "land": ["gym_pitch", 103, 76]},
    "galar_r5_yell_1": {"flag": "gl_r5_yell_1", "battle": {   # (Bulbapedia, part 6: Route 5's two grunts)
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [2032, 828], "levels": [17, 18],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Nooo! Marnie's gonna hear about this!"],
                                              "player_lost": ["Grunt: Ha! Road's still closed!"]}}},
    "galar_r5_yell_2": {"flag": "gl_r5_yell_2", "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [302], "levels": [18],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Fine! Have your silly road. We're off!"],
                                              "player_lost": ["Grunt: Team Yell never loses! ...Today."]}}},
    "galar_r5_bike": {"lines": ["Doctor: I'm testing a bike that runs with a Rotom in its motor. I'd like you to have it.",
                                "{player_name} received the Bicycle! (Galar's Rotom Bike.)"],
                      "gift_item": {"BICYCLE": 1}, "flag": "gl_r5_bike"},
    "galar_hop_battle_4": {"flag": "gl_hop_battle_4", "heal": True, "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [831, 822, 817], "levels": [18, 19, 21],
        "team_choice": {"810": [831, 822, 817], "813": [831, 822, 811], "816": [831, 822, 814]},   # (Bulbapedia, part 6)
        "rewards": {"balls": 4, "REVIVE": 1},
        "dialogue": {"player_won": ["Hop: Gah! You're too good, mate. See you in Hulbury - Nessa's Gym is next!"],
                     "player_lost": ["Hop: Yes! All that training paid off!"]}}},
    "galar_hu_nessa": {"lines": ["Nessa: You're a Challenger, right? I'm Nessa - Hulbury's Gym Leader.",
                                 "Nessa: I train here by the lighthouse. Come find me at the stadium - I'll be waiting!"],
                       "flag": "gl_hu_nessa"},
    "galar_hu_mission": {"lines": ["Receptionist: Welcome to the Hulbury Stadium! Nessa's Gym mission is ready.",
                                   "Receptionist: Into your uniform - and mind the water!"],
                         "travel": "HULBURY", "land": ["gym", 24, 83]},
    "galar_hu_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "HULBURY", "land": ["gym_pitch", 103, 76]},
    "galar_hu_dinner": {"lines": ["Chairman Rose: The Water Badge! Well done. Galar needs strong Trainers, you know.",
                                  "Oleana: Chairman, your next meeting. We must go.",
                                  "Sonia: Ah well - more food for us! Oh, and take this. A gift from the sea air.",
                                  "{player_name} received TM257 (Retaliate)!"],
                        "gift_item": {"TM257": 1}, "flag": "gl_hu_dinner"},
    "galar_bede_mine2": {"flag": "gl_bede_mine2", "heal": True, "battle": {
        "name": "Bede", "class": "PKMN_TRAINER", "sprite": "bede.png", "is_boss_battle": True,
        "team": [577, 574, 2020, 856], "levels": [21, 22, 22, 23], "rewards": {"balls": 6},   # (Bulbapedia, part 7)
        "dialogue": {"player_won": ["Bede: ...I'm only here for the Chairman's Wishing Pieces. Remember that."],
                     "player_lost": ["Bede: Just as I thought. Pathetic."]}}},
    "galar_m2_yell": {"flag": "gl_m2_yell", "heal": True, "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [2033, 674], "levels": [22, 21],
        "rewards": {"balls": 3}, "battle_options": {
            "double": True,
            "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}",
                        "team": [831, 822, 817], "levels": [20, 21, 23],
                        "team_choice": {"810": [831, 822, 817], "813": [831, 822, 811], "816": [831, 822, 814]}},
            "second_trainer": {"name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png",
                               "team": [828, 510], "levels": [21, 22]}},
        "dialogue": {"player_won": ["Grunts: Not again! Scarper!"], "player_lost": ["Grunts: Team Yell rules the mine!"]}}},
    "galar_marnie_inn": {"flag": "defeated_marnie_motostoke", "heal": True, "battle": {   # (Bulbapedia, part 8)
        "name": "Marnie", "class": "PKMN_TRAINER", "sprite": "marnie.png", "is_boss_battle": True,
        "team": [453, 559, 877], "levels": [24, 24, 26], "rewards": {"balls": 6, "BURN_HEAL": 2},
        "dialogue": {"player_won": ["Marnie: Hm. You're good. Take these - Kabu's flames burn.",
                                    "Marnie: Get some sleep. Big day tomorrow, for both of us."],
                     "player_lost": ["Marnie: Not bad. Get some rest and try again."]}}},
    "galar_mo_mission": {"lines": ["Gym Trainer: Kabu's Gym mission! Earn five points from the wild Pokemon in the grass -"
                                   " beat one for a point, catch one for two.",
                                   "Gym Trainer: Into your uniform - and mind the heat!"],
                         "travel": "MOTOSTOKE", "land": ["gym", 21, 44]},   # (in from the field's south tunnel, 12-09)
    "galar_mo_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "MOTOSTOKE", "land": ["gym_pitch", 103, 76]},
    "galar_hl_sonia": {"lines": ["Sonia: Oh, hello! I'm reading up on Galar's history. This tapestry shows two heroes"
                                 " who saved Galar from the Darkest Day.", "Sonia: Something doesn't add up, though..."
                                 " Here - take these for the road.", "{player_name} received 2 Revives!"],
                       "gift_item": {"REVIVE": 2}, "flag": "gl_hl_sonia"},
    "galar_r6_yell_1": {"flag": "gl_r6_yell_1", "battle": {   # (Bulbapedia, part 10: the two grunts on Route 6's bridge)
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [434, 2033], "levels": [29, 30],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Gah! You're meant to be stuck in Hammerlocke!"],
                                              "player_lost": ["Grunt: Route 6 belongs to Team Yell!"]}}},
    "galar_r6_yell_2": {"flag": "gl_r6_yell_2", "battle": {
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [510], "levels": [30],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Fine! Go on, then. Marnie'll beat you anyway!"],
                                              "player_lost": ["Grunt: Team Yell! Team Yell!"]}}},
    "galar_r6_opal": {"lines": ["Opal: My, my. You saw those two off nicely. I'm Opal - Ballonlea's Gym Leader.",
                                "Opal: I'm looking for someone to take over my Gym. Someone with a little pink in them.",
                                "Opal: Here's my League Card, dearie. I'll see you in Ballonlea."], "flag": "gl_r6_opal"},
    "galar_hop_stow": {"flag": "defeated_hop_stow", "heal": True, "battle": {   # (Bulbapedia, part 11)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [845, 848, 843, 817], "levels": [28, 29, 30, 33],
        "team_choice": {"810": [845, 848, 843, 817], "813": [845, 848, 843, 811], "816": [845, 848, 843, 814]},
        "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Hop: Aw, man! Even with my new team... You're the real deal, mate.",
                                    "Hop: I won't give up, though. Not after Bede. See you at the stadium!"],
                     "player_lost": ["Hop: Yes! The new team works! I'm getting there!"]}}},
    "galar_st_opal": {"lines": ["Opal: Allister's Gym is up those stairs, dearie. He's a shy one - hides behind a mask.",
                                "Opal: Do take his League Card. And mind the ghosts."], "flag": "gl_st_opal"},
    "galar_st_opal_sw": {"lines": ["Opal: Bea's Gym is up those stairs, dearie. She trains day and night - hardly says a word.",
                                   "Opal: Do take her League Card. And mind her fists."], "flag": "gl_st_opal"},   # (Sword: Bea)
    "galar_st_mission": {"lines": ["Gym Trainer: Allister's Gym mission! Up the long hall in the dark - and the ghosts"
                                   " are watching.", "Gym Trainer: Into your uniform, Challenger!"],
                         "travel": "STOW_ON_SIDE", "land": ["gym", 17, 235]},
    "galar_st_mission_sw": {"lines": ["Gym Trainer: Bea's Gym mission! Ride the cup up the long hall - and watch out for the"
                                      " boxing gloves.", "Gym Trainer: Into your uniform, Challenger!"],
                            "travel": "STOW_ON_SIDE", "land": ["gym", 17, 235]},   # (Sword: "gym" becomes Bea's hall, gym_sw)
    "galar_st_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "STOW_ON_SIDE", "land": ["gym_pitch", 103, 76]},
    "galar_bede_stow": {"flag": "defeated_bede_stow", "heal": True, "battle": {   # (Bulbapedia, part 11: at the mural)
        "name": "Bede", "class": "PKMN_TRAINER", "sprite": "bede.png", "is_boss_battle": True,
        "team": [578, 575, 2020, 857], "levels": [32, 32, 33, 35], "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Bede: ...Impossible. The Chairman needs those Wishing Pieces. I'll get them myself!"],
                     "player_lost": ["Bede: Stay out of the Chairman's business."]}}},
    "galar_st_mural": {"lines": ["(Bede's Copperajah smashes into the mural - it crumbles away!)",
                                 "Chairman Rose: Bede! Wrecking a piece of Galar's history? I can't ignore that.",
                                 "Chairman Rose: Your Gym Challenge is over. You're disqualified.",
                                 "(Rose and Oleana lead Bede away. Behind the rubble stand two old statues...)",
                                 "Sonia: Two heroes... holding a sword and a shield! The history books left them out!",
                                 "Sonia: I've got to look into this. Here - thanks for being here.",
                                 "{player_name} received 2 Revives!"],
                       "gift_item": {"REVIVE": 2}, "flag": "saw_stow_murals"},
    "galar_bl_mission": {"lines": ["Gym Trainer: Welcome to Opal's Gym! She'll ask you questions while you battle.",
                                   "Gym Trainer: Into your uniform - and pay attention!"],
                         "travel": "BALLONLEA", "land": ["gym", 5, 22]},
    "galar_bl_room3": {"lines": ["Opal: Well answered. On to the last room, dearie."],
                       "travel": "BALLONLEA", "land": ["gym_3", 5, 22]},
    "galar_bl_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "BALLONLEA", "land": ["gym_pitch", 103, 76]},
    "galar_bl_ride": {"lines": ["Opal: The Fairy Badge suits you. Now - I've found my successor. That boy Bede.",
                                "Opal: He has a little pink in him, whether he likes it or not. I'm off to Hammerlocke"
                                " to collect him. You'll come too, dearie.",
                                "(Opal's Flying Taxi lifts off over Glimwood Tangle...)"],
                      "travel": "HAMMERLOCKE", "land": [None, 84, 40], "flag": "gl_bl_ride"},
    "galar_hop_r7": {"flag": "defeated_hop_route7", "heal": True, "battle": {   # (Bulbapedia, part 12: on Route 7's bridge)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [709, 631, 143, 836, 818], "levels": [34, 34, 35, 35, 37],
        "team_choice": {"810": [709, 631, 143, 836, 818], "813": [709, 631, 143, 836, 812], "816": [709, 631, 143, 836, 815]},
        "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Hop: Argh! Still not enough... I need to work out how I battle - not how Lee does.",
                                    "Hop: Circhester's up Route 8. I'll battle you again there, promise!"],
                     "player_lost": ["Hop: Yes! That's what I've been training for!"]}}},
    "galar_ci_mission": {"lines": ["Gym Trainer: Melony's Gym mission! Three icy fields full of pitfalls - find the safe"
                                   " way across. The last one's in a snowstorm!", "Gym Trainer: Into your uniform - wrap"
                                   " up warm!"], "travel": "CIRCHESTER", "land": ["gym", 12, 160]},
    "galar_ci_mission_sw": {"lines": ["Gym Trainer: Gordie's Gym mission! Three rocky fields full of pitfalls - find the safe"
                                      " way across. The last one's in a sandstorm!", "Gym Trainer: Into your uniform, Challenger!"],
                            "travel": "CIRCHESTER", "land": ["gym", 12, 160]},   # (Sword: "gym" becomes Gordie's hall, gym_sw)
    "galar_ci_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "CIRCHESTER", "land": ["gym_pitch", 103, 76]},
    "galar_ci_hop": {"lines": ["Hop: Oh - hey. I just lost to Melony. Her Ice types froze me solid.",
                               "Hop: She gave me her League Card anyway - here, you have it. Good luck in there!",
                               "{player_name} received Melony's League Card!"], "flag": "gl_ci_hop"},
    "galar_ci_hop_sw": {"lines": ["Hop: Oh - hey. I just lost to Gordie. His Rock types flattened me.",
                                  "Hop: He gave me his League Card anyway - here, you have it. Good luck in there!",
                                  "{player_name} received Gordie's League Card!"], "flag": "gl_ci_hop"},
    "galar_ci_restaurant": {"lines": ["Sonia: There you are! Six badges - brilliant! Sit down, have a bite.",
                                      "Sonia: I've been reading about the Hero's Bath out in the square. They say the"
                                      " hero rested there after the Darkest Day.",
                                      "Hop: Let's all go and have a look! Come on!"], "flag": "gl_ci_restaurant"},
    "galar_ci_bath": {"lines": ["Sonia: The statue in the bath shows the hero... but only one. The books said there"
                                " were two!", "Sonia: Something's been hidden. I'll keep digging.",
                                "Hop: I've worked it out, you know. I don't have to battle like Lee. I'll battle like"
                                " me!"], "flag": "saw_circhester_monument"},
    "galar_hop_circhester": {"flag": "defeated_hop_circhester", "heal": True, "battle": {   # (Bulbapedia, part 13)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [832, 823, 871, 143, 818], "levels": [40, 40, 39, 39, 41],
        "team_choice": {"810": [832, 823, 871, 143, 818], "813": [832, 823, 871, 143, 812], "816": [832, 823, 871, 143, 815]},
        "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Hop: You're the real deal, mate. But that felt like ME battling. I'm happy with that.",
                                    "Hop: Route 9's south, over the bridge. Spikemuth's at the end of it - Piers's Gym!"],
                     "player_lost": ["Hop: Yes! My own way works!"]}}},
    "galar_r9_yell": {"flag": "gl_r9_yell", "battle": {   # (Bulbapedia, part 13: the grunts holding up the bike doctor)
        "name": "Team Yell Grunt", "class": "TEAM_YELL", "sprite": "roughneck.png", "team": [2033, 675], "levels": [39, 40],
        "rewards": {"balls": 2}, "dialogue": {"player_won": ["Grunt: Aw, come on! Marnie's gonna be so cross..."],
                                              "player_lost": ["Grunt: Nobody gets to Spikemuth! Team Yell's orders!"]}}},
    "galar_r9_bike": {"lines": ["Doctor: Thank you! Those two wouldn't let me past - and my Drednaw was getting grumpy.",
                                "Doctor: I tune Rotom Bikes. Let me give yours a little something... There!",
                                "(The Rotom Bike can ride on water now!)",
                                "Doctor: Circhester Bay's south of here. Spikemuth's across the water."],
                      "flag": "gl_bike_water"},
    "galar_marnie_os": {"flag": "defeated_marnie_route9", "heal": True, "battle": {   # (Bulbapedia, part 13: round the back)
        "name": "Marnie", "class": "PKMN_TRAINER", "sprite": "marnie.png", "is_boss_battle": True,
        "team": [510, 454, 560, 877], "levels": [42, 43, 43, 44], "rewards": {"balls": 6},
        "movesets": {"510": ["FAKE-OUT", "TORMENT", "NASTY-PLOT", "SUCKER-PUNCH"], "454": ["VENOSHOCK", "SUCKER-PUNCH", "SWAGGER", "POISON-JAB"],
                     "560": ["BRICK-BREAK", "SCARY-FACE", "CRUNCH", "SWAGGER"], "877": ["QUICK-ATTACK", "TORMENT", "SPARK", "BITE"]},
        "dialogue": {"player_won": ["Marnie: ...Yeah. You're the real deal. Come on - I'll take you round the back way.",
                                    "Marnie: My brother Piers is Spikemuth's Gym Leader. Go and show him what you've got."],
                     "player_lost": ["Marnie: Sorry. Spikemuth can wait."]}}},
    "galar_sp_marnie": {"lines": ["Marnie: Welcome to Spikemuth. Not much, but it's home.",
                                  "Marnie: Team Yell made a mess of the Challenge. They think they're helping me...",
                                  "Marnie: The Gym's the street itself - get past everyone, and Piers is on the stage at"
                                  " the end. Here's his League Card.", "{player_name} received Piers's League Card!"],
                        "flag": "gl_sp_marnie"},
    "galar_os_leon": {"lines": ["Leon: There you are! I heard Team Yell kicked up a fuss out here. All sorted?",
                                "Leon: Seven badges! Raihan's Gym in Hammerlocke is the last one - the Route 9 Tunnel"
                                " goes back to Route 7.", "Leon: I'll check the tunnel first. Something felt off. See"
                                " you!"], "flag": "gl_os_leon"},
    # (Galar batch 8, 12-06: Raihan's Gym to the Champion; Bulbapedia's walkthrough parts 14-20, Shield's teams)
    "galar_hl_magnolia": {"lines": ["Leon: Pokemon have been Dynamaxing all over Galar - away from the Power Spots. A red light"
                                    " sets them off.", "Professor Magnolia: Chairman Rose asked me to look into it. I"
                                    " shouldn't worry too much, dears.", "Professor Magnolia: Sonia - see what the old"
                                    " stories say about the Darkest Day. That may be where the answer lies.",
                                    "Hop: I'm off back to Spikemuth for Piers! You've only got Raihan left - go get him!"],
                          "flag": "gl_hl_magnolia"},
    "galar_hl_mission": {"lines": ["Receptionist: Raihan's Gym has no mission. Three Double Battles in the Vault, then Raihan"
                                   " himself - two Pokemon at a time!", "Receptionist: Into your uniform, Challenger!"],
                         "travel": "HAMMERLOCKE", "land": ["gym", 9, 14]},
    "galar_hl_pitch": {"lines": ["(Out of the tunnel and onto the pitch - the crowd roars!)"],
                       "travel": "HAMMERLOCKE", "land": ["gym_pitch", 103, 115]},
    "galar_hl_coat": {"lines": ["Professor Magnolia: Eight badges! Well done, dear.",
                                "Professor Magnolia: Sonia, I've something for you too. Your own lab coat. You've earned"
                                " the title - Professor Sonia.", "Sonia: Gran...! I don't know what to say.",
                                "Hop: There you are! I beat Raihan too - eight badges! Let's catch the train to Wyndon!"],
                      "flag": "gl_hl_coat"},
    "galar_hl_train": {"lines": ["(All aboard for Wyndon! The train climbs into the snowy hills...)",
                                 "(...and stops at White Hill Station. Route 10 leads on to Wyndon.)"],
                       "travel": "GALAR_ROUTE_10", "land_floor": [1, 10, 4], "flag": "gl_r10_in"},
    "galar_wy_semis": {"lines": ["Receptionist: Welcome to the Champion Cup! The semi-finals start now.",
                                 "Receptionist: Into the locker room, please - your first opponent is Marnie!"],
                       "travel": "WYNDON", "land": ["locker", 10, 14]},
    "galar_wy_to_pitch": {"lines": ["League staff: You're on! Out onto the pitch!"],
                          "travel": "WYNDON", "land": ["pitch", 104, 150]},
    "galar_wy_marnie": {"flag": "defeated_marnie_semis", "heal": True, "battle": {   # (Bulbapedia, part 16)
        "name": "Marnie", "class": "PKMN_TRAINER", "sprite": "marnie.png", "is_boss_battle": True,
        "team": [510, 454, 560, 877, 861], "levels": [47, 47, 47, 48, 49], "rewards": {"balls": 8},
        "movesets": {"510": ["FAKE-OUT", "TORMENT", "NASTY-PLOT", "SNARL"], "454": ["VENOSHOCK", "SUCKER-PUNCH", "SWAGGER", "TOXIC"],
                     "560": ["SWAGGER", "SCARY-FACE", "BRICK-BREAK", "CRUNCH"], "877": ["BULLET-SEED", "TORMENT", "SPARK", "BITE"],
                     "861": ["SPIRIT-BREAK", "DARKEST-LARIAT", "BULK-UP", "TORMENT"]},
        "dialogue": {"player_won": ["Marnie: ...That's it, then. You were better.",
                                    "Marnie: Piers and me'll be watching from the stands. Win it for both of us."],
                     "player_lost": ["Marnie: Sorry. I'm not stopping here."]}}},
    "galar_wy_hop": {"flag": "defeated_hop_semis", "heal": True, "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [832, 823, 871, 143, 818], "levels": [48, 48, 47, 47, 49],
        "team_choice": {"810": [832, 823, 871, 143, 818], "813": [832, 823, 871, 143, 812], "816": [832, 823, 871, 143, 815]},
        "rewards": {"balls": 8},
        "dialogue": {"player_won": ["Hop: That's it... I gave it everything, and you still won. You really are something.",
                                    "Hop: Go and beat Lee. For both of us!"],
                     "player_lost": ["Hop: I did it! The final's mine!"]}}},
    "galar_wy_after_semis": {"lines": ["Leon: What a pair of battles! I'll see you in the final, Champion-to-be.",
                                       "(Back at the hotel, a reporter catches you in the lobby...)",
                                       "Hop: No more questions! We've got a dinner with Lee.",
                                       "(But Leon never turns up. Instead...)",
                                       "Piers: Your Champion's gone to Rose Tower. Didn't look happy, either.",
                                       "Piers: I'll show you the way. Meet me outside."],
                             "travel": "WYNDON", "land": [None, 9, 11], "flag": "gl_wy_dinner"},
    "galar_wy_oleana": {"lines": ["Piers: Right then. Rose Tower's past the station - the monorail.",
                                  "Oleana: I'm afraid not. The Chairman and the Champion are in an important meeting.",
                                  "Oleana: The monorail needs a key. I've given it to a member of staff - one of the League"
                                  " staff out there. Good luck finding him.",
                                  "Marnie: Team Yell'll help. Look for the one in odd sunglasses."],
                        "flag": "gl_wy_oleana"},
    "galar_wy_eric_1": {"flag": "gl_wy_eric_1", "battle": {
        "name": "Macro Cosmos's Eric", "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [2019, 632],
        "levels": [47, 47], "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Eric: Th-that won't happen again! Bye!"], "player_lost": ["Eric: The key stays with me!"]}}},
    "galar_wy_eric_2": {"flag": "gl_wy_eric_2", "battle": {
        "name": "Macro Cosmos's Eric", "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [303, 530],
        "levels": [47, 47], "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Eric: Not again! I'm off!"], "player_lost": ["Eric: Ha! Fooled you!"]}}},
    "galar_wy_eric_3": {"flag": "gl_wy_eric_3", "battle": {
        "name": "Macro Cosmos's Eric", "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [597, 208],
        "levels": [47, 47], "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Eric: You'll never get the key! ...To the station!"],
                     "player_lost": ["Eric: Back to work, then."]}}},
    "galar_wy_key": {"lines": ["Piers: Oi! Everyone! Spikemuth's finest - a free gig, right here!",
                               "(The station fills with fans. In the crush, Eric drops the key - Marnie grabs it.)",
                               "Marnie: Got it. To the monorail - go!"], "flag": "gl_wy_key"},
    "galar_wy_monorail": {"lines": ["(The monorail glides up to Rose Tower's plaza.)"],
                          "travel": "WYNDON", "land": ["plaza", 20, 31]},
    "galar_wy_monorail_back": {"lines": ["(Back down the monorail to Wyndon.)"], "travel": "WYNDON", "land": ["station", 12, 10]},
    "galar_rt_elijah": {"flag": "gl_rt_elijah", "battle": {
        "name": "Macro Cosmos's Elijah", "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [632], "levels": [48],
        "rewards": {"balls": 3}, "dialogue": {"player_won": ["Elijah: ...Fine. The lift's all yours."],
                                              "player_lost": ["Elijah: No visitors. Chairman's orders."]}}},
    "galar_rt_up": {"lines": ["(Hop jumps into the lift with you. Up it goes...)"],
                    "travel": "WYNDON", "land": ["rose_office", 16, 24]},
    "galar_rt_top": {"lines": ["(The lift rises to the top of Rose Tower.)"], "travel": "WYNDON", "land": ["rose_top", 104, 109]},
    "galar_rt_down": {"lines": ["(Down to the lobby.)"], "travel": "WYNDON", "land": ["rose_lobby", 21, 21]},
    "galar_rt_oleana": {"flag": "gl_rt_oleana", "heal": True, "battle": {   # (Bulbapedia, part 17)
        "name": "Oleana", "class": "MACRO_COSMOSS", "sprite": "oleana.png", "is_boss_battle": True,
        "team": [478, 763, 758, 350, 569], "levels": [50, 50, 50, 51, 52], "rewards": {"balls": 8},
        "movesets": {"478": ["HEX", "ICY-WIND", "WILL-O-WISP", "DOUBLE-TEAM"], "763": ["TROP-KICK", "STOMP", "ATTRACT", "ACROBATICS"],
                     "758": ["VENOSHOCK", "INCINERATE", "POISON-GAS", "DRAGON-PULSE"],
                     "350": ["SURF", "SAFEGUARD", "AQUA-RING", "RECOVER"],
                     "569": ["GUNK-SHOT", "STOMPING-TANTRUM", "ROCK-BLAST", "TOXIC-SPIKES"]},
        "dialogue": {"player_won": ["Oleana: ...I couldn't stop you. But it hardly matters.",
                                    "Oleana: The Chairman has all the Wishing Stars he needs."],
                     "player_lost": ["Oleana: Efficient. The Chairman will be pleased."]}}},
    "galar_rt_rose": {"lines": ["Chairman Rose: In a thousand years, Galar's energy will run out. I must act now!",
                                "Leon: Chairman, please. Wait till after the final tomorrow. Then I'll help.",
                                "Chairman Rose: ...Very well. Tomorrow, then.",
                                "Leon: Sorry about dinner! Get some sleep - I'll see you in the final.",
                                "(Back to the hotel for the night...)"],
                      "travel": "WYNDON", "land": ["hotel", 18, 20], "flag": "gl_rt_done"},
    "galar_wy_finals": {"lines": ["League staff: Good morning! The Champion Cup finals start today. The stadium's waiting!",
                                  "(In the locker room, the Gym Leaders are getting ready for the opening ceremony.)"],
                        "travel": "WYNDON", "land": ["locker", 10, 14], "flag": "gl_wy_finals"},
    "galar_wy_bede": {"flag": "defeated_bede_finals", "heal": True, "battle": {   # (Bulbapedia, part 18)
        "name": "Bede", "class": "GYM_LEADER", "sprite": "bede.png", "is_boss_battle": True,
        "team": [303, 282, 2021, 858], "levels": [51, 51, 52, 53], "rewards": {"balls": 8},
        "movesets": {"303": ["PLAY-ROUGH", "IRON-HEAD", "CRUNCH"], "282": ["DAZZLING-GLEAM", "PSYCHIC", "CALM-MIND", "WISH"],
                     "2021": ["PSYCHO-CUT", "TAKE-DOWN", "DAZZLING-GLEAM", "QUICK-ATTACK"],
                     "858": ["PSYCHIC", "DAZZLING-GLEAM", "CALM-MIND", "MYSTICAL-FIRE"]},
        "dialogue": {"intro": ["Bede: I should never have been thrown out! Beat me, or I'll take your place in the finals!"],
                     "player_won": ["Bede: ...I lost. Fine. I'll train harder than ever - and take over from Opal one day!"],
                     "player_lost": ["Bede: See? I belong here!"]}}},
    "galar_wy_nessa": {"flag": "defeated_nessa_finals", "heal": True, "battle": {
        "name": "Gym Leader Nessa", "class": "GYM_LEADER", "sprite": "nessa.png", "is_boss_battle": True,
        "team": [768, 279, 847, 119, 834], "levels": [51, 51, 52, 52, 53], "rewards": {"balls": 8},
        "movesets": {"768": ["FIRST-IMPRESSION", "LIQUIDATION", "SWORDS-DANCE", "SHADOW-CLAW"],
                     "279": ["ROOST", "AIR-SLASH", "WATER-PULSE", "TAILWIND"],
                     "847": ["LIQUIDATION", "THROAT-CHOP", "ICE-FANG", "DRILL-RUN"],
                     "119": ["SMART-STRIKE", "MEGAHORN", "AQUA-RING", "WATERFALL"],
                     "834": ["LIQUIDATION", "JAW-LOCK", "ROCK-TOMB", "CRUNCH"]},
        "dialogue": {"player_won": ["Nessa: You've come a long way since Hulbury. Go and win the whole thing!"],
                     "player_lost": ["Nessa: Washed away!"]}}},
    "galar_wy_allister": {"flag": "defeated_allister_finals", "heal": True, "battle": {
        "name": "Gym Leader Allister", "class": "GYM_LEADER", "sprite": "sd_allister.png", "is_boss_battle": True,
        "team": [477, 609, 864, 855, 94], "levels": [52, 52, 53, 53, 54], "rewards": {"balls": 8},
        "movesets": {"477": ["SHADOW-PUNCH", "THUNDER-PUNCH", "ROCK-TOMB", "DISABLE"],
                     "609": ["SHADOW-BALL", "MYSTICAL-FIRE", "WILL-O-WISP"],
                     "864": ["HEX", "STRENGTH-SAP", "ANCIENT-POWER", "AMNESIA"],
                     "855": ["SHADOW-BALL", "PROTECT", "NASTY-PLOT", "GIGA-DRAIN"],
                     "94": ["SHADOW-BALL", "SLUDGE-BOMB", "DARK-PULSE", "HYPNOSIS"]},
        "dialogue": {"player_won": ["Allister: ...You're really strong. The mask says so too."],
                     "player_lost": ["Allister: I... I won?"]}}},
    "galar_wy_bea": {"flag": "defeated_allister_finals", "heal": True, "battle": {   # (Sword's fourth finals battle; Bulbapedia,
        "name": "Gym Leader Bea", "class": "GYM_LEADER", "sprite": "bea_fighting_allister_ghost.png", "is_boss_battle": True,   # part 18)
        "team": [701, 853, 865, 870, 68], "levels": [52, 52, 53, 53, 54], "rewards": {"balls": 8},
        "movesets": {"701": ["FLYING-PRESS", "HIGH-JUMP-KICK", "BOUNCE"], "853": ["OCTOLOCK", "SUBMISSION", "BIND", "MEGA-PUNCH"],
                     "865": ["LEAF-BLADE", "SLAM", "BRICK-BREAK", "BRUTAL-SWING"],
                     "870": ["NO-RETREAT", "BULK-UP", "CLOSE-COMBAT", "ROCK-TOMB"],
                     "68": ["CROSS-CHOP", "REVENGE", "FIRE-PUNCH", "STRENGTH"]},
        "dialogue": {"player_won": ["Bea: ...My training wasn't enough. Not yet. Go - win it all."],
                     "player_lost": ["Bea: Training never lies."]}}},
    "galar_wy_raihan": {"flag": "defeated_raihan_finals", "heal": True, "battle": {
        "name": "Gym Leader Raihan", "class": "GYM_LEADER", "sprite": "raihan.png", "is_boss_battle": True,
        "team": [324, 706, 776, 330, 884], "levels": [53, 54, 54, 54, 55], "rewards": {"balls": 8},
        "movesets": {"324": ["LAVA-PLUME", "BODY-PRESS", "SOLAR-BEAM", "YAWN"], "706": ["RAIN-DANCE", "SURF", "THUNDER", "MUDDY-WATER"],
                     "776": ["SUNNY-DAY", "DRAGON-PULSE", "SHELL-TRAP", "FIRE-BLAST"],
                     "330": ["SANDSTORM", "DRAGON-CLAW", "EARTHQUAKE", "CRUNCH"],
                     "884": ["DRAGON-CLAW", "BODY-PRESS", "STONE-EDGE", "IRON-HEAD"]},
        "dialogue": {"player_won": ["Raihan: Again?! Fine - go and beat Leon. Somebody has to!"],
                     "player_lost": ["Raihan: Now THAT'S a selfie!"]}}},
    "galar_wy_darkest": {"lines": ["Leon: Welcome, everyone, to the Championship Match!",
                                   "(The big screen flickers. Chairman Rose's face fills it.)",
                                   "Chairman Rose: Sorry, Leon. I can't wait a thousand years - or one more day. The Darkest"
                                   " Day starts now!",
                                   "(Beams of red light burst from the stadiums all over Galar!)",
                                   "Leon: He's in Hammerlocke! I'll stop him - you two stay safe!",
                                   "Hop: Stay safe? No chance. The Pokemon in the Weald - the ones from the old stories!"
                                   " Let's go!", "(You and Hop race home to Postwick...)"],
                          "travel": "POSTWICK", "land": [None, 4, 18], "flag": "gl_wy_darkest"},
    "galar_pw_sonia": {"lines": ["Mum: There you are! Sonia's here - she's been in the Weald all morning.",
                                 "Sonia: The legends were true. Two Pokemon saved Galar in the Darkest Day - with a sword"
                                 " and a shield. They're in the Weald!",
                                 "Sonia: Take these. You'll need them.", "{player_name} received 3 Max Revives!"],
                       "gift_item": {"MAX_REVIVE": 3}, "flag": "gl_pw_sonia"},
    "galar_wd_dogs": {"lines": ["Hop: The fog's thicker than the first time... like when we saw that Pokemon.",
                                "(Two great Pokemon step out of the mist - one with a sword in its jaws, one with a shield"
                                " on its chest. Then the fog swallows them.)",
                                "Sonia: Zacian and Zamazenta. That's what the old books call them.",
                                "Hop: They went further in! Come on!"], "flag": "gl_wd_dogs"},
    "galar_wd_rusted": {"lines": ["(On the old stone altar lie a rusted sword and a rusted shield.)",
                                  "{player_name} took the Rusted Shield!", "Hop: Then the sword's mine. Hammerlocke -"
                                  " that's where Rose is. Let's take a Flying Taxi!",
                                  "(The Corviknight taxi carries you over Galar to Hammerlocke...)"],
                        "gift_item": {"RUSTED_SHIELD": 1}, "travel": "HAMMERLOCKE", "land": [None, 84, 40],
                        "flag": "gl_wd_rusted"},
    "galar_wd_rusted_sw": {"lines": ["(On the old stone altar lie a rusted sword and a rusted shield.)",
                                     "{player_name} took the Rusted Sword!", "Hop: Then the shield's mine. Hammerlocke -"
                                     " that's where Rose is. Let's take a Flying Taxi!",
                                     "(The Corviknight taxi carries you over Galar to Hammerlocke...)"],
                           "gift_item": {"RUSTED_SWORD": 1}, "travel": "HAMMERLOCKE", "land": [None, 84, 40],
                           "flag": "gl_wd_rusted"},   # (Sword: the Rusted Sword; Hop takes the shield)
    "galar_hl_plant": {"lines": ["Raihan: Hammerlocke's been cleared out. Leon's already gone in.",
                                 "Oleana: The Chairman's woken it - Eternatus. The power plant under the stadium could"
                                 " collapse with him inside!", "Oleana: Please. Take the lift down."],
                       "travel": "HAMMERLOCKE", "land": ["energy_plant", 9, 25], "flag": "gl_hl_plant"},
    "galar_ep_rose": {"flag": "gl_ep_rose", "heal": True, "battle": {   # (Bulbapedia, part 19)
        "name": "Chairman Rose", "class": "MACRO_COSMOSS", "sprite": "rose.png", "is_boss_battle": True,
        "team": [589, 598, 863, 601, 879], "levels": [55, 55, 55, 56, 57], "rewards": {"balls": 10},
        "movesets": {"589": ["DRILL-RUN", "IRON-HEAD", "MEGAHORN", "SWORDS-DANCE"], "598": ["GYRO-BALL", "POWER-WHIP", "BODY-PRESS", "CURSE"],
                     "863": ["IRON-HEAD", "SCREECH", "SHADOW-CLAW", "THROAT-CHOP"],
                     "601": ["GEAR-GRIND", "SHIFT-GEAR", "WILD-CHARGE", "ASSURANCE"],
                     "879": ["HEAVY-SLAM", "IRON-HEAD", "HIGH-HORSEPOWER", "ZEN-HEADBUTT"]},
        "dialogue": {"intro": ["Chairman Rose: Galar's future needs Eternatus's power. If I must battle a child to save it -"
                               " so be it!"],
                     "player_won": ["Chairman Rose: ...Remarkable. Go up, then. Leon is on the roof."],
                     "player_lost": ["Chairman Rose: The future will thank me."]}}},
    "galar_ep_lift": {"lines": ["(The lift shoots up to the roof of the Energy Plant.)"],
                      "travel": "HAMMERLOCKE", "land": ["summit", 15, 26]},
    "galar_eternatus_1": {"lines": ["Leon: You came! There's no need - Charizard and I have this. Go, Poke Ball!",
                                    "(Eternatus bursts out of the ball at once!)"],
                          "world": "galar_story", "boss": {"id": 890, "level": 60, "flag": "gl_eternatus_1"}},
    "galar_eternatus_2": {"lines": ["(Eternatus soaks up the red light - and swells into its Eternamax form!)",
                                    "Hop: Our attacks aren't doing anything! The sword and shield... let's try them!",
                                    "(Zacian and Zamazenta race in! They take up the sword and shield - and are crowned!)"],
                          "world": "galar_story", "boss": {"id": 8003, "level": 60, "flag": "gl_eternatus_2", "partners": "eternamax"}},
    "galar_eternatus_catch": {"lines": ["(Eternatus sinks down, worn out. Now - throw a Poke Ball!)",
                                        "Gotcha! Eternatus was caught!",
                                        "(Zacian and Zamazenta look back once, then bound away into the sky.)",
                                        "(Three days later...)"],
                              "gift_pokemon": 890, "gift_level": 60, "travel": "WYNDON", "land": ["hotel", 18, 20],
                              "flag": "gl_eternatus"},
    "galar_wy_champ_day": {"lines": ["Hop: Everyone's talking about it - Rose turned himself in!",
                                     "Hop: And Lee's waiting. The Championship Match is back on. Go on - the stadium!"],
                           "flag": "gl_wy_champ_day"},
    "galar_wy_to_final": {"lines": ["Receptionist: The Champion is ready for you. Into your uniform - this is it!"],
                          "travel": "WYNDON", "land": ["pitch", 104, 150]},
    "galar_wy_leon": {"flag": "beat_galar_champion", "heal": True, "battle": {   # (Bulbapedia, part 20)
        "name": "Champion Leon", "class": "CHAMPION", "sprite": "leon.png", "is_boss_battle": True,
        "team": [681, 887, 612, 537, 815, 6], "levels": [62, 62, 63, 64, 64, 65],
        "team_choice": {"810": [681, 887, 612, 537, 815, 6], "813": [681, 887, 612, 866, 818, 6],
                        "816": [681, 887, 612, 464, 812, 6]},
        "rewards": {"balls": 20},
        "movesets": {"681": ["KINGS-SHIELD", "SHADOW-BALL", "SACRED-SWORD", "FLASH-CANNON"],
                     "887": ["SHADOW-BALL", "FLAMETHROWER", "THUNDERBOLT", "DRAGON-BREATH"],
                     "612": ["POISON-JAB", "IRON-TAIL", "OUTRAGE", "EARTHQUAKE"], "537": ["TOXIC", "DRAIN-PUNCH", "LIQUIDATION", "EARTHQUAKE"],
                     "815": ["PYRO-BALL", "FEINT", "ACROBATICS", "QUICK-ATTACK"], "6": ["FIRE-BLAST", "AIR-SLASH", "SOLAR-BEAM", "ANCIENT-POWER"],
                     "866": ["TEETER-DANCE", "PSYCHIC", "FREEZE-DRY", "THUNDERBOLT"], "818": ["SNIPE-SHOT", "DARK-PULSE", "MUD-SHOT", "TEARFUL-LOOK"],
                     "464": ["EARTHQUAKE", "STONE-EDGE", "MEGAHORN", "HEAT-CRASH"], "812": ["DRUM-BEATING", "KNOCK-OFF", "HIGH-HORSEPOWER", "ENDEAVOR"]},
        "dialogue": {"intro": ["Leon: The whole of Galar's watching. You saved it - now let's give them a battle!",
                               "Leon: Champion time!"],
                     "player_won": ["Leon: ...That was the best battle of my life. Thank you.",
                                    "Leon: Galar - meet your new Champion!"],
                     "player_lost": ["Leon: Champion time - still mine! Come back when you're ready."]}}},
    # ---------------------------------------------------------------- Galar batch 9: the post-game (Bulbapedia parts 21-25)
    # (G4 12-14: the end credits - the Maximizers play Hulbury's harbour, then you're home in Postwick, as Shield)
    "galar_credits": {"lines": ["(The celebrations go on long into the night...)"], "travel": "HULBURY", "land": [None, 27, 46]},
    "galar_credits_home": {"lines": ["(Some days later, at home in Postwick...)"], "travel": "POSTWICK", "land": [None, 4, 18],
                           "flag": "gl_credits"},
    "galar_pg_master": {"lines": ["Professor Magnolia: Our new Champion! Galar owes you a great deal, dear.",
                                  "Professor Magnolia: Please - take this. A Master Ball. It catches any Pokemon at all.",
                                  "{player_name} received a Master Ball!",
                                  "Professor Magnolia: Hop's at the Slumbering Weald, I believe. Thinking, he said."],
                        "gift_item": {"MASTER_BALL": 1}, "flag": "gl_pg_master"},
    "galar_pg_charmander": {"lines": ["(A Poke Ball on Leon's desk, and a note: \"For the new Champion. Look after it - Leon.\")",
                                      "{player_name} received a Charmander!"],
                            "gift_pokemon": 4, "gift_level": 10, "flag": "gl_pg_charmander"},
    "galar_pg_hop1": {"flag": "gl_pg_hop1", "heal": True, "battle": {   # (Bulbapedia, part 21)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [832, 823, 871, 143, 845, 818], "levels": [59, 59, 58, 58, 58, 60],
        "team_choice": {"810": [832, 823, 871, 143, 845, 818], "813": [832, 823, 871, 143, 845, 812],
                        "816": [832, 823, 871, 143, 845, 815]},
        "rewards": {"balls": 10},
        "dialogue": {"intro": ["{rival_name}: Champion! I knew you'd do it. ...I've been thinking a lot, out here.",
                               "{rival_name}: But first - one more battle. As rivals!"],
                     "player_won": ["{rival_name}: Yeah... you really are the Champion."],
                     "player_lost": ["{rival_name}: Ha! Don't let the title go to your head!"]}}},
    "galar_pg_shielbert_1": {"lines": ["Sonia: There you two are! Congratulations, Champion - and guess what? I'm a Professor"
                                       " now! Gran passed the job on.", "Sonia: Let's put the Rusted Sword and Shield back where they"
                                       " belong.", "(You lay them on the altar again.)",
                                       "???: Hold it right there! Those relics belong to us!",
                                       "Sordward: We are Sordward and Shielbert - descendants of the first kings of Galar!",
                                       "Shielbert: Your book is full of lies, Professor. We'll be taking these. Unless..."],
                             "flag": "gl_pg_brother1", "heal": True, "battle": {   # (Shield: Shielbert; part 21)
        "name": "Shielbert", "class": "PKMN_TRAINER", "sprite": "shielbert.png", "is_boss_battle": True,
        "team": [865, 437, 870, 601], "levels": [60, 60, 60, 60], "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Shielbert: Hmph. Keep the shield, then. Brother - we have the sword!",
                                    "(Hop lost his battle with Sordward. The brothers make off with the Rusted Sword;"
                                    " Hop runs after them.)", "Sonia: Meet me at the lab in Wedgehurst!"],
                     "player_lost": ["Shielbert: The shield is ours by right!"]}}},
    "galar_pg_lab1": {"lines": ["Sonia: Meet my new assistant! I can't run the lab on my own now.",
                                "Sonia: And this is my Power Spot Detector. If those two are up to something, it'll show up"
                                " here...", "Sonia: There! A huge reading at Turffield Stadium. Go - I'll call you!"],
                      "flag": "gl_pg_lab1"},
    "galar_pg_turffield": {"lines": ["Milo: Oh, thank goodness! A Dynamax Pokemon came charging into our exhibition match!",
                                     "Piers: Nobody Dynamaxed it. It just... grew. Mind yourself.",
                                     "{rival_name}: I chased those weirdos here - they got away in the panic. Let's calm it down!",
                                     "(A Dynamax Tsareena rages on the pitch!)"],
                           "world": "galar_story", "boss": {"id": 763, "level": 62, "flag": "gl_pg_turffield", "partners": "pg_milo",
                                "win_lines": ["(The Dynamax Tsareena shrank back to its normal size.)", "Milo: Thank you! Here - my rare League Card.", "{player_name} received Milo's rare League Card!"]}},
    "galar_pg_hulbury": {"lines": ["Nessa: You came! Something's gone wild on my pitch - a Gyarados, huge!",
                                   "Nessa: Drednaw and I are with you. Let's go!", "(A Dynamax Gyarados thrashes on the pitch!)"],
                         "world": "galar_story", "boss": {"id": 130, "level": 62, "flag": "gl_pg_hulbury", "partners": "pg_nessa",
                                "win_lines": ["(The Dynamax Gyarados shrank back to its normal size.)", "Nessa: Thank you! Here - my rare League Card.", "{player_name} received Nessa's rare League Card!"]}},
    "galar_pg_motostoke": {"lines": ["Kabu: The pitch is ablaze - a Torkoal that Dynamaxed by itself.",
                                     "Kabu: Centiskorch will stand with you. Together!", "(A Dynamax Torkoal glows on the pitch!)"],
                           "world": "galar_story", "boss": {"id": 324, "level": 62, "flag": "gl_pg_motostoke", "partners": "pg_kabu",
                                "win_lines": ["(The Dynamax Torkoal shrank back to its normal size.)", "Kabu: Thank you! Here - my rare League Card.", "{player_name} received Kabu's rare League Card!"]}},
    "galar_pg_lab2": {"lines": ["Sordward: The Wishing Stars, Professor. Hand them over!",
                                "Sonia: Not a chance! Gran, tell them!", "Professor Magnolia: Certainly not.",
                                "{rival_name}: Oi, you weirdos! Leave them alone!",
                                "Shielbert: Weirdos?! Then we'll battle you both!"],
                      "flag": "gl_pg_lab2", "heal": True, "battle": {   # (part 22: a Multi Battle with Hop)
        "name": "Sordward", "class": "PKMN_TRAINER", "sprite": "sordward.png", "team": [768, 680, 625],
        "levels": [62, 62, 62], "rewards": {"balls": 10},
        "battle_options": {"double": True,
                           "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}",
                                       "team": [832, 823, 818], "levels": [61, 61, 62],
                                       "team_choice": {"810": [832, 823, 818], "813": [832, 823, 812], "816": [832, 823, 815]}},
                           "second_trainer": {"name": "Shielbert", "class": "PKMN_TRAINER", "sprite": "shielbert.png",
                                              "team": [437, 870, 601], "levels": [62, 60, 60]}},
        "dialogue": {"player_won": ["Assistant: Thanks for the distraction! The Wishing Stars - got them!",
                                    "Sonia: My assistant?! You were working for them all along?!",
                                    "Sordward: Now every stadium with a Power Spot shall have its Dynamax disaster!",
                                    "(The three run off. Stow-on-Side, Ballonlea, Circhester and Hammerlocke are in danger!)"],
                     "player_lost": ["Sordward: Ha! Royalty wins again!"]}}},
    "galar_pg_stow": {"lines": ["Allister: ...It's a Dusknoir. It got big all by itself. Please... help it."],
                      "world": "galar_story", "boss": {"id": 477, "level": 62, "flag": "gl_pg_stow",
                                "win_lines": ["(The Dynamax Dusknoir shrank back to its normal size.)", "Allister: Thank you! Here - my rare League Card.", "{player_name} received Allister's rare League Card!"]}},
    "galar_pg_circhester": {"lines": ["Melony: A Froslass on my pitch, Dynamaxed and frightened. Gently, now!"],
                            "world": "galar_story", "boss": {"id": 478, "level": 62, "flag": "gl_pg_circhester",
                                "win_lines": ["(The Dynamax Froslass shrank back to its normal size.)", "Melony: Thank you! Here - my rare League Card.", "{player_name} received Melony's rare League Card!"]}},
    "galar_pg_hammerlocke": {"lines": ["Raihan: Haxorus went huge on the pitch. You take it - I'll keep the crowd back!"],
                             "world": "galar_story", "boss": {"id": 612, "level": 62, "flag": "gl_pg_hammerlocke",
                                "win_lines": ["(The Dynamax Haxorus shrank back to its normal size.)", "Raihan: Thank you! Here - my rare League Card.", "{player_name} received Raihan's rare League Card!"]}},
    "galar_pg_bede": {"flag": "gl_pg_ballonlea", "heal": True, "battle": {   # (part 23: Bede's already calmed his pitch)
        "name": "Gym Leader Bede", "class": "GYM_LEADER", "sprite": "bede.png", "is_boss_battle": True,
        "team": [303, 282, 2021, 858], "levels": [61, 61, 62, 63], "rewards": {"balls": 10},
        "dialogue": {"intro": ["Bede: The Dynamax Pokemon? I dealt with them myself. What I want is a battle with you!"],
                     "player_won": ["Bede: ...Fine. Opal would say I've a lot left to learn.", "Bede: Take my rare League Card. Don't make me regret it.",
                                   "{player_name} received Bede's rare League Card!"],
                     "player_lost": ["Bede: Ha! A Champion, beaten by a Gym Leader!"]}}},
    "galar_pg_plant": {"lines": ["Sonia: The lift to the Energy Plant won't open... Yamper - a jolt, please!",
                                 "(Yamper's spark opens the doors.)", "Sonia: Go! Stop them!"],
                       "travel": "HAMMERLOCKE", "land": ["energy_plant", 9, 24], "flag": "gl_pg_plant"},
    "galar_pg_shielbert_2": {"flag": "gl_pg_brother2", "heal": True, "battle": {   # (part 24)
        "name": "Shielbert", "class": "PKMN_TRAINER", "sprite": "shielbert.png", "is_boss_battle": True,
        "team": [865, 437, 870, 601], "levels": [64, 64, 64, 64], "rewards": {"balls": 12},
        "dialogue": {"intro": ["Shielbert: We Dynamaxed the stadiums' Pokemon to test it. Now my brother's on the roof with"
                               " the legend of the sword. When it rampages, Galar will see its heroes are frauds!"],
                     "player_won": ["Shielbert: Too late! Listen - the howl from the roof!"],
                     "player_lost": ["Shielbert: Royalty prevails!"]}}},
    "galar_pg_roof": {"lines": ["(The lift rises to the Energy Plant's roof.)"],
                      "travel": "HAMMERLOCKE", "land": ["summit", 15, 25]},
    "galar_pg_zacian": {"lines": ["Sordward: Behold! Zacian, maddened by Galar particles! Only you can stop it!",
                                  "(Zacian charges!)"],
                        "world": "galar_story", "boss": {"id": 888, "level": 70, "flag": "gl_pg_mad"}},
    "galar_pg_zamazenta": {"lines": ["(Zacian lunges at Hop - and Zamazenta crashes down between them! Zacian flees.)",
                                     "{rival_name}: I'll take the sword back to the altar. Maybe it'll calm down...",
                                     "(Zamazenta, crowned, turns to face you. It wants to battle!)"],
                           "world": "galar_story", "boss": {"id": 8002, "level": 70, "flag": "gl_pg_crowned", "catch": True}},
    "galar_pg_piers": {"lines": ["Sordward: We... were wrong. Those were true heroes.",
                                 "Piers: Right. You two are coming with me to the police.",
                                 "Piers: Cheers for today. My rare League Card - keep it.", "{player_name} received Piers's rare League Card!",
                                 "(Your phone rings: Hop. \"Come to the Weald - quick!\")"],
                       "flag": "gl_pg_piers"},
    "galar_pg_hop_final": {"flag": "gl_pg_hop_final", "heal": True, "battle": {   # (part 24: Hop caught Zacian)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [832, 143, 871, 823, 818, 888], "levels": [69, 68, 68, 69, 70, 70],
        "team_choice": {"810": [832, 143, 871, 823, 818, 888], "813": [832, 143, 871, 823, 812, 888],
                        "816": [832, 143, 871, 823, 815, 888]},
        "rewards": {"balls": 15},
        "dialogue": {"intro": ["{rival_name}: Zacian let me catch it - can you believe it?! One last battle. Everything we've got!"],
                     "player_won": ["{rival_name}: ...I get it now. I don't want to be Champion. I want to help people and"
                                    " Pokemon - like a Professor!", "Sonia: Then be my assistant!",
                                    "{rival_name}: Really?! Yes! ...We'll always be rivals, though. Shake on it!",
                                    "Leon: Hop... I'm proud of you.",
                                    "{rival_name}: Oh - and here! My rare League Card. Champion's rival edition!", "{player_name} received {rival_name}'s rare League Card!"],
                     "player_lost": ["{rival_name}: Zacian and me - unstoppable!"]}}},
    "galar_pg_marnie": {"flag": "gl_pg_marnie", "heal": True, "battle": {   # (part 25: Spikemuth's new Gym Leader)
        "name": "Gym Leader Marnie", "class": "GYM_LEADER", "sprite": "marnie.png", "is_boss_battle": True,
        "team": [510, 454, 560, 877, 861], "levels": [59, 59, 59, 60, 60], "rewards": {"balls": 10},
        "dialogue": {"intro": ["Marnie: I'm Spikemuth's Gym Leader now. Fancy an exhibition match, Champion?"],
                     "player_won": ["Marnie: Still the Champion. Come back an' spar any time.", "Marnie: Here - my rare League Card.",
                                     "{player_name} received Marnie's rare League Card!"],
                     "player_lost": ["Marnie: Spikemuth's tougher than it looks."]}}},
    # Sword's side of the post-game (galar_sword_research.md; Bulbapedia parts 21-24): Sordward at the altar and the plant
    # (Shielbert takes Hop), Bea's / Gordie's stadiums, Zamazenta maddened and Zacian crowned, Hop's Zamazenta.
    "galar_pg_brother1_sw": {"lines": ["Sonia: There you two are! Congratulations, Champion - and guess what? I'm a Professor"
                                       " now! Gran passed the job on.", "Sonia: Let's put the Rusted Sword and Shield back where they"
                                       " belong.", "(You lay them on the altar again.)",
                                       "???: Hold it right there! Those relics belong to us!",
                                       "Sordward: We are Sordward and Shielbert - descendants of the first kings of Galar!",
                                       "Sordward: Your book is full of lies, Professor. We'll be taking these. Unless..."],
                             "flag": "gl_pg_brother1", "heal": True, "battle": {
        "name": "Sordward", "class": "PKMN_TRAINER", "sprite": "sordward.png", "is_boss_battle": True,
        "team": [865, 768, 680, 625], "levels": [60, 60, 60, 60], "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Sordward: Hmph. Keep the sword, then. Brother - we have the shield!",
                                    "(Hop lost his battle with Shielbert. The brothers make off with the Rusted Shield;"
                                    " Hop runs after them.)", "Sonia: Meet me at the lab in Wedgehurst!"],
                     "player_lost": ["Sordward: The sword is ours by right!"]}}},
    "galar_pg_stow_sw": {"lines": ["Bea: A Conkeldurr - it Dynamaxed by itself and won't stop. Together, then!"],
                         "world": "galar_story", "boss": {"id": 534, "level": 62, "flag": "gl_pg_stow",
                                "win_lines": ["(The Dynamax Conkeldurr shrank back to its normal size.)", "Bea: Thank you! Here - my rare League Card.", "{player_name} received Bea's rare League Card!"]}},
    "galar_pg_circhester_sw": {"lines": ["Gordie: A Gigalith's gone huge on my pitch. Let's rock it back to size!"],
                               "world": "galar_story", "boss": {"id": 526, "level": 62, "flag": "gl_pg_circhester",
                                "win_lines": ["(The Dynamax Gigalith shrank back to its normal size.)", "Gordie: Thank you! Here - my rare League Card.", "{player_name} received Gordie's rare League Card!"]}},
    "galar_pg_brother2_sw": {"flag": "gl_pg_brother2", "heal": True, "battle": {
        "name": "Sordward", "class": "PKMN_TRAINER", "sprite": "sordward.png", "is_boss_battle": True,
        "team": [865, 768, 680, 625], "levels": [64, 64, 64, 64], "rewards": {"balls": 12},
        "dialogue": {"intro": ["Sordward: We Dynamaxed the stadiums' Pokemon to test it. Now my brother's on the roof with"
                               " the legend of the shield. When it rampages, Galar will see its heroes are frauds!"],
                     "player_won": ["Sordward: Too late! Listen - the howl from the roof!"],
                     "player_lost": ["Sordward: Royalty prevails!"]}}},
    "galar_pg_mad_sw": {"lines": ["Shielbert: Behold! Zamazenta, maddened by Galar particles! Only you can stop it!",
                                  "(Zamazenta charges!)"],
                        "world": "galar_story", "boss": {"id": 889, "level": 70, "flag": "gl_pg_mad"}},
    "galar_pg_crowned_sw": {"lines": ["(Zamazenta lunges at Hop - and Zacian streaks down between them! Zamazenta flees.)",
                                      "{rival_name}: I'll take the shield back to the altar. Maybe it'll calm down...",
                                      "(Zacian, crowned, turns to face you. It wants to battle!)"],
                            "world": "galar_story", "boss": {"id": 8001, "level": 70, "flag": "gl_pg_crowned", "catch": True}},
    "galar_pg_hop_final_sw": {"flag": "gl_pg_hop_final", "heal": True, "battle": {   # (Sword: Hop caught Zamazenta)
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "is_boss_battle": True,
        "team": [832, 143, 871, 823, 818, 889], "levels": [69, 68, 68, 69, 70, 70],
        "team_choice": {"810": [832, 143, 871, 823, 818, 889], "813": [832, 143, 871, 823, 812, 889],
                        "816": [832, 143, 871, 823, 815, 889]},
        "rewards": {"balls": 15},
        "dialogue": {"intro": ["{rival_name}: Zamazenta let me catch it - can you believe it?! One last battle. Everything we've got!"],
                     "player_won": ["{rival_name}: ...I get it now. I don't want to be Champion. I want to help people and"
                                    " Pokemon - like a Professor!", "Sonia: Then be my assistant!",
                                    "{rival_name}: Really?! Yes! ...We'll always be rivals, though. Shake on it!",
                                    "Leon: Hop... I'm proud of you.",
                                    "{rival_name}: Oh - and here! My rare League Card. Champion's rival edition!", "{player_name} received {rival_name}'s rare League Card!"],
                     "player_lost": ["{rival_name}: Zamazenta and me - unstoppable!"]}}},
    "galar_pg_type_null": {"lines": ["Staff: This Type: Null was left here when the tower changed hands. Leon says it's"
                                     " yours now, Champion.", "{player_name} received Type: Null!"],
                           "gift_pokemon": 772, "gift_level": 50, "flag": "gl_bt_type_null"},
    "xy_pokedex": {"lines": ["{player_name} received the Pokedex!"], "flag": "received_pokedex_kalos"},
    "xy_letter": {"lines": ["{player_name} received the Prof's Letter!"], "flag": "xy_letter"},
    "xy_shauna_battle": {"flag": "xy_shauna_battled", "battle": {
        "name": "Pokemon Trainer Shauna", "class": "PKMN_TRAINER", "sprite": "shauna.png", "team": [656], "level": 5,
        "team_choice": {"650": [656], "653": [650], "656": [653]},   # (X's trainers 137-139: the one weak to yours)
        "rewards": {"balls": 0},
        "dialogue": {"player_won": ["Shauna: Wow, you're amazing! That was so much fun!"],
                     "player_lost": ["Shauna: Pretty good, right? We did it, partner!"]}}},
    "xy_mom_gifts": {"lines": ["{player_name} received a Potion!"],
                     "gift_item": {"POTION": 1}, "flag": "xy_mom_gifts"},   # (yours you already have: every region's Town Map, from the start)
    "xy_forest_paralyze_heal": {"lines": ["{player_name} received a Paralyze Heal!"], "gift_item": {"PARALYZE_HEAL": 1},
                                "flag": "xy_forest_paralyze_heal"},
    "xy_adventure_rules": {"lines": ["{player_name} received the Adventure Rules!"], "gift_item": {"ADVENTURE_RULES": 1},
                           "flag": "xy_adventure_rules"},
    "xy_dexio_tm": {"lines": ["{player_name} received TM274 (Return)!"], "gift_item": {"TM274": 1}, "flag": "xy_dexio_tm_got"},
    "xy_sycamore_battle": {"flag": "xy_sycamore_battled", "battle": {   # (X's trainer 327: the Kanto three, Lv. 10)
        "name": "Professor Sycamore", "class": "PROFESSOR", "sprite": "scientist.png", "team": [1, 4, 7], "levels": [10, 10, 10],
        "movesets": {"1": ["TACKLE", "GROWL", "LEECH-SEED", "VINE-WHIP"], "4": ["SCRATCH", "GROWL", "EMBER", "SMOKESCREEN"],
                     "7": ["TACKLE", "TAIL-WHIP", "WATER-GUN", "WITHDRAW"]}, "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Sycamore: Fantastic! You and your partner make a great team!"],
                     "player_lost": ["Sycamore: Not bad at all! You'll only get stronger."]}}},
    "xy_kanto_starter": {"world": "kalos_story", "kanto_starter": True},   # (Sycamore's second Pokemon and its Mega Stone)
    "xy_snowbelle_switch_0": {"world": "kalos_story", "toggle": "xy_snowbelle_turn_0"},   # (Snowbelle Gym's platform switches, batch 15)
    "xy_snowbelle_switch_1": {"world": "kalos_story", "toggle": "xy_snowbelle_turn_1"},   # (Snowbelle Gym's platform switches, batch 15)
    "xy_snowbelle_switch_2": {"world": "kalos_story", "toggle": "xy_snowbelle_turn_2"},   # (Snowbelle Gym's platform switches, batch 15)
    "xy_snowbelle_switch_3": {"world": "kalos_story", "toggle": "xy_snowbelle_turn_3"},   # (Snowbelle Gym's platform switches, batch 15)
    "xy_ride_off": {"unset_flags": ["xy_ride_rhyhorn", "xy_ride_mamoswine", "xy_ride_skiddo"]},   # (off your ride: batch 15 rides)
    "xy_factory_belts_reset": {"unset_flags": ["xy_factory_belts"]},   # (the factory's belts back to their own way: batch 15)
    "xy_r5_tierno_battle": {"flag": "xy_r5_tierno_battled", "battle": {   # (X's trainer 573: Corphish, Lv. 12)
        "name": "Pokemon Trainer Tierno", "class": "PKMN_TRAINER", "sprite": "tierno.png", "team": [341], "levels": [12],
        "movesets": {"341": ["VICE-GRIP", "SWORDS-DANCE"]}, "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Tierno: Whoa! Your moves have real groove!"], "player_lost": ["Tierno: Now THAT'S a dance!"]}}},
    "xy_r5_honey": {"lines": ["{player_name} received 3 Honey!"], "gift_item": {"HONEY": 3}, "flag": "xy_r5_honey_got"},
    "xy_palace_fee": {"lines": ["{player_name} paid the entrance fee."], "pay": 1000, "flag": "xy_palace_paid",
                      "fail": ["Gatekeeper: You don't even have $1,000? ...Just act natural and walk in like you belong."]},
    "xy_poke_flute": {"lines": ["{player_name} received the Poke Flute!", "Butler: And please, take this as well. TM007, Protect.",
                                "{player_name} received TM007 (Protect)!"], "gift_item": {"POKE_FLUTE": 1, "TM007": 1},
                      "flag": "xy_poke_flute_got"},
    "xy_berry_fields": {"lines": ["{player_name} received 5 Oran Berries, 5 Pecha Berries and the Sprinklotad!"],
                        "gift_item": {"ORAN_BERRY": 5, "PECHA_BERRY": 5, "SPRINKLOTAD": 1}, "flag": "xy_berry_fields_got"},
    "xy_r7_multi": {"flag": "xy_r7_multi_battled", "battle": {   # (X's trainers 439 + 438; your rival beside you: 596-598 / 435-437)
        "name": "Pokemon Trainer Trevor", "class": "PKMN_TRAINER", "sprite": "trevor.png", "team": [25, 669], "levels": [14, 14],
        "movesets": {"25": ["THUNDER-SHOCK", "QUICK-ATTACK"], "669": ["VINE-WHIP", "FAIRY-WIND"]}, "rewards": {"balls": 3},
        "battle_options": {"double": True,
                           "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [661, 654],
                                       "levels": [15, 16], "team_choice": {"650": [661, 654], "653": [661, 657], "656": [661, 651]}},
                           "second_trainer": {"name": "Pokemon Trainer Tierno", "class": "PKMN_TRAINER", "sprite": "tierno.png",
                                              "team": [341], "levels": [16], "movesets": {"341": ["VICE-GRIP", "SWORDS-DANCE"]}}},
        "dialogue": {"player_won": ["Trevor: Everyone sure has a different way of being a Trainer. Let's head for Ambrette Town."],
                     "player_lost": ["Tierno: Now that's teamwork!"]}}},
    "xy_strength": {"lines": ["{player_name} received HM04 (Strength)!"], "gift_item": {"HM_STRENGTH": 1}, "flag": "xy_strength_got"},
    "xy_glitter_tag": {"flag": "xy_glitter_tag_battled", "battle": {   # (X's grunts 694 + 695; your rival beside you: 575-577 / 130-132)
        "name": "Team Flare Grunt", "class": "TEAM_FLARE", "sprite": "flare_grunt.png", "team": [554], "levels": [23], "rewards": {"balls": 3},
        "battle_options": {"double": True,
                           "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [677, 359, 654],
                                       "levels": [18, 18, 20], "team_choice": {"650": [677, 359, 654], "653": [677, 359, 657], "656": [677, 359, 651]}},
                           "second_trainer": {"name": "Team Flare Grunt", "class": "TEAM_FLARE", "sprite": "flare_grunt.png",
                                              "team": [240], "levels": [23]}},
        "dialogue": {"player_won": ["Team Flare Grunt: Unfashionable! We'll be back, and we'll look better doing it!"],
                     "player_lost": ["Team Flare Grunt: Stylish AND strong!"]}}},
    # (batch 5, 11-29: Geosenge, the Tower of Mastery; X's trainers 613, 581-583 / 329-331 and 188)
    "xy_korrina_geosenge": {"flag": "xy_korrina_geosenge_battled", "battle": {
        "name": "Leader Korrina", "class": "GYM_LEADER", "sprite": "korrina.png", "team": [448, 448], "levels": [25, 25],
        "movesets": {"448": ["FEINT", "METAL-SOUND", "SWORDS-DANCE", "POWER-UP-PUNCH"]}, "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Korrina: Wow, you're good! Come and find me in Shalour City - at the Tower of Mastery!"],
                     "player_lost": ["Korrina: Lucario and I are on a roll!"]}}},
    "xy_intriguing_stone": {"lines": ["{player_name} received the Intriguing Stone!"], "gift_item": {"INTRIGUING_STONE": 1},
                            "flag": "xy_intriguing_stone_got"},
    "xy_tower_rival": {"flag": "xy_tower_rival_battled", "battle": {
        "name": "{rival_name}", "class": "RIVAL", "sprite": "{rival_character}", "team": [678, 359, 654], "levels": [28, 28, 30],
        "team_choice": {"650": [678, 359, 654], "653": [678, 359, 657], "656": [678, 359, 651]},
        "movesets": {"678": ["PSYBEAM", "FAKE-OUT", "LIGHT-SCREEN", "DISARMING-VOICE"], "359": ["SLASH", "BITE", "QUICK-ATTACK"],
                     "654": ["PSYBEAM", "FIRE-SPIN"], "657": ["WATER-PULSE", "QUICK-ATTACK"], "651": ["NEEDLE-ARM", "BITE"]},
        "rewards": {"balls": 3},
        "dialogue": {"player_won": ["{rival_name}: You win. But the guru says the Mega Ring goes to whoever beats Korrina at her Gym!"],
                     "player_lost": ["{rival_name}: Looks like the Mega Ring is mine!"]}}},
    "xy_mega_ring": {"lines": ["{player_name} received the Mega Ring!", "{player_name} received Lucario, holding the Lucarionite!"],
                     "gift_item": {"MEGA_RING": 1}, "gift_pokemon": 448, "gift_level": 32, "gift_held": "LUCARIONITE",
                     "flag": "xy_mega_ring_got"},
    # (batch 6, 11-30: Route 12 to the Power Plant; X's trainers 184-186 / 578-580 at Coumarine)
    "xy_surf": {"lines": ["{player_name} received HM03 (Surf)!"], "gift_item": {"HM_SURF": 1}, "flag": "xy_surf_got"},
    "xy_fly": {"lines": ["{player_name} received HM02 (Fly)!"], "gift_item": {"HM_FLY": 1}, "flag": "xy_fly_got"},
    "xy_mountain_dex": {"lines": ["The Mountain Kalos Pokedex was added to {player_name}'s Pokedex!"], "flag": "xy_mountain_dex_got"},
    # ---------------- Kalos batch 10 (X's Team Flare end): Lysandre in his Labs (X 303), at the Secret HQ (525), the last battle (526)
    "xy_labs_lysandre": {"flag": "xy_labs_lysandre", "battle": {
        "name": "Lysandre", "class": "FLARE_BOSS", "sprite": "lysandre.png", "team": [619, 198, 668, 130], "levels": [45, 45, 47, 49],
        "is_boss_battle": True, "rewards": {"balls": 4},
        "dialogue": {"player_won": ["Lysandre: Your convictions, and your Pokemon's, please me. Ha!"]}}},
    "xy_hq_lysandre": {"flag": "xy_hq_lysandre", "battle": {
        "name": "Lysandre", "class": "FLARE_BOSS", "sprite": "lysandre.png", "team": [620, 430, 668, 130], "levels": [47, 47, 49, 51],
        "is_boss_battle": True, "rewards": {"balls": 4},
        "dialogue": {"player_won": ["Lysandre: As strong as ever... But it's too late! Go down to the lowest floor and see for yourself!"]}}},
    "xy_hq_final": {"flag": "geosenge_flare_cleared", "battle": {
        "name": "Team Flare Boss Lysandre", "class": "FLARE_BOSS", "sprite": "lysandre.png", "team": [620, 430, 668, 130],
        "levels": [49, 49, 51, 53], "mega": 130, "is_boss_battle": True, "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Lysandre: My dream... a world for the chosen... it ends here.",
                                    "Lysandre: But the weapon has one blast left!"]}},},   # (after it: the chamber's scene - the last blast, out to Geosenge: kalos.py CHAMBER_SCENES)
    # ---------------- Kalos batch 12: your rival on Victory Road (X's 593-595 / 341-343), AZ at the parade (X's 602)
    "xy_vr_rival": {"flag": "xy_vr_rival", "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [678, 135, 334, 359, 655],
        "levels": [57, 57, 58, 59, 61], "team_choice": {"650": [678, 135, 334, 359, 655], "653": [678, 136, 334, 359, 658],
                                                        "656": [678, 134, 334, 359, 652]},
        "is_boss_battle": True, "rewards": {"balls": 4, "MAX_REVIVE": 2},
        "dialogue": {"player_won": ["{rival_name}: Now I get it. You and your Pokemon think and feel as one. Take these - and go become Champion!"]}}},
    "xy_az_battle": {"flag": "xy_az_battled", "battle": {
        "name": "AZ", "class": "PKMN_TRAINER", "sprite": "az.png", "team": [324, 561, 623], "levels": [60, 60, 60],
        "is_boss_battle": True, "rewards": {"balls": 4},
        "dialogue": {"player_won": ["AZ: ...So this is what a Trainer is. I feel free - free of the sorrow, and of the man who built the weapon."]}},},   # (after it: Centrico's scene - the Floette, the medal, home: kalos.py PARADE)
    "xy_kings_rock": {"lines": ["{player_name} received a King's Rock!"], "gift_item": {"KINGS_ROCK": 1}, "flag": "xy_kings_rock_got"},   # (Lysandre Cafe, after the Voltage Badge: X's batch 7)
    "xy_coumarine_rival": {"flag": "xy_coumarine_rival_battled", "battle": {
        "name": "{rival_name}", "class": "RIVAL", "sprite": "{rival_character}", "team": [678, 359, 654], "levels": [31, 31, 33],
        "team_choice": {"650": [678, 359, 654], "653": [678, 359, 657], "656": [678, 359, 651]},
        "movesets": {"678": ["PSYBEAM", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"], "359": ["SLASH", "BITE", "QUICK-ATTACK"],
                     "654": ["PSYBEAM", "FIRE-SPIN"], "657": ["WATER-PULSE", "QUICK-ATTACK"], "651": ["NEEDLE-ARM", "BITE"]},
        "rewards": {"balls": 3},
        "dialogue": {"player_won": ["{rival_name}: We set off from Vaniville at the same time... What's so different about us? Good luck with Ramos."],
                     "player_lost": ["{rival_name}: So that's Mega Evolution's power. I'll keep studying!"]}}},
    "xy_route2_balls": {"lines": ["{player_name} received 10 Poke Balls!"], "gift_item": {"balls": 10}, "flag": "xy_route2_balls"},
    # ---------------- Unova (Black 2 / White 2's opening in Aspertia, Jordan 11-19; the scenes: dev/builders/town_maps/unova.py)
    "b2_bianca_starter": {"starter": "UNOVA"},
    "b2_pokedex": {"lines": ["{player_name} received the Pokedex!"], "flag": "received_pokedex_unova"},
    "b2_hugh_battle": {"flag": "b2_hugh_battled", "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": [498], "level": 5,
        "team_choice": {"495": [498], "498": [501], "501": [495]},   # (his Egg: the one strong against yours)
        "rewards": {"balls": 0},
        "dialogue": {"player_won": ["{rival_name}: I lost... Battling a Trainer's nothing like fighting wild Pokemon!",
                                    "{rival_name}: Still, now I know you're someone I can count on."],
                     "player_lost": ["{rival_name}: Not bad for your first battle!"]}}},
    "b2_bianca_balls": {"gift_item": {"balls": 10}, "flag": "b2_got_balls"},
    "b2_running_shoes": {"lines": ["{player_name} got a pair of Running Shoes!"], "flag": "b2_running_shoes"},
    "b2_town_map": {"lines": ["{player_name} took the Town Map for {rival_name}."], "flag": "b2_town_map"},   # (yours you already have: every region's, from the start)
    # (batch 1, 11-20: Floccesy Ranch, Alder's students, Route 20, Aspertia after the badge; B2W2's teams and levels)
    "b2_hugh_ranch": {"flag": "b2_hugh_ranch_battled", "battle": {
        "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": [498], "level": 8,
        "team_choice": {"495": [498], "498": [501], "501": [495]},
        "rewards": {"balls": 0},
        "dialogue": {"player_won": ["{rival_name}: Not bad... You're thinking about how to bring out your Pokemon's strength."],
                     "player_lost": ["{rival_name}: Ha! I'm getting stronger every day!"]}}},
    "b2_ranch_potion": {"gift_item": {"POTION": 1}, "flag": "b2_ranch_potion"},
    "b2_hugh_parlyz": {"gift_item": {"PARALYZE_HEAL": 1}, "flag": "b2_hugh_parlyz"},
    "b2_grunt_tm": {"gift_item": {"TM273": 1}, "flag": "b2_grunt_tm273"},   # (B2W2's TM21 Frustration, thrown by the Grunt)
    "b2_seymour": {"flag": "b2_seymour_battled", "battle": {
        "name": "School Kid Seymour", "class": "SCHOOL_KID", "sprite": "school_kid_m.png", "team": [515], "level": 9,
        "team_choice": {"495": [515], "498": [511], "501": [513]},   # (the monkey weak to yours, as B2W2 has it)
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Boy: You really are tough!"], "player_lost": ["Boy: I did it! Did you see, Alder?"]}}},
    "b2_cassie": {"flag": "b2_cassie_battled", "battle": {
        "name": "School Kid Cassie", "class": "SCHOOL_KID", "sprite": "school_kid_f.png", "team": [513], "level": 9,
        "team_choice": {"495": [513], "498": [515], "501": [511]},
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Girl: Type matchups really do matter..."], "player_lost": ["Girl: Type matchups win again!"]}}},
    "b2_pecha": {"gift_item": {"PECHA_BERRY": 3}, "flag": "b2_cheren_pecha"},
    "b2_medal_box": {"gift_item": {"MEDAL_BOX": 1}, "flag": "b2_medal_box"},   # (Floccesy: Mr. Medal; the Medal Rally starter set)
    "b2_alder_oran": {"gift_item": {"ORAN_BERRY": 5}, "flag": "b2_alder_oran_berries"},   # (Route 19, Alder's second meeting)
    "b2_bianca_return": {"gift_item": {"TM274": 1, "C_GEAR": 1}, "flag": "b2_bianca_tm274"},   # (B2W2's TM27 Return and the C-Gear, Unova's MENU: 12-15)
    # (batch 2, 11-20: Virbank City, the Complex, Roxie's Gym, Pokestar Studios, Team Plasma at the docks)
    "b2_mom_call": {"scene": "xtransceiver", "caller": "Mom", "pic": "sheet:b2_mom.png", "flag": "b2_mom_called", "call": [
        "Mom: Hi, {player_name}! Can you see me? I wanted to try this Xtransceiver out!",
        "Mom: You're in Virbank City already? Then you have to see the Virbank Complex at night. The lights are beautiful!",
        "Mom: Oh, and don't skip meals. Your Pokemon get hungry too, you know!",
        "Mom: That's all! Call... well, I'll call you. Take care!"]},
    "b2_cut": {"gift_item": {"HM_CUT": 1}, "flag": "b2_got_cut"},   # (Roxie's thanks at the docks: HM01 Cut)
    "b2_first_film": {"scene": "pokestar", "script": "brycen_man", "flag": "b2_first_film"},   # (Pokestar Studios: your first film)
    # (batch 3a, 11-20: the Castelia Sewers. You and Hugh against two Plasma Grunts (B2W2's teams); Hugh's HM04 Strength)
    "b2_sewer_plasma": {"flag": "b2_sewer_plasma_battled", "battle": {
        "name": "Team Plasma Grunt", "class": "PLASMA", "sprite": "b2_plasma_grunt_m.png", "team": [551], "levels": [16],
        "rewards": {"balls": 3},
        "battle_options": {"double": True,
                           "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": [499, 519],
                                       "levels": [20, 18], "team_choice": {"495": [499, 519], "498": [502, 519], "501": [496, 519]}},
                           "second_trainer": {"name": "Team Plasma Grunt", "class": "PLASMA", "sprite": "b2_plasma_grunt_m.png",
                                              "team": [559], "levels": [16], "rewards": {"balls": 3}}},
        "dialogue": {"player_won": ["Team Plasma: They're really tough!"], "player_lost": ["Team Plasma: Hand them over!"]}}},
    # (batch 3b, 11-21: Colress at the Crustle on Route 4; Bianca's Dowsing MCHN in the Castelia Gate)
    "b2_colress_route4": {"flag": "b2_colress_r4", "battle": {
        "name": "Colress", "class": "PKMN_TRAINER", "sprite": "b2_colress.png", "team": [81, 599], "levels": [21, 23],
        "rewards": {"balls": 3}, "dialogue": {"player_won": ["Colress: I see!"], "player_lost": ["Colress: Hmm. Not yet, then."]}}},
    "b2_colress_protein": {"gift_item": {"PROTEIN": 1}, "flag": "b2_colress_r4_protein"},
    "b2_dowsing": {"gift_item": {"DOWSING_MACHINE": 1}, "flag": "b2_got_dowsing"},
    # (batch 4a, 11-23: Nimbasa. Teams from Black 2's own trainer table: dev/builders/town_maps/unova_teams.json. Hugh's is
    #  our guess: the game lends him his current team; you and Rosa / Nate against Ingo and Emmet; Bianca's HM02 Fly on Route 5)
    "b2_nimbasa_plasma": {"flag": "b2_nimbasa_plasma_battled", "battle": {"class": "TEAM_PLASMA", "levels": [27], "name": "Team Plasma Grunt", "rewards": {"balls": 3}, "sprite": "b2_plasma_grunt_m.png", "team": [568], "battle_options": {"double": True, "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": [499, 520], "levels": [27, 25], "team_choice": {"495": [499, 520], "498": [502, 520], "501": [496, 520]}}, "second_trainer": {"class": "TEAM_PLASMA", "levels": [27], "name": "Team Plasma Grunt", "rewards": {"balls": 3}, "sprite": "b2_plasma_grunt_f.png", "team": [505]}}, "dialogue": {"player_won": ["Team Plasma: We give up! Two kids beat us!"], "player_lost": ["Team Plasma: Is that it?"]}}},
    "b2_fly": {"gift_item": {"HM_FLY": 1}, "flag": "b2_got_fly"},
    "b2_subway_fight": {"world": "battle_subway", "fight": True},
    "b2_coaster_switch_0": {"world": "unova_story", "toggle": "b2_coaster_sw0"},   # (the roller coaster's switches, 11-23)
    "b2_coaster_switch_1": {"world": "unova_story", "toggle": "b2_coaster_sw1"},   # (the roller coaster's switches, 11-23)
    "b2_coaster_switch_2": {"world": "unova_story", "toggle": "b2_coaster_sw2"},   # (the roller coaster's switches, 11-23)
    "b2_coaster_switch_3": {"world": "unova_story", "toggle": "b2_coaster_sw3"},   # (the roller coaster's switches, 11-23)
    # (Nimbasa's Big Stadium and Small Court: the lobbies' warp panels onto the day's field and back, 11-24)
    "b2_field_stadium": {"world": "nimbasa_sports", "enter": "stadium"},
    "b2_field_court": {"world": "nimbasa_sports", "enter": "court"},
    "b2_field_leave_stadium": {"world": "nimbasa_sports", "leave": "stadium"},
    "b2_field_leave_court": {"world": "nimbasa_sports", "leave": "court"},
    "b2_prop_case": {"world": "musical", "case": True},   # (the Musical Theater's owner hands over the Prop Case, 11-24)
    "b2_r5_grotto_minccino": {"world": "grottoes", "grotto": 1, "fill": {"kind": "pokemon", "id": 572, "level": 22, "female": True}},
    # (the Rocket Hideout's B1F Persian statues: walk in front of one and a grunt comes running, once each - HGSS, Jordan 11-15)
    "hq_alarm_1": {"lines": ["Rocket Grunt: Intruder alert! The Persian statue spotted you!"], "flag": "hq_alarm_1",
        "battle": {"name": "Rocket Grunt", "class": "ROCKET", "sprite": "rocket_grunt_m.png", "team": [19, 41], "levels": [18, 18],
                   "rewards": {"balls": 2}, "dialogue": {"player_won": ["Rocket Grunt: Ugh... Those statues never miss a thing, but I sure did."]}}},
    "hq_alarm_2": {"lines": ["Rocket Grunt: Intruder alert! The Persian statue spotted you!"], "flag": "hq_alarm_2",
        "battle": {"name": "Rocket Grunt", "class": "ROCKET", "sprite": "rocket_grunt_m.png", "team": [41, 109], "levels": [18, 18],
                   "rewards": {"balls": 2}, "dialogue": {"player_won": ["Rocket Grunt: Ugh... Those statues never miss a thing, but I sure did."]}}},
    "hq_alarm_3": {"lines": ["Rocket Grunt: Intruder alert! The Persian statue spotted you!"], "flag": "hq_alarm_3",
        "battle": {"name": "Rocket Grunt", "class": "ROCKET", "sprite": "rocket_grunt_m.png", "team": [20], "levels": [18],
                   "rewards": {"balls": 2}, "dialogue": {"player_won": ["Rocket Grunt: Ugh... Those statues never miss a thing, but I sure did."]}}},
    "hq_alarm_4": {"lines": ["Rocket Grunt: Intruder alert! The Persian statue spotted you!"], "flag": "hq_alarm_4",
        "battle": {"name": "Rocket Grunt", "class": "ROCKET", "sprite": "rocket_grunt_m.png", "team": [19, 19, 41], "levels": [18, 18, 18],
                   "rewards": {"balls": 2}, "dialogue": {"player_won": ["Rocket Grunt: Ugh... Those statues never miss a thing, but I sure did."]}}},
    "hq_alarm_5": {"lines": ["Rocket Grunt: Intruder alert! The Persian statue spotted you!"], "flag": "hq_alarm_5",
        "battle": {"name": "Rocket Grunt", "class": "ROCKET", "sprite": "rocket_grunt_m.png", "team": [109, 23], "levels": [18, 18],
                   "rewards": {"balls": 2}, "dialogue": {"player_won": ["Rocket Grunt: Ugh... Those statues never miss a thing, but I sure did."]}}},
   # (no lines of its own: the Lab scene says them, then the starter screen opens)
    "johto_lyra_balls": {
        "lines": ["Lyra: Watch, I'll show you how to catch one! First you weaken it in battle...",
                  "Lyra: ...then you throw a Poke Ball. See? Easy! Here, take some of mine."],
        "gift_item": {"balls": 5}, "flag": "johto_lyra_lesson",
        "done": ["Lyra: Catch lots of Pokemon! Your Pokedex will thank you."]},
    "johto_gent_map_card": {
        "lines": ["Guide Gent: And that's the tour! Oh, one more thing: let me load the Town Map onto your Pokegear.",
                  "Guide Gent: Now you'll always know where you are. Off you go!"],
        "gift_item": {"MAP_CARD": 1}, "flag": "got_map_card_johto",
        "done": ["Guide Gent: Your Pokegear's Town Map shows all of Johto. Enjoy the trip!"]},
    "johto_pokegear": {   # (12-15, Jordan: Mom catches you at the edge of town if you didn't stop at home for it)
        "lines": ["Mom: Here, take this! It's a Pokegear. It has a phone, so trainers you meet can call you, and so can I!"],
        "gift_item": {"POKEGEAR": 1}, "flag": "johto_pokegear",
        "done": ["Mom: Call home now and then!"]},
    "johto_elm_number": {
        "lines": ["Professor Elm: Phew, caught you! I forgot to give you my phone number.",
                  "Professor Elm: Call me if anything comes up. Good luck!",
                  "Professor Elm was registered in the phone!"],
        "flag": "johto_elm_number"},
    # ---------------- Kanto: after the rival's first battle in the Lab, Oak sends you off with Potions (Jordan, 11-15:
    # "to assist getting to Viridian")
    "oak_potions": {
        "lines": ["Professor Oak: Well fought, both of you! Your Pokémon must be tired after that.",
                  "Professor Oak: Here, take these Potions. Use one when your Pokémon is hurt on the way to Viridian City."],
        "gift_item": {"POTION": 5}, "flag": "got_oak_potions",
        "done": ["Professor Oak: Keep a Potion handy, and don't be afraid to rest at a Pokémon Center!"]},
    # ---------------- Sinnoh (Brilliant Diamond / Shining Pearl) ----------------
    "professor_rowan": {"stages": [   # (12-13, Jordan: the Azure Flute from Rowan once the National Dex is unlocked and
        #  Dialga, Palkia and Giratina are caught - it opens the stair to the Hall of Origin, Spear Pillar's summit)
        {"lines": ["Professor Rowan: Hm. So you're the one who met me at Lake Verity.",
                   "Your Pokemon looks happy with you. Then take this Pokedex.",
                   "Record every Pokemon you meet. Sinnoh is wider than you think."],
         "flag": "received_pokedex_sinnoh"},
        {"ready": ["unlocked_national_dex", "caught_range:483-484", "caught_range:487-487"],
         "lines": ["Professor Rowan: Dialga, Palkia and Giratina... all three, with you. Remarkable.",
                   "There is one more legend. The myths say it shaped the universe, and that a flute calls it.",
                   "This came to me from a colleague's dig - an ancient flute, blue as the sky. Take it.",
                   "Play it at the top of Spear Pillar. Whatever answers... I would hear of it."],
         "gift_item": {"AZURE_FLUTE": 1}, "flag": "sinnoh_azure_flute"}],
        "done": ["Professor Rowan: Fill that Pokedex! Every page is a lesson."]},
    "rowan_assistant": {
        "lines": ["Dawn: The Professor asked me to show you how to catch Pokemon.",
                  "Weaken it first, then throw a Poke Ball. The more it's hurt, the easier!",
                  "Here, take these to get started."],
        "gift_item": {"balls": 5}, "flag": "rowan_assistant_balls",
        "done": ["Dawn: Catch lots of Pokemon, okay? The Professor will be thrilled!"]},
    "looker": {"lines": ["sinnoh_looker_intro"], "flag": "met_looker"},
    "gts_building": {"lines": ["The Global Trade Station is buzzing with trainers from far away.",
                               "Trades will open up once the link is finished. Come back later!"]},
    "galactic_jubilife": {
        "lines": ["sinnoh_galactic_jubilife"], "flag": "galactic_jubilife_cleared",
        "battle": _t(GRUNT_G, team=[41, 431], levels=[11, 11],   # (Platinum's grunts at this stage are Lv 11; with no levels they fell to the area's 5-6)
                     dialogue={"player_won": ["Galactic Grunt: Ugh! Retreat! Back to Eterna!"]})},
    "rad_rickshaw": {
        "lines": ["Rad Rickshaw: Thanks for chasing off Team Galactic!",
                  "Take this Bicycle. Ride it with pride!"],
        "gift_item": {"BICYCLE": 1}, "flag": "got_bicycle_sinnoh",
        "done": ["Rad Rickshaw: How's that Bicycle treating you?"]},
    "amity_square": {"lines": ["Amity Square: small Pokemon can walk alongside their trainers here.",
                               "Your partner sniffs around happily. It found nothing... this time."]},
    "celestic_elder": {"lines": ["sinnoh_celestic_elder"]},
    # BDSP: after the Mine Badge, Rowan meets you and your rival here; then Lake Valor explodes.
    "canalave_library": {
        "stages": [{"requires": ["has_mine_badge"], "flag": "canalave_library_meeting",
                    "lines": ["Professor Rowan is waiting on the library's top floor with {rival_name}.",
                              "Professor Rowan: Sinnoh's myths speak of three lake Pokémon: Uxie, Mesprit and Azelf.",
                              "Professor Rowan: Team Galactic is after them. We must each watch a lake.",
                              "BOOM! The whole library shakes!",
                              "A sailor runs in: 'An explosion! Over at Lake Valor!'",
                              "Professor Rowan: {player_name}, go to Lake Valor at once!"]}],
        "done": ["Canalave Library. One book is called 'Sinnoh's Myth'.",
                 "'Three Pokemon were born from the Original One: two of time and space, one of antimatter.'",
                 "'Then three more were born to give the world spirit: knowledge, emotion and willpower.'"]},
    "roark_mine": {
        "lines": ["A man in a hard hat is breaking boulders deep in the mine.",
                  "Roark: Hm? A new face! I'm Roark, the Oreburgh Gym Leader.",
                  "My Pokemon and I dig up fossils here between challenges.",
                  "If you want a Gym battle, meet me back at the Gym. I'll be waiting!"],
        "flag": "met_roark"},
    "galactic_lake_verity": {
        "lines": ["sinnoh_mars_intro"], "requires": ["galactic_lake_valor_cleared"],
        "fail": ["Team Galactic grunts block the way to the lake."], "flag": "galactic_lake_verity_cleared",
        "battle": {"name": "Commander Mars", "class": "COMMANDER", "sprite": "mars.png", "team": [42, 436, 432],
                   "levels": [38, 38, 40],   # (Platinum's trainer 405)
                   "is_boss_battle": True, "dialogue": {"player_won": ["sinnoh_mars_won"]}}},
    # BDSP (Serebii's lake pages): Saturn has already taken Azelf but battles you in Valor Cavern;
    # Jupiter has taken Uxie and beaten your rival, and doesn't battle. The Galactic Key is in the
    # Veilstone warehouse underpass.
    "saturn_lake_valor": {   # (Platinum's Saturn in Valor Cavern, D28R0103 (14,19): trainer 408, lines lightly shortened; 11-24)
        "lines": ["Saturn: The mission is proceeding without a hitch. The boss should be pleased.",
                  "Saturn: I recognize your face. You're the child who raided our building in Eterna! Jupiter should be ashamed.",
                  "Saturn: But anything and anyone that opposes Team Galactic must be crushed!"],
        "requires": ["canalave_library_meeting"], "flag": "galactic_lake_valor_cleared",
        "battle": {"name": "Commander Saturn", "class": "COMMANDER", "sprite": "saturn.png", "team": [42, 436, 454],
                   "levels": [38, 38, 40], "is_boss_battle": True,
                   "dialogue": {"player_won": ["Saturn: Gah! Even I, a Commander, only managed to buy us time? But that's fine.",
                                               "Saturn: A child like you will never stem the flow of time. With the lake Pokemon's power we'll make a new universe!",
                                               "Saturn: By now, Mars should have captured the Pokemon of Lake Verity..."]}}},
    # Galactic HQ, Platinum's (11-24, S5; s_s5_galactic_hq.py): Cyrus on 4F (trainer 403), Saturn in the lake trio's room
    # (trainer 409), the machine's button that sets the trio free
    "cyrus_hq": {
        "lines": ["Cyrus: ...So, you've come. You heard my speech, I take it. A big lie, of course.",
                  "Cyrus: My new world isn't for the likes of Team Galactic. I seek an entirely new world, solely for myself.",
                  "Cyrus: You want to save Uxie, Mesprit and Azelf... I no longer have any need for them. Save them if your heart aches to.",
                  "Cyrus: Such pitifully useless emotions. I will make you regret paying heed to your heart!"],
        "flag": "sinnoh_hq_cyrus_beaten",
        "battle": {"name": "Cyrus", "class": "GALACTIC", "sprite": "cyrus.png", "is_boss_battle": True,
                   "team": [215, 169, 430], "levels": [44, 44, 46], "rewards": {"balls": 15, "MASTER_BALL": 1},
                   "movesets": {"215": ["SLASH", "ICE-PUNCH", "QUICK-ATTACK", "SCREECH"],
                                "169": ["POISON-FANG", "AIR-CUTTER", "BITE", "SUPERSONIC"],
                                "430": ["DRILL-PECK", "NIGHT-SHADE", "ASTONISH", "FEINT-ATTACK"]},
                   "dialogue": {"player_won": ["Cyrus: I see. You are indeed strong, and your power is your compassion toward Pokemon. How wasteful...",
                                               "Cyrus: Still, you were courageous to come alone. This is your reward: the Master Ball. I don't require it.",
                                               "Cyrus: If you wish to save the Pokemon of the lakes, take the warp panel ahead. I am off to Mt. Coronet,",
                                               "Cyrus: to its peak where destiny awaits me. There I will create my new world..."]}},
        "done": ["The warp panel ahead leads on into the HQ."]},
    "saturn_hq": {
        "lines": ["Saturn: You... You came all the way here just to save some Pokemon?",
                  "Saturn: I can't say I understand our boss, letting a kid like you come and go freely...",
                  "Saturn: Let me welcome you! Consider it payback for insulting me at the lake."],
        "flag": "sinnoh_hq_saturn_beaten",
        "battle": {"name": "Commander Saturn", "class": "COMMANDER", "sprite": "saturn.png", "is_boss_battle": True,
                   "team": [42, 436, 454], "levels": [42, 42, 44], "rewards": {"balls": 10},
                   "movesets": {"42": ["AIR-CUTTER", "BITE", "POISON-FANG", "CONFUSE-RAY"],
                                "436": ["GYRO-BALL", "EXTRASENSORY", "SHADOW-BALL", "CONFUSE-RAY"],
                                "454": ["POISON-JAB", "BRICK-BREAK", "X-SCISSOR", "FEINT-ATTACK"]},
                   "dialogue": {"player_won": ["Saturn: ...Gah! What makes you so tough? Fine... Do whatever you want with those three Pokemon.",
                                               "Saturn: Press the button on that machine to set them free."]}},
        "done": ["Saturn: Our boss crafted a Red Chain from crystals he took from the three Pokemon.",
                 "Saturn: He needed it to shackle something on Mt. Coronet. Who knows what he's planning up there."]},
    "hq_trio_machine": {
        "requires": ["sinnoh_hq_saturn_beaten"],
        "fail": ["It's Team Galactic's sinister machine. Uxie, Mesprit and Azelf are sealed inside it."],
        "lines": ["You pressed the button and set the Pokemon free!", "Uxie, Mesprit and Azelf flew off, back to their lakes."],
        "flag": "galactic_hq_cleared",
        "done": ["The button has been pressed already. The machine stands empty."]},
    "jupiter_lake_acuity": {
        "lines": ["{rival_name} is slumped by the shore of Lake Acuity.",
                  "{rival_name}: Sorry... Commander Jupiter took Uxie. I couldn't stop her.",
                  "{rival_name}: She said they're taking all three lake Pokémon to their HQ in Veilstone City!",
                  "Team Galactic has the lake trio. Head to Veilstone City."],
        "requires": ["has_icicle_badge"], "flag": "galactic_lake_acuity_cleared",
        "fail": ["Jupiter: Hm? Run along, kid. Grown-ups are working here."]},   # (the map plays Platinum's scene after the Icicle Badge: s_s5_lake_acuity.py)
    # Platinum's multi battle (11-18): you and Barry against Mars and Jupiter, their teams and levels from Platinum
    # (Bulbapedia's walkthrough, part 17); Barry's team by your starter. Afterwards he heals your team, as in the game.
    "spear_pillar_commanders": {
        "lines": ["Mars and Jupiter block the way to the summit.",
                  "Jupiter: Cyrus is about to make his new world. You won't interrupt him!",
                  "Barry: Hey, wait for me! Two against one? Not on my watch! We'll take them together!"],
        "requires": ["galactic_hq_cleared"], "flag": "spear_pillar_commanders",
        "battle": {"name": "Commander Mars", "class": "COMMANDER", "sprite": "mars.png",
                   "team": [436, 42, 432], "levels": [44, 44, 46], "is_boss_battle": True,
                   "movesets": {"436": ["GYRO-BALL", "EXTRASENSORY", "LIGHT-SCREEN", "CONFUSE-RAY"], "42": ["AIR-CUTTER", "BITE", "POISON-FANG", "CONFUSE-RAY"], "432": ["SLASH", "SHADOW-CLAW", "AERIAL-ACE", "HYPNOSIS"]},   # (Platinum's trainer 528)
                   "rewards": {"balls": 5},
                   "battle_options": {
                       "double": True, "heal_after": True,
                       "partner": {"who": "barry", "name": "Barry", "class": "PKMN_TRAINER", "sprite": "barry.png",
                                   "team": [446, 407, 214, 419, 398, 392],
                                   "team_choice": {"387": [446, 407, 214, 419, 398, 392],
                                                   "390": [446, 78, 214, 407, 398, 395],
                                                   "393": [446, 78, 214, 419, 398, 389]},
                                   "levels": [40, 40, 42, 40, 42, 44]},
                       "second_trainer": {"name": "Commander Jupiter", "class": "COMMANDER", "sprite": "jupiter.png",
                                          "team": [436, 42, 435], "levels": [44, 44, 46], "rewards": {"balls": 3},
                                          "movesets": {"436": ["GYRO-BALL", "EXTRASENSORY", "ROCK-SLIDE", "REFLECT"], "42": ["SLUDGE-BOMB", "AIR-CUTTER", "GIGA-DRAIN", "MEAN-LOOK"], "435": ["NIGHT-SLASH", "POISON-JAB", "FLAMETHROWER", "SMOKESCREEN"]}}},   # (Platinum's trainer 407)
                   "dialogue": {"player_won": ["Mars: Ugh... Go, then. Cyrus will finish you himself.",
                                               "Barry: Here, let me patch up your team. Now go stop Cyrus!"]}}},
    "cyrus_spear_pillar": {
        "lines": ["sinnoh_spear_pillar_event"], "requires": ["galactic_hq_cleared", "spear_pillar_commanders"],
        "fail": ["A strange force blocks the summit. Free the lake guardians at Team Galactic HQ first."],
        "flag": "spear_pillar_resolved",
        "battle": {"name": "Cyrus", "class": "BOSS", "sprite": "cyrus.png", "team": [229, 430, 169, 130, 461],
                   "levels": [45, 47, 46, 46, 48],   # (Platinum's Cyrus, trainer 404, s_s5_spear_pillar.py)
                   "movesets": {"229": ["FLAMETHROWER", "DARK-PULSE", "WILL-O-WISP", "THUNDER-FANG"], "430": ["DRILL-PECK", "NIGHT-SLASH", "HEAT-WAVE", "PSYCHIC"], "169": ["CROSS-POISON", "AIR-SLASH", "TOXIC", "CONFUSE-RAY"], "130": ["GIGA-IMPACT", "WATERFALL", "ICE-FANG", "EARTHQUAKE"], "461": ["NIGHT-SLASH", "ICE-PUNCH", "FAKE-OUT", "X-SCISSOR"]},
                   "is_boss_battle": True,
                   "dialogue": {"player_won": ["Cyrus: ...My new world... is gone.",
                                               "Cyrus: Then I will find another way. Alone.",
                                               "The legendary Pokemon still stirs at the top of the Spear Pillar..."]}}},
    # Platinum's walking partners (11-18, src/world/walk_partners.py): talk to them and they walk with you.
    **{f"walk_{_k}": {"walk_partner": _k} for _k in ("cheryl", "mira", "riley", "buck", "marley")},
    # Iron Island B2F (Platinum): you and Riley against two Galactic Grunts, their teams from Platinum; then the Riolu Egg
    "riley_iron_island": {
        "lines": ["Two Galactic Grunts are blocking the passage!",
                  "Grunt: Huh? Who let you down here? Get 'em!"],
        "requires": ["walk_riley_met"],
        "fail": ["Galactic Grunts are guarding the passage. Somebody stronger should come along..."],
        "flag": "riley_iron_island_cleared",
        "battle": _t(GRUNT_G, team=[41, 228, 42], levels=[34, 34, 34], rewards={"EGG_447": 1},   # (Platinum: Riley gives you a Riolu Egg)
                     battle_options={"double": True, "heal_after": True,
                                     "partner": {"name": "Riley", "class": "PKMN_TRAINER", "sprite": "riley.png",
                                                 "team": [448], "levels": [41]},
                                     "second_trainer": _t(GRUNT_G, team=[431, 453, 434], levels=[34, 34, 34])},
                     dialogue={"player_won": ["sinnoh_riley_egg"]})},

    # ---------------- Unova (Black / White) ----------------
    # (11-29: BW's Route 2 Alder / N, Dreamyard monkey and Pinwheel chase events went with their menu-era buttons; 11-30: so did
    #  Accumula's rally / Looker, Nacrene's Museum grunt and Dragonspiral's grunt - Black 2's today has none of them; two
    #  years ago is built from White's own maps and scripts)
    # Cheren's B2W2 battle (Serebii PokeEarth): tied to Cheren, whichever role he holds in this save.
    "cheren_victory_road": {
        "lines": ["unova_cheren_victory_road"], "flag": "defeated_rival_victory_road",
        "battle": {"who": "cheren", "class": "RIVAL", "is_boss_battle": True,
                   "team": [510, 512, 521, 526, 612, 500], "levels": [65, 65, 65, 65, 65, 67],
                   "team_choice": {"495": [510, 512, 521, 526, 612, 500], "498": [510, 514, 521, 526, 612, 503],
                                   "501": [510, 516, 521, 526, 612, 497]},
                   "dialogue": {"player_won": ["unova_cheren_rival_won"],
                                "player_lost": ["unova_cheren_rival_lost"]}}},

    # ---------------- Johto (HeartGold / SoulSilver) ----------------
    # ("giovanni", the old Tohjo Falls menu battle, left 12-13: Celebi's time trip (celebi_trip_*) took over, as in HGSS)
    # ("dragon_elder", the old menu button's Elder, left 11-19: the Dragon Shrine's walked Elder took over in Johto N13)
    # Celebi's time trip (HGSS; Jordan 12-13): the shrine, Route 22 three years ago, Tohjo Falls' hidden room - src/world/celebi_trip.py
    "celebi_trip_go": {"world": "celebi_trip", "step": "go"},
    "spiky_pichu_join": {"world": "spiky_pichu"},   # (12-14: the Spiky-eared Pichu at Ilex's shrine - src/world/spiky_pichu.py)
    "celebi_trip_falls": {"world": "celebi_trip", "step": "falls"},
    "celebi_trip_giovanni": {"world": "celebi_trip", "step": "giovanni"},

    # ---------------- Hoenn (Omega Ruby / Alpha Sapphire) ----------------
    # The opening (dev/builders/build_hoenn_story.py): Birch isn't at his lab until he's been saved
    # on Route 101; the rival waits on Route 103; the Pokedex and Poke Balls come after that battle.
    "hoenn_neighbor": {"lines": ["Mrs. Birch: Oh, you must be our new neighbor! Welcome to Littleroot!",
                                 "Mrs. Birch: My husband is out doing fieldwork again, and {rival_name} went off to study Pokemon.",
                                 "Mrs. Birch: Why not go and look for them? Route 101 is just north of town."],
                       "flag": "hoenn_met_neighbor",
                       "done": ["Mrs. Birch: Make yourself at home in Littleroot! Drop by anytime."]},
    "hoenn_birch_lab": {
        "stages": [
            # (Jordan 11-24: after the title, Birch gives you the two starters you didn't pick - his first stage once ready)
            {"lines": ["Professor Birch: The Champion of Hoenn! I always knew you had it in you!",
                       "Professor Birch: These two have been waiting here since the day you chose your partner.",
                       "Professor Birch: I think they'd like to see the world with you, too. Take good care of them!"],
             "gift_pokemon": {"252": [255, 258], "255": [252, 258], "258": [252, 255], "default": [252, 255, 258]},
             "gift_level": 5, "requires": ["beat_hoenn_champion"], "flag": "got_hoenn_other_starters"},
            {"lines": ["hoenn_birch_lab"], "requires": ["not:hoenn_birch_rescued"]},
            {"lines": ["Professor Birch: Thanks again for saving me out there!",
                       "Professor Birch: You and that Pokemon worked so well together. Please, keep it!",
                       "Professor Birch: My kid, {rival_name}, is on Route 103, north of Oldale Town. Go and say hello!"],
             "requires": ["hoenn_birch_rescued"], "flag": "hoenn_birch_thanked"},
            {"lines": ["Professor Birch: {rival_name} is on Route 103, north of Oldale Town."],
             "requires": ["hoenn_birch_thanked", "not:hoenn_rival_103"]},
            {"lines": ["Professor Birch: You battled {rival_name}? And you won? Then you'll need this!",
                       "{player_name} received a POKEDEX!",
                       "Professor Birch: It records every Pokemon you meet. Fill it up for me!",
                       "{rival_name}: Here, take these too. You can't catch anything without Poke Balls!"],
             "requires": ["hoenn_rival_103"], "flag": "received_pokedex_hoenn", "gift_item": {"balls": 10}},
        ],
        "done": ["Professor Birch: Fill that Pokedex! Your dad is in Petalburg City, west past Route 102."]},
    "oldale_clerk": {"lines": ["Poke Mart Clerk: Hi there! We're giving away free samples today.",
                               "Poke Mart Clerk: Potions heal your Pokemon in a pinch. Take some!"],
                     "gift_item": {"POTION": 10}, "flag": "oldale_free_potions",
                     "done": ["Poke Mart Clerk: Come shop with us anytime!"]},
    "oldale_sketch_boy": {"lines": ["A boy is drawing footprints right in the middle of the path to Route 102.",
                                    "Boy: Don't step on my sketch! Come back after you've seen Professor Birch."]},
    "norman_wally": {
        "lines": ["Your dad, Norman, is the Gym Leader here in Petalburg City!",
                  "Norman: {player_name}! You made it! And you have a Pokemon of your own now.",
                  "A thin boy walks into the Gym. Wally: Excuse me... I'm Wally.",
                  "Wally: I'm moving to Verdanturf Town, where the air is cleaner. I'd like a Pokemon to keep me company...",
                  "Wally: But I've never caught one before.",
                  "Norman: Then borrow my Zigzagoon and this Poke Ball. {player_name}, go with Wally to Route 102!"],
        "scene": "wally_catch", "flag": "helped_wally",
        "after": ["Wally: Thank you, {player_name}! Ralts and I are going to be best friends.",
                  "Norman: Well done, both of you. {player_name}, I'm a Gym Leader. Earn four badges, then challenge me!",
                  "Norman: Start with Roxanne in Rustboro City. Go through Route 104 and Petalburg Woods."]},
    # (the walked town's way, as ORAS plays it: the same talk, then off to Route 102's west grass, where the lesson's
    #  scene plays - G11; town_maps HOENN_ROUTE_102 scene "oras" [24, 6] - and its end brings you both back to the Gym.
    #  norman_wally above, the catching screen straight away, is the menu town's)
    #  The talk is the town scene's own lines (said before you go: a trip's words wait till the map is free).
    "norman_wally_walk": {"travel": "HOENN_ROUTE_102", "land_floor": [0, 1, 8], "flag": "hoenn_wally_lesson"},
    "norman_petalburg": {"lines": ["Norman: Earn four badges, then come back and challenge me!",
                                   "Norman: Wally moved to Verdanturf with his Ralts. He's training hard, I hear."]},
    "wally_mauville": {
        "lines": ["Wally is standing at the door of the Mauville Gym with his uncle.",
                  "Wally: {player_name}! Ralts and I have been training every day.",
                  "Wally: Before I challenge the Gym... will you battle me? I want to see how strong we've gotten!"],
        "flag": "defeated_wally_mauville",
        "battle": {"name": "Wally", "class": "PKMN_TRAINER", "sprite": "wally.png", "team": [280], "levels": [17],
                   "rewards": {"balls": 5, "HM_ROCK_SMASH": 1},
                   "dialogue": {"player_won": ["Wally: ...You're amazing. I'll keep getting stronger, you'll see!",
                                               "Wally's uncle: Thank you for looking out for Wally. Take this HM Rock Smash!",
                                               "Wally went home to Verdanturf. The Mauville Gym is open now."],
                                "player_lost": ["Wally: We won? Ralts, we really won!"]}}},
    "granite_steven": {
        "lines": ["Deep in Granite Cave, a man is studying the old cave walls.",
                  "Steven: A letter from my father? Thank you for coming all this way.",
                  "Steven: I'm Steven. I'm fond of rare stones. Mr. Briney can take you on to Slateport. Good luck!"],
        "requires": ["met_mr_stone"], "fail": ["A man is studying the cave walls. He seems busy."],
        "take_item": {"LETTER": 1}, "flag": "met_steven",
        "done": ["Steven: Mr. Briney can take you on to Slateport. Good luck!"]},
    "rival_route112": {
        "lines": ["{rival_name}: Hey, {player_name}! See that? That's Mt. Chimney, right up ahead!",
                  "{rival_name}: The cable car's blocked, so it's the Fiery Path for us. Boulders block its side tunnels. Take this!"],
        "gift_item": {"HM_STRENGTH": 1}, "flag": "got_strength_hoenn",
        "done": ["{rival_name}: Use Strength to move the boulders in the Fiery Path!"]},
    "weather_scientists": {
        "lines": ["Scientist: You saved the Weather Institute! Thank you!",
                  "Scientist: We've been studying this Pokemon. It changes form with the weather.",
                  "Scientist: Please, take it with you!"],
        "gift_pokemon": 351, "flag": "got_castform",
        "done": ["Scientist: How is Castform doing? Try it in the rain and in the sun!"]},
    "devon_president": {"lines": ["Mr. Stone: You got our Devon Parts back? Thank you!",
                                  "Please deliver this letter to my son Steven in Dewford, and these parts to Captain Stern.",
                                  "Mr. Briney's boat can take you."],
                        "requires": ["rusturf_rescued"], "fail": ["hoenn_devon_parts_stolen"],
                        "fail_flag": "heard_devon_parts_stolen",  # the journal's "Devon Parts" from here (Jordan, 11-05)
                        "gift_item": {"LETTER": 1, "DEVON_PARTS": 1}, "flag": "met_mr_stone",   # (no second PokeNav: your rival gives it on Route 101, 11-24)
                        "done": ["Mr. Stone: Steven is in Granite Cave, in Dewford. Thank you again!"]},
    "hyperspace_guide": {"lines": [
        "Researcher: Hyperspace is Lumiose itself, twisted - all of it, every street and alley, shimmering with wild energy.",
        "Bake a donut at the Donut Shop and take a bite: its taste picks the rift, and the rift colours the whole city.",
        "Somewhere far off, the rift core glows. Reach it before your time runs out - about ten minutes. The clock waits while you battle.",
        "A Rainbow donut of the rift's own taste buys you more time. Mind the tears in the streets!",
        "Reach the core for Rare Candy, and keep the star berries you find: they open the deeper rifts."]},
    # ("slateport_market", the old menu text, left 12-13: Hoenn G2's walkable ORAS market stalls took over)
    "captain_stern": {"lines": ["Captain Stern: Those are the Devon Parts? Wonderful!",
                                "With these we can finish the submarine and explore the sea floor."],
                      "requires": ["oceanic_museum_cleared"], "fail": ["hoenn_museum_stern"],
                      "fail_flag": "slateport_saw_dock",  # (ORAS: once you've heard Stern is at the Museum, the Grunts' queue outside it goes in)
                      "take_item": {"DEVON_PARTS": 1}, "flag": "delivered_devon_parts"},
    "bike_shop": {"world": "bikes", "flag": None},   # (Rydel: the Mach or Acro Bike, swapped any time - src/world/bikes.py, G5b; no
                                                     #  flag here, so he still talks once you have one: bikes.give sets got_bike_hoenn)
    "wally_house": {"lines": ["Wally: I've been training with Ralts every day!",
                              "Someday I'll be strong enough to challenge you. Just watch!"]},
    "professor_cozmo": {"stages": [
        {"lines": ["Cozmo's wife: My husband went to Meteor Falls with some strange people...",
                   "They wanted his Meteorite! Please, go help him!"], "flag": "heard_cozmo",
         "requires": ["not:meteor_falls_cleared"]},
        {"lines": ["Cozmo's wife: Please hurry! Meteor Falls is along Route 114, east of town."],
         "requires": ["heard_cozmo", "not:meteor_falls_cleared"]},
        {"lines": ["Professor Cozmo: Thank you for saving me at Meteor Falls!",
                   "Professor Cozmo: They took my Meteorite up Mt. Chimney. Please stop them!",
                   "Professor Cozmo: The Cable Car on Route 112 goes to the top.",
                   "Professor Cozmo: Please, take this as thanks. It teaches Smack Down!"],
         "requires": ["meteor_falls_cleared"], "flag": "cozmo_thanked", "gift_item": {"TM179": 1}},  # (ORAS: TM23 Smack Down; our TM179)
        # Jordan (11-04): Hoenn's Jirachi (no place in the games: it was an event gift) wakes
        # in Meteor Falls under the Millennium Comet, after the Delta Episode.
        {"lines": ["Professor Cozmo: Have you seen the sky? The Millennium Comet is passing over Hoenn!",
                   "Professor Cozmo: It comes once every thousand years. Old stories say a Pokemon wakes under it.",
                   "Professor Cozmo: Its light shines brightest deep in Meteor Falls. Go and see!"],
         "requires": ["delta_episode_cleared"], "flag": "millennium_comet_told"}],
        "done": ["Professor Cozmo: I'll keep studying meteorites. Come by anytime!"]},

    # ---------------- Kalos / Alola / Galar ----------------
    # (alola_looker retired 12-06: the menu era's Looker intro - the walked maps have USUM's Looker, batch 14c)
    # (12-09: galar_sonia_murals / galar_sonia_bath / galar_marnie_spikemuth retired - the menu era's scenes. The walked
    #  maps play the mural (galar_st_mural) and the Hero's Bath (galar_ci_bath) with the same flags; Shield has no Marnie
    #  battle in Spikemuth.)
}

# Kalos batch 8 (11-30, its own block: built a batch ahead of Lumiose's batch 7): Route 14 to Frost Cavern; the scenes are in
# dev/builders/town_maps/kalos.py. X's trainers: your rival 332-334 / 584-586 (Route 14), Celosia 348 + Bryony 350 with
# your rival beside you (the Poke Ball Factory), the president's gift.
_XY_RIVAL_MOVES = {"678": ["PSYCHIC", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"], "359": ["SLASH", "SWORDS-DANCE", "QUICK-ATTACK", "BITE"],
                   "655": ["PSYBEAM", "MYSTICAL-FIRE"], "658": ["QUICK-ATTACK", "WATER-SHURIKEN"], "652": ["SEED-BOMB", "BITE"]}
EVENTS.update({
    "xy_r14_rival": {"flag": "xy_r14_rival_battled", "battle": {
        "name": "{rival_name}", "class": "RIVAL", "sprite": "{rival_character}", "team": [678, 359, 655], "levels": [35, 35, 37],
        "team_choice": {"650": [678, 359, 655], "653": [678, 359, 658], "656": [678, 359, 652]}, "movesets": _XY_RIVAL_MOVES,
        "rewards": {"balls": 3},
        "dialogue": {"player_won": ["{rival_name}: You're really something... I'll keep at it with my Pokemon."],
                     "player_lost": ["{rival_name}: My partner's fully evolved now. Did you see?"]}}},
    "xy_factory_bosses": {"flag": "pokeball_factory_cleared",
                          "lines": ["Celosia: So lame! That's just embarrassing from an Admin! This pair of scientists will clean up after you.",
                                    "Bryony: Let's take this one on two versus one. We must improve our chances of winning.",
                                    "{rival_name}: Sorry I'm late! Can you help me fight them, neighbour?"],
                          "done": ["Celosia: Enough already!"], "battle": {
        "name": "Team Flare Celosia", "class": "FLARE_ADMIN", "sprite": "da_celosia.png", "team": [310], "levels": [41],
        "movesets": {"310": ["SPARK", "THUNDER-FANG", "BITE", "ODOR-SLEUTH"]}, "rewards": {"balls": 6}, "is_boss_battle": True,
        "battle_options": {"double": True,
                           "partner": {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [678, 359, 655],
                                       "levels": [37, 39, 39], "movesets": _XY_RIVAL_MOVES,
                                       "team_choice": {"650": [678, 359, 655], "653": [678, 359, 658], "656": [678, 359, 652]}},
                           "second_trainer": {"name": "Team Flare Bryony", "class": "FLARE_ADMIN", "sprite": "bryony.png",
                                              "team": [510], "levels": [41],
                                              "movesets": {"510": ["HONE-CLAWS", "ASSURANCE", "SLASH", "TAUNT"]}}},
        "dialogue": {"player_won": ["Celosia: So lame! What a shame! We got beat!",
                                    "Bryony: Enough already. We have the Poke Balls, Great Balls and Ultra Balls. Let's go."],
                     "player_lost": ["Bryony: Just as the numbers said."]}}},
    "xy_factory_gift": {"lines": ["President: You saved us! Thank you so much! You're astounding Trainers for being so young.",
                                  "President: I'll give you a Master Ball or a Big Nugget... Oh, as a bonus, take the other one too!",
                                  "{player_name} received a Master Ball!", "{player_name} received a Big Nugget!"],
                        "gift_item": {"MASTER_BALL": 1, "BIG_NUGGET": 1}, "flag": "xy_factory_gift_got"},
    # (batch 9, 11-30: Anistar; your rival before the Gym, X's trainers 335-337 / 587-589)
    "xy_repeat_balls": {"lines": ["{player_name} received 10 Repeat Balls!"], "gift_item": {"REPEAT_BALL": 10}, "flag": "xy_repeat_balls_got"},
    "xy_anistar_rival": {"flag": "xy_anistar_rival_battled", "battle": {
        "name": "{rival_name}", "class": "RIVAL", "sprite": "{rival_character}", "team": [678, 135, 359, 655], "levels": [44, 44, 44, 46],
        "team_choice": {"650": [678, 135, 359, 655], "653": [678, 136, 359, 658], "656": [678, 134, 359, 652]},
        "movesets": {"678": ["PSYCHIC", "FAKE-OUT", "DISARMING-VOICE", "SHADOW-BALL"], "359": ["SLASH", "SWORDS-DANCE", "QUICK-ATTACK", "NIGHT-SLASH"],
                     "135": ["DISCHARGE", "DOUBLE-KICK", "QUICK-ATTACK"], "136": ["LAVA-PLUME", "BITE", "QUICK-ATTACK"],
                     "134": ["MUDDY-WATER", "AURORA-BEAM", "QUICK-ATTACK"], "655": ["FLAMETHROWER", "PSYCHIC"],
                     "658": ["WATER-SHURIKEN", "DARK-PULSE"], "652": ["SEED-BOMB", "BRICK-BREAK"]},
        "rewards": {"balls": 4},
        "dialogue": {"player_won": ["{rival_name}: You're strong. I never guessed my neighbour would be the one to beat!"],
                     "player_lost": ["{rival_name}: See? My Pokemon have grown too!"]}}},
    "xy_anistar_heal": {"lines": ["{rival_name} healed your Pokemon!"], "heal": True, "flag": "xy_anistar_heal_got"},
    # (batch 11, 11-30: Couriway's Sycamore (X 328), the three friends on Route 19's bridge (X 321-325))
    "xy_couriway_sycamore": {"flag": "xy_couriway_sycamore_battled", "battle": {
        "name": "Professor Sycamore", "class": "PKMN_PROF", "sprite": "scientist.png", "team": [3, 6, 9], "levels": [50, 50, 50],
        "rewards": {"balls": 4}, "is_boss_battle": True,
        "dialogue": {"player_won": ["Sycamore: The strength you've found is simply marvellous! You truly love and trust your Pokemon!",
                                    "Sycamore: Couriway's falls are a treasure all their own. Now, I have preparations to make..."],
                     "player_lost": ["Sycamore: Ah ha ha! Even a professor can surprise you now and then!"]}}},
    "xy_r19_shauna": {"flag": "xy_r19_shauna_battled", "battle": {
        "name": "Pokemon Trainer Shauna", "class": "PKMN_TRAINER", "sprite": "shauna.png", "team": [301, 706, 658], "levels": [49, 49, 51],
        "team_choice": {"650": [301, 706, 658], "653": [301, 706, 652], "656": [301, 706, 655]},
        "movesets": {"301": ["CHARM", "PLAY-ROUGH", "FEINT-ATTACK", "RETURN"], "706": ["DRAGON-PULSE", "SLUDGE-WAVE", "BODY-SLAM", "EARTHQUAKE"],
                     "658": ["WATER-SHURIKEN", "EXTRASENSORY", "DOUBLE-TEAM"], "652": ["BRICK-BREAK", "SEED-BOMB", "SPIKY-SHIELD"],
                     "655": ["PSYCHIC", "MYSTICAL-FIRE", "CALM-MIND"]},
        "rewards": {"balls": 3}, "dialogue": {"player_won": ["Shauna: You're amazing, {player_name}! Just like always!"],
                                              "player_lost": ["Shauna: We did it, partner!"]}}},
    "xy_r19_tierno": {"flag": "xy_r19_tierno_battled", "battle": {
        "name": "Pokemon Trainer Tierno", "class": "PKMN_TRAINER", "sprite": "tierno.png", "team": [663, 407, 342], "levels": [48, 49, 52],
        "movesets": {"663": ["SWORDS-DANCE", "ACROBATICS", "QUICK-ATTACK"], "407": ["PETAL-DANCE"], "342": ["SWORDS-DANCE", "CRABHAMMER", "NIGHT-SLASH"]},
        "rewards": {"balls": 3}, "dialogue": {"player_won": ["Tierno: That was the best dance battle ever!"],
                                              "player_lost": ["Tierno: My dance team's in perfect step!"]}}},
    "xy_r19_trevor": {"flag": "xy_r19_trevor_battled", "battle": {
        "name": "Pokemon Trainer Trevor", "class": "PKMN_TRAINER", "sprite": "trevor.png", "team": [26, 142, 671], "levels": [49, 49, 51],
        "movesets": {"26": ["THUNDERBOLT", "QUICK-ATTACK", "NUZZLE", "SLAM"], "142": ["CRUNCH", "ANCIENT-POWER", "SKY-DROP", "SUPERSONIC"],
                     "671": ["MOONBLAST", "ENERGY-BALL", "CONFIDE", "MISTY-TERRAIN"]},
        "rewards": {"balls": 3}, "dialogue": {"player_won": ["Trevor: There's still so much I don't know..."],
                                              "player_lost": ["Trevor: To put it another way... I won!"]}}},
    "xy_waterfall": {"lines": ["{player_name} received HM05 (Waterfall)!"], "gift_item": {"HM_WATERFALL": 1}, "flag": "xy_waterfall_got"},
    # (batch 13, 11-30: the post-game)
    "xy_vs_recorder": {"lines": [], "gift_item": {"VS_RECORDER": 1}, "flag": "xy_vs_recorder_got"},
})

# ---------------- Alola (the walked pilot, 11-30: USUM's opening - the outskirts, Route 1, Iki Town, Mahalo Trail; the
# scenes: dev/builders/town_maps/alola.py; teams and levels from Ultra Moon's own trainers, alola_rom_tools/smcontent.py)
EVENTS.update({
    "sm_starter": {"starter": "ALOLA"},
    "sm_hau_battle": {"flag": "sm_hau_battled", "battle": {   # (USUM's first battle: Hau's starter, Lv. 5, the one weak to yours)
        "name": "Pokemon Trainer Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [728], "level": 5,
        "team_choice": {"722": [728], "725": [722], "728": [725]},
        "movesets": {"728": ["POUND", "WATER-GUN", "GROWL"], "722": ["TACKLE", "LEAFAGE", "GROWL"],
                     "725": ["SCRATCH", "EMBER", "GROWL"]},
        "rewards": {"balls": 0},
        "dialogue": {"player_won": ["Hau: Whoa! That was awesome! You and your Pokemon are amazing!"],
                     "player_lost": ["Hau: We did it! That was so much fun!"]}}},
    "sm_spearow": {"flag": "sm_spearow_beaten", "battle": {   # (the Spearow on Plank Bridge: USUM's Lv. 4, Leer + Pursuit)
        "name": "Spearow", "class": "POKEMON", "sprite": "sm_hau.png", "team": [21], "levels": [4],
        "movesets": {"21": ["LEER", "PURSUIT"]}, "rewards": {"balls": 0}, "is_boss_battle": True,
        "dialogue": {"player_won": ["(The Spearow flaps away, and the old bridge sways under your feet.)"]}}},
    "sm_sparkling_stone": {"lines": ["{player_name} received the Sparkling Stone!"], "flag": "sm_sparkling_stone"},
    "sm_pokedex": {"lines": ["{player_name} received the Pokedex!", "{player_name} received the Trainer Passport!"],
                   "flag": "received_pokedex_alola"},
    "sm_catch_gift": {"gift_item": {"balls": 10, "POTION": 5}, "flag": "sm_catch_gift"},   # (USUM: Kukui's 10 Poke Balls, 5 Potions)
    "sm_hau_battle2": {"flag": "sm_hau_battled2", "battle": {   # (the festival, on Iki Town's stage: Ultra Moon's trainers 9-11)
        "name": "Pokemon Trainer Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [172, 728], "levels": [6, 7],
        "team_choice": {"722": [172, 728], "725": [172, 722], "728": [172, 725]},
        "movesets": {"172": ["THUNDER-SHOCK", "CHARM", "TAIL-WHIP"], "728": ["POUND", "WATER-GUN", "GROWL"],
                     "722": ["TACKLE", "LEAFAGE", "GROWL"], "725": ["SCRATCH", "EMBER", "GROWL"]},
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Hau: Aww, I lost again! But that was the best battle ever!"],
                     "player_lost": ["Hau: Yeah! Tapu Koko, did you see that?"]}}},
    "sm_z_ring": {"gift_item": {"Z_RING": 1}, "flag": "sm_z_ring"},   # (made from the Sparkling Stone: zpower.Z_RING)
    "sm_rotom_dex": {"lines": ["Your Pokedex became the Rotom Dex!"], "flag": "sm_rotom_dex"},
    "sm_mom_money": {"lines": ["Mom: Here, sweetie - a little something for your travels."], "gift_item": {"money": 30000},
                     "flag": "sm_mom_money"},   # (USUM: Mom's $30,000 as Lillie takes you to the lab)
})

EVENTS.update({   # (Alola batch 2, alola-ahead 11-30: Bulbapedia's USUM part 3 - the Ekans that lunges out of Route 2's
    #  first tall grass, Lv. 10)
    "al_r2_ekans": {"flag": "al_r2_ekans", "battle": {
        "name": "Ekans", "class": "POKEMON", "sprite": "sm_hau.png", "team": [23], "levels": [10], "rewards": {"balls": 0},
        "is_boss_battle": True,
        "dialogue": {"player_won": ["(The Ekans slithers back into the grass.)"]}}},
    # (batch 3: Hala's grand trial on Iki Town's stage - Ultra Moon trainer 23, Lv. 15 / 15 / 16, his Crabrawler holding
    #  the Fightinium Z; then the Fightinium Z, the trial stamp and Tauros on the Ride Pager, and Kukui's TM54 False Swipe)
    "al_hala_trial": {"flag": "al_grand_trial", "battle": {
        "name": "Island Kahuna Hala", "class": "KAHUNA", "sprite": "sm_hala.png", "team": [66, 296, 739], "levels": [15, 15, 16],
        "movesets": {"66": ["KARATE-CHOP", "REVENGE", "FOCUS-ENERGY"], "296": ["ARM-THRUST", "SAND-ATTACK", "FAKE-OUT"],
                     "739": ["PURSUIT", "POWER-UP-PUNCH", "LEER"]},
        "held": [None, None, "FIGHTINIUM_Z"], "rewards": {"balls": 5}, "is_boss_battle": True,
        "dialogue": {"player_won": ["Hala: Hah! I expected nothing less. You've cleared Melemele's grand trial!"],
                     "player_lost": ["Hala: A fine effort! Rest up and come face me again."]}}},
    "al_hala_gifts": {"lines": ["{player_name} received the Fightinium Z!",
                                "Hala: And my Tauros here - it's registered to your Ride Pager now. It can charge through "
                                "the big rocks in your way!",
                                "Kukui: Woo! Here's a little something from me too, cousin.",
                                "{player_name} received TM057 (False Swipe)!"],
                      "gift_item": {"FIGHTINIUM_Z": 1, "TM057": 1}, "give_badge": "MELEMELE_STAMP",
                      "flag": "al_ride_tauros"},
})

EVENTS.update({   # (Alola batch 5, alola-ahead 11-30: Bulbapedia's USUM part 9 - the Battle Royal Dome's demonstration round:
    #  Jordan 11-30, a real four-way Battle Royal (src/states/battle_royal.py): you, the Masked Royal (Ultra Moon trainer 81),
    #  Gladion (185) and Hau (82-84: his starter weak against yours, as USUM). It ends when anyone is out of Pokemon; the round
    #  counts as done whoever wins, as in USUM)
    "al_battle_royal": {"flag": "al_battle_royal", "battle": {
        "name": "The Royal", "class": "PRO_WRESTLER", "sprite": "sm_theroyal.png", "team": [744], "levels": [20],
        "movesets": {"744": ["ROCK-THROW", "BITE", "PROTECT"]}, "rewards": {"balls": 3},
        "battle_options": {"royal": [
            {"name": "Gladion", "class": "SKULL", "sprite": "sm_gladion.png", "team": [772], "levels": [20],
             "movesets": {"772": ["TACKLE", "PURSUIT"]}},
            {"name": "Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [729], "levels": [20],
             "team_choice": {"722": [729], "725": [723], "728": [726]},
             "movesets": {"729": ["AQUA-JET", "DISARMING-VOICE", "POUND"], "723": ["RAZOR-LEAF", "PECK", "TACKLE"],
                          "726": ["FIRE-FANG", "LICK", "SCRATCH"]}}]},
        "dialogue": {"player_won": ["The Royal: WOOOO! That's the spirit of the Battle Royal, cousin!"],
                     "player_lost": ["The Royal: A fine showing! Battle Royals are all about the thrill!"]}}},
})

EVENTS.update({   # (Alola batch 4, main 11-30: Bulbapedia's USUM part 7 - Dexio (Ultra Sun) / Sina (Ultra Moon) in Heahea City,
    #  Ultra Moon trainers 74 / 75, a Full Restore for the win; Hau's fourth battle in Paniola Town, trainers 76-78: his
    #  starter weak against yours, as USUM, holding the Normalium Z; a Dire Hit after)
    "al_dexio": {"flag": "al_heahea_tourist", "battle": {
        "name": "Pokemon Trainer Dexio", "class": "PKMN_TRAINER", "sprite": "sm_dexio.png", "team": [439, 196], "levels": [15, 15],
        "movesets": {"439": ["CONFUSION", "POUND"], "196": ["PSYBEAM", "QUICK-ATTACK"]},
        "rewards": {"balls": 2, "FULL_RESTORE": 1},
        "dialogue": {"player_won": ["Dexio: Superb! So that's the strength of an island challenger. Take this Full Restore!"]}}},
    "al_sina": {"flag": "al_heahea_tourist", "battle": {
        "name": "Pokemon Trainer Sina", "class": "PKMN_TRAINER", "sprite": "sm_sina.png", "team": [238, 471], "levels": [15, 15],
        "movesets": {"238": ["POWDER-SNOW", "POUND"], "471": ["ICY-WIND", "QUICK-ATTACK"]},
        "rewards": {"balls": 2, "FULL_RESTORE": 1},
        "dialogue": {"player_won": ["Sina: Wow, you're good! Here - a Full Restore, for your next trial!"]}}},
    "al_paniola_hau": {"flag": "al_paniola_hau", "battle": {
        "name": "Pokemon Trainer Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [729, 25, 714, 133],
        "levels": [16, 15, 14, 14], "held": ["NORMALIUM_Z", None, None, None], "rewards": {"balls": 3, "DIRE_HIT": 1},
        "team_choice": {"722": [729, 25, 714, 133], "725": [723, 25, 714, 133], "728": [726, 25, 714, 133]},
        "movesets": {"729": ["AQUA-JET", "DISARMING-VOICE", "POUND"], "723": ["RAZOR-LEAF", "PECK", "TACKLE"],
                     "726": ["FIRE-FANG", "LICK", "SCRATCH"], "25": ["ELECTRO-BALL", "QUICK-ATTACK"],
                     "714": ["TACKLE", "BITE"], "133": ["BABY-DOLL-EYES", "QUICK-ATTACK"]},
        "is_boss_battle": True,
        "dialogue": {"player_won": ["Hau: Aww, man! Even my Z-Move couldn't do it! Here - take this Dire Hit. I'm off to "
                                    "the ranch!"],
                     "player_lost": ["Hau: Yes! Our Z-Move was awesome! Let's both keep training!"]}}},
})

EVENTS.update({   # (Alola batch 6, main 11-30: USUM part 11 - Looker on Route 9, a Thunder Stone)
    "al_r9_looker": {"lines": ["{player_name} received a Thunder Stone!"], "gift_item": {"THUNDER_STONE": 1},
                     "flag": "al_r9_looker"},
})

EVENTS.update({   # (Alola batch 7, main 11-30: USUM part 14 - the Ultra Beast in Aether Paradise's garden: Nihilego Lv. 27,
    #  aura +2 Defense (the Totem card's "totem" keys), no Poke Balls - Aether's jamming field)
    "al_aether_ub": {"flag": "al_aether_ub", "battle": {
        "name": "???", "class": "POKEMON", "sprite": "sm_lusamine.png", "team": [793], "levels": [27],
        "movesets": {"793": ["CLEAR-SMOG", "PSYWAVE", "HEADBUTT", "VENOSHOCK"]}, "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"DEF": 2}},
        "dialogue": {"player_won": ["(The creature flickers... and vanishes back through the wormhole.)"]}}},
})

EVENTS.update({   # (Alola batch 8a, main 11-30: USUM part 15 - Hau's battle off the ferry in Malie City, Ultra Moon 217-219: his
    #  starter weak against yours, as USUM (its Z-Crystal left off: one held list for all three teams), a Vaporeon / Flareon / Leafeon, Noibat, Tauros, Alolan Raichu;
    #  the Lycanium Z after)
    "al_malie_hau": {"flag": "al_malie_hau", "battle": {
        "name": "Pokemon Trainer Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [729, 136, 714, 128, 2003],
        "levels": [30, 28, 28, 28, 29],
        "team_choice": {"722": [729, 136, 714, 128, 2003], "725": [723, 134, 714, 128, 2003], "728": [726, 470, 714, 128, 2003]},
        "movesets": {"729": ["BUBBLE-BEAM", "DISARMING-VOICE"], "723": ["RAZOR-LEAF", "PLUCK"], "726": ["FIRE-FANG", "BITE"],
                     "136": ["FIRE-FANG", "QUICK-ATTACK"], "134": ["WATER-PULSE", "QUICK-ATTACK"], "470": ["GIGA-DRAIN", "QUICK-ATTACK"],
                     "714": ["WING-ATTACK", "BITE"], "128": ["PURSUIT", "HORN-ATTACK"],
                     "2003": ["ELECTRO-BALL", "QUICK-ATTACK", "PSYCHIC"]},
        "rewards": {"balls": 3, "LYCANIUM_Z": 1}, "is_boss_battle": True,
        "dialogue": {"player_won": ["Hau: Aww, you're still stronger! Here, take this Lycanium Z - I'm off to find Kukui in "
                                    "Malie Garden!"],
                     "player_lost": ["Hau: Yes! I'm catching up! Let's both keep going!"]}}},
})

EVENTS.update({   # (Alola batch 8b, main 11-30: USUM part 17 - Guzma in Malie Garden, Ultra Moon 138: Golisopod, Masquerain Lv. 34)
    "al_guzma_garden": {"flag": "al_guzma_garden", "battle": {
        "name": "Team Skull Boss Guzma", "class": "SKULL", "sprite": "sm_guzma.png", "team": [768, 284], "levels": [34, 34],
        "movesets": {"768": ["SUCKER-PUNCH", "RAZOR-SHELL", "FIRST-IMPRESSION"], "284": ["AIR-SLASH", "BUG-BUZZ", "ICY-WIND"]},
        "rewards": {"balls": 4}, "is_boss_battle": True,
        "dialogue": {"player_won": ["Guzma: ...Tch. I'll remember this. And you, Hau - don't bother with the challenge just "
                                    "'cause your gramps is a kahuna."],
                     "player_lost": ["Guzma: Heh. Big bad Guzma, the one destruction in human form!"]}}},
})

# Route buttons that already have their own handler in PlayState.
ROUTE_METHODS = {"sage_li": "visit_sage_li", "director_radio": "visit_director_radio",
                 "pretty_petal": "visit_pretty_petal",
                 "berry_boy": "visit_berry_boy"}  # (Route 114's rich boy: a Berry a day)  # (Route 104's flower shop: the Wailmer Pail, a Berry a day)


def get(key):
    return EVENTS.get(key)


def gift_for_starter(gift, starter_id):
    """A gift species, or the one matching the player's region starter."""
    if isinstance(gift, dict):
        return gift.get(str(starter_id)) or gift.get("default")
    return gift


def gift_ability_slot(game, pid, ability):
    """The ability slot for a gift's set Ability: "hidden" / 2, a slot number, or the ability by name."""
    from src.pokemon import abilities as _ab
    a = str(ability).strip().upper().replace(" ", "").replace("-", "").replace("_", "")
    if a == "HIDDEN":
        return _ab.HIDDEN_SLOT
    if a.isdigit():
        return int(a)
    norm = lambda k: str(k or "").upper().replace(" ", "").replace("-", "").replace("_", "")
    for slot in (0, 1, _ab.HIDDEN_SLOT, _ab.SPECIAL_SLOT):
        if norm(_ab.key_for(game, pid, slot)) == a:
            return slot
    return _ab.roll_slot()


def gift_pokemon(game, pid, level=None, held=None, ability=None, no_shiny=False):
    """Give a Pokemon to the player (party, or the PC when the party is full), at the area's wild
    level or at `level` (the Sinjoh Ruins' Lv 1 dragons). ability: its set Ability - "hidden", a slot
    (0, 1, 2) or the ability's name (Route 6's Serene Grace Deerling, Black 2); no_shiny: never Shiny.
    Returns the message."""
    from src.pokemon.data import Pokemon
    from src.world import levels
    story = game.story_manager
    mon = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=2.5).max_ivs()
    mon.caught_region = story.get_current_region()
    levels.set_wild(game, mon, story.current_area_key)
    if level:
        mon.level = int(level)
        mon.current_hp = mon.get_max_hp()
    if held:
        mon.held_item = held
    if ability is not None:
        mon.ability_slot = gift_ability_slot(game, mon.id, ability)
    if no_shiny:
        mon.is_shiny = False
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

# ---------------- Paldea (Scarlet / Violet's opening, the walked pilot 12-06: Cabo Poco, Poco Path, Inlet Grotto, Los
# Platos; the scenes: dev/builders/town_maps/paldea.py; src/world/paldea_story.py; Bulbapedia's walkthrough parts 1-2)
EVENTS.update({
    "paldea_starter": {"starter": "PALDEA"},
    "paldea_nemona_battle": {"flag": "pd_nemona_battled", "heal": True, "battle": {
        "name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [906], "levels": [5],
        "team_choice": {"906": [912], "909": [906], "912": [909]},   # (the one weak to yours, as the game)
        "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Nemona: Oh, wow! That was amazing! You're a natural - I knew it!"],
                     "player_lost": ["Nemona: Good battle! Don't worry, you'll get the hang of it super fast."]}}},
    "paldea_sendoff": {"lines": ["Nemona: Let me add the Pokedex app to your phone... done!",
                                 "{player_name}'s Rotom Phone got the Pokedex app!",
                                 "Mum: Here, love - a little pocket money, some Potions and a sandwich for the road."],
                       "gift_item": {"money": 1000, "POTION": 5}, "flag": "pd_sendoff"},
    "paldea_balls": {"lines": ["Nemona: Here, have some Poke Balls! Let's see you catch something."],
                     "gift_item": {"balls": 5}, "flag": "pd_balls"},
    "paldea_lechonk": {"world": "galar_story", "wild_fixed": [915, 3], "flag": "pd_lechonk"},
    "paldea_more_balls": {"lines": ["Nemona: Nice catch! Take these too - you'll want plenty out here."],
                          "gift_item": {"balls": 10}, "flag": "pd_more_balls"},
    "paldea_houndoom": {"world": "paldea_story", "houndoom": {"id": 229, "level": 40}, "flag": "pd_houndoom"},
    "paldea_swift": {"lines": ["Nemona: You're okay! Let's swap numbers - and take this, a little thank-you present."],
                     "gift_item": {"TM032": 1}, "flag": "pd_swift"},
    "paldea_legend": {"world": "paldea_story", "legend": True, "flag": "pd_legend"},
    "paldea_lp": {"lines": ["Nemona: Here, some League Points! Every Pokemon Center has a TM Machine, and it runs on them."],
                  "gift_item": {"lp": 5000}, "flag": "pd_lp"},   # (League Points: src/world/paldea_lp.py)
})
EVENTS.update({   # (Paldea batch 1, 12-07: Area One's end to the Treasure Hunt - Bulbapedia's walkthrough parts 2-3, our
    # words; the scenes dev/builders/town_maps/paldea.py. Teams and levels as the walkthrough's: Nemona's second, the two
    # Team Star Grunts at the Academy's stairs)
    "paldea_nemona_2": {"flag": "pd_nemona_2", "heal": True, "battle": {
        "name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [912, 921], "levels": [8, 9],
        "team_choice": {"906": [912, 921], "909": [906, 921], "912": [909, 921]}, "tera": [None, "ELECTRIC"],
        "rewards": {"REVIVE": 3},
        "dialogue": {"player_won": ["Nemona: You beat a Terastallized Pokemon?! You're even better than I thought!"],
                     "player_lost": ["Nemona: Ha! That's the power of Terastal! Don't worry - you'll get your own soon."]}}},
    "paldea_katy": {"flag": "pd_katy", "heal": True,
                    "lines": ["Katy: You got the olive in! Now let's see how my Bug Pokemon handle you, sweetie!"], "battle": {   # (Cortondo's Gym Leader on her court, once the olive's in: 12-07)
        "name": "Katy", "class": "GYM_LEADER", "sprite": "katy.png", "team": [919, 917, 216], "levels": [14, 14, 15],
        "tera": [None, None, "BUG"], "badge_reward": "BUG", "is_boss_battle": True, "rewards": {"balls": 5, "TM021": 1},
        "dialogue": {"player_won": ["Katy: Oh my, you're a natural! Here's the Bug Badge - and my TM, Pounce. Enjoy!"],
                     "player_lost": ["Katy: Not quite baked yet! Rest up and try again, sweetie."]}}},
    "paldea_klawf_1": {"flag": "pd_klawf_1", "battle": {"movesets": {"950": ["VICE-GRIP", "ROCK-SMASH", "BLOCK", "ROCK-TOMB"]},   # (Serebii's Titan page, F3 12-10)
           # (the Stony Cliff Titan, first round: 12-07)
        "name": "Klawf", "class": "POKEMON", "sprite": "mon:950", "team": [950], "levels": [16], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Klawf scuttled away up the cliff!", "Arven: It's heading for its hideout - up the slope, quick!"],
                     "player_lost": ["Arven: Whoa, are you okay? Let's patch up your team and try again."]}}},
    "paldea_klawf_2": {"flag": "pd_klawf", "heal": True, "battle": {"movesets": {"950": ["VICE-GRIP", "ROCK-SMASH", "BLOCK", "ROCK-TOMB"]},   # (Serebii's Titan page, F3 12-10)
           # (round two: Klawf ate the Herba Mystica - a Titan's aura)
        "name": "Klawf", "class": "POKEMON", "sprite": "mon:950", "team": [950], "levels": [16], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"DEF": 1, "ATK": 1}},
        "dialogue": {"player_won": ["Klawf shrank back to its normal size and scurried off.",
                                    "Arven: You did it! The Herba Mystica's ours! Mabosstiff, hang on - I'll make you a sandwich.",
                                    "Arven: Here, your partner gets one too. It looks so happy!",
                                    "Your ride learned to Dash! Hold Shift out in the wild to race along on its back.",
                                    "Arven: That's one Titan down. I'll mark the next one on your map."],
                     "player_lost": ["Arven: That herb made it way tougher. Rest up and we'll try again."]}}},
    "paldea_brassius": {"flag": "pd_brassius", "heal": True,   # (Artazon's Gym Leader on the windmill court, once the ten Sunflora are back: 12-07)
                        "lines": ["Brassius: You found every Sunflora! Now - let us make art together, in battle!"], "battle": {
        "name": "Brassius", "class": "GYM_LEADER", "sprite": "brassius.png", "team": [548, 928, 185], "levels": [16, 16, 17],
        "tera": [None, None, "GRASS"], "badge_reward": "GRASS", "is_boss_battle": True, "rewards": {"balls": 5, "TM020": 1},
        "dialogue": {"player_won": ["Brassius: Magnificent! Your battle was a masterpiece. Take the Grass Badge - and my TM, Trailblaze."],
                     "player_lost": ["Brassius: The canvas isn't finished yet. Come back when your art has grown!"]}}},
    "paldea_giacomo": {"flag": "pd_giacomo_1", "heal": True, "battle": {   # (the Segin Squad's boss, after the Star Barrage: 12-07)
        "name": "Giacomo", "class": "BOSS", "sprite": "giacomo.png", "team": [624], "levels": [21], "is_boss_battle": True,
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Giacomo: Hm. That track had a beat I didn't expect.", "Giacomo: But the show's not over. Starmobile - drop in!"],
                     "player_lost": ["Giacomo: That's the end of your set. Come back when you've got rhythm."]}}},
    "paldea_starmobile": {"flag": "pd_giacomo", "battle": {   # (his Starmobile, the Segin Squad's Revavroom, Tera Dark)
        "name": "Segin Starmobile", "class": "POKEMON", "sprite": "alt:966_starmobile_segin", "on_map": True, "team": [966], "levels": [20], "tera": ["DARK"],
        "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 5, "TM062": 1},
        "dialogue": {"player_won": ["The Starmobile sputtered to a stop!", "Giacomo: ...That's it. Segin Squad's done. The band breaks up.",
                                    "Giacomo: Take this TM, Foul Play. You earned it.", "(Your phone buzzes.) Cassiopeia: The Dark crew's base is down. One down, four to go."],
                     "player_lost": ["Giacomo: The Starmobile hits the high notes. Try again when you're ready."]}}},
    "paldea_bombirdier_1": {"flag": "pd_bombirdier_1", "battle": {"movesets": {"962": ["ROCK-THROW", "WING-ATTACK", "PLUCK", "TORMENT"]},   # (Serebii's Titan page, F3 12-10)
           # (the Open Sky Titan, first round: 12-07)
        "name": "Bombirdier", "class": "POKEMON", "sprite": "mon:962", "team": [962], "levels": [20], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Bombirdier flapped off toward the cliff above!", "Arven: It's going back to its nest - come on!"],
                     "player_lost": ["Arven: You okay? Let's rest up and give it another go."]}}},
    "paldea_bombirdier_2": {"flag": "pd_bombirdier", "heal": True, "battle": {"movesets": {"962": ["ROCK-THROW", "WING-ATTACK", "PLUCK", "TORMENT"]},   # (Serebii's Titan page, F3 12-10)
           # (round two at its nest: the Herba Mystica - a Titan's aura)
        "name": "Bombirdier", "class": "POKEMON", "sprite": "mon:962", "team": [962], "levels": [20], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"SPA": 1, "SPE": 1}},
        "dialogue": {"player_won": ["Bombirdier shrank back down and flew away.",
                                    "Arven: Another Herba Mystica! Mabosstiff, sandwich time - and one for your partner, too.",
                                    "Your ride learned to Swim! It can carry you across the water now.",
                                    "Arven: That's two Titans down. I'll mark the next one on your map."],
                     "player_lost": ["Arven: The herb made it way tougher. Rest up and we'll try again."]}}},
    "paldea_mela": {"flag": "pd_mela_1", "heal": True, "battle": {   # (the Schedar Squad's boss, after the Star Barrage: 12-07)
        "name": "Mela", "class": "BOSS", "sprite": "mela.png", "team": [324], "levels": [27], "is_boss_battle": True,
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Mela: Tch! You actually burned through my Torkoal?", "Mela: Fine. Then you get the full blast - Starmobile, roll out!"],
                     "player_lost": ["Mela: Burned out already? Come back when you can take the heat."]}}},
    "paldea_schedar_starmobile": {"flag": "pd_mela", "battle": {   # (her Starmobile, the Schedar Squad's Revavroom, Tera Fire)
        "name": "Schedar Starmobile", "class": "POKEMON", "sprite": "alt:966_starmobile_schedar", "on_map": True, "team": [966], "levels": [27], "tera": ["FIRE"],
        "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 5, "TM038": 1},
        "dialogue": {"player_won": ["The Starmobile sputtered to a stop!", "Mela: ...Okay. You win. The Schedar Squad's done.",
                                    "Mela: Here - Flame Charge. Don't make me regret it.",
                                    "(Your phone buzzes.) Cassiopeia: The Fire crew's base is down. Two down, three to go."],
                     "player_lost": ["Mela: Ha! The Starmobile runs hot. Try again when you've cooled off."]}}},
    "paldea_orthworm_1": {"flag": "pd_orthworm_1", "battle": {"movesets": {"968": ["IRON-TAIL", "HEADBUTT", "WRAP", "SANDSTORM"]},   # (Serebii's Titan page, F3 12-10)
           # (the Lurking Steel Titan, first round: 12-07)
        "name": "Orthworm", "class": "POKEMON", "sprite": "mon:968", "team": [968], "levels": [29], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Orthworm burrowed into the ground and tunneled off!", "Arven: It's heading for its den up the valley - after it!"],
                     "player_lost": ["Arven: That thing's tough. Let's heal up and go again."]}}},
    "paldea_orthworm_2": {"flag": "pd_orthworm", "heal": True, "battle": {"movesets": {"968": ["IRON-TAIL", "HEADBUTT", "WRAP", "SANDSTORM"]},   # (Serebii's Titan page, F3 12-10)
           # (round two at its den: the Herba Mystica - a Titan's aura)
        "name": "Orthworm", "class": "POKEMON", "sprite": "mon:968", "team": [968], "levels": [29], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"DEF": 1, "SPD": 1}},
        "dialogue": {"player_won": ["Orthworm shrank back down and slithered away.",
                                    "Arven: Herba Mystica number three! Mabosstiff's going to love this one.",
                                    "Your ride learned the High Jump! It can leap up the lower rock faces now.",
                                    "Arven: I'll mark the next Titan on your map. See you there!"],
                     "player_lost": ["Arven: The herb made it super tough. Rest up and we'll try again."]}}},
    "paldea_iono_fan_1": {"flag": "pd_walksabout_1", "heal": True,   # (Iono's Gym Test, round 1 found: a fan battles you on stream, 12-07)
                          "lines": ["Mr. Walksabout: Oh! You spotted me already?", "Iono: Found him! Chat's going wild!",
                                    "Iono: Before the next round - one of my fans wants a battle. Ready?",
                                    "Fan: The Iono fan club is here! Watch me, Iono!"], "battle": {
        "name": "Iono Fan", "class": "PKMN_TRAINER", "sprite": "b2_pokefan_m.png", "team": [602, 180], "levels": [22, 22],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Fan: Aw... I lost in front of Iono!", "Iono: Scene change! Next stop: the Pokemon Center up north!"],
                     "player_lost": ["Iono: Ouch! Heal up and find Mr. Walksabout again - he's still out there."]}}},
    "paldea_iono_fan_2": {"flag": "pd_walksabout_2", "heal": True,   # (round 2 found, by the Pokemon Center: the second fan)
                          "lines": ["Mr. Walksabout: Ah! And I thought I blended right in.", "Iono: Two for two! The viewers love it!",
                                    "Fan: I'm not losing in front of Iono. Battle me!"], "battle": {
        "name": "Iono Fan", "class": "PKMN_TRAINER", "sprite": "b2_pokefan_m.png", "team": [81, 702], "levels": [22, 22],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Fan: Iono, I'm sorry...!", "Iono: Last stage - the battle court on the bridge! Can you spot him in the crowd?"],
                     "player_lost": ["Iono: So close! Heal up and find Mr. Walksabout again - he's still by the Center."]}}},
    "paldea_iono": {"flag": "pd_iono", "heal": True,   # (Levincia's Gym Leader on the bridge court, after her stream test: 12-07)
                    "lines": ["Iono: Hey hey, it's the big battle! Your eyeballs are MINE - caught in my Electroweb!",
                              "Iono: Viewers, our challenger's here. Let's make this stream legendary!"], "battle": {
        "name": "Iono", "class": "GYM_LEADER", "sprite": "iono.png", "team": [940, 939, 404, 429], "levels": [23, 23, 23, 24],
        "tera": [None, None, None, "ELECTRIC"], "badge_reward": "ELECTRIC", "is_boss_battle": True, "rewards": {"balls": 5, "TM048": 1},
        "dialogue": {"player_won": ["Iono: Whoa! Your battling's so shocking, my chat can't keep up!",
                                    "Iono: Here's the Electric Badge - and my TM, Volt Switch. Thanks for watching, everyone!"],
                     "player_lost": ["Iono: And that's the stream! Come back for a rematch - my viewers want one!"]}}},
    "paldea_kofu_hugo": {"flag": "pd_kofu_hugo", "heal": True,   # (Kofu's Gym Test at Porto Marinada: his Gym Trainer first, 12-07)
                         "lines": ["Kofu: My wallet! You're a lifesaver, kiddo!",
                                   "Kofu: But a Gym Test's a Gym Test. Show me what you've got against my Gym Trainer first!"], "battle": {
        "name": "Gym Trainer Hugo", "class": "PKMN_TRAINER", "sprite": "b2_fisherman.png", "team": [419, 692], "levels": [28, 28],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Hugo: Washed right out! Go on, Kofu's waiting."],
                     "player_lost": ["Hugo: Ha! Heal up and come back, Kofu's still at the market."]}}},
    "paldea_kofu": {"flag": "pd_kofu", "heal": True,   # (Cascarrafa's Gym Leader on the court, after the auction: 12-07)
                    "lines": ["Kofu: The wakame's in the pot, and now it's time for the main course!",
                              "Kofu: I'm Kofu, Cascarrafa's Gym Leader. Let's make this battle a feast!"], "battle": {
        "name": "Kofu", "class": "GYM_LEADER", "sprite": "kofu.png", "team": [976, 961, 740], "levels": [29, 29, 30],
        "tera": [None, None, "WATER"], "badge_reward": "WATER", "is_boss_battle": True, "rewards": {"balls": 5, "TM022": 1},
        "dialogue": {"player_won": ["Kofu: Now THAT was a full-course battle! I'm stuffed!",
                                    "Kofu: Here's the Water Badge - and my TM, Chilling Water. You earned every bite!"],
                     "player_lost": ["Kofu: Too soon out of the oven, kiddo! Come back when you're cooked through."]}}},
    "paldea_youssef": {"flag": "pd_youssef", "heal": True,   # (the Navi base's gate: Atticus's friend tries to stop you, 12-07)
                       "lines": ["Youssef: Hey! You're the one who sent that note? Atticus's crew isn't going down!",
                                 "Youssef: You'll have to get past me first!"], "battle": {
        "name": "Youssef", "class": "PKMN_TRAINER", "sprite": "b2_youngster.png", "team": [316, 944], "levels": [30, 31],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Youssef: Ugh... Fine, go in. But the crew won't make it easy!"],
                     "player_lost": ["Youssef: Ha! Turn around and go home!"]}}},
    "paldea_atticus": {"flag": "pd_atticus_1", "heal": True, "battle": {   # (the Navi Squad's boss, after the Star Barrage: 12-07)
        "name": "Atticus", "class": "BOSS", "sprite": "atticus.png", "team": [435, 89, 966], "levels": [32, 32, 33], "is_boss_battle": True,
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Atticus: Alas... my verses falter.", "Atticus: Then hear the final stanza - Starmobile, rise!"],
                     "player_lost": ["Atticus: The poem ends here. Return when your spirit is stronger."]}}},
    "paldea_navi_starmobile": {"flag": "pd_atticus", "battle": {   # (his Starmobile, the Navi Squad's Revavroom, Tera Poison)
        "name": "Navi Starmobile", "class": "POKEMON", "sprite": "alt:966_starmobile_navi", "on_map": True, "team": [966], "levels": [32], "tera": ["POISON"],
        "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 5, "TM102": 1},
        "dialogue": {"player_won": ["The Starmobile coughed out a cloud of smoke and stopped!", "Atticus: ...Defeated. The Navi Squad bows.",
                                    "Atticus: Take Gunk Shot. Let it remind you of this day.",
                                    "(Your phone buzzes.) Cassiopeia: The Poison crew's base is down. Three down, two to go."],
                     "player_lost": ["Atticus: The poison lingers. Come again when you've recovered."]}}},
    "paldea_great_tusk_1": {"flag": "pd_tusk_1", "battle": {"movesets": {"984": ["RAPID-SPIN", "BRICK-BREAK", "KNOCK-OFF", "STOMPING-TANTRUM"]},   # (Serebii's Titan page, F3 12-10)
           # (the Quaking Earth Titan, first round: 12-07; Great Tusk, its side's own)
        "name": "Great Tusk", "class": "POKEMON", "sprite": "mon:984", "team": [984], "levels": [45], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Great Tusk smashed through the rock wall and charged off!", "Arven: It's heading for its den behind the rocks - come on!"],
                     "player_lost": ["Arven: That Titan hits like a landslide. Heal up and we'll go again."]}}},
    "paldea_great_tusk_2": {"flag": "pd_tusk", "heal": True, "battle": {"movesets": {"984": ["RAPID-SPIN", "BRICK-BREAK", "KNOCK-OFF", "STOMPING-TANTRUM"]},   # (Serebii's Titan page, F3 12-10)
           # (round two at its den: the Herba Mystica - a Titan's aura)
        "name": "Great Tusk", "class": "POKEMON", "sprite": "mon:984", "team": [984], "levels": [45], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"ATK": 1, "DEF": 1}},
        "dialogue": {"player_won": ["Great Tusk shrank back down and wandered off into the desert.",
                                    "Arven: Herba Mystica number four! One more and Mabosstiff's back to its old self.",
                                    "Your ride learned to Glide! It can sail down off steep rock faces now.",
                                    "Arven: I'll mark the last Titan on your map. Thanks, really."],
                     "player_lost": ["Arven: The herb made it even stronger. Rest up and we'll try again."]}}},
    "paldea_iron_treads_1": {"flag": "pd_tusk_1", "battle": {"movesets": {"990": ["RAPID-SPIN", "IRON-HEAD", "KNOCK-OFF", "STOMPING-TANTRUM"]},   # (Serebii's Titan page, F3 12-10)
           # (the Quaking Earth Titan, first round: 12-07; Iron Treads, its side's own)
        "name": "Iron Treads", "class": "POKEMON", "sprite": "mon:990", "team": [990], "levels": [45], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Iron Treads smashed through the rock wall and charged off!", "Arven: It's heading for its den behind the rocks - come on!"],
                     "player_lost": ["Arven: That Titan hits like a landslide. Heal up and we'll go again."]}}},
    "paldea_iron_treads_2": {"flag": "pd_tusk", "heal": True, "battle": {"movesets": {"990": ["RAPID-SPIN", "IRON-HEAD", "KNOCK-OFF", "STOMPING-TANTRUM"]},   # (Serebii's Titan page, F3 12-10)
           # (round two at its den: the Herba Mystica - a Titan's aura)
        "name": "Iron Treads", "class": "POKEMON", "sprite": "mon:990", "team": [990], "levels": [45], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"ATK": 1, "DEF": 1}},
        "dialogue": {"player_won": ["Iron Treads shrank back down and wandered off into the desert.",
                                    "Arven: Herba Mystica number four! One more and Mabosstiff's back to its old self.",
                                    "Your ride learned to Glide! It can sail down off steep rock faces now.",
                                    "Arven: I'll mark the last Titan on your map. Thanks, really."],
                     "player_lost": ["Arven: The herb made it even stronger. Rest up and we'll try again."]}}},
    "paldea_nemona_3": {"flag": "pd_nemona_3", "heal": True,   # (Levincia's Gym lobby, before Iono's test: the third Gym; 12-08)
                        "lines": ["Nemona: There you are! Your third Gym - I came running!",
                                  "Nemona: Before the test - let's battle! I want to see how strong your team's gotten!"], "battle": {
        "name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [744, 921, 913], "levels": [21, 21, 22],
        "team_choice": {"906": [744, 921, 913], "909": [744, 921, 907], "912": [744, 921, 910]},
        "tera_choice": {"906": [None, None, "WATER"], "909": [None, None, "GRASS"], "912": [None, None, "FIRE"]},
        "rewards": {"FULL_HEAL": 3},
        "dialogue": {"player_won": ["Nemona: Wow! You keep getting better! Here - some Full Heals for the Gym Test."],
                     "player_lost": ["Nemona: Ha, I won! Take these Full Heals anyway - good luck with the Gym!"]}}},
    "paldea_medali_santiago": {"flag": "pd_larry_hint_1", "heal": True,   # (Medali's Gym Test: students who are after Larry too, 12-08)
                               "lines": ["Santiago: You're hunting Larry's secret menu too? Battle me for a hint!"], "battle": {
        "name": "Santiago", "class": "PKMN_TRAINER", "sprite": "sd_florian-s.png", "team": [206], "levels": [34],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Santiago: Fine, here's my hint: I could really go for some ice cream right now...",
                                    "Santiago: Maybe check the Sugar-N-Ice cart by the Treasure Eatery?"],
                     "player_lost": ["Santiago: No hint for you! Come back stronger."]}}},
    "paldea_medali_gisela": {"flag": "pd_larry_hint_2", "heal": True,
                             "lines": ["Gisela: A hint? You'll have to earn it!"], "battle": {
        "name": "Gisela", "class": "PKMN_TRAINER", "sprite": "sd_juliana-s.png", "team": [217], "levels": [34],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Gisela: Okay, okay. Listen to the blue bird Pokemon. It knows something!"],
                     "player_lost": ["Gisela: Nope! My hint stays secret."]}}},
    "paldea_medali_adara": {"flag": "pd_larry_hint_3", "heal": True,
                            "lines": ["Adara: Let's battle! Winner gets a clue!"], "battle": {
        "name": "Adara", "class": "PKMN_TRAINER", "sprite": "sd_juliana-s.png", "team": [735, 820], "levels": [34, 34],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Adara: You win. Look for a dark spot with stairs all around it - by the amphitheater."],
                     "player_lost": ["Adara: Ha! The clue's mine!"]}}},
    "paldea_larry": {"flag": "pd_larry", "heal": True,   # (Medali's Gym Leader at the Treasure Eatery, after the secret menu: 12-08)
                     "lines": ["Larry: ...So you cracked the secret menu. Guess I'm working overtime.",
                               "Larry: I'm Larry. Gym Leader, regular guy. Let's keep this simple."], "battle": {
        "name": "Larry", "class": "GYM_LEADER", "sprite": "larry.png", "team": [775, 982, 398], "levels": [35, 35, 36],
        "tera": [None, None, "NORMAL"], "badge_reward": "NORMAL", "is_boss_battle": True, "rewards": {"balls": 5, "TM025": 1},
        "dialogue": {"player_won": ["Larry: Well. That's that. You beat a normal guy fair and square.",
                                    "Larry: Here's the Normal Badge, and my TM, Facade. Now I can finally finish my lunch."],
                     "player_lost": ["Larry: That's normal. Go rest up - the eatery's open all day."]}}},
    "paldea_nemona_5": {"flag": "pd_nemona_5", "heal": True,   # (after Larry: Geeta watches Nemona's promised battle; 12-08)
                        "lines": ["Nemona: Five Badges! Okay, that battle you promised me - right now!",
                                  "Geeta: Don't mind me. I'll heal your team first. Show me what you can do."], "battle": {
        "name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [745, 704, 922, 914], "levels": [36, 36, 36, 37],
        "team_choice": {"906": [745, 704, 922, 914], "909": [745, 704, 922, 908], "912": [745, 704, 922, 911]},
        "tera_choice": {"906": [None, None, None, "WATER"], "909": [None, None, None, "GRASS"], "912": [None, None, None, "FIRE"]},
        "rewards": {"TM171": 1},
        "dialogue": {"player_won": ["Nemona: That was SO good! You're the best rival ever!",
                                    "Geeta: Impressive. Take this - Tera Blast. It takes on your Tera Type when you Terastallize.",
                                    "Geeta: I look forward to seeing you at the League."],
                     "player_lost": ["Nemona: Yes! But wow, that was close. Again soon, okay?",
                                     "Geeta: Take this Tera Blast TM anyway. I'll be watching."]}}},
    "paldea_jacq_egg": {"flag": "pd_jacq_egg",   # (Jacq's call before the sixth Gym: a Lucky Egg; 12-08)
                        "lines": ["Jacq: Hey, it's Mr. Jacq! Five Badges already? Here, take this for your next Gym.",
                                  "Jacq: A Lucky Egg - whoever holds it earns extra experience."],
                        "gift_item": {"LUCKY_EGG": 1}},
    "paldea_ryme_tas": {"flag": "pd_ryme_1", "heal": True,   # (Montenevera's Gym Test: three Double Battles on Ryme's stage, 12-08)
                        "lines": ["MC Sledge: First up on the mic: Gym Trainer Tas! Double Battle - let's go!"], "battle": {
        "name": "Gym Trainer Tas", "class": "PKMN_TRAINER", "sprite": "b2_musician.png", "team": [353, 971], "levels": [40, 40],
        "rewards": {"balls": 1}, "battle_options": {"double": True},
        "dialogue": {"player_won": ["Tas: You dropped the beat on me! Next up!"],
                     "player_lost": ["Tas: The crowd wants a better show. Try again!"]}}},
    "paldea_ryme_lani": {"flag": "pd_ryme_2", "heal": True,
                         "lines": ["MC Sledge: Round two! Gym Trainer Lani takes the stage!"], "battle": {
        "name": "Gym Trainer Lani", "class": "PKMN_TRAINER", "sprite": "b2_guitarist.png", "team": [93, 200], "levels": [40, 40],
        "rewards": {"balls": 1}, "battle_options": {"double": True},
        "dialogue": {"player_won": ["Lani: Okay, you've got rhythm. One more!"],
                     "player_lost": ["Lani: Off-key! Come back and try again."]}}},
    "paldea_ryme_sledge": {"flag": "pd_ryme_3", "heal": True,
                           "lines": ["MC Sledge: And last, it's me - MC Sledge! Show me your flow!"], "battle": {
        "name": "Gym Trainer MC Sledge", "class": "PKMN_TRAINER", "sprite": "b2_musician.png", "team": [302, 426], "levels": [40, 40],
        "rewards": {"balls": 1}, "battle_options": {"double": True},
        "dialogue": {"player_won": ["MC Sledge: That's a pass! Ryme's coming out - make some noise!"],
                     "player_lost": ["MC Sledge: The crowd's not feeling it. Heal up and try again!"]}}},
    "paldea_ryme": {"flag": "pd_ryme", "heal": True,   # (Montenevera's Gym Leader on her stage, a Double Battle: 12-08)
                    "lines": ["Ryme: Yo, challenger! You passed the test, now it's time for the best!",
                              "Ryme: I'm Ryme, and my Ghosts bring the beat. Let's battle, two on two!"], "battle": {
        "name": "Ryme", "class": "GYM_LEADER", "sprite": "ryme.png", "team": [354, 778, 972, 849], "levels": [41, 41, 41, 42],
        "tera": [None, None, None, "GHOST"], "badge_reward": "GHOST", "is_boss_battle": True, "rewards": {"balls": 5, "TM114": 1},
        "battle_options": {"double": True, "crowd": True},
        "dialogue": {"player_won": ["Ryme: That verse was fire! You earned this - the Ghost Badge.",
                                    "Ryme: And my TM, Shadow Ball. Keep that rhythm going!"],
                     "player_lost": ["Ryme: The show's over for now. Come back with a better beat!"]}}},
    "paldea_star_grunt_1": {"flag": "pd_star_1", "battle": {
        "name": "Team Star Grunt", "class": "GRUNT", "sprite": "sd_stargruntf-s.png", "team": [944], "levels": [8],
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Grunt: Whaaat?! Some new kid just beat me?!"],
                     "player_lost": ["Grunt: Heh. Stay outta Team Star's business, new kid."]}}},
    "paldea_tera_orb": {"lines": ["Nemona: Here - your very own Tera Orb! I promised, didn't I?",
                                  "Nemona: Let me see your partner... yep, its Tera Type is the same as its usual type."],
                        "gift_item": {"TERA_ORB": 1}, "flag": "pd_tera_orb"},
    "paldea_star_grunt_2": {"flag": "pd_star_2", "battle": {
        "name": "Team Star Grunt", "class": "GRUNT", "sprite": "sd_stargrunt-s.png", "team": [734], "levels": [9],
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Grunt: Terastal?! No fair! We're outta here!"],
                     "player_lost": ["Grunt: Ha! Team Star doesn't lose to new kids!"]}}},
    "paldea_victory_road": {"lines": ["Nemona: That was Geeta - the Top Champion! \"La Primera\". Cool, strong... everything I "
                                      "want to be.",
                                      "Nemona: Hey - you should aim for Champion Rank too! Beat Paldea's eight Gyms, then "
                                      "pass the Champion Assessment.",
                                      "Nemona: I made Champion in the last Treasure Hunt. Now it's your turn!"],
                            "flag": "pd_geeta"},
    "paldea_path_of_legends": {"lines": ["Arven: Got a minute? I'm after Herba Mystica - five rare herbs that can heal "
                                         "almost anything.",
                                         "Arven: Each one's guarded by a Titan Pokemon. Huge ones. I'm not great at "
                                         "battling... but together we could do it.",
                                         "Arven: I'll mark the Titans' lairs on your map."],
                               "gift_item": {"STARDUST": 1}, "flag": "pd_arven_cafe"},
    "paldea_dorm_rest": {"lines": ["(You lie down on your bed. Your Pokemon curl up beside you...)",
                                   "(Three days pass...)",
                                   "(Ding-dong! \"Good morning, students! Today our independent study begins. All students "
                                   "please gather in front of the Academy!\")"],
                         "heal": True, "flag": "pd_rested"},
})
EVENTS.update({   # (Paldea pilot: the fall to the beach and the climb back up on the dragon's back)
    "paldea_fall": {"lines": ["(The rope fence gives way!)", "(You tumble down the cliff and land on the sand far below...)"],
                    "travel": "PALDEA_ROUTE_1", "land_floor": [0, 160, 54], "flag": "pd_fell"},
    "paldea_climb": {"lines": ["(The dragon lowers itself so you can climb on...)",
                               "(It bounds up the cliff face and sets you down at the top, by the lighthouse.)"],
                     "travel": "INLET_GROTTO", "land_floor": [0, 73, 48], "flag": "pd_climbed"},
})
EVENTS.update({   # (Paldea Batch 7, 12-08: Nemona before Tulip's test, the Emotional Spectrum Practice's two Gym Trainers, Tulip;
    #  Ortega's and Eri's bases. Teams: Bulbapedia's Alfornada Gym, Ortega and Eri pages; IGN's Gym guide for Nemona's)
    "paldea_nemona_7": {"flag": "pd_nemona_7", "heal": True,   # (at Alfornada's Gym before the test: the seventh Gym)
                        "lines": ["Nemona: There you are! Six Badges - that means it's time for our next battle!",
                                  "Nemona: I've been training nonstop. Don't go easy on me!"], "battle": {
        "name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [745, 705, 923, 914], "levels": [42, 42, 42, 43],
        "team_choice": {"906": [745, 705, 923, 914], "909": [745, 705, 923, 908], "912": [745, 705, 923, 911]},
        "tera_choice": {"906": [None, None, None, "WATER"], "909": [None, None, None, "GRASS"], "912": [None, None, None, "FIRE"]},
        "rewards": {"MAX_POTION": 3},
        "dialogue": {"player_won": ["Nemona: Wow... you just keep getting stronger! I love it!",
                                    "Nemona: Here, take these Max Potions. One more Gym after this one - go get it!"],
                     "player_lost": ["Nemona: Got you this time! Here, take these Max Potions anyway.",
                                     "Nemona: Rest up and go show this Gym what you've got!"]}}},
    "paldea_tulip_emily": {"flag": "pd_tulip_2", "heal": True,   # (after the practice's first half)
                           "lines": ["Dendra: First half done! Now show those feelings in battle - Gym Trainer Emily!"], "battle": {
        "name": "Gym Trainer Emily", "class": "PKMN_TRAINER", "sprite": "b2_psychic_f.png", "team": [575, 281], "levels": [43, 43],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Emily: Such a lovely range of feelings! On to the second half."],
                     "player_lost": ["Emily: Your heart wasn't in it. Take a breath and try again."]}}},
    "paldea_tulip_rafael": {"flag": "pd_tulip_4", "heal": True,   # (after the second half)
                            "lines": ["Dendra: All the way through! Last one - Gym Trainer Rafael!"], "battle": {
        "name": "Gym Trainer Rafael", "class": "PKMN_TRAINER", "sprite": "b2_psychic_m.png", "team": [326, 876, 308], "levels": [43, 43, 43],
        "rewards": {"balls": 1},
        "dialogue": {"player_won": ["Rafael: Wonderful! You've passed the Gym Test. Tulip's waiting at the observatory."],
                     "player_lost": ["Rafael: Not quite. Stretch it out and come back."]}}},
    "paldea_tulip": {"flag": "pd_tulip", "heal": True,   # (Alfornada's Gym Leader at the observatory, after the test)
                     "lines": ["Tulip: So you're the one who made it through my Emotional Spectrum Practice.",
                               "Tulip: I'm Tulip. Let me see the colors of your feelings - and your Pokemon's!"], "battle": {
        "name": "Tulip", "class": "GYM_LEADER", "sprite": "tulip.png", "team": [981, 282, 956, 671], "levels": [44, 44, 44, 45],
        "tera": [None, None, None, "PSYCHIC"], "badge_reward": "PSYCHIC", "is_boss_battle": True, "rewards": {"balls": 5, "TM120": 1},
        "dialogue": {"player_won": ["Tulip: How beautiful. Your feelings shine through every move.",
                                    "Tulip: Here is the Psychic Badge - and my TM, Psychic. Wear them well."],
                     "player_lost": ["Tulip: Your colors are still blending. Come back when they're vivid."]}}},
    "paldea_ortega": {"flag": "pd_ortega_1", "heal": True, "battle": {   # (the Ruchbah Squad's boss, after the Star Barrage)
        "name": "Ortega", "class": "BOSS", "sprite": "ortega.png", "team": [184, 40, 927], "levels": [50, 50, 51], "is_boss_battle": True,
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Ortega: No fair! That wasn't supposed to happen!", "Ortega: Fine! Then meet my Starmobile!"],
                     "player_lost": ["Ortega: Ha! Told you. Now get out of my base!"]}}},
    "paldea_ruchbah_starmobile": {"flag": "pd_ortega", "battle": {   # (his Starmobile, the Ruchbah Squad's Revavroom, Tera Fairy)
        "name": "Ruchbah Starmobile", "class": "POKEMON", "sprite": "alt:966_starmobile_ruchbah", "on_map": True, "team": [966], "levels": [50], "tera": ["FAIRY"],
        "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 5, "TM079": 1},
        "dialogue": {"player_won": ["The Starmobile sputtered and rolled to a stop!", "Ortega: ...You beat me. The Ruchbah Squad is done.",
                                    "Ortega: Take Dazzling Gleam. Don't make it a big deal."],
                     "player_lost": ["Ortega: Hmph! Come back when you're less of a pushover."]}}},
    "paldea_eri": {"flag": "pd_eri_1", "heal": True, "battle": {   # (the Caph Squad's boss, after the Star Barrage)
        "name": "Eri", "class": "BOSS", "sprite": "eri.png", "team": [454, 766, 448, 979], "levels": [55, 55, 55, 56], "is_boss_battle": True,
        "rewards": {"balls": 2},
        "dialogue": {"player_won": ["Eri: You're strong... But I won't back down. Not yet!", "Eri: Starmobile - let's go!"],
                     "player_lost": ["Eri: I protect my crew. Come back when you're ready to face that."]}}},
    "paldea_caph_starmobile": {"flag": "pd_eri", "battle": {   # (her Starmobile, the Caph Squad's Revavroom, Tera Fighting)
        "name": "Caph Starmobile", "class": "POKEMON", "sprite": "alt:966_starmobile_caph", "on_map": True, "team": [966], "levels": [56], "tera": ["FIGHTING"],
        "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 5, "TM167": 1},
        "dialogue": {"player_won": ["The Starmobile let out a roar of smoke and stopped!", "Eri: ...It's over. The Caph Squad lost.",
                                    "Eri: Take Close Combat. You've earned it."],
                     "player_lost": ["Eri: Stand up again when you're stronger. I'll be here."]}}},
})
EVENTS.update({   # (Paldea Batch 8, 12-08: Grusha after the Snow Slope Run; the False Dragon Titan - Dondozo twice, then
    #  Tatsugiri - and the Spicy Herba Mystica (the ride climbs). Teams: Bulbapedia's Glaseado Gym and Casseroya Lake pages,
    #  IGN's False Dragon Titan guide; the Titans' levels one over IGN's recommended 55, as every Titan before)
    "paldea_grusha": {"flag": "pd_grusha", "heal": True,   # (Glaseado's Gym Leader on the court above the Gym, after the run)
                      "lines": ["Grusha: So you cleared the Snow Slope Run. Not bad.",
                                "Grusha: I'm Grusha. Let's see if your team can keep its cool."], "battle": {
        "name": "Grusha", "class": "GYM_LEADER", "sprite": "grusha.png", "team": [873, 614, 975, 334], "levels": [47, 47, 47, 48],
        "tera": [None, None, None, "ICE"], "badge_reward": "ICE", "is_boss_battle": True, "rewards": {"balls": 5, "TM124": 1},
        "dialogue": {"player_won": ["Grusha: ...You melted right through my ice. That's the real deal.",
                                    "Grusha: The Ice Badge is yours - and my TM, Ice Spinner. That's all eight, isn't it?"],
                     "player_lost": ["Grusha: Too cold for you? Warm up and come back."]}}},
    "paldea_dondozo_1": {"flag": "pd_dondozo_1",
                         "lines": ["Tatsugiri: Taitaaan! Taitaaan!", "(The water churns - something huge is rising out of the lake!)",
                                   "(Your phone buzzes.) Arven: Is that it? The False Dragon Titan! Go for it - I'm on my way!"], "battle": {   # (the False Dragon Titan, first round: the Tatsugiri called it)
        "name": "Dondozo", "class": "POKEMON", "sprite": "mon:977", "team": [977], "levels": [56], "rewards": {"balls": 0},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["Dondozo dove into the lake and swam off!", "Arven: (on the phone) It's heading for the far island - I'll meet you there!"],
                     "player_lost": ["Arven: (on the phone) You okay? That thing's enormous. Heal up and try again."]}}},
    "paldea_dondozo_2": {"flag": "pd_dondozo_2", "heal": True, "battle": {   # (round two at its den: the Herba Mystica - a Titan's aura)
        "name": "Dondozo", "class": "POKEMON", "sprite": "mon:977", "team": [977], "levels": [56], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "totem": {"aura": {"ATK": 1, "DEF": 1}},
        "dialogue": {"player_won": ["Dondozo flopped over and lay still.", "Arven: We did it! That's the last Titan - wait, what's that little guy doing?"],
                     "player_lost": ["Arven: The herb made it even tougher. Rest up and we'll go again."]}}},
    "paldea_tatsugiri": {"flag": "pd_dondozo", "heal": True, "battle": {"movesets": {"978": ["MUDDY-WATER", "ICY-WIND", "TAUNT", "DRAGON-PULSE"]},   # (Serebii's Titan page, F3 12-10)
           # (round three: the Tatsugiri was the real Titan all along)
        "name": "Tatsugiri", "class": "POKEMON", "sprite": "mon:978", "team": [978], "levels": [57], "rewards": {"balls": 3},
        "is_boss_battle": True, "no_catch": True, "titan": 2,
        "dialogue": {"player_won": ["Tatsugiri shrank back down and darted into the water.",
                                    "Arven: The Tatsugiri was the Titan the whole time - a false dragon! That's all five Herba Mystica!"],
                     "player_lost": ["Arven: Tiny, but tough! Let's heal up and try again."]}}},
})
EVENTS.update({   # (Paldea Batch 9, 12-08: the three finales. Victory Road - Rika's interview (a pick-list quiz: a wrong
    #  answer and you try again, Jordan 12-08), the Elite Four, Geeta on the League's roof, Nemona in Mesagoza's plaza;
    #  Path of Legends - Arven at the lighthouse; Starfall Street - Clavell at the Academy's doors, Penny in the schoolyard,
    #  her TM on the school stairs. Teams: Bulbapedia's Pokemon League (Paldea) page, IGN's Nemona / Arven / Cassiopeia
    #  guides; Nemona's and Clavell's last Pokemon by your starter, as every battle of theirs before)
    "paldea_rika_interview": {"quiz_flag": "pd_interview", "must_be_right": True,
                              "lines": ["Rika: Welcome to the Pokemon League. I'm Rika - I'll be running your interview today.",
                                        "Rika: Just a few questions about your journey. Relax!"],
                              "quiz": [{"q": "Which school do you attend?", "options": ["{academy}", "Mesagoza Prep", "Levincia Tech"], "right": 0},   # (your side's: Naranja / Uva)
                                       {"q": "Whose Gym is in Cascarrafa?", "options": ["Katy's", "Kofu's", "Iono's"], "right": 1},
                                       {"q": "What was the test at Medali's Gym?", "options": ["Order the secret menu", "Roll a giant olive", "Ride down a snow slope"], "right": 0},
                                       {"q": "Which Gym Leader uses Ice-type Pokemon?", "options": ["Tulip", "Larry", "Grusha"], "right": 2},
                                       {"q": "How many Gym Badges have you earned?", "options": ["Six", "Seven", "Eight"], "right": 2}],
                              "after": ["Rika: Perfect! You've passed the interview.",
                                        "Rika: The Elite Test is through the door behind me. ...And I'll see you in there."],
                              "wrong": ["Rika: Hmm, not quite. Take a breath and we'll start again from the top."]},
    "paldea_rika": {"flag": "pd_rika", "heal": True,   # (the Elite Four, one after another in the Elite Test hall: healed between)
                    "lines": ["Rika: Surprise! Interviewer, and Elite Four. I'm Rika, and I use Ground types.",
                              "Rika: Let's dig in!"], "battle": {
        "name": "Elite Four Rika", "class": "ELITE_FOUR", "sprite": "rika.png", "team": [340, 323, 232, 51, 980],
        "levels": [57, 57, 57, 57, 58], "tera": [None, None, None, None, "GROUND"], "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Rika: Ha! You kept your footing. Poppy's up next."],
                     "player_lost": ["Rika: Buried! Come back and dig yourself out."]}}},
    "paldea_poppy": {"flag": "pd_poppy", "heal": True,
                     "lines": ["Poppy: Hi hi! I'm Poppy, and I'm in the Elite Four! My Pokemon are Steel types!",
                               "Poppy: Don't go easy on me just 'cause I'm little!"], "battle": {
        "name": "Elite Four Poppy", "class": "ELITE_FOUR", "sprite": "poppy.png", "team": [879, 462, 437, 823, 959],
        "levels": [58, 58, 58, 58, 59], "tera": [None, None, None, None, "STEEL"], "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Poppy: Aww... you're super strong. Larry's next!"],
                     "player_lost": ["Poppy: Yay, I won! Try again, okay?"]}}},
    "paldea_larry_e4": {"flag": "pd_larry_e4", "heal": True,
                        "lines": ["Larry: ...Us again. Yes, I'm Elite Four too. Flying types, this time.",
                                  "Larry: Overtime's still time. Let's get it done."], "battle": {
        "name": "Elite Four Larry", "class": "ELITE_FOUR", "sprite": "larry.png", "team": [357, 7041, 334, 398, 973],
        "levels": [59, 59, 59, 59, 60], "tera": [None, None, None, None, "FLYING"], "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Larry: Clocking out. Hassel's the last of us."],
                     "player_lost": ["Larry: Back to work. Come try again."]}}},
    "paldea_hassel": {"flag": "pd_hassel", "heal": True,
                      "lines": ["Hassel: I am Hassel - art teacher at the Academy, and last of the Elite Four.",
                                "Hassel: My Dragon types and I will paint this battle in bold strokes!"], "battle": {
        "name": "Elite Four Hassel", "class": "ELITE_FOUR", "sprite": "hassel.png", "team": [715, 612, 691, 841, 998],
        "levels": [60, 60, 60, 60, 61], "tera": [None, None, None, None, "DRAGON"], "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Hassel: A masterpiece... and not mine. You've passed the Elite Test!",
                                    "Hassel: The Top Champion waits on the roof. Up the north stairs!"],
                     "player_lost": ["Hassel: An unfinished canvas. Come back and complete it."]}}},
    "paldea_geeta_champ": {"flag": "pd_geeta_champ", "heal": True,   # (the League's roof court: the Champion Assessment's last battle)
                           "lines": ["Geeta: So you've come this far. I'm Geeta, chairwoman of the League and Top Champion.",
                                     "Geeta: This is the final test of your Champion Assessment. Show me everything."], "battle": {
        "name": "Top Champion Geeta", "class": "CHAMPION", "sprite": "geeta.png", "team": [956, 673, 976, 713, 983, 970],
        "levels": [61, 61, 61, 61, 61, 62], "tera": [None, None, None, None, None, "ROCK"], "is_boss_battle": True,
        "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Geeta: ...Splendid. You've passed your Champion Assessment.",
                                    "Geeta: From today, you're a Champion of Paldea. Congratulations."],
                     "player_lost": ["Geeta: Not today. Train well, and come back to the roof."]}}},
    "paldea_champion": {"lines": ["Geeta: Your name goes on the League's register as a Champion-ranked trainer.",
                                  "Geeta: Now - someone has been pacing outside the whole time. Let's go down."],
                        "flag": "pd_champion", "scene": "hall_of_fame", "call": False, "travel": "PALDEA_LEAGUE"},   # (your
    #  team on the register: the Hall of Fame's record, no call from Mum yet - The Way Home is still to come; 12-12)
    "paldea_nemona_8": {"flag": "pd_nemona_champ", "heal": True,   # (Mesagoza's central plaza by the Center: champion to champion)
                        "lines": ["Nemona: You came! Champion versus Champion - I've waited for this since the day we met!",
                                  "Nemona: No holding back. Let's go!"], "battle": {
        "name": "Champion Nemona", "class": "CHAMPION", "sprite": "nemona.png", "team": [745, 706, 982, 968, 923, 914],
        "levels": [65, 65, 65, 65, 65, 66],
        "team_choice": {"906": [745, 706, 982, 968, 923, 914], "909": [745, 706, 982, 968, 923, 908], "912": [745, 706, 982, 968, 923, 911]},
        "tera_choice": {"906": [None, None, None, None, None, "WATER"], "909": [None, None, None, None, None, "GRASS"], "912": [None, None, None, None, None, "FIRE"]},
        "is_boss_battle": True, "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Nemona: That was... the best battle of my whole life. You're amazing!",
                                    "Nemona: We're real rivals now. Let's head back to the Academy - I'm wiped out!"],
                     "player_lost": ["Nemona: Ha! But that was close. Rematch - right now? Heal up first!"]}}},
    # (F12 12-14, as in Scarlet - IGN's Victory Road and Starfall Street ends: back to your dorm room after Nemona's battle,
    #  and after Team Star's bosses are reunited, where the Director's call comes)
    "paldea_nemona_dorm": {"flag": "pd_nemona_dorm", "heal": True,
                           "lines": ["(You and Nemona walk back up to the Academy together, talking about every turn of the battle...)"],
                           # (then she says her piece at your dorm room's door: the dorm's own scene, F12 12-14)
                           "travel": "PALDEA_ACADEMY", "land": ["dorm", 5, 6]},
    "paldea_star_dorm": {"flag": "pd_star_dorm", "also_flags": ["pd_star_gather"], "unset_flags": ["pd_star_night"], "heal": True,   # (the gather scene's own flag: the
                         #  travel leaves the schoolyard before that scene can set it)
                         "lines": ["(Back in your dorm room. Team Star are together again - you can still hear them laughing outside.)",
                                   "(Ding-dong! \"Would {player_name} please come to the Director's Office? Thank you.\")"],
                         "travel": "PALDEA_ACADEMY", "land": ["dorm", 5, 6]},
    "paldea_arven_lab": {"flag": "path_of_legends_complete", "heal": True,   # (the lighthouse lab: his parent's message, then the battle)
                         "lines": ["Arven: Thanks for coming. This lighthouse was my hideout when I was little."],
                         "scene": "flashback", "title": "Memories... Arven",   # (F12 12-13: his memory, then the battle)
                         "cast": ["sheet:pd_arven.png", "mon:942"],   # (Maschiff: its following sheet, facing you)
                         "beats": [[-1, "The lab under the lighthouse, years ago. A boy and a puppy, and a screen that never switched off."],
                                   [0, "Arven: Mum's busy again. ...It's fine. You're here, right, Maschiff?"],
                                   [1, "(Maschiff barked and pressed against his leg.)"],
                                   [-1, "A message blinked on the screen: the Professor, too busy for supper. Again."],
                                   [0, "Arven: Then I'll make the sandwiches. Good ones. ...Someone has to."]],
                         "after": ["Arven: Mabosstiff's all better now, because of you. So... battle me. Him and me, full strength."], "battle": {
        "name": "Arven", "class": "PKMN_TRAINER", "sprite": "arven.png", "team": [820, 949, 934, 952, 91, 943],
        "levels": [58, 61, 62, 60, 59, 63], "tera": [None, None, None, None, None, "DARK"], "is_boss_battle": True,
        "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Arven: Ha... we lost, buddy. But we fought like ourselves again.",
                                    "Arven: Here - one of my special sandwiches. You've earned it. Thanks, for real."],
                     "player_lost": ["Arven: We did it, Mabosstiff! ...Come back anytime for another round."]}}},
    "paldea_clavell": {"flag": "pd_clive", "also_flags": ["pd_star_night"],   # (night falls - assets/data/night_tint.json; Clive at the Academy's doors, all five squads beaten: Cassiopeia's message - F12 12-14,
                       "lines": ["Clive: You did it - all five squad bosses! Operation Starfall's nearly done.",   #  Bulbapedia's Penny page)
                                 "Clive: Cassiopeia just messaged me. The big boss wants to meet you - here, in the schoolyard, after dark.",
                                 "Clive: I'll be there too. I want to see how this ends."]},
    "paldea_penny": {"flag": "pd_penny", "heal": True,   # (the schoolyard at night: Cassiopeia is Penny)
                     "lines": ["Penny: ...It's me. I'm Cassiopeia. I made Team Star, and I started Operation Starfall.",
                               "Penny: I wanted the bullies gone and my friends safe. Then I asked you to tear it all down.",
                               "Penny: Clive, record this for the bosses, okay? ...So let's finish it. My Eevee family and me - full power."], "battle": {
        "name": "Penny", "class": "BOSS", "sprite": "penny.png", "team": [197, 136, 134, 135, 470, 700],
        "levels": [62, 62, 62, 62, 62, 63], "tera": [None, None, None, None, None, "FAIRY"], "is_boss_battle": True,
        "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Penny: ...Yeah. You win. Operation Starfall's over.",
                                    "Penny: Team Star's reign is over. ...Good. That's what I wanted."],
                     "player_lost": ["Penny: Not good enough. Come back and finish it."]}}},
    "paldea_star_office": {"flag": "pd_star_office", "heal": True,   # (the Director's office: his thanks, a battle, then Penny owns up)
                           "lines": ["Clavell: Thank you. Without you, I'd never have learned what Team Star went through.",
                                     "Clavell: Allow me to thank you properly - as a Trainer!"],
                           "battle": {
        "name": "Director Clavell", "class": "BOSS", "sprite": "clavell.png", "team": [765, 460, 855, 591, 130, 911],
        "levels": [60, 60, 60, 60, 60, 61],
        "team_choice": {"906": [765, 460, 855, 591, 130, 911], "909": [765, 460, 855, 229, 591, 914], "912": [765, 460, 855, 130, 229, 908]},   # (Serebii's three teams, F3 12-10: Houndoom / Gyarados by starter)
        "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Clavell: Splendid! Thank you - for Team Star, and for letting an old man help.",
                                    "(Penny comes in.)",
                                    "Penny: Um... about the LP you got for each base. I took it from the League's system. I hacked it.",
                                    "Penny: So punish me more than the others. That's only fair.",
                                    "Clavell: ...I'll talk it over with Chairwoman Geeta. For now, thank you both. Operation Starfall is complete."],
                     "player_lost": ["Clavell: Not quite! Come back when you're ready."]}}},
    "paldea_star_memory": {"flag": "pd_star_memory",   # (F12 12-14: after Penny's battle, as in Scarlet - her last call with the bosses)
                           "scene": "flashback", "title": "A year and a half ago...",
                           "cast": ["sheet:pd_penny.png", "sheet:g5_giacomo.png", "sheet:g5_mela.png", "sheet:g5_atticus.png",
                                    "sheet:g5_ortega.png", "sheet:g5_eri.png"],
                           "beats": [[-1, "Late at night, after the bullies had gone. The squad bosses on a call with their big boss."],
                                     [1, "Giacomo: Boss, you can't take all the blame yourself!"],
                                     [2, "Mela: We stood up to them together. We'll answer for it together."],
                                     [0, "Penny: It's fine. If it's only me, you all get to stay at school."],
                                     [4, "Ortega: But... we'll see you again, right?"],
                                     [0, "Penny: Thanks for being my friends. You're my greatest treasure. ...Hasta la vistar."],
                                     [-1, "She'd been standing just outside their door. The next day, she left for Galar."]]},
    "paldea_penny_tm": {"flag": "starfall_street_complete",   # (the school stairs, after she runs up them: her thank-you)
                        "lines": ["(Penny left something on the step: a TM, with a little star drawn on it.)"],
                        "gift_item": {"TM169": 1}},
    # ---- Batch 10 (paldea-2 12-08): The Way Home - the Zero Gate, Area Zero's four Research Stations, the Zero Lab, the
    # AI Professor and the other Koraidon; the ending (Bulbapedia's Area Zero and Zero Lab pages, IGN's The Way Home). The
    # Paradox Pokemon fights are tag battles beside Nemona / Penny / Arven (the block after this one; F8 12-12). Each
    # side its own (12-09, the encyclopedia: Jordan 12-06, both versions' stories): Scarlet's ancient Paradox Pokemon, Sada
    # and Koraidon; Violet's (the "_v" events, same flags) future ones, Turo and Miraidon.
    "paldea_zero_gate": {"flag": "pd_zero_gate",   # (the Zero Gate's lobby: Arven, once all three paths are done)
                         "lines": ["Arven: You made it. This is the Zero Gate - the only way down into Area Zero.",
                                   "Arven: The Professor sent a message. They need help, at the very bottom of the crater.",
                                   "Arven: I can't go alone. Neither of us should. ...Let's head down together. The lift's this way."]},
    "paldea_zero_landing": {"flag": "pd_zero_landing",   # (the lift's landing in the Upper Field: Nemona and Penny catch up)
                            "lines": ["Nemona: Wait up! You didn't think you were going without me, did you?",
                                      "Penny: ...Arven asked me to come. Clavell said it was okay. Hi.",
                                      "Arven: Then it's the four of us. The Professor's voice came over the radio just now -",
                                      "Professor: The door to the Zero Lab is sealed. Four locks, one in each Research Station.",
                                      "Professor: Station No. 1 is nearest - east of you. Please hurry. And... be careful."]},
    "paldea_zero_glimmora": {"flag": "pd_zero_st1_mon", "heal": True, "battle": {   # (outside Research Station No. 1)
        "name": "Glimmora", "class": "POKEMON", "sprite": "mon:970", "team": [970], "levels": [62], "rewards": {"balls": 2},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Glimmora fled down the slope!", "Nemona: The station's clear - let's get inside!"],
                     "player_lost": ["Arven: That thing's tough. Let's regroup and try again."]}}},
    "paldea_zero_lock1": {"flag": "pd_zero_lock1",   # (inside Station No. 1: the first lock)
                          "lines": ["You pressed the button on the terminal. A lock somewhere far below clicked open.",
                                    "Professor: One down. Station No. 2 is to the west, further down. There's a bed here - rest if you need it."]},
    "paldea_zero_screamtail": {"flag": "pd_zero_st2_mon", "heal": True, "battle": {   # (outside Research Station No. 2)
        "name": "Scream Tail", "class": "POKEMON", "sprite": "mon:985", "team": [985], "levels": [62], "rewards": {"balls": 2},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Scream Tail bounded away into the grass.",
                                    "Penny: That... wasn't any Jigglypuff I've ever seen."],
                     "player_lost": ["Penny: Let's back off and heal. Then try again."]}}},
    "paldea_zero_ironbundle": {"flag": "pd_zero_st2_mon", "heal": True, "battle": {   # (Violet: outside Station No. 2)
        "name": "Iron Bundle", "class": "POKEMON", "sprite": "mon:991", "team": [991], "levels": [62], "rewards": {"balls": 2},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Iron Bundle skidded away across the grass.",
                                    "Penny: That... wasn't any Delibird I've ever seen."],
                     "player_lost": ["Penny: Let's back off and heal. Then try again."]}}},
    "paldea_zero_lock2": {"flag": "pd_zero_lock2",   # (inside Station No. 2: the second lock; the Scarlet Book)
                          "lines": ["You pressed the button. The second lock opened.",
                                    "Arven: ...This is the Scarlet Book. The one from my childhood. Professor Sada's notes are in it.",
                                    "Arven: Ancient Pokemon, brought here from the past. Here - you should carry it.",
                                    "Professor: Station No. 3 is to the east, near the cloud layer."],
                          "gift_item": {"SCARLET_BOOK": 1}},   # (F12 12-14: the book in the Bag, as in Scarlet - Bulbapedia's Scarlet Book)
    "paldea_zero_lock2_v": {"flag": "pd_zero_lock2",   # (Violet: the Violet Book)
                            "lines": ["You pressed the button. The second lock opened.",
                                      "Arven: ...This is the Violet Book. The one from my childhood. Professor Turo's notes are in it.",
                                      "Arven: Future Pokemon, brought here from what's to come. Here - you should carry it.",
                                      "Professor: Station No. 3 is to the east, near the cloud layer."],
                            "gift_item": {"VIOLET_BOOK": 1}},
    "paldea_zero_greattusk": {"flag": "pd_zero_st3_mon", "heal": True, "battle": {   # (outside Research Station No. 3)
        "name": "Great Tusk", "class": "POKEMON", "sprite": "mon:984", "team": [984], "levels": [62], "rewards": {"balls": 2},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Great Tusk thundered off past the station!", "Nemona: Phew! That one hit hard!"],
                     "player_lost": ["Nemona: Ow... let's heal up and go again!"]}}},
    "paldea_zero_irontreads": {"flag": "pd_zero_st3_mon", "heal": True, "battle": {   # (Violet: outside Station No. 3)
        "name": "Iron Treads", "class": "POKEMON", "sprite": "mon:990", "team": [990], "levels": [62], "rewards": {"balls": 2},
        "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Iron Treads rolled off past the station!", "Nemona: Phew! That one hit hard!"],
                     "player_lost": ["Nemona: Ow... let's heal up and go again!"]}}},
    "paldea_zero_lock3": {"flag": "pd_zero_lock3",   # (inside Station No. 3)
                          "lines": ["You pressed the button. The third lock opened.",
                                    "Professor: The last station is below the clouds, in the caves. Go down through the cloud layer."]},
    "paldea_zero_lock4": {"flag": "pd_zero_lock4",   # (inside Station No. 4: the last lock)
                          "lines": ["You pressed the button. The fourth lock opened with a heavy clang.",
                                    "Professor: That's all four. The Zero Lab is open. Come down to the bottom of the crater."]},
    "paldea_zero_lab_door": {"flag": "pd_zero_lab_open", "heal": True, "battle": {   # (the lab's door: Paradox Pokemon swarm)
        "name": "Paradox Pokemon", "class": "POKEMON", "sprite": "mon:984", "team": [984, 986, 987], "levels": [64, 64, 64],
        "rewards": {"balls": 5}, "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Paradox Pokemon fell back - but more are coming!",
                                    "Nemona: Go on, get inside! We'll hold them off out here!",
                                    "Arven: Go! The Professor's waiting!"],
                     "player_lost": ["Penny: There's too many! Heal up - we'll go again together."]}}},
    "paldea_zero_lab_door_v": {"flag": "pd_zero_lab_open", "heal": True, "battle": {   # (Violet: Iron Treads, Iron Hands, Iron Jugulis)
        "name": "Paradox Pokemon", "class": "POKEMON", "sprite": "mon:990", "team": [990, 992, 993], "levels": [64, 64, 64],
        "rewards": {"balls": 5}, "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["The Paradox Pokemon fell back - but more are coming!",
                                    "Nemona: Go on, get inside! We'll hold them off out here!",
                                    "Arven: Go! The Professor's waiting!"],
                     "player_lost": ["Penny: There's too many! Heal up - we'll go again together."]}}},
    "paldea_ai_sada_talk": {"flag": "pd_zero_lab_talk",   # (the Zero Lab's hall: the Professor - an AI)
                            "lines": ["Professor: You came. Thank you. ...I owe you the truth.",
                                      "Professor: I am not {professor}. I'm an AI - a robot {professor} built. The real one is gone.",
                                      "Professor: The time machine below must be shut down, or Paldea will be overrun by Paradox Pokemon.",
                                      "Professor: Bring the book Arven gave you. Take the lift down - I'll meet you there."]},
    "paldea_ai_sada": {"flag": "pd_ai_sada", "heal": True,   # (the time machine room: the book on the pedestal, then the battle)
                       "take_item": {"SCARLET_BOOK": 1},   # (F12 12-14: the book goes into the machine)
                       "lines": ["You placed the Scarlet Book on the pedestal. The machine began to shut down -",
                                 "Professor: ...Warning. Protection protocol engaged. I must defend the machine. I'm sorry.",
                                 "Professor: Please - defeat me."], "battle": {
        "name": "AI Professor Sada", "class": "BOSS", "sprite": "sd_sada-ai.png", "team": [988, 985, 986, 987, 989, 1005],
        "levels": [66, 66, 66, 66, 66, 67], "is_boss_battle": True, "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Professor: ...Thank you. Now - wait. Something's wrong.",
                                    "PARADISE PROTECTION PROTOCOL ACTIVATED. All Poke Balls not registered to the Professor are locked."],
                     "player_lost": ["Professor: Please... try again. You have to stop me."]}}},
    "paldea_ai_turo": {"flag": "pd_ai_sada", "heal": True,   # (Violet: AI Turo, the future Paradox team - Bulbapedia's Zero Lab)
                       "take_item": {"VIOLET_BOOK": 1},
                       "lines": ["You placed the Violet Book on the pedestal. The machine began to shut down -",
                                 "Professor: ...Warning. Protection protocol engaged. I must defend the machine. I'm sorry.",
                                 "Professor: Please - defeat me."], "battle": {
        "name": "AI Professor Turo", "class": "BOSS", "sprite": "sd_turo-ai.png", "team": [994, 991, 992, 993, 995, 1006],
        "levels": [66, 66, 66, 66, 66, 67], "is_boss_battle": True, "rewards": {"balls": 10},
        "dialogue": {"player_won": ["Professor: ...Thank you. Now - wait. Something's wrong.",
                                    "PARADISE PROTECTION PROTOCOL ACTIVATED. All Poke Balls not registered to the Professor are locked."],
                     "player_lost": ["Professor: Please... try again. You have to stop me."]}}},
    "paldea_zero_koraidon": {"world": "paldea_bosses", "guardian": True, "flag": "pd_zero_koraidon",   # (the other {legend} against your own:
        "lines": ["A second {legend} roared down from the machine - the one from long ago.",   # src/world/paldea_bosses.py; F8 12-12)
                  "You reached for a Poke Ball... It won't open! None of them will!",
                  "One Poke Ball shook in your Bag - the one Arven gave you. Your {legend} leapt out to face its rival!"],
        "dialogue": {"player_won": ["The other {legend} fell. The Paradise Protection Protocol shut off.",
                                    "Professor: The machine can't stop while I'm part of it. So I'll go - through it, with it.",
                                    "Professor: Take care of each other. And of {legend}. ...Goodbye.",
                                    "The time machine went dark. Arven, Nemona and Penny ran in. It was over.",
                                    "...You all took the long way home, to Mesagoza."],
                     "player_lost": ["Arven: Not yet! Get back up - we can still do this!"]}},
    "paldea_zero_miraidon": {"world": "paldea_bosses", "guardian": True, "flag": "pd_zero_koraidon",   # (the other {legend} against your own:
        "lines": ["A second {legend} roared down from the machine - the one from the far future.",   # src/world/paldea_bosses.py; F8 12-12)
                  "You reached for a Poke Ball... It won't open! None of them will!",
                  "One Poke Ball shook in your Bag - the one Arven gave you. Your {legend} leapt out to face its rival!"],
        "dialogue": {"player_won": ["The other {legend} fell. The Paradise Protection Protocol shut off.",
                                    "Professor: The machine can't stop while I'm part of it. So I'll go - through it, with it.",
                                    "Professor: Take care of each other. And of {legend}. ...Goodbye.",
                                    "The time machine went dark. Arven, Nemona and Penny ran in. It was over.",
                                    "...You all took the long way home, to Mesagoza."],
                     "player_lost": ["Arven: Not yet! Get back up - we can still do this!"]}},
    "paldea_way_home_end": {"flag": "beat_paldea_champion",   # (the Director's office after the credits: the region's end)
                            "lines": ["Clavell: Welcome back - all of you. I've heard everything. You did something remarkable.",
                                      "Clavell: Please take this. A Master Ball - for the one who saved Paldea.",
                                      "Nemona: And now that that's over... let's have a battle tournament! Students AND teachers!",
                                      "Clavell: An excellent idea. And Geeta would like you to inspect the Gyms again, Champion."],
                            "gift_item": {"MASTER_BALL": 1}},
    # ---- Batch 11 (paldea-2 12-09): Geeta's Gym Inspections - each Leader again, Scarlet's gym_<type>_leader_02 teams
    # (Lv65, the ace Lv66 and Terastallized; assets/data/paldea_postgame.json, dev/builders/paldea_postgame.py). After the ending.
    "paldea_insp_katy": {"flag": "pd_insp_katy", "heal": True, "lines": ["Katy: An inspection? Oh my, Geeta's sent you! Well then, let's see how sweet you've grown, sweetie!"], "battle": {"name": "Katy", "class": "GYM_LEADER", "sprite": "katy.png", "team": [920, 205, 918, 214, 217], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "BUG"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Katy: Fresh from the oven - you passed with flying colors! I'll tell Geeta myself."], "player_lost": ["Katy: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_brassius": {"flag": "pd_insp_brassius", "heal": True, "lines": ["Brassius: The Champion, here to judge my Gym! Then let us paint the grandest canvas yet!"], "battle": {"name": "Brassius", "class": "GYM_LEADER", "sprite": "brassius.png", "team": [549, 286, 763, 930, 185], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "GRASS"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Brassius: Magnificent... A masterpiece to report to the Top Champion."], "player_lost": ["Brassius: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_iono": {"flag": "pd_insp_iono", "heal": True, "lines": ["Iono: An inspection stream?! Chat's going wild! Let's give 'em a show, Champ!"], "battle": {"name": "Iono", "class": "GYM_LEADER", "sprite": "iono.png", "team": [941, 939, 101, 405, 429], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "ELECTRIC"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Iono: Ahh, total wipeout! Still, best ratings ever. Tell Geeta I said hi!"], "player_lost": ["Iono: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_kofu": {"flag": "pd_insp_kofu", "heal": True, "lines": ["Kofu: The Champion's come to taste my Gym? Then I'll serve up my finest dish!"], "battle": {"name": "Kofu", "class": "GYM_LEADER", "sprite": "kofu.png", "team": [976, 279, 961, 693, 740], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "WATER"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Kofu: Now that's a feast! Report it to Geeta - Kofu's Gym is cooking just fine."], "player_lost": ["Kofu: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_larry": {"flag": "pd_insp_larry", "heal": True, "lines": ["Larry: ...An inspection. More work. Fine - let's get it over with properly."], "battle": {"name": "Larry", "class": "GYM_LEADER", "sprite": "larry.png", "team": [916, 775, 628, 982, 398], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "NORMAL"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Larry: You're as tough as ever. My report's done, then. Back to lunch."], "player_lost": ["Larry: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_ryme": {"flag": "pd_insp_ryme", "heal": True, "lines": ["Ryme: Inspection's on, the mic is hot - let's see if you can keep the beat, Champ!"], "battle": {"name": "Ryme", "class": "GYM_LEADER", "sprite": "ryme.png", "team": [354, 778, 442, 972, 849], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "GHOST"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Ryme: You dropped the beat on me again. Tell Geeta the show's still on."], "player_lost": ["Ryme: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_tulip": {"flag": "pd_insp_tulip", "heal": True, "lines": ["Tulip: Geeta's inspection? How exciting - let me show you my most beautiful colors."], "battle": {"name": "Tulip", "class": "GYM_LEADER", "sprite": "tulip.png", "team": [981, 282, 956, 475, 671], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "PSYCHIC"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Tulip: Such vivid feelings! You've grown lovelier still. I'll let Geeta know."], "player_lost": ["Tulip: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_insp_grusha": {"flag": "pd_insp_grusha", "heal": True, "lines": ["Grusha: ...An inspection. I'll make it cold enough to count."], "battle": {"name": "Grusha", "class": "GYM_LEADER", "sprite": "grusha.png", "team": [873, 614, 975, 461, 334], "levels": [65, 65, 65, 65, 66], "tera": [None, None, None, None, "ICE"], "is_boss_battle": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Grusha: ...You're the real thing. I'll tell Geeta my Gym passed - barely."], "player_lost": ["Grusha: Not this time, Champion. Rest up and come back!"]}}},
    "paldea_ace_done": {"flag": "pd_ace_told", "lines": ["Nemona: Every Gym inspected? Then it's time! The Academy Ace Tournament - students AND teachers!", "Nemona: Come to the Academy's front steps when you're ready. I'll be waiting!"]},
})
# ---- F8 (paldea-2 12-12): Area Zero's battles as tag battles, as in Scarlet - Nemona at Station No. 1, Penny at No. 2, Arven at
# No. 3, then the lab door's three in a row with each of them (Bulbapedia's Area Zero page: both sides' Pokemon and moves).
_QBP = ["QUICK-ATTACK", "BABY-DOLL-EYES"]
AREA_ZERO_FRIENDS = {
    "Nemona": {"name": "Nemona", "class": "PKMN_TRAINER", "sprite": "nemona.png", "team": [745, 706, 982, 968, 923, 914],
               "team_choice": {"906": [745, 706, 982, 968, 923, 914], "909": [745, 706, 982, 968, 923, 908],   # (her starter: the
                               "912": [745, 706, 982, 968, 923, 911]},                                       # one yours is weak to)
               "levels": [65, 65, 65, 65, 65, 66],
               "movesets": {"745": ["ACCELEROCK", "DRILL-RUN", "STONE-EDGE", "STEALTH-ROCK"],
                            "706": ["DRAGON-PULSE", "MUDDY-WATER", "ICE-BEAM", "SLUDGE-BOMB"],
                            "982": ["HYPER-DRILL", "DRILL-RUN", "DRAGON-RUSH", "COIL"],
                            "968": ["IRON-TAIL", "BODY-PRESS", "EARTHQUAKE", "ROCK-BLAST"],
                            "923": ["DOUBLE-SHOCK", "CLOSE-COMBAT", "ICE-PUNCH", "QUICK-ATTACK"],
                            "914": ["AQUA-STEP", "BRICK-BREAK", "AERIAL-ACE", "ICE-SPINNER"],
                            "908": ["FLOWER-TRICK", "THUNDER-PUNCH", "SHADOW-CLAW", "PLAY-ROUGH"],
                            "911": ["TORCH-SONG", "EARTH-POWER", "SHADOW-BALL", "SNARL"]}},
    "Penny": {"name": "Penny", "class": "PKMN_TRAINER", "sprite": "penny.png", "team": [197, 134, 135, 136, 470, 700],
              "levels": [62, 62, 62, 62, 62, 63],
              "movesets": {"197": ["DARK-PULSE", *_QBP, "PSYCHIC"], "134": ["HYDRO-PUMP", *_QBP, "AURORA-BEAM"],
                           "135": ["THUNDER", *_QBP, "PIN-MISSILE"], "136": ["FLARE-BLITZ", *_QBP, "FIRE-SPIN"],
                           "470": ["LEAF-BLADE", *_QBP, "X-SCISSOR"], "700": ["MOONBLAST", *_QBP, "SHADOW-BALL"]}},
    "Arven": {"name": "Arven", "class": "PKMN_TRAINER", "sprite": "arven.png", "team": [943, 91, 952, 949, 934, 820],
              "levels": [63, 62, 62, 62, 62, 62],
              "movesets": {"943": ["CRUNCH", "PLAY-ROUGH", "PSYCHIC-FANGS", "FIRE-FANG"],
                           "91": ["ROCK-BLAST", "ICICLE-SPEAR", "LIQUIDATION", "LIGHT-SCREEN"],
                           "952": ["FIRE-BLAST", "ENERGY-BALL", "ZEN-HEADBUTT", "CRUNCH"],
                           "949": ["POWER-WHIP", "EARTH-POWER", "SPORE", "SLUDGE-BOMB"],
                           "934": ["STONE-EDGE", "EARTHQUAKE", "BODY-PRESS", "STEALTH-ROCK"],
                           "820": ["BULLET-SEED", "PSYCHIC-FANGS", "BODY-SLAM", "EARTHQUAKE"]}}}
_LAB_DOOR = (("Great Tusk", 984, ["GIGA-IMPACT", "EARTHQUAKE", "KNOCK-OFF", "CLOSE-COMBAT"]),
             ("Brute Bonnet", 986, ["SPORE", "SUCKER-PUNCH", "GIGA-DRAIN", "THRASH"]),
             ("Flutter Mane", 987, ["PSYSHOCK", "POWER-GEM", "MYSTICAL-FIRE", "SHADOW-BALL"]))
_LAB_DOOR_V = (("Iron Treads", 990, ["HEAVY-SLAM", "EARTHQUAKE", "KNOCK-OFF", "WILD-CHARGE"]),
               ("Iron Hands", 992, ["CLOSE-COMBAT", "WILD-CHARGE", "CHARGE", "SEISMIC-TOSS"]),
               ("Iron Jugulis", 993, ["KNOCK-OFF", "AIR-SLASH", "HYPER-VOICE", "CRUNCH"]))
for _k, _who, _mv in (("glimmora", "Nemona", ["SLUDGE-WAVE", "ACID-ARMOR", "POWER-GEM", "ROCK-SLIDE"]),
                      ("screamtail", "Penny", ["PSYCHIC-FANGS", "HYPER-VOICE", "PLAY-ROUGH", "REST"]),
                      ("ironbundle", "Penny", ["ICE-BEAM", "FLIP-TURN", "FREEZE-DRY", "HELPING-HAND"]),
                      ("greattusk", "Arven", ["GIGA-IMPACT", "EARTHQUAKE", "KNOCK-OFF", "STOMPING-TANTRUM"]),
                      ("irontreads", "Arven", ["HEAVY-SLAM", "EARTHQUAKE", "KNOCK-OFF", "STOMPING-TANTRUM"])):
    _b = EVENTS["paldea_zero_" + _k]["battle"]
    _b.update(movesets={str(_b["team"][0]): _mv}, titan=0, titan_partner=None,   # (Great Tusk / Iron Treads here is no Titan)
              battle_options={"double": True, "partner": AREA_ZERO_FRIENDS[_who]})
for _sfx, _rows in (("", _LAB_DOOR), ("_v", _LAB_DOOR_V)):
    for _n, ((_nm, _pid, _mv), _who) in enumerate(zip(_rows, ("Nemona", "Penny", "Arven")), 1):
        _won = [["Nemona: One down! They just keep coming!", "Penny: My turn, I guess. ...Stay close, okay?"],
                ["Penny: Did... did we do it?", "Arven: There's one more! Mabosstiff, with me!"],
                ["The Paradox Pokemon fell back - but more are coming!",
                 "Nemona: Go on, get inside! We'll hold them off out here!", "Arven: Go! The Professor's waiting!"]][_n - 1]
        EVENTS["paldea_zero_lab_door" + ("" if _n == 1 else "_%d" % _n) + _sfx] = {
            "flag": ("pd_zero_door_1", "pd_zero_door_2", "pd_zero_lab_open")[_n - 1], "heal": True, "battle": {
                "name": _nm, "class": "POKEMON", "sprite": "mon:%d" % _pid, "team": [_pid], "levels": [64], "movesets": {str(_pid): _mv},
                "rewards": {"balls": (1, 2, 2)[_n - 1]}, "is_boss_battle": True, "no_catch": True, "titan": 0, "titan_partner": None,
                "battle_options": {"double": True, "partner": AREA_ZERO_FRIENDS[_who]},
                "dialogue": {"player_won": _won, "player_lost": ["Penny: There's too many! Heal up - we'll go again together."]}}}
EVENTS.update({   # (D1, paldea-2 12-09: The Teal Mask's arrival - the school trip to Kitakami. Carmine's and Kieran's teams
    # from Bulbapedia's Mossui Town page: before / after The Way Home (beat_paldea_champion), as Scarlet's two copies.)
    "kitakami_carmine_1": {"flag": "pd_kt_carmine1", "heal": True, "battle": {
        "name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [261, 37, 1012], "levels": [12, 12, 13],
        "is_boss_battle": True, "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Carmine: Hmph! Lucky shot. ...You're not bad, I guess. For an outsider."],
                     "player_lost": ["Carmine: Ha! Is that all Paldea's got? Go rest up, then."]}}},
    "kitakami_carmine_1_strong": {"flag": "pd_kt_carmine1", "heal": True, "battle": {
        "name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [261, 37, 1012], "levels": [60, 60, 60],
        "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Carmine: Hmph! Lucky shot. ...You're not bad, I guess. For an outsider."],
                     "player_lost": ["Carmine: Ha! Is that all Paldea's got? Go rest up, then."]}}},
    "kitakami_kieran_1": {"flag": "pd_kt_kieran1", "heal": True, "battle": {
        "name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [161, 193], "levels": [12, 12],
        "is_boss_battle": True, "rewards": {"balls": 3},
        "dialogue": {"player_won": ["Kieran: I lost... You're really strong. I want to get stronger too."],
                     "player_lost": ["Kieran: I... won? I actually won!"]}}},
    "kitakami_kieran_1_strong": {"flag": "pd_kt_kieran1", "heal": True, "battle": {
        "name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [161, 193], "levels": [59, 60],
        "is_boss_battle": True, "rewards": {"balls": 5},
        "dialogue": {"player_won": ["Kieran: I lost... You're really strong. I want to get stronger too."],
                     "player_lost": ["Kieran: I... won? I actually won!"]}}},
    # (D1-C: Kieran at the Dreaded Den - Bulbapedia's Dreaded Den, first visit; Carmine's second battle is the shack's, for
    #  the festival masks - Mossui Town's page - not the Community Center morning's as D1-A had it)
    "kitakami_kieran_2": {"flag": "pd_kt_kieran2", "heal": True, "battle": {
        "name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [60, 193, 162], "levels": [15, 16, 16],
        "is_boss_battle": True, "rewards": {"balls": 4},
        "dialogue": {"player_won": ["Kieran: ...Still not enough. You're so strong. How do you do it?"],
                     "player_lost": ["Kieran: I won...! I'm getting stronger!"]}}},
    "kitakami_kieran_2_strong": {"flag": "pd_kt_kieran2", "heal": True, "battle": {
        "name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [162, 193, 61], "levels": [62, 62, 66],
        "is_boss_battle": True, "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Kieran: ...Still not enough. You're so strong. How do you do it?"],
                     "player_lost": ["Kieran: I won...! I'm getting stronger!"]}}},
    "kitakami_carmine_3": {"flag": "pd_kt_carmine3", "heal": True, "lines": ["Carmine: There's only two masks in here... Fine - whoever wins this battle gets first pick!"], "battle": {
        "name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [877, 541, 262, 1012], "levels": [16, 16, 18, 19],
        "is_boss_battle": True, "rewards": {"balls": 4},
        "dialogue": {"player_won": ["Carmine: Ugh! Fine, take your pick. ...You'd look good in the ogre one. Now - to the festival!"],
                     "player_lost": ["Carmine: Ha! The good mask is mine. Go rest up, then come get the other one."]}}},
    "kitakami_carmine_3_strong": {"flag": "pd_kt_carmine3", "heal": True, "lines": ["Carmine: There's only two masks in here... Fine - whoever wins this battle gets first pick!"], "battle": {
        "name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [877, 541, 262, 1013], "levels": [62, 63, 63, 64],
        "is_boss_battle": True, "rewards": {"balls": 6},
        "dialogue": {"player_won": ["Carmine: Ugh! Fine, take your pick. ...You'd look good in the ogre one. Now - to the festival!"],
                     "player_lost": ["Carmine: Ha! The good mask is mine. Go rest up, then come get the other one."]}}},
})
EVENTS.update({   # (D1-D, paldea-2 12-09: The Teal Mask to its end. Teams from Bulbapedia's Paradise Barrens, Crystal Pool, Loyalty
    # Plaza, Wistful Fields and Dreaded Den pages - before / after The Way Home; Fezandipiti at Okidogi's and Munkidori's levels
    # (Fellhorn Gorge's page has no table for it); the Loyal Three as Titans, with the aura IGN gives each)
    "kitakami_kieran_3": {"flag": "pd_kt_kieran3", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [193, 61, 162, 1011], "levels": [22, 22, 23, 25], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...I lost again. Fine. Keep your secrets."], "player_lost": ["Kieran: See? I can win too."]}}},
    "kitakami_kieran_3_strong": {"flag": "pd_kt_kieran3", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [193, 162, 62, 1011], "levels": [64, 64, 66, 67], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...I lost again. Fine. Keep your secrets."], "player_lost": ["Kieran: See? I can win too."]}}},
    "kitakami_milotic": {'flag': 'pd_kt_milotic', 'heal': True, 'battle': {'name': 'Milotic', 'class': 'POKEMON', 'sprite': 'mon:350', 'team': [350], 'levels': [30], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Milotic sank back into the Crystal Pool.', 'Carmine: Whew! ...Look - a Crystal Cluster, right there in the shallows!'], 'player_lost': ["Carmine: That Milotic's no joke. Heal up and let's try again."]}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [33, 33, 34, 34, 35]}}}},
    "kitakami_milotic_strong": {'flag': 'pd_kt_milotic', 'heal': True, 'battle': {'name': 'Milotic', 'class': 'POKEMON', 'sprite': 'mon:350', 'team': [350], 'levels': [73], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Milotic sank back into the Crystal Pool.', 'Carmine: Whew! ...Look - a Crystal Cluster, right there in the shallows!'], 'player_lost': ["Carmine: That Milotic's no joke. Heal up and let's try again."]}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [70, 71, 72, 72, 74]}}}},
    "kitakami_kieran_4": {"flag": "pd_kt_kieran4", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [193, 207, 845, 1011, 61], "levels": [26, 25, 25, 26, 28], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...Why? Why is it always you?", "(Kieran slams his fist into the monument's stone fencepost. A faint purple mist seeps out of it...)"], "player_lost": ["Kieran: The mask stays with me."]}}},
    "kitakami_kieran_4_strong": {"flag": "pd_kt_kieran4", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [469, 207, 845, 1011, 62], "levels": [68, 66, 65, 69, 71], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...Why? Why is it always you?", "(Kieran slams his fist into the monument's stone fencepost. A faint purple mist seeps out of it...)"], "player_lost": ["Kieran: The mask stays with me."]}}},
    "kitakami_munkidori_1": {"flag": "pd_kt_munki1", "heal": True, "battle": {"name": "Munkidori", "class": "POKEMON", "sprite": "mon:1015", "team": [1015], "levels": [30], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Munkidori fell back. Carmine and Kieran run up - and the Loyal Three scatter!", "(Ogerpon peeks out of the den... and follows you, nervously, all the way down to Mossui Town.)"], "player_lost": ["Munkidori's still standing. Heal up and get back to the den!"]}}},
    "kitakami_munkidori_1_strong": {"flag": "pd_kt_munki1", "heal": True, "battle": {"name": "Munkidori", "class": "POKEMON", "sprite": "mon:1015", "team": [1015], "levels": [70], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Munkidori fell back. Carmine and Kieran run up - and the Loyal Three scatter!", "(Ogerpon peeks out of the den... and follows you, nervously, all the way down to Mossui Town.)"], "player_lost": ["Munkidori's still standing. Heal up and get back to the den!"]}}},
    "kitakami_okidogi": {'flag': 'pd_kt_okidogi', 'heal': True, 'battle': {'name': 'Okidogi', 'class': 'POKEMON', 'sprite': 'mon:1014', 'team': [1014], 'levels': [35], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Okidogi shrank back down and fled! It dropped the Cornerstone Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Okidogi is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'DEF': 2}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [33, 33, 34, 34, 35]}}}},
    "kitakami_okidogi_strong": {'flag': 'pd_kt_okidogi', 'heal': True, 'battle': {'name': 'Okidogi', 'class': 'POKEMON', 'sprite': 'mon:1014', 'team': [1014], 'levels': [85], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Okidogi shrank back down and fled! It dropped the Cornerstone Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Okidogi is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'DEF': 2}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [70, 71, 72, 72, 74]}}}},
    "kitakami_munkidori_2": {'flag': 'pd_kt_munki2', 'heal': True, 'battle': {'name': 'Munkidori', 'class': 'POKEMON', 'sprite': 'mon:1015', 'team': [1015], 'levels': [35], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Munkidori shrank back down and fled! It dropped the Wellspring Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Munkidori is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'SPD': 2}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [33, 33, 34, 34, 35]}}}},
    "kitakami_munkidori_2_strong": {'flag': 'pd_kt_munki2', 'heal': True, 'battle': {'name': 'Munkidori', 'class': 'POKEMON', 'sprite': 'mon:1015', 'team': [1015], 'levels': [85], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Munkidori shrank back down and fled! It dropped the Wellspring Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Munkidori is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'SPD': 2}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [70, 71, 72, 72, 74]}}}},
    "kitakami_fezandipiti": {'flag': 'pd_kt_fezan', 'heal': True, 'battle': {'name': 'Fezandipiti', 'class': 'POKEMON', 'sprite': 'mon:1016', 'team': [1016], 'levels': [35], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Fezandipiti shrank back down and fled! It dropped the Hearthflame Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Fezandipiti is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'SPE': 1}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [33, 33, 34, 34, 35]}}}},
    "kitakami_fezandipiti_strong": {'flag': 'pd_kt_fezan', 'heal': True, 'battle': {'name': 'Fezandipiti', 'class': 'POKEMON', 'sprite': 'mon:1016', 'team': [1016], 'levels': [85], 'rewards': {'balls': 3}, 'is_boss_battle': True, 'no_catch': True, 'dialogue': {'player_won': ['Fezandipiti shrank back down and fled! It dropped the Hearthflame Mask. Carmine picks it up, to keep it safe at the house for now.'], 'player_lost': ['The huge Fezandipiti is too strong... Heal up and try again.']}, 'titan': 2, 'totem': {'aura': {'SPE': 1}}, 'battle_options': {'double': True, 'partner': {'name': 'Carmine', 'class': 'PKMN_TRAINER', 'sprite': 'carmine.png', 'team': [262, 877, 542, 38, 1013], 'levels': [70, 71, 72, 72, 74]}}}},
    "kitakami_kieran_5": {"flag": "pd_kt_kieran5", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [275, 469, 1011, 476, 62, 472], "levels": [33, 37, 36, 33, 38, 37], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...I get it. Ogerpon chose you. ...Go on, then."], "player_lost": ["Kieran: Ogerpon's coming with me."]}}},
    "kitakami_kieran_5_strong": {"flag": "pd_kt_kieran5", "heal": True, "battle": {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "kieran.png", "team": [275, 469, 1011, 476, 62, 472], "levels": [71, 72, 72, 71, 72, 76], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kieran: ...I get it. Ogerpon chose you. ...Go on, then."], "player_lost": ["Kieran: Ogerpon's coming with me."]}}},
    "kitakami_ogerpon_hearthflame": {"world": "ogerpon_fight", "level": 20, "lines": ["(Ogerpon steps out in the Hearthflame Mask. It wants to see how strong you are - with every mask it has!)"]},   # (one continuous fight, all four masks: src/world/ogerpon_fight.py, Jordan 12-09)
    "kitakami_ogerpon_hearthflame_strong": {"world": "ogerpon_fight", "level": 70, "lines": ["(Ogerpon steps out in the Hearthflame Mask. It wants to see how strong you are - with every mask it has!)"]},   # (one continuous fight, all four masks: src/world/ogerpon_fight.py, Jordan 12-09)
    "kitakami_ogerpon_wellspring": {"flag": "pd_kt_og_wellspring", "heal": True, "battle": {"name": "Ogerpon", "class": "POKEMON", "sprite": "mon:1017", "team": [1017], "levels": [20], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Ogerpon staggers - then pulls on another mask, remembering your journey together. It isn't done yet!"], "player_lost": ["Ogerpon's too strong for now. Heal up and come back to the den."]}, "tera": ["WATER"]}},
    "kitakami_ogerpon_wellspring_strong": {"flag": "pd_kt_og_wellspring", "heal": True, "battle": {"name": "Ogerpon", "class": "POKEMON", "sprite": "mon:1017", "team": [1017], "levels": [70], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Ogerpon staggers - then pulls on another mask, remembering your journey together. It isn't done yet!"], "player_lost": ["Ogerpon's too strong for now. Heal up and come back to the den."]}, "tera": ["WATER"]}},
    "kitakami_ogerpon_cornerstone": {"flag": "pd_kt_og_cornerstone", "heal": True, "battle": {"name": "Ogerpon", "class": "POKEMON", "sprite": "mon:1017", "team": [1017], "levels": [20], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Ogerpon staggers - then pulls on another mask, remembering your journey together. It isn't done yet!"], "player_lost": ["Ogerpon's too strong for now. Heal up and come back to the den."]}, "tera": ["ROCK"]}},
    "kitakami_ogerpon_cornerstone_strong": {"flag": "pd_kt_og_cornerstone", "heal": True, "battle": {"name": "Ogerpon", "class": "POKEMON", "sprite": "mon:1017", "team": [1017], "levels": [70], "rewards": {"balls": 3}, "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["Ogerpon staggers - then pulls on another mask, remembering your journey together. It isn't done yet!"], "player_lost": ["Ogerpon's too strong for now. Heal up and come back to the den."]}, "tera": ["ROCK"]}},
    "kitakami_carmine_4": {"flag": "pd_kt_carmine4", "heal": True, "battle": {"name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [262, 877, 542, 38, 1013], "levels": [33, 33, 34, 34, 35], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Carmine: Ha... you two really are something. Look after Ogerpon, OK?", "Carmine: Come on - back to Mossui. Everyone's waiting."], "player_lost": ["Carmine: Kitakami's toughest wins again!"]}}},
    "kitakami_carmine_4_strong": {"flag": "pd_kt_carmine4", "heal": True, "battle": {"name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [262, 877, 542, 38, 1013], "levels": [70, 71, 72, 72, 74], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Carmine: Ha... you two really are something. Look after Ogerpon, OK?", "Carmine: Come on - back to Mossui. Everyone's waiting."], "player_lost": ["Carmine: Kitakami's toughest wins again!"]}}}
})
EVENTS.update({   # (D2, paldea-2 12-09: after The Teal Mask - Bulbapedia's Kitakami pages: the Ogre Clan (Kanemitsu, Raikiri,
    # Hasebe, Masamune, Kunitsuna, Munechika, Kotetsu, then Muramasa at Kitakami Hall), Perrin (Mossui Town) and the Timeless
    # Woods' Ariados, O'Nare of the Glitterati (Apple Hills). One team each: they only come after the story)
    "kitakami_ogre_kanemitsu": {"flag": "pd_kt_ogre_kanemitsu", "heal": True, "battle": {"name": "Kanemitsu", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [38, 275, 609, 549], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kanemitsu: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Kanemitsu: The Ogre Clan rules Kitakami!"]}}, "lines": ["Kanemitsu: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_raikiri": {"flag": "pd_kt_ogre_raikiri", "heal": True, "battle": {"name": "Raikiri", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [26, 476, 405, 738], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Raikiri: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Raikiri: The Ogre Clan rules Kitakami!"]}}, "lines": ["Raikiri: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_hasebe": {"flag": "pd_kt_ogre_hasebe", "heal": True, "battle": {"name": "Hasebe", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [186, 272, 834, 902], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Hasebe: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Hasebe: The Ogre Clan rules Kitakami!"]}}, "lines": ["Hasebe: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_masamune": {"flag": "pd_kt_ogre_masamune", "heal": True, "battle": {"name": "Masamune", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [861, 282, 743, 36], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Masamune: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Masamune: The Ogre Clan rules Kitakami!"]}}, "lines": ["Masamune: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_kunitsuna": {"flag": "pd_kt_ogre_kunitsuna", "heal": True, "battle": {"name": "Kunitsuna", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [703, 76, 478, 473], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kunitsuna: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Kunitsuna: The Ogre Clan rules Kitakami!"]}}, "lines": ["Kunitsuna: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_munechika": {"flag": "pd_kt_ogre_munechika", "heal": True, "battle": {"name": "Munechika", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [424, 925, 820, 143], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Munechika: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Munechika: The Ogre Clan rules Kitakami!"]}}, "lines": ["Munechika: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_kotetsu": {"flag": "pd_kt_ogre_kotetsu", "heal": True, "battle": {"name": "Kotetsu", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [214, 475, 534, 784], "levels": [75, 75, 76, 77], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Kotetsu: Grr... The real ogre's stronger than us, isn't it."], "player_lost": ["Kotetsu: The Ogre Clan rules Kitakami!"]}}, "lines": ["Kotetsu: Ogerpon's no ogre. WE are the ogres of Kitakami - the Kitakami Ogre Clan!"]},
    "kitakami_ogre_muramasa": {"flag": "pd_kt_ogre_muramasa", "heal": True, "battle": {"name": "Muramasa", "class": "OGRE CLAN", "sprite": "sd_ogreclan.png", "team": [94, 342, 709, 356, 983], "levels": [75, 75, 76, 77, 80], "is_boss_battle": True, "rewards": {"balls": 8}, "dialogue": {"player_won": ["Muramasa: ...So that's it. The clan disbands. Kitakami has had its ogre all along."], "player_lost": ["Muramasa: The Ogre Clan endures!"]}}, "lines": ["Muramasa: You beat all seven of my clan. I am Muramasa - the Ogre Clan's boss. Face me!"]},
    "kitakami_perrin": {"flag": "pd_kt_perrin", "heal": True, "battle": {"name": "Perrin", "class": "PHOTOGRAPHER", "sprite": "perrin.png", "team": [164, 470], "levels": [68, 70], "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": ["Perrin: You're strong. Strong enough to face the Bloodmoon Beast with me.", "Perrin: It lives in the Timeless Woods, deep in Kitakami Wilds. Meet me there!"], "player_lost": ["Perrin: Not yet, then. Come back stronger."]}}, "lines": ["Perrin: I'm Perrin - a photographer, all the way from Sinnoh. I'm hunting the Bloodmoon Beast...", "Perrin: But I need a partner who can handle it. Show me what you've got!"]},
    "kitakami_ariados": {"flag": "pd_kt_ariados", "heal": True, "lines": ["(An Ariados drops out of the fog, right in front of you!)"], "battle": {"name": "Ariados", "class": "POKEMON", "sprite": "mon:168", "team": [168], "levels": [65], "is_boss_battle": True, "no_catch": True, "rewards": {"balls": 3}, "dialogue": {"player_won": ["Ariados scuttled back into the fog."], "player_lost": ["The Ariados has you tangled... Heal up and try again."]}}},
    "glitterati_1": {"flag": "pd_gl_1", "heal": True, "lines": ["O'Nare: Oh, a student! Billy and I are on holiday. Shall we have a little battle, darling?"], "battle": {"name": "O'Nare", "class": "GLITTERATI", "sprite": "sd_beauty-gen9.png", "team": [53], "levels": [65], "is_boss_battle": True, "rewards": {"balls": 8}, "dialogue": {"player_won": ["O'Nare: Oh my! Billy will never believe it. ...We'll be seeing you, darling!"], "player_lost": ["O'Nare: Ho ho! Money buys a great many things - including training!"]}}},
    "glitterati_4": {"flag": "pd_gl_4", "heal": True, "lines": ["O'Nare: You again! This time my Persian is ready for you!"], "battle": {"name": "O'Nare", "class": "GLITTERATI", "sprite": "sd_beauty-gen9.png", "team": [53], "levels": [65], "is_boss_battle": True, "rewards": {"balls": 8}, "dialogue": {"player_won": ["O'Nare: Beaten twice! Billy, we must find a better hobby."], "player_lost": ["O'Nare: Ho ho! Money buys a great many things - including training!"]}}},
    "glitterati_7": {"flag": "pd_gl_7", "heal": True, "lines": ["O'Nare: The edge of the Great Crater - what a view for our last battle, darling!"], "battle": {"name": "O'Nare", "class": "GLITTERATI", "sprite": "sd_beauty-gen9.png", "team": [930, 53], "levels": [65, 69], "is_boss_battle": True, "rewards": {"balls": 8}, "dialogue": {"player_won": ["O'Nare: Marvellous! A battle worth every penny."], "player_lost": ["O'Nare: Ho ho! Money buys a great many things - including training!"]}}}
})
EVENTS.update({   # (The Decolore Islands, D1 12-20: Honey Island - the "Holo Caster News" crew's prank on Route 24, their Kalos
    #  Pokemon, and the Beedrill swarm it stirs up; dev/builders/town_maps/decolore.py)
    "dc_ferry_crew": {"flag": "dc_ferry_crew", "battle": {   # (D2: aboard the fake ferry, off Castelia)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [677, 667], "levels": [53, 54],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"677": ["PSYBEAM", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"], "667": ["FLAMETHROWER", "HEADBUTT", "NOBLE-ROAR", "WORK-UP"]},
        "dialogue": {"player_won": ["Assistant: Cut! Cut! To the speedboat! We'll find a better story on the islands!"],
                     "player_lost": ["Assistant: What a twist! The viewers will cry their eyes out. Want to try that again?"]}}},
    "dc_sc_crew": {"flag": "dc_sc_crew", "battle": {   # (D3: Scalchop Coast, their remote-controlled scalchops found out)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [689, 678, 680], "levels": [57, 58, 58],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"689": ["RAZOR-SHELL", "CROSS-CHOP", "NIGHT-SLASH", "ANCIENT-POWER"], "678": ["PSYSHOCK", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"],
                     "680": ["IRON-HEAD", "SHADOW-SNEAK", "SACRED-SWORD", "SWORDS-DANCE"]},
        "dialogue": {"player_won": ["Assistant: Cut! Leave the toys! Bring the meter! And not a word to the festival!",
                                    "(They run for their speedboat. One toy scalchop buzzes round in a circle and falls in the grass.)"],
                     "player_lost": ["Assistant: And the toys win it! What a show! Again?"]}}},
    "dc_sp_crew": {"flag": "dc_sp_crew", "battle": {   # (D3: the misty Islet)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [711, 678, 668], "levels": [59, 59, 60],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"711": ["SEED-BOMB", "PHANTOM-FORCE", "SHADOW-SNEAK", "LEECH-SEED"], "678": ["PSYSHOCK", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"],
                     "668": ["FLAMETHROWER", "HYPER-VOICE", "CRUNCH", "NOBLE-ROAR"]},
        "dialogue": {"player_won": ["Assistant: Enough! The fog's ruined my hair, and the film. Send the boss the readings and let's go!",
                                    "(They hurry off down the path. Between the trees below, a light goes on in a window.)"],
                     "player_lost": ["Assistant: Now THAT I can use! Want to try it once more, with feeling?"]}}},
    "dc_sp_zoroark": {"flag": "dc_sp_zoroark", "battle": {   # (D3: the old Pokemon Center; it only guards its Zorua)
        "name": "Zoroark", "class": "POKEMON", "sprite": "mon:571", "team": [571], "levels": [64],
        "movesets": {"571": ["NIGHT-DAZE", "FOUL-PLAY", "NIGHT-SLASH", "AGILITY"]}, "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["(The fog fades. Zoroark stands in front of the Zorua, tired out, and still won't move.)",
                                    "Nurse Joy: Oh, you poor thing! You only wanted people to stay away. This is the little one's home!",
                                    "Nurse Joy: And you kept the lights on, and the nurse at the desk, as if the Center had never closed...",
                                    "Nurse Joy: Then let's open it again! You can both live here, and nobody will cut down your wood. What do you say?",
                                    "(Zoroark looks at her for a long time. Then it nods.)",
                                    "Nurse Joy: Wonderful! But first, this place needs a good tidy. Would you help me?"],
                     "player_lost": ["(The room spins. You're standing outside in the fog... No, you're still at the door!)"]}}},
    "dc_to_crew": {"flag": "dc_to_crew", "battle": {   # (D4: Torom Peak, their "lighting rig" unplugged)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [694, 678, 680, 695], "levels": [60, 61, 61, 62],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"694": ["PARABOLIC-CHARGE", "RAZOR-WIND", "QUICK-ATTACK", "THUNDER-WAVE"], "678": ["PSYSHOCK", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"],
                     "680": ["IRON-HEAD", "SHADOW-SNEAK", "SACRED-SWORD", "SWORDS-DANCE"], "695": ["THUNDERBOLT", "PARABOLIC-CHARGE", "HYPER-VOICE", "VOLT-SWITCH"]},
        "dialogue": {"player_won": ["(You open the glass case. The little Rotom shoots out, spins round your head, and dives into the camera!)",
                                    "Assistant: Give that back! It's filming ME! Turn it off! We're leaving, by the back of the hill!",
                                    "(From every rock on the peak, Rotom come fizzing out. They race down to the town, and all its lights come on.)"],
                     "player_lost": ["Assistant: And the lights go down on our hero! Lovely. From the top?"]}}},
    "dc_pi_gang": {"flag": "dc_pi_gang", "battle": {   # (D4: the Pirates' Cove; four Pokemon left behind by their Trainers. Theirs is a promise, not a catch)
        "name": "The Pirates of Decolore", "class": "POKEMON", "sprite": "mon:159", "team": [580, 224, 184, 159], "levels": [62, 62, 63, 64],
        "movesets": {"580": ["AIR-SLASH", "BUBBLE-BEAM", "TAILWIND", "FEATHER-DANCE"], "224": ["OCTAZOOKA", "ICE-BEAM", "FLAMETHROWER", "BULLET-SEED"],
                     "184": ["AQUA-TAIL", "PLAY-ROUGH", "DOUBLE-EDGE", "AQUA-RING"], "159": ["WATERFALL", "ICE-FANG", "CRUNCH", "SLASH"]},
        "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True, "battle_options": {"double": True},
        "dialogue": {"player_won": ["(Croconaw sits down with a bump. Then it holds out a claw. You shake it.)",
                                    "(You tell them about the fisherman, the snack seller and the farmer. Four heads hang low. No more stealing. It's a promise.)"],
                     "player_lost": ["(Ducklett hands you a dish brush. It's very serious about it.)"]}}},
    "dc_wa_ursa": {"flag": "dc_wa_ursa", "battle": {   # (D5a: Wayfarer Island's wood; Caterpie grows up in the middle of it)
        "name": "Ursaring", "class": "POKEMON", "sprite": "mon:217", "team": [217], "levels": [65], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "movesets": {"217": ["SLASH", "PLAY-ROUGH", "THRASH", "HAMMER-ARM"]},
        "dialogue": {"player_won": ["(Ursaring swings one last paw - and it won't move. It's wrapped in string! Caterpie has crept out from behind your shoe.)",
                                    "(Caterpie is glowing... It evolved into Metapod!)",
                                    "(You hold out an Oran Berry. Ursaring sniffs it, sits down with a bump, and forgets all about being angry.)"],
                     "player_lost": ["(Ursaring yawns, turns round three times, and goes back to sleep.)"]}}},
    "dc_wa_crew": {"flag": "dc_wa_crew", "battle": {   # (D5a: the lookout; a net for the whole Butterfree flock)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [666, 668, 671, 678], "levels": [62, 62, 63, 64],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"666": ["BUG-BUZZ", "PSYBEAM", "AIR-SLASH", "SLEEP-POWDER"], "668": ["FLAMETHROWER", "HYPER-VOICE", "CRUNCH", "WORK-UP"],
                     "671": ["MOONBLAST", "PETAL-DANCE", "WISH", "MAGICAL-LEAF"], "678": ["PSYCHIC", "FAKE-OUT", "SHADOW-BALL", "LIGHT-SCREEN"]},
        "dialogue": {"player_won": ["Assistant: The net! Never mind the battle, take the net and RUN!",
                                    "(Metapod is glowing. Its shell splits, and two white wings unfold... It evolved into Butterfree!)",
                                    "(One Psybeam, and the net falls to pieces. Two hundred tiny cameras roll away down the hill, with the crew running after them.)"],
                     "player_lost": ["Assistant: And that's a wrap! Now, where did we put those little cameras?"]}}},
    "dc_wa_done": {"flag": "dc_wa_done", "gift_item": {"SILVER_POWDER": 1, "RARE_CANDY": 3, "BIG_NUGGET": 1}, "heal": True, "lines": [   # (D5a: the goodbye)
        "(The sky is quiet again. On the grass, where Butterfree was, something is shining: a little heap of silver dust.)",
        "(And one Oran Berry, only a bit nibbled. That's its way of saying thank you.)"]},
    "dc_ca_malva": {"flag": "dc_ca_malva", "battle": {   # (D5b: Capacia's Shrine of the Mountain; the star reporter wants Jirachi's wish. Still all smiles)
        "name": "Malva", "class": "STAR REPORTER", "sprite": "malva.png", "team": [324, 229, 663, 668], "levels": [63, 63, 64, 65],
        "rewards": {"balls": 6}, "is_boss_battle": True,
        "movesets": {"324": ["LAVA-PLUME", "EARTH-POWER", "BODY-SLAM", "PROTECT"], "229": ["FLAMETHROWER", "DARK-PULSE", "SLUDGE-BOMB", "WILL-O-WISP"],
                     "663": ["BRAVE-BIRD", "ACROBATICS", "STEEL-WING", "ROOST"], "668": ["FLAMETHROWER", "HYPER-VOICE", "NOBLE-ROAR", "CRUNCH"]},
        "dialogue": {"player_won": ["Malva: Well, well. You burn quite brightly, for somebody so small.",
                                    "Malva: Cut! We'll do the weather instead. Pack up the... dressing room.",
                                    "Malva: I never forget a face, darling. Do look out for mine.",
                                    "(She walks off down the hill without hurrying at all. The camera operator hurries for both of them.)"],
                     "player_lost": ["Malva: And that's how a professional does it. Do come back when you've rehearsed!"]}}},
    "dc_ca_wish": {"flag": "dc_ca_wish", "cry": 385, "heal": True, "lines": [   # (D5b: the lake comes back; the heights' map turns green)
        "Gemma: Jirachi, please... I wish the lake had water in it again. That's all. Just the lake.",
        "(Jirachi closes its eyes. The third eye, the one on its tummy, opens. For a moment you can see the stars, in the middle of the day.)",
        "(Then something taps you on the nose. Something wet.)",
        "Gemma: It's raining. It's RAINING! {player_name}, it's raining!",
        "(Below you the brown hills turn green, all the way to the sea, and the lake fills up with sky.)",
        "Gemma: Jirachi's got six days left before it goes back to sleep. I think it wants to play!"]},
    "dc_ca_crew": {"flag": "dc_ca_part", "battle": {   # (D5b: Capacia Port; the "lucky coin" is a piece of the Beheeyem's ship)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [687, 678, 700, 695], "levels": [63, 63, 64, 64],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"687": ["PSYCHO-CUT", "NIGHT-SLASH", "FOUL-PLAY", "LIGHT-SCREEN"], "678": ["PSYCHIC", "FAKE-OUT", "SHADOW-BALL", "LIGHT-SCREEN"],
                     "700": ["MOONBLAST", "SWIFT", "SHADOW-BALL", "LIGHT-SCREEN"], "695": ["THUNDERBOLT", "PARABOLIC-CHARGE", "HYPER-VOICE", "VOLT-SWITCH"]},
        "dialogue": {"player_won": ["Assistant: Take it, then! It isn't lucky at all! I've lost every single battle since we got to these islands!",
                                    "(She throws you a small gold ring, with a hole in the middle. It hums in your hand.)"],
                     "player_lost": ["Assistant: See? LUCKY coin! Told you so."]}}},
    "dc_ca_done": {"flag": "dc_ca_done", "gift_item": {"AMULET_COIN": 1, "COMET_SHARD": 1, "RARE_CANDY": 3}, "heal": True, "lines": [   # (D5b: everybody wakes up)
        "(All over town people stop, and blink, and look at their own hands.)",
        "(Where the ship was, there's a neat round circle in the grass. In the middle lies a coin. A real one, this time.)"]},
    "dc_de_nido": {"flag": "dc_de_nido", "battle": {   # (D6: the deserted island's wood; the captain's old crew still keep strangers out)
        "name": "Nidoking", "class": "POKEMON", "sprite": "mon:34", "team": [34], "levels": [65], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "movesets": {"34": ["EARTH-POWER", "MEGAHORN", "POISON-JAB", "THRASH"]},
        "dialogue": {"player_won": ["(Nidoking sits down with a thump. Then one of the Eevee runs out, and pushes its nose against that big purple foot.)",
                                    "(\"At the oars,\" you tell it. Nidoking looks up. It hasn't heard those words for a hundred years.)",
                                    "(It steps aside. The three Eevee look at you, and at the path, and decide to come along.)"],
                     "player_lost": ["(Nidoking carries you back to the tunnel, quite gently, and puts you down.)"]}}},
    "dc_de_nine": {"flag": "dc_de_nine", "battle": {   # (D6: the top of the mountain; the captain's little Vulpix, grown up)
        "name": "Ninetales", "class": "POKEMON", "sprite": "mon:38", "team": [38], "levels": [67], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "movesets": {"38": ["FLAMETHROWER", "EXTRASENSORY", "CONFUSE-RAY", "ENERGY-BALL"]},
        "dialogue": {"player_won": ["(The fire goes out. Ninetales is breathing hard, and still she stands in front of the little stone.)",
                                    "(\"You kept the captain's feet warm,\" you say.)", "(All nine tails go still.)"],
                     "player_lost": ["(When the smoke clears, you're sitting at the foot of the slope, with a warm hat.)"]}}},
    "dc_de_star": {"flag": "dc_de_star", "cry": 38, "shake": 1400, "heal": True, "lines": [   # (D6: the star fills with water, and the hidden stairs open; the island's map changes)
        "(Ninetales puts one paw on the stone. The very small stone, made for a very small Vulpix.)",
        "(Deep in the mountain something goes clunk. Water comes bubbling up, and runs along the star, from point to point to point.)",
        "(The ground shakes! The fifth stone slides to one side, and behind it the rock opens. There are stairs, going down.)",
        "(Far below in the bay there's a long, slow groan. The old ship slides off the sand, and floats. After a hundred years, it floats!)"]},
    "dc_de_crew": {"flag": "dc_de_crew", "battle": {   # (D6: the captain's treasure; they followed you all the way)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [687, 668, 701, 693], "levels": [64, 64, 65, 65],
        "rewards": {"balls": 6}, "is_boss_battle": True,
        "movesets": {"687": ["PSYCHO-CUT", "NIGHT-SLASH", "FOUL-PLAY", "LIGHT-SCREEN"], "668": ["FLAMETHROWER", "HYPER-VOICE", "CRUNCH", "NOBLE-ROAR"],
                     "701": ["FLYING-PRESS", "ACROBATICS", "X-SCISSOR", "SWORDS-DANCE"], "693": ["WATER-PULSE", "DRAGON-PULSE", "AURA-SPHERE", "DARK-PULSE"]},
        "dialogue": {"player_won": ["Assistant: Again! AGAIN! I'm going to ask for a desk job!",
                                    "Malva: Never mind, dear. It's only an old box. Let our young friend open it. I should like to see your face.",
                                    "(She sits down on a rock and crosses her legs, as if she'd bought a ticket.)"],
                     "player_lost": ["Malva: Lovely. Once more, for the close-up?"]}}},
    "dc_de_trio": {"flag": "decolore_eevee_trio", "cry": 133, "lines": [   # (D6: Vaporeon, Jolteon and Flareon; the old menu's flag)
        "(\"So that each of you can become whoever you like.\" Ninetales pushes the box towards them with her nose.)",
        "(The first Eevee puts its paw on the blue stone. The second jumps on the yellow one. The third thinks about it for a long time, and then lies down on the red one.)",
        "(Three lights fill the cave... Vaporeon! Jolteon! Flareon!)",
        "(There's a new crew on Captain's Island. The flowers never faded after all.)"]},
    "dc_cv_open": {"flag": "dc_cv_open", "shake": 700, "lines": [   # (D6: the truck shoved out of the cave mouth; the island's map changes)
        "(CRRRUNCH! The truck pops out like a cork, rolls across the path, and stops in a bush. All its lights come on. So does the radio.)",
        "Assistant: Into the cave! Guard the gear! Oh, WHY did I sign a contract?",
        "(The two Dragonite look at each other. One holds out a claw. The other one shakes it.)",
        "Clair: Well! That's settled. The cave's open. But that hum hurts my teeth. Would you go in and switch it off?"]},
    "dc_cv_crew": {"flag": "dc_cv_crew", "battle": {   # (D6: Cave Island's great cave, by the biggest of their loudspeakers)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [715, 695, 707, 681], "levels": [65, 65, 65, 66],
        "rewards": {"balls": 6}, "is_boss_battle": True,
        "movesets": {"715": ["BOOMBURST", "AIR-SLASH", "DRAGON-PULSE", "TAILWIND"], "695": ["THUNDERBOLT", "PARABOLIC-CHARGE", "HYPER-VOICE", "VOLT-SWITCH"],
                     "707": ["PLAY-ROUGH", "FLASH-CANNON", "THUNDER-WAVE", "SPIKES"], "681": ["KINGS-SHIELD", "SHADOW-SNEAK", "IRON-HEAD", "SACRED-SWORD"]},
        "dialogue": {"player_won": ["Assistant: Take it! Take the whole cave! I'll tell the boss there's nothing here but mud and bad manners!",
                                    "(They run past you, out into the daylight. The biggest loudspeaker is still humming, all by itself.)"],
                     "player_lost": ["Assistant: What? I can't hear you losing! Ha!"]}}},
    "dc_cv_clair": {"flag": "decolore_clair", "battle": {   # (D6: Clair's own battle, from the old menu; on the ledge over the sea)
        "name": "Clair", "class": "TRAINER", "sprite": "clair.png", "team": [149, 621, 230], "levels": [66, 65, 67], "is_boss_battle": True, "rewards": {"balls": 6},
        "movesets": {"149": ["DRAGON-CLAW", "HURRICANE", "THUNDER-PUNCH", "ROOST"], "621": ["DRAGON-CLAW", "CRUNCH", "ROCK-SLIDE", "SUCKER-PUNCH"],
                     "230": ["HYDRO-PUMP", "DRAGON-PULSE", "ICE-BEAM", "RAIN-DANCE"]},
        "dialogue": {"player_won": ["Clair: You have the spirit of a dragon tamer! Patient, and brave, and just a little bit foolish. That's how it should be."],
                     "player_lost": ["Clair: You fight well. But dragons don't give up after one try, and neither should you."]}}},
    "dc_co_ghosts": {"flag": "dc_co_ghosts", "battle": {   # (D7: Conley's Hall; three old friends who think you knocked him over)
        "name": "Conley's ghosts", "class": "POKEMON", "sprite": "mon:94", "team": [354, 477, 94], "levels": [65, 65, 66], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "movesets": {"354": ["SHADOW-CLAW", "SUCKER-PUNCH", "WILL-O-WISP", "KNOCK-OFF"], "477": ["SHADOW-PUNCH", "ICE-PUNCH", "THUNDER-PUNCH", "PAIN-SPLIT"],
                     "94": ["SHADOW-BALL", "SLUDGE-BOMB", "DAZZLING-GLEAM", "HYPNOSIS"]},
        "dialogue": {"player_won": ["(The three ghosts fall back. They don't run away. They go and stand round the statue, very close together.)",
                                    "(They weren't guarding the castle at all. They were guarding HIM.)", "Voice: Oh, well done. You stopped to look."],
                     "player_lost": ["(Everything goes dark. You wake up on the doorstep, with a cold nose. Somebody has put your hat on straight.)"]}}},
    "decolore_malva_finale": {"flag": "decolore_malva_finale", "battle": {   # (D7: under the comet; the last of Malva in these islands, and no word of who she works for)
        "name": "Malva", "class": "STAR REPORTER", "sprite": "malva.png", "team": [324, 663, 609, 229, 668], "levels": [65, 65, 66, 66, 67], "is_boss_battle": True, "rewards": {"balls": 10, "RARE_CANDY": 2},
        "movesets": {"324": ["LAVA-PLUME", "EARTHQUAKE", "STONE-EDGE", "WILL-O-WISP"], "663": ["BRAVE-BIRD", "FLARE-BLITZ", "STEEL-WING", "TAILWIND"],
                     "609": ["SHADOW-BALL", "ENERGY-BALL", "FLAMETHROWER", "CONFUSE-RAY"], "229": ["DARK-PULSE", "FLAMETHROWER", "SLUDGE-BOMB", "NASTY-PLOT"],
                     "668": ["HYPER-VOICE", "FLAMETHROWER", "DARK-PULSE", "NOBLE-ROAR"]},
        "dialogue": {"player_won": ["(BANG! Every jar in the row goes off like a firework. The dish gives a long sad whistle, and stops. High above, the comet shakes its tail, and flies on.)",
                                    "Malva: ...Ten years. Well. I look dreadful in blue light anyway.",
                                    "Assistant: What do we tell the boss, boss?", "Malva: The truth, for once. That it can't be put in a jar.",
                                    "Malva: There's somebody in Kalos who wants to make a more beautiful world, darling. A world with a good deal more room in it. I used to think that was only a pretty way of talking.",
                                    "Malva: Keep that little stone. Keep your eyes open. And if you ever do come to Kalos... switch on the news. I'll be the one who's smiling."],
                     "player_lost": ["Malva: And cut. That was almost beautiful. Again?"]}}},
    "dc_co_done": {"flag": "dc_co_done", "heal": True, "gift_item": {"COMET_SHARD": 2, "STAR_PIECE": 2, "RARE_CANDY": 3}, "lines": [   # (D7: the Comet Dance, and the morning after; the island's map changes)
        "(You dance until your feet hurt. Then you dance some more.)", "(Very slowly the light goes over the edge of the sea. One by one the Pokemon go home, still humming.)",
        "Alexa: I didn't film it. I had the camera in my hand, and I forgot! I was DANCING, {player_name}!",
        "(Two little pieces of the comet's tail lie on the old stones. They're still warm.)", "(When the sun comes up, the dish is gone, and the jars, and the crew.)"]},
    "dc_ob_foongus": {"flag": "dc_ob_foongus", "battle": {   # (D7: the river on the observatory's island)
        "name": "Foongus gang", "class": "POKEMON", "sprite": "mon:591", "team": [590, 590, 591], "levels": [64, 64, 66], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "movesets": {"590": ["CLEAR-SMOG", "GIGA-DRAIN", "STUN-SPORE", "BODY-SLAM"], "591": ["SLUDGE-BOMB", "GIGA-DRAIN", "FOUL-PLAY", "SPORE"]},
        "dialogue": {"player_won": ["(The Foongus roll away into the long grass. You can still see four round red tops. They think that you can't.)", "Tony: You were GREAT! ...Why's Gogoat looking at that tree?"],
                     "player_lost": ["(You sneeze. You yawn. You wake up by the path, with grass in your hair.)"]}}},
    "decolore_alexa": {"flag": "decolore_alexa", "battle": {   # (D7: at the observatory's door; Alexa, at last on the other side of the camera)
        "name": "Alexa", "class": "REPORTER", "sprite": "dc_alexa.png", "team": [695, 715, 673], "levels": [65, 66, 67], "is_boss_battle": True, "rewards": {"balls": 8},
        "movesets": {"695": ["THUNDERBOLT", "HYPER-VOICE", "GRASS-KNOT", "VOLT-SWITCH"], "715": ["AIR-SLASH", "DRAGON-PULSE", "BOOMBURST", "ROOST"],
                     "673": ["HORN-LEECH", "EARTHQUAKE", "ZEN-HEADBUTT", "BULK-UP"]},
        "dialogue": {"player_won": ["Alexa: Cut! Print it! That was WONDERFUL! ...I lost, didn't I?"],
                     "player_lost": ["Alexa: Did I win? I WON? Say that again, into the microphone!"]}}},
    "dc_ex_crew": {"flag": "dc_ex_crew", "battle": {   # (D7: the Exploud's den; the last of the crew, only trying to pack. Quietly)
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [676, 685, 689, 687], "levels": [65, 65, 66, 66],
        "rewards": {"balls": 6}, "is_boss_battle": True,
        "movesets": {"676": ["RETURN", "SUCKER-PUNCH", "THUNDER-WAVE", "U-TURN"], "685": ["PLAY-ROUGH", "ENERGY-BALL", "COTTON-GUARD", "FLAMETHROWER"],
                     "689": ["STONE-EDGE", "RAZOR-SHELL", "CROSS-CHOP", "SHELL-SMASH"], "687": ["PSYCHO-CUT", "NIGHT-SLASH", "FOUL-PLAY", "REFLECT"]},
        "dialogue": {"player_won": ["Assistant: (whispering) No! No, no, no! Not on my LAST DAY!", "Camera operator: (whispering) You're getting louder, boss.", "Assistant: (not whispering) I AM NOT GETTING LOUDER!"],
                     "player_lost": ["Assistant: (whispering) Hooray. Hooray. A very quiet hooray."]}}},
    "dc_ex_done": {"flag": "dc_ex_done", "heal": True, "gift_item": {"MAGNET": 1, "SITRUS_BERRY": 5, "RARE_CANDY": 3}, "lines": [   # (D7: the cove; Iris and Emolga make it up)
        "(From inside the hill comes one last sound. It's not a roar. It's a very large yawn.)", "Cilan: Somebody's going back to bed. Quite right, too. Soup, everybody?",
        "Iris: This is for you, {player_name}. Emolga chose it. It's a bit sticky."]},
    "decolore_morana": {"flag": "decolore_morana", "battle": {   # (D7: under Paladin's lighthouse; she wants the Striaton Gym)
        "name": "Morana", "class": "ACE_TRAINER", "sprite": "b2_ace_trainer_f.png", "team": [362, 473, 460], "levels": [65, 66, 66], "is_boss_battle": True, "rewards": {"balls": 8},
        "movesets": {"362": ["ICE-BEAM", "CRUNCH", "EARTHQUAKE", "PROTECT"], "473": ["ICICLE-CRASH", "EARTHQUAKE", "STONE-EDGE", "ICE-SHARD"],
                     "460": ["BLIZZARD", "WOOD-HAMMER", "FOCUS-BLAST", "LEECH-SEED"]},
        "dialogue": {"player_won": ["Morana: ...Hm. I didn't expect that. You're warm all the way through, aren't you? It's very annoying.", "Morana: Tell your friend to come up. If he's half as good as you, this will be interesting."],
                     "player_lost": ["Morana: Too warm. Come back when you've cooled down."]}}},
    "dc_pa_light": {"flag": "dc_pa_light", "shake": 700, "heal": True, "lines": [   # (D7: the light in the snow; Cilan keeps his Gym)
        "(A beam of green light comes down the hill like a sunrise. The snow stops in the air. Then it's rain. Then it's gone.)", "(Abomasnow is lying on its back in a puddle, looking surprised.)",
        "Morana: The LIGHTHOUSE? You used a lamp? That's... That was rather clever.", "Morana: Get up, Abomasnow. Please get up. ...Abomasnow?",
        "(Pansage comes hopping down the hill. It looks at Abomasnow. Then it pulls a big handful of leaves off its own head, and holds them out.)",
        "Cilan: Pansage's leaves are the best medicine there is. A little bitter, with a warm finish.", "(Abomasnow eats one. It sits up. It picks up Pansage in its huge white arms, and won't put it down.)",
        "Morana: You won. And then you... Nobody does that, in Sinnoh. At least, I never have. Keep your Gym. Keep your soup. I think that I'd quite like some."]},
    "dc_pa_r1": {"flag": "dc_pa_r1", "battle": {   # (D7: the Paladin Tournament, round one; the four teams are the old menu's)
        "name": "Lenora", "class": "GYM_LEADER", "sprite": "lenora.png", "team": [505, 573, 508], "levels": [65, 65, 66], "is_boss_battle": True, "rewards": {"balls": 5},
        "movesets": {"505": ["HYPNOSIS", "CONFUSE-RAY", "SUPER-FANG", "CRUNCH"], "573": ["FOCUS-BLAST", "SWIFT", "THUNDERBOLT", "GRASS-KNOT"], "508": ["RETURN", "CRUNCH", "PLAY-ROUGH", "WILD-CHARGE"]},
        "dialogue": {"player_won": ["Lenora: Ha! That's going straight into the museum. Well done, honey!", "Host: LENORA IS OUT! Round two... BURGH!"],
                     "player_lost": ["Lenora: Back to the books! I'll be here when you've done your homework."]}}},
    "dc_pa_r2": {"flag": "dc_pa_r2", "battle": {
        "name": "Burgh", "class": "GYM_LEADER", "sprite": "burgh.png", "team": [589, 617, 542], "levels": [65, 66, 66], "is_boss_battle": True, "rewards": {"balls": 5},
        "movesets": {"589": ["SWORDS-DANCE", "POISON-JAB", "MEGAHORN", "IRON-HEAD"], "617": ["GUARD-SPLIT", "FOCUS-BLAST", "BUG-BUZZ", "SPIKES"], "542": ["SWORDS-DANCE", "AERIAL-ACE", "LEAF-BLADE", "X-SCISSOR"]},
        "dialogue": {"player_won": ["Burgh: Oh! The COLOURS! I'm not even sad! Somebody pass me a brush!", "Host: Round three! Put on your sunglasses! It's ELESA!"],
                     "player_lost": ["Burgh: That was very expressive. A bit blue, though. Try again in yellow."]}}},
    "dc_pa_r3": {"flag": "dc_pa_r3", "battle": {
        "name": "Elesa", "class": "GYM_LEADER", "sprite": "elesa.png", "team": [587, 523, 604], "levels": [66, 66, 67], "is_boss_battle": True, "rewards": {"balls": 5},
        "movesets": {"587": ["VOLT-SWITCH", "THUNDER-WAVE", "ACROBATICS", "ATTRACT"], "523": ["WILD-CHARGE", "FLAME-CHARGE", "THRASH", "ME-FIRST"], "604": ["COIL", "ZAP-CANNON", "FLAMETHROWER", "DRAGON-CLAW"]},
        "dialogue": {"player_won": ["Elesa: My heart's racing! You were brilliant. I mean that quite literally: I can still see spots.", "Host: One left! The FINAL! Please be quiet for... He's waving at me. Hello, ALDER!"],
                     "player_lost": ["Elesa: You shone. But I shone longer. Come back and dazzle me."]}}},
    "paladin_tournament_won": {"flag": "paladin_tournament_won", "battle": {
        "name": "Alder", "class": "TOURNAMENT_CHAMPION", "sprite": "alder.png", "team": [617, 626, 621, 584, 589, 637], "levels": [66, 66, 67, 67, 67, 68], "is_boss_battle": True, "rewards": {"balls": 25, "RARE_CANDY": 5},
        "movesets": {"617": ["BUG-BUZZ", "FOCUS-BLAST", "ME-FIRST", "ENERGY-BALL"], "626": ["HEAD-CHARGE", "MEGAHORN", "STONE-EDGE", "EARTHQUAKE"], "621": ["NIGHT-SLASH", "OUTRAGE", "SUPERPOWER", "PAYBACK"],
                     "584": ["BLIZZARD", "LIGHT-SCREEN", "FLASH-CANNON", "ACID-ARMOR"], "589": ["X-SCISSOR", "GIGA-IMPACT", "IRON-HEAD", "AERIAL-ACE"], "637": ["OVERHEAT", "BUG-BUZZ", "QUIVER-DANCE", "HYPER-BEAM"]},
        "dialogue": {"player_won": ["Alder: Ha ha! What a battle! You're the Paladin Tournament champion!", "Alder: Do you know what I looked for, when I was Champion? Somebody who still LAUGHS. You laughed three times. I counted.",
                                    "(They put the silver cup in your arms. It's heavy. All round you people are shouting your name.)"],
                     "player_lost": ["Alder: Good fight! The tournament runs every day. Come back!"]}}},
    "dc_pa_done": {"flag": "dc_pa_done", "heal": True, "gift_item": {"PP_MAX": 2, "GOLD_BOTTLE_CAP": 1, "RARE_CANDY": 5}, "lines": [   # (D7: the farewell at the pier: Decolore's story is done)
        "(Hands to shake, addresses to write down, and one Emolga, who has to be got out of your bag.)", "Porter: From here the Decolore Queen can take you to any island you like. And the blimp on her deck still flies to Vermilion City, in Kanto.",
        "(Behind you the islands are turning gold. Tomorrow they'll be another colour.)"]},
    "dc_honey_crew": {"flag": "dc_honey_crew", "battle": {
        "name": "Holo Caster News Crew", "class": "TV CREW", "sprite": "dc_interviewers.png", "team": [677, 667, 679], "levels": [55, 55, 56],
        "rewards": {"balls": 5}, "is_boss_battle": True,
        "movesets": {"677": ["PSYBEAM", "FAKE-OUT", "DISARMING-VOICE", "LIGHT-SCREEN"], "667": ["FLAMETHROWER", "HEADBUTT", "NOBLE-ROAR", "CRUNCH"],
                     "679": ["IRON-HEAD", "SHADOW-SNEAK", "SACRED-SWORD", "SWORDS-DANCE"]},
        "dialogue": {"player_won": ["Assistant: Cut! CUT! We are NOT using that part!"],
                     "player_lost": ["Assistant: Wonderful! Our viewers will love it. Want to do another take?"]}}},
    "dc_honey_swarm": {"flag": "dc_honey_swarm", "battle": {
        "name": "Beedrill Swarm", "class": "POKEMON", "sprite": "mon:15", "team": [15, 15, 15], "levels": [55, 55, 57],
        "movesets": {"15": ["POISON-JAB", "TWINEEDLE", "PURSUIT", "FURY-ATTACK"]}, "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
        "dialogue": {"player_won": ["(The Beedrill calm down and drift back into the trees.)",
                                    "(It's quiet again... Something in the grass gives a weak moo.)"]}}},
})
# ---- F8: the Titans' moves by round (Scarlet's own battle table: round one has the first three, the herb brings the fourth),
# and the Titanic Loyal Three's and the Crystal Pool Milotic's by level.
for _k in ("klawf", "bombirdier", "orthworm", "great_tusk", "iron_treads"):
    _b = EVENTS["paldea_%s_1" % _k]["battle"]
    _b["movesets"] = {_s: _m[:3] for _s, _m in _b["movesets"].items()}
for _k, _mv in {
        "paldea_dondozo_1": ["AQUA-TAIL", "BODY-SLAM", "WATER-PULSE"],
        "paldea_dondozo_2": ["AQUA-TAIL", "BODY-SLAM", "WATER-PULSE", "ORDER-UP"],
        "kitakami_okidogi": ["BITE", "POISON-FANG", "LOW-KICK", "BRUTAL-SWING"],
        "kitakami_okidogi_strong": ["CRUNCH", "CLOSE-COMBAT", "BRUTAL-SWING", "POISON-JAB"],
        "kitakami_munkidori_1": ["CONFUSION", "PSYBEAM", "SPITE", "CLEAR-SMOG"],
        "kitakami_munkidori_1_strong": ["PSYCHIC", "POISON-JAB", "NASTY-PLOT", "SPITE"],
        "kitakami_munkidori_2": ["CONFUSION", "CLEAR-SMOG", "PSYBEAM", "SPITE"],
        "kitakami_munkidori_2_strong": ["PSYCHIC", "SLUDGE-WAVE", "SHADOW-BALL", "NASTY-PLOT"],
        "kitakami_fezandipiti": ["QUICK-ATTACK", "WING-ATTACK", "POISON-JAB", "DAZZLING-GLEAM"],
        "kitakami_fezandipiti_strong": ["CROSS-POISON", "PLAY-ROUGH", "DUAL-WINGBEAT", "DAZZLING-GLEAM"],
        "kitakami_milotic": ["TWISTER", "WATER-PULSE", "DISARMING-VOICE", "RAIN-DANCE"],
        "kitakami_milotic_strong": ["DRAGON-PULSE", "SURF", "ICE-BEAM", "RAIN-DANCE"]}.items():
    EVENTS[_k]["battle"]["movesets"] = {str(EVENTS[_k]["battle"]["team"][0]): _mv}
# (D8 12-21, Jordan: "We need to also make the tournament replayable": the Paladin Tournament played again, as often as you like. The same four
#  guests and teams, six levels up for good - never raised to yours; the host's prize puts the five flags away: town_maps/decolore.py)
for _n, _first, _won, _lost in (
        (1, "dc_pa_r1", ["Lenora: Ha! And THAT goes on the next page.", "Host: Lenora is out! Burgh, put the brush down! You're on!"], "Lenora: I've done my homework, you see. Try me again!"),
        (2, "dc_pa_r2", ["Burgh: Even better than the last one! I'm calling it \"Ouch\".", "Host: Round three! Sunglasses! ELESA!"], "Burgh: Ooh. What a bold use of blue. Once more?"),
        (3, "dc_pa_r3", ["Elesa: Still sparkling. Good.", "Host: Here we go again! The FINAL! ALDER!"], "Elesa: The spotlight's mine today. Come and take it back."),
        (4, "paladin_tournament_won", ["Alder: Ha ha! He's awake! He saw the whole thing!", "Alder: Go and see the host. There's a prize, and I'd like to know what it is."],
         "Alder: Ha ha! Good fight! The tournament runs every day. Come back!")):
    EVENTS["dc_cup_%d" % _n] = {"flag": "dc_cup_%d" % _n, "battle": dict(
        EVENTS[_first]["battle"], levels=[_l + 6 for _l in EVENTS[_first]["battle"]["levels"]], rewards={"balls": 5},
        dialogue={"player_won": _won, "player_lost": [_lost]})}
