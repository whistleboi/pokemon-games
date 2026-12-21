"""Shared by the route and town screens: names in text, travel button words, trainer sprites,
and the story-event runner (src/world/story_events.py)."""

import pygame
import re
from src.utils import Utils
from src.world import seasons
from src.world import guide
from src.world import levels
from src.pokemon import evolution
from src.pokemon import forms
from src.pokemon.data import Pokemon
from src.world import story_events
from src.config import WHITE, BLACK, GOLD


TRIVIA_PRIZES = [("RARE_CANDY", 1), ("RARE_CANDY", 2), ("LUM_BERRY", 2), ("SITRUS_BERRY", 3), ("MAX_REVIVE", 1),
                 ("ULTRA_BALL", 5), ("FULL_RESTORE", 1)]


def _badge_trivia(state, lines, show):
    """Once a day, a question about one of this region's badges you hold: who gave it you, their strongest Pokemon, or
    the town of its Gym. Three answers to pick from; right: a good prize (TRIVIA_PRIZES)."""
    import datetime as _dt
    import random as _rnd
    game = state.game
    story = game.story_manager
    region = story.get_current_region()
    gyms = []
    for a in game.loader.area_data.get("STORY_PROGRESSION", {}).values():
        lead = (a.get("gym") or {}).get("leader") if isinstance(a, dict) and a.get("region") == region else None
        if isinstance(lead, dict) and lead.get("badge_reward") and lead.get("team"):
            levels = list(lead.get("levels") or [0] * len(lead["team"]))
            ace = lead["team"][max(range(len(lead["team"])), key=lambda i: (levels[i] if i < len(levels) else 0, i))]
            gyms.append({"badge": lead["badge_reward"], "leader": lead.get("name"), "town": a.get("route_name"),
                         "ace": str((game.loader.fetch_specific(int(ace)) or {}).get("name", "?")).title()})
    mine = [g for g in gyms if g["badge"] in (story.badges.get(region) or [])]
    if not mine:
        show(_resolve_lines(game, lines + ["Badge reader: You have no badges for me to read yet. Come back once you've earned one!"]))
        return
    today = _dt.date.today().isoformat()
    if story.story_flags.get("badge_trivia_day") == today or not hasattr(state, "_create_hover_menu"):
        show(_resolve_lines(game, lines + ["Badge reader: One reading a day. Come back tomorrow for another question!"]))
        return
    story.story_flags["badge_trivia_day"] = today
    rng = _rnd.Random()
    g = rng.choice(mine)
    kind, others = rng.choice([("leader", "Which Gym Leader gave you the {badge} Badge?"),
                               ("ace", "Who was {leader}'s strongest Pokémon?"),
                               ("town", "In which town is the Gym of the {badge} Badge?")])
    right = g[kind]
    wrong = rng.sample(sorted({x[kind] for x in gyms if x[kind] != right}), 2)
    answers = [right] + wrong
    rng.shuffle(answers)
    item, qty = rng.choice(TRIVIA_PRIZES)
    from src.pokemon import forms as _forms
    prize = f"{qty} {_forms.item_label(item)}" if qty > 1 else f"a {_forms.item_label(item)}"
    opts = [{"text": a, "action": "EVENT", "event": (
                {"lines": [f"Badge reader: {a}! That's right! You truly remember your journey.", f"Here, take {prize}."],
                 "gift_item": {item: qty}} if a == right else
                {"lines": [f"Badge reader: {a}? No... it was {right}. Try again tomorrow!"]})} for a in answers]
    question = "Badge reader: " + others.format(badge=str(g["badge"]).title(), leader=g["leader"])
    say = getattr(state, "show_message", None)
    if say is None:
        show(_resolve_lines(game, lines + [question]))
        return
    say(_resolve_lines(game, lines + [question]), callback=lambda: state._create_hover_menu(opts, None))


PRIMO_EGGS = [179, 194, 218]   # (HGSS: Primo's three Eggs - Mareep, Wooper, Slugma)
PRIMO_QUIZ = [("Which Pokemon evolves into Pikachu?", "Pichu", ["Raichu", "Plusle"]),
              ("What type are Water moves strong against?", "Fire", ["Grass", "Dragon"]),
              ("Which Pokemon is Johto's Water-type first partner?", "Totodile", ["Squirtle", "Mudkip"]),
              ("What does a Pokemon Center do for free?", "Heals your team", ["Sells Poke Balls", "Teaches moves"]),
              ("Which Badge does Falkner give?", "Zephyr Badge", ["Hive Badge", "Plain Badge"]),
              ("What type is Togepi in Johto?", "Normal", ["Fairy", "Psychic"]),
              ("Which item makes a Pokemon hold off evolving?", "Everstone", ["Moon Stone", "Leftovers"]),
              ("How many Pokemon can travel with you at once?", "Six", ["Four", "Eight"])]


def _primo_quiz(state, lines, show):
    """Primo, the TV star in Violet City's Pokemon Center (HGSS; Jordan 11-15: "do primo's quiz but have him return daily
    until the player has all 3 eggs"): one question a day; right, and you get his next Egg."""
    import datetime as _dt
    import random as _rnd
    game = state.game
    story = game.story_manager
    got = int(story.story_flags.get("primo_eggs", 0) or 0)
    if got >= len(PRIMO_EGGS):
        show(["Primo: You have all three of my Eggs! Watch my show, and raise them well!"])
        return
    today = _dt.date.today().isoformat()
    if story.story_flags.get("primo_day") == today or not hasattr(state, "_create_hover_menu"):
        show(["Primo: One question a day, my friend! Come back tomorrow for another."])
        return
    story.story_flags["primo_day"] = today
    q, right, wrong = _rnd.Random().choice(PRIMO_QUIZ)
    answers = [right] + list(wrong)
    _rnd.shuffle(answers)
    egg = PRIMO_EGGS[got]
    opts = [{"text": a, "action": "EVENT", "event": (
                {"lines": [f"Primo: {a}! Correct! You're a natural. Here's an Egg from my show!"], "gift_egg": egg, "primo_next": True}
                if a == right else {"lines": [f"Primo: {a}? Oh, so close! It was {right}. Try again tomorrow!"]})} for a in answers]
    say = getattr(state, "show_message", None)
    if say is None:
        show(_resolve_lines(game, lines + [f"Primo: {q}"]))
        return
    say(_resolve_lines(game, lines + [f"Primo: Quiz time! {q}"]), callback=lambda: state._create_hover_menu(opts, None))


LOTO_PRIZES = {1: "MOOMOO_MILK", 2: "PP_UP", 3: "PP_MAX", 4: "RARE_CANDY", 5: "MASTER_BALL"}   # (ORAS's, by matching digits)


def loto_ids(story):
    """Every ID number among your Pokemon, party and boxes: a traded one's own ("ot_id"), else yours."""
    mons = [p for p in list(story.player_team or []) + list(getattr(story, "pc_pokemon", None) or []) if p is not None]
    return {int(getattr(p, "ot_id", None) or story.trainer_id) % 100000 for p in mons}


def loto_match(ticket, ids):
    """How many last digits of the ticket the best of these ID numbers matches (0-5)."""
    best = 0
    for i in ids:
        n = 0
        while n < 5 and (ticket // 10 ** n) % 10 == (i // 10 ** n) % 10:
            n += 1
        best = max(best, n)
    return best


def _loto_draw(game, spec):
    """The Lottery Corner's draw (ORAS, Lilycove 1F): a ticket a day, its number against your Pokemon's ID numbers -
    1 digit Moomoo Milk, 2 PP Up, 3 PP Max, 4 Rare Candy, all 5 the Master Ball. spec: {"key": the day's record}."""
    import datetime as _dt
    import random as _rnd
    story = game.story_manager
    key = (spec if isinstance(spec, dict) else {}).get("key", "loto_day")
    today = _dt.date.today().isoformat()
    if story.story_flags.get(key) == today:
        return ["Loto clerk: You've drawn today's ticket already. Come back tomorrow!"]
    story.story_flags[key] = today
    ticket = _rnd.randint(0, 99999)
    n = loto_match(ticket, loto_ids(story))
    lines = [f"Loto clerk: Today's ticket is number {ticket:05d}! Let's see if it matches your Pokémon's ID numbers..."]
    if not n:
        return lines + ["Loto clerk: Oh, no digits match today. Please try again tomorrow!"]
    item = LOTO_PRIZES[n]
    story.inventory[item] = story.inventory.get(item, 0) + 1
    from src.pokemon import forms as _forms
    return lines + [f"Loto clerk: The last {n} digit{'s' if n > 1 else ''} match! Here's your prize!",
                    f"{game.player_name} received the {_forms.item_label(item).upper()}!"]


def _memories(game):
    """The lines the Memory Girl reads from your first Pokemon: where you met, the battles it won with you, the catches
    it was there for, its Contest ribbons (what our game keeps of a Pokemon's journey)."""
    lead = next((p for p in game.story_manager.player_team if p and not getattr(p, "is_egg", False)), None)
    if lead is None:
        return ["Memory Girl: Hmm? You don't have a Pokemon with you."]
    name = getattr(lead, "display_name", None) or getattr(lead, "name", "Your Pokemon")
    c = getattr(lead, "counters", None) or {}
    out = [f"Memory Girl: Let me see... I can feel {name}'s memories."]
    region = str(getattr(lead, "caught_region", "") or "").replace("_", " ").title()
    lvl = getattr(lead, "caught_level", None)
    if region:
        out.append(f"It remembers the day it met you in {region}" + (f", back at level {lvl}." if lvl else "."))
    if c.get("wins"):
        out.append(f"It remembers winning {c['wins']} battle{'s' if c['wins'] != 1 else ''} with you"
                   + (f", and {c['crits']} critical hit{'s' if c.get('crits') != 1 else ''} that made you cheer!" if c.get("crits") else "!"))
    if c.get("catches"):
        out.append(f"It was there when you caught {c['catches']} Pokemon. It made new friends each time.")
    rib = getattr(lead, "ribbons", None) or []
    if rib:
        out.append(f"It remembers the crowd at the Contest Hall, and the {len(rib)} ribbon{'s' if len(rib) != 1 else ''} it won.")
    if len(out) == 1:
        out.append("Its memories with you are only just starting. Go and make some more!")
    else:
        out.append(f"Memory Girl: {name} treasures every one of those moments with you.")
    return out


def _fill_names(game, text):
    if not isinstance(text, str):
        return text
    text = (text.replace("{player_name}", getattr(game, "player_name", "TRAINER"))
                .replace("{rival_name}", getattr(game, "rival_name", "???"))
                .replace("{friend_name}", getattr(game, "friend_name", None) or "???"))
    if "{" in text and getattr(game, "story_manager", None) is not None and str(game.story_manager.get_current_region() or "") == "HOENN":
        from src.world import hoenn as _hoenn   # (Hoenn's scenes name the version's team and its leader: {team}, {leader}, {other_leader}...)
        for k, v in sorted(_hoenn.words(game.story_manager).items(), key=lambda kv: -len(kv[0])):
            text = text.replace("{" + k + "}", v)
    if "{" in text and getattr(game, "story_manager", None) is not None and str(game.story_manager.get_current_region() or "") == "UNOVA":
        from src.world import unova_version as _uv   # (Black 2 or White 2's names: {legend}, {kyurem}, {city}...)
        text = _uv.fill(game.story_manager, text)
    if "{" in text and getattr(game, "story_manager", None) is not None and str(game.story_manager.get_current_region() or "") == "PALDEA":
        from src.world import paldea_version as _pv   # (Scarlet or Violet's names: {legend}, {academy}, {professor}...; 12-06)
        for k, v in sorted(_pv.words(game.story_manager).items(), key=lambda kv: -len(kv[0])):
            text = text.replace("{" + k + "}", v)
    if "{kanto_" in text:  # Mew's hint: Kanto species #1-150 only (other regions don't count)
        caught = game.story_manager.kanto_caught_count()
        text = text.replace("{kanto_caught}", str(caught)).replace("{kanto_missing}", str(150 - caught))
    return text


# Travel buttons, one way in every region (Jordan, 11-01): the place's name in Title Case, and for a
# ride the ride too ("Seagallop to One Island"); no "back to", "exit", directions or capitals from
# the data. An option's own "label" wins. Red, in towns and on routes (gold: the way to the Journal's goal).
TRAVEL_RIDES = ("Seagallop", "S.S. Anne", "S.S. Aqua", "S.S. Tidal", "Magnet Train", "Cable Car", "Flying Taxi",
                "Space-Time Rift", "Spatial Rift", "Ultra Wormhole", "Exchange", "Train", "Ferry", "Boat", "Ship", "Bus")


TRAVEL_COLOR = "RED"


def _title_words(text):
    """'MT. SILVER' -> 'Mt. Silver', "BILL'S HOUSE" -> "Bill's House" (only text that's all capitals)."""
    if text != text.upper():
        return text
    return " ".join(w[:1].upper() + w[1:].lower() if not re.fullmatch(r"(?:[A-Z]\.)+", w) else w for w in text.split())


def travel_label(game, item):
    """The words on a travel button (see TRAVEL_RIDES)."""
    if item.get("label"):
        return _fill_names(game, item["label"])
    text = _fill_names(game, item.get("text") or "")
    target = item.get("target_area") or item.get("target")
    name = ((game.loader.area_data.get("STORY_PROGRESSION", {}).get(target) or {}).get("route_name")
            if target else None)
    ride = next((r for r in TRAVEL_RIDES if re.search(r"(?<![\w.])" + re.escape(r) + r"(?![\w])", text, re.I)), None)
    if not name:  # no such area (or no name): the words given, tidied
        name = re.sub(r"^(?:back to|return to|exit to|go to|to)\s+", "", text.replace("_", " "), flags=re.I)
        if ride:
            name = re.split(r"\bto\b", name, maxsplit=1, flags=re.I)[-1].strip() if re.search(r"\bto\b", name, re.I) else name
        name = re.sub(r"\s*\((?:to |north|south|east|west|base|ferry|train|bus)[^)]*\)\s*$", "", name, flags=re.I)
        name = _title_words(name.strip(" !")) or text
    if ride and ride.lower() not in name.lower():
        return f"{ride} to {name}"
    return name


def _resolve_lines(game, value):
    """GAME_TEXT key(s) or literal line(s) -> list of lines with names filled in."""
    items = value if isinstance(value, list) else [value]
    lines = []
    for item in items:
        if isinstance(item, str) and item in game.assets.game_text:
            text = game.assets.game_text[item]
            lines.extend(text if isinstance(text, list) else [text])
        elif item:
            lines.append(item)
    return [_fill_names(game, line) for line in lines]


def _scaled_player_image(game, char_key):
    img = game.assets.get_player_image(char_key, back=False) if char_key else None
    if not img:
        return None
    h = int(game.height * 0.6)
    return pygame.transform.scale(img, (int(img.get_width() * (h / img.get_height())), h))


def rival_image(game, char_key):
    """A rival's art: their trainer sprite (blue.png, silver.png, may.png...), else the player art."""
    img = game.assets.get_trainer_image(f"{char_key}.png") if char_key else None
    return img or _scaled_player_image(game, char_key)


def overworld_portrait(game, pid, height=76):
    """A Pokemon's overworld (following) sprite facing you, scaled up by whole steps to about a trainer portrait's height:
    what a lone Pokemon's story battle shows in its intro ("ow:<species>"). None when it has no sheet."""
    import os
    from src.states.overworld.dungeon import follower_names, region_sheet_paths

    class _Mon:
        id, form, is_shiny, gender = int(pid), "normal", False, None
    for path in region_sheet_paths(game, follower_names(game, _Mon()), False):
        if os.path.isfile(path):
            sheet = pygame.image.load(path).convert_alpha()
            cw, ch = sheet.get_width() // 4, sheet.get_height() // 4
            cell = sheet.subsurface((0, 0, cw, ch))
            box = cell.get_bounding_rect()
            if not (box.w and box.h):
                return None
            cell = cell.subsurface(box)
            k = max(1, round(height / box.h))
            return pygame.transform.scale(cell, (box.w * k, box.h * k))
    return None


def _trainer_sprite(game, sprite_name):
    """Trainer art; "{rival_character}" / "{friend_character}" are this region's rival and friend."""
    if sprite_name == "{friend_character}":
        img = rival_image(game, getattr(game, "friend_character", None))
        if img:
            return img
    elif str(sprite_name or "").startswith("ow:") and str(sprite_name)[3:].isdigit():   # (Kalos 12-01, Jordan: a Rogue Mega's /
        img = overworld_portrait(game, int(str(sprite_name)[3:]))                          #  a legend's fight opens on the Pokemon's
        if img:                                                                            #  own overworld sprite, a little larger)
            return img
    elif str(sprite_name or "").startswith("mon:") and str(sprite_name)[4:].isdigit():   # (a lone Pokemon's story battle - Necrozma
        img = game.assets.get_pokemon_image(int(str(sprite_name)[4:]), "normal", False)   #  at the altar: itself in the intro,
        if img:                                                                          #  not a person; Alola 12-01)
            return img
    elif str(sprite_name or "").startswith("alt:"):   # (a picture in altform/: the Starmobiles, Sprites 12-15)
        img = game.assets.alt_picture(str(sprite_name)[4:])
        if img:
            return img
    elif sprite_name != "{rival_character}":
        from src.world import paldea_version as _pv   # (Arven, Nemona and Team Star dress by Scarlet or Violet: F7 12-12)
        img = game.assets.get_trainer_image(_pv.portrait(game.story_manager, sprite_name) or "rival.png")
        if img:
            return img
    return (rival_image(game, getattr(game, "rival_character", None))
            or game.assets.get_trainer_image("rival.png"))


def _region_starter_id(game):
    story = game.story_manager
    sid = story.story_flags.get(f"starter_{story.get_current_region().lower()}")
    if sid:
        return sid
    return story.player_team[0].id if story.player_team else None


def _cast_trainer(game, t_info):
    """A story trainer tied to a character of this region rather than a role (Jordan, 10-27).
    "who": "cheren" makes the battle show as whichever role that character holds in this save (the
    rival or the friend), and "by_character": {character: {team, team_choice, levels}} gives each
    character their own team (Cheren and Bianca in Unova, Serena and Calem in Kalos)."""
    who, by = t_info.get("who"), t_info.get("by_character")
    if not who and not by:
        return t_info
    t_info = dict(t_info)
    rival = str(getattr(game, "rival_character", "") or "").lower()
    friend = str(getattr(game, "friend_character", "") or "").lower()
    if who:
        if rival == who:
            t_info["name"], t_info["sprite"] = "{rival_name}", "{rival_character}"
        elif friend == who:
            t_info["name"], t_info["sprite"] = "{friend_name}", "{friend_character}"
        else:
            t_info.setdefault("name", who.title())
            t_info.setdefault("sprite", f"{who}.png")
        key = who
    else:
        key = friend if "{friend_name}" in str(t_info.get("name")) else rival
    t_info.update((by or {}).get(key) or {})
    return t_info


def _story_team(game, area_key, t_info):
    """A story trainer's team: picked by the player's starter ("team_choice"), at the exact
    levels from the games when given ("levels"), else around the top "level", else the area's."""
    t_info = _cast_trainer(game, t_info)
    team_ids = list((t_info.get("team_choice") or {}).get(str(_region_starter_id(game))) or t_info.get("team", []))
    team = [Pokemon(game.loader.fetch_specific(tid), game.assets, size_mult=3.125) for tid in team_ids]
    forms.mark_trainer_team(team, t_info)
    top = t_info.get("level")  # story beats set in early areas carry their own level
    if levels.postgame_trainers(game, area_key):  # post-game: every trainer follows the player's cap
        levels.set_team(team, levels.trainer_team_levels(game, area_key, len(team), boss=True))  # legendaries stay 70
    elif t_info.get("levels"):
        levels.set_team(team, levels.follow_team(game, t_info["levels"]), exact=True)
    elif top:
        levels.set_team(team, levels.follow_team(game, [max(2, top - (len(team) - 1 - i)) for i in range(len(team))]))
    else:
        levels.set_team(team, levels.trainer_team_levels(game, area_key, len(team), boss=True))
    for p, al in zip(team, t_info.get("alpha") or []):   # (opt-in: a team's alphas - Ingo's, Hisui 12-02)
        if al:
            p.make_alpha()
    for p, big in zip(team, t_info.get("totem_size") or []):   # (opt-in: drawn Totem-sized, bigger - Alola's trial Totems,
        if big:                                                #  12-14; Pokemon.make_totem)
            p.make_totem()
    tera = (t_info.get("tera_choice") or {}).get(str(_region_starter_id(game))) or t_info.get("tera") or []   # (by your
    for p, tt in zip(team, tera):   # starter, like team_choice: Nemona's own starter Terastallizes; Paldea 12-08)   # (a story trainer's own Terastal: Nemona's Pawmi at Mesagoza's
        if tt:                                           #  south gate, Electric; Paldea 12-07 - battle_gimmicks.foe_tera_on_entry)
            p.tera_type = str(tt).upper()
            p._story_tera = True
    return team


def _start_event_battle(game, area_key, t_info, flag):
    """A story NPC's trainer battle (team chosen by the region starter when it has a team_choice)."""
    from src.states.battle import TrainerBattleState, TrainerIntroState
    from src.states.battle_double import battle_options
    t_info = _cast_trainer(game, t_info)
    if t_info.get("visitor"):   # (Blueberry's Club Room: the visit's reward, and the visit counted once it's won; Paldea 12-15)
        from src.world import paldea_coaches
        t_info = paldea_coaches.prepare(game, t_info)
    if t_info.get("villain") and str(game.story_manager.get_current_region() or "") == "HOENN":
        from src.world import hoenn as _h   # (a scene's villain, written into a map: dressed as this version's team, like the data's)
        v = _h.VERSIONS.get(_h.version(game.story_manager))
        if v:
            keep = t_info.get("name")
            t_info = _h._villain(dict(t_info), v)
            if "{" in str(keep or ""):   # (a name of its own with the team's word in it: "{team} Grunts")
                t_info["name"] = keep
    from src.states.overworld import titan_view   # (a Titan, Scarlet/Violet's: fought on the map behind your back - 12-08;
    t_info = titan_view.prepare(t_info)            #  round two with Arven beside you, the Titan at twice its HP)
    team = _story_team(game, area_key, t_info)
    titan_view.prepare_team(team, t_info)
    if str(t_info.get("sprite") or "").startswith("alt:") and team:   # (it is drawn so in the battle too)
        team[0].wear_picture(game.assets.alt_picture(t_info["sprite"][4:]))
        team[0].ow_look = t_info["sprite"][4:]   # (and on the map, its walking sheet of the same name: dungeon.follower_names)
    sprite = _trainer_sprite(game, t_info.get("sprite"))
    dlg = t_info.get("dialogue") or {}
    battle = TrainerBattleState(
        game, team, trainer_sprite=sprite, trainer_class=t_info.get("class", "TRAINER"),
        trainer_name=_fill_names(game, t_info.get("name")),
        custom_dialogue={k: _resolve_lines(game, v) for k, v in dlg.items() if k != "intro"},
        rewards=dict(t_info.get("rewards") or {"balls": 3}), battle_type="event",
        is_boss_battle=t_info.get("is_boss_battle", False), area_name=area_key, victory_flag=flag,
        badge_reward=t_info.get("badge_reward"),   # (a Leader met on a map, not in a Gym: Danny atop Navel Mountain, Orange 5.7; 11-17)
        options=battle_options(t_info))   # (a double battle, no switching...: src/states/battle_double.py)
    battle.totem = t_info.get("totem")   # (a Totem's aura and allies: TrainerBattleState._totem_open / _totem_call)
    titan_view.start(game, battle, t_info)
    from src.world import paldea_bosses   # (Paldea's Titans, Starmobiles, Terapagos...: the wide named HP bar, its own rules; F8 12-12)
    paldea_bosses.attach(battle, t_info)
    if t_info.get("visitor"):
        battle.after_battle = paldea_coaches.after(t_info["visitor"])
    from src.world import hisui_research   # (Hisui: a Trainer's battle counts for research tasks - moves seen, foes
    hisui_research.attach(battle)          #  knocked out; nothing elsewhere: G11 12-15)
    return TrainerIntroState(game, sprite, t_info.get("_intro_lines") or ["..."], battle)


def _give_items(game, story, ev, lines):
    """An event's "gift_item" {item: count} into the Bag ("balls": the ball count, "money": dollars), a line for each."""
    for item, qty in (ev.get("gift_item") or {}).items():
        if item == "balls":
            story.balls_left = getattr(story, "balls_left", 0) + qty  # the one ball count
            lines.append(f"You received {qty} Poke Balls!")
            continue
        if item == "money":   # (money from someone: Mom's $30,000 as you leave for Kukui's lab, USUM; 11-30)
            story.money = getattr(story, "money", 0) + qty
            lines.append(f"{getattr(game, 'player_name', 'You')} received ${qty:,}!")
            continue
        if item == "lp":   # (Paldea's League Points: src/world/paldea_lp.py, F9 12-12)
            from src.world import paldea_lp
            paldea_lp.add_lp(story, qty)
            lines.append(f"{getattr(game, 'player_name', 'You')} received {qty:,} League Points!")
            continue
        story.inventory[item] = story.inventory.get(item, 0) + qty
        lines.append(f"{getattr(game, 'player_name', 'You')} received the {forms.item_label(item).upper()}!")
        if item.endswith("_APRICORN"):
            from src.world import feats as _feats
            _feats.note(story, "apricorns", qty)   # (a Feat: Apricorns picked; Johto)


def live_event(opt):
    """A map person's event: the baked copy in town_maps.json, unless the story event it was baked from ("_from_event")
    now runs a module of its own ({"world": ...}) - then that, so a story event can become a mechanic without the
    region's maps being rebuilt (Ogerpon's one fight, 12-09)."""
    ev = (opt or {}).get("event") or {}
    key = (opt or {}).get("_from_event")
    live = story_events.EVENTS.get(key) if key else None
    if isinstance(live, dict) and live.get("world") and not ev.get("world"):
        return dict(live, flag=live.get("flag", ev.get("flag")))
    return ev


def _run_story_event(state, key, check, show):
    """Play a story NPC event (see src/world/story_events.py).
    check(condition) tests a menu condition; show(lines) shows dialogue and returns to the menu."""
    game = state.game
    story = game.story_manager
    ev = key if isinstance(key, dict) else story_events.get(key)
    if ev.get("stages"):  # one NPC through the story: the first stage that is ready and not done
        stage = next((st for st in ev["stages"] if not story.story_flags.get(st.get("flag") or "")   # ("ready": when the stage comes,
                      and all(check(c) for c in st.get("ready", st.get("requires", [])))), None)   #  its "requires" then say "not yet")
        ev = stage or ev.get("then") or {"lines": ev.get("done") or ["..."]}   # ("then": an event of its own once every stage
                                                                               #  is done - Greevil's rematch, XD; 11-21)
    if ev.get("scene") in ("flashback", "credits"):   # (Paldea F12, 12-13: a memory in sepia, or the Way Home's credits -
        from src.states import story_scene as _ss      #  src/states/story_scene.py; its lines first, then the scene, then the
        _ss_kind = ev["scene"]                          #  rest of the event: "after" lines, flag, gift, travel, battle)

        def _ss_after():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
            _run_story_event(state, dict(ev, scene=None, lines=ev.get("after") or []), check, show)

        def _ss_go():
            if _ss_kind == "credits":
                game.change_state(_ss.CreditsState(game, ev.get("region") or story.get_current_region(), _ss_after))
            else:
                game.change_state(_ss.FlashbackState(game, state, _fill_names(game, ev.get("title") or "Memories..."),
                                                     ev.get("cast"), [[b[0], _fill_names(game, b[1])] for b in ev.get("beats") or []],
                                                     _ss_after))
        _ss_show = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
        _ss_lines = _resolve_lines(game, ev.get("lines") or [])   # (here, before a battle's or a gift's own handling)
        if _ss_lines and _ss_show:
            _ss_show(_ss_lines, callback=_ss_go)
        else:
            _ss_go()
        return
    if ev.get("walk_partner"):   # (Platinum's walking partners: they walk with you from here; src/world/walk_partners.py)
        from src.world import walk_partners as _wp
        said = _wp.join(story, ev["walk_partner"])
        for fn in ("_reset_trail", "_sync_figures"):   # (on a walked map: their figure steps off and they fall in behind)
            if hasattr(state, fn):
                getattr(state, fn)()
        show(said)
        return
    if ev.get("name_rater"):   # (rename a Pokemon you caught: src/states/systems/name_rater.py, 11-18)
        from src.states.systems.name_rater import start as _rate
        _rate(state, _resolve_lines(game, ev.get("lines") or []), show, own=ev.get("rater"))
        return
    if ev.get("quips"):   # (the out-of-work Move Reminder / Move Deleter: a different grumble each time; src/world/quips.py)
        from src.world import quips
        q = quips.pick(ev["quips"], name=ev.get("quip_as"))   # ("quip_as": FireRed calls its Reminder the Move Maniac)
        if q:
            show(_resolve_lines(game, q))
            return
    if ev.get("daily") and ev.get("flag"):  # (once a day, by the real clock: an Apricorn tree; HGSS, Jordan 11-15)
        import datetime
        _n = ev["daily"] if type(ev["daily"]) is int else 1   # ("daily": 7 - once a week: X's Berry trees regrow after 7 days)
        today = f"{ev['flag']}@{datetime.date.today().isoformat() if _n == 1 else 'w%d' % (datetime.date.today().toordinal() // _n)}"
        for k in [k for k in story.story_flags if k.startswith(ev["flag"] + "@") and k != today]:
            story.story_flags.pop(k)   # (yesterday's picking forgotten: one flag a tree)
        ev = dict(ev, flag=today)
    if isinstance(ev.get("trade"), dict) and not ev.get("flag"):   # (an in-game trade with no flag of its own: once, as in the games -
        _tr = ev["trade"]                                            #  its own flag; the encyclopedia found nine repeatable, 11-24)
        ev = dict(ev, flag=f"trade_done_{story.current_area_key}_{_tr.get('want')}_{_tr.get('give')}",
                  done=ev.get("done") or ["Thanks again for the trade! I'm taking good care of it."])
    flag = ev.get("flag")
    if flag and story.story_flags.get(flag) and (ev.get("battle") or {}).get("rematch"):   # (the VS Seeker called it back: Dario, Rodette)
        from src.world import vs_seeker
        re = vs_seeker.town_rematch(game, story.current_area_key, ev)
        if re:
            info, won_flag = re
            game.change_state(_start_event_battle(game, story.current_area_key,
                                                  dict(info, _intro_lines=["Rematch! Show me how much stronger you've become!"]), won_flag))
            return
    if flag and story.story_flags.get(flag):
        if ev.get("pikachu_mood"):   # (Yellow's Celadon Mansion lady: how much your Pikachu likes you; Jordan 11-16)
            from src.pokemon import rowdy
            pk = rowdy.in_party(story)
            if pk is not None:
                show(_resolve_lines(game, rowdy.mood_lines(pk)))
                return
        if ev.get("tutor") and not ev["tutor"].get("choices"):   # (a once-only tutor, used: again, for money; Jordan 11-16)
            _tutor_or_tm(state, ev, [], lambda _h: _tutor_again(state, ev, show))
            return
        show(_resolve_lines(game, ev.get("done") or ev.get("lines") or ["..."]))
        return
    if "unlocked_national_dex" in ev.get("requires", []):
        from src.states.systems import has_national_dex
        has_national_dex(story)
    if not all(check(c) for c in ev.get("requires", [])):
        if ev.get("fail_flag"):  # hearing the "not yet" can start a task (Devon's stolen parts: the journal)
            story.story_flags[ev["fail_flag"]] = True
        show(_resolve_lines(game, ev.get("fail") or ["You can't do that yet."]))
        return
    lines = _resolve_lines(game, ev.get("lines") or [])
    if ev.get("stat_check") or ev.get("cry_quiz"):   # (Route 4's houses: a daily stat check, the Maid's cry quiz; src/world/b2_errands.py, 11-21)
        from src.world import b2_errands
        b2_errands.event(state, ev, lines, show)
        return
    if ev.get("stock") and not ev.get("battle"):   # (a vending machine, a stall: its own goods; Route 4's machine by the rest house, 11-21)
        from src.states.systems import PokeMartState
        _say_then(state, lines or ["..."], lambda: game.change_state(PokeMartState(game, state, stock=list(ev["stock"]))))
        return
    if ev.get("join_avenue"):   # (Join Avenue, the manager game: src/world/join_avenue.py, 11-21)
        from src.world import join_avenue
        join_avenue.event(state, ev, lines, show)
        return
    if ev.get("ff_note"):   # (something a Funfest Mission counts: Celestial Tower's bell rung, 12-13)
        __import__("src.world.funfest", fromlist=["note"]).note(game, ev["ff_note"])
    if ev.get("world"):   # (a region's own mechanic: src/world/<world>.py event(state, ev, lines, show); Unova's Hidden Grottoes, 11-23)
        import importlib
        mod = importlib.import_module("src.world." + str(ev["world"]))
        # (12-02, the hub: an event's own "gift_item" and "flag" went missing on the way to its module - Mai's Wyrdeer flute.
        #  A module that sees to them itself says so (EVENT_HANDLES); for any other, the gifts are given first, their lines
        #  going with the module's own, and the flag set once it returns.)
        handles = set(getattr(mod, "EVENT_HANDLES", ()))
        if "gift_item" not in handles:
            _give_items(game, story, ev, lines)
        mod.event(state, ev, lines, show)
        if "flag" not in handles:
            if flag:
                story.story_flags[flag] = True
            for f in ev.get("also_flags") or []:
                story.story_flags[f] = True
        return
    if ev.get("cruise"):   # (the Royal Unova: boarding, its crew's counts and hints, long talkers; src/world/royal_unova.py, 11-21)
        from src.world import royal_unova
        royal_unova.event(state, ev, lines, show)
        return
    if ev.get("puzzle"):  # a math minigame (Dotted Hole's braille, a Rocket door code...)
        _start_event_puzzle(state, ev, lines, show)
        return
    if ev.get("coin_guess"):   # (a coin hidden in one hand, guess which, so many times in a row: Trovitopolis's psychic, Orange
        _coin_guess(state, ev, lines, show)   #  5.7, 11-17: {"rounds": 3}; all right: the event's "gift_item" and "flag")
        return
    if ev.get("col_peon"):   # (Colosseum after the title: the coloured peon with a Johto starter you missed - col_post.py)
        from src.world import col_post
        key = col_post.peon(game)
        if not key:
            show(_resolve_lines(game, ev.get("done") or ["Nobody's here now."]))
            return
        ev = dict(ev, battle=ev["col_peon"][key], col_peon=None,
                  lines=[f"{col_post.peon_name(key)}: You again! You won't get this one!"] + list(ev.get("lines") or []))
        lines = _resolve_lines(game, ev["lines"])
        flag = None
    if ev.get("pay"):  # (an entry fee - before the battle it buys too: Alola's Battle Buffet, 11-30; the Pewter Museum's 50 ticket, FireRed; the Day Care Annex lady's $100 loan, ORAS)
        cost = int(ev["pay"])
        if getattr(story, "money", 0) < cost:
            show(_resolve_lines(game, ev.get("fail") or ["You don't have enough money."]))
            return
        story.money -= cost
        lines.append(f"{getattr(game, 'player_name', 'You')} paid ${cost}.")
    if ev.get("battle"):
        for item, qty in (ev.get("take_item") or {}).items():   # (handed over before the fight: Paldea's book on the Zero Lab's
            story.inventory[item] = max(0, story.inventory.get(item, 0) - qty)   #  pedestal, F12 12-14; it stays there if you lose)
        from src.world import col_post   # ("if_snagged": the team without the Shadow once it's snagged - Colosseum's second chance)
        t_info = dict(col_post.second_chance(game, ev["battle"]), _intro_lines=lines or None)
        if ev.get("quiz") and not story.story_flags.get(ev.get("quiz_flag") or "quiz_done"):   # (questions first, then the battle:
            area = story.current_area_key                                                      #  Opal's Gym Trainers, Shield 12-07)
            _run_quiz(state, ev, lines, show, done=lambda out: game.change_state(
                _start_event_battle(game, area, dict(t_info, _intro_lines=out or None), flag)))
            return
        game.change_state(_start_event_battle(game, story.current_area_key, t_info, flag))
        return
    if ev.get("sell_item"):  # (someone who buys one item off you, again and again: BW's shady man on Route 18 pays $10000 a
        it = ev["sell_item"]   #  Rare Bone - {"item", "price", "none": lines when you have none}; 11-29, Unova)
        if it.get("items"):   # ({"items": {item: price}}: he buys every one of them you carry - Undella's relic collector, B2W2)
            have = [(k, story.inventory.get(k, 0), int(v)) for k, v in it["items"].items() if story.inventory.get(k, 0) > 0]
            if not have:
                show(_resolve_lines(game, it.get("none") or ["You don't have any."]))
                return
            for k, n, v in have:
                story.inventory[k] = 0
                story.money = getattr(story, "money", 0) + n * v
                lines.append(f"You handed over {n} {forms.item_label(k).upper()} and received ${n * v}!")
            show(lines)
            return
        item, price = it["item"], int(it["price"])
        if story.inventory.get(item, 0) <= 0:
            show(_resolve_lines(game, it.get("none") or ["You don't have one."]))
            return
        story.inventory[item] -= 1
        story.money = getattr(story, "money", 0) + price
        lines.append(f"You handed over the {forms.item_label(item).upper()} and received ${price}!")
    if ev.get("starter"):  # (one of the Poke Balls on Oak's table: the starter screen, then the rival's first battle)
        from src.states.menus import StarterSelectionState
        reg = ev["starter"]
        if story.story_flags.get(f"received_starter_{reg.lower()}"):
            show(_resolve_lines(game, ev.get("done") or ["It's empty now."]))
            return
        if reg == "KANTO":
            story.story_flags["kanto_parcel_era"] = True  # (the FireRed opening: the Parcel, then the Pokedex)
        ids = story.get_region_start(reg).get("starters") or [1, 4, 7]
        if getattr(state, "room", None) and hasattr(state, "player"):   # (back where you stood afterwards: Elm's Lab, HGSS)
            game.walk_town_pos = (state.area_key, tuple(state.player), (0, 1))
            game.walk_town_room = (state.area_key, state.room)
        elif hasattr(state, "player") and hasattr(state, "area_key") and reg in ("UNOVA", "KALOS", "ALOLA"):   # (outdoors: Bianca's case at the Aspertia Outlook, B2W2; Tierno's at Aquacorde's cafe table, X, 11-29; Kukui on the outskirts' hill, USUM 11-30)
            game.walk_town_pos = (state.area_key, tuple(state.player), (0, 1))
            game.walk_town_room = None
        go = lambda: game.change_state(StarterSelectionState(game, starter_ids=ids, region=reg))
        if lines:
            state_show = getattr(state, "show_message", None) or getattr(state, "show_dialogue")
            state_show(lines, callback=go)
        else:
            go()
        return
    if ev.get("scene") == "giant_volcano":  # the Cinnabar Lab's machine: out to the volcano (src/world/mystery_dungeon.py)
        from src.world import mystery_dungeon
        mystery_dungeon.offer_scene(state, lines, show)
        return
    if ev.get("scene") == "giant_volcano_fall":  # ...and into it, as a Charmander
        from src.world import mystery_dungeon
        mystery_dungeon.fall(game)
        return
    if ev.get("scene") == "hall_of_fame":   # (the Hall of Fame: the team one by one, the group, Mom's call - then on; 11-19)
        from src.states.hall_of_fame import HallOfFameState
        from src.states.overworld import AreaTransitionState
        for c in ev.get("clear") or []:
            story.story_flags.pop(c, None)
        to = ev.get("travel")
        if ev.get("flag"):   # (11-26, Unova two years ago: the travel after it swaps the map before a scene's own flag is set -
            story.story_flags[ev["flag"]] = True   #  so the event sets it: past_hall_of_fame, the Journal's w1_m14)
        if to and ev.get("land"):   # ([room or None, x, y]: home into a room, as the plain travel event's "land": Nuvema's lab)
            _room, _lx, _ly = ev["land"]
            game.walk_town_pos = (to, (int(_lx), int(_ly)), (0, -1))
            game.walk_town_room = (to, _room) if _room else None
        after = list(lines or [])
        game.change_state(HallOfFameState(game, story.get_current_region(),
                                          lambda said: game.change_state(AreaTransitionState(game, to, initial_message=said + after))
                                          if to else show(said + after), call=ev.get("call", True)))   # ("call": False -
        #  no phone call after it: Hisui's credits, 12-02)
        return
    if ev.get("scene") == "xtransceiver":   # a story call on the Xtransceiver (B2W2's video phone, src/states/xtransceiver.py; 11-20)
        from src.states.xtransceiver import XtransceiverCallState

        def hung_up():
            if flag:
                story.story_flags[flag] = True
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        game.change_state(XtransceiverCallState(game, state, _fill_names(game, ev.get("caller") or "???"), ev.get("pic"),
                                                [_fill_names(game, x) for x in (ev.get("call") or lines or ["..."])], hung_up))
        return
    if ev.get("scene") == "pokestar":   # shoot a movie at Pokestar Studios (B2W2; src/states/pokestar.py; Jordan 11-20)
        from src.states.pokestar import MovieState, SCRIPTS

        def wrapped(said):
            if flag:
                story.story_flags[flag] = True
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
            say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
            if say and said:
                say(list(said))
        pick = next((s for s in SCRIPTS if s["key"] == ev.get("script")), None)
        game.change_state(MovieState(game, None, pick, wrapped))
        return
    if ev.get("scene") == "wally_catch":  # Wally catches his Ralts (src/states/hoenn.py)
        from src.states.hoenn import WallyCatchState

        def after():
            if flag:  # first, so arriving back doesn't start the scene again
                story.story_flags[flag] = True
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
            _run_story_event(state, dict(ev, scene=None, flag=None, lines=ev.get("after") or ["..."]), check, show)
        show_then = lines or ["..."]
        state_show = getattr(state, "show_message", None) or getattr(state, "show_dialogue")
        state_show(show_then, callback=lambda: game.change_state(WallyCatchState(game, after)))
        return
    if ev.get("gift_daily"):   # (a Mirage spot's hidden item: today's, once a day: src/world/soaring.py)
        from src.world import soaring as _soar
        _item = _soar.daily_item(story, ev["gift_daily"])
        story.inventory[_item] = story.inventory.get(_item, 0) + 1
        story.story_flags.pop("mirage_daily_ready", None)
        lines.append(f"{getattr(game, 'player_name', 'You')} found a {forms.item_label(_item).upper()}!")
    if ev.get("gift_cycle"):   # (one after another, then the last again and again: the S.S. Aqua captain's Plates, then Nuggets; HGSS)
        _cf = ev.get("cycle_flag") or "gift_cycle"
        _n = int(story.story_flags.get(_cf) or 0)
        _item = ev["gift_cycle"][min(_n, len(ev["gift_cycle"]) - 1)]
        story.story_flags[_cf] = _n + 1
        story.inventory[_item] = story.inventory.get(_item, 0) + 1
        lines.append(f"{getattr(game, 'player_name', 'You')} received the {forms.item_label(_item).upper()}!")
    if ev.get("show_request"):   # (Lady Selphy, Resort Gorgeous, FireRed: she wishes to see one of the Pokemon you've caught; bring
        lines += _show_request(game, ev["show_request"])   #  it along and she gives one of her rewards at random, then wishes for another)
    _give_items(game, story, ev, lines)
    for item, qty in (ev.get("take_item") or {}).items():
        story.inventory[item] = max(0, story.inventory.get(item, 0) - qty)
    if ev.get("heal"):  # a nurse in a building (Silph Co.): like a Pokemon Center
        from src.states.overworld.area_transition import heal_team
        heal_team(game)
    if ev.get("reset_area"):  # Mt. Battle: start the mountain over (its trainers can be fought again)
        story.defeated_trainers.pop(story.current_area_key, None)
        for f in ev.get("clear_flags", []):
            story.story_flags.pop(f, None)
    for f in ev.get("unset_flags", []):   # (a reset panel: the Key Lair's crates back where they started, 11-21)
        story.story_flags.pop(f, None)
    for f, v in (ev.get("flag_values") or {}).items():   # (a flag set to a value: the Key Lair's far panel lays the crates out clear)
        story.story_flags[f] = v
    if ev.get("shake") and hasattr(state, "shake"):   # (the building shakes: the Key Lair's voltage raised, 11-21)
        state.shake(ev["shake"] if isinstance(ev["shake"], int) and ev["shake"] > 1 else 700)
    lines += _teach_move(game, ev.get("teach"))
    lines += story.evolve_party(ev.get("evolve"))  # Kubfu at the Towers of Two Fists
    if ev.get("purify") == "choose":  # Orre's Relic Stone: purify one Shadow Pokemon, if you want to
        _choose_purify(state, lines, show)
        return
    if ev.get("purify"):
        names = story.purify_shadow()
        lines += ([f"{n}'s heart opened! It's no longer a Shadow Pokemon." for n in names]
                  or ["None of your Pokemon need purifying right now."])
        if names:
            lines += _evolve_due(game, names)
    if ev.get("odd_egg"):  # (Route 34's Day-Care Man: seven Odd Eggs, one a day after the last hatches - src/world/odd_egg.py)
        from src.world import odd_egg as _odd
        _sp = _odd.talk(game, lines)
        if _sp:
            ev = dict(ev, gift_egg=_sp)
    if ev.get("gift_egg"):  # an Egg to hatch on your travels (Lavaridge's old woman: Wynaut, as in the games)
        from src.pokemon import breeding
        _sp = ev["gift_egg"]
        if isinstance(_sp, list):   # (one of these at random: Jacq's Egg in Kitakami, a Sinnoh first partner)
            import random as _rnd
            _sp = _rnd.choice(_sp)
        breeding.gift_egg(game, _sp)
        lines.append(f"{game.player_name} received an Egg!")
    gift = story_events.gift_for_starter(ev.get("gift_pokemon"), _region_starter_id(game))
    if gift:
        if ev.get("max_party") and len([p for p in story.player_team if p]) > int(ev["max_party"]):   # (HGSS's Elder: room for it)
            show(_resolve_lines(game, ev.get("full") or ["You have no room in your party for it."]))
            return
        before = len(story.player_team)
        for _g in (gift if isinstance(gift, list) else [gift])[:-1]:   # (several at once: Birch's two unpicked starters, 11-24)
            lines.append(story_events.gift_pokemon(game, _g, ev.get("gift_level"), ev.get("gift_held"),
                                                   ev.get("gift_ability"), bool(ev.get("gift_no_shiny"))))
        gift = gift[-1] if isinstance(gift, list) else gift
        before = len(story.player_team)
        lines.append(story_events.gift_pokemon(game, gift, ev.get("gift_level"), ev.get("gift_held"),
                                               ev.get("gift_ability"), bool(ev.get("gift_no_shiny"))))   # (a set Ability: Route 6's Deerling)
        gm = ev.get("gift_moves")   # {"if": flag, "moves": [...], "else": [...]}: the Dragon Shrine's Dratini (Extreme Speed or Leer)
        if gm and len(story.player_team) > before:
            mon = story.player_team[-1]
            mv = gm["moves"] if story.story_flags.get(gm.get("if", "")) else gm.get("else") or []
            if mv:
                from src.pokemon import moves as _mvg
                pool = _mvg.move_pool(game, mon)
                for m in mv:
                    if m not in pool:
                        pool.append(m)
                mon.moves = list(mv)[:_mvg.MAX_MOVES]
    if flag:
        story.story_flags[flag] = True
    for f in ev.get("also_flags") or []:   # (more flags the same moment: 5.7's palace crash presses Lightning Island's two switches, 11-18)
        story.story_flags[f] = True
    if ev.get("swarm_news"):   # (Sandgem's little sibling: today's swarm from the TV news, once you have the National Pokedex - Platinum)
        from src.world import swarms as _swarms
        said = _swarms.news(game, ev["swarm_news"] if isinstance(ev["swarm_news"], str) else "SINNOH")   # (a region's own TV: "swarm_news": "HOENN")
        if said:
            show(_resolve_lines(game, said))
            return
    if ev.get("trade"):  # an in-game trade (Fortree's girl: a Spinda for her Skitty): your first one they want, for theirs
        tr = ev["trade"]   # {"want": species, "give": species, "item": what it holds}
        if isinstance(tr, list):   # (several trades on offer, each once: the first you can make - Duking's three, XD; 11-20)
            tr = next((t for t in tr if not story.story_flags.get(t.get("flag", ""))
                       and any(p and p.id == int(t["want"]) for p in story.player_team)), None) or {"want": -1, "give": 0}
            if tr.get("flag"):
                story.story_flags[tr["flag"]] = True
        from src.pokemon.data import Pokemon
        mine = next((i for i, p in enumerate(story.player_team) if p and p.id == int(tr["want"]) and not getattr(p, "is_egg", False)
                     and getattr(p, "special", None) != "rowdy_pikachu"), None)   # (Yellow's partner is never traded)
        if mine is None:
            if flag:   # (no trade made: they'll ask again next time - 11-19, a failed ask used to use the trade up)
                story.story_flags.pop(flag, None)
            show(_resolve_lines(game, ev.get("fail") or ["You don't have the Pokemon they want."]))
            return
        old = story.player_team[mine]
        new = Pokemon(game.loader.fetch_specific(int(tr["give"])), game.assets, size_mult=2.5)
        new.level = int(tr["level"]) if tr.get("level") else old.level   # (a trade's own level, as the game's: Black 2's Rotom Lv 60;
        if isinstance(tr.get("ivs"), dict):                                 #  and its own IVs - 11-30, a/1/6/3)
            new.ivs = {k: int(tr["ivs"].get(k, v)) for k, v in new.ivs.items()}
        new.current_hp = new.get_max_hp()
        new.caught_region = story.get_current_region()
        new.caught_area = story.current_area_key   # (Hisui 12-02: where it was caught)
        new.size = __import__("src.pokemon.data", fromlist=["roll_size"]).roll_size()   # (its size, kept from now)
        if tr.get("item"):
            new.held_item = tr["item"]
            from src.pokemon import items as _itemlib
            if _itemlib.holdable(tr["item"]):   # (a held item's copy is the Bag's: the Stick can be taken off and given back)
                story.add_item(tr["item"])
        new.traded = True   # (its first owner's: the Name Rater won't rename it, as in the games)
        if tr.get("moves"):   # (its own moves, from the game: Duking's Larvitar knows Dragon Dance and Outrage)
            new.moves = list(tr["moves"])
        if tr.get("nickname"):   # (its first owner's name for it: Platinum's Kazza, Charap, Gaspar, Foppa; 11-19)
            new.nickname = tr["nickname"]
        story.player_team[mine] = new
        game.data.mark_seen(new.id)
        game.data.add_pokemon(new)
        lines.append(f"{old.display_name} was traded for {new.display_name}!")
    if ev.get("into_room"):   # (someone shows you into a room of this town: [room, x, y] - a Center 2F's link attendant, Orange 12-13)
        from src.states.overworld import AreaTransitionState
        _r, _x, _y = ev["into_room"]
        _say_then(state, _resolve_lines(game, list(lines)), lambda: (
            setattr(game, "walk_town_room", (story.current_area_key, _r)),
            setattr(game, "walk_town_pos", (story.current_area_key, (int(_x), int(_y)), (0, -1))),
            game.change_state(AreaTransitionState(game, story.current_area_key))))
        return
    if isinstance(ev.get("elevator"), dict):  # (any store's lift: {"area", "floors": [[label, room], ...], "lift_at": [x, y]}:
        from src.states.systems.pick_list import PickListState   # Trovito Dept. Store's panel, Orange 5.7, 11-17)
        from src.states.overworld import AreaTransitionState
        el = ev["elevator"]

        def ride_to(room):
            if room is None:
                show(_resolve_lines(game, ev.get("cancel") or ["The lift stays where it is."]))
                return
            label = next((f[0] for f in el["floors"] if f[1] == room), "")
            if el.get("car_flag"):   # (you ride in the car: its doors open on the floor picked; 5.7's dynamic warp, Kumquat Hotel)
                moved = story.story_flags.get(el["car_flag"]) != room
                story.story_flags[el["car_flag"]] = room
                if moved and hasattr(state, "shake"):
                    state.shake(500)
                show(_resolve_lines(game, (el.get("ride") or ["The lift hums..."]) if moved else []) + [f"This is {label}."])
                return
            at = next((f[2] for f in el["floors"] if f[1] == room and len(f) > 2), None) or el.get("lift_at") or (1, 2)   # (a floor's own spot by its lift door: the Kumquat Hotel's, 11-18)
            if isinstance(room, int):   # (a map of floors' lift: room is the floor you step out on, at its spot - FireRed's Silph Co. and
                game.arrive_floor = (el["area"], room, list(at))   #  Rocket Hideout lifts, whose car is a floor of its own per stop; 11-23)
                game.change_state(AreaTransitionState(game, el["area"], initial_message=(el.get("ride") or []) + [f"The lift stops at {label}."]))
                return
            game.walk_town_room = (el["area"], room)
            game.walk_town_pos = (el["area"], tuple(at), (0, 1))
            game.change_state(AreaTransitionState(game, el["area"], initial_message=[f"The lift stops at {label}."]))
        _pl = PickListState(game, state, "WHICH FLOOR?", [(f[0], f[1]) for f in el["floors"]], ride_to)
        _pl.at_now = story.story_flags.get(el["car_flag"]) if el.get("car_flag") else None   # (the floor the car is at)
        game.change_state(_pl)
        return
    if ev.get("elevator"):  # (Goldenrod Dept. Store's elevator attendant, Jordan 11-15 option B: the floors as a list)
        from src.states.systems.pick_list import PickListState
        floors = [("B1F", "B1F")] + [(f"{n}F", n) for n in range(1, 7)]

        def ride(to):
            if to is None:
                show(["Attendant: Do come again!"])
                return
            from src.states.overworld import AreaTransitionState
            if to == "B1F":
                game.arrive_floor = ("GOLDENROD_UNDERGROUND", 4, [18, 6])
                game.change_state(AreaTransitionState(game, "GOLDENROD_UNDERGROUND", initial_message=["The elevator hums down to B1F..."]))
                return
            room = "dept" if to == 1 else f"dept_{to}"
            game.walk_town_room = ("GOLDENROD_CITY", room)
            game.walk_town_pos = ("GOLDENROD_CITY", tuple(ev.get("lift_at") or (19, 3)), (0, 1))
            game.change_state(AreaTransitionState(game, "GOLDENROD_CITY", initial_message=[f"The elevator stops at {to}F."]))
        game.change_state(PickListState(game, state, "ELEVATOR", floors, ride))
        return
    if ev.get("feed"):  # (Moomoo Farm's sick Miltank, HGSS: feed it Oran Berries one at a time till it's well)
        fd = ev["feed"]; flags = story.story_flags
        if flags.get(fd["flag"]):
            show(_resolve_lines(game, ev.get("done") or ["It looks happy and healthy."]))
            return
        if story.inventory.get(fd["item"], 0) <= 0:
            show(_resolve_lines(game, lines + list(fd.get("fail") or ["It needs something to eat..."])))
            return
        story.inventory[fd["item"]] -= 1
        if story.inventory[fd["item"]] <= 0:
            story.inventory.pop(fd["item"], None)
        n = int(flags.get(fd["count"], 0)) + 1
        flags[fd["count"]] = n
        name = fd["item"].replace("_", " ").title()
        if n >= int(fd["need"]):
            flags[fd["flag"]] = True
            show(_resolve_lines(game, [f"You gave it a {name}.", *fd.get("well", ["It's full of energy again!"])]))
        else:
            show(_resolve_lines(game, [f"You gave it a {name}. It munched it up... ({n} of {fd['need']})", *fd.get("more", ["It still looks weak."])]))
        return
    if ev.get("size_record"):  # (Lake of Rage's Fishing Guru, HGSS's Magikarp record - Jordan 11-15: measured by its hidden strength,
        import random as _rnd   #  the sum of its six IVs, record starting at 130; shown as a length, never as IVs)
        flags = story.story_flags
        karps = [p for p in story.player_team if p and getattr(p, "id", None) == 129 and not getattr(p, "is_egg", False)]
        if not karps:
            show(_resolve_lines(game, lines + [_rnd.choice(["Bring me a Magikarp and I'll measure it! I'm after a record-breaker.",
                                                           "No Magikarp with you? Catch one in the lake and show me!"])]))
            return
        ivs = lambda p: dict(getattr(p, "ivs", {}) or {})
        best = max(karps, key=lambda p: sum(ivs(p).values()))
        total = sum(ivs(best).values())
        inch = lambda t: round(10 + t / 4, 1)
        record = int(flags.get("magikarp_record", 130))
        out = list(lines) + [f"Let's see that Magikarp... It measures {inch(total)} inches!"]
        if total > record:
            flags["magikarp_record"] = total
            story.inventory["ETHER"] = story.inventory.get("ETHER", 0) + 1
            out += [_rnd.choice(["Wow! That's a new record! It beats the old one at " + str(inch(record)) + " inches!",
                                 "Incredible! " + str(inch(total)) + " inches! The record's yours now!",
                                 "Now THAT is a Magikarp! A new record, no doubt about it!"]),
                    "Here, take this as a prize.", f"{getattr(game, 'player_name', 'You')} received an ETHER!"]
            fp = ev.get("first_prize")   # (Crystal's Elixir, on top: the first record you ever set - 11-19, the Johto re-audit)
            if fp and not flags.get("magikarp_first_prize"):
                flags["magikarp_first_prize"] = True
                story.inventory[fp] = story.inventory.get(fp, 0) + 1
                out += ["And since it's your first record, take this too!",
                        f"{getattr(game, 'player_name', 'You')} received an {fp.replace('_', ' ')}!"]
        else:
            out.append(_rnd.choice([f"Hmm... Not bad, but the record is {inch(record)} inches.",
                                    f"Close, but no record. The one to beat is {inch(record)} inches.",
                                    f"Respectable! Still, my record book says {inch(record)} inches."]))
            low_k, low_v = min(ivs(best).items(), key=lambda kv: kv[1]) if ivs(best) else (None, 99)
            if low_v < 17:
                said = {"SPEED": ["The one Ralph had was faster than that!", "Ralph's was quicker in the water, I tell you."],
                        "ATTACK": ["The one Ralph had hit harder than that!", "Ralph's Magikarp had more punch to its splash."],
                        "DEFENSE": ["The one Ralph had was tougher than that!", "Ralph's had scales like armor plating!"],
                        "SPATK": ["The one Ralph had had a sharper glint in its eye!"],
                        "SPDEF": ["The one Ralph had was steadier than that!", "Ralph's Magikarp never flinched at anything."],
                        "HP": ["The one Ralph had was hardier than that!", "Ralph's could flop around all day long!"]}.get(low_k)
                if said:
                    out.append(_rnd.choice(said))
        show(_resolve_lines(game, out))
        return
    if ev.get("salon"):  # (Goldenrod Tunnel's Pokemon Salon, HGSS: a haircut a day; the older brother's does more for its friendship)
        import datetime as _dt
        sal = ev["salon"]; today = _dt.date.today().isoformat()
        lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
        if story.story_flags.get(sal["key"]) == today:
            show(sal.get("again") or ["Sorry, one haircut a day. Come back tomorrow!"])
            return
        if lead is None:
            show(["Bring a Pokemon along and I'll make it look wonderful!"])
            return
        story.story_flags[sal["key"]] = today
        from src.pokemon import items as _items
        _items.friend_gain(lead, int(sal.get("gain", 5)))
        show(_resolve_lines(game, lines + [(sal.get("said") or "Snip, snip... There! {mon} looks happier already!").replace("{mon}", lead.display_name)]))
        return
    if ev.get("photo"):  # (the Memorial Photo Studio, option B: a picture of your team, kept in your Trainer stats)
        import datetime as _dt
        team = [p.display_name for p in story.player_team if p and not getattr(p, "is_egg", False)]
        story.story_flags.setdefault("photos", []).append({"date": _dt.date.today().isoformat(), "team": team, "place": str(story.current_area_key).split("_CITY")[0].replace("_", " ").title()})
        show(_resolve_lines(game, lines + ["Say cheese! ...Click!", f"A photo of you with {', '.join(team) or 'nobody'}. It's kept in your Trainer stats."]))
        return
    if ev.get("raffle"):  # Goldenrod Dept. Store 6F's Daily Drawing (HGSS): $300 a day; a Berry, a Poke Ball or (rarely) a TM
        import datetime as _dt, random as _rnd
        today = _dt.date.today().isoformat()
        if story.story_flags.get("goldenrod_raffle_day") == today:
            show(["Clerk: You've had today's draw. Please come again tomorrow!"])
            return
        if getattr(story, "money", 0) < 300:
            show(["Clerk: A draw is $300. Do come back when you have it!"])
            return
        story.money -= 300
        story.story_flags["goldenrod_raffle_day"] = today
        roll = _rnd.random()
        from src.pokemon import tms as _tms
        tm_pool = [k for k in ("TM068", "TM067", "TM069", "TM007", "TM075", "TM074") if k in (_tms.all_tms(game) if hasattr(_tms, "all_tms") else [k])]
        item = (_rnd.choice(["ORAN_BERRY", "PECHA_BERRY", "CHERI_BERRY", "RAWST_BERRY", "SITRUS_BERRY", "LUM_BERRY"]) if roll < 0.55 else
                _rnd.choice(["GREAT_BALL", "ULTRA_BALL", "NEST_BALL", "LUXURY_BALL", "QUICK_BALL"]) if roll < 0.9 else _rnd.choice(tm_pool or ["TM068"]))
        story.inventory[item] = story.inventory.get(item, 0) + 1
        from src.pokemon import forms as _forms
        show([f"{game.player_name} paid $300.", "Clerk: Round and round it goes... and the winner is...",
              f"Clerk: {_forms.item_label(item)}! Congratulations!"])
        return
    if ev.get("radio_quiz"):  # Goldenrod Radio Tower's Radio Card quiz: five YES / NO equations in a row (Jordan 11-15)
        if story.inventory.get("RADIO_CARD"):
            show(["Quiz lady: You've already won your Radio Card. Enjoy the shows!"])
            return
        from src.states.systems.yes_no_quiz import YesNoQuizState

        def quiz_done(won):
            if won:
                story.inventory["RADIO_CARD"] = 1
                show(["Quiz lady: Five in a row! Congratulations, you've won a Radio Card!",
                      "Your Pokegear can play the radio now! Tune in from the MENU."])
            else:
                show(["Quiz lady: Oh, so close! Try again any time."])
        game.change_state(YesNoQuizState(game, state, 5, quiz_done))
        return
    if ev.get("buena"):  # Buena's Password (HGSS): tell her today's password from her show, a point a day; prizes along the way
        import datetime as _dt
        from src.world import radio as _radio
        today = _dt.date.today().isoformat()
        if story.story_flags.get("buena_told") == today:
            show(["Buena: You've already told me today's password. Tune in again tomorrow!"])
            return
        if story.story_flags.get("buena_heard") != today:
            show(_resolve_lines(game, lines + ["Buena: Listen to my show on your Pokegear's radio, then come back and tell me the password!"]))
            return
        story.story_flags["buena_told"] = today
        pts = int(story.story_flags.get("buena_points", 0) or 0) + 1
        story.story_flags["buena_points"] = pts
        prizes = {1: ("ULTRA_BALL", 1), 3: ("FULL_HEAL", 2), 5: ("NUGGET", 1), 10: ("RARE_CANDY", 1), 20: ("PP_UP", 1), 30: ("MASTER_BALL", 1)}
        out = [f"Buena: '{_radio.password_today()}'? That's right! Here's a Blue Card point. You have {pts} now!"]
        if pts in prizes:
            item, n = prizes[pts]
            story.inventory[item] = story.inventory.get(item, 0) + n
            from src.pokemon import forms as _forms
            out.append(f"Buena: {pts} points! Here's a prize for you: {_forms.item_label(item)}!")
        show(out)
        return
    if ev.get("primo"):  # Violet City's TV star: a question a day, an Egg for a right answer (HGSS)
        _primo_quiz(state, lines, show)
        return
    if ev.get("primo_next"):
        story.story_flags["primo_eggs"] = int(story.story_flags.get("primo_eggs", 0) or 0) + 1
    if ev.get("trivia"):  # Mossdeep's Hex Maniac: a daily question about one of your badges (Jordan, 11-13)
        _badge_trivia(state, lines, show)
        return
    if ev.get("craft"):  # made from what you bring (Shoal Cave's old man: four Shoal Salt and four Shoal Shells, a Shell Bell)
        cr = ev["craft"]   # {"needs": {item: count}, "gives": item}
        if any(story.inventory.get(k, 0) < n for k, n in cr["needs"].items()):
            show(_resolve_lines(game, ev.get("fail") or ["You don't have everything that's needed yet."]))
            return
        for k, n in cr["needs"].items():
            story.inventory[k] -= n
            if story.inventory[k] <= 0:
                story.inventory.pop(k, None)
        story.inventory[cr["gives"]] = story.inventory.get(cr["gives"], 0) + 1
        from src.pokemon import forms as _forms
        lines.append(f"{game.player_name} received the {_forms.item_label(cr['gives']).upper()}!")
    if ev.get("quiz"):  # HGSS's Dragon Shrine: the Elder's questions, one menu each ({"q", "options", "right"}); answered,
        _run_quiz(state, ev, lines, show)   #  "quiz_flag" is set (and "<quiz_flag>_perfect" when all were right the first time)
        return
    if ev.get("barrage") and hasattr(state, "barrage_start"):   # (Team Star's Star Barrage, Paldea 12-07: their base's Pokemon
        state.barrage_start(ev["barrage"], intro=_resolve_lines(game, lines))   #  at you three at a time, on the clock -
        return                                                                    #  wild_walkup.barrage_start)
    if ev.get("give_badge"):  # a badge given outside its Gym's battle (HGSS: Clair's Rising Badge, at the Dragon Shrine)
        lines += _give_badge(game, ev["give_badge"])
    if ev.get("tutor"):  # a move tutor (Pacifidlog's Explosion man): {"move", "like": a TM move whose learners can learn it too,
        tu = ev["tutor"]   #   "choices": [moves] for a menu (Crystal's Goldenrod tutor), "min_friend": it must love you (Grandma Wilma),
                           #   "coins", "take": items}; you pick which Pokemon learns it (Jordan 11-16)

        def teach(head):
            if ev.get("tutor_repeat"):
                _tutor_again(state, ev, show)
                return
            if tu.get("choices"):
                from src.states.systems.pick_list import PickListState

                def chose(mv):
                    if mv is None:
                        show(_resolve_lines(game, ev.get("cancel") or ["Come back any time!"]))
                        return
                    _tutor_flow(state, dict(tu, move=mv, like=mv, take=(tu.get("costs") or {}).get(mv, tu.get("take")),   # ("costs": each move's own price - Platinum's Shards;
                                            bp=(tu.get("bp_costs") or {}).get(mv, tu.get("bp"))), ev, [], show)        #  "bp_costs": each move's BP - HGSS's Frontier Access)
                game.change_state(PickListState(game, state, "WHICH MOVE?", [(m.replace("-", " "), m) for m in tu["choices"]], chose))
                return
            _tutor_flow(state, tu, ev, head, show, flag=flag)
        _tutor_or_tm(state, ev, lines, teach)   # (their moves as TMs too: learn now, or buy the TM - Jordan 11-19)
        return
    if ev.get("friend_check"):  # (Goldenrod's friendship checker, HGSS: how your first Pokemon feels about you)
        lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
        f = max(int(getattr(lead, "friendship", 0) or 0), int(getattr(lead, "affection", 0) or 0)) if lead else 0
        name = getattr(lead, "display_name", "Your Pokemon") if lead else "Your Pokemon"
        lines += [f"{name} looks really happy! It must love you a lot." if f >= 200 else
                  f"{name} seems to trust you." if f >= 150 else
                  f"{name} is getting used to you. Keep at it!" if f >= 70 else
                  f"{name} doesn't seem very close to you yet. Treat it kindly!"]
    if ev.get("friend_tm"):  # once a week: Return for a first Pokemon that likes you, Frustration if not (Pacifidlog, Emerald)
        import datetime as _dt
        week = _dt.date.today().isocalendar()[:2]
        key = ev["friend_tm"]
        if story.story_flags.get(key) == list(week):
            show(_resolve_lines(game, ev.get("wait") or ["Come back next week!"]))
            return
        from src.pokemon import evolution as _evo
        lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
        fond = lead is not None and (getattr(lead, "friendship", 0) >= _evo.FRIENDSHIP_CATCHES or getattr(lead, "affection", 0) >= 150)
        tm = (ev.get("tms") or ["TM274", "TM273"])[0 if fond else 1]  # (Return, Frustration; "tms": the TMs a place gives instead)
        story.story_flags[key] = list(week)
        story.inventory[tm] = story.inventory.get(tm, 0) + 1
        lines += ([f"Your {lead.display_name} looks so happy with you. This TM's for you: Return!"] if fond
                  else ["Your Pokemon doesn't seem very close to you... Here, this TM suits it: Frustration."])
        lines.append(f"{game.player_name} received {tm}!")
    if ev.get("ball_swap"):  # your Poke Ball for their ball (Virbank Complex's Roughneck: a Great Ball, once a day - B2W2, 11-20)
        if getattr(story, "balls_left", 0) <= 0:
            show(_resolve_lines(game, ev.get("fail") or ["You don't have a Poke Ball to trade."]))
            return
        story.balls_left -= 1
        give = ev["ball_swap"]
        story.inventory[give] = story.inventory.get(give, 0) + 1
        from src.pokemon import forms as _forms
        lines.append(f"{game.player_name} traded a POKE BALL for the {_forms.item_label(give).upper()}!")
    if ev.get("swap"):  # a trade of items (Route 124's Treasure Hunter: a Shard for its evolution stone), as often as you like
        owned = [k for k in ev["swap"] if story.inventory.get(k, 0) > 0]   # (a list: several items for one - Violet's Shard
        if not owned:                                                       #  trader, three Berries a Shard, HGSS; 12-13)
            show(_resolve_lines(game, ev.get("fail") or ["You don't have anything they want."]))
            return
        from src.pokemon import forms as _forms

        def trade(have, head):
            if have is None:
                show(_resolve_lines(game, ev.get("cancel") or ["Come back any time!"]))
                return
            give = ev["swap"][have]
            gives = list(give) if isinstance(give, (list, tuple)) else [give]
            story.inventory[have] -= 1
            if story.inventory[have] <= 0:
                story.inventory.pop(have, None)
            for it in gives:
                story.inventory[it] = story.inventory.get(it, 0) + 1
            got = ", ".join(_forms.item_label(it).upper() for it in gives)
            show(head + [f"{game.player_name} traded the {_forms.item_label(have).upper()} for the {got}!"])
        if len(owned) > 1 and ev.get("swap_pick"):   # (more than one kind to trade: which one? - the game's own menu)
            from src.states.systems.pick_list import PickListState
            head = list(lines)
            game.change_state(PickListState(game, state, str(ev.get("swap_pick")), [(_forms.item_label(k).upper(), k) for k in owned],
                                            lambda k: trade(k, head)))
            return
        trade(owned[0], lines)
        return
    if ev.get("judge"):  # the Judge (ORAS's Battle Resort, now at the Frontier): your first Pokemon's potential, from its IVs
        lines += judge_lines(game)
    if ev.get("medal_rally"):  # Mr. Medal at a Pokemon Center: the Medals you've earned (B2W2; src/world/medals.py)
        from src.world import medals
        lines += medals.hand_out(story)
    if ev.get("badges"):  # Mossdeep's Hex Maniac: she reads your badges
        got = list(story.badges.get(story.get_current_region(), []) or [])
        lines.append(f"You have {len(got)} badge{'s' if len(got) != 1 else ''} here: " + ", ".join(str(b).title() for b in got) + "."
                     if got else "You don't have a single badge from this region yet!")
        if got:
            lines.append("Each one still glows with the strength of the Pokémon that won it with you.")
    if ev.get("block_taste"):  # Mossdeep's husband: the Pokeblock colour your first Pokemon likes, by its type
        lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
        if lead is not None:
            from src.pokemon import contest as _ct
            cat = _ct.move_category((getattr(lead, "types", None) or ["NORMAL"])[0])
            col = {"COOL": "red", "BEAUTY": "blue", "CUTE": "pink", "SMART": "green", "TOUGH": "yellow"}[cat]
            lines.append(f"Hmm... Your {lead.display_name} likes {col} Pokéblocks. I'm sure of it!")
    if ev.get("memory"):  # the Memory Girl (ORAS, outside Lilycove's Pokemon Center): what your lead Pokemon remembers
        lines += _memories(game)
    if ev.get("daily_gift"):  # one a day (Jordan, 11-12: the Weather Institute's receptionist and her weather rocks):
        dg = ev["daily_gift"]  # {"key": its record, "items": [...], "order": true (in turn) or random, "wait": lines}
        import datetime as _dt
        import random as _rnd
        today = _dt.date.today().isoformat()
        rec = dict(story.story_flags.get(dg["key"]) or {"day": "", "n": 0})
        if rec["day"] == today:
            show(_resolve_lines(game, dg.get("wait") or ["Come back tomorrow!"]))
            return
        items = dg["items"]
        item = items[rec["n"] % len(items)] if dg.get("order") else _rnd.choice(items)
        story.inventory[item] = story.inventory.get(item, 0) + dg.get("count", 1)   # (count: two at once, the Berry Master's)
        story.story_flags[dg["key"]] = {"day": today, "n": rec["n"] + 1}
        from src.pokemon import forms as _forms
        lines.append(f"{game.player_name} received the {_forms.item_label(item).upper()}!")
    if ev.get("loto"):   # (the Lottery Corner, ORAS 12-13: one ticket a day; its last digits against your Pokemon's ID numbers)
        lines += _loto_draw(game, ev["loto"])
    if ev.get("place") and hasattr(state, "player") and not hasattr(state, "run"):  # (in town: you stand there after: Lavaridge's hot springs)
        state.player = tuple(ev["place"])
        state.anim = 0
        if hasattr(state, "_remember"):
            state._remember()
    for k in ev.get("clear", []):   # (story flags it unsets: the Hall of Fame's, used once per title)
        story.story_flags.pop(k, None)
    if ev.get("minigame") == "pikachu_beach":   # (Yellow's Summer Beach House, Route 19: the rowdy Pikachu surfs; Jordan 11-16)
        from src.pokemon import rowdy
        if not rowdy.in_party(story):
            show(_resolve_lines(game, ["Surfin' Dude: Yo! Got a Pikachu that can ride the waves? Bring it by and you can surf, dude!"]))
            return
        from src.minigames.beach import PikachuBeach, BEST_FLAG

        def done(_won):
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        best = int(story.story_flags.get(BEST_FLAG, 0) or 0)
        lines = list(lines) + ["Surfin' Dude: Your Pikachu's itching to surf! Hit those waves, dude!"] + (
            [f"Surfin' Dude: Best score so far: {best}. Can you beat it?"] if best else [])
        _say_then(state, lines, lambda: game.change_state(PikachuBeach(game, done, partner=25, team=[25])))
        return
    if ev.get("minigame") == "mantine_surf":   # (USUM's Mantine Surf, Alola's beaches: src/minigames/mantine_surf.py; Jordan 11-30)
        from src.minigames.mantine_surf import MantineSurf

        def surfed(won):
            if won and ev.get("travel"):   # (the ride is the trip: on the far beach)
                from src.states.overworld import AreaTransitionState
                game.change_state(AreaTransitionState(game, ev["travel"], initial_message=["Mantine dropped you off on the beach!"]))
                return
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        _say_then(state, list(lines), lambda: game.change_state(MantineSurf(game, surfed, course=ev.get("course", 1))))
        return
    if ev.get("minigame") == "balloon_race":   # (Legends: Arceus's balloon races on Braviary: src/minigames/balloon_race.py;
        from src.minigames.balloon_race import BalloonRace   #  Hisui, Jordan 12-02. "prize" {item: n} once, on the first win:
                                                             #  "prize_flag")

        def raced(won):
            out = []
            pf = ev.get("prize_flag")
            if won and pf and not story.story_flags.get(pf):
                story.story_flags[pf] = True
                for k, n in (ev.get("prize") or {}).items():
                    story.add_item(k, int(n))
                    out.append(f"{game.player_name} received {int(n)} {forms.item_label(k).upper()}!")
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
            if out:
                show(_resolve_lines(game, (ev.get("won") or []) + out))
        _say_then(state, list(lines), lambda: game.change_state(BalloonRace(game, raced, course=ev.get("course", "ha_area01"))))
        return
    if ev.get("minigame") == "target_practice":   # (Legends: Arceus's target practice, request #26: src/minigames/target_practice.py;
        from src.minigames.target_practice import TargetPractice   #  Hisui, Jordan 12-02. "prize" {item: n} once, on the
                                                                   #  first win: "prize_flag")

        def thrown(won):
            out = []
            pf = ev.get("prize_flag")
            if won and pf and not story.story_flags.get(pf):
                story.story_flags[pf] = True
                for k, n in (ev.get("prize") or {}).items():
                    story.add_item(k, int(n))
                    out.append(f"{game.player_name} received {int(n)} {forms.item_label(k).upper()}!")
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
            if out:
                show(_resolve_lines(game, (ev.get("won") or []) + out))
        _say_then(state, list(lines), lambda: game.change_state(TargetPractice(game, thrown)))
        return
    if str(ev.get("minigame") or "").startswith("scalchop_"):   # (Scalchop Island's festival events, the Decolore Islands:
        from src.minigames import scalchop   #  src/minigames/scalchop.py; "win_flag" set and "won" said on a win, D3 12-20)

        def back():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        scalchop.play(state, ev, back, lambda out: show(_resolve_lines(game, out)), lambda go: _say_then(state, list(lines), go))
        return
    if ev.get("minigame") == "storm_rescue":   # (the Pirate Isles' storm, the Decolore Islands: src/minigames/storm_rescue.py; "win_flag"
        from src.minigames import storm_rescue   #  set and "won" said on a win, D4 12-21)

        def back():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        storm_rescue.play(state, ev, back, lambda out: show(_resolve_lines(game, out)), lambda go: _say_then(state, list(lines), go))
        return
    if ev.get("minigame") == "string_swing":   # (Wayfarer Island's Caterpie, the Decolore Islands: src/minigames/string_swing.py, D5a 12-21)
        from src.minigames import string_swing

        def back():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        string_swing.play(state, ev, back, lambda out: show(_resolve_lines(game, out)), lambda go: _say_then(state, list(lines), go))
        return
    if ev.get("minigame") == "code_door":   # (the deserted island's stone door, the Decolore Islands: src/minigames/code_door.py, D6 12-21)
        from src.minigames import code_door

        def back():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        code_door.play(state, ev, back, lambda out: show(_resolve_lines(game, out)), lambda go: _say_then(state, list(lines), go))
        return
    if ev.get("minigame") == "pokemon_sumo":   # (Harvest Island's festival ring, the Decolore Islands: src/minigames/pokemon_sumo.py, D5b 12-21)
        from src.minigames import pokemon_sumo

        def back():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        pokemon_sumo.play(state, ev, back, lambda out: show(_resolve_lines(game, out)), lambda go: _say_then(state, list(lines), go))
        return
    if ev.get("minigame") == "poke_finder":   # (the Rotom Dex's camera at a USUM photo spot: src/minigames/poke_finder.py;
        from src.minigames.poke_finder import PokeFinder   #  Alola after closing, A5)

        def snapped(_won):
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        _say_then(state, list(lines), lambda: game.change_state(PokeFinder(game, snapped, spot=ev.get("spot"), mons=ev.get("mons"))))
        return
    if ev.get("minigame") == "delta_ending":   # (Hoenn G12 D: the Delta Episode's ending on Omega Ruby's own 3D stages with 2D
        from src.states.delta_ending import DeltaEnding   #  people - src/states/delta_ending.py; Jordan via the hub 12-14)

        def ended():
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        _say_then(state, list(lines), lambda: game.change_state(DeltaEnding(game, ended)))
        return
    if ev.get("minigame") == "ultra_warp_ride":   # (USUM's Ultra Warp Ride, from the Ultra Wormhole: src/minigames/ultra_warp_ride.py;
        from src.minigames.ultra_warp_ride import UltraWarpRide, FLAG as _WR   #  Alola batch 14c)

        def rode(won):
            land = game.story_manager.story_flags.get(_WR)
            if won and isinstance(land, dict) and land.get("area"):   # (the ride is the trip: in the world you dived into)
                from src.states.overworld import AreaTransitionState
                game.change_state(AreaTransitionState(game, land["area"], initial_message=["You came out of the warp hole..."]))
                return
            if hasattr(state, "is_resuming"):
                state.is_resuming = True
            game.change_state(state)
        _say_then(state, list(lines), lambda: game.change_state(UltraWarpRide(game, rode)))
        return
    if ev.get("choose"):   # (pick one, kept as a story flag: {"flag", "ask", "choices": [{"text", "value"}], "done": [...]} - the Johto
        from src.states.systems.pick_list import PickListState   #  Safari Zone's Area Setup, which of its twelve layouts you walk into; 11-16)
        ch = ev["choose"]
        rows = [(o["text"], o["value"]) for o in ch.get("choices", [])]

        def picked(v):
            if v is None:
                show(_resolve_lines(game, ch.get("cancel") or ["Come back any time."]))
                return
            price = int(ch.get("price") or 0)   # (a pick that costs money: Trovitopolis's rooftop Egg seller, pokeorange; 11-19)
            if price and story.money < price:
                show(_resolve_lines(game, ch.get("poor") or ["You don't have enough money."]))
                return
            if ch.get("egg") and len([p for p in story.player_team if p]) >= 6:
                show(_resolve_lines(game, ch.get("full") or ["Your party is full. Make room first!"]))
                return
            story.money -= price
            story.story_flags[ch["flag"]] = v
            if ev.get("flag") and ev.get("flag") != ch["flag"]:   # (the event's own flag too: once a day for Gateon's Eevee expert, 11-19)
                story.story_flags[ev["flag"]] = True
            got = []
            if ch.get("gift"):   # (the pick is an item you get: the Bay Cave's fossil, Helix or Dome, Orange 5.7; Jordan 11-17)
                story.inventory[v] = story.inventory.get(v, 0) + 1
                got = [f"{getattr(game, 'player_name', 'You')} found the {forms.item_label(v).upper()}!"]
            elif ch.get("pokemon"):   # (the pick is a Pokemon: Professor Birch's bag on Route 101, ORAS's other starters; 11-19)
                got = [story_events.gift_pokemon(game, int(v), ch.get("level", 5), ch.get("held"), no_shiny=bool(ch.get("no_shiny")))]
                for _it, _q in (ch.get("items") or {}).items():   # (and items with it: Pikachu Valley's cap Pikachu + the Pikachu Cap)
                    story.inventory[_it] = story.inventory.get(_it, 0) + int(_q)
            elif ch.get("egg"):   # (the pick is an Egg to hatch: the rooftop seller's babies)
                from src.pokemon import breeding
                from src.pokemon.data import Pokemon
                egg = Pokemon(game.loader.fetch_specific(int(v)), game.assets, size_mult=2.5)
                egg.level, egg.xp = 1, 0
                egg.caught_region = story.get_current_region()
                egg.moves, egg.move_pool = [], []
                breeding.make_unhatched(game, egg)
                story.player_team.append(egg)
                got = [f"{getattr(game, 'player_name', 'You')} received an Egg!"]
            show(_resolve_lines(game, got + list(ch.get("done") or ([] if got else ["All set!"]))))
        _say_then(state, lines, lambda: game.change_state(PickListState(game, state, ch.get("ask") or "WHICH ONE?", rows, picked)))
        return
    if ev.get("gift_shadow"):   # (a Shadow Pokemon handed over, its heart shut like a snagged one's: Hordel's Togepi, XD)
        from src.pokemon.data import Pokemon
        from src.world import shadow as _sh
        gs = ev["gift_shadow"]
        mon = Pokemon(game.loader.fetch_specific(int(gs["id"])), game.assets, size_mult=2.5)
        mon.level = int(gs.get("level") or mon.level)
        mon.current_hp = mon.get_max_hp()
        got = [ln.replace("Gotcha! ", "").replace("was snagged", "was handed over") for ln in _sh.receive_snagged(game, mon)]
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        show(lines + got)
        return
    if ev.get("miror_b"):   # (Orre: Miror B. with the Shadow Pokemon you missed - src/world/miror_radar.py)
        from src.world import miror_radar
        if miror_radar.where(game) != story.current_area_key:
            show(lines + ["Nobody's here but the wind."])
            return
        _say_then(state, lines, lambda: game.change_state(_start_event_battle(game, story.current_area_key, miror_radar.battle_info(game), None)))
        return
    if ev.get("greevil_rematch"):   # (XD: Greevil again - XD001 first if it got away, else his team with your snagged ones'
        from src.world import xd_post   #  stand-ins: src/world/xd_post.py)
        gr = ev["greevil_rematch"]
        if not story.story_flags.get("snagged_shadow_lugia") and gr.get("lugia"):
            info = dict(gr["lugia"], _intro_lines=lines + list(gr.get("lugia_lines") or []))
        else:
            info = dict(xd_post.greevil_battle(game, gr), _intro_lines=lines + list(gr.get("team_lines") or []))
        game.change_state(_start_event_battle(game, story.current_area_key, info, None))
        return
    if ev.get("snack_tray"):   # (XD's Poke Snacks: a Poke Spot's tray - src/world/poke_snacks.py)
        from src.world import poke_snacks
        poke_snacks.tray_event(state, ev, lines, show)
        return
    if ev.get("munchlax_owner"):   # (Gateon's herbalist: his Munchlax ate your snacks - 10 back and a herb)
        if not story.story_flags.get("munchlax_ate"):
            show(_resolve_lines(game, ev.get("done") or ["..."]))
            return
        import random as _rnd
        herb = _rnd.choice(["ENERGY_POWDER", "ENERGY_ROOT", "HEAL_POWDER", "REVIVAL_HERB"])
        story.story_flags.pop("munchlax_ate", None)
        story.add_item("POKE_SNACK", 10)
        story.add_item(herb, 1)
        show(_resolve_lines(game, lines + [f"{getattr(game, 'player_name', 'You')} received 10 Poke Snacks and a {forms.item_label(herb).upper()}!"]))
        return
    if ev.get("xd_colosseum"):   # (XD's Orre Colosseum after the title: seven rounds of four - src/world/xd_colosseum.py)
        from src.world import xd_colosseum
        xd_colosseum.start(state, ev, lines, show)
        return
    if ev.get("purify_chamber"):   # (XD's Purify Chamber at the HQ Lab: nine sets, tempo, steps - src/world/purify_chamber.py)
        from src.states.systems.purify_chamber import PurifyChamberState
        _say_then(state, lines, lambda: game.change_state(PurifyChamberState(game, state, show)))
        return
    if ev.get("battle_cd_player"):   # (XD's Battle CDs, played at the HQ Lab: pick one you own - src/world/battle_cd.py)
        from src.world import battle_cd
        from src.states.systems.pick_list import PickListState
        can = battle_cd.choices(game)
        if not can:
            show(lines + ["You don't have any Battle CDs yet. They're hidden all over Orre."])
            return

        def play(key):
            if key is None:
                show(["The Battle CD player hums quietly."])
                return
            _say_then(state, battle_cd.describe(game, key), lambda: game.change_state(battle_cd.start(game, key)))
        _say_then(state, lines, lambda: game.change_state(PickListState(game, state, "WHICH CD?", can, play)))
        return
    if ev.get("lift"):   # (a building's lift, Black 2's Castelia towers, 11-20: [[floor label, room, x, y], ...]: pick a floor, step out there)
        from src.states.systems.pick_list import PickListState
        here = getattr(state, "room", None)
        rows = [(f[0], f) for f in ev["lift"] if f[1] != here]

        def ride(f):
            game.change_state(state)
            if f is None or not hasattr(state, "_go"):
                return
            state._go(f[1], "LIFT")
            state.player = state.anim_from = state.partner = state.partner_from = (int(f[2]), int(f[3]))
            state.facing = (0, 1)
            state._remember()
        _say_then(state, lines, lambda: game.change_state(PickListState(game, state, ev.get("ask") or "WHICH FLOOR?", rows, ride)))
        return
    if ev.get("travel_choices"):   # (a guide who takes you on: [{"text", "to", "requires": [...]}], the ones you may take; Mt. Silver)
        from src.states.systems.pick_list import PickListState
        from src.states.overworld import AreaTransitionState
        _ok = [o for o in ev["travel_choices"] if all(check(c) for c in o.get("requires", []))]
        can = [(o["text"], "@" + o["text"] if o.get("land_floor") else o["to"]) for o in _ok]   # ("land_floor": [floor, x, y] - Mt. Battle's
        lands = {"@" + o["text"]: (o["to"], o["land_floor"]) for o in _ok if o.get("land_floor")}   #  reception, back up to an area you reached)
        _rides = {o["to"]: o["ride"] for o in _ok if o.get("ride")}   # ("ride": a ride scene on the way; "land": [room or None, x, y]
        _lands_at = {o["to"]: o["land"] for o in _ok if o.get("land")}   #  in a walked town - Mr. Briney's boat, Hoenn G11)
        if not can:
            show(lines or ["..."])
            return

        def go(to):
            if to is None:
                show(_resolve_lines(game, ev.get("cancel") or ["Take care out there."]))
                return
            if to in lands:
                to, _land = lands[to]
                game.arrive_floor = (to, _land[0] if isinstance(_land[0], str) else int(_land[0]), [int(_land[1]), int(_land[2])])   # (or a
                #  room by its name: Area Zero's warp panels, station to station, F12 12-14)
            if to in _lands_at:
                _room, _lx, _ly = _lands_at[to]
                game.walk_town_pos = (to, (int(_lx), int(_ly)), (0, -1))
                game.walk_town_room = (to, _room) if _room else None
            game.change_state(AreaTransitionState(game, to, ride=_rides.get(to) or False))
        _say_then(state, lines, lambda: game.change_state(PickListState(game, state, ev.get("ask") or "WHERE TO?", can, go)))
        return
    if ev.get("travel"):  # (and off you go: Fallarbor's rival takes you back to Mauville)
        from src.states.overworld import AreaTransitionState
        to = ev["travel"]
        if to == "@ferry":   # (a ferry's sailor: on to the other port from the one you boarded at, the area's "ferry" map:
            areas = game.loader.area_data.get("STORY_PROGRESSION", {})   # the S.S. Tidal)
            ship = getattr(state, "area_key", None) or story.current_area_key   # (the ship you're walking on: Jordan 11-15, a stale
            if not (areas.get(ship) or {}).get("ferry"):                       #  area key after a reload sent the sailor's trip back to the ship)
                ship = next((k for k, a in areas.items() if isinstance(a, dict) and a.get("ferry") and k in (story.current_area_key, story.last_area_key)), ship)
            ferry = (areas.get(ship) or {}).get("ferry") or {}
            to = ferry.get(story.last_area_key) or ferry.get(story.story_flags.get(f"ferry_from_{ship}"))
            if not to or to == ship:
                to = next((v for v in ferry.values() if v != ship), story.last_area_key)
        if ev.get("land"):   # ([room or None, x, y]: set down at that spot of the place, inside one of its rooms: Valencia Park's
            room, lx, ly = ev["land"]   # Stun Spore takes you to the Center, Orange 5.7; 11-17)
            game.walk_town_pos = (to, (int(lx), int(ly)), (0, -1))
            game.walk_town_room = (to, room) if room else None
        if ev.get("land_floor"):   # ([floor, x, y]: set down on that floor of a walked map, a room of a route being a floor:
            fl, lx, ly = ev["land_floor"]   # Navel Mountain's cable car, station to station; Orange 5.7, 11-17)
            game.arrive_floor = (to, int(fl), [int(lx), int(ly)])
        game.change_state(AreaTransitionState(game, to, initial_message=lines or None, ride=ev.get("ride")))   # ("ride": a ride
        return                                                                                       #  scene on the way, area_transition.ride_scene)
    show(lines or ["..."])



def _coin_guess(state, ev, lines, show):
    """Which hand is the coin in? Left or right, ev["coin_guess"]["rounds"] times in a row (a fresh hand each round). All
    right: ev's "gift_item" and "flag" (the event run again without the game); one wrong: ev's "fail_guess" lines, and you
    may try again any time. (Trovitopolis's psychic father, Orange 5.7, 11-17: the closest simple version of his test.)"""
    import random as _rnd
    from src.states.systems.pick_list import PickListState
    game = state.game
    rounds = int(ev["coin_guess"].get("rounds") or 3)

    def ask(i):
        if i == rounds:
            done = dict(ev, coin_guess=None, lines=_resolve_lines(game, ev.get("win") or ["Correct every time!"]))
            _run_story_event(state, done, lambda c: True, show)
            return
        coin = _rnd.choice(("LEFT", "RIGHT"))

        def chose(v):
            if v is None:
                show(_resolve_lines(game, ev.get("cancel") or ["Come back any time."]))
            elif v != coin:
                show(_resolve_lines(game, ev.get("fail_guess") or ["Wrong hand!"]))
            else:
                say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
                if i + 1 < rounds and say:
                    say(_resolve_lines(game, ev.get("again") or ["Correct! Once more..."]), callback=lambda: ask(i + 1))
                else:
                    ask(i + 1)
        game.change_state(PickListState(game, state, f"WHICH HAND? ({i + 1} of {rounds})", [("Left", "LEFT"), ("Right", "RIGHT")], chose))

    say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
    if lines and say:
        say(lines, callback=lambda: ask(0))
    else:
        ask(0)

def _choose_purify(state, lines, show):
    """Pick a party Pokemon at the Relic Stone. Shadow Pokemon are a variant: nothing is purified
    unless the player picks one."""
    from src.states.systems import PokemonPartyMenuState
    game = state.game
    story = game.story_manager
    if not any(story.is_shadow(p) for p in story.player_team if p):
        show(lines + ["None of the Pokemon with you are Shadow Pokemon."])
        return

    def back(out):
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        game.change_state(state)
        show(out)

    def picked(i):
        team = story.player_team
        if i >= len(team) or not story.is_shadow(team[i]):
            back(["That Pokemon isn't a Shadow Pokemon. Nothing happened."])
            return
        if story.chamber_only(team[i]):   # (XD001: the Relic Stone can't reach a heart shut this tight)
            back(["The Relic Stone glows... but the darkness around XD001's heart doesn't move.",
                  "Only a Purify Chamber could reach a heart shut this tight."])
            return
        _s = getattr(team[i], "shadow", None)
        if _s and _s.get("gauge", 0) > 0:   # (11-24: XD's rule, shadow.py - the heart opens first: battles, walking, the Day Care,
            back(["The Relic Stone glows... but the Pokemon's heart is still shut tight.",   #  colognes, the Purify Chamber)
                  "Open its Heart Gauge all the way - battle with it, walk with it - then bring it back."])
            return
        name = story.purify_slot(i)
        back([f"{name}'s heart opened! It's no longer a Shadow Pokemon."] + _evolve_due(game, [name]))

    game.change_state(PokemonPartyMenuState(game, previous_state=state, context="use_item", on_select=picked,
                                            on_cancel=lambda: back(["You left the Relic Stone."])))


def _evolve_due(game, names):
    """Party Pokemon (by name) whose evolution is already due evolve now. Purified Shadow
    Pokemon are often past their evolution level, and Orre has no battles left to trigger it."""
    from src.pokemon import evolution
    story = game.story_manager
    out = []
    for i, p in enumerate(story.player_team):
        if not p or p.name.upper() not in names:
            continue
        ready = evolution.ready_evolutions(game, p, any_time=True)
        if not ready:
            continue
        entry = story.pick_evolution_branch(ready)
        if "_" in entry:
            continue  # a form evolution: leave it to the usual evolution screen
        new_id = game.name_to_id.get(entry.upper())
        if not new_id:
            continue
        old_name = p.display_name.upper()
        story.player_team[i] = new = story.change_species(p, new_id)
        game.data.add_pokemon(new)
        out.append(f"What? {old_name} evolved into {new.species_name.upper()}!")
    return out


def _start_event_puzzle(state, ev, lines, show):
    """Run an event's puzzle (src/states/gym_puzzles.py). Solved: the event's flag and gifts,
    then its lines. Left or failed: back to the area with its "fail" lines."""
    from src.states.gym_puzzles import GymPuzzleState
    game = state.game
    story = game.story_manager

    def done(solved):
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        game.change_state(state)
        if not solved:
            show(_resolve_lines(game, ev.get("puzzle_fail") or ["You'll have to try again."]))
            return
        out = list(lines)
        for item, qty in (ev.get("gift_item") or {}).items():
            story.add_item(item, qty)
            out.append(f"{getattr(game, 'player_name', 'You')} received the {forms.item_label(item).upper()}!")
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        show(out or ["..."])

    game.change_state(GymPuzzleState(game, story.current_area_key, ev["puzzle"], done))


def _give_badge(game, badge):
    """The badge into the current region's case (and its HM), with the line that says so."""
    from src.world import hms
    story = game.story_manager
    earned = story.badges.setdefault(story.get_current_region(), [])
    if badge in earned:
        return []
    earned.append(badge)
    hms.give_for_badges(story)
    return [f"{getattr(game, 'player_name', 'You')} received the {badge.replace('_', ' ').title()} Badge!"]


def _run_quiz(state, ev, lines, show, done=None):
    """Ask ev["quiz"]'s questions one menu at a time, then show ev["after"] lines (and give ev["give_badge"]).
    Only the first time through counts for "<quiz_flag>_perfect" (HGSS: the Dratini knows Extreme Speed).
    "must_be_right": any wrong answer shows ev["wrong"] and sets nothing, so it can be asked again (Platinum's clowns).
    done(lines): called with the closing lines instead of showing them (a battle follows: Opal's Gym). "after_right" /
    "after_wrong": the closing lines when every answer was right / not."""
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    qs, right = ev["quiz"], []

    def ask(i):
        if i == len(qs) and ev.get("must_be_right") and not all(right):   # (a wrong answer counts for nothing: ask again later -
            show(_resolve_lines(game, ev.get("wrong") or ["That's not right. Try again!"]))   #  Platinum's Pokétch clowns, 11-23)
            return
        if i == len(qs):
            flag = ev.get("quiz_flag") or "quiz_done"
            if not story.story_flags.get(flag):
                story.story_flags[flag + "_perfect"] = all(right)
            story.story_flags[flag] = True
            out = _resolve_lines(game, ev.get("after_right" if all(right) else "after_wrong") or ev.get("after") or [])
            if ev.get("give_badge"):
                out += _give_badge(game, ev["give_badge"])
            out += _resolve_lines(game, ev.get("after_badge") or [])
            if done:
                done(out)
                return
            show(out or ["..."])
            return
        q = qs[i]

        def chose(v):
            if v is None:
                show(_resolve_lines(game, ev.get("cancel") or ["Come back when you are ready to answer."]))
                return
            right.append(v == q["right"])
            ask(i + 1)
        game.change_state(PickListState(game, state, _fill_names(game, q["q"]),   # (names filled: Paldea's {academy}, 12-09)
                                        [(_fill_names(game, o), k) for k, o in enumerate(q["options"])], chose))

    say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
    if lines and say:
        say(lines, callback=lambda: ask(0))
    else:
        ask(0)


def _show_request(game, sr):
    """A wish to see a Pokemon (FireRed's Lady Selphy, 11-17): {"flag": the story flag holding the species she wants now,
    "rewards": [items, one at random], "max": highest species number (Kanto: 151), "ask" / "thanks": lines, {mon} = its name}.
    The species is one of those in your Pokedex (FireRed picks among the Pokemon you've met); shown in your party, she rewards
    you and picks another. The lines it adds."""
    import json as _json, os as _os, random as _rnd
    from src.pokemon import forms as _forms
    story = game.story_manager
    key = sr.get("flag") or "show_request"
    top = int(sr.get("max") or 151)
    dex = sorted({int(v.get("id", 0)) for v in (game.data.data.get("pokedex", {}) or {}).values() if 1 <= int(v.get("id", 0)) <= top})
    want = int(story.story_flags.get(key) or 0)
    if not want and dex:
        want = _rnd.choice(dex)
        story.story_flags[key] = want
    if not want:
        return list(sr.get("none") or ["Show me a Pokémon you've caught some time!"])
    try:
        names = _json.load(open(_os.path.join("assets", "data", "pokemon_names.json"), encoding="utf-8"))
    except (OSError, ValueError):
        names = {}
    mon = str(names.get(str(want), want)).title()
    if not any(p and int(getattr(p, "id", 0) or 0) == want and not getattr(p, "is_egg", False) for p in story.player_team):
        return [s.replace("{mon}", mon) for s in sr.get("ask") or ["I wish to see a {mon}. Do bring one!"]]
    item = _rnd.choice(sr.get("rewards") or ["NUGGET"])
    story.inventory[item] = story.inventory.get(item, 0) + 1
    others = [s for s in dex if s != want] or dex
    story.story_flags[key] = _rnd.choice(others)
    out = [s.replace("{mon}", mon) for s in sr.get("thanks") or ["Oh, a {mon}! How lovely!"]]
    return out + [f"{getattr(game, 'player_name', 'You')} received the {_forms.item_label(item).upper()}!"]


def _tutor_price(game, move):
    """What a tutor asks to teach a move again (Jordan 11-16: "an appropriate relative cost"), beside the TMs' $3000: support
    moves $1500, up to 70 power $2000, fixed-damage moves (Seismic Toss) $2500, up to 90 $3000, up to 120 $4000, stronger $6000."""
    try:
        import json as _json, os as _os
        d = _json.load(open(_os.path.join("assets", "data", "moves.json"), encoding="utf-8")).get(move) or {}
    except (OSError, ValueError):
        d = {}
    power = int(d.get("power") or 0)
    if str(d.get("category", "")).upper() == "STATUS":
        return 1500
    if power == 0:
        return 2500
    return 2000 if power <= 70 else 3000 if power <= 90 else 4000 if power <= 120 else 6000


def _say_then(state, lines, then):
    say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
    if lines and say:
        say(lines, callback=then)
    else:
        then()


def _tutor_flow(state, tu, ev, head, show, flag=None, price=0):
    """Teach tu["move"]: you pick which of the Pokemon that can learn it (nobody: the "fail" lines, and a once-only tutor
    isn't used up), then pay `price` (money) and what tu["take"] asks for."""
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    if not price and tu.get("price") and not _bp_tutor_unlocked(game, tu["move"]):   # (a tutor paid in money, 11-22: "price" $ or
        if str(tu["price"]) == "tm":                                                  #  "tm" - the move's TM price; once only, it unlocks)
            from src.pokemon import tms as _tms
            _k = _tms.key_for_move(game, str(tu["move"]).upper().replace("_", "-"))
            price = int(_tms.price(game, _k)) if _k else _tutor_price(game, tu["move"])
        else:
            price = int(tu["price"])
    can, fail = _tutor_candidates(game, tu, ev)
    if fail and _bp_tutor_unlocked(game, tu["move"]):   # (unlocked: every Pokemon that can learn it has it already, as with a TM)
        show([f"You've unlocked {tu['move'].replace('-', ' ').title()} already! Every Pokemon of yours that can learn it has it ready:"
              " pick it in the Summary."])
        return
    if fail:
        if flag:
            story.story_flags.pop(flag, None)
        show(_resolve_lines(game, fail))
        return
    if price and getattr(story, "money", 0) < price:
        if flag:
            story.story_flags.pop(flag, None)
        show([f"Teaching {tu['move'].replace('-', ' ').title()} costs ${price:,}... You don't have enough money right now."])
        return

    def go(who):
        if who is None:
            if flag:
                story.story_flags.pop(flag, None)
            show(_resolve_lines(game, ev.get("cancel") or ["Come back any time!"]))
            return
        out = _tutor_teach(game, tu, ev, who=who)
        if out and out[0] == "\x00fail":
            if flag:
                story.story_flags.pop(flag, None)
            show(_resolve_lines(game, out[1:]))
            return
        if price:
            story.money -= price
            out = [f"{getattr(game, 'player_name', 'You')} paid ${price:,}."] + out
        for item, qty in (tu.get("take") or {}).items():   # (what they want for it, taken once it's taught: Copycat's Poke Doll)
            story.inventory[item] = max(0, story.inventory.get(item, 0) - qty)
        show((list(head) if len(can) == 1 else []) + out)

    if len(can) == 1:
        go(can[0])
        return
    pick = lambda: game.change_state(PickListState(game, state, "WHO SHOULD LEARN " + tu["move"].replace("-", " ") + "?",
                                                   [(f"{p.display_name} Lv{p.level}", i) for i, p in enumerate(can)],
                                                   lambda i: go(None if i is None else can[i])))
    _say_then(state, list(head), pick)


def _tutor_or_tm(state, ev, head, teach):
    """A tutor whose moves are TMs too (src/pokemon/tutors.py; Jordan 11-19: "have the tutors sell the TMs"): their lines,
    then LEARN IT NOW (teach(head lines left to say)) or BUY THE TM (a shop of just their TMs). No TM: straight to teach."""
    from src.pokemon import tutors
    from src.states.systems.pick_list import PickListState
    from src.states.systems.mart import PokeMartState
    game = state.game
    tms_ = tutors.tutor_event_tms(game, ev)
    if not tms_:
        teach(head)
        return

    def chose(v):
        if v == "teach":
            teach([])
        elif v == "buy":
            from src.pokemon import tms as _tms
            left = [t for t in tms_ if t not in _tms.owned(game.story_manager)]
            if not left:
                _say_then(state, ["You have that TM already! It teaches the move as often as you like."], lambda: None)
                return
            _tu = ev.get("tutor") or {}
            if _tu.get("bp") or _tu.get("bp_costs"):   # (a Battle Point tutor: its TM for the same BP as the move, not money; 11-22)
                from src.states.game_corner import BPShopState
                _costs = {str(k).upper().replace("_", "-"): v for k, v in (_tu.get("bp_costs") or {}).items()}
                game.change_state(BPShopState(game, state, items=[(t, int(_costs.get(_tms.move_of(game, t), _tu.get("bp") or 32))) for t in left],
                                              title="Move Tutor"))
                return
            game.change_state(PokeMartState(game, state, stock=left, tutor_sale=True))
        else:
            _say_then(state, _resolve_lines(game, ev.get("cancel") or ["Come back any time!"]), lambda: None)
    word = "THE TM" if len(tms_) == 1 else "THE TMs"
    _say_then(state, _resolve_lines(game, list(head)),
              lambda: game.change_state(PickListState(game, state, "MOVE TUTOR", [("LEARN IT NOW", "teach"), ("BUY " + word, "buy")], chose)))


def _tutor_again(state, ev, show):
    """A tutor who has taught their move already (FireRed's teach once): again, to any Pokemon, for money."""
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    tu = dict(ev["tutor"])
    tu.pop("take", None)   # (Copycat wants a doll once; after that, money like the rest)
    move = tu["move"].replace("-", " ").title()
    if _bp_tutor_unlocked(game, tu["move"]):   # (unlocked by the first lesson, 11-22: again for free, as a TM would)
        tu.pop("bp", None); tu.pop("coins", None)
        _say_then(state, _resolve_lines(game, ev.get("done") or []) + [f"You've unlocked {move} for good! I'll teach it again, free."],
                  lambda: _tutor_flow(state, tu, ev, [], show))
        return
    price = int(ev.get("repeat_price") or (tu.get("price") if str(tu.get("price", "")).isdigit() else 0) or _tutor_price(game, tu["move"]))
    lines = _resolve_lines(game, ev.get("done") or []) + [f"I can teach {move} again, to any Pokemon that can learn it. That'll be ${price:,}."]

    def answer(yes):
        if not yes:
            show(["Come back any time!"])
            return
        if getattr(story, "money", 0) < price:
            show([f"${price:,}, please... You don't have enough money right now."])
            return
        _tutor_flow(state, tu, ev, [], show, price=price)

    _say_then(state, lines, lambda: game.change_state(PickListState(game, state, f"TEACH {move.upper()} FOR ${price:,}?",
                                                                     [(f"Yes, pay ${price:,}", True)], answer)))


def _tutor_candidates(game, tu, ev):
    """(the party Pokemon that can learn tu["move"] now, None), or ([], the lines saying why nobody can)."""
    import json as _json, os as _os
    from src.pokemon import moves as _mv
    story = game.story_manager
    try:
        _all = _json.load(open(_os.path.join("assets", "data", "tm_learners.json"), encoding="utf-8"))   # (its "like" move's list and its
        learners = set(_all.get(tu.get("like") or tu["move"], [])) | set(_all.get(tu["move"], []))   #  own: 12-06, build_tutor_learners)
    except (OSError, ValueError):
        learners = set()
    can = [p for p in story.player_team if p and not getattr(p, "is_egg", False)
           and (int(p.id) in learners or str(p.id) in learners or tu["move"] in _mv.learnable(game, p))
           and tu["move"] not in (_mv.move_pool(game, p) or [])]
    if tu.get("min_friend"):
        close = [p for p in can if max(int(getattr(p, "friendship", 0) or 0), int(getattr(p, "affection", 0) or 0)) >= int(tu["min_friend"])]
        if can and not close:
            return [], list(ev.get("not_close") or ["That Pokemon could learn it, but it doesn't trust you enough yet. Come back when you're closer!"])
        can = close
    if not can:
        return [], list(ev.get("fail") or ["None of your Pokemon can learn it right now."])
    return can, None


def _tutor_teach(game, tu, ev, who=None):
    """Teach tu["move"] to `who` (else the first party Pokemon that can learn it): its lines, or [FAILMARK, ...] when nobody can."""
    from src.pokemon import moves as _mv
    story = game.story_manager
    can, fail = _tutor_candidates(game, tu, ev)
    if fail and _bp_tutor_unlocked(game, tu["move"]):   # (unlocked already - any tutor, 11-22: every Pokemon that can learn it has
        return ["\x00fail", f"You've unlocked {tu['move'].replace('-', ' ').title()} already! Every Pokemon of yours that can learn it"
                " has it ready: pick it in the Summary."]                  #  it in its moves to pick, as with a TM)
    if fail:
        return ["\x00fail"] + fail
    if tu.get("coins"):   # (Crystal's Goldenrod tutor: Game Corner coins, 4000 a move)
        from src.states import game_corner as _gc
        if _gc.coins(story) < int(tu["coins"]):
            return ["\x00fail", f"That'll be {tu['coins']} coins... You only have {_gc.coins(story)}. Win some at the Game Corner first!"]
        _gc.add_coins(story, -int(tu["coins"]))
    unlocked_now = False
    if tu.get("bp") and not _bp_tutor_unlocked(game, tu["move"]):   # (Battle Points: the Frontier's tutors, Omega Ruby / Alpha
        from src.world import battle_points as _bp                    #  Sapphire's Battle Resort prices; paid ONCE, like buying
        if _bp.bp(story) < int(tu["bp"]):                              #  the TM: Jordan 11-22)
            return ["\x00fail", f"That'll be {tu['bp']} BP... You have {_bp.bp(story)}. Win more at the Battle Frontier!"]
        _bp.add_bp(story, -int(tu["bp"]))
        unlocked_now = True
    short = {i: q for i, q in (tu.get("take") or {}).items() if story.inventory.get(i, 0) < q}
    if short:   # (Platinum's Shard tutors: you need the Shards first; 11-19)
        want = ", ".join(f"{q} {i.replace('_', ' ').title()}{'s' if q > 1 else ''}" for i, q in (tu.get("take") or {}).items())
        return ["\x00fail", f"For {tu['move'].replace('-', ' ').title()} I'll need {want}. Come back when you have them!"]
    if not _bp_tutor_unlocked(game, tu["move"]):   # (Jordan 11-22: "the move tutors are TM salesmen" - whatever a tutor is paid in,
        unlocked_now = True                        #  money, BP, Shards, coins, or nothing, using it unlocks the move for good, as its TM)
    who = who if who in can else can[0]
    _mv.move_pool(game, who).append(tu["move"])
    if len(who.moves) < _mv.MAX_MOVES:
        who.moves.append(tu["move"])
    out = [f"{who.display_name.upper()} learned {tu['move'].replace('-', ' ')}! (Set its moves in the Summary.)"]
    if unlocked_now:   # (one use: the move is yours, its TM too where there is one; teaching it again is free)
        out += _bp_tutor_unlock(game, tu["move"])
    return out


def _bp_tutor_unlocked(game, move):
    """A Battle Point tutor's move already paid for: its unlock flag, or you own the TM that teaches it."""
    from src.pokemon import tms as _tms
    story = game.story_manager
    tm = _tms.key_for_move(game, str(move).upper().replace("_", "-"))
    return bool(story.story_flags.get(f"bp_tutor_{move}")) or bool(tm and story.inventory.get(tm, 0) > 0)


def _bp_tutor_unlock(game, move):
    """Paid once: the move is unlocked for good (its TM goes in your Bag where there is one). Returns lines."""
    from src.pokemon import tms as _tms
    story = game.story_manager
    story.story_flags[f"bp_tutor_{move}"] = True
    tm = _tms.key_for_move(game, str(move).upper().replace("_", "-"))
    if tm and story.add_item(tm, 1):
        return [f"You got {_tms.label(game, tm)}! The move is yours now: it teaches it as often as you like."]
    return ["The move is yours now: I'll teach it again for free any time."]


def _teach_move(game, teach):
    """A move tutor: {species id: move} for the first party Pokemon that can learn one. A move given as {"move", "replace"}
    goes straight into its moves, in place of "replace" if it knows that (Zinnia's Dragon Ascent for Rayquaza, in place of
    Fly - Hoenn G12 D, 12-14), even when it could learn it already."""
    from src.pokemon import moves as movelib
    for p in game.story_manager.player_team if teach else []:
        move = teach.get(str(p.id))
        if isinstance(move, dict):
            new, old = move.get("move"), move.get("replace")
            if not new or new in p.moves:
                continue
            pool = movelib.move_pool(game, p)
            if new not in pool:
                pool.append(new)
            label = new.replace("-", " ")
            if old in p.moves:
                p.moves[p.moves.index(old)] = new
                return [f"{p.display_name.upper()} forgot {old.replace('-', ' ')} and learned {label}!"]
            if len(p.moves) < movelib.MAX_MOVES:
                p.moves.append(new)
                return [f"{p.display_name.upper()} learned {label}!"]
            return [f"{p.display_name.upper()} learned {label}! Set its moves in the Summary."]
        pool = movelib.move_pool(game, p) if move else []
        if not move or move in pool:
            continue
        label = move.replace("-", " ")
        pool.append(move)  # it joins the move pool; the player sets it in the Summary
        if len(p.moves) < movelib.MAX_MOVES:
            p.moves.append(move)
            return [f"{p.display_name.upper()} learned {label}!"]
        return [f"{p.display_name.upper()} learned {label}! Set its moves in the Summary."]
    return []



HUD_INFO_Y = 128  # the season / Repel / Journal lines start under the MENU button


def _draw_season_hud(game, screen, area_key, x, y=HUD_INFO_Y):
    """Season and today's weather, Repel and the tracked Journal mission, stacked under the MENU
    button (top left) on a soft dark panel so they read on any background."""
    lines = []
    label = seasons.hud_label(game, area_key)
    if label:
        lines.append(label)
    if getattr(game.story_manager, "repel_routes", 0) > 0:
        lines.append((f"Repel: {game.story_manager.repel_routes} routes left", WHITE))
    from src.world import meals as _meals   # (a meal's power going, 12-07)
    _ml = _meals.hud_line(game.story_manager)
    if _ml:
        lines.append((_ml, WHITE))
    lines += [(line, GOLD) for line in guide.cached(game, "hud")]  # where to go next
    if not lines:
        return
    font = game.assets.fonts["small"]
    lh = font.get_linesize() + 4
    panel = pygame.Rect(x - 10, y - 6, max(font.size(t)[0] for t, _ in lines) + 24, lh * len(lines) + 10)
    shade = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(shade, (16, 20, 36, 150), shade.get_rect(), border_radius=10)
    screen.blit(shade, panel)
    for text, color in lines:
        Utils.draw_text_outline(screen, text, font, color, x, y, align="left", outline_color=BLACK)
        y += lh


def judge_lines(game):
    """The Judge's words on your first Pokemon's potential, from its IVs (ORAS's; the Battle Tree's IV judge too)."""
    lines = []
    story = game.story_manager
    lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    if lead is not None:
        ivs = getattr(lead, "ivs", None) or {}
        total = sum(ivs.values())
        overall = ("decent" if total <= 90 else "above average" if total <= 120 else "relatively superior" if total <= 150
                   else "outstanding")
        lines.append(f"Hmm... Your {lead.display_name}'s overall potential is {overall}.")
        names = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}
        best = max(ivs.values()) if ivs else 0
        tops = [names[k] for k in names if ivs.get(k) == best]
        word = ("It can't be beat!" if best == 31 else "It's fantastic!" if best >= 30 else "It's very good." if best >= 26
                else "It's pretty good." if best >= 16 else "It's decent." if best >= 1 else "It's no good.")
        lines.append(f"Its best stat{'s are' if len(tops) > 1 else ' is'} {' and '.join(tops)}. {word}")
    return lines
