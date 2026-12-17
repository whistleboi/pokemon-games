"""Armorite Ore (Galar canon gap G13, batch 1, 12-15 - Bulbapedia's "Armorite Ore").

- Where it comes from: Max Raids on the Isle of Armor (1-3 a won raid - ours), Digging Ma on the Training Lowlands
  (500 W a dig, a handful of ore - ours: the page names her, not her rates), Snowslide Slope's Watt Trader (a highlight,
  1,980 W), the Cram-o-matic's input (three of them: a PP Up).
- What it's for: the Master Dojo student who teaches the Isle's new moves (five ore each - here the move's TM, as tutors
  sell their TMs, 11-19; the five with no TM in the game are left out); Digging Pa on the Training Lowlands (seven ore:
  he digs up Watts - how many is ours); the Workout Sea woman who resets one Pokemon's EVs for ten.
Map event: {"world": "galar_armorite", "who": "tutor" | "pa" | "ma" | "evs"}.
"""
import random

ORE = "ARMORITE_ORE"
TUTOR_ORE, PA_ORE, EV_ORE = 5, 7, 10
MA_PRICE = 500   # (W)
TUTOR_MOVES = ("GRASSY-GLIDE", "BURNING-JEALOUSY", "FLIP-TURN", "DUAL-WINGBEAT", "POLTERGEIST", "LASH-OUT",
               "SCALE-SHOT", "MISTY-EXPLOSION", "TRIPLE-AXEL", "COACHING", "SCORCHING-SANDS", "EXPANDING-FORCE",
               "SKITTER-SMACK", "METEOR-BEAM", "STEEL-ROLLER", "SHELL-SIDE-ARM", "RISING-VOLTAGE", "TERRAIN-PULSE",
               "CORROSIVE-GAS")
ISLE_AREAS = ("ISLE_OF_ARMOR", "ISLE_OF_ARMOR_NORTH")
RAID_ORE = (1, 3)
PA_WATTS = (1000, 3000)   # (ours)
MA_HAUL = {1: 40, 2: 30, 3: 20, 5: 10}   # (ours)


def have(story):
    return int(story.inventory.get(ORE, 0) or 0)


def _take(story, n):
    if have(story) < n:
        return False
    story.inventory[ORE] = have(story) - n
    if not story.inventory[ORE]:
        story.inventory.pop(ORE, None)
    return True


def tutor_stock(game):
    """[(TM key, move)] the student teaches (those with a TM here)."""
    from src.world import galar_watts
    return [(k, m) for m in TUTOR_MOVES for k in [galar_watts._tm_of(game, m)] if k]


def raid_ore(story, rng=random):
    """A won Max Raid on the Isle: Armorite Ore. Returns the lines."""
    if story.current_area_key not in ISLE_AREAS and not str(story.current_area_key).startswith("ISLE_SEA"):
        return []
    n = rng.randint(*RAID_ORE)
    story.add_item(ORE, n)
    return ["You found %d Armorite Ore in the den!" % n]


def pa_dig(story, rng=random):
    from src.world import galar_watts
    if not _take(story, PA_ORE):
        return None
    n = rng.randint(*PA_WATTS) // 10 * 10
    galar_watts.add(story, n)
    return n


def ma_dig(story, rng=random):
    from src.world import galar_watts
    if not galar_watts.spend(story, MA_PRICE):
        return None
    n = rng.choices(list(MA_HAUL), weights=list(MA_HAUL.values()))[0]
    story.add_item(ORE, n)
    return n


def reset_evs(story, p):
    if not _take(story, EV_ORE):
        return False
    p.evs = {}
    return True


def event(state_, ev, lines, show):
    from src.world import galar_jobs, galar_watts
    game = state_.game
    story = game.story_manager
    who = ev.get("who")
    say = lambda ls: galar_jobs._say(state_, ls)
    if who == "tutor":
        from src.world import hms
        inv = story.inventory
        rows = [("%s (%s)  %d ORE" % (m.replace("-", " "), k, TUTOR_ORE), k) for k, m in tutor_stock(game) if not inv.get(k)]
        if not rows:
            return show(["Student: You've learned every move I know! Hoo hoo, as the Master says."])

        def chose(k):
            if k is None:
                return
            if not _take(story, TUTOR_ORE):
                return say(["Student: Five Armorite Ore a move, I'm afraid. (You have %d.)" % have(story)])
            story.add_item(k, 1)
            story.story_flags["gl_armorite_tm"] = True   # (the Journal's page: J14)
            say(["Student: Here - %s! Teach it to whoever you like." % hms.item_name(k)])
        galar_jobs._pick(state_, "ARMORITE ORE: %d" % have(story), rows, chose,
                         list(lines or []) or ["Student: Bring me Armorite Ore and I'll teach you the Dojo's newest moves!"])
        return True
    if who == "pa":
        def chose(v):
            if v != "dig":
                return
            n = pa_dig(story)
            say(["Digging Pa: Seven Armorite Ore? Not enough, that! (You have %d.)" % have(story)] if n is None else
                ["Digging Pa: Right then... *dig dig dig*... Ha! Look at that - %s W!" % format(n, ",")])
        galar_jobs._pick(state_, "DIGGING PA", [("DIG (%d ORE)" % PA_ORE, "dig"), ("NO THANKS", None)], chose,
                         list(lines or []) or ["Digging Pa: Give us seven Armorite Ore and I'll dig you up some Watts!"])
        return True
    if who == "ma":
        def chose(v):
            if v != "dig":
                return
            if not story.has_room(ORE):
                return say(["Digging Ma: Your Bag can't hold any more Armorite Ore, love! Go and use some first."])
            n = ma_dig(story)
            say(["Digging Ma: 500 W, love. You've only got %s W." % format(galar_watts.watts(story), ",")] if n is None else
                ["Digging Ma: *dig dig*... There we are - %d Armorite Ore!" % n])
        galar_jobs._pick(state_, "DIGGING MA", [("DIG (%d W)" % MA_PRICE, "dig"), ("NO THANKS", None)], chose,
                         list(lines or []) or ["Digging Ma: For 500 Watts I'll dig you up some Armorite Ore!"])
        return True
    if who == "evs":
        party = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]

        def chose(i):
            if i is None:
                return
            p = party[i]
            if not reset_evs(story, p):
                return say(["Woman: Ten Armorite Ore, dear. (You have %d.)" % have(story)])
            say(["Woman: There! %s's training is a clean slate now." % p.display_name])
        galar_jobs._pick(state_, "RESET EVs (%d ORE)" % EV_ORE, [(p.display_name, i) for i, p in enumerate(party)], chose,
                         list(lines or []) or ["Woman: Ten Armorite Ore and I'll wipe away all a Pokemon's training!"])
        return True
    return False
