# Galar's eight Gym Leaders fought turn by turn (12-07, the region checklist's "battles fought turn by turn": galar_story
# wins them outright). Each one started as the walked Gym's pitch starts them (gym_lobby.leader_in_room, the Gym's own
# entry in galar_area_data.json), then fought through the battle buttons: their team at its levels, the Dynamax on their
# last Pokemon (a Power Spot; Piers none), the Badge and the TM. Shield's eight, then Sword's Bea and Gordie.
# Lean: a fresh Galar game, no save.
#   bash dev/checks/run.sh galar_leaders
import json, os
import pygame

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("GALAR")
F = story.story_flags
F["starter_galar"] = 810
F["galar_version"] = "SHIELD"
ad = json.load(open(os.path.join(g.assets.assets_dir, "data", "galar_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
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


def leader(key, badge, nbadges):
    from src.states.overworld import CityState
    from src.states.overworld import gym_lobby
    story.current_area_key = key
    gym = story.get_current_area_data().get("gym") or {}
    L = gym.get("leader") or {}
    print("%s) %s" % (key, L.get("name")))
    story.badges["GALAR"] = [b for b in ["GRASS", "WATER", "FIRE", "GHOST" if not sword else "FIGHTING", "FAIRY",
                                         "ICE" if not sword else "ROCK", "DARK", "DRAGON"]][:nbadges]
    story.player_team = [ace, ace2] if (gym.get("leader") or {}).get("battle_options", {}).get("double") else [ace]
    for p in story.player_team:
        p.current_hp = p.get_max_hp()
    from src import minigames
    F[minigames.done_flag(key)] = True   # (the Gym's minigame won: galar_story plays the mission fields)
    st = CityState(g); g.states["city"] = st; g.change_state(st)
    tm = [k for k in (L.get("rewards") or {}) if str(k).startswith("TM")]
    tm0 = {k: story.inventory.get(k, 0) for k in tm}
    gym_lobby.leader_in_room(st)
    b = _to_battle()
    check(b is not None, f"  {L.get('name')}'s battle starts from the pitch ({type(g.current_state).__name__})")
    if b is None:
        return
    got = [(p.id, p.level) for p in b.opponent_team if p]
    want = list(zip(L["team"], L["levels"]))
    check(got == want, f"  their team at its levels ({got})")
    turns = _play(b)
    dmax = b._gimmicks().get("dmax_used", {}).get("opponent")
    check(getattr(b, "player_won", False) and turns >= len(want) // (2 if type(b).__name__ == "DoubleBattleState" else 1),
          f"  beaten turn by turn ({turns} turns, {type(b).__name__})")
    if "PIERS" in str(L.get("name")).upper():
        check(not dmax, "  Piers doesn't Dynamax (Spikemuth has no Power Spot)")
    else:
        check(bool(dmax), "  their last Pokemon Dynamaxed")
    _finish(b)
    check(badge in story.badges.get("GALAR", []), f"  the {badge.title()} Badge ({story.badges.get('GALAR')})")
    check(all(story.inventory.get(k, 0) > tm0[k] for k in tm), f"  and {', '.join(tm) or 'no TM'}")


sword = False
for i, (key, badge) in enumerate([("TURFFIELD", "GRASS"), ("HULBURY", "WATER"), ("MOTOSTOKE", "FIRE"), ("STOW_ON_SIDE", "GHOST"),
                                  ("BALLONLEA", "FAIRY"), ("CIRCHESTER", "ICE"), ("SPIKEMUTH", "DARK"), ("HAMMERLOCKE", "DRAGON")]):
    leader(key, badge, i)
print("Sword")
sword = True
F["galar_version"] = "SWORD"
from src.world import gym_swaps
gym_swaps.apply(g)   # (as the version pick does)
for key, badge, n, who in (("STOW_ON_SIDE", "FIGHTING", 3, "Bea"), ("CIRCHESTER", "ROCK", 5, "Gordie")):
    story.current_area_key = key
    F.pop("gym_progress_" + key, None)   # (Shield's win above: a real save meets only one of the two)
    check(((story.get_current_area_data().get("gym") or {}).get("leader") or {}).get("name") == who, f"Sword: {who}'s Gym")
    leader(key, badge, n)

print(f"\n##### {len(fails)} failures")
