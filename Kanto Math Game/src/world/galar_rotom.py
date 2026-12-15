"""The Rotom Catalog (Pokemon Sword / Shield; Galar G3 12-14): League Staff Isaac gives it in Wyndon once you beat him.
From the Bag, pick a Rotom in your party, then an appliance from the catalog - it changes form (src/pokemon/forms.py
rotom_change: types, stats, the form's own move); "Light bulb" brings it back to plain Rotom.
Bag key item ROTOM_CATALOG: items "world_item": "galar_rotom" -> use_item."""
from src.pokemon import forms

APPLIANCES = [("Microwave oven", "heat"), ("Washing machine", "wash"), ("Refrigerator", "frost"),
              ("Electric fan", "fan"), ("Lawn mower", "mow"), ("Light bulb", "normal")]


def use_item(bag, back_to_bag):
    from src.states.systems.pick_list import PickListState
    game = bag.game
    party = game.story_manager.player_team
    rotoms = [(f"{p.display_name}  Lv. {p.level}", i) for i, p in enumerate(party)
              if p is not None and not getattr(p, "is_egg", False) and int(getattr(p, "id", 0) or 0) == forms.ROTOM]
    if not rotoms:
        back_to_bag(["A catalog of household appliances. Rotom would love to look through it..."])
        return

    def appliance(slot):
        if slot is None:
            back_to_bag(["You closed the Rotom Catalog."])
            return

        def chosen(form):
            if form is None:
                back_to_bag(["You closed the Rotom Catalog."])
                return
            back_to_bag(change(game, slot, form))
        game.change_state(PickListState(game, bag, "ROTOM CATALOG", list(APPLIANCES), chosen))
    if len(rotoms) == 1:
        appliance(rotoms[0][1])
    else:
        game.change_state(PickListState(game, bag, "WHICH ROTOM?", rotoms, appliance))


def change(game, slot, form):
    """Lines for the change (as the catalog says it in the games)."""
    p = game.story_manager.player_team[slot]
    now = game.story_manager._pokemon_record(p).get("form") or "normal"
    if now == form:
        return [f"{p.display_name} is already in that form."]
    out = forms.rotom_change(game, slot, form) or []
    what = dict((f, n.lower()) for n, f in APPLIANCES).get(form, "appliance")
    head = [f"{p.display_name} came out of its appliance!"] if form == "normal" else \
        [f"{p.display_name} slipped into the {what}!"]
    return head + list(out)
