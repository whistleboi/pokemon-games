# Paldea's eight Gym Leaders fought turn by turn on the real battle screen (F14, 12-12; the region checklist's "battles
# fought turn by turn": the paldea_story parts win them outright). Each battle is the walked map's own (town_maps.json),
# started as their talk starts it, then fought through the battle buttons: their team at its levels, their own court behind
# them, their last Pokemon Terastallized into their type, the Badge and the TM. Made from galar_leaders. Lean: a fresh
# Paldea game, no save.
#   bash dev/checks/run.sh paldea_leaders
import json
import os
import random

import pygame

random.seed(1212)   # (the same crits and misses every run)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]


def walk(o):
    """Every dict inside o."""
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


story.enter_region("PALDEA")
F = story.story_flags
F.update({"paldea_version": "SCARLET", "starter_paldea": 906})
BATTLES = ("TrainerBattleState", "DoubleBattleState")
ace = mk(150); ace.level = 100; ace.moves = ["PSYSTRIKE", "THUNDERBOLT", "ICE-BEAM", "FLAMETHROWER"]
ace2 = mk(150); ace2.level = 100; ace2.moves = list(ace.moves)
story.player_team = [ace]


def _click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        left = g.ui_manager.unconsumed([pygame.event.Event(kind, button=1, pos=pos)])
        if left:
            g.current_state.handle_events(left)


def _to_battle(n=900):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ in BATTLES:
            return st
        box = getattr(st, "npc_dialogue", None) or getattr(st, "dialogue_box", None)
        if box is not None and getattr(box, "visible", True) and not getattr(box, "is_finished", True):
            box.advance()
        st.update()
    return None


def _best(b):
    """The move that hits this foe hardest by type (the check's own pick: Psystrike, else the right coverage)."""
    foe = getattr(b, "opponent_pokemon", None)
    types = [str(t).upper() for t in (getattr(foe, "types", None) or [])]
    if any(t in ("DARK",) for t in types):
        return 1 if "WATER" in types or "FLYING" in types else 3 if "STEEL" in types or "ICE" in types else 1
    if any(t == "STEEL" for t in types):
        return 3
    if any(t in ("DRAGON", "GRASS", "FLYING", "GROUND") for t in types):
        return 2
    return 0


def _play(b):
    """Fight it out: the move that suits the foe, the right answer, turn after turn; the turns taken."""
    turns = 0
    for _ in range(120):
        if g.current_state is not b or getattr(b, "player_won", False):
            break
        for _f in range(500):
            if b.phase == "MENU" and not b.dialogue_box.visible:
                break
            if b.dialogue_box.visible and not b.dialogue_box.is_finished:
                b.dialogue_box.advance()
            b.update()
            if g.current_state is not b:
                break
        if g.current_state is not b or b.phase != "MENU":
            continue
        for p in story.player_team:   # (kept standing, PP too: the check is the Leaders' battles, not our luck)
            if p.current_hp > 0:
                p.current_hp = p.get_max_hp()
            p.pp = {}
        _click(b.action_menu.buttons[0].rect.center)
        mb = b.move_buttons[min(_best(b), len(b.move_buttons) - 1)]
        _click(mb.rect.center)
        if getattr(b, "math_ui", None) is not None and getattr(b, "options", None):
            b.math_ui.on_click(b.options.index(b.correct_ans))
        turns += 1
    return turns


def _finish(b):
    for _f in range(3000):
        if g.current_state is not b:
            break
        if b.dialogue_box.visible and not b.dialogue_box.is_finished:
            b.dialogue_box.advance()
        b.update()
    for _ in range(100):
        g.current_state.update()


TYPE = {"Katy": "BUG", "Brassius": "GRASS", "Iono": "ELECTRIC", "Kofu": "WATER", "Larry": "NORMAL", "Ryme": "GHOST", "Tulip": "PSYCHIC", "Grusha": "ICE"}
FOUND = {}
for k in PALDEA:
    for d in walk(T[k]):
        b = d.get("battle")
        if isinstance(b, dict) and b.get("class") == "GYM_LEADER" and b.get("badge_reward"):
            FOUND.setdefault(b["name"], (k, d))
check(set(FOUND) == set(TYPE), f"the eight Leaders' battles on the walked maps ({sorted(FOUND)})")


def leader(who, n):
    from src.states.overworld import CityState
    from src.states.overworld.common import _start_event_battle
    key, ev = FOUND[who]
    info = dict(ev["battle"], _intro_lines=list(ev.get("lines") or [who + ": Let's battle!"]))
    print(f"{n + 1}) {who} ({key})")
    story.current_area_key = key
    story.player_team = [ace, ace2] if (info.get("options") or info.get("battle_options") or {}).get("double") or info.get("double") else [ace]   # (two up: a Double Battle; one alone, so no "Change Pokemon?")
    for p in story.player_team:
        p.current_hp = p.get_max_hp()
    st = CityState(g); g.states["city"] = st; g.change_state(st)
    tm = [k for k in (info.get("rewards") or {}) if str(k).startswith("TM")]
    tm0 = {k: story.inventory.get(k, 0) for k in tm}
    g.change_state(_start_event_battle(g, key, info, ev.get("flag")))
    b = _to_battle()
    check(b is not None, f"  their battle starts ({type(g.current_state).__name__})")
    if b is None:
        return
    got = [(p.id, p.level) for p in b.opponent_team if p]
    want = list(zip(info["team"], info["levels"]))
    check(got == want, f"  their team at its levels ({got})")
    bg = os.path.basename(str(getattr(b, "bg_path", None) or getattr(b, "_bg_path", None) or ""))
    if bg:
        print("   (behind them: " + bg + ")")
    last = b.opponent_team[-1]
    turns = _play(b)
    check(getattr(b, "player_won", False) and turns >= len(want) // (2 if type(b).__name__ == "DoubleBattleState" else 1),
          f"  beaten turn by turn ({turns} turns, {type(b).__name__})")
    check(bool(b._gimmicks().get("tera_used", {}).get("opponent")) and str(getattr(last, "tera_type", "")).upper() == TYPE[who],
          f"  their last Pokemon Terastallized: {TYPE[who].title()} ({getattr(last, 'tera_type', None)})")
    _finish(b)
    badge = info["badge_reward"]
    check(badge in story.badges.get("PALDEA", []), f"  the {badge.title()} Badge ({story.badges.get('PALDEA')})")
    check(all(story.inventory.get(k, 0) > tm0[k] for k in tm), f"  and {', '.join(tm) or 'no TM'}")


for i, who in enumerate(TYPE):
    if who in FOUND:
        leader(who, i)

print("9) the Champion again: the first Academy Ace Tournament (Arven, Jacq, Dendra, Geeta), every battle turn by turn")
from src.world import paldea_ace as _ace   # noqa: E402
PG = json.load(open("assets/data/paldea_postgame.json", encoding="utf-8"))
from src.states.overworld import CityState   # noqa: E402
story.player_team = [ace]
ace.current_hp = ace.get_max_hp()
F.update({"beat_paldea_champion": True, "pd_ace_told": True})
F.update({"pd_insp_" + w.lower(): True for w in TYPE})
story.current_area_key = "PALDEA_ACADEMY"
st = CityState(g); g.states["city"] = st; g.change_state(st)
_ace.begin(g, first=True)
for who in PG["first"]:
    b = _to_battle(3000)
    e = _ace.entry(g, who)
    check(b is not None and [p.id for p in b.opponent_team if p] == list(e["team"]), f"  {PG['trainers'][who]['name']}: {e['team']}")
    if b is None:
        break
    turns = _play(b)
    check(getattr(b, "player_won", False) and turns >= len(e["team"]), f"  beaten turn by turn ({turns} turns)")
    for _f in range(3000):   # (its end words, up to the next battle or the map)
        if g.current_state is not b:
            break
        if b.dialogue_box.visible and not b.dialogue_box.is_finished:
            b.dialogue_box.advance()
        b.update()
for _ in range(300):
    g.current_state.update()
check(F.get("pd_ace_won"), "the tournament won")

print(f"\n##### {len(fails)} failures")
