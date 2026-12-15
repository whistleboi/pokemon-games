"""Paldea's Pokedexes beyond the Paldea one (REGION_START.PALDEA.kitakami_dex, dev/builders/paldea_dex.py).

- "kitakami:<n>": at least n of the Kitakami Pokedex's 200 caught. Scarlet's Perrin waits for 150 "obtained"
  (Bulbapedia's Mossui Town page; F3 12-10 - sightings counted before).

The dex rewards (12-14, Paldea gap G2; Bulbapedia's Jacq and Diploma pages), {"world": "paldea_dex", "rewards": ...}:
- "paldea": Jacq (in our Homeroom) at 30 / 100 / 200 Paldea Pokedex Pokemon caught: TM057 (False Swipe; Scarlet's 3,
  ours one - TMs are reusable), 20 Ultra Balls, 20 Quick Balls; all 400: the Shiny Charm and the Paldea diploma (Scarlet's
  Clavell hands that over in the Biology Lab - we have no lab, so Jacq gives it for him).
- "kitakami": Jacq on Reveler's Road, all 200 of the Kitakami Pokedex: its diploma and the Glimmering Charm.
- "blueberry": Director Cyrano by Blueberry's front doors, the Blueberry Pokedex but Walking Wake, Iron Leaves and
  Pecharunt: its diploma.
The Glimmering Charm: a beaten raid's extra Tera Shards (src/world/paldea_raids.py GLIMMER).
"""
PALDEA_SIZE = 400
JACQ = ((30, "pd_dex_30", {"TM057": 1}), (100, "pd_dex_100", {"ULTRA_BALL": 20}), (200, "pd_dex_200", {"QUICK_BALL": 20}),
        (400, "pd_dex_400", {"SHINY_CHARM": 1, "PALDEA_DIPLOMA": 1}))
NOT_NEEDED = {"blueberry": {1009, 1010, 1025}}   # (Walking Wake, Iron Leaves, Pecharunt: Bulbapedia's Diploma page)


def paldea_dex(story):
    return list((story.get_region_start("PALDEA") or {}).get("dex_list") or [])[:PALDEA_SIZE]


def blueberry_dex(story):
    return list((story.get_region_start("PALDEA") or {}).get("blueberry_dex") or [])


def _name(k):
    return {"TM057": "TM057 (False Swipe)", "PALDEA_DIPLOMA": "the Paldea Pokedex diploma",
            "KITAKAMI_DIPLOMA": "the Kitakami Pokedex diploma", "BLUEBERRY_DIPLOMA": "the Blueberry Pokedex diploma"}.get(
        k, k.replace("_", " ").title())


def _give(game, story, items):
    out = []
    for k, n in items.items():
        story.add_item(k, n)
        out.append("%s received %s%s!" % (game.player_name, "" if n == 1 else "%d " % n, _name(k)))
    return out


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    out = list(lines or [])
    which = ev.get("rewards")
    if which == "paldea":
        n = len(registered(story, paldea_dex(story)))
        got = False
        for need, flag, items in JACQ:
            if n >= need and not flags.get(flag):
                flags[flag] = True
                got = True
                out.append("Jacq: %d Pokemon in your Paldea Pokedex? Splendid! Here, this will help." % need
                           if need < PALDEA_SIZE else
                           "Jacq: All %d! Every Pokemon of Paldea... This charm is yours - and Director Clavell asked me "
                           "to give you this diploma." % need)
                out += _give(game, story, items)
        if not got:
            nxt = next((need for need, flag, _i in JACQ if not flags.get(flag)), None)
            out.append("Jacq: Your Paldea Pokedex has %d of %d. %s" % (
                n, PALDEA_SIZE, "Show me again at %d - I'll have something for you!" % nxt if nxt else
                "Complete! You've a true researcher's eye."))
        return show(out)
    if which in ("kitakami", "blueberry"):
        dex = kitakami_dex(story) if which == "kitakami" else [p for p in blueberry_dex(story) if p not in NOT_NEEDED[which]]
        have, flag = len(registered(story, dex)), "pd_dex_%s" % which
        who = "Jacq" if which == "kitakami" else "Cyrano"
        if flags.get(flag):
            out.append("Cyrano: That diploma suits you, yeah?" if which == "blueberry" else
                       "Jacq: How's the Glimmering Charm treating you? Those Tera Shards add up!")
        elif dex and have >= len(dex):
            flags[flag] = True
            out.append("Jacq: Every Pokemon in the Kitakami Pokedex! Remarkable. Please, take these." if which == "kitakami" else
                       "Cyrano: You filled the Blueberry Pokedex, yeah? Brilliant! This diploma's yours.")
            out += _give(game, story, {"KITAKAMI_DIPLOMA": 1, "GLIMMERING_CHARM": 1} if which == "kitakami"
                         else {"BLUEBERRY_DIPLOMA": 1})
        else:
            out.append("%s: Your %s Pokedex has %d of %d. Fill it, and come see me!" % (who, which.title(), have, len(dex)))
        return show(out)
    if out:
        show(out)


def kitakami_dex(story):
    return list((story.get_region_start("PALDEA") or {}).get("kitakami_dex") or [])


def registered(story, dex):
    """The species of dex you've caught (the Pokedex's registered entries)."""
    game = getattr(story, "game", None)
    data = getattr(getattr(game, "data", None), "data", None) or {}
    have = {int(v.get("id", 0)) for v in (data.get("pokedex") or {}).values() if isinstance(v, dict)}
    return [p for p in dex if p in have]


def condition(story, arg):
    kind, _, n = arg.partition(":")
    if kind == "kitakami":
        return len(registered(story, kitakami_dex(story))) >= int(n or 0)
    if kind == "blueberry":   # (Perrin's hot tip in the Terarium: 200 of the Blueberry Pokedex - G4 12-14)
        return len(registered(story, blueberry_dex(story))) >= int(n or 0)
    return False
