"""Dynamax in full (Galar canon gap G12, batch 1, 12-15 - Bulbapedia's "Dynamax", "Dynamax Candy", "Max Mushrooms").

- Dynamax Level 0-10 on every Pokemon (Pokemon.dynamax_level, saved): Dynamaxed it has +50% HP, +5% a level, up to
  double at 10 (Pokemon.get_max_hp). Trainers' and raids' Pokemon Dynamax at 10 (twice their HP, as before).
- Dynamax Candy: +1 Dynamax Level, from the Bag; every won Max Raid gives some (src/pokemon/dynamax.raid_candy).
- Max Soup: Honey cooks it in the Master Dojo's kitchen once the Isle's own Max Soup is made (gl_ioa_soup): three Max
  Mushrooms for a Pokemon that can Gigantamax gives it the Gigantamax Factor - or takes it away if it has it; Urshifu's
  also takes a Max Honey. (Before G12 the Bag cooked it anywhere.)
Map event: {"world": "galar_dynamax", "kitchen": true} (Honey).
"""
from src.pokemon import items as itemlib

MUSHROOMS = "MAX_MUSHROOMS"
HONEY_ITEM = "MAX_HONEY"
URSHIFU = 892


def _species(game, p):
    s = int(getattr(p, "id", 0) or 0)
    if s > 1025:
        s = int((game.loader.area_data.get("FORM_MAP", {}).get(str(s)) or {}).get("id") or s)
    return s


def cook(game, p):
    """(worked, lines): Max Soup for p - the Gigantamax Factor given, or taken away."""
    story = game.story_manager
    inv = story.inventory
    who = p.display_name
    sp = _species(game, p)
    if sp not in itemlib.MAX_SOUP_SPECIES:
        return False, ["Honey: Oh, dear... %s can't Gigantamax. The soup wouldn't do a thing!" % who]
    need = {MUSHROOMS: itemlib.MAX_SOUP_MUSHROOMS}
    if sp == URSHIFU:
        need[HONEY_ITEM] = 1
    short = [k for k, n in need.items() if int(inv.get(k, 0) or 0) < n]
    if short:
        return False, ["Honey: Max Soup takes three Max Mushrooms%s, dear. Do come back when you have them!"
                       % (" and a Max Honey for Urshifu" if sp == URSHIFU else "")]
    for k, n in need.items():
        inv[k] = int(inv.get(k, 0)) - n
    had = bool(getattr(p, "gmax_factor", False))
    p.gmax_factor = not had
    return True, ["Honey: One Max Soup, coming right up!",
                  ("%s drank the Max Soup! It can't Gigantamax any more." if had else
                   "%s drank the Max Soup! It can Gigantamax now!") % who]


def event(state_, ev, lines, show):
    from src.world import galar_jobs
    game = state_.game
    party = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    hello = list(lines or []) or ["Honey: Fancy a bowl of Max Soup, dear? Three Max Mushrooms, and whoever drinks it can"
                                  " Gigantamax - or stop, if they already could!"]
    rows = [("%s  Lv. %d%s" % (p.display_name, p.level, "  (G-Max)" if getattr(p, "gmax_factor", False) else ""), i)
            for i, p in enumerate(party)]

    def chose(i):
        if i is None:
            return
        galar_jobs._say(state_, cook(game, party[i])[1])
    galar_jobs._pick(state_, "MAX SOUP", rows, chose, hello)
    return True


# ---- The Dynamax Crystals (batch 2, 12-15 - Bulbapedia's "Dynamax Crystal"): used from the Bag at the Watchtower Lair
# (the den by the Watchtower Ruins, in the southern Wild Area), the den holds that crystal's Dynamax Pokemon until
# midnight or until it's caught. Shield's twelve crystals were online gifts; here the Rotomi's MYSTERY GIFT row hands
# one a day, in Bulbapedia's order, once you're Champion (our stand-in for the online gift). Raids at 5 stars (ours).
CRYSTALS = (("AND458", "782"), ("AND15", "246"), ("AND337", "823-gmax"), ("AND603", "875"), ("AND390", "874"),
            ("SGR6879", "879-gmax"), ("SGR6859", "851-gmax"), ("SGR6913", ("841-gmax", "842-gmax")),
            ("SGR7348", "844-gmax"), ("SGR7121", "884-gmax"), ("SGR6746", "25-gmax"), ("SGR7194", "133-gmax"))
CRYSTAL_ITEM = "DYNAMAX_CRYSTAL_"
CRYSTAL_AREA = "WILD_AREA"   # (the Watchtower Lair: the southern Wild Area's den)
CRYSTAL_STAR = 5
CRYSTAL_FLAG = "gl_crystal_raid"   # {"pick", "day"}: today's crystal raid at the Watchtower Lair
GIFT_FLAG = "gl_crystal_gift"      # {"n": crystals given, "day": the last day one was}
import datetime as _dt
TODAY = _dt.date.today   # (patchable in checks)


def crystal_key(code):
    return CRYSTAL_ITEM + code


def crystal_name(code):
    return "★" + code[:3].title() + code[3:]


def crystal_pick(story, code):
    pick = dict(CRYSTALS)[code]
    if isinstance(pick, tuple):   # (Flapple on Sword, Appletun on Shield)
        from src.world import version_pools
        pick = pick[0] if version_pools.side(story) == "SWORD" else pick[1]
    return pick


def crystal_raid(story):
    """(star, pick) of today's crystal raid at the Watchtower Lair, or None."""
    r = story.story_flags.get(CRYSTAL_FLAG)
    if not isinstance(r, dict) or r.get("day") != TODAY().isoformat() or story.current_area_key != CRYSTAL_AREA:
        return None
    return CRYSTAL_STAR, r["pick"]


def crystal_done(story):
    """The crystal's Pokemon caught (or the raid fought): the den is its own again."""
    story.story_flags.pop(CRYSTAL_FLAG, None)


def use_crystal(game, code):
    """(worked, lines): a Dynamax Crystal used from the Bag."""
    story = game.story_manager
    if story.current_area_key != CRYSTAL_AREA or str(story.get_current_region()).upper() != "GALAR":
        return False, ["The Dynamax Crystal can only be used at the Watchtower Lair, by the Watchtower Ruins."]
    pick = crystal_pick(story, code)
    story.story_flags[CRYSTAL_FLAG] = {"pick": pick, "day": TODAY().isoformat()}
    walk = getattr(game, "dungeon_state", None)   # (the den's next raid: the crystal's)
    if walk is not None:
        walk._raid_next = None
        walk.__dict__.pop("_raid_rolls", None)
    return True, ["You held up the %s... The Watchtower Lair glows red!" % crystal_name(code),
                  "A Dynamax Pokemon is waiting in the den until midnight."]


def use_item(bag, back_to_bag, key=None):
    key = key or getattr(bag, "_world_item_key", None) or ""
    back_to_bag(use_crystal(bag.game, key[len(CRYSTAL_ITEM):])[1])


def gift_rows(story):
    s = story.story_flags.get(GIFT_FLAG) or {}
    if not story.story_flags.get("beat_galar_champion") or int(s.get("n", 0)) >= len(CRYSTALS):
        return []
    return [("MYSTERY GIFT", "mystery_gift")]


def gift(story):
    """The day's Mystery Gift: the next Dynamax Crystal (one a day). Returns the lines."""
    s = dict(story.story_flags.get(GIFT_FLAG) or {"n": 0})
    today = TODAY().isoformat()
    n = int(s.get("n", 0))
    if n >= len(CRYSTALS):
        return ["Rotomi: You've got every gift there is!"]
    if s.get("day") == today:
        return ["Rotomi: Today's gift's already yours. Another one tomorrow!"]
    code = CRYSTALS[n][0]
    story.add_item(crystal_key(code), 1)
    story.story_flags[GIFT_FLAG] = {"n": n + 1, "day": today}
    return ["Rotomi: A Mystery Gift came through! It's a Dynamax Crystal: %s!" % crystal_name(code),
            "Use it at the Watchtower Lair, by the Watchtower Ruins in the Wild Area."]


# ---- Max Mushrooms regrow (Bulbapedia: a single cluster spawns in one of these after three Max Raid Battles):
# every third won Max Raid (once Mustard's trial has shown you them), a cluster grows in one of those four places and
# goes straight into the Bag (ours: they aren't separate pick-up spots on our maps).
RAIDS_FLAG = "gl_mush_raids"
MUSH_FLAG = "gl_mush_ready"
MUSH_SPOTS = ("Courageous Cavern", "Brawlers' Cave", "Forest of Focus", "Warm-Up Tunnel")


def raid_won(story):
    """After a won Max Raid: count it; every third, a Max Mushroom cluster grows. Returns lines (or []). (In the Wild Area
    a Gigantamix too, now and then: G15 - src/world/galar_curry.py.)"""
    from src.world import galar_curry
    mix = galar_curry.raid_gigantamix(story)
    if not story.story_flags.get("gl_ioa_mushrooms"):
        return mix
    n = int(story.story_flags.get(RAIDS_FLAG, 0) or 0) + 1
    story.story_flags[RAIDS_FLAG] = n % 3
    if n % 3:
        return mix
    import random as _r
    story.add_item(MUSHROOMS, 1)
    return mix + ["A Max Mushroom cluster has grown in the %s... you picked it on your way!" % _r.choice(MUSH_SPOTS)]
