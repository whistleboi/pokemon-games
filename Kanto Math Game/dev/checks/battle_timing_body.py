# A hit's timing as in the games (Jordan 12-17: "fainted pokemon fall before the move animations even play out"): the move's
# animation, the hit Pokemon reacts (it blinks, it's knocked back), its damage number at the moment of impact, then its HP
# bar drains, and only at 0 does it fall; "fainted!" after the fall, then the Exp. bar fills. Each battle below is played
# frame by frame and the first frame of each beat is written down; the beats must come in that order.
#   bash dev/checks/run.sh battle_timing
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.states.battle import WildBattleState, TrainerBattleState
from src.vfx import renderer as _rend
from src.states import battle_double as _bd
from src.core import settings as _settings
SHOTS = os.path.join(S, "battle_timing")
os.makedirs(SHOTS, exist_ok=True)
story.level_cap_mode = "NONE"
_settings.set(story, "move_anims", True) if hasattr(_settings, "set") else None

_drawn = set()   # (the Pokemon drawn this frame: battle_sprite is asked for its picture only when it is drawn)
_orig_bs, _orig_bd = _rend.battle_sprite, _bd.battle_sprite


def _bs(mon, side, _o=_orig_bs):
    _drawn.add(id(mon))
    return _o(mon, side)


def _bs2(mon, side, _o=_orig_bd):
    _drawn.add(id(mon))
    return _o(mon, side)


_rend.battle_sprite, _bd.battle_sprite = _bs, _bs2


def mon(pid, level, moves, hp=None):
    p = mk(pid)
    p.level = level
    p.moves = list(moves)
    p.current_hp = p.get_max_hp() if hp is None else hp
    return p


def click(pos):
    for t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(t, button=1, pos=pos)
        if not g.ui_manager.handle_events([ev]):
            g.current_state.handle_events([ev])


def shown_hp(b, foe):
    """The foe's HP as its bar shows it now."""
    bars = getattr(b.renderer, "_hp_bars", {})
    for k in (("opp", id(foe)), ("player", id(foe))):
        if k in bars:
            return bars[k][0] * foe.get_max_hp()
    return foe.current_hp


def numbers(b):
    ow = getattr(b, "overworld", None)
    return len(getattr(b.renderer, "pops", [])) + (len(getattr(ow, "fx", [])) if ow is not None else 0)


def play(b, foe, name, frames=900, film=None):
    """Plays b on until its menu (or the battle's end) and returns {beat: first frame}, and the text in order."""
    at, lines, start_hp, start_xp = {}, [], shown_hp(b, foe), None
    me = b.player_pokemon if hasattr(b, "player_pokemon") else None
    b.reacts, b.drops, last_hit, last_hp = [], [], 0, start_hp
    for n in range(frames):
        st = g.current_state
        if st is not b:
            break
        _drawn.clear()
        b.draw()
        if start_xp is None:
            start_xp = getattr(b.renderer, "_xp_bar_shown", None)
        drawn = id(foe) in _drawn or (getattr(b, "overworld", None) is not None and b.overworld_foe_drawn(foe)
                                      if hasattr(b, "overworld_foe_drawn") else id(foe) in _drawn)
        ow = getattr(b, "overworld", None)
        moving = b.move_anim is not None or b.anim_ctrl.is_lunging or (ow is not None and ow.atk is not None)
        if moving and "move" not in at:
            at["move"] = n
        if b.anim_ctrl.hit_timer > 0 and "react" not in at:
            at["react"] = n
        if b.anim_ctrl.hit_timer > 0 and last_hit <= 0:
            b.reacts.append(n)
        last_hit = b.anim_ctrl.hit_timer
        if numbers(b) and "number" not in at:
            at["number"] = n
        hp = shown_hp(b, foe)
        if hp < start_hp - 0.5 and "hp" not in at:
            at["hp"] = n
        if hp < last_hp - 0.5 and (not b.drops or b.drops[-1][1] < n - 2):
            b.drops.append((n, n))
        elif hp < last_hp - 0.5:
            b.drops[-1] = (b.drops[-1][0], n)
        last_hp = hp
        if hp <= 0.5 and "hp0" not in at:
            at["hp0"] = n
        falling = b.faint_anim.active or b.phase in ("FAINT_ANIM_RUNNING", "D_FAINT")
        if falling and "fall" not in at and getattr(b, "fainting_side", "opponent") != "player":
            at["fall"] = n
        if falling and getattr(b, "fainting_side", None) == "player" and "fall_me" not in at:
            at["fall_me"] = n
        if me is not None and me.current_hp <= 0 and id(me) not in _drawn and not falling and not blink_me(b, ow) \
                and "fall_me" not in at and "me_gone" not in at:
            at["me_gone"] = n
        blink = b.anim_ctrl.hit_timer > 0 or (ow is not None and ow.atk is not None)
        if not drawn and not falling and not blink and "gone" not in at and "fall" not in at and foe.current_hp <= 0:
            at["gone"] = n
        xp = getattr(b.renderer, "_xp_bar_shown", None)
        if xp is not None and start_xp is not None and abs(xp - start_xp) > 0.004 and "exp" not in at:
            at["exp"] = n
        box = b.dialogue_box
        if box.visible:
            line = box.text_lines[box.current_line] if box.text_lines and box.current_line < len(box.text_lines) else ""
            if line and (not lines or lines[-1][1] != line):
                lines.append((n, line))
                if "fainted!" in line and "fainted_text" not in at:
                    at["fainted_text"] = n
                if me is not None and line.startswith(me.display_name.upper() + " fainted!") and "me_text" not in at:
                    at["me_text"] = n
            if box.is_waiting_for_click or box.is_finished:
                click(box.rect.center)
        if film is not None:
            film.append((n, pygame.transform.smoothscale(g.screen, (320, 180))))
        b.update()
        if b.phase in ("MENU", "SWITCH_PROMPT", "TRAINER_SLIDE_IN", "OUTRO", "CATCH_PROMPT") and not box.visible and n > 5 \
                and not b.faint_anim.active and not getattr(b, "ko_standing", lambda: False)():
            break
    print(f"      {name}: {at}  (stopped at {n}: {type(g.current_state).__name__} {b.phase}, bars {[(k[0], round(v[0], 2), round(v[2], 2)) for k, v in b.renderer._hp_bars.items() if k[1] == id(foe)]})")
    for n, l in lines:
        print(f"         {n:4d} {l}")
    return at, lines


def blink_me(b, ow):
    return b.anim_ctrl.hit_timer > 0 or (ow is not None and ow.atk is not None)


def fight(b, move):
    click(b.action_menu.buttons[0].rect.center)
    btn = next(x for x in b.move_buttons[:-1] if x.text == move.replace("-", " "))
    click(btn.rect.center)
    if b.phase == "TARGET_SELECT":
        click(b._target_buttons[0].rect.center)
    b.math_ui.on_click(b.options.index(b.correct_ans))
    for _ in range(80):   # (the answer's cheer: drawn too, as the game, so the bars see each blow)
        b.draw(); b.update()
        if b.phase != "ANSWER_FEEDBACK":
            break


def ready(b, n=600):
    for _ in range(n):
        if b.phase == "MENU" and not b.dialogue_box.visible:
            return True
        box = b.dialogue_box
        if box.visible and (box.is_waiting_for_click or box.is_finished):
            click(box.rect.center)
        b.draw(); b.update()
    return False


def order(at, beats, name):
    got = [at.get(k) for k in beats]
    ok = all(v is not None for v in got) and all(a <= b_ for a, b_ in zip(got, got[1:]))
    check(ok, f"{name}: " + " -> ".join(f"{k} {at.get(k)}" for k in beats))
    return ok


def wild(foe, me, style="TRADITIONAL", trainer=False):
    """A battle against foe (a trainer's, for a knockout: no catch window), classic or on the map."""
    story.battle_style = style
    if style == "OVERWORLD":
        p = kanto("KANTO_ROUTE_1")
    story.player_team = [me]
    if trainer:
        b = TrainerBattleState(g, [foe], trainer_img_name="steven.png", trainer_class="YOUNGSTER", trainer_name="Joey",
                               area_name="KANTO_ROUTE_1")
    else:
        b = WildBattleState(g, foe, "KANTO_ROUTE_1")
    if style == "OVERWORLD":
        from src.states.overworld.overworld_battle import OverworldView
        b.previous_state = p
        _ic = p._icon

        def _icon(m, *a, **k):
            _drawn.add(id(m))
            return _ic(m, *a, **k)
        p._icon = _icon
        b.overworld = OverworldView(p, beside(p, "wild")[0])
    g.change_state(b)
    check(ready(b) and (style != "OVERWORLD" or getattr(b, "overworld", None) is not None), f"the battle reaches its menu ({type(b).__name__}, {style}, on the map: {getattr(b, 'overworld', None) is not None})")
    return b


FULL = ["move", "react", "number", "hp", "hp0", "fall", "fainted_text"]
for style in ("TRADITIONAL", "OVERWORLD"):
    print(f"== {style}")
    print("1) a hit that doesn't knock out: the move, the reaction with its number, then the HP drains")
    foe = mon(143, 60, ["SPLASH"])
    b = wild(foe, mon(6, 60, ["FLAMETHROWER", "TACKLE", "DOUBLE-KICK"]), style)
    fight(b, "FLAMETHROWER")
    at, _ = play(b, foe, "Flamethrower on Snorlax")
    order(at, ["move", "react", "number", "hp"], "normal hit")
    check("fall" not in at and "gone" not in at, "...and it stays up")

    print("2) a knockout: it falls only after its bar is empty, \"fainted!\" after the fall, then the Exp. bar")
    foe = mon(19, 10, ["SPLASH"])
    me = mon(6, 22, ["FLAMETHROWER", "TACKLE", "DOUBLE-KICK"])
    b = wild(foe, me, style, trainer=True)
    film = []
    fight(b, "FLAMETHROWER")
    at, lines = play(b, foe, "Flamethrower knocks out Rattata", film=film)
    order(at, FULL, "KO")
    check("gone" not in at, f"it stays standing till it falls (gone at {at.get('gone')})")
    if style == "TRADITIONAL":
        check(at.get("exp") is not None and at["exp"] >= at.get("fall", 10 ** 6), f"the Exp. bar fills after the fall ({at.get('exp')})")
        eff = [n for n, l in lines if "effective" in l]
        check(not eff or eff[0] < at.get("fall", 0), "\"super effective\" before the fall, as the games")
        gained = [n for n, l in lines if "gained" in l and "XP" in l.upper()]
        check(bool(gained) and gained[0] > at.get("fainted_text", 10 ** 6), f"the Exp. line after \"fainted!\" ({gained})")
    a0, a1 = at.get("move", 0), at.get("fainted_text", at.get("fall", len(film))) + 8
    pick = [f for n, f in film if a0 <= n <= a1]
    pick = pick[::max(1, len(pick) // 12)][:12]
    strip = pygame.Surface((320 * 4, 180 * 3))
    for k, f in enumerate(pick):
        strip.blit(f, (k % 4 * 320, k // 4 * 180))
    pygame.image.save(strip, os.path.join(SHOTS, f"ko_strip_{style.lower()}.png"))

    print("3) a multi-hit knockout: every blow lands, the fall after the last")
    foe = mon(19, 5, ["SPLASH"], hp=6)
    b = wild(foe, mon(6, 40, ["DOUBLE-KICK"]), style, trainer=True)
    fight(b, "DOUBLE-KICK")
    at, _ = play(b, foe, "Double Kick knocks out Rattata")
    order(at, FULL, "multi-hit KO")
    check("gone" not in at, "...standing till it falls")

    print("5) a critical hit: the same beats, \"A critical hit!\" with the drain")
    import random as _r
    foe = mon(143, 60, ["SPLASH"])
    b = wild(foe, mon(6, 60, ["FLAMETHROWER"]), style)
    _rr = _r.random
    _r.random = lambda: 0.0
    try:
        fight(b, "FLAMETHROWER")
        at, lines = play(b, foe, "a critical Flamethrower on Snorlax")
    finally:
        _r.random = _rr
    order(at, ["move", "react", "number", "hp"], "critical hit")
    crit = [n for n, l in lines if "critical" in l.lower()]
    check(bool(crit) and crit[0] >= at.get("react", 10 ** 6), f"\"A critical hit!\" after the blow lands ({crit})")

    print("6) two at once (recoil): the foe falls, \"fainted!\", then yours falls, then its \"fainted!\"")
    foe = mon(19, 10, ["SPLASH"])
    me = mon(6, 40, ["DOUBLE-EDGE"], hp=1)
    b = wild(foe, me, style, trainer=True)
    fight(b, "DOUBLE-EDGE")
    at, lines = play(b, foe, "Double-Edge knocks out both")
    order(at, FULL + ["fall_me", "me_text"], "both down")
    check("me_gone" not in at and "gone" not in at, f"each stands till its own fall (yours gone at {at.get('me_gone')})")

print("7) raid partners: each partner's blow its own hit - the boss reacts, then its bar drains, before the next")
story.battle_style = "TRADITIONAL"
from src.states import battle_many as _bm
story.player_team = [mon(9, 60, ["SPLASH"])]
boss = mon(143, 100, ["SPLASH"])
r = _bm.raid_battle(g, boss, "KANTO_ROUTE_1", partners=3)
r.RAID_ALLY_SHARE = 0.9   # (timing only: the turn's damage cap would leave the last partner nothing to show)
g.change_state(r)
check(ready(r), "the raid reaches its menu")
fight(r, "SPLASH")
at, lines = play(r, boss, "three partners strike the boss")
used = [n for n, l in lines if "'s " in l and " USED " in l.upper()]
ok = len(used) == 3 and all(any(u <= x < (used[i + 1] if i + 1 < len(used) else 10 ** 6) for x in r.reacts) and
                            any(u <= d0 < (used[i + 1] if i + 1 < len(used) else 10 ** 6) for d0, _d1 in r.drops)
                            for i, u in enumerate(used))
check(ok, f"each partner's line, then the boss reacts and drains (lines {used}, reacts {r.reacts}, drains {r.drops})")
check(all(any(x <= d0 for x in r.reacts) for d0, _d1 in r.drops), "every drain after a reaction")

print("8) N against one: one of two foes knocked out, the same order")
foes = [mon(19, 5, ["SPLASH"], hp=4), mon(143, 60, ["SPLASH"])]
story.player_team = [mon(6, 40, ["FLAMETHROWER"])]
nb = TrainerBattleState(g, foes, trainer_img_name="steven.png", trainer_class="GALAXY_GRUNT", trainer_name="Grunt",
                        area_name="KANTO_ROUTE_1", options={"many": {}})
g.change_state(nb)
check(ready(nb), f"the battle reaches its menu ({type(nb).__name__})")
fight(nb, "FLAMETHROWER")
at, _ = play(nb, foes[0], "Flamethrower knocks out one of two")
order(at, FULL, "N-against-one KO")
check("gone" not in at, "...standing till it falls")

print("4) doubles: a knockout in a double battle, the same order")
story.battle_style = "TRADITIONAL"
foes = [mon(19, 5, ["SPLASH"], hp=4), mon(143, 60, ["SPLASH"])]
story.player_team = [mon(6, 40, ["FLAMETHROWER"]), mon(9, 40, ["SPLASH"])]
bb = TrainerBattleState(g, foes, trainer_img_name="steven.png", trainer_class="TWINS", trainer_name="Amy & Liv",
                        area_name="KANTO_ROUTE_1", options={"double": True})
g.change_state(bb)
check(ready(bb), "the double battle reaches its menu")
fight(bb, "FLAMETHROWER")
if bb.phase == "MENU":
    fight(bb, "SPLASH")
at, _ = play(bb, foes[0], "Flamethrower knocks out Rattata (doubles)")
order(at, FULL, "doubles KO")
check("gone" not in at, "...standing till it falls")

print(f"##### {fails} failures")
