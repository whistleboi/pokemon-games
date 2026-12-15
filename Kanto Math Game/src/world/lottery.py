"""The Lucky Channel's Pokemon Lottery Corner, as HeartGold / SoulSilver (Jordan 12-13: "build it like canon").

Felicity, at the Goldenrod Radio Tower's 1F desk, draws one five-digit Loto Ticket number a day (the same one the radio's
LUCKY CHANNEL reads out). Once a day you may check it: the number is matched against the ID No. of every Pokemon you own,
team and PC, from the last digit up; the best match wins (SoulSilver's own prizes, from its script):
  1 digit Ultra Ball / 2 PP Up / 3 Exp. Share / 4 Max Revive / all 5 Master Ball.
(The Exp. Share is one key item here: already owning it, you get a Rare Candy instead.)

A Pokemon's ID No. is its Original Trainer's. Ours are yours (the Trainer Card's); a traded Pokemon keeps a number of its
own ("ot_id" when a trade set one, else one fixed from the Pokemon itself) - so, as the radio says, trading brings more
numbers to match. Saved: story_flags["loto_day"] (the day you last checked)."""
import datetime
import random
import zlib

PRIZES = {1: "ULTRA_BALL", 2: "PP_UP", 3: "EXP_SHARE", 4: "MAX_REVIVE", 5: "MASTER_BALL"}
PLACE = {1: "fourth", 2: "third", 3: "second", 4: "first"}


def today_number(day=None):
    day = day or datetime.date.today().toordinal()
    return random.Random(day * 7919 + 1031).randint(0, 99999)


def id_no(story, p):
    """The Pokemon's ID No. (0-99999)."""
    ot = getattr(p, "ot_id", None)
    if ot is not None:
        return int(ot) % 100000
    if not getattr(p, "traded", False):
        return int(getattr(story, "trainer_id", 0) or 0) % 100000
    key = f"{getattr(p, 'id', 0)}|{getattr(p, 'nickname', '') or ''}|{getattr(p, 'caught_date', '') or ''}|{getattr(p, 'caught_area', '') or ''}"
    return zlib.crc32(key.encode("utf-8")) % 100000


def digits_matched(a, b):
    a, b, n = f"{a:05d}", f"{b:05d}", 0
    while n < 5 and a[4 - n] == b[4 - n]:
        n += 1
    return n


def best_match(story, number):
    """(digits, pokemon, in_pc) of your best match - team first on a tie - or (0, None, False)."""
    best = (0, None, False)
    for in_pc, mons in ((False, story.player_team), (True, story.pc_pokemon)):
        for p in mons:
            if p is None or getattr(p, "is_egg", False):
                continue
            d = digits_matched(id_no(story, p), number)
            if d > best[0]:
                best = (d, p, in_pc)
    return best


def checked_today(story, key="loto_day"):
    return story.story_flags.get(key) == datetime.date.today().toordinal()


def draw(story, who="Felicity", key="loto_day"):
    """Felicity checks today's number for you: lines (the prize is put in your bag). who / key: another desk with its own
    daily check - Jubilife TV's Loto-ID clerk, Platinum's same five prizes (Sinnoh G6, 12-14)."""
    from src.world import hms
    if checked_today(story, key):
        return [f"{who}: You've already drawn a Loto Ticket today. Please come back tomorrow!"]
    story.story_flags[key] = datetime.date.today().toordinal()
    number = today_number()
    out = [f"{who}: Let me look up today's lucky number...",
           f"{who}: Your Loto Ticket number is {number:05d}! Now, does it match the ID No. of any of your Pokemon?"]
    d, p, in_pc = best_match(story, number)
    if not d:
        return out + [f"{who}: I'm sorry, no match today. Please try again tomorrow!"]
    name = getattr(p, "display_name", None) or getattr(p, "name", "your Pokemon")
    whose = "PC-boxed" if in_pc else "team's"
    out.append(f"{who}: Congratulations! The ID No. of your {whose} {name} matches!")
    out.append(f"{who}: All five digits matched! The jackpot! I can hardly believe it!" if d == 5 else
               f"{who}: The last {'digit' if d == 1 else f'{d} digits'} matched, so you win the {PLACE[d]} prize!")
    prize = PRIZES[d]
    if prize == "EXP_SHARE" and story.inventory.get("EXP_SHARE", 0) > 0:
        prize = "RARE_CANDY"
    story.add_item(prize, 1)
    return out + [f"You received {hms.item_name(prize)}!", f"{who}: Please visit again! Good-bye from the Lottery Corner!"]


def radio_lines():
    return ["Lucky Channel: It's time for the Pokemon Lottery Corner!",
            f"Lucky Channel: Today's lucky number is... {today_number():05d}!",
            "Lucky Channel: Match it with your Pokemon's ID No. and visit Felicity at the Radio Tower 1F. Trade for more numbers!"]


def event(state, ev, lines, show):
    """{"world": "lottery"}: Felicity's desk - would you like to check today's lucky number?"""
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, story = state.game, state.game.story_manager
    who, key = ev.get("who", "Felicity"), ev.get("day_key", "loto_day")
    if checked_today(story, key):
        show(draw(story, who, key))
        return

    def picked(v):
        if v:
            show(draw(story, who, key))
            game.data.save()
        else:
            show(["Felicity: I see. Please do visit us again!"])
    _say_then(state, list(lines) or ["Felicity: This is the Pokemon Lottery Corner! Shall I check today's lucky number?"],
              lambda: game.change_state(PickListState(game, state, "CHECK TODAY'S LUCKY NUMBER?",
                                                      [("YES", True), ("NO", False)], picked)))
