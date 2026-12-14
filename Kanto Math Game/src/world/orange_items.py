"""Orange 5.7's story items in the Bag (Jordan 12-13): the Salveyo Weed, the three spheres, the MysticTicket and the
Winner's Trophy are key items you can see, as in 5.7. The story still runs on their flags (set by the events and
scenes in orange_area_data.json / town_maps.json): this keeps the Bag in step with those flags, so old saves get
them too. Called when the Bag opens (bag.py), so the Bag shows them whatever set the flag.

FLAG_ITEMS: item -> (the flag that gives it, the flag that takes it away again or None).
"""

SPHERES_SET = "shamouti_sphere_set"   # (the Ice Sphere set on the altar: all three stay at the shrine)

FLAG_ITEMS = {
    "SALVEYO_WEED": ("got_salveyo_weed", "orange_tracey_healed"),   # (Misty brews it into Tracey's tea)
    "FIRE_SPHERE": ("shamouti_fire_sphere", SPHERES_SET),
    "LIGHTNING_SPHERE": ("shamouti_lightning_sphere", SPHERES_SET),
    "ICE_SPHERE": ("shamouti_ice_sphere", SPHERES_SET),
    "MYSTICTICKET": ("orange_mystic_ticket", None),
    "WINNERS_TROPHY": ("beat_orange_champion", None),
}


def sync(story):
    """Give or take each item by its flags, in Orange's own Bag only."""
    try:
        if "ORANGE" not in story.store_regions():
            return
    except Exception:
        return
    flags, inv = story.story_flags, story.inventory
    for item, (got, gone) in FLAG_ITEMS.items():
        want = 1 if flags.get(got) and not (gone and flags.get(gone)) else 0
        if want and inv.get(item, 0) <= 0:
            inv[item] = 1
        elif not want and inv.get(item, 0) > 0:
            inv.pop(item, None)
