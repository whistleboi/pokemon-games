"""The Synchro Machine (Paldea gap G11, 12-15; Bulbapedia's "Synchro Machine"): a prototype Key Item from Synclaire in the
Terarium's Central Plaza, after The Indigo Disk (here: once Terapagos is caught, pd_ud_done) and her trial test. Used from
the Bag it syncs you with your lead Pokemon - you walk the Terarium as it (its follower sheet drawn where you'd be, no
Pokemon behind you); use it again to come back. It only works in the Terarium (the plaza, the four biomes and the two
caves); leave it and you're yourself again.

Synced, you get about as that Pokemon does (12-15, Jordan's sign-off 8), not on your ride (paldea_rides.has and hms ask
skill() here):
    run     Shift: as fast as your ride's Dash
    swim    a Water type, or one that knows Surf: in and out of the water (the others stay ashore)
    jump    a low steep face, up or down
    glide   a Flying type, or one that Levitates: off a steep face of any height, and (Space) over what bars the way, OVER
            tiles at most
    battle  the LET'S GO button (src/world/lets_go.py): you dash at the nearest wild Pokemon you can beat, one round, and
            back; touch one and it's a battle as ever
Ours: the numbers, and which Pokemon swim and fly. Scarlet's ball to push about isn't built.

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


def lead(story):
    """The Pokemon you're synced with, or None: the first of your team that can go on."""
    if not (getattr(story, "story_flags", None) or {}).get(FLAG) or _area(story) not in TERARIUM:
        return None
    team = [p for p in (story.player_team or []) if p]
    return next((p for p in team if p.current_hp > 0), team[0] if team else None)


# (those that Levitate, by number)
FLOATS = {92, 93, 109, 110, 200, 201, 329, 330, 337, 338, 343, 344, 355, 358, 380, 381, 433, 436, 437, 480, 481, 482, 487, 488, 602,
          603, 604, 615, 635, 738}


def swims(p):
    return "WATER" in (p.types or ()) or "SURF" in [str(m).upper() for m in (getattr(p, "moves", None) or ())]


def flies(p):
    return "FLYING" in (p.types or ()) or int(getattr(p, "id", 0) or 0) in FLOATS


def skill(p, name):
    """Can p, the Pokemon you're synced with, do what the ride calls dash, swim, jump, glide, climb, fly?"""
    return {"dash": True, "jump": True, "swim": swims(p), "glide": flies(p), "fly": flies(p)}.get(name, False)


def toggle(story, wet=False):
    """The Bag's Use: sync or unsync. Returns the line to show. wet: you're out on the water."""
    if _area(story) not in TERARIUM:
        return "The Synchro Machine only works inside the Terarium."
    if wet:
        return "Not out on the water! Come ashore first."
    team = [p for p in (story.player_team or []) if p and p.current_hp > 0]
    if story.story_flags.get(FLAG):
        story.story_flags.pop(FLAG, None)
        return "You took off the Synchro Machine. You're yourself again!"
    if not team:
        return "There's no Pokemon to sync with."
    story.story_flags[FLAG] = True
    p = team[0]
    can = ["run"] + (["swim"] if swims(p) else []) + (["glide"] if flies(p) else [])
    from src.minigames.base import name_of
    return "Synchro start! You're %s now: you can %s, and battle with LET'S GO. Use the machine again to come back." % (
        name_of(p), " and ".join(can) if len(can) < 3 else "run, swim and glide")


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
