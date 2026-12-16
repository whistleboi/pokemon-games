"""Scarlet's Tera Raid rules (Paldea; F9, 12-12), on Galar's raid battle (route_encounters.action_max_raid, battle.py).

A boss (pokemon.raid_kind "tera") takes its row of Scarlet's raid table (assets/data/paldea_systems.json, from the file):
its own moves, its HP, when its shield goes up and what gets through it, what it does part way (an extra move, your boosts
or its drops wiped away), and its rewards. The rules:
- TIME: a raid lasts TIME turns. Each of your knockouts costs KO_TIME of them and you're straight back in. None left: you are
  blown out of the crystal, nothing won, and the crystal is still there to try again.
- SHIELD: at the row's share of HP or of time left. Attacks mostly break the shield; a Terastallized Pokemon gets more through,
  one Terastallized to its move's type the most; status moves do nothing to the boss while it stands.
- CHEERS: three a raid, picked from CHEER and answered like a move: attack, defence (three turns; one on a wrong answer), or heal.
- REWARDS: the row's fixed and drawn items, Tera Shards of the boss's type, its materials, League Points.
- Each crystal has one raid a day, drawn from the date; beaten, it's dark till tomorrow. Kitakami's and the Terarium's have
  their own tables.
Ours, for shorter battles: the HP is a third of Scarlet's multiplier (its x5 to x25 -> x2 to x8), the time is in turns."""
import datetime
import random

import pygame

TIME, KO_TIME = 24, 3
CHEERS, CHEER_TURNS = 3, 3
SHIELD = 0.30             # the shield's own strength, of the boss's HP
BOOST = 1.5
HEALS = ((20, 30), (30, 25), (40, 20), (50, 15), (75, 7), (100, 3))   # (% of HP, chance: Scarlet's "Heal up!")
VISIT_LP = {1: 500, 2: 700, 3: 1000, 4: 1200, 5: 1500, 6: 1800, 7: 2000}   # (Scarlet's, the first time you touch a crystal)
WINS, SIX, SIX_AT = "pd_raid_wins", "pd_six_star", 10   # (ten 4- or 5-star raids won after the Academy Ace Tournament: black crystals)
HERB_DRAWS, HERB_CHANCE = {5: 1, 6: 2, 7: 2}, 0.15                   # (G9: Herba Mystica from 5-7 stars - ours)
DRAWS = {1: 4, 2: 5, 3: 6, 4: 7, 5: 8, 6: 9}                          # (how many items are drawn: ours)
CATCH_LEVEL = 75          # (a 6-star boss is caught at 75, as in Scarlet)
FLAG = "pd_raids"         # {"day": iso, "done": [crystal], "seen": [crystal]}
CHEER = (("GO ALL OUT!", "atk", (214, 84, 60)), ("HANG TOUGH!", "def", (70, 120, 200)), ("HEAL UP!", "heal", (70, 170, 100)))


# ------------------------------------------------------------------------------------------- the crystals
def _kept(story):
    kept, day = story.story_flags.get(FLAG), datetime.date.today().isoformat()
    if not isinstance(kept, dict) or kept.get("day") != day:
        kept = story.story_flags[FLAG] = {"day": day, "done": [], "seen": []}
    return kept


def condition(story, arg):
    """"world:paldea_raids:<crystal>": it still has its raid today."""
    kept = story.story_flags.get(FLAG)
    return not (isinstance(kept, dict) and kept.get("day") == datetime.date.today().isoformat() and arg in kept.get("done", ()))


def crystals(game):
    """{land: [its crystals]} off the walked maps ("", "su1", "su2"), the ones with a raid of their own left out."""
    if "_pd_crystals" not in game.__dict__:
        from src.states.overworld.walk_town import custom
        out = {}
        for area, m in custom(game).items():
            if isinstance(m, dict):
                for p in m.get("people") or ():
                    for o in p if isinstance(p, list) else [p]:
                        if isinstance(o, dict) and o.get("crystal") and not o.get("seven") and not o.get("raid"):
                            out.setdefault(part_of(area), []).append(o["crystal"])
        game.__dict__["_pd_crystals"] = {k: sorted(v) for k, v in out.items()}
    return game.__dict__["_pd_crystals"]


def black(game, crystal):
    """Is this today's black crystal (6 stars)? One a day in each land, once Jacq has spotted them."""
    if not crystal or not game.story_manager.story_flags.get(SIX):
        return False
    return any(crystal in v and crystal == random.Random(f"black@{datetime.date.today().isoformat()}@{k}").choice(v)
               for k, v in crystals(game).items())


def count_win(story, star):
    """A raid won: after the Ace Tournament the 4- and 5-star ones count, and the tenth brings the black crystals. What's said."""
    if star not in (4, 5) or story.story_flags.get(SIX) or not story.story_flags.get("pd_ace_won"):
        return []
    story.story_flags[WINS] = int(story.story_flags.get(WINS) or 0) + 1
    if story.story_flags[WINS] < SIX_AT:
        return []
    story.story_flags[SIX] = True
    return ["Your Rotom Phone is ringing... It's Mr. Jacq!", "Jacq: Black Tera Raid crystals have turned up! One a day, far stronger than the rest.",
            "Jacq: The energy inside is overwhelming. Please, keep well away from them!"]


def part_of(area):
    """Which tables an area's crystals draw from: "" Paldea, "su1" Kitakami, "su2" the Terarium."""
    from src.world.paldea_outbreaks import KITAKAMI, TERARIUM
    return "su1" if area in KITAKAMI else "su2" if area in TERARIUM else ""


def rows(star, part=""):
    from src.world.paldea_lp import data
    return [r for r in (data().get("raids") or {}).get(str(star), ()) if r["part"] == part]


def den(game, area, den_):
    """The tables {star: {id: weight}} an area's crystals draw from: Paldea's as given, else its own land's. Both versions'
    rows (Jordan 12-15: the other version's own come in raids too - in Scarlet you join its players' raids)."""
    part = part_of(area)
    if not part:
        both = (game.loader.area_data.get("MAX_RAID") or {}).get("version_dens") or {}
        return {s: {k: w for t in (den_.get(s) or {}, *((v.get(s) or {}) for v in both.values())) for k, w in t.items()} for s in den_}
    out = {}
    for s in range(1, 7):
        for r in rows(s, part):
            out.setdefault(str(s), {})[str(r["id"])] = r["w"]
    return out


def rng_for(item):
    """Each crystal's own dice, the same all day."""
    return random.Random(f"tera@{datetime.date.today().isoformat()}@{item.get('crystal')}") if item and item.get("crystal") else random


def dress(pokemon, star, area, rng=random, game=None):
    """The boss takes its row of the table: its moves, and the rules the battle reads (pokemon.tera_row)."""
    def base(i):
        return {7007: 745, 7044: 745}.get(int(i), int(i))
    seven = getattr(pokemon, "_seven", None)
    if seven:   # (the 7-star crystal's boss: its own row - src/world/paldea_seven.py, G10 12-15)
        from src.world import paldea_seven
        pokemon.tera_row = paldea_seven.tera_row(seven)
        pokemon.moves = list(seven["moves"])
        pokemon.__dict__.pop("pp", None)
        return
    got = [r for p in (part_of(area), "", "su1", "su2") for r in rows(star, p) if base(r["id"]) == base(pokemon.id)]
    if not got:   # (not in the table: Area Zero's event crystals - the other version's Paradox Pokemon: a 5-star's numbers, its own moves)
        from src.pokemon import moves
        got = [dict(next(r for r in rows(star) if r["shield_hp"] or star < 4), id=pokemon.id, acts=[],
                    moves=list(moves.default_moves(game, pokemon)))] if game is not None else []
    if not got:
        return
    pokemon.tera_row = row = dict(rng.choice([r for r in got if r["part"] == got[0]["part"]]), star=star)
    pokemon.moves = list(row["moves"])
    pokemon.__dict__.pop("pp", None)


def visit(story, item):
    """Touching a crystal for the first time today: its League Points (0 after). Any crystal charges the Tera Orb (G3 12-14)."""
    if not item or not item.get("crystal"):
        return 0
    story.story_flags.pop("pd_tera_orb_empty", None)
    kept = _kept(story)
    if item["crystal"] in kept["seen"]:
        return 0
    kept["seen"].append(item["crystal"])
    return 1


# ------------------------------------------------------------------------------------------- the battle
def state(battle):
    """This battle's raid rules, or None (not a Tera Raid, or a boss with no row)."""
    foe = getattr(battle, "opponent_pokemon", None)
    row = getattr(foe, "tera_row", None) if foe is not None else None
    if not row:
        return None
    st = battle.__dict__.get("_tera_raid")
    if st is None:
        total = TIME + (6 if row.get("seven") else 0)   # (a 7-star raid's few more turns: ours, G10)
        st = battle._tera_raid = {"time": total, "total": total, "cheers": CHEERS, "atk": 0, "def": 0, "shield": None, "top": 1, "acts": list(row["acts"]),
                                  "row": row, "over": False}
    return st


def hp_mult(foe):
    row = getattr(foe, "tera_row", None)
    return max(2, round(row["hp"] / 300)) if row else 2


def _share(battle):
    return 100.0 * battle.opponent_hp / max(1, battle.opp_max_hp)


def _through(st, mon, move):
    """What share of a hit gets past the shield, and how hard it breaks it."""
    row = st["row"]
    if not getattr(mon, "_tera_types", None):
        return row["through"], 1.0
    if str(move.get("type") or "").upper() == str(getattr(mon, "tera_type", "") or "").upper():
        return row["through_tera"], 2.0
    return row["through_other"], 1.5


def hit(battle, mon, move, damage, lines):
    """A hit on the boss: the cheer's boost, then the shield. Returns the damage to its HP."""
    st = state(battle)
    if st is None or damage <= 0:
        return damage
    if st["atk"] > 0:
        damage = int(damage * BOOST)
    if st["shield"] is None or st["shield"] <= 0:
        return damage
    pct, hard = _through(st, mon, move)
    st["shield"] = max(0, st["shield"] - int(damage * hard))
    if st["shield"] <= 0:
        lines.append("The shield shattered!")
    return max(1, damage * int(pct or 20) // 100)


def blocks(battle, move):
    """Does the boss's shield stop this status move?"""
    st = state(battle)
    return bool(st and st["shield"] and str(move.get("category") or "").upper() == "STATUS"
                and str(move.get("target") or "") in ("selected-pokemon", "all-opponents", "random-opponent", "all-other-pokemon"))


def guard(battle, damage):
    """A hit on you, with the defence cheer up."""
    st = state(battle)
    return max(1, int(damage / BOOST)) if st and st["def"] > 0 and damage > 0 else damage


def ko_back(battle, mon, messages):
    """Your Pokemon was knocked out: time is lost, and it is back at once. False: not a Tera Raid."""
    st = state(battle)
    if st is None:
        return False
    st["time"] = max(0, st["time"] - KO_TIME)
    battle.player_hp = mon.current_hp = mon.get_max_hp()
    mon.cure_status()
    messages += [f"{mon.display_name.upper()} fainted! Time was lost!", f"{mon.display_name.upper()} is back in the raid!"]
    return True


def turn_end(battle):
    """The raid's own end of turn: time, cheers, the shield, and what the boss does part way."""
    st = state(battle)
    if st is None or st["over"] or battle.opponent_hp <= 0:
        return
    st["time"] -= 1
    for k in ("atk", "def"):
        st[k] = max(0, st[k] - 1)
    foe, lines = battle.opponent_pokemon, []
    name = foe.display_name.upper()
    if st["time"] <= 0:
        st["over"] = True
        battle.turn_actions.clear()
        battle.show_message(["Time's up!", f"{name} blew everyone out of the crystal..."], callback=battle.on_flee_complete)
        return
    hp, left = _share(battle), 100.0 * st["time"] / st.get("total", TIME)
    row = st["row"]
    if st["shield"] is None and row["shield_hp"] and (hp <= row["shield_hp"] or left <= (row["shield_time"] or 0)):
        st["shield"] = st["top"] = max(1, int(battle.opp_max_hp * SHIELD))
        lines.append(f"{name} raised a shield of Tera energy!")
    due = [a for a in st["acts"] if (left if a[0] == 1 else hp) <= a[2]]
    if due:
        act = due[0]
        st["acts"].remove(act)
        if act[1] == 1:
            mine = battle.stages(battle.player_pokemon)
            for k, v in mine.items():
                mine[k] = min(0, v)
            lines.append(f"{name} wiped away everyone's boosts!")
        elif act[1] == 2:
            its = battle.stages(foe)
            for k, v in its.items():
                its[k] = max(0, v)
            foe.cure_status()
            lines.append(f"{name} shook off everything holding it back!")
        elif act[1] == 4:   # (7-star bosses: your Tera Orb's charge stolen - G10 12-15)
            from src.pokemon import zpower
            battle.game.story_manager.story_flags[zpower.ORB_EMPTY] = True
            lines.append(f"{name} stole the Tera Orb's charge!")
        elif act[1] == 3:
            battle._foe_next_move = act[3]
            battle.turn_actions.insert(0, battle.opponent_attack)
            lines.append(f"{name} is moving again!")
    if lines:
        battle.dialogue_box.reset(lines)
        battle.dialogue_box.set_visibility(True)
        battle.feedback_timer = 30


# ------------------------------------------------------------------------------------------- cheers
def menu_buttons(battle):
    st = state(battle)
    return [("CHEER x%d" % st["cheers"], lambda: open_cheers(battle), (226, 120, 160))] if st and st["cheers"] > 0 else []


def open_cheers(battle):
    """CHEER pressed: pick one of three."""
    from src.states.battle import Backdrop
    from src.ui.panels import CommandButton
    from src.utils import Utils
    if battle.phase != "MENU":
        return
    battle.phase = "MOVE_SELECT"
    battle.action_menu.set_visibility(False)
    battle.dialogue_box.set_visibility(False)
    battle._clear_move_buttons()
    box, font = Utils.get_full_dialogue_rect(battle.game), battle.game.assets.fonts["button"]
    w, h = (box.width - 48) // 2, (box.height - 40) // 2
    battle._move_backdrop = Backdrop(box)   # (the box behind them, as behind the moves)
    battle.game.ui_manager.add_element(battle._move_backdrop)
    picks = [(text, (lambda k=kind: _pick(battle, k)), color) for text, kind, color in CHEER] + \
        [("BACK", battle.close_move_menu, (120, 124, 144))]
    for i, (text, cb, color) in enumerate(picks):
        btn = CommandButton((box.x + 16 + (i % 2) * (w + 16), box.y + 14 + (i // 2) * (h + 12), w, h), text, font, cb,
                            bg_color=color, autosize=False)
        battle.move_buttons.append(btn)
        battle.game.ui_manager.add_element(btn)


def _pick(battle, kind):
    battle._clear_move_buttons()
    battle.phase = "MENU"
    battle._tera_cheer = kind
    battle.chosen_move = None
    battle.start_math_phase()


def take_turn(battle, correct):
    """A cheer's turn (called by resolve_turn): the cheer, the boss, your teammates. True: handled."""
    kind = battle.__dict__.pop("_tera_cheer", None)
    if kind is None:
        return False
    battle.turn_actions[:] = [lambda: cheer(battle, kind, correct), battle.opponent_attack]
    if getattr(battle, "raid_allies", None):
        battle.turn_actions.append(battle.raid_allies_attack)
    battle.turn_actions.append(lambda: turn_end(battle))
    return True


def cheer(battle, kind, correct, rng=random):
    st = state(battle)
    st["cheers"] -= 1
    mon = battle.player_pokemon
    if kind == "heal":
        pct = rng.choices([p for p, _w in HEALS], weights=[w for _p, w in HEALS])[0] if correct else HEALS[0][0]
        top = mon.get_max_hp()
        battle.player_hp = mon.current_hp = min(top, battle.player_hp + max(1, top * pct // 100))
        mon.cure_status()
        lines = ["You cheered: Heal up!", f"{mon.display_name.upper()}'s HP was restored!"]
    else:
        st[kind] = (CHEER_TURNS if correct else 1) + (1 if correct else 0)   # (this turn's end takes one)
        lines = [f"You cheered: {'Go all out' if kind == 'atk' else 'Hang tough'}!",
                 f"Everyone's {'attacks' if kind == 'atk' else 'defenses'} got stronger!"]
    battle.setup_action_menu()   # (the button's count, or gone when they're spent)
    battle.action_menu.set_visibility(False)
    battle.dialogue_box.reset(lines)
    battle.dialogue_box.set_visibility(True)
    battle.feedback_timer = 30


def draw(battle, screen):
    """The time left, the shield and the cheers that are on, under the teammates."""
    st = state(battle)
    if st is None:
        return
    from src.ui import theme
    font = battle.game.assets.fonts["caption"]
    y = 150 + len(getattr(battle, "raid_allies", None) or []) * 62
    bars = [("TIME", max(0, st["time"]) / TIME, (110, 200, 240))]
    if st["shield"]:
        bars.append(("SHIELD", st["shield"] / st["top"], (200, 150, 250)))
    for text, share, color in bars:
        r = pygame.Rect(16, y, 300, 30)
        pygame.draw.rect(screen, (30, 36, 58), r, border_radius=10)
        theme.shadow_text(screen, text, font, r.x + 12, r.y + 5, color=(255, 255, 255), shadow=(10, 10, 20))
        bar = pygame.Rect(r.x + 100, r.y + 10, 186, 10)
        pygame.draw.rect(screen, (60, 60, 70), bar, border_radius=5)
        pygame.draw.rect(screen, color, (bar.x, bar.y, max(2, int(bar.w * share)), bar.h), border_radius=5)
        y += 36
    on = [t for k, t in (("atk", "ATTACK UP"), ("def", "DEFENSE UP")) if st[k] > 0]
    if on:
        theme.shadow_text(screen, "  ".join(on), font, 28, y, color=(255, 220, 120), shadow=(10, 10, 20))


# ------------------------------------------------------------------------------------------- after it
GLIMMER = {3: 2, 4: 5, 5: 10, 6: 12}   # (the Glimmering Charm's extra Tera Shards by stars - Bulbapedia; G2 12-14)


def rewards(game, boss, rng=random):
    """What a beaten boss leaves: [(kind, name, how many)] - "item", "material" or "lp"."""
    from src.world import paldea_lp
    row, data = boss.tera_row, paldea_lp.data()
    star, kind_of = row["star"], str(getattr(boss, "tera_type", None) or "NORMAL").upper()
    got, lot = [(k, n) for k, n, who in (data.get("fixed") or {}).get(row["fixed"], ()) if who in (0, 1)], \
        (data.get("lottery") or {}).get(row["lottery"], ())
    if row.get("seven"):   # (the 7-star boss's own fixed rewards: src/world/paldea_seven.py)
        from src.world import paldea_seven
        got = paldea_seven.drops(game.story_manager, paldea_seven.by_key(row["seven"]), kind_of)
    from src.world import meals as _meals   # (a sandwich's Raid Power for the boss's type: 1-3 more items - G9 12-15)
    _more = _meals.level_of(game, "raid", boss)
    if lot:
        got += [(k, n) for k, n, _w in rng.choices(lot, weights=[w for _k, _n, w in lot], k=DRAWS.get(star, 4) + _more)]
    if star >= 5 or row.get("seven"):   # (Herba Mystica: 5-, 6- and 7-star raids, Bulbapedia; the rate is ours - G9)
        from src.world.paldea_sandwich import HERBS
        for _ in range(HERB_DRAWS.get(7 if row.get("seven") else star, 1)):
            if rng.random() < HERB_CHANCE:
                got.append((rng.choice(HERBS), 1))
    out = {}
    for k, n in got:
        if k == "material":
            name = paldea_lp.drop_of(game, boss)
            if name:
                out[("material", name)] = out.get(("material", name), 0) + n
            continue
        k = f"{kind_of}_TERA_SHARD" if k == "shard" else k
        from src.pokemon import tms
        if tms.is_tm(k):
            n = 1
            if ("item", k) in out or k in tms.owned(game.story_manager):
                continue
        out[("item", k)] = out.get(("item", k), 0) + n
    if game.story_manager.inventory.get("GLIMMERING_CHARM", 0) > 0 and star in GLIMMER:
        k = f"{kind_of}_TERA_SHARD"
        out[("item", k)] = out.get(("item", k), 0) + GLIMMER[star]
    return [(a, b, n) for (a, b), n in out.items()]


def pay(battle, then):
    """The raid is over and you're leaving: won, its rewards are given and shown first (then `then`). True if they were."""
    st = battle.__dict__.get("_tera_raid")
    if not st or st.get("paid") or st["over"] or not (battle.opponent_hp <= 0 or getattr(battle, "catch_phase", None) == "CAUGHT"):
        return False
    st["paid"] = True
    from src.world import feats as _feats
    _feats.note(battle.game.story_manager, "tera_raids")   # (Tera Raids won: the bonus Blueberry Quest's count, G5 12-14)
    from src.coop import raid as _craid
    if _craid.humans(battle):   # (won with friends: a group quest - Snacksworth's group-only treats, G11 12-15)
        _feats.note(battle.game.story_manager, "group_quests")
    from src.pokemon import forms
    from src.world import paldea_lp
    game, story = battle.game, battle.game.story_manager
    crystal = getattr(battle.opponent_pokemon, "tera_crystal", None)
    if crystal and crystal not in _kept(story)["done"]:
        _kept(story)["done"].append(crystal)
    said = []
    for kind, name, n in rewards(game, battle.opponent_pokemon):
        if kind == "material":
            paldea_lp.add_material(story, name, n)
            said.append(f"{name} x{n}")
        elif name == "POKE_BALLS":
            story.balls_left = getattr(story, "balls_left", 0) + n
            said.append(f"Poke Ball x{n}")
        elif story.add_item(name, n):
            said.append(f"{forms.item_label(name)} x{n}")
    lines = ["The raid was a success! You got:"] + [", ".join(said[i:i + 3]) for i in range(0, len(said), 3)]
    lines += count_win(story, st["row"].get("star"))
    battle.phase = "MESSAGE"
    battle.show_message(lines, callback=then)
    return True
