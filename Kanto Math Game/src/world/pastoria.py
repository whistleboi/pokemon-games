"""Pastoria City's own conditions (Sinnoh S4, 11-24).

"world:pastoria:combee_pair": a male and a female Combee are both with you - Platinum's boy in the house north of the
Mart (C06R0301) wants to see them together, and gives a Macho Brace (Diamond and Pearl asked for Burmy's three cloaks).

event (12-13, Sinnoh G1): the scarf man (C06R0601, {"world": "pastoria"}) - Platinum's: show him a lead Pokemon with a
condition of 200 or more (Poffins raise them) and he gives that condition's scarf, one of each: Red Cool, Blue Beauty,
Pink Cute, Green Smart, Yellow Tough."""
COMBEE = 415


def condition(story, arg):
    if str(arg) == "combee_pair":
        seen = {getattr(p, "gender", None) for p in story.player_team if p and getattr(p, "id", None) == COMBEE}
        return {"M", "F"} <= seen
    return False


SCARF_AT = 200
SCARVES = (("COOL", "RED_SCARF", "cool"), ("BEAUTY", "BLUE_SCARF", "beautiful"), ("CUTE", "PINK_SCARF", "cute"),
           ("SMART", "GREEN_SCARF", "clever"), ("TOUGH", "YELLOW_SCARF", "tough"))
EVENT_HANDLES = ("gift_item", "flag")


def scarf_for(story, mon):
    """The first scarf this Pokemon has earned and you don't have yet: (category, item, word) or None."""
    cond = getattr(mon, "condition", None) or {}
    for cat, item, word in SCARVES:
        if int(cond.get(cat, 0) or 0) >= SCARF_AT and not story.story_flags.get("pastoria_" + item.lower()):
            return cat, item, word
    return None


def event(state, ev, lines, show):
    from src.pokemon import forms
    story = state.game.story_manager
    lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    out = ["Howdy, there! I give scarves to Pokemon that are worthy... for Contests, you understand."]
    if lead is None:
        return show(out + ["Come back with a Pokemon, why don't you?"])
    name = str(getattr(lead, "display_name", "") or getattr(lead, "name", "")).title()
    got = scarf_for(story, lead)
    if got is None:
        if all(story.story_flags.get("pastoria_" + item.lower()) for _c, item, _w in SCARVES):
            return show(out + ["You've every scarf I have! Your Pokemon must be the talk of the Contest Hall."])
        return show(out + [f"Hmhm... {name}? A fine Pokemon, but not quite worthy of a scarf yet.",
                           "Feed it Poffins and come back when it's really something - cool, beautiful, cute, clever or tough!"])
    _cat, item, word = got
    story.inventory[item] = story.inventory.get(item, 0) + 1
    story.story_flags["pastoria_" + item.lower()] = True
    return show(out + [f"Oh! {name} is so {word}! It's worthy of this scarf, I'd say.",
                       f"{getattr(state.game, 'player_name', 'You')} received the {forms.item_label(item).upper()}!"])
