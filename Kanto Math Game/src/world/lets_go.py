"""Let's Go (12-15, Systems 2; Jordan: "your lead beats nearby weaker wild Pokemon with no battle screen, for small Exp and
materials", every region): Scarlet and Violet's auto battles on every walked route and cave.

The LET'S GO button (bottom left, beside the map; G on the keyboard, R on a controller) sends the Pokemon walking behind you
out. It runs to the nearest wild one it can beat, knocks it out in one go, then on to the next; with nobody left it comes
back. Pressed again, it comes back at once. You can walk on meanwhile; it catches up.

As in Scarlet (Serebii's and Nintendo Life's Let's Go pages, read 12-15): one round, won on level and type; no battle screen,
no catching and no effort values; a small share of the Exp, half of that for the rest of the team; it loses a little HP but
never faints, and at 1 HP it won't go until it's healed; never at a Shiny. A level gained this way doesn't evolve it then.
Ours: it only goes for the ones it would beat (Scarlet's may lose), not for legends, roamers or the special ones below;
EXP, HURT, REACH (no page gives the numbers); and the materials outside Paldea.

Both are map movers of kind "walkup" while it lasts (src/states/overworld/wild_walkup.py: drawn lunging, struck, fainting).
Check: dev/checks/lets_go_body.py (bash dev/checks/run.sh lets_go)."""
import math
import random
from collections import deque
from types import SimpleNamespace

from src.dungeon import core, npc

EXP = 0.25        # (of a wild battle's Exp)
HURT = 0.10       # (of its full HP, for an even match; less for an easy one)
REACH = 9         # (steps it runs to a wild one)
AWAY = 14         # (this far from you, it gives up and is back beside you)
PACE = 2          # (motion ticks a frame: running)
LUNGE, STRUCK, FAINT = 14, 10, 20   # (frames)


# ------------------------------------------------------------------------------------------- who can it beat
def strength(game, mon, foe):
    """How strong mon is against foe: its level, by how well its better type does (four times as good counts double)."""
    from src.pokemon.mechanics import TypeAdvantage
    chart = TypeAdvantage(game.loader.area_data.get("TYPE_CHART", {}))
    best = max((chart.get_multiplier(t, foe.types) for t in mon.types or ()), default=1.0)
    return mon.level * math.sqrt(min(4.0, max(0.25, best)))


def beats(game, mon, foe):
    return strength(game, mon, foe) > strength(game, foe, mon)


def fair(mover):
    """Is it an ordinary wild Pokemon: not Shiny, a legend, a roamer, an Alpha, or one that came for something special."""
    from src.pokemon import balance
    p = mover.payload
    return (mover.kind == "wild" and p is not None and getattr(p, "current_hp", 0) > 0 and getattr(mover, "size", 1) == 1
            and not getattr(p, "is_shiny", False) and not balance.is_legendary(p.id)
            and not any(getattr(p, k, None) for k in ("roamer", "_dexnav", "snack_visitor", "raid_stage", "raid_kind", "_story_tera", "alpha")))


# ------------------------------------------------------------------------------------------- the ground
def _free(state, t, me):
    """Can it run onto t (your own Pokemon passes over things lying there, not over anyone)."""
    f = state.run.floor
    if not f.walkable(*t) or f.tile(*t) == core.SURF or t in f.exits or (getattr(f, "decor", None) or {}).get(t):
        return False
    return t != tuple(state.run.player) and not any(o is not me and (o.x, o.y) == t for o in f.movers)


def _steps(state, me, start, goal=None, depth=REACH):
    """The way from start to beside goal ([] when there already), None if it can't. goal None: {tile: steps} in reach."""
    prev, far, todo = {start: None}, {start: 0}, deque([start])
    while todo:
        cur = todo.popleft()
        if goal is not None and abs(cur[0] - goal[0]) + abs(cur[1] - goal[1]) == 1:
            way = []
            while cur != start:
                way.append(cur)
                cur = prev[cur]
            return way[::-1]
        if far[cur] >= depth:
            continue
        for dx, dy in core.DIRS:
            t = (cur[0] + dx, cur[1] + dy)
            if t not in prev and _free(state, t, me):
                prev[t], far[t] = cur, far[cur] + 1
                todo.append(t)
    return None if goal is not None else far


def near(state, start, me=None):
    """The wild ones it can reach from start that you can see, the nearest first: [(steps, mover)]."""
    far = _steps(state, me, start)
    out = []
    for m in state.run.floor.movers:
        if m.kind != "wild" or not state.run.visible(m.x, m.y):
            continue
        d = min((far[t] for t in ((m.x + dx, m.y + dy) for dx, dy in core.DIRS) if t in far), default=None)
        if d is not None:
            out.append((d, m))
    return sorted(out, key=lambda o: o[0])


# ------------------------------------------------------------------------------------------- out and back
def _mine(state):
    """(the Pokemon that goes, True if it's you: synced with it in the Terarium, src/world/paldea_synchro.py - 12-15)."""
    from src.world import paldea_synchro
    if paldea_synchro.on(state):
        return paldea_synchro.lead(state.game.story_manager), True
    return state.follower(), False


def can(state):
    """Is there a LET'S GO button here: a route or cave with its own wild Pokemon, and one of yours walking with you."""
    return (hasattr(state, "run") and not getattr(state, "contest", None) and not getattr(state, "safari", None)
            and not getattr(state, "no_lets_go", False)
            and (getattr(state, "_lg", None) is not None or _mine(state)[0] is not None))


def button(state):
    """(label, ready, small text) for the map's button."""
    lg = getattr(state, "_lg", None)
    if lg is not None:
        return ("COME BACK", True, lg["mon"].display_name) if not lg["home"] else ("LET'S GO", False, "coming back")
    mon = _mine(state)[0]
    return "LET'S GO", mon is not None and mon.current_hp > 1, "needs a rest" if mon is None or mon.current_hp <= 1 else "auto battle"


def press(state):
    if not can(state) or state.mode != "MAP" or state.dialogue_box.visible or getattr(state, "_scene_lock", False):
        return
    lg = getattr(state, "_lg", None)
    if lg is not None:
        _let_be(lg)
        lg["home"] = True
        return
    mon, synced = _mine(state)
    name = mon.display_name.upper()
    if state.run.floor.tile(*state.run.player) == core.SURF:
        state.flash("Not out on the water!")
        return
    if mon.current_hp <= 1:
        state.flash(f"{name} needs a rest first!")
        return
    for f in getattr(state.run, "floors", None) or [state.run.floor]:   # (never two of it)
        f.movers[:] = [m for m in f.movers if not getattr(m, "lets_go", False)]
    at = tuple(state.run.player if synced else getattr(state, "partner", None) or state.run.player)
    seen = near(state, at)
    if not seen:
        state.flash("No wild Pokemon nearby.")
        return
    if not any(fair(m) and beats(state.game, mon, m.payload) for _d, m in seen):
        _d, m = seen[0]
        if not fair(m):
            state.flash(f"{name} won't battle that one!")
        else:
            state.flash(f"{m.payload.display_name.upper()} looks too strong for {name}!")
        return
    me = core.Mover("walkup", at[0], at[1], payload=mon, facing=tuple(getattr(state, "facing", (0, 1))))
    me.motion = npc.Motion(at, seed="letsgo", facing=me.facing)
    me.through = me.lets_go = True   # (you walk through it: Floor.mover_at leaves it out)
    state.run.floor.movers.append(me)
    state._lg = {"mon": mon, "me": me, "floor": state.run.floor, "foe": None, "t": 0, "home": False, "wait": 0,
                 "synced": at if synced else None}   # (synced: it's you that dashes out, for one round, and back)
    if getattr(mon, "cry", None):
        mon.cry.play()


def _let_be(lg):
    """The wild one it was at goes on as it was."""
    foe, lg["foe"], lg["t"] = lg["foe"], None, 0
    if foe is not None and foe.kind == "walkup":
        foe.kind, foe._wu_off, foe._wu_flash, foe._wu_sink, foe._wu_alpha = "wild", (0, 0), False, 0, 255
    lg["me"]._wu_off = (0, 0)


def back(state):
    """It's beside you again."""
    lg, state._lg = getattr(state, "_lg", None), None
    if lg:
        _let_be(lg)
        lg["floor"].movers[:] = [m for m in lg["floor"].movers if m is not lg["me"]]


def tick(state):
    """A frame of it (DungeonState.update)."""
    lg = state._lg
    me, mon = lg["me"], lg["mon"]
    if (state.mode != "MAP" or state.run.floor is not lg["floor"] or me not in state.run.floor.movers
            or (lg.get("synced") and tuple(state.run.player) != lg["synced"])
            or mon not in state.game.story_manager.player_team or getattr(state, "_scene_lock", False)):
        back(state)   # (a battle, another floor, a scene: back in step with you)
        return
    if state.dialogue_box.visible:
        return
    foe = lg["foe"]
    if foe is not None and foe.kind == "walkup":
        _fight(state, lg)
        return
    mo = me.motion
    px, py = state.run.player
    for _ in range(PACE):
        if mo.moving():
            mo.tick(lambda t: True)
    me.x, me.y = mo.pos
    me.facing = mo.facing
    if mo.moving():
        return
    if abs(me.x - px) + abs(me.y - py) > AWAY:
        back(state)
        return
    here = (me.x, me.y)
    if not lg["home"]:
        if foe is None or foe not in lg["floor"].movers:
            foe = lg["foe"] = next((m for _d, m in near(state, here, me) if mon.current_hp > 1 and fair(m) and beats(state.game, mon, m.payload)), None)
        way = _steps(state, me, here, (foe.x, foe.y), REACH + 4) if foe is not None else None
        if way:
            mo.step_to(way[0])
            return
        if way is not None:   # (beside it)
            mo.face((foe.x, foe.y))
            me.facing = mo.facing
            foe.kind, foe.alert, foe.facing = "walkup", False, (-me.facing[0], -me.facing[1])
            lg["t"] = 0
            state.game.data.mark_seen(foe.payload.id)
            return
        if foe is not None:
            lg["foe"] = None
            return
        lg["home"] = True
    spot = tuple(lg.get("synced") or state.partner or state.run.player)   # (home: the step behind you)
    if here == spot or abs(me.x - px) + abs(me.y - py) <= 1:
        back(state)
        return
    way = _steps(state, me, here, spot, AWAY + 6)
    if not way:
        back(state)
        return
    mo.step_to(way[0])


def _fight(state, lg):
    """One round: it lunges, the wild one is struck and faints."""
    me, foe = lg["me"], lg["foe"]
    lg["t"] += 1
    t, (fx, fy) = lg["t"], me.facing
    if t <= LUNGE:
        k = math.sin(math.pi * t / LUNGE) * 26
        me._wu_off = (int(fx * k), int(fy * k))
    if LUNGE // 2 <= t < LUNGE // 2 + STRUCK:
        if t == LUNGE // 2 and getattr(foe.payload, "cry", None):
            foe.payload.cry.play()
        k = 8 * (1 - (t - LUNGE // 2) / STRUCK)
        foe._wu_off, foe._wu_flash = (int(fx * k) or 1, int(fy * k)), (t // 3) % 2 == 0
    f0 = LUNGE // 2 + STRUCK
    if t >= f0:
        k = min(1.0, (t - f0) / FAINT)
        foe._wu_off, foe._wu_flash, foe._wu_sink, foe._wu_alpha = (0, 0), False, int(28 * k), int(255 * (1 - k))
    if t >= f0 + FAINT:
        me._wu_off = (0, 0)
        lg["foe"] = None
        lg["home"] = lg["home"] or bool(lg.get("synced"))
        won(state, lg["mon"], foe)


# ------------------------------------------------------------------------------------------- what it brings
def won(state, mon, mover, rng=random):
    """The wild one is beaten: HP, Exp. and materials; what to show."""
    game, foe = state.game, mover.payload
    ease = min(1.0, strength(game, foe, mon) / max(0.01, strength(game, mon, foe)))
    mon.current_hp = max(1, int(mon.current_hp - max(1, round(mon.get_max_hp() * HURT * ease))))
    foe.current_hp = 0
    state.run.remove(mover)
    lines = state._sw_exp(foe, EXP, lead=mon, auto=True)
    got = materials(state, mover, rng)
    said = [s for s in lines if "The rest of" not in s] + ([got] if got else [])
    state.flash("   ".join(said[:1] + [s for s in said[1:] if "grew to" in s][:1] + ([got] if got else [])), 110)
    learnt = [s for s in lines if " learned " in s]
    if learnt:
        state.say(learnt)
    return said


def materials(state, mover, rng=random):
    """What it left, as after a battle there: Hisui's own drops, else its family's material (Scarlet's table)."""
    game, foe = state.game, mover.payload
    region = game.story_manager.get_current_region()
    fought = SimpleNamespace(game=game, opponent_team=[foe], trainer_class="WILD", catch_phase=None)
    if region == "HISUI":
        from src.world import hisui_grit, hisui_outbreaks, hisui_spawns
        hisui_spawns.gone(state, mover)
        hisui_outbreaks.battle_over(fought)
        return hisui_grit.battle_over(fought)
    from src.world import paldea_lp
    if region == paldea_lp.REGION:
        return paldea_lp.battle_over(fought)
    drop = paldea_lp.wild_drop(game, foe, rng, anywhere=True)
    return f"Found {drop[0]} x{drop[1]}!" if drop else ""
