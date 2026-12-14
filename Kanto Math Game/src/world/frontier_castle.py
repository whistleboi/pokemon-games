"""Sinnoh's Battle Castle by Platinum's rules (Sinnoh G9-3, 12-14; Bulbapedia's "Battle Castle" page).

- Enter three Pokemon; they battle at Lv 50 (higher ones brought down for the battle) and their own held items are put
  away - in the Castle you rent items with Castle Points (CP).
- Darach gives 10 CP at the start of a streak. Your Pokemon are NOT healed between battles: after a win, status is cured
  and a fainted Pokemon gets back up with 1 HP; everything else you pay for.
- CP for a win (Platinum's table): 3 for each Pokemon still standing; 3 for each at full HP, 2 at half or more, 1 below
  half; 1 for each with no status; 8 / 6 / 4 for using at most 5 / 10 / 15 PP; 7 for each foe you made 5 levels stronger.
- Before each battle, spend CP: restore HP (10), PP (8, Recovery Rank 2) or both (12, Rank 3); rent an item (Platinum's
  prices; Item Rank 1 Berries, 2 more items, 3 the rest); see the foe's Pokemon (1) and, at Info Rank 2, its moves (5);
  make the foes 5 levels stronger (1 each) or weaker (15 each). Rank up: Recovery 100 / 100, Item 100 / 150, Info 50.
- A loss (or leaving) ends the streak: CP, Ranks and rentals are gone. Castle Valet Darach ends the streak as everywhere
  (frontier.py: 5, then 10 wins). Left out: the Pass (Platinum: after 21 wins, 50 CP), and the stats look (2 CP).
Flags: frontier_scastle_cp, _ranks {recovery, item, info}, _mons [species], _items {species: item}, _foe {team, delta,
seen}, _snap (HP / PP before the battle, for the CP)."""
import random

FAC = "scastle"
START_CP = 10
LEVEL = 50
HEAL = {"HP": (10, 1), "PP": (8, 2), "ALL": (12, 3)}          # kind: (CP, Recovery Rank needed)
RANK_COST = {"recovery": (100, 100), "item": (100, 150), "info": (50,)}
SEE, MOVES, UP, DOWN = 1, 5, 1, 15
# Platinum's rentals: (item, CP, Item Rank)
ITEMS = [("CHERI_BERRY", 2, 1), ("CHESTO_BERRY", 2, 1), ("PECHA_BERRY", 2, 1), ("RAWST_BERRY", 2, 1), ("ASPEAR_BERRY", 2, 1),
         ("PERSIM_BERRY", 2, 1), ("LUM_BERRY", 5, 1), ("SITRUS_BERRY", 5, 1),
         ("KINGS_ROCK", 10, 2), ("QUICK_CLAW", 15, 2), ("POWER_HERB", 5, 2), ("SHELL_BELL", 15, 2), ("METRONOME", 10, 2),
         ("LIGHT_CLAY", 10, 2), ("GRIP_CLAW", 10, 2), ("BIG_ROOT", 10, 2), ("TOXIC_ORB", 10, 2), ("FLAME_ORB", 10, 2),
         ("LIGHT_BALL", 15, 2), ("THICK_CLUB", 15, 2),
         ("WHITE_HERB", 5, 3), ("FOCUS_BAND", 15, 3), ("FOCUS_SASH", 10, 3), ("LEFTOVERS", 20, 3), ("BRIGHT_POWDER", 20, 3),
         ("SCOPE_LENS", 20, 3), ("WIDE_LENS", 20, 3), ("ZOOM_LENS", 20, 3), ("CHOICE_BAND", 20, 3), ("CHOICE_SPECS", 20, 3),
         ("CHOICE_SCARF", 20, 3), ("MUSCLE_BAND", 20, 3), ("WISE_GLASSES", 20, 3), ("EXPERT_BELT", 20, 3), ("LIFE_ORB", 20, 3)]
ITEMS += [(b + "_BERRY", 5, 3) for b in ("LIECHI", "GANLON", "SALAC", "PETAYA", "APICOT", "LANSAT", "STARF", "OCCA", "PASSHO",
                                          "WACAN", "RINDO", "YACHE", "CHOPLE", "KEBIA", "SHUCA", "COBA", "PAYAPA", "TANGA",
                                          "CHARTI", "KASIB", "HABAN", "COLBUR", "BABIRI", "CHILAN")]


def _f(game):
    return game.story_manager.story_flags


def cp(game):
    return int(_f(game).get("frontier_scastle_cp", 0) or 0)


def spend(game, n):
    if cp(game) < n:
        return False
    _f(game)["frontier_scastle_cp"] = cp(game) - n
    return True


def ranks(game):
    return dict({"recovery": 1, "item": 1, "info": 1}, **(_f(game).get("frontier_scastle_ranks") or {}))


def rank_up(game, kind):
    r = ranks(game)
    costs = RANK_COST[kind]
    if r[kind] > len(costs) or not spend(game, costs[r[kind] - 1]):
        return False
    r[kind] += 1
    _f(game)["frontier_scastle_ranks"] = r
    return True


def entered(game):
    """[(team index, Pokemon)] for the three entered, in the order entered."""
    team = game.story_manager.player_team
    out, used = [], set()
    for pid in _f(game).get("frontier_scastle_mons") or []:
        for i, p in enumerate(team):
            if p and p.id == pid and i not in used:
                out.append((i, p)); used.add(i)
                break
    return out


def rentals(game):
    return dict(_f(game).get("frontier_scastle_items") or {})


def rent(game, idx, item):
    """Rent an item for the entered Pokemon at team index idx."""
    row = next((r for r in ITEMS if r[0] == item), None)
    if not row or row[2] > ranks(game)["item"] or not spend(game, row[1]):
        return False
    r = rentals(game)
    r[str(game.story_manager.player_team[idx].id)] = item
    _f(game)["frontier_scastle_items"] = r
    return True


def heal(game, idx, kind):
    from src.pokemon import pp as _pp
    price, need = HEAL[kind]
    if ranks(game)["recovery"] < need or not spend(game, price):
        return False
    p = game.story_manager.player_team[idx]
    if kind in ("HP", "ALL"):
        p.current_hp = p.get_max_hp()
    if kind in ("PP", "ALL"):
        _pp.restore_all(p)
    return True


def reset(game):
    for k in ("cp", "ranks", "items", "foe", "snap"):
        _f(game).pop(f"frontier_scastle_{k}", None)


# ---------------------------------------------------------------- the next foe (picked at the counter, so you can look)
def foe(game):
    from src.world import frontier
    f = _f(game).get("frontier_scastle_foe")
    if not f:
        f = {"team": None, "delta": 0, "seen": False, "moves": False}
        _f(game)["frontier_scastle_foe"] = f
    if f["team"] is None and not frontier.brain_next(game, FAC):
        f["team"] = frontier._team(game, frontier._groups(game, FAC), n=3, fac=FAC)
    return f


def foe_level(game):
    return LEVEL + int(foe(game).get("delta", 0))


def foe_words(game):
    from src.world import frontier
    f = foe(game)
    names = []
    for pid in f["team"] or []:
        info = game.assets.movesets.get(str(pid)) or {}
        names.append(str(info.get("name", pid)).replace("-", " ").title())
    out = [f"The next Trainer's Pokemon: {', '.join(names)} - Lv {foe_level(game)}."]
    if f.get("moves"):
        for pid in f["team"] or []:
            mv = (game.assets.movesets.get(str(pid)) or {}).get("moves") or []
            if isinstance(mv, list) and mv:
                last = [m if isinstance(m, str) else m.get("move", "") for m in mv][-4:]
                out.append(f"{str((game.assets.movesets.get(str(pid)) or {}).get('name', pid)).title()}: "
                           + ", ".join(str(m).replace("-", " ").title() for m in last))
    return out


# ---------------------------------------------------------------- CP for a win
def _snap(game):
    from src.pokemon import pp as _pp
    out = {}
    for i, p in entered(game):
        out[str(i)] = sum(_pp.left(game, p, m) for m in (getattr(p, "moves", None) or []) if m)
    _f(game)["frontier_scastle_snap"] = out


def earned(game):
    """Platinum's CP for the battle just won (the team as it stands now)."""
    from src.pokemon import pp as _pp
    snap = _f(game).get("frontier_scastle_snap") or {}
    got, used = 0, 0
    for i, p in entered(game):
        hp, top = p.current_hp, max(1, p.get_max_hp())
        if hp > 0:
            got += 3
            got += 3 if hp >= top else 2 if hp * 2 >= top else 1
        if not getattr(p, "status", None):
            got += 1
        if str(i) in snap:
            used += max(0, snap[str(i)] - sum(_pp.left(game, p, m) for m in (getattr(p, "moves", None) or []) if m))
    got += 8 if used <= 5 else 6 if used <= 10 else 4 if used <= 15 else 0
    if foe(game).get("delta", 0) > 0:
        got += 7 * len(foe(game)["team"] or [1, 1, 1])
    return got


# ---------------------------------------------------------------- the battle (frontier_rules.rental_apply / _restore)
def apply(b):
    opts = getattr(b, "battle_options", None) or {}
    idxs = opts.get("castle_team")
    if idxs is None:
        return False
    story = b.game.story_manager
    team = story.player_team
    mine = [team[i] for i in idxs if i < len(team) and team[i] is not None]
    held = rentals(b.game)
    b._castle_held = [(p, p.held_item, held.get(str(p.id))) for p in mine]
    for p, _old, rented in b._castle_held:
        p.held_item = rented
    b._rental_saved = team
    story.player_team = mine
    return True


def restore(b):
    saved = getattr(b, "_castle_held", None)
    if not saved:
        return
    r = rentals(b.game)
    for p, old, rented in saved:
        if rented and not p.held_item:   # (a rented Berry eaten, a Focus Sash used: gone)
            r.pop(str(p.id), None)
        p.held_item = old
    _f(b.game)["frontier_scastle_items"] = r
    b._castle_held = None


# ---------------------------------------------------------------- frontier.py hooks
def next_trainer(game, info):
    from src.world import frontier
    f = foe(game)
    if not frontier.brain_next(game, FAC) and f.get("team"):
        info["team"] = list(f["team"])
        info.pop("movesets", None)
    info["levels"] = [foe_level(game)] * len(info.get("team") or [])
    info["battle_options"] = dict(info.get("battle_options") or {}, castle_team=[i for i, _ in entered(game)],
                                  level_cap=LEVEL, no_bag=True)
    _snap(game)
    return info


def after_battle(game, won):
    from src.world import frontier
    if not won or frontier.wins(game, FAC) == 0:
        reset(game)
        return ["Your Castle Points, Ranks and rentals were handed back."] if not won else []
    got = earned(game)
    _f(game)["frontier_scastle_cp"] = cp(game) + got
    for _, p in entered(game):   # (no healing in the Castle: status cured, the fainted back up with 1 HP)
        p.cure_status()
        if p.current_hp <= 0:
            p.current_hp = 1
    _f(game).pop("frontier_scastle_foe", None)
    return [f"You earned {got} CP! You have {cp(game)} CP."]


# ---------------------------------------------------------------- the counter, before each battle
def counter(state, game, then):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import frontier
    flags = _f(game)
    go = game.change_state

    def menu(words=None):
        if words:
            return _say_then(game.current_state, words, menu)
        r = ranks(game)
        rows = [("Battle!", "go")]
        rows += [(f"Restore HP - {HEAL['HP'][0]} CP", "HP")]
        if r["recovery"] >= 2:
            rows.append((f"Restore PP - {HEAL['PP'][0]} CP", "PP"))
        if r["recovery"] >= 3:
            rows.append((f"Restore HP and PP - {HEAL['ALL'][0]} CP", "ALL"))
        rows.append(("Rent an item", "rent"))
        if not frontier.brain_next(game, FAC):
            rows.append((f"See the foe's Pokemon - {SEE} CP", "see"))
            if r["info"] >= 2:
                rows.append((f"See the foe's moves - {MOVES} CP", "moves"))
            if foe(game)["delta"] == 0:
                rows += [(f"Foes 5 levels stronger - {UP * 3} CP", "up"), (f"Foes 5 levels weaker - {DOWN * 3} CP", "down")]
        rows.append(("Rank up", "rank"))
        go(PickListState(game, game.current_state, f"BATTLE CASTLE - {cp(game)} CP", rows, chose))

    def pick_mon(then_mon):
        rows = [(f"{p.display_name.title()}  {p.current_hp}/{p.get_max_hp()} HP", i) for i, p in entered(game)]
        go(PickListState(game, game.current_state, "WHICH POKEMON?", rows, lambda i: menu() if i is None else then_mon(i)))

    def chose(v):
        if v is None:   # (CANCEL: away from the counter; your CP and Ranks wait for you)
            return
        if v == "go":
            return then()
        if v in HEAL:
            return pick_mon(lambda i: menu(["Restored!"] if heal(game, i, v) else ["Not enough CP."]))
        if v == "rent":
            rows = [(f"{n.replace('_', ' ').title()} - {c} CP", n) for n, c, need in ITEMS if need <= ranks(game)["item"]]

            def item(n):
                if n is None:
                    return menu()
                pick_mon(lambda i: menu([f"Rented!"] if rent(game, i, n) else ["Not enough CP."]))
            return go(PickListState(game, game.current_state, "RENT WHICH ITEM?", rows, item))
        if v == "see":
            if not foe(game)["seen"] and not spend(game, SEE):
                return menu(["Not enough CP."])
            foe(game)["seen"] = True
            return menu(foe_words(game))
        if v == "moves":
            if not foe(game).get("moves") and not spend(game, MOVES):
                return menu(["Not enough CP."])
            foe(game)["moves"] = True
            return menu(foe_words(game))
        if v in ("up", "down"):
            price = (UP if v == "up" else DOWN) * 3
            if not spend(game, price):
                return menu(["Not enough CP."])
            foe(game)["delta"] = 5 if v == "up" else -5
            return menu([f"The next Trainer's Pokemon will be Lv {foe_level(game)}."])
        if v == "rank":
            r = ranks(game)
            rows = [(f"{k.title()} to Rank {r[k] + 1} - {RANK_COST[k][r[k] - 1]} CP", k) for k in RANK_COST if r[k] <= len(RANK_COST[k])]
            return go(PickListState(game, game.current_state, "RANK UP WHICH?", rows,
                                    lambda k: menu() if k is None else menu(["Ranked up!"] if rank_up(game, k) else ["Not enough CP."])))

    if len(entered(game)) == 3 and (frontier.wins(game, FAC) > 0 or flags.get("frontier_scastle_cp") is not None):
        return _say_then(state, [f"Welcome back. You have {cp(game)} CP."], menu) or True
    team = [(i, p) for i, p in enumerate(game.story_manager.player_team) if p]
    if len(team) < 3:
        _say_then(state, ["The Battle Castle takes three Pokemon. Come back with three!"], lambda: None)
        return True
    picked = []

    def ask():
        rows = [(f"{p.display_name.title()}  Lv {p.level}", p.id) for i, p in team if i not in [j for j, _ in picked]]
        go(PickListState(game, game.current_state, f"ENTER POKEMON {len(picked) + 1} OF 3", rows, took))

    def took(pid):
        if pid is None:
            return
        idx = next(i for i, p in team if p.id == pid and i not in [j for j, _ in picked])
        picked.append((idx, pid))
        if len(picked) < 3:
            return ask()
        reset(game)
        flags["frontier_scastle_mons"] = [pid for _, pid in picked]
        flags["frontier_scastle_cp"] = START_CP
        _say_then(game.current_state, ["Darach: Welcome to the Battle Castle! Here are 10 Castle Points to start.",
                                        "Your Pokemon won't be healed between battles here - spend CP wisely!"], menu)
    _say_then(state, ["Welcome to the Battle Castle! Enter three Pokemon. They battle at Lv 50, and their held items stay "
                      "with us - you rent items here with Castle Points."], ask)
    return True
