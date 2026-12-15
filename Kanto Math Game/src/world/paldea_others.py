"""The Paldea Pokemon one version can't meet in Scarlet's own places, for one playthrough (Jordan's dex rule; F9, 12-12):
- {"world": "paldea_others", "swap": true}: Zapapico's collector, ten Bronzor Fragments for the Auspicious Armor (Scarlet's), ten
  Sinistea Chips for the Malicious Armor (Violet's). Ours: both swaps in either version.
- {"world": "paldea_others", "starters": true}: Director Clavell's two other partners once you're Champion, as Elm's are in Johto.
- Gimmighoul's chests on the old watchtowers (map source paldea.py: kalos_story's legend battle) hold CHEST_COINS each; with
  999 coins it evolves (evolution.py "material") and the coins are spent. Scarlet's chests hold 50 and the loose ones walking
  about a few more: our roamers sit one by each mainland town's Center (1-3 coins a day), so each chest holds a little more.
- The other version's Paradox Pokemon: Area Zero's own Tera crystals (paldea_raids.py "raid"), as Scarlet's event raids were."""
SWAPS = (("AUSPICIOUS_ARMOR", "Bronzor Fragment", 10), ("MALICIOUS_ARMOR", "Sinistea Chip", 10))
STARTERS = (906, 909, 912)
CHEST_COINS = 65          # (16 chests: a little over 999)
COIN = "Gimmighoul Coin"
ROAMER_COINS = (1, 3)     # (a Roaming Form Gimmighoul's coins, Scarlet's: by each mainland town's Center, once a day)


def event(state, ev, lines, show):
    if ev.get("swap"):
        return show(swap(state.game))
    if ev.get("starters"):
        return show(starters(state.game))
    if ev.get("material"):   # (an item ball of materials: 15 Gimmighoul Coins in Mesagoza, a Murkrow Bauble, Meditite Sweat; sign-off 12-15)
        from src.world import paldea_lp
        paldea_lp.add_material(state.game.story_manager, ev["material"], int(ev["n"]))
        return show(["You found %s%s!" % (ev["material"], "" if ev["n"] == 1 else " x%d" % ev["n"])])
    if ev.get("roamer"):   # (a Roaming Form Gimmighoul: 1-3 coins, once a day - the map's "daily" flag; G3 12-14)
        from src.world import paldea_lp
        import random
        n = random.randint(*ROAMER_COINS)
        paldea_lp.add_material(state.game.story_manager, COIN, n)
        return show(list(lines or []) + ["You picked up %d %s%s!" % (n, COIN, "" if n == 1 else "s")])


def swap(game):
    """The collector: every swap you have enough for, one of each armor at a time. Returns the lines."""
    from src.pokemon import forms
    from src.world import paldea_lp
    story, out = game.story_manager, []
    for item, mat, n in SWAPS:
        if paldea_lp.materials(story).get(mat, 0) >= n and story.add_item(item, 1):
            paldea_lp.add_material(story, mat, -n)
            out.append(f"You swapped {n} {mat}s for the {forms.item_label(item)}!")
    if out:
        return ["Collector: Oh, these are just what I needed! Take this old armor."] + out + \
            ["Collector: They say a Charcadet that puts it on is never the same again."]
    return ["Collector: I mend old armor. Bring me ten Bronzor Fragments and I'll swap them for the Auspicious Armor.",
            "Collector: Or ten Sinistea Chips for the Malicious Armor. Wild Bronzor and Sinistea drop them."]


def starters(game):
    """Clavell's other two partners, once."""
    from src.world import story_events
    flags = game.story_manager.story_flags
    if flags.get("pd_other_starters"):
        return ["Clavell: I trust those two are in good hands."]
    flags["pd_other_starters"] = True
    mine = flags.get("starter_paldea")
    if mine not in STARTERS:   # (an older save without the flag: the family you have)
        have = {p.id for p in list(game.story_manager.player_team) + list(game.story_manager.pc_pokemon) if p}
        mine = next((s for s in STARTERS if have & {s, s + 1, s + 2}), None)
    return ["Clavell: Champion! The two partners you left with me have been asking after you, in their way.",
            "Clavell: I believe they would be happiest at your side."] + \
        [story_events.gift_pokemon(game, s, level=5) for s in STARTERS if s != mine][:2]
