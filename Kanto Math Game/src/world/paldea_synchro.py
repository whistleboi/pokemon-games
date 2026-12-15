"""The Synchro Machine (Paldea gap G11, 12-15; Bulbapedia's "Synchro Machine"): a prototype Key Item from Synclaire in the
Terarium's Central Plaza, after The Indigo Disk (here: once Terapagos is caught, pd_ud_done) and her trial test. Used from
the Bag it syncs you with your lead Pokemon - you walk the Terarium as it (its follower sheet drawn where you'd be, no
Pokemon behind you); use it again to come back. It only works in the Terarium (the plaza, the four biomes and the two
caves); leave it and you're yourself again.

Ours: Scarlet's synced Auto Battles, flight, swimming and the ball to push are left out (on the final-pass list) - synced,
you walk and battle as ever, only as your Pokemon.

    {"world": "paldea_synchro"}   Synclaire: the trial and the machine (EVENT_HANDLES: none)"""
EVENT_HANDLES = ()
ITEM = "SYNCHRO_MACHINE"
FLAG = "pd_synchro_on"
GOT = "pd_synchro_got"
TERARIUM = {"TERARIUM_CENTRAL_PLAZA", "SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME",
            "CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH"}


def _area(story):
    return str(getattr(story, "current_area_key", "") or "")


def on(state):
    """Synced now (drawn as your lead, nobody behind you)?"""
    story = state.game.story_manager
    if not story.story_flags.get(FLAG):
        return False
    if _area(story) not in TERARIUM:
        story.story_flags.pop(FLAG, None)   # (out of the Terarium: you're yourself again)
        return False
    return True


def toggle(story):
    """The Bag's Use: sync or unsync. Returns the line to show."""
    if _area(story) not in TERARIUM:
        return "The Synchro Machine only works inside the Terarium."
    team = [p for p in (story.player_team or []) if p and p.current_hp > 0]
    if story.story_flags.get(FLAG):
        story.story_flags.pop(FLAG, None)
        return "You took off the Synchro Machine. You're yourself again!"
    if not team:
        return "There's no Pokemon to sync with."
    story.story_flags[FLAG] = True
    return "Synchro start! You're seeing the Terarium as %s now. Use the machine again to come back." % team[0].name


def event(state, ev, lines, show):
    story = state.game.story_manager
    if story.story_flags.get(GOT):
        return show(["Synclaire: How's the Synchro Machine? Use it from your Bag anywhere in the Terarium!"])
    story.story_flags[GOT] = True
    story.add_item(ITEM, 1)
    return show(list(lines or []) + [
        "Synclaire: I'm Synclaire, from the Science Club. This is my Synchro Machine - it lets you become one with your Pokemon!",
        "Synclaire: It's a prototype, so I need a tester. ...Trial test: you put it on, you sync, you walk around. Easy!",
        "(You put the machine on. For a moment you see the plaza from very low down... then you're back.)",
        "Synclaire: It works! Keep it - test it as much as you like. It only works inside the Terarium, though.",
        "You got the Synchro Machine!"])
