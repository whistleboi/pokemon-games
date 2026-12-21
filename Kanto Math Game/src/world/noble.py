"""Noble battles (Legends: Arceus's frenzied Nobles; Jordan 12-01, questions/HISUI.md 7: "boss battle + balm math").

A boss whose data has "noble": {"gauge": n, "balm": item} is fought turn by turn as any boss, with a frenzy gauge of n
bars drawn over it and a BALM button beside FIGHT / BAG / POKEMON / RUN. BALM throws one of your balms (the item, used
up): the battle's math problem comes up, and a right answer drains a bar of the frenzy - two while the Noble is worn
down (a third of its HP or less). A wrong answer, and the balm misses. The gauge empty, the Noble calms down and the
battle is won.

(canon gaps G7, 12-14) As in Legends: Arceus:
- The dodge: before each balm, the Noble lunges and you dodge (src/world/noble_dodge.py: a direction arrow on PLA's own
  lock-on pieces, a ring closing in). Dodged, its attack misses; caught, it lands as usual.
- The stun: knocking the Noble out in battle doesn't end the fight, it STUNS it (Systems 2's on_faint hook in battle.py).
  It's back on its feet at full HP but can't move for STUN_TURNS turns, and each balm that hits it then drains three
  bars. With no balms left in the Bag, knocking it out calms it as before.
- On the arena itself the fight opens with a dodge round over the map (overworld()): dodged, the Noble loses its first
  turn; caught, your lead takes a quarter of its HP.
Balms come from the Noble's warden before the fight (each Noble its own: Forest, Marsh, Volcano, Mountain, Snow Balm).

The battle side (src/states/battle.py) calls: menu_buttons(battle) when it builds the action menu, take_turn(battle,
correct) at the top of resolve_turn while a balm is in the air, and draw(battle, screen) after drawing. The boss's
start (route_encounters) sets battle.noble = setup(boss_data["noble"]).
"""
import pygame

from src.world import noble_dodge

BALMS = {"FOREST_BALM": "Forest Balm", "MARSH_BALM": "Marsh Balm", "VOLCANO_BALM": "Volcano Balm",
         "MOUNTAIN_BALM": "Mountain Balm", "SNOW_BALM": "Snow Balm",
         "SPACE_BALM": "Space Balm", "TIME_BALM": "Time Balm",   # (Origin Palkia / Dialga at the Temple of Sinnoh: Hisui batch 6)
         "AZURE_BALM": "Azure Balm"}   # (Arceus at the Temple of Sinnoh: Hisui batch 7, given with the Azure Flute)
BALM_COLOR = (120, 170, 70)
STUN_TURNS = 2     # (the Noble's turns it can't move once stunned: ours, PLA's is a few seconds)
STUN_HIT = 3       # (bars a balm drains from a stunned Noble; worn down: 2; otherwise 1)
OPENING_CUT = 4    # (a caught opening dodge on the arena: your lead loses 1/OPENING_CUT of its HP)


def setup(info):
    """The battle's Noble state from the boss's "noble" data (None: not a Noble)."""
    if not info:
        return None
    n = max(1, int(info.get("gauge", 4)))
    return {"gauge": n, "max": n, "balm": str(info.get("balm") or "FOREST_BALM"), "stunned": 0, "reeling": 0}


def _arm(battle):
    """Once a battle: the stun on the Noble (on_faint), its turn that a stun or a slip skips, and the dodge's keys."""
    nb = getattr(battle, "noble", None)
    if not nb or battle.__dict__.get("_noble_armed"):
        return
    foe = getattr(battle, "opponent_pokemon", None)
    if foe is None:
        return
    battle._noble_armed = True
    from src.world import hisui_styles
    hisui_styles.prepare(battle)   # (Legends: Arceus's battle styles: G8)
    foe.on_faint = _stun
    attack = battle.opponent_attack
    battle.opponent_attack = lambda: _noble_turn(battle, attack)
    events = battle.handle_events

    def _events(evs):
        d = battle.__dict__.get("_noble_dodge")
        if d is not None:   # (the dodge takes every key and tap while it's up)
            d.handle(evs, _centre(battle))
            return None
        return events(evs)
    battle.handle_events = _events


def _name(battle):
    return battle.opponent_pokemon.display_name.upper()


def _stun(battle):
    """on_faint (battle.py, Systems 2): knocked out, the Noble is stunned - unless it's calmed, or you've no balms."""
    nb = getattr(battle, "noble", None)
    if not nb or nb["gauge"] <= 0 or battle.__dict__.get("_noble_calmed") or _bag(battle).get(nb["balm"], 0) <= 0:
        return None
    foe = battle.opponent_pokemon
    foe.current_hp = int(battle.opp_max_hp)
    foe.stunned = True
    nb["stunned"] = STUN_TURNS
    nb["stuns"] = nb.get("stuns", 0) + 1
    return [f"{_name(battle)} is stunned!", "Now's your chance - throw your balms!"]


def _noble_turn(battle, attack):
    """The Noble's turn: stunned or off its footing, it can't move (a turn of that wears off); else its attack."""
    nb = battle.noble
    if battle.player_hp > 0 and battle.opponent_hp > 0 and (nb.get("stunned") or nb.get("reeling")):
        name = _name(battle)
        if nb.get("stunned"):
            nb["stunned"] -= 1
            lines = [f"{name} is stunned and can't move!"]
            if nb["stunned"] <= 0:
                battle.opponent_pokemon.stunned = False
                lines.append(f"{name} shook off the stun!")
        else:
            nb["reeling"] -= 1
            lines = [f"{name} is still finding its footing!"]
        battle.dialogue_box.reset(lines)
        battle.dialogue_box.set_visibility(True)
        battle.feedback_timer = 30
        return
    attack()


def _bag(battle):
    return battle.game.story_manager.inventory


def menu_buttons(battle):
    """The BALM button (while you hold that Noble's balm)."""
    nb = getattr(battle, "noble", None)
    if not nb or nb["gauge"] <= 0:
        return []
    _arm(battle)
    have = _bag(battle).get(nb["balm"], 0)
    return [("BALM x%d" % have, lambda: throw(battle), BALM_COLOR)] if have > 0 else []


def throw(battle):
    """BALM pressed: the math problem comes up; its answer decides the throw (take_turn)."""
    nb = battle.noble
    if _bag(battle).get(nb["balm"], 0) <= 0:
        return
    battle._balm_throw = True
    battle.chosen_move = None
    battle._noble_dodged = None
    if nb.get("stunned") or nb.get("reeling"):   # (it can't attack: no dodge, straight to the throw)
        battle.start_math_phase()
        return
    _arm(battle)
    battle._noble_dodge = noble_dodge.Dodge(getattr(battle.opponent_pokemon, "id", None))
    battle.action_menu.set_visibility(False)
    battle.phase = "NOBLE_DODGE"   # (no phase of the battle's own: nothing moves on while you dodge)
    battle.dialogue_box.reset(["Dodge! Press the way the arrow points!"])
    battle.dialogue_box.set_visibility(True)


def _dodge_over(battle):
    """The dodge round finished: how it went, then the balm's math problem."""
    d = battle.__dict__.pop("_noble_dodge", None)
    battle._noble_dodged = bool(d and d.result)
    battle.start_math_phase()


def _centre(battle):
    """Where the Noble stands on the battle screen (its picture's middle)."""
    try:
        from src.vfx.animations import battle_sprite, sprite_rect
        return sprite_rect(battle.game, battle_sprite(battle.opponent_pokemon, "opponent"), "opponent").center
    except Exception:
        w, h = battle.game.screen.get_size()
        return int(w * 0.7), int(h * 0.3)


def take_turn(battle, correct):
    """A balm's turn (called by resolve_turn): the throw, then the Noble's own move. True: handled."""
    if not getattr(battle, "_balm_throw", False):
        return False
    battle._balm_throw = False
    dodged = battle.__dict__.pop("_noble_dodged", None)
    battle.turn_actions[:] = [lambda: _hit(battle, correct), lambda: _after_throw(battle, dodged)]
    return True


def _after_throw(battle, dodged):
    """The Noble's turn after a balm: stunned, it can't move; dodged, its attack misses; else it attacks."""
    nb = battle.noble
    if dodged and not (nb.get("stunned") or nb.get("reeling")) and battle.opponent_hp > 0 and battle.player_hp > 0:
        battle.dialogue_box.reset([f"{_name(battle)} attacked - but you dodged it!"])
        battle.dialogue_box.set_visibility(True)
        battle.feedback_timer = 30
        return
    battle.opponent_attack()


def _hit(battle, correct):
    nb = battle.noble
    bag = _bag(battle)
    bag[nb["balm"]] = max(0, bag.get(nb["balm"], 0) - 1)
    name = battle.opponent_pokemon.display_name.upper()
    balm = BALMS.get(nb["balm"], "balm")
    if not correct:
        lines = [f"You threw a {balm}... but it missed!"]
    else:
        stunned = bool(nb.get("stunned"))
        worn = battle.opponent_hp <= battle.opp_max_hp / 3
        hit = STUN_HIT if stunned else 2 if worn else 1
        nb["gauge"] = max(0, nb["gauge"] - hit)
        lines = [f"You threw a {balm}! It hit {name}!" + (" It's stunned - a direct hit!" if stunned else
                                                          " It was worn down - a great hit!" if worn else "")]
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
    """The frenzy gauge: a bar per point, over the Noble; the dodge round while it's up."""
    nb = getattr(battle, "noble", None)
    if not nb:
        return
    d = battle.__dict__.get("_noble_dodge")
    if d is not None:
        d.draw(screen, _centre(battle))
        if d.result is not None and not battle.__dict__.get("_noble_said"):
            battle._noble_said = True
            battle.dialogue_box.reset([noble_dodge.words(d, _name(battle))])
        if d.tick():
            battle._noble_said = False
            _dodge_over(battle)
    from src.ui import rpg, theme
    f = battle.game.assets.fonts
    w, h, gap = 34, 14, 6
    total = nb["max"] * (w + gap) - gap
    x0 = 48 + 96   # (under the Noble's own HP box, top left: "FRENZY" then its bars)
    y0 = 142
    stun = "STUNNED x%d" % nb["stunned"] if nb.get("stunned") else ""   # (stunned: its turns left)
    rpg.small_box(screen, (26, y0 - 11, x0 + total + (f["label"].size(stun)[0] + 14 if stun else 0) - 26 + 16, 36))
    theme.shadow_text(screen, "FRENZY", f["label"], 40, y0 + 7 - f["label"].get_height() // 2, color=rpg.GOLD)
    for i in range(nb["max"]):
        r = pygame.Rect(x0 + i * (w + gap), y0, w, h)
        rpg.meter(screen, r, 1.0 if i < nb["gauge"] else 0.0, (232, 120, 40))
    if stun:
        theme.shadow_text(screen, stun, f["label"], x0 + total + 14, y0 + 7 - f["label"].get_height() // 2, color=(255, 220, 90))


def overworld(game, back, battle):
    """The fight opens on the arena: a dodge round over the map (back), then the battle. Returns the state to go to."""
    nb = getattr(battle, "noble", None)
    foe = getattr(battle, "opponent_pokemon", None)
    if not nb or foe is None or back is None or not hasattr(back, "draw"):
        return battle
    name = foe.display_name.upper()

    def done(dodged):
        nb["opening"] = bool(dodged)
        if dodged:
            nb["reeling"] = 1
        else:
            mon = getattr(battle, "player_pokemon", None)
            if mon is not None and mon.current_hp > 1:
                cut = max(1, mon.get_max_hp() // OPENING_CUT)
                mon.current_hp = max(1, mon.current_hp - cut)
                battle.player_hp = mon.current_hp
        game.change_state(battle)
    return noble_dodge.DodgeState(game, back, getattr(foe, "id", None), name, done)

