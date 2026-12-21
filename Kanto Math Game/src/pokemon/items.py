# [REF-0084: Items]
"""Items that work like the games (Jordan): Poke Mart stock and what each item does.

MEDICINE heals HP (Potion 20, Super Potion 60, Hyper Potion 120, Max Potion all), cures conditions
(Antidote, Paralyze Heal, Awakening, Burn Heal, Ice Heal, Full Heal) or both (Full Restore), or
revives (Revive half HP, Max Revive all). BATTLE items raise stats (X Attack... +2, like Gen 7+),
crits (Dire Hit) or guard against stat drops (Guard Spec.). Repels keep wild Pokemon away: here a
route can be left without battling while one lasts (Repel 2 routes, Super 4, Max 5). An Escape Rope
leads out of a cave or building to the last Pokemon Center.

STANDARD_MART: the Poke Mart counter of the games (Gen 4 on), by badges earned in the region.
SPECIALTY_BALLS: the second counter's balls, by badges. DEPARTMENT: what department stores add."""

MEDICINE = {
    "POTION": {"heal": 20, "price": 200, "text": "Restores 20 HP."},
    "SUPER_POTION": {"heal": 60, "price": 700, "text": "Restores 60 HP."},
    "HYPER_POTION": {"heal": 120, "price": 1500, "text": "Restores 120 HP."},
    "MAX_POTION": {"heal": "full", "price": 2500, "text": "Fully restores HP."},
    "FULL_RESTORE": {"heal": "full", "cure": "all", "price": 3000, "text": "Fully restores HP and cures any condition."},
    "FRESH_WATER": {"heal": 30, "price": 200, "text": "Water with lots of minerals. Restores 30 HP."},
    "SODA_POP": {"heal": 50, "price": 300, "text": "A fizzy soda drink. Restores 50 HP."},
    "LEMONADE": {"heal": 70, "price": 400, "text": "A very sweet drink. Restores 70 HP."},
    "MOOMOO_MILK": {"heal": 100, "price": 600, "text": "Rich milk from Miltank. Restores 100 HP."},
    "BERRY_JUICE": {"heal": 20, "price": 100, "text": "A juice made from Berries. Restores 20 HP."},   # (HGSS: Shuckie holds one)
    "ANTIDOTE": {"cure": ["poison", "toxic"], "price": 200, "text": "Cures poison."},
    "PARALYZE_HEAL": {"cure": ["paralysis"], "price": 200, "text": "Cures paralysis."},
    "AWAKENING": {"cure": ["sleep"], "price": 100, "text": "Wakes up a sleeping Pokemon."},
    "BURN_HEAL": {"cure": ["burn"], "price": 200, "text": "Heals a burn."},
    "ICE_HEAL": {"cure": ["freeze"], "price": 200, "text": "Thaws out a frozen Pokemon."},
    "FULL_HEAL": {"cure": "all", "price": 400, "text": "Cures any status condition."},
    # Lavaridge's Herb Shop (ORAS): cheaper than the Mart's, and very bitter
    "ENERGY_POWDER": {"heal": 50, "price": 500, "text": "A very bitter powder. Restores 50 HP."},
    "ENERGY_ROOT": {"heal": 200, "price": 1200, "text": "A very bitter root. Restores 200 HP."},
    "HEAL_POWDER": {"cure": "all", "price": 300, "text": "A very bitter powder. Cures any status condition."},
    "REVIVAL_HERB": {"revive": 1.0, "price": 2800, "text": "A very bitter herb. Revives a fainted Pokemon with all its HP."},
    # (Hisui, crafted - G4 12-14: PLA's bitter remedies, the Potions' match; the Jubilife Muffin cures like a Full Heal)
    "REMEDY": {"heal": 20, "price": 150, "text": "A bitter powder of Bugwort. Restores 20 HP."},
    "FINE_REMEDY": {"heal": 60, "price": 500, "text": "A bitter remedy made finer with a Pep-Up Plant. Restores 60 HP."},
    "SUPERB_REMEDY": {"heal": 120, "price": 1000, "text": "The finest bitter remedy, made with a Vivichoke. Restores 120 HP."},
    "JUBILIFE_MUFFIN": {"cure": "all", "price": 250, "text": "Jubilife Village's own muffin. Cures any status condition."},
    "LAVA_COOKIE": {"cure": "all", "price": 200, "text": "Mt. Chimney's own treat, baked with volcanic ash. Cures any status condition."},
    "CASTELIACONE": {"cure": "all", "price": 100, "text": "Castelia City's famous soft-serve ice cream. Cures any status condition."},   # (B2W2, 11-20)
    "RAGE_CANDY_BAR": {"cure": "all", "price": 350, "text": "A Mahogany Town sweet you can buy in Alola too. Cures any status condition."},   # (12-02: Malie Garden's; Gen 7)
    "SWEET_HEART": {"heal": 20, "price": 100, "text": "A sweet heart-shaped chocolate. Restores 20 HP."},   # (12-02: B2W2's)
    "OLD_GATEAU": {"cure": "all", "price": 200, "text": "The Old Chateau's hidden specialty. Cures any status condition."},   # (the Royal Unova's Thursday prize, 11-21)
    "LUMIOSE_GALETTE": {"cure": "all", "price": 200, "text": "A popular pastry sold in Lumiose City. Cures any status condition."},   # (ORAS's Trick House, Hoenn 11-24)
    "PEWTER_CRUNCHIES": {"cure": "all", "price": 250, "text": "Pewter City's famous crunchy snack. Cures any status condition."},   # (a Battle Cafe prize: Galar G8, 12-15)
    "SHALOUR_SABLE": {"cure": "all", "price": 200, "text": "Shalour City's famous shortbread. Cures any status condition."},   # (ORAS's Trick House, Hoenn 11-24)
    "BIG_MALASADA": {"cure": "all", "price": 350, "text": "Alola's favourite fried bread, extra large. Cures any status condition."},   # (USUM: Royal Avenue's malasada shop, Alola batch 19)
    "RAGECANDYBAR": {"cure": "all", "price": 300, "text": "Mahogany Town's famous candy. Cures any status condition."},   # (its Saturday prize)
    "REVIVE": {"revive": 0.5, "price": 2000, "text": "Revives a fainted Pokemon with half its HP."},
    "MAX_REVIVE": {"revive": 1.0, "price": 4000, "text": "Revives a fainted Pokemon with all its HP."},
    "MAX_HONEY": {"revive": 1.0, "price": 8000, "text": "Sweet honey that revives a fainted Pokemon and fully restores its HP."},   # (Galar's Max Raid dens; 12-07)
    "RARE_CANDY": {"price": 10000, "text": "Raises a Pokemon's level by one."},
    # Berries that heal (Hoenn's berry patches, Jordan 11-12): used from the Berries pocket, in or out of battle
    # (no price here: the shops' berry price stands)
    "ORAN_BERRY": {"heal": 10, "berry": True, "text": "A Berry. Restores 10 HP."},
    "SITRUS_BERRY": {"heal": 0.25, "berry": True, "text": "A Berry. Restores a quarter of a Pokemon's HP."},
    "CHERI_BERRY": {"cure": ["paralysis"], "berry": True, "text": "A Berry. Cures paralysis."},
    "CHESTO_BERRY": {"cure": ["sleep"], "berry": True, "text": "A Berry. Wakes up a sleeping Pokemon."},
    "PECHA_BERRY": {"cure": ["poison", "toxic"], "berry": True, "text": "A Berry. Cures poison."},
    "RAWST_BERRY": {"cure": ["burn"], "berry": True, "text": "A Berry. Heals a burn."},
    "ASPEAR_BERRY": {"cure": ["freeze"], "berry": True, "text": "A Berry. Thaws out a frozen Pokemon."},
    "LUM_BERRY": {"cure": "all", "berry": True, "text": "A Berry. Cures any status condition."},
    "PERSIM_BERRY": {"cure_vol": "confused", "berry": True, "text": "A Berry. Held, it snaps its holder out of confusion."},
    # (the five Gen IV "confusion" Berries: held, an eighth of HP back at half HP; Violet's Shard trader, HGSS - 12-13)
    "FIGY_BERRY": {"berry": True, "text": "A Berry. Held, it restores a little HP when its holder is at half HP."},
    "WIKI_BERRY": {"berry": True, "text": "A Berry. Held, it restores a little HP when its holder is at half HP."},
    "MAGO_BERRY": {"berry": True, "text": "A Berry. Held, it restores a little HP when its holder is at half HP."},
    "AGUAV_BERRY": {"berry": True, "text": "A Berry. Held, it restores a little HP when its holder is at half HP."},
    "IAPAPA_BERRY": {"berry": True, "text": "A Berry. Held, it restores a little HP when its holder is at half HP."},
    # Route 113's Glass Workshop flutes (blown from volcanic ash; sold there): played again and again ("keep")
    "BLUE_FLUTE": {"cure": ["sleep"], "keep": True, "price": 100, "text": "A blue glass flute. Its tune wakes a sleeping Pokemon."},
}
BATTLE = {
    "X_ATTACK": {"stat": "ATTACK", "price": 1000, "text": "Sharply raises Attack in battle."},
    "X_DEFENSE": {"stat": "DEFENSE", "price": 2000, "text": "Sharply raises Defense in battle."},
    "X_SP_ATK": {"stat": "SPATK", "price": 1000, "text": "Sharply raises Sp. Atk in battle."},
    "X_SP_DEF": {"stat": "SPDEF", "price": 2000, "text": "Sharply raises Sp. Def in battle."},
    "X_SPEED": {"stat": "SPEED", "price": 1000, "text": "Sharply raises Speed in battle."},
    "X_ACCURACY": {"stat": "ACCURACY", "price": 1000, "text": "Sharply raises accuracy in battle."},
    # (Hisui's Aux items, crafted - G4 12-14: two stats up at once, a stage each)
    "AUX_POWER": {"stats": [["ATTACK", 1], ["SPATK", 1]], "price": 1000, "text": "Raises Attack and Sp. Atk in battle."},
    "AUX_GUARD": {"stats": [["DEFENSE", 1], ["SPDEF", 1]], "price": 1000, "text": "Raises Defense and Sp. Def in battle."},
    "AUX_EVASION": {"stats": [["EVASION", 1]], "price": 1000, "text": "Raises evasiveness in battle."},
    "AUX_POWERGUARD": {"stats": [["ATTACK", 1], ["SPATK", 1], ["DEFENSE", 1], ["SPDEF", 1]], "price": 3000,
                       "text": "Raises Attack, Sp. Atk, Defense and Sp. Def in battle."},
    "DIRE_HIT": {"focus": 2, "price": 1000, "text": "Makes critical hits much more likely in battle."},
    "GUARD_SPEC": {"mist": 5, "price": 1500, "text": "Stops your team's stats being lowered for five turns."},
    # Run from a wild Pokemon for sure (FireRed's Poke Doll, ORAS's Poke Toy, Gen 3's Fluffy Tail)
    "POKE_TOY": {"flee": True, "price": 1000, "text": "A toy on a stick. Use it in a battle with a wild Pokemon to get away for sure."},
    "POKE_DOLL": {"flee": True, "price": 1000, "text": "A cute doll. Use it against a wild Pokemon to get away for sure. Saffron's Copycat would love one, too."},   # (FireRed: Celadon Dept. Store 4F)
    "GRUBBY_HANKY": {"price": 0, "text": "A grubby handkerchief left at Nacrene's Cafe Warehouse. Its owner comes in on Thursdays."},   # (B2W2, 11-25)
    "FLUFFY_TAIL": {"flee": True, "price": 1000, "text": "A fluffy tail toy. Use it in a battle with a wild Pokemon to get away for sure."},
    "YELLOW_FLUTE": {"cure_vol": "confused", "keep": True, "price": 300, "text": "A yellow glass flute. In battle, its tune snaps a Pokemon out of confusion."},
    "RED_FLUTE": {"cure_vol": "infatuated", "keep": True, "price": 200, "text": "A red glass flute. In battle, its tune snaps a Pokemon out of infatuation."},
}
FIELD = {
    # (Orre's colognes, Colosseum + XD: a scent a Shadow Pokemon enjoys opens its heart a little - src/world/shadow.py
    #  COLOGNES; sold in Agate, Jordan's canon-gap cards 12-13)
    "JOY_SCENT": {"price": 600, "text": "A cologne. A Shadow Pokemon that smells it opens its heart a little."},
    "EXCITE_SCENT": {"price": 800, "text": "A cologne. A Shadow Pokemon that smells it opens its heart some more."},
    "VIVID_SCENT": {"price": 1000, "text": "A cologne. A Shadow Pokemon that smells it opens its heart a lot."},
    # (Hisui: what Legends: Arceus crafts - sold in Jubilife and the camps (12-02), and crafted since the canon gaps' G4
    #  (12-14, src/world/hisui_craft.py); requests ask for them. No effect of their own here.)
    "MUSHROOM_CAKE": {"price": 300, "text": "A cake of mushrooms. Hisui's Pokemon love its smell."},
    "BEAN_CAKE": {"price": 200, "text": "A cake of beans. Some of Hisui's Pokemon can't resist it."},
    "GRAIN_CAKE": {"price": 250, "text": "A cake of grains, for the Pokemon of the plains."},
    "HONEY_CAKE": {"price": 400, "text": "A sweet honey cake. Pokemon follow its scent."},
    "SALT_CAKE": {"price": 400, "text": "A salty cake. Pokemon of the shore and the snow like it."},
    "SWAP_SNACK": {"price": 300, "text": "Bonn's swap snack, a sweet of truffle, root and mushroom."},
    "CHOICE_DUMPLING": {"price": 400, "text": "A filling dumpling of ferns, mushrooms and grains."},
    "TWICE_SPICED_RADISH": {"price": 600, "text": "A radish pickled twice over in salt and spice. Radisa's prize recipe."},
    "STICKY_GLOB": {"price": 300, "text": "A sticky glob. In Hisui, thrown to slow a Pokemon down."},
    "SMOKE_BOMB": {"price": 300, "text": "A smoke bomb. In Hisui, thrown to slip away unseen."},
    "SCATTER_BANG": {"price": 200, "text": "A scatter bang. In Hisui, thrown to startle a Pokemon."},
    "STEALTH_SPRAY": {"price": 600, "text": "A stealth spray. In Hisui, it keeps Pokemon from noticing you for a while."},
    "REPEL": {"repel": 2, "price": 400, "text": "Keeps wild Pokemon away: leave the next 2 routes without battling."},
    "SUPER_REPEL": {"repel": 4, "price": 700, "text": "Keeps wild Pokemon away for the next 4 routes."},
    "MAX_REPEL": {"repel": 5, "price": 900, "text": "Keeps wild Pokemon away for the next 5 routes."},
    "ESCAPE_ROPE": {"escape": True, "price": 1000, "text": "Leads out of a cave or building, to the last Pokemon Center."},
    # Route dungeons (src/states/overworld/dungeon.py): HONEY on the map draws three wild Pokemon to catch.
    "HONEY": {"attract": True, "price": 300, "text": "Sweet honey. Use it out on a route to draw in three wild Pokemon."},
    "BLACK_FLUTE": {"repel": 1, "keep": True, "price": 400, "text": "A black glass flute. Its tune keeps wild Pokemon away for the next route."},
    "WHITE_FLUTE": {"attract": True, "keep": True, "price": 500, "text": "A white glass flute. Play it out on a route to draw in three wild Pokemon."},
    # (11-18: src/world/vs_seeker.py) not sold: given at Vermilion / Route 207, else after a region's 2nd badge
    "EXPLORER_KIT": {"explorer": True, "keep": True, "price": 0, "text": "Use it outside in Sinnoh to go down into the Underground right below you. Use it again down there to come back up."},
    "POKE_RADAR": {"radar": True, "keep": True, "price": 0, "text": "Use it in tall grass: patches nearby shake, and rare Pokemon may jump out. Keep meeting the same kind to build a chain. It charges as you walk."},
    "VS_SEEKER": {"seeker": True, "keep": True, "price": 0, "text": "Use it out on a route: trainers you've beaten today may want a rematch. It recharges as you walk."},
    "C_GEAR": {"cgear": True, "keep": True, "price": 0, "text": "Black 2's C-Gear: off to the Entralink from routes and towns, your Pass Powers, a Funfest Mission's progress."},   # (12-13: src/world/funfest.py)
    "O_POWERS": {"world_item": "kalos_opowers", "keep": True, "price": 0, "text": "X's O-Powers: use one from the energy gauge - Capture, Exp. Point, Encounter and more, from Mr. Bonding."},   # (12-14: src/world/kalos_opowers.py)
    **{"DYNAMAX_CRYSTAL_" + _c: {"world_item": "galar_dynamax", "price": 0, "text": "A crystal holding the energy of the star \u2605%s%s. Use it at the Watchtower Lair in the Wild Area to draw out a Dynamax Pokemon." % (_c[:3].title(), _c[3:])}   # (Galar G12: src/world/galar_dynamax.py)
       for _c in ("AND458", "AND15", "AND337", "AND603", "AND390", "SGR6879", "SGR6859", "SGR6913", "SGR7348", "SGR7121", "SGR6746", "SGR7194")},
    "WISHING_PIECE": {"world_item": "galar_watts", "price": 3000, "text": "A little pink stone. Throw it into a Pokemon Den and the den glows: its Watts again, and a strong Dynamax Pokemon is drawn out."},   # (Galar G11 12-15: src/world/galar_watts.py)
    "ROTOM_CATALOG": {"world_item": "galar_rotom", "keep": True, "price": 0, "text": "A catalog of appliances Rotom can slip into. Pick one and a Rotom in your team changes form."},   # (Galar G3 12-14: src/world/galar_rotom.py)
    "HOLO_CASTER": {"holo": True, "keep": True, "price": 0, "text": "X's Holo Caster: the Holo Clips you've been sent, kept to watch again."},   # (12-14: kalos_story.holo_caster)
    "MEDAL_BOX": {"medals": True, "keep": True, "price": 0, "text": "A box for the Medals Mr. Medal gives you. Open it to see them."},   # (B2W2's Medal Rally, starter set: src/world/medals.py; 11-20)
}
BALL_PRICES = {"POKE_BALLS": 1000, "GREAT_BALL": 600, "ULTRA_BALL": 800, "PREMIER_BALL": 20, "NET_BALL": 1000,
               "DIVE_BALL": 1000, "NEST_BALL": 1000, "REPEAT_BALL": 1000, "TIMER_BALL": 1000, "QUICK_BALL": 1000,
               "DUSK_BALL": 1000, "HEAL_BALL": 300, "LUXURY_BALL": 3000,
               # (Hisui's own, S11: Jubilife's General Store prices - Bulbapedia; Jet / Gigaton aren't sold there: ours)
               "HISUI_HEAVY_BALL": 120, "FEATHER_BALL": 140, "LEADEN_BALL": 320, "WING_BALL": 340,
               "GIGATON_BALL": 640, "JET_BALL": 680}

# Badges in the region -> what the Poke Mart counter adds (Gen 4 on).
STANDARD_MART = [
    (0, ["POKE_BALLS", "POTION", "ANTIDOTE", "PARALYZE_HEAL", "ESCAPE_ROPE"]),
    (1, ["GREAT_BALL", "SUPER_POTION", "AWAKENING", "BURN_HEAL", "ICE_HEAL", "REPEL"]),
    (3, ["HYPER_POTION", "SUPER_REPEL", "REVIVE"]),
    (5, ["ULTRA_BALL", "FULL_HEAL", "MAX_REPEL"]),
    (7, ["MAX_POTION"]),
    (8, ["FULL_RESTORE"]),
]
SPECIALTY_BALLS = [(2, ["NET_BALL", "NEST_BALL"]), (3, ["QUICK_BALL", "DUSK_BALL", "HEAL_BALL"]),
                   (4, ["DIVE_BALL", "REPEAT_BALL", "TIMER_BALL"]), (5, ["LUXURY_BALL"])]
DEPARTMENT = ["X_ATTACK", "X_DEFENSE", "X_SP_ATK", "X_SP_DEF", "X_SPEED", "X_ACCURACY", "DIRE_HIT", "GUARD_SPEC",
              "FRESH_WATER", "SODA_POP", "LEMONADE"]


# Held items that power up one type's moves (Jordan, 11-06: Cherrygrove's fisherman's Mystic Water)
HELD_BOOSTS = {"SILK_SCARF": "NORMAL", "METAL_COAT": "STEEL", "SPELL_TAG": "GHOST", "SILVER_POWDER": "BUG", "PIXIE_PLATE": "FAIRY",
               "ROCK_INCENSE": "ROCK", "ROSE_INCENSE": "GRASS", "ODD_INCENSE": "PSYCHIC", "MYSTIC_WATER": "WATER", "CHARCOAL": "FIRE", "SEA_INCENSE": "WATER", "WAVE_INCENSE": "WATER", "NEVER_MELT_ICE": "ICE", "BLACK_GLASSES": "DARK",
               "MIRACLE_SEED": "GRASS", "POISON_BARB": "POISON", "TWISTED_SPOON": "PSYCHIC", "HARD_STONE": "ROCK", "MAGNET": "ELECTRIC", "SHARP_BEAK": "FLYING", "BLACK_BELT": "FIGHTING", "SOFT_SAND": "GROUND", "DRAGON_FANG": "DRAGON",
               "FLAME_PLATE": "FIRE", "SPLASH_PLATE": "WATER", "ZAP_PLATE": "ELECTRIC", "MEADOW_PLATE": "GRASS", "ICICLE_PLATE": "ICE", "FIST_PLATE": "FIGHTING", "TOXIC_PLATE": "POISON", "EARTH_PLATE": "GROUND", "SKY_PLATE": "FLYING", "MIND_PLATE": "PSYCHIC", "INSECT_PLATE": "BUG", "STONE_PLATE": "ROCK", "SPOOKY_PLATE": "GHOST", "DRACO_PLATE": "DRAGON", "DREAD_PLATE": "DARK", "IRON_PLATE": "STEEL",
               "FAIRY_FEATHER": "FAIRY"}   # (Scarlet / Violet: Ogre Oustin's Normal prize, 12-09)   # (the Plates: HGSS's S.S. Aqua captain, 11-16)   # (HGSS gifts: Route 32's old man, Frieda, Tuscany; 11-15)  # (Charcoal: Lavaridge's Herb Shop; Sea Incense: Mt. Pyre, 11-12)
FEWER_WILD = {"CLEANSE_TAG", "PURE_INCENSE"}
DEFENCE_HELD = {"EVIOLITE"}  # (held by a Pokemon that can still evolve: its defences up by half. Route 123, 11-12)  # (held by your lead: fewer wild Pokemon on a map. Mt. Pyre's old woman, 11-12)
HELD_BOOST = 1.2
HELD = {"BOOSTER_ENERGY": {"text": "Held by a Paradox Pokemon: turns on its Protosynthesis or Quark Drive once, without sun or Electric Terrain. Used up."},   # (12-14: battle_paradox.py; Paldea places them)
        "RUSTED_SWORD": {"text": "A worn old sword from the forest. Held by Zacian, it takes its Crowned Sword form in battle."},   # (Galar 12-07: CROWNED)
        "RUSTED_SHIELD": {"text": "A worn old shield from the forest. Held by Zamazenta, it takes its Crowned Shield form in battle."},
        "MYSTIC_WATER": {"price": 1000, "text": "Give it to a Pokemon to hold: its Water-type moves hit harder."},
        "CHARCOAL": {"price": 1000, "text": "Give it to a Pokemon to hold: its Fire-type moves hit harder."},
        "BLACK_GLASSES": {"price": 1000, "text": "Give it to a Pokemon to hold: its Dark-type moves hit harder."},   # (FireRed: the Rocket Hideout, 11-14)
        "LEFTOVERS": {"price": 4000, "text": "Held: its holder gets back a little HP at the end of every turn."},   # (FireRed: hidden under Route 12's Snorlax, 11-14)
        "QUICK_CLAW": {"price": 4000, "text": "Held: now and then its holder gets to move first."},   # (FireRed: the Safari Zone, 11-14)
        "LUCK_INCENSE": {"price": 9600, "text": "Held: it brings in more prize money from battles."},
        "SEA_INCENSE": {"price": 1000, "text": "Give it to a Pokemon to hold: its Water-type moves hit harder."},
        "CLEANSE_TAG": {"price": 1000, "text": "Give it to your lead Pokemon to hold: fewer wild Pokemon come near."},
        "EVIOLITE": {"price": 3000, "text": "Give it to a Pokemon that can still evolve: it takes less damage."},
        "MENTAL_HERB": {"price": 1000, "text": "Held: used up to free its holder from love, Taunt, Encore and Disable."},
        "SHELL_BELL": {"price": 4000, "text": "Held: its holder gets back an eighth of the damage it deals."},
        "FOCUS_BAND": {"price": 3000, "text": "Held: now and then its holder hangs on at 1 HP instead of fainting."},
        "NEVER_MELT_ICE": {"price": 1000, "text": "Give it to a Pokemon to hold: its Ice-type moves hit harder."},
        "POWER_HERB": {"price": 100, "text": "Held: a move that needs a turn to charge goes at once. Used up."},   # (Route 34's Kate, HGSS; effect not built yet)
        "MIRACLE_SEED": {"price": 1000, "text": "Give it to a Pokemon to hold: its Grass-type moves hit harder."},
        "HARD_STONE": {"price": 1000, "text": "Give it to a Pokemon to hold: its Rock-type moves hit harder."},
        "POISON_BARB": {"price": 1000, "text": "Give it to a Pokemon to hold: its Poison-type moves hit harder."},
        "TWISTED_SPOON": {"price": 1000, "text": "Give it to a Pokemon to hold: its Psychic-type moves hit harder."},
        "WAVE_INCENSE": {"price": 9600, "text": "Give it to a Pokemon to hold: its Water-type moves hit harder."},   # (HGSS: Route 47)
        "LAGGING_TAIL": {"price": 200, "text": "Held: its holder always moves last."},   # (HGSS: Route 47)
        "IRON_BALL": {"price": 200, "text": "Held: its holder's Speed is halved, and Ground moves can hit it even if it flies."},   # (HGSS: Mt. Mortar)
        "FULL_INCENSE": {"price": 9600, "text": "Held: its holder always moves last."},   # (HGSS: Mt. Mortar)
        "PURE_INCENSE": {"price": 9600, "text": "Give it to your lead Pokemon to hold: fewer wild Pokemon come near."},   # (HGSS: Mt. Silver, N16)
        "EXPERT_BELT": {"price": 4000, "text": "Held: its holder's super-effective moves hit harder."},   # (HGSS: Mt. Silver; effect not built yet)
        "SACHET": {"price": 3000, "text": "A sachet filled with fragrant perfumes. (Traded holding it, a Spritzee evolves.)"},   # (Galar G8: a Battle Cafe prize)
        "WHIPPED_DREAM": {"price": 3000, "text": "A soft and sweet treat made of fluffy, puffy whipped cream. (Traded holding it, a Swirlix evolves.)"},
        "PRISM_SCALE": {"price": 500, "text": "A mysterious scale that shines in many colours. (Traded holding it, a Feebas evolves.)"},   # (X: Lumiose, office 3 4F)
        "DESTINY_KNOT": {"price": 200, "text": "Held: if its holder falls in love, the foe does too. At the Day Care, it passes on more of a parent's strengths."},   # (HGSS: Route 26; effect not built yet)
        "BLACK_BELT": {"price": 1000, "text": "Give it to a Pokemon to hold: its Fighting-type moves hit harder."},   # (HGSS: Wesley, Lake of Rage)
        "CHOICE_SPECS": {"price": 4000, "text": "Held: Sp. Atk goes up by half, but its holder can only use the first move it picks."},   # (HGSS: Lake of Rage; effect not built yet)
        "DRAGON_FANG": {"price": 1000, "text": "Give it to a Pokemon to hold: its Dragon-type moves hit harder."},   # (HGSS: Route 45 / Dragon's Den)
        "FLAME_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Fire-type moves hit harder."},
        "SPLASH_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Water-type moves hit harder."},
        "ZAP_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Electric-type moves hit harder."},
        "MEADOW_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Grass-type moves hit harder."},
        "ICICLE_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Ice-type moves hit harder."},
        "FIST_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Fighting-type moves hit harder."},
        "TOXIC_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Poison-type moves hit harder."},
        "EARTH_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Ground-type moves hit harder."},
        "SKY_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Flying-type moves hit harder."},
        "MIND_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Psychic-type moves hit harder."},
        "INSECT_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Bug-type moves hit harder."},
        "STONE_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Rock-type moves hit harder."},
        "SPOOKY_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Ghost-type moves hit harder."},
        "DRACO_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Dragon-type moves hit harder."},
        "DREAD_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Dark-type moves hit harder."},
        "IRON_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Steel-type moves hit harder."},   # (HGSS: the S.S. Aqua's captain, a Plate a day after all 16 Badges)
        "SOFT_SAND": {"price": 1000, "text": "Give it to a Pokemon to hold: its Ground-type moves hit harder."},   # (HGSS: Santos, Blackthorn)
        "SMOKE_BALL": {"price": 200, "text": "Held: its holder can always get away from a wild Pokemon."},   # (HGSS: Doris the Dodrio; effect not built yet)
        "SHARP_BEAK": {"price": 1000, "text": "Give it to a Pokemon to hold: its Flying-type moves hit harder."},   # (HGSS: Monica, Route 40)
        "MAGNET": {"price": 1000, "text": "Give it to a Pokemon to hold: its Electric-type moves hit harder."},   # (HGSS: Sunny, Route 37)
        "SOOTHE_BELL": {"price": 100, "text": "Held: its holder grows friendly with you faster."},   # (HGSS: the National Park, 11-15)
        "LEFTOVERS": {"price": 4000, "text": "Held: its holder gets back a little HP at the end of every turn."},   # (the S.S. Tidal's hidden one, Emerald)
        # (11-16: the rest of the held items the regions hand out, each with its games' effect: src/states/battle_items.py)
        # (Gen IV Mulch, HGSS's Goldenrod Flower Shop: spread on a Berry Pot before planting - src/world/berries.py)
        "GROWTH_MULCH": {"price": 200, "text": "Spread it before planting: the Berry grows faster, but the soil dries out sooner."},
        "DAMP_MULCH": {"price": 200, "text": "Spread it before planting: the soil stays damp longer, but the Berry grows slower."},
        "STABLE_MULCH": {"price": 200, "text": "Spread it before planting: ripe Berries stay on the plant longer."},
        "GOOEY_MULCH": {"price": 200, "text": "Spread it before planting: the plant grows back more times after its Berries drop."},
        "SILK_SCARF": {"price": 1000, "text": "Give it to a Pokemon to hold: its Normal-type moves hit harder."},
        "SPELL_TAG": {"price": 1000, "text": "Give it to a Pokemon to hold: its Ghost-type moves hit harder."},
        "SILVER_POWDER": {"price": 1000, "text": "Give it to a Pokemon to hold: its Bug-type moves hit harder."},
        "PIXIE_PLATE": {"price": 1000, "text": "A stone tablet. Give it to a Pokemon to hold: its Fairy-type moves hit harder."},
        "FAIRY_FEATHER": {"price": 1000, "text": "A gleaming feather. Give it to a Pokemon to hold: its Fairy-type moves hit harder."},
        "ROCK_INCENSE": {"price": 2000, "text": "Give it to a Pokemon to hold: its Rock-type moves hit harder."},
        "ROSE_INCENSE": {"price": 2000, "text": "Give it to a Pokemon to hold: its Grass-type moves hit harder."},
        "ODD_INCENSE": {"price": 2000, "text": "Give it to a Pokemon to hold: its Psychic-type moves hit harder."},
        "LAX_INCENSE": {"price": 5000, "text": "Held: foes' moves miss its holder a little more often."},
        "BRIGHT_POWDER": {"price": 4000, "text": "Held: foes' moves miss its holder a little more often."},
        "WIDE_LENS": {"price": 4000, "text": "Held: its holder's moves hit a little more often."},
        "SCOPE_LENS": {"price": 4000, "text": "Held: its holder's moves land critical hits more often."},
        "KINGS_ROCK": {"price": 5000, "text": "Held: its holder's attacks may make the foe flinch. (A Poliwhirl or Slowpoke may also evolve with it.)"},
        "RAZOR_FANG": {"price": 5000, "text": "Held: its holder's attacks may make the foe flinch."},
        "METAL_COAT": {"price": 2000, "text": "Held: its holder's Steel-type moves hit harder. (Onix and Scyther may also evolve with it.)"},
        "LIGHT_BALL": {"price": 1000, "text": "Held by Pikachu: its Attack and Sp. Atk are doubled."},
        "THICK_CLUB": {"price": 1000, "text": "Held by Cubone or Marowak: its Attack is doubled."},
        "DEEP_SEA_TOOTH": {"price": 2000, "text": "Held by Clamperl: its Sp. Atk is doubled. (Clamperl may also evolve with it.)"},
        "DEEP_SEA_SCALE": {"price": 2000, "text": "Held by Clamperl: its Sp. Def is doubled. (Clamperl may also evolve with it.)"},
        "METAL_POWDER": {"price": 1000, "text": "Held by Ditto: its Defense is doubled."},
        "QUICK_POWDER": {"price": 1000, "text": "Held by Ditto: its Speed is doubled."},
        "CHOICE_BAND": {"price": 4000, "text": "Held: Attack goes up by half, but its holder can only use the first move it picks."},
        "CHOICE_SCARF": {"price": 4000, "text": "Held: Speed goes up by half, but its holder can only use the first move it picks."},
        "MACHO_BRACE": {"price": 3000, "text": "Held: its holder earns twice the effort points from battles, but its Speed is halved."},
        "LUCKY_EGG": {"price": 200, "text": "Held: its holder earns half again as much XP from battles."},   # (Kanto: Route 15's aide, for fifty kinds caught; 11-17)
        "LUCKY_PUNCH": {"price": 10, "text": "Held by Chansey: a pair of gloves. Its moves land critical hits far more often."},   # (FireRed: Sevault Canyon's Chansey house; 11-17)
        "STICK": {"price": 200, "text": "Held by Farfetch'd: a leek stalk. Its moves land critical hits far more often."},   # (FireRed: Vermilion's traded Farfetch'd holds it; 11-17)
        "METRONOME": {"price": 4000, "text": "Held: using the same move again and again makes it stronger."},
        "BIG_ROOT": {"price": 4000, "text": "Held: moves that drain HP give its holder more back."},
        "SAFETY_GOGGLES": {"price": 4000, "text": "Held: its holder takes no sandstorm damage, and powder moves don't affect it."},
        "ROCKY_HELMET": {"price": 4000, "text": "Held: a foe that touches its holder with a move gets hurt. (Lets your Pokemon Headbutt trees, too.)"},
        "AIR_BALLOON": {"price": 400, "text": "Held: its holder floats, so Ground moves miss it. It pops when its holder is hit."},   # (B2W2: Driftveil's Chateau 25F; 11-24)
        "RING_TARGET": {"price": 200, "text": "Held: moves its holder's types would be immune to hit it anyway."},   # (B2W2's held item: battle_moves.mv_effectiveness, 11-24)
        "PRETTY_WING": {"price": 400, "text": "A pretty feather. It does nothing, but it sells for a little money."},   # (B2W2: the Driftveil Drawbridge's bird shadows)
        "STICKY_BARB": {"price": 200, "text": "Held: it hurts its holder every turn, and sticks to a foe that touches it."},   # (B2W2: Route 20, autumn; 11-20)
        "BLACK_SLUDGE": {"price": 200, "text": "Held: a Poison-type holder gets back a little HP every turn. Any other is hurt by it."},   # (B2W2: the Castelia Sewers; 11-20)
        "POISON_GEM": {"price": 200, "text": "Held: its holder's first Poison-type move hits harder. Then it's used up."},   # (B2W2: the Castelia Sewers, hidden; 11-20)
        "GROUND_GEM": {"price": 200, "text": "Held: its holder's first Ground-type move hits harder. Then it's used up."},   # (B2W2: the Desert Resort, hidden; 11-21)
        # (the rest of Black 2's Gems, 11-23: Unova hides them - Lostlorn Forest's Grass Gem, Chargestone Cave, Mistralton...)
        "NORMAL_GEM": {"price": 200, "text": "Held: its holder's first Normal-type move hits harder. Then it's used up."},
        "FIRE_GEM": {"price": 200, "text": "Held: its holder's first Fire-type move hits harder. Then it's used up."},
        "WATER_GEM": {"price": 200, "text": "Held: its holder's first Water-type move hits harder. Then it's used up."},
        "ELECTRIC_GEM": {"price": 200, "text": "Held: its holder's first Electric-type move hits harder. Then it's used up."},
        "GRASS_GEM": {"price": 200, "text": "Held: its holder's first Grass-type move hits harder. Then it's used up."},
        "ICE_GEM": {"price": 200, "text": "Held: its holder's first Ice-type move hits harder. Then it's used up."},
        "FIGHTING_GEM": {"price": 200, "text": "Held: its holder's first Fighting-type move hits harder. Then it's used up."},
        "FLYING_GEM": {"price": 200, "text": "Held: its holder's first Flying-type move hits harder. Then it's used up."},
        "PSYCHIC_GEM": {"price": 200, "text": "Held: its holder's first Psychic-type move hits harder. Then it's used up."},
        "BUG_GEM": {"price": 200, "text": "Held: its holder's first Bug-type move hits harder. Then it's used up."},
        "ROCK_GEM": {"price": 200, "text": "Held: its holder's first Rock-type move hits harder. Then it's used up."},
        "GHOST_GEM": {"price": 200, "text": "Held: its holder's first Ghost-type move hits harder. Then it's used up."},
        "DRAGON_GEM": {"price": 200, "text": "Held: its holder's first Dragon-type move hits harder. Then it's used up."},
        "DARK_GEM": {"price": 200, "text": "Held: its holder's first Dark-type move hits harder. Then it's used up."},
        "STEEL_GEM": {"price": 200, "text": "Held: its holder's first Steel-type move hits harder. Then it's used up."},
        "GRIP_CLAW": {"price": 4000, "text": "Held: its holder's binding moves, like Wrap, last 7 turns."},   # (B2W2 Route 4)
        "LIGHT_CLAY": {"price": 4000, "text": "Held: its holder's Reflect and Light Screen last 8 turns."},   # (W2 Route 4)
        "WHITE_HERB": {"price": 4000, "text": "Held: if its holder's stats are lowered, it puts them back. Used up."},
        "FLOAT_STONE": {"price": 1000, "text": "Held: its holder weighs half as much."},
        "HEAT_ROCK": {"price": 4000, "text": "Held: sunshine its holder calls lasts eight turns. Use it in battle to call sunshine."},
        "DAMP_ROCK": {"price": 4000, "text": "Held: rain its holder calls lasts eight turns. Use it in battle to call rain."},
        "SMOOTH_ROCK": {"price": 4000, "text": "Held: a sandstorm its holder calls lasts eight turns. Use it in battle to call one."},
        "ICY_ROCK": {"price": 4000, "text": "Held: snow its holder calls lasts eight turns. Use it in battle to call snow."},
        "RED_SCARF": {"price": 100, "text": "Held in a Contest: its holder's Cool condition counts for more."},
        "BLUE_SCARF": {"price": 100, "text": "Held in a Contest: its holder's Beauty condition counts for more."},
        "PINK_SCARF": {"price": 100, "text": "Held in a Contest: its holder's Cute condition counts for more."},
        "GREEN_SCARF": {"price": 100, "text": "Held in a Contest: its holder's Clever condition counts for more."},
        "YELLOW_SCARF": {"price": 100, "text": "Held in a Contest: its holder's Tough condition counts for more."},
        # (11-17: for Fling, Trick and Psycho Shift, as in the games. Where to get them: Reversal Mountain (B2W2),
        # Ula'ula Meadow / Resolution Cave (USUM), Wyndon Stadium (SwSh), Levincia's shop (SV, 15,000))
        "FLAME_ORB": {"price": 15000, "text": "Held: it burns its holder at the end of a turn. Flung, it burns the foe."},
        "TOXIC_ORB": {"price": 15000, "text": "Held: it badly poisons its holder at the end of a turn. Flung, it poisons the foe."},
        # (11-22: the Battle Point prizes, Emerald / HGSS / B2W2)
        "FOCUS_SASH": {"price": 4000, "text": "Held: from full HP, its holder hangs on at 1 HP instead of fainting. Used up."},
        "MUSCLE_BAND": {"price": 4000, "text": "Held: its holder's physical moves hit a little harder."},
        "WISE_GLASSES": {"price": 4000, "text": "Held: its holder's special moves hit a little harder."},
        "ZOOM_LENS": {"price": 4000, "text": "Held: its holder's moves hit more often."},
        "LIFE_ORB": {"price": 4000, "text": "Held: its holder's moves hit harder, but each hit costs it a little HP."},
        "POWER_WEIGHT": {"price": 3000, "text": "Held: more HP effort points from battles, but its holder is slower."},
        "POWER_BRACER": {"price": 3000, "text": "Held: more Attack effort points from battles, but its holder is slower."},
        "POWER_BELT": {"price": 3000, "text": "Held: more Defense effort points from battles, but its holder is slower."},
        "POWER_LENS": {"price": 3000, "text": "Held: more Sp. Atk effort points from battles, but its holder is slower."},
        "POWER_BAND": {"price": 3000, "text": "Held: more Sp. Def effort points from battles, but its holder is slower."},
        "POWER_ANKLET": {"price": 3000, "text": "Held: more Speed effort points from battles, but its holder is slower."},
        # (12-07: Paldea's Delibird Presents - the battle items it sells, at its prices; effects in src/states/battle_items.py)
        "ADRENALINE_ORB": {"price": 5000, "text": "Held: if Intimidate frightens its holder, its Speed goes up once. Used up."},
        "RED_CARD": {"price": 30000, "text": "Held: a foe that hits the holder is sent back, swapped for another. Used up."},
        "EJECT_BUTTON": {"price": 30000, "text": "Held: hit by a move, its holder swaps out for a party member. Used up."},
        "RAZOR_CLAW": {"price": 15000, "text": "Held: its holder lands critical hits more often."},
        "ABILITY_SHIELD": {"price": 20000, "text": "Held: no move can change or block its holder's Ability."},
        "ASSAULT_VEST": {"price": 50000, "text": "Held: its holder's Sp. Def is up by half, but it can only use attacking moves."},
        "BINDING_BAND": {"price": 20000, "text": "Held: moves like Bind and Wrap that its holder uses hurt more each turn."},
        "BLUNDER_POLICY": {"price": 30000, "text": "Held: if its holder's move misses, its Speed shoots up. Used up."},
        "CLEAR_AMULET": {"price": 30000, "text": "Held: foes' moves and Abilities can't lower its holder's stats."},
        "COVERT_CLOAK": {"price": 20000, "text": "Held: its holder is safe from the added effects of foes' moves."},
        "EJECT_PACK": {"price": 30000, "text": "Held: when its holder's stats are lowered, it swaps out for a party member. Used up."},
        "HEAVY_DUTY_BOOTS": {"price": 20000, "text": "Held: its holder steps over Spikes, Stealth Rock and other traps."},
        "LOADED_DICE": {"price": 20000, "text": "Held: its holder's moves that strike 2-5 times strike 4 or 5 times."},
        "PROTECTIVE_PADS": {"price": 15000, "text": "Held: its holder's moves don't touch the foe, so nothing touchy hurts it."},
        "PUNCHING_GLOVE": {"price": 15000, "text": "Held: its holder's punches hit a little harder and don't touch the foe."},
        "ROOM_SERVICE": {"price": 20000, "text": "Held: when Trick Room starts, its holder's Speed drops. Used up."},
        "THROAT_SPRAY": {"price": 20000, "text": "Held: after its holder uses a sound move, its Sp. Atk goes up. Used up."},
        "WEAKNESS_POLICY": {"price": 50000, "text": "Held: hit super-effectively, its holder's Attack and Sp. Atk shoot up. Used up."},
        # (12-07, Paldea: Cascarrafa's Delibird Presents shelf; the Cell Battery, a BP prize, couldn't be held till now)
        "CELL_BATTERY": {"price": 5000, "text": "Held: hit by an Electric-type move, its holder's Attack rises. Used up."},
        "ABSORB_BULB": {"price": 5000, "text": "Held: hit by a Water-type move, its holder's Sp. Atk rises. Used up."},
        "LUMINOUS_MOSS": {"price": 5000, "text": "Held: hit by a Water-type move, its holder's Sp. Def rises. Used up."},
        "SNOWBALL": {"price": 5000, "text": "Held: hit by an Ice-type move, its holder's Attack rises. Used up."},
        "UTILITY_UMBRELLA": {"price": 15000, "text": "Held: rain and sun don't change its holder's moves, or the moves that hit it."},
        "MIRROR_HERB": {"price": 30000, "text": "Held: when a foe's stats rise, its holder copies them once. Used up."}}
# Items that are used up when their effect happens (berries too): the holder's copy leaves the Bag.
CONSUMED = {"BOOSTER_ENERGY", "POWER_HERB", "WHITE_HERB", "MENTAL_HERB", "WEAKNESS_POLICY", "BLUNDER_POLICY", "EJECT_PACK", "ROOM_SERVICE", "THROAT_SPRAY", "CELL_BATTERY", "ABSORB_BULB", "LUMINOUS_MOSS", "SNOWBALL", "MIRROR_HERB"}
# Held berries (Gen 4 on): eaten in battle when their moment comes.
PINCH_BERRIES = {"LIECHI_BERRY": "ATTACK", "GANLON_BERRY": "DEFENSE", "SALAC_BERRY": "SPEED", "PETAYA_BERRY": "SPATK",
                 "APICOT_BERRY": "SPDEF", "LANSAT_BERRY": "focus", "STARF_BERRY": "random"}
RESIST_BERRIES = {"OCCA_BERRY": "FIRE", "PASSHO_BERRY": "WATER", "WACAN_BERRY": "ELECTRIC", "RINDO_BERRY": "GRASS",
                  "YACHE_BERRY": "ICE", "CHOPLE_BERRY": "FIGHTING", "KEBIA_BERRY": "POISON", "SHUCA_BERRY": "GROUND",
                  "COBA_BERRY": "FLYING", "PAYAPA_BERRY": "PSYCHIC", "TANGA_BERRY": "BUG", "CHARTI_BERRY": "ROCK",
                  "KASIB_BERRY": "GHOST", "HABAN_BERRY": "DRAGON", "COLBUR_BERRY": "DARK", "BABIRI_BERRY": "STEEL",
                  "ROSELI_BERRY": "FAIRY", "CHILAN_BERRY": "NORMAL"}
# Berries that lower one stat's effort points by 10 and make a Pokemon friendlier (Gen 4 on; ORAS's -10)
EV_BERRIES = {"POMEG_BERRY": "HP", "KELPSY_BERRY": "ATTACK", "QUALOT_BERRY": "DEFENSE", "HONDEW_BERRY": "SPATK",
              "GREPA_BERRY": "SPDEF", "TAMATO_BERRY": "SPEED"}
BERRY_TEXT = {**{k: f"A Berry. Held, it's eaten when its holder is in a pinch: it raises its {s.replace('SPATK', 'Sp. Atk').replace('SPDEF', 'Sp. Def').title()}."
                 for k, s in PINCH_BERRIES.items() if s not in ("focus", "random")},
              "LANSAT_BERRY": "A Berry. Held, it's eaten when its holder is in a pinch: critical hits get more likely.",
              "STARF_BERRY": "A Berry. Held, it's eaten when its holder is in a pinch: one stat sharply rises.",
              **{k: f"A Berry. Held, it halves one super-effective {t.title()}-type hit." for k, t in RESIST_BERRIES.items() if t != "NORMAL"},
              "CHILAN_BERRY": "A Berry. Held, it halves one Normal-type hit.",
              **{k: f"A Berry. Makes a Pokemon friendlier, but lowers its base {s.replace('SPATK', 'Sp. Atk').replace('SPDEF', 'Sp. Def').title() if s != 'HP' else 'HP'}."
                 for k, s in EV_BERRIES.items()}}


TERRAIN_HELD = ("TERRAIN_EXTENDER", "GRASSY_SEED", "MISTY_SEED", "ELECTRIC_SEED", "PSYCHIC_SEED")   # (held for a terrain:
# its user's lasts 8 turns / +1 with it up - battle_effects.set_terrain, battle_items.SEEDS; Galar 12-07)


def holdable(item):
    """Can a Pokemon be given this to hold? (held items, and the Berries that do something held)"""
    return item in HELD or item in BERRY_TEXT and item not in EV_BERRIES or item in MEDICINE and MEDICINE[item].get("berry") \
        or item in ("LEPPA_BERRY", "BERRY_JUICE") or item in TERRAIN_HELD


def consumed(item):
    """Used up when it does its job (a berry is eaten)."""
    return item in CONSUMED or str(item).endswith("_BERRY") or item == "BERRY_JUICE"


def use_ev_berry(pokemon, item):
    """(used, line): a Pomeg / Kelpsy... Berry: 10 fewer effort points in its stat, and friendlier."""
    stat = EV_BERRIES[item]
    evs = pokemon.__dict__.setdefault("evs", {})
    have = int(evs.get(stat, 0))
    friend = int(getattr(pokemon, "friendship", 70) or 70)
    if have <= 0 and friend >= 255:
        return False, "It won't have any effect."
    before = pokemon.get_max_hp()
    evs[stat] = max(0, have - 10)
    if stat == "HP":
        pokemon.current_hp = max(1 if pokemon.current_hp > 0 else 0, min(pokemon.get_max_hp(), pokemon.current_hp - (before - pokemon.get_max_hp())))
    friend_gain(pokemon, 10 if friend < 100 else 5 if friend < 200 else 2)
    label = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}[stat]
    if have > 0:
        return True, f"{pokemon.display_name} became friendly. Its base {label} fell!"
    return True, f"{pokemon.display_name} adores you! Its base {label} can't fall any more."


def held_boost(pokemon, move_type):
    """How much a held item powers up a move of this type (1.0: not at all)."""
    t = HELD_BOOSTS.get(getattr(pokemon, "held_item", None))
    return HELD_BOOST if t and t == str(move_type).upper() else 1.0


XP_HELD = {"LUCKY_EGG": 1.5}   # (held: the holder's battle XP is multiplied, as in the games)


def xp_held_mult(pokemon):
    """How much a held item multiplies its holder's battle XP (1.0: not at all)."""
    return XP_HELD.get(getattr(pokemon, "held_item", None), 1.0)


def friend_gain(pokemon, n):
    """Raise a Pokemon's friendship by n (half again with a Soothe Bell, as in the games), up to 255."""
    if n > 0:   # (a Befriending Pass Power working: Black 2's C-Gear, src/world/funfest.py, 12-13)
        from src.ui import theme as _th
        if getattr(_th, "GAME", None) is not None:
            from src.world import boosts as _bst   # (any source's: src/world/boosts.py)
            n += int(_bst.add(_th.GAME.story_manager, "befriending"))
    if getattr(pokemon, "held_item", None) == "SOOTHE_BELL":
        n = max(n + 1, n * 3 // 2)
    pokemon.friendship = min(255, int(getattr(pokemon, "friendship", 70) or 70) + n)


# Vitamins (the games, Gen 3 on: Lilycove's 3F): each adds 10 effort points to one stat, up to 100 from vitamins
# (and 510 in all). A stat gains a point for every 4 effort points at Lv 100 (data.Pokemon.stat_value).
VITAMIN_EV, VITAMIN_CAP, EV_TOTAL = 10, 100, 510
# Hisui's crafting materials (G4, 12-14): bought at PLA's prices (Anvin's Craftworks, Tuli's cart; the rest ours), sold for
# half; found lying in the field, dropped by wild Pokemon, bought (src/world/hisui_craft.py)
_MAT = {"APRICORN": (40, "A wild Apricorn. Crafted into Poke Balls."),
        "ARMORITE_ORE": (20, "Rare ore from the Isle of Armor. Collectors there will do something good for it."),   # (Galar G13: src/world/galar_armorite.py)
        "TUMBLESTONE": (60, "A hard stone. Crafted into Poke Balls."),
        "BLACK_TUMBLESTONE": (80, "A heavy black stone. Crafted into Heavy, Leaden and Gigaton Balls."),
        "SKY_TUMBLESTONE": (100, "A light blue stone. Crafted into Feather, Wing and Jet Balls."),
        "IRON_CHUNK": (200, "A chunk of iron. Makes Poke Balls stronger."),
        "WOOD": (100, "A piece of wood. Anvin carves it into Pokeshi Dolls."),
        "CAKE_LURE_BASE": (100, "The batter of every cake lure."),
        "SPRINGY_MUSHROOM": (200, "A bouncy mushroom. Made into Mushroom Cakes."),
        "DAZZLING_HONEY": (200, "Bright golden honey. Made into Honey Cakes."),
        "HEARTY_GRAINS": (200, "Filling grains. Made into Grain Cakes."),
        "PLUMP_BEANS": (200, "Fat beans. Made into Bean Cakes."),
        "CRUNCHY_SALT": (200, "Coarse salt. Made into Salt Cakes."),
        "CASTER_FERN": (140, "A fern that grows in the wild. Crafted into Sticky Globs, Smoke Bombs and Scatter Bangs."),
        "SOOTFOOT_ROOT": (300, "A root that burns with a lot of smoke. Crafted into Smoke Bombs."),
        "POP_POD": (400, "A pod that bursts with a bang. Crafted into Scatter Bangs."),
        "SPOILED_APRICORN": (20, "An Apricorn gone bad. Crafted into Sticky Globs."),
        "BALL_OF_MUD": (20, "A ball of sticky mud. Crafted into Sticky Globs."),
        "MEDICINAL_LEEK": (120, "A leek good for the body. Crafted into Potions and Revives."),
        "VIVICHOKE": (400, "A healing plant. Crafted into Hyper Potions, Superb Remedies and Revives."),
        "PEP_UP_PLANT": (160, "A plant full of energy. Crafted into medicine."),
        "BUGWORT": (180, "A bitter herb. Crafted into Remedies and Stealth Sprays."),
        "KINGS_LEAF": (1000, "A rare leaf. Crafted into the strongest medicine."),
        "SWORDCAP": (240, "A sharp mushroom. Crafted into Aux Powers."),
        "IRON_BARKTONGUE": (240, "A hard mushroom. Crafted into Aux Guards."),
        "DIRESHROOM": (480, "A fierce mushroom. Crafted into Dire Hits."),
        "DOPPEL_BONNETS": (480, "A pair of mushrooms. Crafted into Aux Evasions."),
        "CANDY_TRUFFLE": (600, "A sweet truffle. Crafted into Dire Hits and Aux Evasions."),
        "SAND_RADISH": (800, "A radish from sandy ground. Pickled into Twice-Spiced Radishes."),
        "HOPO_BERRY": (300, "A Berry of Hisui. Crafted into Stealth Sprays and Jubilife Muffins."),
        "RAZZ_BERRY": (500, "A red Berry. Baked into Jubilife Muffins."),
        "NANAB_BERRY": (200, "A sweet Berry. Pokemon like it."),
        "PINAP_BERRY": (400, "A spicy-sour Berry. Pokemon like it.")}
MATERIALS = {k: {"price": p, "text": t} for k, (p, t) in _MAT.items()}

VITAMINS = {"HP_UP": {"stat": "HP", "price": 9800, "text": "Raises a Pokemon's HP a little, for good."},
            "PROTEIN": {"stat": "ATTACK", "price": 9800, "text": "Raises a Pokemon's Attack a little, for good."},
            "IRON": {"stat": "DEFENSE", "price": 9800, "text": "Raises a Pokemon's Defense a little, for good."},
            "CALCIUM": {"stat": "SPATK", "price": 9800, "text": "Raises a Pokemon's Sp. Atk a little, for good."},
            "ZINC": {"stat": "SPDEF", "price": 9800, "text": "Raises a Pokemon's Sp. Def a little, for good."},
            "CARBOS": {"stat": "SPEED", "price": 9800, "text": "Raises a Pokemon's Speed a little, for good."},
            # (Black 2 / White 2's wings, 11-21: one effort point each, up to the stat's full 252 - Route 4's stat checks, the Marvelous Bridge)
            "HEALTH_WING": {"stat": "HP", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's HP very slightly."},
            "MUSCLE_WING": {"stat": "ATTACK", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's Attack very slightly."},
            "RESIST_WING": {"stat": "DEFENSE", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's Defense very slightly."},
            "GENIUS_WING": {"stat": "SPATK", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's Sp. Atk very slightly."},
            "CLEVER_WING": {"stat": "SPDEF", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's Sp. Def very slightly."},
            "SWIFT_WING": {"stat": "SPEED", "ev": 1, "cap": 252, "price": 3000, "text": "A feather. Raises a Pokemon's Speed very slightly."},
            # (Scarlet / Violet's Mochi, Ogre Oustin's prizes, 12-09: ten effort points each, up to the stat's full 252)
            "HEALTH_MOCHI": {"stat": "HP", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's HP a little, for good."},
            "MUSCLE_MOCHI": {"stat": "ATTACK", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's Attack a little, for good."},
            "RESIST_MOCHI": {"stat": "DEFENSE", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's Defense a little, for good."},
            "GENIUS_MOCHI": {"stat": "SPATK", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's Sp. Atk a little, for good."},
            "CLEVER_MOCHI": {"stat": "SPDEF", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's Sp. Def a little, for good."},
            "SWIFT_MOCHI": {"stat": "SPEED", "cap": 252, "price": 500, "text": "A rice cake from Kitakami. Raises a Pokemon's Speed a little, for good."}}
# Apricorns (HGSS, Jordan 11-15, simplified): picked once a day from the trees with the Apricorn Box; Kurt makes each into his ball on the spot.
APRICORN_BALL = {"RED_APRICORN": "LEVEL_BALL", "BLU_APRICORN": "LURE_BALL", "YLW_APRICORN": "MOON_BALL", "GRN_APRICORN": "FRIEND_BALL",
                 "PNK_APRICORN": "LOVE_BALL", "WHT_APRICORN": "FAST_BALL", "BLK_APRICORN": "HEAVY_BALL"}
APRICORNS = {k: {"price": 40, "text": f"A {k.split('_')[0].title().replace('Blu', 'Blue').replace('Ylw', 'Yellow').replace('Grn', 'Green').replace('Pnk', 'Pink').replace('Wht', 'White').replace('Blk', 'Black')} Apricorn. Kurt in Azalea Town makes it into a {APRICORN_BALL[k].replace('_', ' ').title()}."}
             for k in APRICORN_BALL}
APRICORNS["POWDER_JAR"] = {"text": "A jar for Berry Powder, made with the Berry crusher upstairs in Pokemon Centers. Cerulean's Berry Powder man trades it for medicine."}
APRICORNS["EXPN_CARD"] = {"text": "A card for the Pokegear radio: it picks up Kanto's stations, the Poke Flute channel too. From Lavender's Radio Tower."}
APRICORNS["RADIO_CARD"] = {"text": "A card for the Pokegear: it lets you listen to the radio. Won in Goldenrod's Radio Tower quiz."}
APRICORNS["POKEGEAR"] = {"text": "Mom's gift: a phone (and, with its cards, a Town Map and a radio). Open it from the MENU."}
APRICORNS["MAP_CARD"] = {"text": "A card for the Pokegear: it loads the Town Map. A gift from Cherrygrove's Guide Gent."}
APRICORNS["BASEMENT_KEY"] = {"text": "A key to the locked door in Goldenrod's Tunnel. Taken from a Team Rocket Executive."}
APRICORNS["CARD_KEY"] = {"text": "A card that opens locked doors: Silph Co. in Saffron, or the Radio Tower's 3F in Goldenrod."}
APRICORNS["APRICORN_BOX"] = {"text": "A box for carrying Apricorns. With it, you can pick them from the Apricorn trees once a day."}
# Valuables: only to sell (half their price), as in the games
VALUABLES = {"NUGGET": {"price": 10000, "text": "A nugget of pure gold. Sell it for a good price."},
             "BIG_PEARL": {"price": 7500, "text": "A big, shining pearl. Sell it for a good price."},
             "PEARL": {"price": 1400, "text": "A small, pretty pearl. Sell it for a little money."},
             "STARDUST": {"price": 2000, "text": "Lovely red sand. Sell it for a little money."},
             "STAR_PIECE": {"price": 9800, "text": "A shard of a pretty gem. Sell it for a good price."},
             "TINY_MUSHROOM": {"price": 500, "text": "A small, rare mushroom collectors love. Sell it for a little money."},
             "BIG_MUSHROOM": {"price": 5000, "text": "A big, rare mushroom collectors love. Sell it for a good price."},
             "HEART_SCALE": {"price": 100, "text": "A pretty, heart-shaped scale that shines like a rainbow."},
             "BIG_NUGGET": {"price": 40000, "text": "A big nugget of pure gold. Sell it for a lot of money."},
             "COMET_SHARD": {"price": 60000, "text": "A shard that fell with a comet. Sell it for a lot of money."},
             "BALM_MUSHROOM": {"price": 50000, "text": "A rare mushroom with a lovely smell. Sell it for a lot of money."},
             "RARE_BONE": {"price": 10000, "text": "A rare bone, prized by collectors. Sell it for a good price."},
             "PEARL_STRING": {"price": 30000, "text": "Big pearls on a string. Sell it for a lot of money."},
             "RELIC_GOLD": {"price": 20000, "text": "An old gold coin. Sell it for a lot of money."},
             "RELIC_COPPER": {"price": 2000, "text": "An old copper coin from the Abyssal Ruins. A collector would pay for it."},
             "RELIC_SILVER": {"price": 10000, "text": "An old silver coin from the Abyssal Ruins. A collector would pay well for it."},
             "RELIC_VASE": {"price": 100000, "text": "An old vase from the Abyssal Ruins. A collector would pay a great deal for it."},
             "RELIC_BAND": {"price": 200000, "text": "An old bracelet from the Abyssal Ruins. A collector would pay a great deal for it."},
             "RELIC_STATUE": {"price": 400000, "text": "An old statue from the Abyssal Ruins. A collector would pay a fortune for it."},
             "RELIC_CROWN": {"price": 600000, "text": "The ancient king's crown, from the deepest room of the Abyssal Ruins. Priceless."},
             "SHOAL_SALT": {"price": 20, "text": "Salt from deep in Shoal Cave. The old man there makes Shell Bells from it and Shoal Shells."},
             "SHOAL_SHELL": {"price": 20, "text": "A shell from deep in Shoal Cave. The old man there makes Shell Bells from it and Shoal Salt."},
             "RED_SHARD": {"price": 2000, "text": "A small red shard. The Treasure Hunter on Route 124 trades a Fire Stone for one."},
             "BLUE_SHARD": {"price": 2000, "text": "A small blue shard. The Treasure Hunter on Route 124 trades a Water Stone for one."},
             "YELLOW_SHARD": {"price": 2000, "text": "A small yellow shard. The Treasure Hunter on Route 124 trades a Thunder Stone for one."},
             "GREEN_SHARD": {"price": 2000, "text": "A small green shard. The Treasure Hunter on Route 124 trades a Leaf Stone for one."},
             # (Mulch: Black 2 / White 2's Hidden Grottoes hide it; with no Berry planting in Unova it only sells, as there; 11-23)
             "DAMP_MULCH": {"price": 200, "text": "Soil that keeps Berries damp. Gardeners buy it, so it sells for a little money."},
             "GROWTH_MULCH": {"price": 200, "text": "Soil that makes Berries grow faster. Gardeners buy it, so it sells for a little money."},
             "STABLE_MULCH": {"price": 200, "text": "Soil that keeps ripe Berries on the plant longer. Gardeners buy it, so it sells for a little money."},
             "GOOEY_MULCH": {"price": 200, "text": "Soil that helps Berries grow back. Gardeners buy it, so it sells for a little money."},
             # (X's four, from Route 7's composter: src/world/berry_farm.py MULCH; the encyclopedia 12-01 - they had no Bag data)
             "RICH_MULCH": {"price": 200, "text": "Mulch for a Berry plot: the plant bears more Berries."},
             "BOOST_MULCH": {"price": 200, "text": "Mulch for a Berry plot: the soil dries out sooner, so it can be watered more often for a bigger crop."},
             "SURPRISE_MULCH": {"price": 200, "text": "Mulch for a Berry plot: a better chance of a new kind of Berry growing beside it."},
             "AMAZE_MULCH": {"price": 200, "text": "Mulch for a Berry plot: all of Rich, Boost and Surprise Mulch at once."}}


# Effort points from battle (Gen 6 on): each Pokemon that earns XP from a knockout gets the foe's yield
# (assets/data/ev_yields.json, from Pokemon Essentials' PBS), doubled by a held Macho Brace; up to 252 a stat, 510 in all.
EV_STAT_CAP = 252
POWER_ITEMS = {"POWER_WEIGHT": "HP", "POWER_BRACER": "ATTACK", "POWER_BELT": "DEFENSE", "POWER_LENS": "SPATK",
               "POWER_BAND": "SPDEF", "POWER_ANKLET": "SPEED"}


def ev_yield(game, species_id):
    table = getattr(game, "_ev_yields", None)
    if table is None:
        import json, os
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "ev_yields.json"), encoding="utf-8") as f:
                table = json.load(f)
        except OSError:
            table = {}
        game._ev_yields = table
    return dict(table.get(str(int(species_id)), {}))


def gain_battle_evs(game, pokemon, species_id):
    """Add a knocked-out foe's effort points to a Pokemon. Returns {stat: gained}."""
    got = {}
    mult = 2 if getattr(pokemon, "held_item", None) == "MACHO_BRACE" else 1
    from src.pokemon import pokerus   # (Pokerus, infected or cured: double again - 12-13)
    if pokerus.doubles(pokemon):
        mult *= 2
    evs = pokemon.__dict__.setdefault("evs", {})
    yields = ev_yield(game, species_id)
    power = POWER_ITEMS.get(getattr(pokemon, "held_item", None))
    if power:   # (a Power item: 8 more in its stat, every knockout, as in Gen 6 on)
        yields[power] = int(yields.get(power, 0)) + 8
    for stat, n in yields.items():
        room = min(EV_STAT_CAP - int(evs.get(stat, 0)), EV_TOTAL - sum(evs.values()))
        add = max(0, min(n * mult, room))
        if not add:
            continue
        before = pokemon.get_max_hp()
        evs[stat] = int(evs.get(stat, 0)) + add
        if stat == "HP" and pokemon.current_hp > 0:  # (the new HP comes filled in)
            pokemon.current_hp = min(pokemon.get_max_hp(), pokemon.current_hp + pokemon.get_max_hp() - before)
        got[stat] = add
    return got


def use_vitamin(pokemon, item):
    """(raised, line): add the vitamin's effort points to its stat, if it can take more."""
    stat = VITAMINS[item]["stat"]
    evs = pokemon.__dict__.setdefault("evs", {})
    have, total = evs.get(stat, 0), sum(evs.values())
    if have >= VITAMINS[item].get("cap", VITAMIN_CAP) or total >= EV_TOTAL:
        return False, "It won't have any effect."
    gain = min(VITAMINS[item].get("ev", VITAMIN_EV), VITAMINS[item].get("cap", VITAMIN_CAP) - have, EV_TOTAL - total)
    before = pokemon.get_max_hp()
    evs[stat] = have + gain
    if stat == "HP":
        pokemon.current_hp = min(pokemon.get_max_hp(), pokemon.current_hp + pokemon.get_max_hp() - before)
    label = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}[stat]
    return True, f"{pokemon.display_name}'s {label} rose!"


# The Crowned forms (Galar, 12-07, Jordan "make ... the Rusted Sword and Shield work"): Zacian holding the Rusted Sword /
# Zamazenta holding the Rusted Shield takes its Crowned form as it enters a battle (Sword / Shield's stats and types; its
# Iron Head becomes Behemoth Blade / Bash), and is itself again after. Pictures: sprites/pokemon/mega/<id>_crowned.png
# (dev/builders/import_crowned_sprites.py). (species, item): a battle form, as mega_forms.json's.
CROWNED = {(888, "RUSTED_SWORD"): {"form": "crowned", "name": "CROWNED ZACIAN", "types": ["FAIRY", "STEEL"], "move": "BEHEMOTH-BLADE",
                                   "stats": {"HP": 92, "ATTACK": 170, "DEFENSE": 115, "SPECIAL-ATTACK": 80, "SPECIAL-DEFENSE": 115, "SPEED": 148},
                                   "sprite": "888_crowned.png"},
           (889, "RUSTED_SHIELD"): {"form": "crowned", "name": "CROWNED ZAMAZENTA", "types": ["FIGHTING", "STEEL"], "move": "BEHEMOTH-BASH",
                                    "stats": {"HP": 92, "ATTACK": 130, "DEFENSE": 145, "SPECIAL-ATTACK": 80, "SPECIAL-DEFENSE": 145, "SPEED": 128},
                                    "sprite": "889_crowned.png"}}

# Terapagos's battle forms (Paldea F6, 12-12; stats PokeAPI, pictures Showdown's - sprites/pokemon/mega/1024_*): Tera Shift
# turns it Terastal as it comes out; terastallizing turns it Stellar. Both are put back by forms.revert_form after the battle.
TERAPAGOS = 1024
TERAPAGOS_FORMS = {
    "terastal": {"form": "terastal", "name": "TERAPAGOS", "types": ["NORMAL"], "ability": "TERASHELL", "sprite": "1024_terastal.png",
                 "stats": {"HP": 95, "ATTACK": 95, "DEFENSE": 110, "SPECIAL-ATTACK": 105, "SPECIAL-DEFENSE": 110, "SPEED": 85}},
    "stellar": {"form": "stellar", "name": "TERAPAGOS", "types": ["NORMAL"], "ability": "TERAFORMZERO", "sprite": "1024_stellar.png",
                "stats": {"HP": 160, "ATTACK": 105, "DEFENSE": 110, "SPECIAL-ATTACK": 130, "SPECIAL-DEFENSE": 110, "SPEED": 85}}}


def terapagos_form(assets, mon, which):
    """Terapagos into one of its battle forms, keeping the same share of its HP (and back again with forms.revert_form)."""
    from src.pokemon import forms
    was, cur = mon.get_max_hp(), mon.current_hp
    forms.apply_form(assets, mon, TERAPAGOS_FORMS[which])
    now = mon.get_max_hp()
    if cur > 0 and was:
        mon.current_hp = max(1, min(now, round(cur * now / was)))
    mon._form_hp = (was, now)


# Max Soup (Galar, 12-07, Jordan "make ... Max Mushrooms ... work"): three Max Mushrooms cooked into Max Soup give a
# Pokemon the Gigantamax Factor (its G-MAX tag; as Sword / Shield's soup, only for the species that can Gigantamax -
# not Pikachu, Meowth, Eevee or Melmetal, whose G-Max came another way).
MAX_SOUP_MUSHROOMS = 3
MAX_SOUP_SPECIES = {3, 6, 9, 12, 68, 94, 99, 131, 143, 569, 812, 815, 818, 823, 826, 834, 839, 841, 842, 844, 849, 851,
                    858, 861, 869, 879, 884, 892}


def use_max_soup(game, pokemon):
    """(worked, line): three Max Mushrooms cooked into Max Soup for a Pokemon."""
    have = int(game.story_manager.inventory.get("MAX_MUSHROOMS", 0) or 0)
    who = pokemon.display_name.upper()
    species = int(pokemon.id)
    if species > 1025:   # (a form's own number: its species')
        species = int((game.loader.area_data.get("FORM_MAP", {}).get(str(species)) or {}).get("id") or species)
    if species not in MAX_SOUP_SPECIES:
        return False, f"{who} can't Gigantamax. The Max Soup won't have any effect."
    if getattr(pokemon, "gmax_factor", False):
        return False, f"{who} already has the Gigantamax Factor."
    if have < MAX_SOUP_MUSHROOMS:
        return False, f"Max Soup takes {MAX_SOUP_MUSHROOMS} Max Mushrooms. (You have {have}.)"
    pokemon.gmax_factor = True
    return True, f"You cooked Max Soup! {who} drank it up and gained the Gigantamax Factor!"


# Ability items (Galar, 12-07: the Max Lair's Ability Patch, Jordan "make the Ability Patch work"): the Capsule swaps a
# Pokemon between its species' two usual abilities; the Patch gives it its hidden one (Sword / Shield: one way only).
ABILITY_ITEMS = {"ABILITY_CAPSULE": {"price": 10000, "text": "Swaps a Pokemon between its species' two usual Abilities."},
                 "ABILITY_PATCH": {"price": 10000, "text": "Gives a Pokemon its species' rare hidden Ability."}}


def use_ability_item(game, pokemon, item):
    """(worked, line): the Capsule or the Patch on a Pokemon (its ability slot: 0 / 1 usual, 2 hidden)."""
    from src.pokemon import abilities as ablib
    entry = ablib.species(game, pokemon.id, getattr(pokemon, "form", None))
    usual, hidden = list(entry.get("abilities") or []), entry.get("hidden")
    slot = getattr(pokemon, "ability_slot", None)
    slot = ablib.roll_slot() if slot is None else slot
    who = pokemon.display_name.upper()
    if slot == ablib.SPECIAL_SLOT and entry.get("special"):   # (a Battle Bond Greninja keeps its bond)
        return False, "It won't have any effect."
    if item == "ABILITY_PATCH":
        if not hidden or slot == ablib.HIDDEN_SLOT or hidden in usual:
            return False, "It won't have any effect."
        pokemon.ability_slot = ablib.HIDDEN_SLOT
        return True, f"{who}'s Ability became {ablib.name(game, hidden)}!"
    if slot == ablib.HIDDEN_SLOT or len(usual) < 2 or usual[0] == usual[1]:
        return False, "It won't have any effect."
    pokemon.ability_slot = 1 - int(slot)
    return True, f"{who}'s Ability became {ablib.name(game, usual[pokemon.ability_slot])}!"


from src.pokemon.pp import PP_ITEMS   # (the PP items - PP Up, PP Max, Ether, Max Ether, Elixir, Max Elixir - live with the PP rules in
#  pp.py; named here too, so every item table is in this module: a region's check for an item finds them, Unova 11-23)


# (12-07: Paldea's shops - items used on a Pokemon, and Applin's apples. 12-13: every Pokemon has a nature now
#  (src/pokemon/natures.py); a Mint leaves it but makes its stats grow as the Mint's nature's would - that stat x1.1,
#  the other x0.9 (data.py stat_value) - and the Serious Mint makes them even.)
NATURE_STATS = {"LONELY": ("ATTACK", "DEFENSE"), "ADAMANT": ("ATTACK", "SPATK"), "NAUGHTY": ("ATTACK", "SPDEF"),
                "BRAVE": ("ATTACK", "SPEED"), "BOLD": ("DEFENSE", "ATTACK"), "IMPISH": ("DEFENSE", "SPATK"),
                "LAX": ("DEFENSE", "SPDEF"), "RELAXED": ("DEFENSE", "SPEED"), "MODEST": ("SPATK", "ATTACK"),
                "MILD": ("SPATK", "DEFENSE"), "RASH": ("SPATK", "SPDEF"), "QUIET": ("SPATK", "SPEED"),
                "CALM": ("SPDEF", "ATTACK"), "GENTLE": ("SPDEF", "DEFENSE"), "CAREFUL": ("SPDEF", "SPATK"),
                "SASSY": ("SPDEF", "SPEED"), "TIMID": ("SPEED", "ATTACK"), "HASTY": ("SPEED", "DEFENSE"),
                "JOLLY": ("SPEED", "SPATK"), "NAIVE": ("SPEED", "SPDEF"), "SERIOUS": None}
MINTS = {f"{n}_MINT": n for n in NATURE_STATS}
_STAT_LABEL = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}
STAT_ORDER = ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")
MORE_ITEMS = {**{k: {"price": 20000, "text": (f"Its scent gives a Pokemon a {n.title()} nature: more "
                                               f"{_STAT_LABEL[s[0]]}, less {_STAT_LABEL[s[1]]}." if s else
                                               "Its scent makes a Pokemon's stats grow evenly: none raised or lowered.")}
                 for k, n in MINTS.items() for s in [NATURE_STATS[n]]},
              "BOTTLE_CAP": {"price": 20000, "text": "A shiny cap. Trade it to a Hyper Training master to train one stat of a top-level Pokemon all the way."},
              # (12-10 Paldea final pass: the Ace Tournament's prize and a Terarium ball; also the Battle Tree's 50-win prize (Alola) - every gene to the top)
              "GOLD_BOTTLE_CAP": {"price": 60000, "text": "A dazzling gold cap. Trade it to a Hyper Training master to train every stat of a top-level Pokemon all the way."},
              "SWEET_APPLE": {"price": 2200, "text": "A very sweet apple. Give it to Applin and it evolves into Appletun."},
              "TART_APPLE": {"price": 2200, "text": "A very sour apple. Give it to Applin and it evolves into Flapple."},
              # (12-10, Kitakami / Blueberry: Mossfell Confluence's stall sells the apple at $500; the School Store
              #  the alloy for 300 BP - its money price is for any Mart that stocks it)
              "SYRUPY_APPLE": {"price": 500, "text": "A very syrupy apple. Give it to Applin and it evolves into Dipplin."},
              "DYNAMAX_CANDY": {"price": 0, "text": "A candy that is packed with energy. It raises a Pokemon's Dynamax Level by one: more HP when it Dynamaxes."},   # (Galar G12: Max Raids' reward, src/pokemon/dynamax.py)
              "ROTOM_BIKE_UPGRADE": {"price": 0, "text": "Tunes your Rotom Bike so its turbo boost recharges faster. (Watt Traders, three times.)"},   # (Galar G11 batch 2: not kept - src/world/galar_bike.py)
              "BREAD": {"price": 160, "text": "Bread for cooking curry at camp. (A Poke Job reward.)"},
              "SAUSAGES": {"price": 400, "text": "Sausages for cooking curry at camp. (A Poke Job reward.)"},
              "PACKAGED_CURRY": {"price": 600, "text": "Ready-made curry for cooking at camp. (A Poke Job reward.)"},
              "MOOMOO_CHEESE": {"price": 900, "text": "Rich Moomoo cheese for cooking curry at camp. (A Poke Job reward.)"},   # (Galar G10: Poke Job rewards; camp: G15)
              "BOBS_FOOD_TIN": {"price": 600, "text": "Bob's Food Tin for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "BACHS_FOOD_TIN": {"price": 600, "text": "Bach's Food Tin for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "TIN_OF_BEANS": {"price": 400, "text": "Tin of Beans for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "PASTA": {"price": 160, "text": "Pasta for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "MIXED_MUSHROOMS": {"price": 400, "text": "Mixed Mushrooms for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "SMOKE_POKE_TAIL": {"price": 900, "text": "Smoke-Poke Tail for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "LARGE_LEEK": {"price": 900, "text": "Large Leek for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "FANCY_APPLE": {"price": 900, "text": "Fancy Apple for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "BRITTLE_BONES": {"price": 600, "text": "Brittle Bones for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "PACK_OF_POTATOES": {"price": 400, "text": "Pack of Potatoes for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "PUNGENT_ROOT": {"price": 600, "text": "Pungent Root for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "SALAD_MIX": {"price": 400, "text": "Salad Mix for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "FRIED_FOOD": {"price": 160, "text": "Fried Food for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "BOILED_EGG": {"price": 900, "text": "Boiled Egg for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "FRUIT_BUNCH": {"price": 900, "text": "Fruit Bunch for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "SPICE_MIX": {"price": 400, "text": "Spice Mix for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "FRESH_CREAM": {"price": 600, "text": "Fresh Cream for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "COCONUT_MILK": {"price": 600, "text": "Coconut Milk for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "INSTANT_NOODLES": {"price": 160, "text": "Instant Noodles for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "PRECOOKED_BURGER": {"price": 160, "text": "Precooked Burger for cooking curry at camp."},   # (Galar G15: a curry key ingredient)
              "GIGANTAMIX": {"price": 3000, "text": "A mysterious mix that makes the Gigantamax Curry."},   # (Galar G15: a curry key ingredient)
              "STRAWBERRY_SWEET": {"price": 500, "text": "A sweet shaped like a strawberry. Give it to Milcery, then spin - it evolves into Alcremie."},
              "BERRY_SWEET": {"price": 500, "text": "A sweet shaped like a berry. Give it to Milcery, then spin - it evolves into Alcremie."},
              "LOVE_SWEET": {"price": 500, "text": "A sweet shaped like a heart. Give it to Milcery, then spin - it evolves into Alcremie."},
              "STAR_SWEET": {"price": 500, "text": "A sweet shaped like a star. Give it to Milcery, then spin - it evolves into Alcremie."},
              "CLOVER_SWEET": {"price": 500, "text": "A sweet shaped like a clover. Give it to Milcery, then spin - it evolves into Alcremie."},
              "FLOWER_SWEET": {"price": 500, "text": "A sweet shaped like a flower. Give it to Milcery, then spin - it evolves into Alcremie."},
              "RIBBON_SWEET": {"price": 500, "text": "A sweet shaped like a ribbon. Give it to Milcery, then spin - it evolves into Alcremie."},
              "METAL_ALLOY": {"price": 6000, "text": "A strange metal. Give it to Duraludon and it evolves into Archaludon."}}
APPLES = {"SWEET_APPLE", "TART_APPLE", "SYRUPY_APPLE", "METAL_ALLOY",
          "STRAWBERRY_SWEET", "BERRY_SWEET", "LOVE_SWEET", "STAR_SWEET", "CLOVER_SWEET", "FLOWER_SWEET", "RIBBON_SWEET"}   # (evolution items used from the Bag:
#  pokemon_levels.json "840>841"/"840>842"/"840>1011"/"884>1018")


def nature_mult(pokemon, stat):
    """1.1, 0.9 or 1.0 on this stat: its nature's, or the Mint's it took (src/pokemon/natures.py)."""
    from src.pokemon import natures
    return natures.mult(pokemon, stat)


CAPS = ("BOTTLE_CAP", "GOLD_BOTTLE_CAP")   # (kept as items; Hyper Training only - not used from the Bag)


def use_more(game, pokemon, item):
    """(worked, line): a Mint on a Pokemon (a Bottle Cap: Hyper Training only) (the Ability Capsule: use_ability_item)."""
    who = getattr(pokemon, "display_name", "It")
    if item in MINTS:   # (its nature stays; its stats grow as the Mint's nature's - no effect if they already do)
        from src.pokemon import natures
        nature = MINTS[item]
        if natures.effect(pokemon) == natures.stats_of(nature):
            return False, "It won't have any effect."
        pokemon.mint = nature
        return True, (f"{who} took in the scent. Its stats will grow as a {nature.title()} nature's!" if natures.stats_of(nature)
                      else f"{who} took in the scent. Its stats will grow evenly!")
    if item in CAPS:   # (12-14: a Bottle Cap works only traded to a Hyper Training master - src/world/hyper_training.py)
        return False, "It can't be used from the Bag. Trade it to a Hyper Training master!"
    return False, "It won't have any effect."


def known(item):
    """Is this an item the game has (any table here, the PP items, berries, story items; a TM, an HM, a Z or Mega item)?"""
    return bool(item) and (bool(info(item)) or bool(describe(item)))


def info(item):
    return (MEDICINE.get(item) or BATTLE.get(item) or FIELD.get(item) or HELD.get(item) or VITAMINS.get(item) or VALUABLES.get(item)
            or ABILITY_ITEMS.get(item) or MATERIALS.get(item)
            or APRICORNS.get(item) or MORE_ITEMS.get(item) or PP_ITEMS.get(item) or ({"text": BERRY_TEXT[item]} if item in BERRY_TEXT else None)
            or ({"text": STORY_TEXT[item]} if item in STORY_TEXT else None) or {})


STONE_PRICE = 2100   # (an evolution stone in a shop: FireRed's Celadon and Black 2's Join Avenue Antique Shop, 2,100; sold for half)


def price(item):
    if item in BALL_PRICES:
        return BALL_PRICES[item]
    got = info(item).get("price")
    if got is None:
        from src.pokemon import cases as _cases   # (the evolution stones live in the Bag's stone case, with no entry here; Unova 11-24)
        if item in _cases.STONES:
            return STONE_PRICE
        if item in GRIT_SELL:   # (Hisui's Grit: sells for half, as everything does - the Dust's $50 is PLA's)
            return GRIT_SELL[item] * 2
    return got


def describe(item):
    from src.pokemon import catching, tms
    from src.ui import theme
    if tms.is_tm(item) and theme.GAME is not None:  # what the TM teaches
        from src.pokemon import moves as movelib
        move = tms.move_of(theme.GAME, item) or ""
        d = movelib.info(theme.GAME, move)
        power = f", power {d['power']}" if d.get("power") else ""
        return (f"Teaches {move.replace('-', ' ').title()} ({str(d.get('type', '')).title()}{power}). "
                f"{d.get('effect') or ''} It can be used again and again.")
    if str(item).startswith("HM_"):
        return "A Hidden Machine: it opens the way wherever it's needed."
    from src.pokemon import zpower
    if item in zpower.ITEM_TEXT:
        return zpower.ITEM_TEXT[item]
    if item == "EON_FLUTE":  # (Soaring in the Sky: src/world/soaring3d.py)
        from src.world import soaring3d
        return soaring3d.FLUTE_TEXT
    return info(item).get("text") or catching.BALL_TEXT.get(item, "") or OTHER_TEXT.get(item, "") or describe_extra(theme.GAME, item)


# (11-22: items the games give that no table above covered; the items_pp suite's "no item without a description")
OTHER_TEXT = {
    "RIBBON_LEGEND": "The Legend Ribbon: beat Red on Mt. Silver and every Pokemon on the team wears it (a reward, not a Bag item).",
    "MAX_MUSHROOMS": "Rare mushrooms from the Max Raid dens. Cook three into Max Soup and a Pokemon that can Gigantamax gains the Gigantamax Factor.",
    "DYNITE_ORE": "A glowing ore from the Max Lair. The scientist there trades items for it.",
    "GALARICA_TWIG": "A twig from a Galarica tree on the Isle of Armor. Woven together, they make a Cuff or a Wreath.",   # (Galar G3 12-14)
    "OLD_LETTER": "A letter written long ago. Paula in Hammerlocke asked you to take it to her great-grandad Frank in Ballonlea.",   # (Galar G3 12-14)
    "WOODEN_CROWN": "An old wooden crown, worn and weathered. It belongs on the statue in Freezington.",
    "LEGENDARY_CLUE_1": "Peony's first clue: the King of Bountiful Harvests, said to have lived in Freezington.",
    "LEGENDARY_CLUE_2": "Peony's second clue: giant Pokemon said to sleep in ancient ruins around the tundra.",
    "LEGENDARY_CLUE_3": "Peony's third clue: a red tree on a hill, where legendary birds are said to gather.",
    "CARROT_SEEDS": "Seeds that grow a special carrot when planted in the right field and sung to.",
    "WHITE_MANE_HAIR": "A tuft of Glastrier's white mane. Woven with a Radiant Petal, it can make the Reins of Unity.",
    "BLACK_MANE_HAIR": "A tuft of Spectrier's black mane. Woven with a Radiant Petal, it can make the Reins of Unity.",
    "RADIANT_PETAL": "A shining petal Calyrex made. Woven with a steed's mane hair, it can make the Reins of Unity.",
    "REINS_OF_UNITY": "Reins that join Calyrex with its steed, so the King can ride once more.",
    "CATCHING_CHARM": "A charm that makes a critical capture, a ball that shakes just once, happen more often.",
    "ELECTRIC_SEED": "Held, it raises its holder's Defense once on Electric Terrain. Used up.",
    "TERRAIN_EXTENDER": "Held, it makes the terrain its holder sets up last 8 turns instead of 5.",
    # (12-02, items_pp: the rest, each in our own words from its game's text)
    # (12-07, Paldea: Cascarrafa's Delibird Presents shelf, each in our own words)
    "PSYCHIC_SEED": "Held, it raises Sp. Def once when Psychic Terrain is in play. Used up.",
    "GRASSY_SEED": "Held, it raises Defense once when Grassy Terrain is in play.",
    "MISTY_SEED": "Held, it raises Sp. Def once when Misty Terrain is in play.",
    "LIGHT_STONE": "A shining stone said to hold the spirit of the Pokemon of truth, Reshiram.",
    "DARK_STONE": "A black stone said to hold the spirit of the Pokemon of ideals, Zekrom.",
    "MAGMA_STONE": "A stone that throbs with heat, said to call Heatran from deep in Stark Mountain.",
    "SOUL_DEW": "A wondrous orb that boosts the moves of Latios and Latias that match their type.",
    "SUN_FLUTE": "A flute played on the Altar of the Sunne. Its notes call to the sun.",
    "MOON_FLUTE": "A flute played on the Altar of the Moone. Its notes call to the moon.",
    "LAPRAS_PADDLE": "Calls Lapras to carry you across the water. Registered to the Ride Pager.",
    "ROLLER_SKATES": "Wear them to glide around at speed. Kalos's paths are made for skating.",
    "PIKACHU_CAP": "A cap that belongs to a Pikachu in Pikachu Valley. It's looking for its owner.",
    "SPORTY_CAP": "The cap given to the first winner of the Academy Ace Tournament. Wear it with pride!",
    "TEAL_STYLE_CARD": "Kitakami's festival clothes, from Kieran and Carmine's grandma. Proof you're the village's guest.",
    "INDIGO_STYLE_CARD": "Blueberry Academy's uniform and student card, from Director Cyrano.",
    "SCARLET_BOOK": "A record of an expedition into the Great Crater of Paldea. A name is scrawled on it in a child's hand.",
    "VIOLET_BOOK": "A record of an expedition into the Great Crater of Paldea. A name is scrawled on it in a child's hand.",
    "BRIARS_BOOK": "Briar's own account of the expedition into the Area Zero Underdepths: The Hidden Treasure of Area Zero.",
    "ZYGARDE_CELL": "A Cell of Zygarde. Collect them in the Zygarde Cube to put Zygarde together.",
    "ZYGARDE_CUBE": "A case that stores Zygarde Cells and Cores, and teaches Zygarde new moves.",
    "UP_GRADE": "A clear little device. Give it to Porygon and it evolves into Porygon2.",
    "UPGRADE": "A clear little device. Give it to Porygon and it evolves into Porygon2.",
    "LUCK_INCENSE": "An incense with a lucky smell. Held, it brings in more prize money from battles.",
    "LUNAR_WING": "A feather that shines like the moon. It's said to chase away bad dreams.",
    "ODD_KEYSTONE": "An odd stone that seems to call out. It fits the little tower on Route 209.",
    "POFFIN_CASE": "A case for keeping Poffins, the treats you cook for your Pokemon.",
    "SHED_SHELL": "A cast-off shell. Held, it lets its holder always switch out.",
}


def standard_stock(badges):
    """The Poke Mart counter for this many badges (in the region)."""
    out = []
    for need, items in STANDARD_MART + SPECIALTY_BALLS:
        if badges >= need:
            out += items
    return out


# Route trainers' prizes (Jordan, 11-06): healing items in place of Poke Balls, more and stronger as the
# region's story goes on (by its badges: Potions, then Super Potions and Revives, then Hyper Potions).
# Max Revives are never prizes: they're found lying on the walked maps, late on (dungeon.MAX_REVIVE_BADGES).
TRAINER_PRIZES = [(0, {"POTION": 2}), (2, {"POTION": 1, "SUPER_POTION": 1}),
                  (4, {"SUPER_POTION": 2, "REVIVE": 1}), (6, {"HYPER_POTION": 2, "REVIVE": 1})]


def trainer_prize(badges):
    return dict(next(prize for need, prize in reversed(TRAINER_PRIZES) if badges >= need))


def route_rewards(badges, rewards):
    """A route trainer's rewards: its own (a story item) without the Poke Balls, and the healing prize."""
    out = {k: v for k, v in (rewards or {}).items() if k != "balls"}
    for k, v in trainer_prize(badges).items():
        out[k] = out.get(k, 0) + v
    out["balls"] = 0  # (a battle gives 3 when it isn't said)
    return out


def medicine_effect(item, pokemon):
    """Use a medicine on a Pokemon (outside or inside battle). Returns (used, lines). The caller
    takes the item from the Bag when used."""
    data = MEDICINE.get(item, {})
    name = pokemon.display_name
    mx = pokemon.get_max_hp()
    fainted = pokemon.current_hp <= 0
    label = item.replace("_", " ").title()
    if "revive" in data:
        if not fainted:
            return False, [f"{name} isn't fainted! The {label} won't have any effect."]
        pokemon.current_hp = max(1, int(mx * data["revive"]))
        if getattr(pokemon, "status", None):
            pokemon.cure_status()
        return True, [f"{name} was revived!", f"{name} has {pokemon.current_hp} HP."]
    if fainted:
        return False, [f"The {label} won't have any effect on a fainted {name}."]
    lines, did = [], False
    cure = data.get("cure")
    status = getattr(pokemon, "status", None)
    if cure and status and (cure == "all" or status in cure):
        pokemon.cure_status()
        lines.append(f"{name} was cured of its {_status_word(status)}!")
        did = True
    heal = data.get("heal")
    if heal and pokemon.current_hp < mx:
        if isinstance(heal, float):  # (a share of its HP: the Sitrus Berry's quarter)
            heal = max(1, int(mx * heal))
        amount = mx - pokemon.current_hp if heal == "full" else min(int(heal), mx - pokemon.current_hp)
        pokemon.current_hp += amount
        lines.append(f"{name}'s HP was restored by {amount} points.")
        did = True
    if not did:
        if heal and not cure:
            return False, [f"{name}'s HP is already full!"]
        return False, [f"It won't have any effect on {name}."]
    return True, lines


def _status_word(status):
    return {"poison": "poison", "toxic": "poison", "paralysis": "paralysis", "sleep": "sleep",
            "burn": "burn", "freeze": "freeze"}.get(status, "condition")


# Legendary held items (Gen 4 on): their owner's own two types hit harder; Drives set Techno Blast's type.
ORB_BOOSTS = {"ADAMANT_ORB": (483, ("DRAGON", "STEEL"), "Dialga"), "LUSTROUS_ORB": (484, ("WATER", "DRAGON"), "Palkia"),
              "GRISEOUS_ORB": (487, ("GHOST", "DRAGON"), "Giratina")}
DRIVES = {"BURN_DRIVE": "FIRE", "CHILL_DRIVE": "ICE", "DOUSE_DRIVE": "WATER", "SHOCK_DRIVE": "ELECTRIC"}
for _k, (_id, _t, _who) in ORB_BOOSTS.items():
    HELD[_k] = {"price": 10000, "text": f"Held by {_who}: its {_t[0].title()}- and {_t[1].title()}-type moves hit harder."}
for _k, _t in DRIVES.items():
    HELD[_k] = {"price": 1000, "text": f"Held by Genesect: its Techno Blast becomes {_t.title()} type."}
PLATE_TYPES = {k: t for k, t in HELD_BOOSTS.items() if k.endswith("_PLATE")}  # (and Judgment takes the Plate's type)
# Silvally's Memories (Alola gap G1, 12-14): held by Silvally, RKS System makes it that type in battle (its picture:
# sprites/pokemon/mega/773_<type>.png, dev/builders/import_silvally_memories.py) and Multi-Attack takes the type too.
SILVALLY = 773
MEMORY_TYPES = {f"{t}_MEMORY": t for t in ("FIGHTING", "FLYING", "POISON", "GROUND", "ROCK", "BUG", "GHOST", "STEEL", "FIRE",
                                           "WATER", "GRASS", "ELECTRIC", "PSYCHIC", "ICE", "DRAGON", "DARK", "FAIRY")}
for _k, _t in MEMORY_TYPES.items():
    HELD.setdefault(_k, {"price": 0, "text": f"A disc of {_t.title()}-type data. Held by Silvally, it becomes {_t.title()} type."})


def memory_form(mon):
    """Silvally's battle form for the Memory it holds (forms.apply_form's dict), or None."""
    t = MEMORY_TYPES.get(getattr(mon, "held_item", None))
    if int(getattr(mon, "id", 0) or 0) != SILVALLY or not t:
        return None
    return {"form": "memory_" + t.lower(), "name": getattr(mon, "display_name", "SILVALLY"), "types": [t],
            "stats": dict(getattr(mon, "base_stats", None) or {}), "sprite": f"773_{t.lower()}.png"}
# Ogerpon's masks (Scarlet / Violet's Teal Mask DLC; 11-17): held by Ogerpon, it takes that mask's form (Grass and the
# mask's type, the mask's Ability), its moves hit 1.2x harder and Ivy Cudgel takes the mask's type. No mask: the
# Teal Mask form (Grass, Defiant). Ogerpon's mask can't be knocked off or stolen (battle_moves._removable).
OGERPON_MASKS = {"WELLSPRING_MASK": "WATER", "HEARTHFLAME_MASK": "FIRE", "CORNERSTONE_MASK": "ROCK"}
MASK_ABILITY = {"WATER": "WATERABSORB", "FIRE": "MOLDBREAKER", "ROCK": "STURDY"}
MASK_ART = {"WATER": "1017_water_mask.png", "FIRE": "1017_fire_mask.png", "ROCK": "1017_rock_mask.png"}   # (sprites/pokemon/altform)
MASK_BOOST = 1.2
for _k, _t in OGERPON_MASKS.items():
    HELD[_k] = {"price": 0, "text": f"Held by Ogerpon: it wears this mask, turns {_t.title()} type too and its moves hit harder."}

# Exp. Candy (Legends: Arceus onward; Hisui, Jordan 12-02): used on a Pokemon, that much experience (never past the level cap).
EXP_CANDY = {"EXP_CANDY_XS": 100, "EXP_CANDY_S": 800, "EXP_CANDY_M": 3000, "EXP_CANDY_L": 10000, "EXP_CANDY_XL": 30000}
# Legends: Arceus's Origin Forme items (Jordan 12-02): used on the one Pokemon, it changes to its Origin Forme and back.
ORIGIN_ITEMS = {"ADAMANT_CRYSTAL": 483, "LUSTROUS_GLOBE": 484, "GRISEOUS_CORE": 487}
# Legends: Arceus's Grit (Hisui canon gaps G3, Jordan 12-14: "Grit raises EVs"). PLA's effort levels 0-10 become our effort
# points: a level is 25 of them (level 10 = the stat's full 252). Each Grit raises one stat by one level, and only from the
# levels it covers (Bulbapedia, Effort level): Dust 0-2, Gravel 3-5, Pebble 6-8, Rock 9. Never past 510 in all.
GRIT = {"GRIT_DUST": (0, 2), "GRIT_GRAVEL": (3, 5), "GRIT_PEBBLE": (6, 8), "GRIT_ROCK": (9, 9)}
GRIT_STEP = 25
GRIT_SELL = {"GRIT_DUST": 50, "GRIT_GRAVEL": 250, "GRIT_PEBBLE": 1000, "GRIT_ROCK": 2500}   # (the Dust's $50 is PLA's; the rest ours)


def effort_level(pokemon, stat):
    """Legends: Arceus's effort level (0-10) for a stat, from its effort points."""
    ev = int((getattr(pokemon, "evs", None) or {}).get(stat, 0) or 0)
    return 10 if ev >= 252 else min(10, ev // GRIT_STEP)


def use_grit(pokemon, item, stat):
    """(raised, line): a Grit on one stat - the next effort level, if the Grit covers the stat's level now."""
    lo, hi = GRIT[item]
    lv = effort_level(pokemon, stat)
    label = _STAT_LABEL[stat]
    if lv >= 10:
        return False, f"{pokemon.display_name}'s {label} can't go any higher."
    if not lo <= lv <= hi:
        need = next(k for k, (a, b) in GRIT.items() if a <= lv <= b).replace("_", " ").title()
        return False, f"{pokemon.display_name}'s {label} is at effort level {lv}: that takes {need}."
    evs = pokemon.__dict__.setdefault("evs", {})
    have, total = int(evs.get(stat, 0) or 0), sum(int(v or 0) for v in evs.values())
    gain = min((252 if lv == 9 else (lv + 1) * GRIT_STEP) - have, EV_TOTAL - total)
    if gain <= 0:
        return False, f"{pokemon.display_name} can't gain any more effort."
    before = pokemon.get_max_hp()
    evs[stat] = have + gain
    if stat == "HP":
        pokemon.current_hp = min(pokemon.get_max_hp(), pokemon.current_hp + pokemon.get_max_hp() - before)
    return True, f"{pokemon.display_name}'s {label} rose to effort level {effort_level(pokemon, stat)}!"

# Story and key items: what each is for (the Bag shows it). Kept short, in our own words.
STORY_TEXT = {
    "PASS_ORB": "A mysterious orb the Entree gives for a Funfest Mission cleared. Spend Pass Orbs at the Entree on Pass Powers.",   # (12-13)
    # (Hisui, hisui-2 12-02: Legends: Arceus's story items, in our words)
    "AZELF_FANG": "A fang Azelf left behind at Lake Valor's cavern. Proof you passed its trial.",
    "MESPRIT_PLUME": "A plume Mesprit left behind at Lake Verity's cavern. Proof you passed its trial.",
    "UXIE_CLAW": "A claw Uxie left behind at Lake Acuity's cavern. Proof you passed its trial.",
    "RED_CHAIN": "A chain woven from the lake beings' gifts. It can bind the mighty Pokemon of time and space.",
    "ORIGIN_ORE": "A strange ore from Primeval Grotto, full of power from the rift. Made into the Origin Ball.",
    "ORIGIN_BALL": "A Poke Ball made with Origin Ore, strong enough to hold a Pokemon from beyond the rift.",
    # (Hisui canon gaps, 12-14: Grit, the Seed of Mastery and Sticky Glob materials, in our words)
    "GRIT_DUST": "Mysterious dust. Raises the effort level of one of a Pokemon's stats - only up to level 3.",
    "GRIT_GRAVEL": "Mysterious gravel. Raises the effort level of one of a Pokemon's stats from level 3 up to level 6.",
    "GRIT_PEBBLE": "A mysterious pebble. Raises the effort level of one of a Pokemon's stats from level 6 up to level 9.",
    "GRIT_ROCK": "A mysterious rock. Raises the effort level of one of a Pokemon's stats from level 9 to the top, 10.",
    "CRAFTING_KIT": "A kit of tools for crafting items from materials anywhere you are, out in the wilds of Hisui.",
    "SEED_OF_MASTERY": "A seed full of a Pokemon's will to grow. Zisu uses it to help a Pokemon master a move.",
    "FOREST_BALM": "A balm Kleavor loves. Throw it at the frenzied Lord of the Woods to calm it.",
    "MARSH_BALM": "A balm Lilligant loves. Throw it at the frenzied Lady of the Ridge to calm her.",
    "VOLCANO_BALM": "A balm Arcanine loves. Throw it at the frenzied Lord of the Isle to calm it.",
    "MOUNTAIN_BALM": "A balm Electrode loves. Throw it at the frenzied Lord of the Hollow to calm it.",
    "SNOW_BALM": "A balm Avalugg loves. Throw it at the frenzied Lord of the Tundra to calm it.",
    "SPACE_BALM": "A balm made for the frenzied Palkia. Throw it to calm the Pokemon of space.",
    "TIME_BALM": "A balm made for the frenzied Dialga. Throw it to calm the Pokemon of time.",
    "AZURE_BALM": "A balm for Arceus, given with the Azure Flute. Throw it while Arceus tests you.",
    "AZURE_FLUTE": "A flute as blue as the sky. Play it at the Temple of Sinnoh to call Arceus.",
    "ROTOM_PHONE": "Your phone, with a Rotom inside. Use it in Paldea to take photos with your Pokemon or to edit your League Card.",
    "SYNCHRO_MACHINE": "A device that synchronizes your mind and feelings with your Pokemon's so you can work as one. A prototype. Use it in the Terarium to walk as your lead Pokemon.",
    "CELESTICA_FLUTE": "A flute of the Celestica people. Play it to call the Pokemon you ride through Hisui.",
    "BASCULEGION_FOOD": "Food Basculegion loves: a treat for your ride on the water.",
    "ETERNAL_ICE": "Ice that never melts, from the Alabaster Icelands. Mysterious and very cold.",
    "BLANK_PLATE": "A plate with no type of its own, left by Regigigas. One of Arceus's plates.",
    "WALL_FRAGMENT": "A fragment of an old carved wall. Its markings tell a story of Hisui's past.",
    "EXP_CANDY_XS": "A candy full of energy: a Pokemon that eats it gains 100 Exp. Points.",
    "EXP_CANDY_S": "A candy full of energy: a Pokemon that eats it gains 800 Exp. Points.",
    "EXP_CANDY_M": "A candy full of energy: a Pokemon that eats it gains 3,000 Exp. Points.",
    "EXP_CANDY_L": "A candy full of energy: a Pokemon that eats it gains 10,000 Exp. Points.",
    "EXP_CANDY_XL": "A candy full of energy: a Pokemon that eats it gains 30,000 Exp. Points.",
    "POKESHI_DOLL": "A little wooden doll carved in a Pokemon's likeness, from Jubilife's Craftworks.",
    "ADAMANT_CRYSTAL": "A crystal that shines with Dialga's power: use it on Dialga to change it to its Origin Forme, and back.",
    "LUSTROUS_GLOBE": "A globe that shines with Palkia's power: use it on Palkia to change it to its Origin Forme, and back.",
    "GRISEOUS_CORE": "A core of Giratina's power: use it on Giratina to change it to its Origin Forme, and back.",
    "AMULET_COIN": "While you have it, battles pay out twice the prize money.",
    "SHINY_CHARM": "A shining charm: shiny Pokemon turn up more often while you have it.",
    "EXP_CHARM": "A charm from Kitakami's Ogre Oustin': while you have it, your Pokemon earn half again as much XP.",
    "MARK_CHARM": "A mysterious and unique charm that increases the chance of finding a Pokemon with a mark.",
    "OVAL_CHARM": "An oval charm: while you have it, the Day Care finds Eggs sooner.",
    "PERMIT": "A permit to visit the Nature Preserve: show it to the pilot at Mistralton's Cargo Service.",
    "EVERSTONE": "Give it to a Pokemon to hold: it won't evolve while it does.",
    "REVEAL_GLASS": "A mirror that shows the truth: it changes Tornadus, Thundurus or Landorus between Incarnate and Therian Forme.",
    "RED_NECTAR": "A flower nectar from Ula'ula Meadow: Oricorio that drinks it dances in the Baile Style (Fire).",
    "YELLOW_NECTAR": "A flower nectar from Melemele Meadow: Oricorio that drinks it dances in the Pom-Pom Style (Electric).",
    "PINK_NECTAR": "A flower nectar from Royal Avenue: Oricorio that drinks it dances in the Pa'u Style (Psychic).",
    "PURPLE_NECTAR": "A flower nectar from Poni Meadow: Oricorio that drinks it dances in the Sensu Style (Ghost).",
    "SCROLL_OF_DARKNESS": "A scroll of the dark's teachings: shown to Kubfu, it evolves into Single Strike Style Urshifu.",
    "SCROLL_OF_WATERS": "A scroll of the waters' teachings: shown to Kubfu, it evolves into Rapid Strike Style Urshifu.",
    "GRACIDEA": "A flower for Shaymin: in the daytime it changes Shaymin to its Sky Forme (use it again to change back).",
    "GOLD_TEETH": "The Safari Zone Warden's lost false teeth. He'll be glad to have them back.",
    "INTRIGUING_STONE": "An odd stone someone in town is keen to see.",
    "POWER_PLANT_PASS": "A pass that unlocks the door of the Kalos Power Plant on Route 13.",
    "HERBA_MYSTICA": "A rare, powerful herb from Paldea's Titan Pokemon.",
    "SLOWPOKE_CUP": "A picnic cup shaped like Slowpoke, from Mr. Saguaro. (G7 12-15)",
    "EXPLORER_KIT": "A bag of tools for digging in the Underground.",
    "ADVENTURE_MAP": "A map from the Survival Area: it points the way to new places.",
    "GALACTIC_KEY": "A key that opens the doors in Team Galactic's building.",
    "MAGMA_EMBLEM": "Team Magma's emblem. It gets you past their guards.",
    "GO_GOGGLES": "Goggles that keep sand out of your eyes in a sandstorm.",
    "MEGA_RING": "A ring with a Key Stone: a Pokemon holding the right Mega Stone can Mega Evolve.",
    "OLD_KEY_STONE": "A rough, uncut Key Stone on a camera strap, from the Decolore captain's singer. It wakes only the Houndoominite, and only on the Decolore Islands.",
    "METEORITE": "A strange rock that fell from space.",
    "NATIONAL_DEX": "The National Pokedex: it now lists Pokemon from every region.",
    "BICYCLE": "A folding bike: get around faster.",
    "MACH_BIKE": "Rydel's fast bike: it climbs muddy slopes and races over cracked floors.",
    "ACRO_BIKE": "Rydel's trick bike: wheelies and bunny hops across stones and along narrow rails.",
    "BIKE_VOUCHER": "Trade it in at the bike shop for a free Bicycle.",
    "COIN_CASE": "A case for Game Corner coins.",
    "CONTEST_PASS": "Lets you enter Pokemon Contests.",
    "DEVON_SCOPE": "A scope that shows Pokemon you can't see.",
    "METEORITE_SHARD": "A glowing shard of an old meteorite. Rayquaza is drawn to its power.",
    "PAIR_OF_TICKETS": "Two tickets to watch the meteor shower at the Mossdeep Space Center.",
    "SILPH_SCOPE": "A scope that shows ghosts for what they really are.",
    "DIPLOMA": "Proof that you completed the Pokedex.",
    "PALDEA_DIPLOMA": "Proof that you caught every Pokemon in the Paldea Pokedex. Signed by Director Clavell.",
    "KITAKAMI_DIPLOMA": "Proof that you caught every Pokemon in the Kitakami Pokedex.",
    "BLUEBERRY_DIPLOMA": "Proof that you caught every Pokemon in the Blueberry Pokedex. Signed by Director Cyrano.",
    "GLIMMERING_CHARM": "A glimmering charm: you get more Tera Shards from Tera Raid Battles while you have it.",
    "DIVE_GEAR": "Gear for diving under deep water.",
    "AQUA_SUIT": "A Team Aqua uniform: it gets you past their guards.",
    "MAGMA_SUIT": "A Team Magma uniform: it gets you past their guards.",
    "AURORA_TICKET": "A ticket for a ship to a faraway island.",
    "EON_TICKET": "A ticket for a ship to the Southern Island.",
    "MYSTIC_TICKET": "A ticket for a ship to Navel Rock.",
    "OLD_SEA_MAP": "An old map of the sea, showing a lonely island.",
    "SS_TICKET": "A ticket for the ship.",
    "DECOLORE_TICKET": "A first-class ticket for the Decolore Queen, the cruise ship to the Decolore Islands.",
    "GOLDEN_SCALCHOP": "Scalchop Island's festival prize: a scalchop of pure gold, for the Scalchop King.",
    "PASS": "A pass for the Magnet Train.",
    "RAINBOW_PASS": "A pass for the ferry between the islands.",
    "TRI_PASS": "A pass for the ferry to the first three islands.",
    "VOLCANO_PASS": "A pass to the volcano.",
    "PINKAN_PERMIT": "Lets you onto Pinkan Island.",
    "OLD_ROD": "An old fishing rod. Fish where there's water.",
    "GOOD_ROD": "A good fishing rod. Fish where there's water.",
    "SUPER_ROD": "The best fishing rod. Fish where there's water.",
    "ITEMFINDER": "It beeps near hidden items.",
    "DOWSING_MACHINE": "Unova's dowsing machine. It reacts to items buried nearby and says how far and which way.",
    "POKE_FLUTE": "Its tune wakes sleeping Pokemon, even big ones blocking the road.",
    "SPRINKLOTAD": "A watering can shaped like a Lotad. Water the Berry plants on Route 7's Berry fields with it.",
    "SQUIRT_BOTTLE": "A watering can that wakes a strange tree.",
    "POKE_NAV": "Hoenn's handy gadget: a map and a phone in one.",
    "SOOT_SACK": "A sack that gathers volcanic ash as you walk through ash-covered grass.",
    "TOWN_MAP": "A map of the region. Use it to see where you are.",
    "JOHTO_MAP": "A map of Johto. Use it to see where you are.",
    "CERULEAN_CAVE_MAP": "A map of the cave near Cerulean City.",
    "MT_SILVER_MAP": "A map of Mt. Silver.",
    "UNOWN_REPORT": "Notes on the Unown you've caught.",
    "POKEBLOCK_KIT": "Make Pokeblocks from Berries.",
    "POKEBLOCK_CASE": "A case for Pokeblocks.",
    "BERRY_POUCH": "A pouch that holds every Berry you have.",
    "WAILMER_DOLL": "A big, cuddly Wailmer doll.",
    "GLASS_ORNAMENT": "A pretty glass ornament.",
    "GS_BALL": "A mysterious Poke Ball. Kurt in Azalea Town wants to see it.",
    "CLEAR_BELL": "A bell that rings with a clear tone. Suicune comes to its sound in the Bell Tower.",
    "RED_SCALE": "A red scale from the Lake of Rage's Gyarados.",
    "SECRET_POTION": "A medicine that cures a sick Pokemon. The lighthouse's Ampharos needs it.",
    "TEA": "A cup of tea for the thirsty guards.",
    "LIFT_KEY": "A key for the lift.",
    "CLIMB_KIT": "A climber's kit for scaling rocky walls. Danny's mountain on Navel Island needs it.",   # (Orange 5.7, 11-17)
    "PICKAXE": "A digger's pickaxe. It breaks small rocks, and maybe a fossil inside.",   # (Orange 5.7: Fukuhara's Nurse Joy, 11-17)
    "SHOWBOAT_PASS": "A pass for the Pokemon Showboat, docked at Kinnow. Board as often as you like.",   # (Orange 5.7, 11-17)
    "SCUBA_GEAR": "Diving gear from Nurse Joy. Where the sea is deep, you can go underwater.",   # (Orange 5.7: Route 58, 11-17)
    "WHIRLPULLER": "A gadget that pulls a whirlpool apart, so you can cross it. A gift on Trovita Island.",   # (Orange 5.7, 11-17)
    # (Orange 5.7's story items, Jordan 12-13: in the Bag as key items; the story still runs on their flags - src/world/orange_items.py)
    "SALVEYO_WEED": "A rare herb a Poliwag brought up from Salveyo Island's river. Brewed as tea, it cures a fever.",
    "FIRE_SPHERE": "The Treasure of Fire Island. It belongs on the shrine's altar on Shamouti Island.",
    "LIGHTNING_SPHERE": "The Treasure of Lightning Island. It belongs on the shrine's altar on Shamouti Island.",
    "ICE_SPHERE": "The Treasure of Ice Island. It belongs on the shrine's altar on Shamouti Island.",
    "MYSTICTICKET": "A ticket from Tracey for the ferry from Hamlin Island to a newly found island.",
    "WINNERS_TROPHY": "The Orange League's Winner's Trophy, for beating Drake at the Pummelo Stadium.",
    "SECRET_KEY": "A key for the locked Gym door.",
    "STORAGE_KEY": "A key to the ship's storage room.",
    "SUITE_KEY": "The key to a lakeside suite at Valor Lakefront. Its owner must be looking for it.",   # (Sinnoh S4, 11-24)
    "OLD_CHARM": "A charm from Cynthia's grandmother, carved from a Pokemon's fang. It must be taken to the Elder in Celestic Town.",   # (Sinnoh, 11-24)
    "WORKS_KEY": "A key that opens the Valley Windworks. Team Galactic's grunts were carrying it.",   # (Sinnoh, 11-24)
    "POKEWALKER": "Send a Pokemon on a Stroll: your steps earn watts for its Poke Radar and Dowsing, and it comes home stronger.",   # (HGSS; 12-14)
    "SEAL_CASE": "A case for Seals. Stick them on a Pokemon's Ball Capsule, and they burst out as it's sent into battle.",   # (HGSS, Moomoo Farm's twin; 12-14)
    "BERRY_POTS": "Four little pots for growing Berries wherever you go. Water them with the Squirt Bottle.",   # (HGSS, Floria; 12-13)
    "SPRAYDUCK": "A watering can shaped like a Psyduck. It waters the soil where Berries are planted.",   # (Sinnoh, Platinum's Floaroma flower shop; 11-24)
    "RM_1_KEY": "A key to cabin 1.", "RM_2_KEY": "A key to cabin 2.", "RM_4_KEY": "A key to cabin 4.", "RM_6_KEY": "A key to cabin 6.",
    "MACHINE_PART": "A part stolen from the Power Plant.",
    "SCANNER": "A scanner lost in the Abandoned Ship.",
    "LOST_ITEM": "Something a girl lost. She'll be glad to get it back.",
    "OAKS_PARCEL": "A parcel for Professor Oak.",
    "PARCEL": "A parcel Barry's mom asked you to take to Barry. It's quite light.",   # (Sinnoh, Platinum's opening; 11-29)
    "MYSTERY_EGG": "An Egg. Keep it with you and it'll hatch.",
    "ICE_MELTER": "Melts thick ice in your way.",
    "ROCK_SMASHER": "Breaks rocks in your way.",
    "SNAG_MACHINE": "Lets you snatch Shadow Pokemon from other trainers.",
    "GEAR": "A big gear from the windmill that powers Pyrite Colosseum.",   # (Colosseum: Silva hid it at the Construction Lot)
    "JAIL_KEY": "The key to the cells in Pyrite's police station.",
    "EIN_FILE_H": "One of Cipher scientist Ein's files: notes on Shadow Pokemon and their Hyper Mode.",
    "EIN_FILE_S": "One of Cipher scientist Ein's files: notes on how Shadow Pokemon are snagged.",
    "EIN_FILE_P": "One of Cipher scientist Ein's files: notes on how a Shadow Pokemon's heart is purified.",
    "EIN_FILE_C": "One of Cipher scientist Ein's files: notes on Cipher and its Shadow Pokemon factory.",
    "TIME_FLUTE": "Vander's flute. Its song can open one Shadow Pokemon's heart at once - it can be played only once.",   # (Colosseum: Mt. Battle, after Dakim)
    "F_DISK": "A disk Dakim dropped at Mt. Battle. It's marked F.",   # (Colosseum: it moves a floating platform in The Under)
    "EIN_FILE_F": "One of Cipher scientist Ein's files: notes on Cipher's admins and their Shadow Pokemon.",
    "HONOR_OF_KALOS": "A medal shaped like the Kalos region, given to those who saved it from Team Flare.",   # (X: the parade, Kalos batch 12)
    "XY_ELEVATOR_KEY": "The key to the lift in Lysandre Labs, under Lysandre Cafe.",   # (X: from Mable, Kalos batch 10)
    "TMV_PASS": "A pass for the TMV high-speed train between Lumiose City and Kiloude City.",   # (X: from Sycamore, Kalos batch 13)
    "VS_RECORDER": "A device that records battles. A thank-you from a fan of the Champion.",   # (X: Kiloude City)
    "DNA_SPLICERS": "A splicer that fuses Kyurem with Reshiram or Zekrom - and splits them again.",   # (X: Kiloude City)
    "LOOKER_TICKET": "A ticket Looker hid in Lumiose City, to test his new assistant.",   # (X: the Looker Bureau, Kalos batch 13)
    "ELEVATOR_KEY": "The key to the Pyrite Building's giant lift down to The Under.",   # (Colosseum: lifted off Miror B.'s peon Reath in the jail)
    "POWER_UP_PART": "A part the Kids Grid needs to get their network running again.",
    "R_DISK": "A disk marked R. In The Under's floating platform, it sends the platform right.",
    "U_DISK": "A disk marked U. In The Under's floating platform, it sends the platform up.",
    "SUBWAY_KEY": "The key that starts The Under's old subway train.",
    "MAINGATE_KEY": "The key to the Shadow Pokemon Lab's main gate.",
    "LAB_CARD_KEY": "A card key that works the Shadow Pokemon Lab's lift.",
    "MYTHICAL_PECHA_BERRY": "A peach-pink berry that glows faintly, sent from Kitakami. It smells like Peachy's mochi.",   # (Scarlet's epilogue, Mochi Mayhem: Paldea D5-A)
    "DOWN_ST_KEY": "The key to the Shadow Pokemon Lab's lift down to its lowest floor.",
    "DATA_ROM": "Ein's Data ROM. Someone like Nett could read what's on it.",
    "MACHINE_PART": "The last part Professor Krane's Purify Chamber needs. From Gateon's Parts Shop.",
    "ID_CARD": "A Cipher ID Card. The Cipher Lab's lift reads it.",
    "MIROR_RADAR": "Miror B.'s radar. Use it to see which Poke Spot he's dancing at, with the Shadow Pokemon you missed.",
    "XD_DATA_ROM": "Professor Krane's research data, for Nett at ONBS in Pyrite.",
    "MUSIC_DISC": "A disc of cheerful music. Phenac's mayor's secretary wanted some.",
    "GONZAPS_KEY": "Gonzap's key to a locked box in the Snagem Hideout.",
    "BLUE_KEY": "A blue key from Cipher Admin Venus. One of four that open Realgam Tower's giant door.",
    "YELLOW_KEY": "A yellow key from Cipher Admin Ein. One of four that open Realgam Tower's giant door.",
    "RED_KEY": "A red key from Cipher Admin Miror B. One of four that open Realgam Tower's giant door.",
    "GREEN_KEY": "A green key from Cipher Admin Dakim. One of four that open Realgam Tower's giant door.",
    "SYSTEM_LEVER": "A heavy lever marked 'SYSTEM'. It fits the power panel in the Cipher Key Lair's Control Room.",
    "D_DISK": "A disk Gonzap kept hidden. Slot it into the floating platform in The Under and it goes down - deep down.",
    "POKE_SNACK": "A crunchy treat wild Pokemon love. Leave some on a Poke Spot's tray and see who comes to eat.",
    "SMALL_TABLET": "A small stone tablet with old writing on it, found by Beluh. With it, Agate's Relic Stone can open a Shadow Pokemon's heart.",
    "BONSLY_CARD": "The Bonsly Card from the girl at ONBS. Show it at Realgam Tower's Battle Bingo to play the Special card.",
    "CRY_ANALYZER": "Dr. Kaminko's Cry Analyzer: pointed at a Pokemon stuck in a translator, it asks a quiz about it. Answer right to free it.",
    "VOICE_CASE": "Dr. Kaminko's Voice Case: a recorded cry that frees a Pokemon stuck in one of his Pokemon Translators.",
    "BATTLE_CD_01": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_02": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_03": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_04": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_05": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_06": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_07": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_08": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_09": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_10": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_11": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_12": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_13": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_14": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_15": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_16": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_17": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_18": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_19": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_20": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_21": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_22": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_23": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_24": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_25": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_26": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_27": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_28": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_29": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_30": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_31": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_32": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_33": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_34": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_35": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_36": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_37": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_38": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_39": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_40": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_41": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_42": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_43": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_44": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_45": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_46": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_47": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_48": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_49": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "BATTLE_CD_50": "A Battle CD: a puzzle battle with a lent team. Play it on the Pokemon HQ Lab's Battle CD player.",
    "TIDAL_BELL": "A bell that rings like the tide.",
    "RUBY": "A gem as red as fire.", "SAPPHIRE": "A gem as blue as the sea.",
    "FIRE_TREASURE": "The Fire Island's sacred treasure.",
    "ICE_TREASURE": "The Ice Island's sacred treasure.",
    "LIGHTNING_TREASURE": "The Lightning Island's sacred treasure.",
    "EON_FLUTE": "Play it to soar through the sky on Latios or Latias.",
}


def describe_extra(game, item):
    """Text for the items no table above covers: Mega Stones, evolution items, fossils."""
    if game is None:
        return ""
    from src.pokemon import forms
    for pid, entries in (getattr(game.assets, "mega_forms", None) or _mega_forms(game)).items():
        for e in entries:
            if e.get("item") == item:
                return f"A Mega Stone. With a Key Stone, {str(e.get('name', '')).title().replace('Mega ', '')} can Mega Evolve in battle."
    evo = game.loader.evolution_map.get("EVOLUTION_ITEMS", {}).get(item)
    if evo:
        names = sorted({str(k).split("_")[0].title() for k in evo})
        return "Makes some Pokemon evolve: " + ", ".join(names[:5]) + ("..." if len(names) > 5 else ".")
    if str(item).endswith("_FOSSIL") or str(item).startswith("FOSSILIZED_") or item == "OLD_AMBER":
        return "A fossil. A lab can bring back the Pokemon inside it."
    from src.pokemon import poffin, contest
    if item in contest.POKEBLOCKS:
        return f"A Pokeblock: feed it to a Pokemon to raise its {str(contest.POKEBLOCKS[item]).title()} condition for Contests."
    if item in contest.ALL_POKEBLOCKS:   # (ORAS's "+" and Rainbow blocks - Hoenn G9 part 4)
        which = "all five conditions" if contest.ALL_POKEBLOCKS[item] == "ALL" else f"its {contest.ALL_POKEBLOCKS[item].title()} condition"
        return f"A {'fine ' if item.endswith('_PLUS') else ''}Pokeblock: feed it to a Pokemon to raise {which} for Contests."
    if item in poffin.BERRIES:
        return f"A Berry ({poffin.berry_label(item)}). Plant it, or make it into Pokeblocks and Poffins."
    return ""


def _mega_forms(game):
    cache = getattr(game, "_mega_forms_cache", None)
    if cache is None:
        import json, os
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "mega_forms.json"), encoding="utf-8") as f:
                cache = json.load(f)
        except OSError:
            cache = {}
        game._mega_forms_cache = cache
    return cache

# (Sinnoh G11, 12-14: Ramanas Park's shards and slates, Brilliant Diamond / Shining Pearl's; src/world/ramanas.py)
STORY_TEXT.update({
    "MYSTERIOUS_SHARD_S": "A small, strange shard. The clerk at Ramanas Park trades a slate for three of them.",
    "MYSTERIOUS_SHARD_L": "A large, strange shard. The clerk at Ramanas Park trades a slate for one.",
    **{b: "A rare Berry, seldom seen in Sinnoh." for b in ("CUSTAP_BERRY", "ENIGMA_BERRY", "MICLE_BERRY", "JABOCA_BERRY", "ROWAP_BERRY")
       if b not in BERRY_TEXT},
    **{f"{k}_SLATE": f"An old stone slate. Set on the pedestal in Ramanas Park's {k.title()} Room, it calls a legendary Pokemon."
       for k in ("DISCOVERY", "KANTO", "JOHTO", "SOUL", "RAINBOW", "SQUALL", "OCEANIC", "TECTONIC", "STRATOSPHERIC", "GENOME", "DISTORTION")},
})


# Picnic Items (Paldea G9, 12-15): Scarlet's sandwich ingredients and the five Herba Mystica, with Bulbapedia's prices
# (src/world/paldea_sandwich.py; assets/data/paldea_sandwich.json).
MORE_ITEMS.update(__import__("src.world.paldea_sandwich", fromlist=["item_table"]).item_table())
