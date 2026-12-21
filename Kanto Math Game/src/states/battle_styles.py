"""Battle styles and Hisui's statuses (S12, Systems 2, 12-14 - for Hisui; off everywhere unless a battle asks).

The battle option "styles": True, or a dict of:
    {"choose": True,       # Agile / Strong on mastered moves: you pick after the move (and a foe picks its own, "foe": True)
     "order": True,        # Legends: Arceus's action order (single battles): each Pokemon's next action comes round by its
                           #  Speed, so a much faster one can act twice before the other; Agile brings the user's next
                           #  action sooner, Strong later
     "statuses": True,     # Frostbite in place of Freeze, Drowsy in place of Sleep
     "mastered": "all"}    # which moves are mastered: "all" (every move a Pokemon knows), else only those in its own
                           #  mon.mastered_moves list (a region's Seed of Mastery / level rule fills it)
Every key defaults to on once "styles" is given. Nothing changes in a battle without it.

Agile / Strong (Legends: Arceus, Bulbapedia "Move mastery" and "List of moves in Pokemon Legends: Arceus"): each costs one
more PP; Agile lowers the power (Tackle 40 -> 30, Flamethrower 80 -> 60), Strong raises it (50, 100) and the accuracy of a
move under 100%. Teleport, Mimic, Splash and Struggle are never mastered. Agile / Strong also shorten or lengthen a status
the move leaves (the "Turns" column: 3 -> 2 / 4 for a hit's side effect, 5 -> 3 / 7 for a status move).

Frostbite (the freeze status, shown as FRB): no lost turns; 1/12 of its HP at each turn's end; its special moves do half.
Drowsy (the sleep status, shown as DRW): works like paralysis - now and then it can't act (1 in 4, 1 in 2 in snow); it takes
4/3 damage from attacks. Both wear off after their turns (above); Rest's lasts 4. Flame Wheel / Flare Blitz cure the user's
frostbite, Spark / Volt Tackle / Wild Charge its drowsiness. The status is kept as "freeze" / "sleep" underneath, so every
item, Berry and Ability that cures or blocks those still does (Ice Heal, Awakening, Insomnia...).
"""
import random

import pygame

NEVER = {"TELEPORT", "MIMIC", "SPLASH", "STRUGGLE"}
AGILE, STRONG = "agile", "strong"
# Legends: Arceus's powers (standard -> agile, strong) where its list shows them; others by the same steps (x0.75 / x1.25)
POWER = {20: (10, 30), 25: (20, 35), 30: (20, 40), 35: (25, 45), 40: (30, 50), 50: (40, 60), 55: (40, 70), 60: (45, 75),
         65: (50, 80), 70: (55, 85), 75: (60, 90), 80: (60, 100), 85: (65, 105), 90: (70, 110), 95: (75, 115),
         100: (80, 120), 110: (90, 130), 120: (100, 150), 130: (110, 160), 140: (120, 170), 150: (130, 180)}
WAIT = {None: 1.0, AGILE: 0.6, STRONG: 1.4}   # (our own numbers for the action order: Agile sooner, Strong later)
BASE_WAIT = 1000.0
TURNS = {"hit": {None: 3, AGILE: 2, STRONG: 4}, "status": {None: 5, AGILE: 3, STRONG: 7}}
REST_TURNS = 4
DROWSY_STOP, DROWSY_STOP_SNOW = 0.25, 0.5
TAGS = {"sleep": ("DRW", (150, 120, 200)), "freeze": ("FRB", (90, 170, 230))}
NAMES = {"sleep": "drowsiness", "freeze": "frostbite"}
CURES_OWN = {"FLAME-WHEEL": "freeze", "FLARE-BLITZ": "freeze", "SPARK": "sleep", "VOLT-TACKLE": "sleep", "WILD-CHARGE": "sleep"}


def _opts(battle):
    o = (getattr(battle, "battle_options", None) or {}).get("styles")
    if not o:
        return None
    return o if isinstance(o, dict) else {}


def on(battle, key):
    o = _opts(battle)
    return o is not None and o.get(key, True) not in (False, None)


# ---------------------------------------------------------------- styles
def mastered(battle, mon, move):
    move = str(move or "").upper()
    if not move or move in NEVER:
        return False
    o = _opts(battle) or {}
    own = getattr(mon, "mastered_moves", None)
    if o.get("mastered", "all") == "all" and own is None:
        return True
    return move in {str(m).upper() for m in (own or [])}


def styled_power(power, style):
    if not power or style not in (AGILE, STRONG):
        return power
    k = 0 if style == AGILE else 1
    if int(power) in POWER:
        return POWER[int(power)][k]
    return max(10, int(round(power * (0.75 if style == AGILE else 1.25) / 5.0)) * 5)


def style_of(battle, mon):
    return battle.__dict__.get("_styles", {}).get(id(mon))


def set_style(battle, mon, style):
    battle.__dict__.setdefault("_styles", {})[id(mon)] = style if style in (AGILE, STRONG) else None


def foe_style(battle, foe, move, rng=random):
    """A foe's style for this move (none, Agile or Strong, a third each) when "foe" styles are on and it has it mastered."""
    if not on(battle, "choose") or not on(battle, "foe") or not mastered(battle, foe, move):
        return None
    return rng.choice((None, AGILE, STRONG))


def apply_style(battle, mon, name, d):
    """(d, lines): the move's data in its style (power, accuracy) and the line for it; the extra PP spent."""
    style = style_of(battle, mon) if on(battle, "choose") else None
    if style is None or not mastered(battle, mon, name):
        return d, []
    spent = battle.__dict__.setdefault("_style_pp", set())
    key = (id(mon), battle.turn_count, name)
    if key not in spent:   # (once a move, however many it hits)
        spent.add(key)
        from src.pokemon import pp as pplib
        pplib.spend(battle.game, mon, name, 1)
    d = dict(d)
    if d.get("power"):
        d["power"] = styled_power(d["power"], style)
    if style == STRONG and d.get("accuracy") and d["accuracy"] < 100:
        d["accuracy"] = min(100, d["accuracy"] + 10)
    d["_style"] = style
    return d, ["It's an Agile Style move!" if style == AGILE else "It's a Strong Style move!"]


def status_turns(d, style=None):
    return TURNS["status" if str(d.get("category") or "").upper() == "STATUS" else "hit"][style]


# ---------------------------------------------------------------- the style picker (after the move, before the question)
def offer(battle, name):
    """Open AGILE / NORMAL / STRONG for a mastered move: True if shown (the question waits for the pick)."""
    if not on(battle, "choose") or not mastered(battle, battle.player_pokemon, name) or battle._forced_move(battle.player_pokemon):
        return False
    from src.ui.panels import CommandButton
    from src.ui.widgets import Backdrop
    from src.ui import theme
    from src.utils import Utils
    battle.phase = "STYLE_SELECT"
    battle.action_menu.set_visibility(False)
    battle.dialogue_box.set_visibility(False)
    box = Utils.get_full_dialogue_rect(battle.game)
    pad, gap = 16, 10
    bw, bh = (box.width - pad * 2 - gap * 2) // 3, box.height - pad * 2 - 4
    close(battle)
    battle._style_buttons = [Backdrop(box)]
    for i, (text, style, color) in enumerate((("AGILE", AGILE, (70, 170, 200)), ("NORMAL", None, (120, 124, 144)),
                                              ("STRONG", STRONG, theme.FIGHT))):
        battle._style_buttons.append(CommandButton((box.x + pad + i * (bw + gap), box.y + pad, bw, bh), text,
                                                   battle.game.assets.fonts["button"], lambda s=style: pick(battle, s),
                                                   bg_color=color, autosize=False))
    for el in battle._style_buttons:
        battle.game.ui_manager.add_element(el)
    return True


def close(battle):
    for el in battle.__dict__.get("_style_buttons") or []:
        if el in battle.game.ui_manager.elements:
            battle.game.ui_manager.elements.remove(el)
    battle._style_buttons = []


def pick(battle, style):
    close(battle)
    set_style(battle, battle.player_pokemon, style)
    battle.phase = "MENU"
    battle.start_math_phase()


# ---------------------------------------------------------------- the action order (single battles)
def wait(battle, mon, style=None):
    return BASE_WAIT / max(1.0, abs(float(battle._speed(mon)))) * WAIT.get(style, 1.0)


def order(battle):
    """This turn's actions by Legends: Arceus's timeline: the foe acts as many times as its next actions come before yours
    (0, 1, 2...), then you; each action pushes that Pokemon's next one back by its wait (Agile shorter, Strong longer).
    Returns the list of actions, or None (the usual order)."""
    if not on(battle, "order") or getattr(battle, "is_doubles", False) or getattr(battle, "raid_allies", None):
        return None
    me, foe = battle.player_pokemon, battle.opponent_pokemon
    clock = battle.__dict__.setdefault("_style_clock", {})
    for m in (me, foe):
        if m is not None and id(m) not in clock:
            clock[id(m)] = wait(battle, m)   # (a new one out: its first action by its Speed)
    for k in [k for k in clock if k not in (id(me), id(foe))]:
        clock.pop(k)
    acts, guard = [], 0
    move = getattr(battle, "_foe_next_move", None)
    while clock[id(foe)] < clock[id(me)] and guard < 4:   # (a far faster foe: at most four in a row)
        style = foe_style(battle, foe, move)
        acts.append(lambda s=style: (set_style(battle, foe, s), battle.opponent_attack()))
        clock[id(foe)] += wait(battle, foe, style)
        guard += 1
    acts.append(battle.player_attack)
    clock[id(me)] += wait(battle, me, style_of(battle, me))
    if not any(a is not battle.player_attack for a in acts) and guard == 0:
        battle._acts_second = id(foe)
    else:
        battle._acts_second = id(me)
    return acts


def next_up(battle, n=4):
    """Who acts next, in order (the timeline as Legends: Arceus shows it): [Pokemon]."""
    clock = dict(battle.__dict__.get("_style_clock") or {})
    me, foe = battle.player_pokemon, battle.opponent_pokemon
    if not clock or id(me) not in clock or id(foe) not in clock:
        return []
    out = []
    for _ in range(n):
        who = foe if clock[id(foe)] < clock[id(me)] else me
        out.append(who)
        clock[id(who)] += wait(battle, who)
    return out


# ---------------------------------------------------------------- Frostbite and Drowsy
def statuses(battle):
    return on(battle, "statuses")


def dress(battle):
    """The status tags read DRW / FRB in this battle (the renderer's own table, for this battle only)."""
    if statuses(battle) and getattr(battle, "renderer", None) is not None:
        tags = dict(type(battle.renderer).STATUS_TAGS)
        tags.update(TAGS)
        battle.renderer.STATUS_TAGS = tags


def inflicted(battle, ailment, target, label, d=None, style=None):
    """The line when it takes hold, and its turns."""
    if ailment not in ("sleep", "freeze"):
        return None
    turns = REST_TURNS if (d or {}).get("name") == "REST" else status_turns(d or {"category": "STATUS"}, style)
    battle.__dict__.setdefault("_hs_turns", {})[id(target)] = turns
    return f"{label} became drowsy!" if ailment == "sleep" else f"{label} got frostbite!"


def stops(battle, mon, label):
    """(stopped, lines) for a drowsy / frostbitten Pokemon about to act."""
    st = getattr(mon, "status", None)
    if st == "sleep":
        snow = str(getattr(battle, "weather", "") or "").upper() in ("SNOW", "HAIL")
        if random.random() < (DROWSY_STOP_SNOW if snow else DROWSY_STOP):
            return True, [f"{label} is drowsy and couldn't move!"]
    return False, []


def hit_mult(battle, attacker, defender, d):
    """Frostbite halves the user's special moves; a drowsy target takes 4/3."""
    k = 1.0
    if getattr(attacker, "status", None) == "freeze" and str(d.get("category") or "").upper() == "SPECIAL":
        k *= 0.5
    if getattr(defender, "status", None) == "sleep":
        k *= 4.0 / 3.0
    return k


def after_move(battle, mon, name, label):
    """Flame Wheel / Flare Blitz thaw the user's frostbite; Spark / Volt Tackle / Wild Charge wake it up."""
    st = CURES_OWN.get(str(name or "").upper())
    if st and getattr(mon, "status", None) == st:
        mon.status = None
        battle.__dict__.get("_hs_turns", {}).pop(id(mon), None)
        return [f"{label}'s {NAMES[st]} was cured!"]
    return []


def end_of_turn(battle, mons):
    """Frostbite's 1/12; both count down and wear off. Lines."""
    out = []
    turns = battle.__dict__.setdefault("_hs_turns", {})
    for mon in mons:
        if mon is None or battle._hp(mon) <= 0:
            continue
        st = getattr(mon, "status", None)
        if st not in ("sleep", "freeze"):
            turns.pop(id(mon), None)
            continue
        label = battle._label(mon)
        if st == "freeze":
            chip = min(max(1, battle._max_hp(mon) // 12), battle._hp(mon))
            battle._adjust_hp(mon, -chip)
            out.append(f"{label} is hurt by its frostbite! It lost {chip} HP.")
        left = turns.get(id(mon), TURNS["hit"][None]) - 1
        if left <= 0:
            mon.status = None
            mon.sleep_turns = 0
            turns.pop(id(mon), None)
            out.append(f"{label}'s {NAMES[st]} wore off!")
        else:
            turns[id(mon)] = left
    return out


def draw_order(battle, screen):
    """The next few actions, small, top right (as Legends: Arceus's list)."""
    if not on(battle, "order") or getattr(battle, "is_doubles", False):
        return
    who = next_up(battle)
    if not who:
        return
    from src.minigames.base import icon
    from src.ui import rpg, theme
    font = battle.game.assets.fonts["caption"]
    w = 74 + len(who) * 44
    x, y = battle.game.width - 16 - w, 10
    rpg.small_box(screen, (x, y, w, 46))
    theme.shadow_text(screen, "NEXT", font, x + 14, y + 14, color=rpg.GOLD, shadow=(10, 10, 20))
    for i, mon in enumerate(who):
        mine = mon is battle.player_pokemon
        r = pygame.Rect(x + 66 + i * 44, y + 5, 40, 36)
        rpg.enamel(screen, r, (60, 130, 220) if mine else (210, 70, 70))   # (blue: yours, red: the foe's)
        img = icon(battle.game, mon.id, 34)
        screen.blit(img, img.get_rect(center=(r.centerx, r.centery - 1)))
