"""The phone (HGSS's Pokegear; Jordan 11-15: "I like the idea of the phone for rematches since the phone comes back in later
generations"). Built region-blind: a region's phone item (PHONE_ITEM) and its trainers' "phone" data are all it needs.

A trainer with "phone" in its area's trainer_pool ({"tiers": [{"team", "levels", "gift"?}...], "call": [lines]}, written for
Johto by kanto_handoff/johto_map_tools/jphone.py from SoulSilver's own rematch teams):
  - beaten while you carry the region's phone -> asks for your number: registered (register_after_win)
  - its next team is ready when the level cap has reached that team's lowest level (tier_ready): it rings you the next time
    you arrive somewhere (ring), once a team
  - met again (route trainers come back the next day): it battles with its best ready team (rematch_info); a tier's "gift"
    comes with the win, once.
Saved in story_flags: "phone_contacts" {"AREA|name": tier rung}, "phone_gift_AREA|name|n"."""

PHONE_ITEM = {"JOHTO": "POKEGEAR", "KANTO": "POKEGEAR", "HOENN": "POKE_NAV"}   # (later regions: the Xtransceiver, the Rotom Phone... add them here)
# Regions whose phone is a Match Call (Emerald / ORAS's PokeNav, G3 12-13): there a trainer's "rematch" stages (Emerald's or
# ORAS's teams, "unlock" a badge or the title: the VS Seeker's own data) are its phone teams; no "phone" data needed.
MATCH_CALL = {"HOENN"}
RING_CHANCE = 1.0   # (one call an arrival when a team is ready: HGSS rings often)


def has_phone(story):
    item = PHONE_ITEM.get(str(story.get_current_region()).upper())
    return bool(item) and story.inventory.get(item, 0) > 0


def phone_data(story, info):
    """A trainer's phone data ({"tiers", "call"?}) or None: its own "phone", or its rematch stages in a Match Call region."""
    if (info or {}).get("phone"):
        return info["phone"]
    if str(story.get_current_region()).upper() in MATCH_CALL:
        tiers = [t for t in ((info or {}).get("rematch") or {}).get("tiers") or [] if t]
        if tiers:
            return {"tiers": tiers}
    return None


def who_of(name):
    """The name a trainer says on the phone: the last word ("Youngster Calvin" -> Calvin), both for a pair ("Twins Amy & Liv"
    -> Amy & Liv)."""
    w = str(name or "").split(" ")
    return " ".join(w[-3:]) if len(w) >= 3 and w[-2] == "&" else w[-1]


def is_match_call(story):
    return str(story.get_current_region()).upper() in MATCH_CALL


def contacts(story):
    return story.story_flags.setdefault("phone_contacts", {})


def _key(area, info):
    return f"{area}|{info.get('name')}"


def tier_ready(game, info):
    """The best rematch team ready now (index), or None: a team is ready once the level cap reaches its lowest level."""
    from src.world import levels
    story = game.story_manager
    tiers = (phone_data(story, info) or {}).get("tiers") or []
    cap = levels.story_ace(story) if levels.cap_mode(story) == "STORY" else 100
    from src.world import vs_seeker
    # (a team with a story point to wait for - "unlock": a badge, the title - is ready once it's reached: Match Call's)
    ready = [i for i, t in enumerate(tiers) if (vs_seeker._unlocked(story, t["unlock"]) if t.get("unlock")
                                                 else min(t.get("levels") or [0]) <= cap)]
    return ready[-1] if ready else None


def register_after_win(game, area, info):
    """Lines to show after beating a phone trainer for the first time with a phone in your bag (else [])."""
    story = game.story_manager
    if not phone_data(story, info) or not has_phone(story):
        return []
    c = contacts(story)
    k = _key(area, info)
    if k in c:
        return []
    c[k] = -1
    name = who_of(info.get("name", ""))
    if is_match_call(story):   # (Emerald / ORAS: the PokeNav's Match Call)
        return [f"{name}: You're good! Let's swap Match Call numbers. I'll call you when my team's stronger.",
                f"{info.get('name')} was registered in the PokeNav's Match Call!"]
    return [f"{name}: You're good! Can I have your number? I'll call you when my team's stronger.",
            f"{info.get('name')} was registered in the phone!"]


def rematch_info(game, area, index, info):
    """A registered phone trainer met again: its info with the best ready team (and that tier's gift, if not yet given).
    Else the info as it was."""
    story = game.story_manager
    ph = phone_data(story, info)
    if not ph or _key(area, info) not in contacts(story) or not story.is_trainer_defeated(area, index):
        return info
    t = tier_ready(game, info)
    if t is None:
        return info
    tier = ph["tiers"][t]
    out = dict(info, team=list(tier["team"]), levels=list(tier["levels"]), _phone_tier=t)
    for k in ("movesets", "team_moves", "team_items", "held_items"):   # (the first team's moves and items: the tier has its own)
        out.pop(k, None)
    for k in ("movesets", "team_moves", "team_items", "held_items"):
        if tier.get(k):
            out[k] = tier[k]
    # (that tier's gift, and any earlier tier's you skipped by waiting: Vance's Carbos is on his second rematch - 11-19)
    rewards, flags = dict(info.get("rewards") or {}), []
    from src.world import johto_phone   # (Johto's gift-givers give by calling, not with a rematch: src/world/johto_phone.py, 12-14)
    by_call = str(story.get_current_region()).upper() == "JOHTO" and johto_phone.gives_by_call(info.get("name"))
    for i, tr in enumerate([] if by_call else ph["tiers"][:t + 1]):
        f = f"phone_gift_{_key(area, info)}|{i}"
        if tr.get("gift") and not story.story_flags.get(f):
            for item, n in tr["gift"].items():
                rewards[item] = rewards.get(item, 0) + n
            flags.append(f)
    if flags:
        out["rewards"] = rewards
        out["_phone_gift"] = flags if len(flags) > 1 else flags[0]
    return out


# Calls the story makes (HGSS; Hoenn's Match Call, Emerald's people, G3 12-13): (region, conditions all true, flag set once it's
# rung, lines - ours)
STORY_CALLS = [
    ("JOHTO", ["met_mr_pokemon", "!defeated_rival_cherrygrove"], "johto_call_elm_panic",
     ["Ring, ring! It's Professor Elm!", "Professor Elm: H-hello? It's terrible! Something awful has happened at the Lab!",
      "Professor Elm: Please, come back right away!"]),
    ("JOHTO", ["badge:ZEPHYR", "elm_received_egg", "!got_togepi_egg"], "johto_call_elm_egg",
     ["Ring, ring! It's Professor Elm!", "Professor Elm: You won the Zephyr Badge? Wonderful!",
      "Professor Elm: About that Egg... I've sent my aide to the Pokemon Center in Violet City with it. Go and see!"]),
    ("HOENN", ["badge:STONE"], "hoenn_call_mom_stone",
     ["Beep beep! A Match Call on your PokeNav!", "Mom: Hello, dear! Your first Gym Badge? Your father will be so proud.",
      "Mom: Don't forget to rest your Pokemon at a Pokemon Center now and then!"]),
    ("HOENN", ["badge:DYNAMO"], "hoenn_call_dad_dynamo",
     ["Beep beep! A Match Call on your PokeNav!", "Dad: It's your father. Three badges already? You're growing fast.",
      "Dad: Get your fourth, then come to the Petalburg Gym. I'll be waiting for you there."]),
    ("HOENN", ["badge:BALANCE"], "hoenn_call_birch_balance",
     ["Beep beep! A Match Call on your PokeNav!", "Prof. Birch: Hi there! I heard you beat your father! Ha ha, he's still smiling about it.",
      "Prof. Birch: Keep filling that Pokedex. Every Pokemon you meet helps my field work!"]),
    ("HOENN", ["badge:FEATHER"], "hoenn_call_steven_feather",
     ["Beep beep! A Match Call on your PokeNav!", "Steven: It's Steven. The Feather Badge? You're quite something.",
      "Steven: I'll be in Mossdeep City for a while. Come and see me if you pass through."]),
    ("HOENN", ["beat_hoenn_champion"], "hoenn_call_dad_champion",
     ["Beep beep! A Match Call on your PokeNav!", "Dad: The Champion! My own child... I always knew you could do it.",
      "Dad: Come home when you can. Your mother's already cooking."]),
]


def _cond(story, c):
    if c.startswith("!"):
        return not _cond(story, c[1:])
    if c.startswith("badge:"):
        return c[6:] in story.badges.get(str(story.get_current_region()).upper(), [])
    return bool(story.story_flags.get(c))


def ring(game, area_key, town=False):
    """Arriving somewhere: a story call that's due, else a registered trainer whose next team is ready calls (once a
    team). Lines, or []."""
    story = game.story_manager
    if str(story.get_current_region()).upper() == "KALOS":   # (Kalos: a friend's challenge on the PSS, 12-15)
        from src.world import kalos_pss
        return kalos_pss.ring(game)
    if not has_phone(story):
        return []
    if town and is_match_call(story):   # (Emerald's Match Call rings as you walk the routes: a town's arrival scenes come first,
        return []                       #  the Delta Episode's news, G3 12-13)
    for region, conds, flag, lines in STORY_CALLS:
        if region == str(story.get_current_region()).upper() and not story.story_flags.get(flag) and all(_cond(story, c) for c in conds):
            story.story_flags[flag] = True
            return list(lines)
    if str(story.get_current_region()).upper() == "KANTO":   # (Kanto's Leaders ring on their day: src/world/leader_phone.py, 12-13)
        from src.world import leader_phone
        call = leader_phone.ring(game)
        if call:
            return call
    from src.world import mom_savings   # (Mom rings when she's bought you something, HGSS)
    if str(story.get_current_region()).upper() in mom_savings.REGIONS:
        mom = mom_savings.call_lines(story)
        if mom:
            return mom
    c = contacts(story)
    region = str(story.get_current_region()).upper()
    data = game.loader.area_data.get("STORY_PROGRESSION", {}) if isinstance(getattr(game.loader, "area_data", None), dict) else {}
    from src.world import johto_phone   # (Johto: gifts by call, each trainer on their own day - HGSS; 12-14)
    if region == "JOHTO":
        gift = johto_phone.ring(game, area_key, c, data)
        if gift:
            return gift
    for k, rung in list(c.items()):
        area, name = k.split("|", 1)
        if region == "JOHTO" and not johto_phone.their_day(name):   # (they ring on their day; the rematch waits till then)
            continue
        a = data.get(area) or {}
        if str(a.get("region", region)).upper() != region:
            continue
        info = next((t for t in a.get("trainer_pool", []) if isinstance(t, dict) and t.get("name") == name), None)
        ph = phone_data(story, info) if info else None
        if not ph:
            continue
        t = tier_ready(game, info)
        if t is not None and t > rung:
            c[k] = t
            if is_match_call(story):
                who = who_of(name)
                where = a.get("route_name") or area.replace("_", " ").title()
                return ["Beep beep! A Match Call on your PokeNav!",
                        f"{who}: Hey, it's {who}! My Pokemon and I have trained a lot since our battle.",
                        f"{who}: I'm on {where}. Come find me for a rematch!"]
            call = ph.get("call") or [f"{name}: Let's battle again!"]
            return ["Ring, ring! Your phone is ringing!"] + list(call)
    lead = leader_call(game, region)
    if lead:
        return lead
    return swarm_call(game, region)


def leader_stage(story, area, tiers):
    """Which of a Leader's rematch teams is next (Emerald: each win, the next; the last again once all are beaten)."""
    n = 0
    while n < len(tiers) - 1 and story.story_flags.get(f"leader_rematch_won_{area}_{n}"):
        n += 1
    return n


def leader_call(game, region):
    """Emerald: once you're the Champion, each Gym Leader with rematch teams calls when the next one is ready (one call a
    team; src/states/overworld/gym_lobby.py fights it). Lines, or []."""
    story = game.story_manager
    if region not in MATCH_CALL or not story.is_region_champion(region):
        return []
    prog = game.loader.area_data.get("STORY_PROGRESSION", {})
    for area, a in prog.items():
        leader = ((a or {}).get("gym") or {}).get("leader") if isinstance(a, dict) else None
        if str((a or {}).get("region", "")).upper() != region or not isinstance(leader, dict):
            continue
        tiers = (leader.get("rematch") or {}).get("tiers")
        if not tiers or not story.has_badge(leader.get("badge_reward") or "-"):
            continue
        n = leader_stage(story, area, tiers)
        flag = f"leader_call_{area}_{n}"
        if story.story_flags.get(flag):
            continue
        story.story_flags[flag] = True
        who = str(leader.get("name", "The Leader"))
        town = a.get("route_name") or area.replace("_", " ").title()
        return ["Beep beep! A Match Call on your PokeNav!",
                f"{who}: Champion! It's {who}, of the {town} Gym. My team has grown a lot since our match.",
                f"{who}: Come back to the Gym any time. I'm ready for a rematch!"]
    return []


def swarm_call(game, region):
    """Once a day, a trainer in your phone rings about today's swarm (HGSS: your phone friends tell you of mass outbreaks,
    as Pokemon Talk does; 11-22, src/world/swarms.py). The friend from that place calls if you have one, else the first."""
    import datetime
    from src.world import swarms as _swarms
    story = game.story_manager
    sw = _swarms.today(story, region)
    flag = f"phone_swarm_{datetime.date.today().isoformat()}"
    c = contacts(story)
    if not sw or not c or story.story_flags.get(flag):
        return []
    story.story_flags[flag] = True
    k = next((k for k in c if k.split("|", 1)[0] == sw[0]), next(iter(c)))
    who = k.split("|", 1)[1].split(" ")[-1]
    name = str((game.loader.fetch_specific(int(sw[1])) or {}).get("name", "a Pokemon")).replace("-", " ").title()
    how = {"surf": " out on the water", "fish": " - they're biting on every rod"}.get(_swarms.kind_today(story, region), "")
    return ["Ring, ring! Your phone is ringing!", f"{who}: Hey, guess what! There are loads of {name} at {_swarms.place_name(sw[0])}{how}!",
            f"{who}: I've never seen so many. Go and see before they're gone!"]


# Who's in the phone from the start (HGSS: Mom gives you the Pokegear with her number in it; Elm adds his on Route 29). Our words.
PEOPLE = {"JOHTO": [("Mom", "New Bark Town", "Mom: Are you eating well? Don't forget to rest your Pokemon at a Pokemon Center!", None),
                    ("Prof. Elm", "New Bark Town", "Prof. Elm: Hello! How's your Pokedex coming along? Every Pokemon you meet helps my research!", "johto_elm_number"),
                    ("Prof. Oak", "Kanto", "Prof. Oak: Ah, hello! Catch lots of Pokemon. A full Pokedex is a fine thing!", "received_pokedex_johto"),
                    ("Whitney", "Goldenrod City", "Whitney: Hiya! Miltank and I have been training super hard. Want a rematch sometime?", "johto_whitney_number")],
          # (Hoenn's Match Call, G3 12-13: Emerald's own family and friends; our words)
          "HOENN": [("Mom", "Littleroot Town", "Mom: Are you eating properly? Come home and rest any time, dear.", None),
                    ("Prof. Birch", "Littleroot Town", "Prof. Birch: How's the Pokedex? Get out there and see every Pokemon in Hoenn!", None),
                    ("Dad", "Petalburg City", "Dad: Train hard, and treat your Pokemon well. That's the only secret there is.", "badge_stone_earned"),
                    ("Steven", "Mossdeep City", "Steven: Have you found any rare stones on your travels? Do tell me if you do.", "badge_feather_earned")]}


def book(game):
    """[(name, area, line)] for the phone screen: who you can call and what they say now."""
    story = game.story_manager
    data = game.loader.area_data.get("STORY_PROGRESSION", {})
    out = [(n, w, l) for n, w, l, f in PEOPLE.get(str(story.get_current_region()).upper(), []) if not f or story.story_flags.get(f)] if has_phone(story) else []
    if has_phone(story) and str(story.get_current_region()).upper() == "KANTO":   # (Kanto's Leaders: src/world/leader_phone.py, 12-13)
        from src.world import leader_phone
        out += leader_phone.book(game)
    for k in contacts(story):
        area, name = k.split("|", 1)
        a = data.get(area) or {}
        info = next((t for t in a.get("trainer_pool", []) if isinstance(t, dict) and t.get("name") == name), None) or {}
        where = a.get("route_name") or area.replace("_", " ").title()
        t = tier_ready(game, info) if phone_data(story, info) else None
        line = (f"{name.split(' ')[-1]}: I'm ready for a rematch! Come find me on {where}." if t is not None
                else f"{name.split(' ')[-1]}: I'm still training on {where}. I'll call when I'm stronger!")
        if str(story.get_current_region()).upper() == "JOHTO":   # (Johto: their day and time, HGSS - src/world/johto_phone.py)
            from src.world import johto_phone
            line = johto_phone.book_line(name, where, t is not None) or line
        out.append((name, where, line))
    return out


PAST_MOM = ("johto_elm_number", "johto_lyra_lesson", "defeated_rival_cherrygrove", "received_pokedex_johto", "beat_johto_champion")


def give_pokegear(story):
    """Mom's Pokegear (12-15): she hands it over before you leave New Bark (story_events johto_pokegear). A save that had left
    without it finds it in Johto's Bag; one that has it never sees her run after you."""
    flags = story.story_flags
    try:
        if "JOHTO" not in story.store_regions():
            return
    except Exception:
        return
    if story.inventory.get("POKEGEAR", 0) > 0:
        flags["johto_pokegear"] = True
    elif flags.get("received_starter_johto") and (any(flags.get(k) for k in PAST_MOM) or story.badges.get("JOHTO")):
        story.inventory["POKEGEAR"] = 1
        flags["johto_pokegear"] = True
