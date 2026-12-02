"""Noble battles (Legends: Arceus's frenzied Nobles; Jordan 12-01, questions/HISUI.md 7: "boss battle + balm math").

A boss whose data has "noble": {"gauge": n, "balm": item} is fought turn by turn as any boss, with a frenzy gauge of n
bars drawn over it and a BALM button beside FIGHT / BAG / POKEMON / RUN. BALM throws one of your balms (the item, used
up): the battle's math problem comes up, and a right answer drains a bar of the frenzy - two while the Noble is worn
down (a third of its HP or less: PLA's "stunned"). A wrong answer, and the balm misses. The Noble takes its turn
either way. The gauge empty, the Noble calms down and the battle is won; knocking it out in battle calms it too.
Balms come from the Noble's warden before the fight (each Noble its own: Forest, Marsh, Volcano, Mountain, Snow Balm).

The battle side (src/states/battle.py) calls: menu_buttons(battle) when it builds the action menu, take_turn(battle,
correct) at the top of resolve_turn while a balm is in the air, and draw(battle, screen) after drawing. The boss's
start (route_encounters) sets battle.noble = setup(boss_data["noble"]).
"""
import pygame

BALMS = {"FOREST_BALM": "Forest Balm", "MARSH_BALM": "Marsh Balm", "VOLCANO_BALM": "Volcano Balm",
         "MOUNTAIN_BALM": "Mountain Balm", "SNOW_BALM": "Snow Balm",
         "SPACE_BALM": "Space Balm", "TIME_BALM": "Time Balm",   # (Origin Palkia / Dialga at the Temple of Sinnoh: Hisui batch 6)
         "AZURE_BALM": "Azure Balm"}   # (Arceus at the Temple of Sinnoh: Hisui batch 7, given with the Azure Flute)
BALM_COLOR = (120, 170, 70)


def setup(info):
    """The battle's Noble state from the boss's "noble" data (None: not a Noble)."""
    if not info:
        return None
    n = max(1, int(info.get("gauge", 4)))
    return {"gauge": n, "max": n, "balm": str(info.get("balm") or "FOREST_BALM")}


def _bag(battle):
    return battle.game.story_manager.inventory


def menu_buttons(battle):
    """The BALM button (while you hold that Noble's balm)."""
    nb = getattr(battle, "noble", None)
    if not nb or nb["gauge"] <= 0:
        return []
    have = _bag(battle).get(nb["balm"], 0)
    return [("BALM x%d" % have, lambda: throw(battle), BALM_COLOR)] if have > 0 else []


def throw(battle):
    """BALM pressed: the math problem comes up; its answer decides the throw (take_turn)."""
    nb = battle.noble
    if _bag(battle).get(nb["balm"], 0) <= 0:
        return
    battle._balm_throw = True
    battle.chosen_move = None
    battle.start_math_phase()


def take_turn(battle, correct):
    """A balm's turn (called by resolve_turn): the throw, then the Noble's own move. True: handled."""
    if not getattr(battle, "_balm_throw", False):
        return False
    battle._balm_throw = False
    battle.turn_actions[:] = [lambda: _hit(battle, correct), battle.opponent_attack]
    return True


def _hit(battle, correct):
    nb = battle.noble
    bag = _bag(battle)
    bag[nb["balm"]] = max(0, bag.get(nb["balm"], 0) - 1)
    name = battle.opponent_pokemon.display_name.upper()
    balm = BALMS.get(nb["balm"], "balm")
    if not correct:
        lines = [f"You threw a {balm}... but it missed!"]
    else:
        stunned = battle.opponent_hp <= battle.opp_max_hp / 3
        hit = 2 if stunned else 1
        nb["gauge"] = max(0, nb["gauge"] - hit)
        lines = [f"You threw a {balm}! It hit {name}!" + (" It was worn down - a great hit!" if stunned else "")]
        if nb["gauge"] <= 0:
            lines.append(f"{name}'s frenzy has faded. It calmed down!")
            battle.turn_actions[:] = []
            battle._noble_calmed = True
            battle.opponent_hp = 0
    battle.setup_action_menu()   # (the BALM button's count, or gone when the balms are)
    battle.action_menu.set_visibility(False)
    battle.dialogue_box.reset(lines)
    battle.dialogue_box.set_visibility(True)
    battle.feedback_timer = 30


def draw(battle, screen):
    """The frenzy gauge: a bar per point, over the Noble."""
    nb = getattr(battle, "noble", None)
    if not nb:
        return
    from src.ui import theme
    f = battle.game.assets.fonts
    w, h, gap = 34, 14, 6
    total = nb["max"] * (w + gap) - gap
    x0 = 48 + 96   # (under the Noble's own HP box, top left: "FRENZY" then its bars)
    y0 = 142
    label = f["label"].render("FRENZY", True, (255, 236, 200))
    screen.blit(label, (48, y0 - 3))
    for i in range(nb["max"]):
        r = pygame.Rect(x0 + i * (w + gap), y0, w, h)
        pygame.draw.rect(screen, (40, 28, 24), r.inflate(4, 4), border_radius=4)
        pygame.draw.rect(screen, (232, 120, 40) if i < nb["gauge"] else (70, 60, 56), r, border_radius=3)
    _ = theme
