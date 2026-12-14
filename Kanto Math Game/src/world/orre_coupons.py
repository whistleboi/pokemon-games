"""Poke Coupons (Orre canon gaps G5b, Jordan's cards 12-13): Colosseum and XD's prize currency, kept apart from money.

Earned (Bulbapedia's "Poke Coupon" and "Mt. Battle" pages):
  - each Mt. Battle Area cleared, paid by the staff in its break room (REST POINT n; Area 10 by the top's staff), once a
    climb (START OVER clears the rest flags): Colosseum's Story Mode rates in Part 1, XD's rates and item in Part 2
  - Battle Bingo (src/world/battle_bingo.py): the card's lines, and the full card's bonus
  - all 50 Battle CDs cleared: XD's 15,000 (src/world/battle_cd.py)
Spent at the Mt. Battle lobby's prize corner, the only exchange in both games: Colosseum's list in Part 1, XD's in Part 2,
price for price (TMs by their move). Not built: XD's lobby Move Reminder and Mew tutor; Battle Mode's coupons.
Ranks by coupons ever earned, as the P*DA's Poke Ball icon: Bronze 2,500, Silver 5,000, Gold 30,000. The Japanese bonus
disc's gifts for them are handed over at the prize corner: a PP Max, the disc's Pikachu (Lv 10, Light Ball, its four
moves), a Master Ball."""
FLAG, TOTAL = "orre_coupons", "orre_coupons_total"
MAX = 9999999

# Area -> (Colosseum's coupons, XD's coupons, XD's item)
AREAS = {1: (100, 200, "MACHO_BRACE"), 2: (200, 300, "tm:WATER-PULSE"), 3: (400, 600, "tm:SHOCK-WAVE"),
         4: (600, 700, "tm:FACADE"), 5: (800, 1000, "tm:ROCK-TOMB"), 6: (800, 1200, "tm:OVERHEAT"),
         7: (900, 1500, "tm:CALM-MIND"), 8: (900, 1600, "tm:BULK-UP"), 9: (1000, 1700, "tm:AERIAL-ACE"),
         10: (1200, 2000, None)}
ALL_CDS = 15000

_HELD = [("BRIGHT_POWDER", 10000, 8000), ("CHOICE_BAND", 10000, 8000), ("FOCUS_BAND", 10000, 8000),
         ("KINGS_ROCK", 10000, 8000), ("LEFTOVERS", 10000, None), ("MENTAL_HERB", 8000, 6000), ("QUICK_CLAW", 10000, 8000),
         ("SCOPE_LENS", 10000, 8000), ("SHELL_BELL", None, 8000), ("WHITE_HERB", 8000, 6000),
         ("APICOT_BERRY", 15000, 15000), ("GANLON_BERRY", 15000, 15000), ("PETAYA_BERRY", 15000, 15000),
         ("SALAC_BERRY", 15000, 15000), ("TM:ICE-BEAM", 4000, 4000), ("TM:THUNDERBOLT", 4000, 4000),
         ("TM:PSYCHIC", 3500, 3500), ("TM:SHADOW-BALL", None, 4500), ("TM:DOUBLE-TEAM", 1500, None),
         ("TM:FLAMETHROWER", 4000, 4000)]
PRIZES = {"col": [(k, c) for k, c, _x in _HELD if c], "xd": [(k, x) for k, _c, x in _HELD if x]}

RANKS = [(2500, "BRONZE", "orre_coupon_bronze"), (5000, "SILVER", "orre_coupon_silver"), (30000, "GOLD", "orre_coupon_gold")]
PIKACHU = {"species": 25, "level": 10, "item": "LIGHT_BALL", "moves": ["THUNDER-SHOCK", "GROWL", "TAIL-WHIP", "THUNDER-WAVE"]}


def coupons(story):
    return int(story.story_flags.get(FLAG) or 0)


def total(story):
    return int(story.story_flags.get(TOTAL) or 0)


def add(story, n):
    n = int(n)
    story.story_flags[FLAG] = max(0, min(MAX, coupons(story) + n))
    if n > 0:
        story.story_flags[TOTAL] = min(MAX, total(story) + n)


def rank(story):
    got = [name for need, name, _f in RANKS if total(story) >= need]
    return got[-1] if got else None


def game_part(story):
    return "xd" if story.story_flags.get("orre_part2") else "col"


def stock(game):
    """[(item key, coupons)] of the prize corner now, TMs as our TM keys."""
    from src.pokemon import tms
    out = []
    for what, cost in PRIZES[game_part(game.story_manager)]:
        if what.startswith("TM:"):
            what = tms.key_for_move(game, what[3:])
            if not what:
                continue
        out.append((what, cost))
    return out


def buy(game, item, cost):
    from src.pokemon import tms
    story = game.story_manager
    name = tms.label(game, item) if tms.is_tm(item) else str(item).replace("_", " ").title()
    if tms.is_tm(item) and story.inventory.get(item, 0) > 0:
        return f"You already have {name}."
    if coupons(story) < cost:
        return f"You need {cost:,} coupons for {name}. You have {coupons(story):,}."
    if not story.add_item(item, 1):
        return f"Your Bag can't hold any more {name}."
    add(story, -cost)
    return f"You got {name} for {cost:,} coupons! You have {coupons(story):,} left."


def _give(game, what):
    from src.world import battle_cd
    return battle_cd._give_prize(game, what)


def area_pay(game, n):
    """Area n's pay. [lines]"""
    story = game.story_manager
    col, xd, item = AREAS[n]
    pay = xd if game_part(story) == "xd" else col
    add(story, pay)
    out = [f"Mt. Battle staff: Here are your Poke Coupons for clearing Area {n}.",
           f"{getattr(game, 'player_name', 'You')} received {pay:,} Poke Coupons!"]
    if item and game_part(story) == "xd":
        out += _give(game, item)
    return out


def rank_gifts(game):
    """The rank gifts not yet handed over. [lines]"""
    story = game.story_manager
    out = []
    for need, name, flag in RANKS:
        if total(story) < need or story.story_flags.get(flag):
            continue
        if name == "SILVER":
            from src.world import story_events
            had = {id(p) for p in list(story.player_team) + list(story.pc_pokemon) if p}
            got = story_events.gift_pokemon(game, PIKACHU["species"], PIKACHU["level"], PIKACHU["item"], no_shiny=True)
            for mon in [p for p in list(story.player_team) + list(story.pc_pokemon) if p and id(p) not in had]:
                mon.moves = list(PIKACHU["moves"])
            out += [f"Prize corner: {total(story):,} coupons earned - Silver rank! This Pikachu is our gift to you.", got]
        else:
            item = "PP_MAX" if name == "BRONZE" else "MASTER_BALL"
            story.add_item(item, 1)
            from src.pokemon import forms
            out += [f"Prize corner: {total(story):,} coupons earned - {name.title()} rank! Please accept this.",
                    f"{getattr(game, 'player_name', 'You')} received the {forms.item_label(item).upper()}!"]
        story.story_flags[flag] = True
    return out


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    from src.states.overworld.common import _say_then
    if ev.get("area"):   # (a break room: rest, and the Area's pay once a climb)
        from src.states.overworld.area_transition import heal_team
        heal_team(game)
        n = int(ev["area"])
        out = list(lines)
        if not story.story_flags.get(f"mt_battle_rest_{n}"):
            out += area_pay(game, n)
        _say_then(state, out, lambda: None)
        return
    out = rank_gifts(game) + [f"Prize corner: Welcome! You have {coupons(story):,} Poke Coupons."
                              + (f" Your rank: {rank(story).title()}." if rank(story) else "")]

    def shop():
        from src.states.game_corner import CouponShopState
        game.change_state(CouponShopState(game, state))
    _say_then(state, out, shop)
