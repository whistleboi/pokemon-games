"""Blueberry Academy's League Club (The Indigo Disk, D3-B 12-10; Jordan's pick: Blueberry Quests earn BP, BP buys the Club
Room's upgrades that change play; the cosmetic ones are shut and on Paldea's final-pass list). A region hook:
    {"world": "blueberry_club", "club_pc": true}   the Club Room's computer: send BP to the Science Club for a biome's
                                                   upgrade - the Pokemon IGN's Blueberry Pokedex lists "once environment
                                                   is upgraded" come to that biome (dlc_area_data.json "upgrades": flag
                                                   pd_bb_up_<biome>, src/world/version_pools.py); a cave's upgrade comes
                                                   with the biome over it (paldea_rom_tools/terarium_wild.py)
    {"world": "blueberry_club", "bp_shop": key}    a BP counter (battle_points.SHOPS: the School Store's "sv_blueberry")
The invited trainers and the tutors (TM sellers) come with the story part that opens the Club Room to you."""
UPGRADES = [   # (flag, name, BP) - the price is ours until checked against Scarlet's (Paldea's final-pass list)
    ("pd_bb_up_savanna_biome", "Savanna Biome", 200),
    ("pd_bb_up_coastal_biome", "Coastal Biome", 200),
    ("pd_bb_up_canyon_biome", "Canyon Biome", 200),
    ("pd_bb_up_polar_biome", "Polar Biome", 200),
]


def condition(story, arg):
    return False


def event(state, ev, lines, show):
    game = state.game
    if ev.get("bp_shop"):
        from src.states.game_corner import BPShopState
        return game.change_state(BPShopState(game, state, ev["bp_shop"]))
    if ev.get("club_pc"):
        return _club_pc(state, show)
    if lines:
        show(lines)


def buy(story, flag):
    """Spend the BP for one upgrade. Returns a line to show."""
    from src.world import battle_points as bpl
    name, cost = next((n, c) for f, n, c in UPGRADES if f == flag)
    if story.story_flags.get(flag):
        return f"The {name} has had its upgrade already."
    if bpl.bp(story) < cost:
        return f"The {name}'s upgrade needs {cost} BP. You have {bpl.bp(story)}."
    bpl.add_bp(story, -cost)
    story.story_flags[flag] = True
    return f"You sent {cost} BP to the Science Club. New Pokemon will come to the {name}! You have {bpl.bp(story)} BP left."


def _club_pc(state, show):
    from src.world import battle_points as bpl
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    rows = []
    for flag, name, cost in UPGRADES:
        done = story.story_flags.get(flag)
        rows.append((f"{name}: new Pokemon - {'done' if done else str(cost) + ' BP'}", flag))

    def chose(flag):
        game.change_state(state)
        if flag is None:
            return show(["(You log off the club's computer.)"])
        show([buy(story, flag)])
    game.change_state(PickListState(game, state, f"LEAGUE CLUB - {bpl.bp(story)} BP", rows, chose))
