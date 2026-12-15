"""Hoenn's Contest Spectaculars, as Omega Ruby / Alpha Sapphire's (Hoenn canon gap G9, 12-14). The rules only (no drawing),
so the checks can play whole contests; the screen is src/states/spectacular.py.

  - Introduction Round: the audience scores the contest's condition, half of each of the two beside it on the
    condition wheel (Cool - Beautiful - Cute - Clever - Tough - Cool), +20 for a Scarf of the contest's colour (ORAS:
    no sheen). Its hearts (0-8) come from the rank's table (Bulbapedia "Pokemon Contest").
  - Talent Round: five turns. Each move has ORAS's own condition, appeal and jam hearts and one of its 36 effects
    (assets/data/spectacular_moves.json, Bulbapedia's move pages). Turn 1 goes by the Introduction Round, best first;
    later turns by the last turn's appeal, best first, unless a move moved someone earlier / later or scrambled it.
  - The excitement meter: a move of the contest's condition +1, the two beside it 0, the two across -1 (Pay Day and
    Celebrate +1 in any contest). Filled (5): a Spectacular Talent, +5 hearts (+8 for a Pokemon holding its Mega Stone,
    which Mega Evolves for the rest of the round), back to 0. Emptied (below 0): -1 heart (ORAS).
  - The same move twice in a row: -1 heart and no excitement (ORAS), unless its effect allows repeats.
  - A combination (assets/data/spectacular_moves.json "combos", from the game's files via Bulbapedia): the follow-up
    earns 3 extra hearts (ORAS). Only one combination at a time.
  - Pumped up (stars): +1 heart on every later move for each star, and harder to make nervous.
  - Jamming only hits those who appealed earlier this turn; nervous Pokemon (from a later one's move) skip the turn.
  - Results: the Introduction Round's points plus 20 points for each Talent Round heart (each heart 10, doubled).
Where Bulbapedia gives no number for an effect, ours follows Emerald's contest effects (EFFECT notes below).
Our math is the heart of it: an appeal only works with a right answer; a wrong one is a nervous flop (no hearts, no
excitement)."""
import json
import os
import random

CONDITIONS = ("COOL", "BEAUTY", "CUTE", "SMART", "TOUGH")   # (the wheel, in order)
NAMES = {"COOL": "Coolness", "BEAUTY": "Beauty", "CUTE": "Cuteness", "SMART": "Cleverness", "TOUGH": "Toughness"}
RANKS = ("NORMAL", "SUPER", "HYPER", "MASTER")
TURNS = 5
EXCITE_MAX = 5
TALENT, TALENT_MEGA = 5, 8
COMBO_BONUS = 3
HEART_POINTS = 20
# Introduction Round: points needed for 1..8 hearts, per rank (Bulbapedia "Pokemon Contest")
INTRO_HEARTS = {"NORMAL": (11, 21, 31, 41, 51, 61, 71, 81), "SUPER": (91, 111, 131, 151, 171, 191, 211, 231),
                "HYPER": (171, 201, 231, 261, 291, 321, 351, 381), "MASTER": (321, 361, 401, 441, 481, 521, 561, 601)}
ANY_EXCITE = {"PAY-DAY", "CELEBRATE"}
REPEAT_OK = {"REPEATABLE"}
_DATA = None


def data(assets_dir=None):
    global _DATA
    if _DATA is None:
        here = assets_dir or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        _DATA = json.load(open(os.path.join(here, "data", "spectacular_moves.json"), encoding="utf-8"))
    return _DATA


def move_info(name):
    """(condition, effect, appeal, jam) of a move in ORAS; a move ORAS doesn't have: a plain Cute one."""
    m = data()["moves"].get(str(name).upper())
    return tuple(m) if m else ("CUTE", "BASIC", 4, 0)


def relation(move_cond, contest):
    """+1 the contest's own condition, 0 the two beside it, -1 the two across."""
    if move_cond == contest:
        return 1
    d = (CONDITIONS.index(move_cond) - CONDITIONS.index(contest)) % 5
    return 0 if d in (1, 4) else -1


def intro_points(condition, contest, scarf=None):
    """The Introduction Round's points: the contest's condition, half each neighbour's, +20 for its Scarf."""
    i = CONDITIONS.index(contest)
    pts = int(condition.get(contest, 0)) + int(condition.get(CONDITIONS[(i - 1) % 5], 0)) // 2 \
        + int(condition.get(CONDITIONS[(i + 1) % 5], 0)) // 2
    return pts + (20 if scarf == contest else 0)


def intro_hearts(points, rank):
    return sum(1 for need in INTRO_HEARTS[rank] if points >= need)


def combo(lead, follow):
    return str(follow).upper() in (data()["combos"].get(str(lead).upper()) or [])


class Entry:
    """One contestant in the Talent Round."""
    def __init__(self, name, mon, intro, moves, mega=False, is_player=False, skill=0.8):
        self.name, self.mon, self.intro, self.moves = name, mon, intro, list(moves)
        self.mega, self.is_player, self.skill = mega, is_player, skill
        self.hearts = 0          # Talent Round hearts so far
        self.stars = 0           # pumped up
        self.last = None         # last move used (repeat / combo)
        self.out_for_good = False
        self.skip_next = False
        self.mega_done = False
        self.next_pos = None     # "first" / "last" next turn
        # this turn
        self.turn_gain = 0
        self.move = None
        self.cond = None
        self.nervous = False
        self.guard = 0           # 1: one jam blocked; 2: no jams this turn
        self.easily = False      # jams against it count double (after a "very appealing" move)
        self.appealed = False


class Talent:
    """The Talent Round of one contest. play_turn(choices) runs one turn; choices {entry: (move, good)}."""
    def __init__(self, contest, entries, rng=None):
        self.contest, self.entries, self.rng = contest, entries, rng or random.Random()
        self.excite = 0
        self.turn = 0
        self.log = []
        self.order = sorted(entries, key=lambda e: -e.intro)

    def _say(self, s):
        self.log.append(s)

    def _jam(self, target, amount, user):
        if amount <= 0 or not target.appealed or target is user:
            return
        if target.guard == 2:
            self._say(f"{target.mon} wasn't bothered at all!")
            return
        if target.guard == 1:
            target.guard = 0
            self._say(f"{target.mon} kept its cool!")
            return
        amount *= 2 if target.easily else 1
        target.turn_gain -= amount
        target.hearts -= amount
        self._say(f"{target.mon} was startled! (-{amount})")

    def order_for_next(self):
        rest = sorted(self.entries, key=lambda e: -e.turn_gain)
        if any(e.next_pos == "scramble" for e in self.entries):
            self.rng.shuffle(rest)
        first = [e for e in rest if e.next_pos == "first"]
        last = [e for e in rest if e.next_pos == "last"]
        mid = [e for e in rest if e not in first and e not in last]
        for e in self.entries:
            e.next_pos = None
        return first + mid + last

    def play_turn(self, choices):
        """choices {entry: (move name, good)}; returns the turn's lines."""
        self.turn += 1
        self.log = []
        for e in self.entries:
            e.turn_gain, e.move, e.cond, e.nervous, e.guard, e.easily, e.appealed = 0, None, None, False, 0, False, False
        no_excite, low_hopes, bored = False, 0, False
        prev_gain, prev_cond, gains = None, None, []
        for pos, e in enumerate(self.order):
            if e.out_for_good:
                continue
            if e.skip_next:
                e.skip_next = False
                self._say(f"{e.mon} can't appeal this turn!")
                continue
            if e.nervous:
                self._say(f"{e.mon} was too nervous to move!")
                continue
            move, good = choices.get(e, (None, False))
            if move is None:
                continue
            cond, eff, appeal, jam = move_info(move)
            e.move, e.cond, e.appealed = move, cond, True
            self._say(f"{e.name}'s {e.mon} appealed with {move.replace('-', ' ').title()}!")
            if not good:
                self._say(f"{e.mon} got nervous... the appeal fell flat.")
                e.last = move
                prev_gain, prev_cond = 0, cond
                gains.append(0)
                continue
            later = [x for x in self.order[pos + 1:] if not x.out_for_good]
            earlier = [x for x in self.order[:pos] if x.appealed]
            gain = appeal
            # the effect's appeal
            if eff == "BETTER_WITH_CROWD":
                gain = appeal + self.excite
            elif eff in ("GREAT_IF_FIRST", "EXCITES_IF_FIRST") and pos == 0:
                gain += 4 if eff == "GREAT_IF_FIRST" else 2
            elif eff in ("GREAT_IF_LAST", "EXCITES_IF_LAST") and not later:
                gain += 4 if eff == "GREAT_IF_LAST" else 2
            elif eff == "BETTER_LATER":
                gain = (1, 2, 4, 6)[min(pos, 3)]
            elif eff == "RANDOM":
                gain = self.rng.choices((1, 2, 4, 6, 8), (30, 30, 20, 10, 10))[0]
            elif eff == "BETTER_IF_PREV_POOR":
                gain += 3 if prev_gain is not None and prev_gain < 3 else 0
            elif eff == "SAME_TYPE_AS_PREV" and prev_cond == cond:
                gain += 4
            elif eff == "COPY_PREV" and prev_gain is not None:
                gain = max(appeal, prev_gain)
            elif eff == "COPY_ALL_PREV" and gains:
                gain = max(appeal, round(sum(gains) / len(gains)))
            elif eff == "BETTER_IF_PUMPED":
                gain += e.stars
            gain += e.stars
            if low_hopes:   # (after "makes audience expect little of other contestants": ours, -1 a move after it)
                gain -= low_hopes
                self._say(f"The audience doesn't expect much... (-{low_hopes})")
            if bored and gain <= 2:   # (after "the audience quickly grows bored": a weak appeal costs one more - ours)
                gain -= 1
                self._say("The audience is bored... (-1)")
            if e.last == move and eff not in REPEAT_OK:
                gain -= 1
                self._say("The audience has seen that move already... (-1)")
            if e.last and combo(e.last, move):
                gain += COMBO_BONUS
                self._say(f"It's a combination! (+{COMBO_BONUS})")
            # the excitement
            step = 1 if move.upper() in ANY_EXCITE or eff == "EXCITES_ANY" else relation(cond, self.contest)
            if eff in ("EXCITES_IF_FIRST",) and pos == 0 or eff == "EXCITES_IF_LAST" and not later:
                step = max(step, 1)
            if (e.last == move and eff not in REPEAT_OK) or no_excite:
                step = min(step, 0)
            self.excite += step
            if step > 0:
                self._say("The audience got excited!")
            if self.excite >= EXCITE_MAX:
                bonus = TALENT
                if e.mega and not e.mega_done:
                    e.mega_done = True
                    self._say(f"{e.mon} Mega Evolved!")
                if e.mega_done:
                    bonus = TALENT_MEGA
                gain += bonus
                self.excite = 0
                self._say(f"SPECTACULAR TALENT! (+{bonus})")
            elif self.excite < 0:
                self.excite = 0
                gain -= 1
                self._say("The audience lost interest... (-1)")
            e.turn_gain += gain
            e.hearts += gain
            # what it does to the others, and to itself
            if eff == "STARTLE_PREV" or eff == "STARTLE_PREV_BADLY":
                if earlier:
                    self._jam(earlier[-1], jam, e)
            elif eff in ("STARTLE_ALL_PREV", "STARTLE_ALL_PREV_BADLY"):
                for x in earlier:
                    self._jam(x, jam, e)
            elif eff == "STARTLE_APPEALED":      # (Emerald: 4 to those whose appeal went well, else the move's jam)
                for x in earlier:
                    self._jam(x, 4 if x.turn_gain > 0 else jam, e)
            elif eff == "STARTLE_EXPECTED":      # (Emerald: 4 to those that used the contest's condition)
                for x in earlier:
                    self._jam(x, 4 if x.cond == self.contest else jam, e)
            elif eff == "STARTLE_SAME_TYPE":     # (Emerald: 4 to those that used this move's condition)
                for x in earlier:
                    self._jam(x, 4 if x.cond == cond else jam, e)
            elif eff == "STARTLE_ALL_SKIP_NEXT":
                for x in earlier:
                    self._jam(x, jam, e)
                e.skip_next = True
            elif eff == "NERVOUS_REMAINING":     # (ours, Emerald's pattern: less with stars, more if they could combo)
                for x in later:
                    chance = max(0.1, 0.5 - 0.1 * x.stars) + (0.2 if x.last and data()["combos"].get(x.last.upper()) else 0)
                    if self.rng.random() < chance:
                        x.nervous = True
                        self._say(f"{x.mon} became nervous!")
            elif eff == "DRAIN_PREV":
                for x in earlier:
                    if x.stars:
                        x.stars = 0
                        self._say(f"{x.mon} lost its energy...")
            elif eff == "LOWER_EXPECTATIONS":
                low_hopes += 1
            elif eff == "BORED_IF_WEAK":
                bored = True
            elif eff == "STOP_EXCITEMENT":
                no_excite = True
                self._say("The audience settled down.")
            elif eff == "AVOID_STARTLE_ONCE":
                e.guard = max(e.guard, 1)
            elif eff == "AVOID_STARTLE":
                e.guard = 2
            elif eff == "PUMP_UP":
                e.stars += 1
                self._say(f"{e.mon} got pumped up!")
            elif eff == "EASILY_STARTLED_AFTER":
                e.easily = True
            elif eff == "NO_MORE_MOVES":
                e.out_for_good = True
            elif eff == "FIRST_NEXT":
                e.next_pos = "first"
            elif eff == "LAST_NEXT":
                e.next_pos = "last"
            elif eff == "SCRAMBLE_ORDER":
                e.next_pos = "scramble"
            e.last = move
            prev_gain, prev_cond = gain, cond
            gains.append(gain)
        self.order = self.order_for_next()
        return list(self.log)


def totals(entries):
    """(entry, total points) best first: Introduction Round points + 20 a Talent Round heart."""
    return sorted(((e, e.intro + HEART_POINTS * e.hearts) for e in entries), key=lambda t: -t[1])


def pick_move(entry, talent, rng):
    """A rival's move: its contest's condition and combos first, no repeats (a simple Coordinator)."""
    def score(m):
        cond, eff, appeal, _ = move_info(m)
        s = appeal + 3 * relation(cond, talent.contest)
        if entry.last and combo(entry.last, m):
            s += COMBO_BONUS
        if m == entry.last and eff not in REPEAT_OK:
            s -= 10
        return s + rng.random() * 2
    return max(entry.moves, key=score) if entry.moves else "TACKLE"


# ---- the halls (G9 part 2, 12-14) -------------------------------------------------------------------------------------
# After a contest, fans wait by the lobby's door with gifts (ORAS; Bulbapedia "Pokemon Contest": more fans the higher the
# rank, at most 10; each rank's own gifts, and a few sweets at any rank). How many at each rank is ours.
FANS = {"NORMAL": 2, "SUPER": 4, "HYPER": 7, "MASTER": 10}
FAN_GIFTS = {
    "NORMAL": ["FRESH_WATER", "SWEET_HEART", "CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY",
               "LEPPA_BERRY", "ORAN_BERRY", "PERSIM_BERRY"],
    "SUPER": ["HONEY", "SODA_POP", "STARDUST", "SITRUS_BERRY", "FIGY_BERRY", "WIKI_BERRY", "MAGO_BERRY", "AGUAV_BERRY",
              "IAPAPA_BERRY", "RAZZ_BERRY", "BLUK_BERRY", "NANAB_BERRY", "WEPEAR_BERRY", "PINAP_BERRY"],
    "HYPER": ["HEART_SCALE", "STAR_PIECE", "LEMONADE", "POMEG_BERRY", "KELPSY_BERRY", "QUALOT_BERRY", "HONDEW_BERRY",
              "GREPA_BERRY", "TAMATO_BERRY", "CORNN_BERRY", "MAGOST_BERRY", "RABUTA_BERRY", "NOMEL_BERRY", "SPELON_BERRY",
              "PAMTRE_BERRY", "WATMEL_BERRY", "DURIN_BERRY", "BELUE_BERRY"],
    "MASTER": ["DESTINY_KNOT", "COMET_SHARD", "MOOMOO_MILK", "OCCA_BERRY", "PASSHO_BERRY", "WACAN_BERRY", "RINDO_BERRY",
               "YACHE_BERRY", "CHOPLE_BERRY", "KEBIA_BERRY", "SHUCA_BERRY", "COBA_BERRY", "PAYAPA_BERRY", "TANGA_BERRY",
               "CHARTI_BERRY", "KASIB_BERRY", "HABAN_BERRY", "COLBUR_BERRY", "BABIRI_BERRY", "CHILAN_BERRY", "ROSELI_BERRY"],
}
ANY_RANK_GIFTS = ["RAGE_CANDY_BAR", "SHALOUR_SABLE", "LUMIOSE_GALETTE", "OLD_GATEAU"]
FANS_FLAG = "spectacular_fans"
FAN_LINES = ["You were wonderful up there!", "I'm your biggest fan! Please take this!", "What a performance! This is for you!",
             "My Pokemon and I cheered the whole time!", "I'll come to every Contest you enter!"]


def after_contest(story, area, rank):
    """A contest ended: its fans gather in this town's lobby (the last contest's only)."""
    story.story_flags[FANS_FLAG] = {"area": area, "rank": rank, "n": FANS[rank]}
    story.story_flags[ENTERED] = True


def condition(story, arg):
    if arg == "fans":
        f = story.story_flags.get(FANS_FLAG)
        return isinstance(f, dict) and f.get("n", 0) > 0 and f.get("area") == getattr(story, "current_area_key", None)
    return cosplay_condition(story, arg)


def fan_gifts(rank, n, rng=None):
    rng = rng or random.Random()
    return [rng.choice(ANY_RANK_GIFTS) if rng.random() < 0.1 else rng.choice(FAN_GIFTS[rank]) for _ in range(n)]


def _name(key):
    return key.replace("_", " ").title()


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    if ev.get("lobby"):   # (the Tent's Contest Hall guide: into the town's Contest Hall lobby)
        state_._go(ev["lobby"], "ROOM:tent")
        show(list(lines or []))
        return
    if ev.get("blender"):   # (a Berry Blender at the lobby's tables - G9 part 4)
        from src.states.spectacular import BerryBlenderState
        state_.game.change_state(BerryBlenderState(state_.game, state_))
        return
    if ev.get("cosplay") or ev.get("costume"):
        costume_event(state_, ev, show)
        return
    if ev.get("fans"):
        f = story.story_flags.get(FANS_FLAG) or {}
        gifts = fan_gifts(f.get("rank", "NORMAL"), int(f.get("n", 0)))
        story.story_flags[FANS_FLAG] = dict(f, n=0)
        out = [f"{len(gifts)} fan{'s' if len(gifts) != 1 else ''} came to see you!"]
        rng = random.Random()
        for g in gifts:
            story.inventory[g] = story.inventory.get(g, 0) + 1
            out.append(f"Fan: {rng.choice(FAN_LINES)} You received a {_name(g)}!")
        show(out)
        return
    show(list(lines or ["..."]))


# ---- the stars (G9 part 3, 12-14): Bulbapedia "Pokemon Contest" (Notable contestants), "Lisia", "Cosplay Pikachu" -----
# Chaz and Macherie may enter Super Rank and up; Wallace and his Milotic sometimes enter Master Rank Beauty after the Hall of
# Fame; Lisia and Ali (Mega Altaria: the only rival who Mega Evolves) sometimes enter Master Rank once you've won all five
# Master Rank contests. Their moves are the games'. How often they turn up is ours (one time in three).
STAR_CHANCE = 1 / 3
LISIA_ALI = {"COOL": ["AERIAL-ACE", "DRAGON-DANCE", "OUTRAGE", "TAILWIND"],
             "BEAUTY": ["DAZZLING-GLEAM", "DRACO-METEOR", "ROUND", "MIST"],
             "CUTE": ["ATTRACT", "DISARMING-VOICE", "GROWL", "HONE-CLAWS"],
             "SMART": ["DREAM-EATER", "NATURAL-GIFT", "POWER-SWAP", "SING"],
             "TOUGH": ["AERIAL-ACE", "EARTHQUAKE", "GIGA-IMPACT", "TAKE-DOWN"]}
CHAZ_MACHERIE = {"SUPER": ["ATTRACT", "BRICK-BREAK", "BULK-UP", "LOW-SWEEP"],
                 "HYPER": ["ATTRACT", "RETURN", "ROUND", "SUNNY-DAY"]}
WALLACE_MILOTIC = ["AQUA-RING", "AQUA-TAIL", "BLIZZARD", "ROUND"]


def all_master(story):
    return all(story.story_flags.get(f"contest_won_{c}_MASTER") for c in CONDITIONS)


def hoenn_champion(story):
    f = story.story_flags
    return any(isinstance(r, dict) and str(r.get("region", "")).upper() == "HOENN" for r in f.get("hall_of_fame_records") or []) \
        or bool(f.get("hoenn_champion") or f.get("hall_of_fame_HOENN"))


def stars_for(story, contest, rank, rng):
    """[(coordinator, species, nickname, gender, held, moves)] who join this contest."""
    out = []
    if rank == "MASTER" and all_master(story) and rng.random() < STAR_CHANCE:
        out.append(("Lisia", 334, "ALI", "M", "ALTARIANITE", LISIA_ALI[contest]))
    if rank == "MASTER" and contest == "BEAUTY" and hoenn_champion(story) and rng.random() < STAR_CHANCE:
        out.append(("Wallace", 350, None, "M", None, WALLACE_MILOTIC))
    if rank in ("SUPER", "HYPER", "MASTER") and rng.random() < STAR_CHANCE:
        out.append(("Chaz", 67, "MACHERIE", "F", None, CHAZ_MACHERIE["SUPER" if rank == "SUPER" else "HYPER"]))
    return out[:3]


def lisia_lines(story, rank, won, beat_lisia):
    """Lisia in the dressing room (ORAS): your first win at each rank, all five Master Ranks, and beating her."""
    f, out = story.story_flags, []
    if not won:
        return out
    talk = {"NORMAL": "Your first win! I knew I was right to scout you. The audience will remember you!",
            "SUPER": "Super Rank, done! You and your Pokemon really shine together.",
            "HYPER": "Hyper Rank! The crowd was cheering your name. Only Master Rank is left!",
            "MASTER": "Master Rank... you did it! You're a real Contest star now!"}
    if not f.get(f"lisia_won_{rank}"):
        f[f"lisia_won_{rank}"] = True
        out.append("LISIA: " + talk[rank])
    if rank == "MASTER" and all_master(story) and not f.get("lisia_all_master"):
        f["lisia_all_master"] = True
        out += ["LISIA: All five Master Ranks! Uncle Wallace would be so proud.",
                "LISIA: You know what? Ali and I might enter a Master Rank contest ourselves. See you on stage!"]
    if beat_lisia and not f.get("lisia_beaten"):
        f["lisia_beaten"] = True
        out += ["LISIA: You beat Ali and me! Contests aren't about rivals... but that was the best show I've been in!",
                "LISIA: Thank you. Let's keep showing everyone there's more to Pokemon than battling!"]
    return out


# Cosplay Pikachu (ORAS): after your first contest a Pikachu lover in the lobby gives you hers - Rock Star (boy) or Pop
# Star (girl), Lv 20, Lightning Rod, never Shiny, its conditions raised. A Pokemon Breeder in any hall changes its costume
# (each with its own move; taking one off forgets that move) - ours stands in the lobby (our halls have no green room).
COSPLAY = 25
COSTUMES = {"rock_star": ("Pikachu Rock Star", "METEOR-MASH"), "belle": ("Pikachu Belle", "ICICLE-CRASH"),
            "pop_star": ("Pikachu Pop Star", "DRAINING-KISS"), "phd": ("Pikachu, Ph.D.", "ELECTRIC-TERRAIN"),
            "libre": ("Pikachu Libre", "FLYING-PRESS"), "cosplay": ("Cosplay Pikachu", None)}
COSPLAY_GOT = "cosplay_pikachu_got"
ENTERED = "spectacular_entered"
COSPLAY_CONDITION = 30   # ("equally elevated": how much is ours)


def is_cosplay(p):
    if p is None:
        return False
    from src.pokemon.evolution import base_id   # (a form's id is its own number, 2260-2265; its species is Pikachu)
    return base_id(p) == COSPLAY and str(getattr(p, "form", "")) in COSTUMES


def _cosplay_slot(story):
    return next((i for i, p in enumerate(story.player_team) if p and not getattr(p, "is_egg", False) and is_cosplay(p)), None)


def give_cosplay(game):
    from src.world import story_events as _se
    from src.world.unova_story import female
    story = game.story_manager
    form = "pop_star" if female(story) else "rock_star"
    sid = next(int(k) for k, m in game.loader.area_data["FORM_MAP"].items() if m.get("id") == COSPLAY and m.get("form") == form)
    said = _se.gift_pokemon(game, sid, level=20, ability="hidden", no_shiny=True)
    mon = (story.player_team[-1] if story.player_team and is_cosplay(story.player_team[-1])
           else next((p for p in reversed(story.pc_pokemon) if p is not None), None))
    if mon is not None:
        mon.gender = "F"
        mon.moves = ["QUICK-ATTACK", "ELECTRO-BALL", "THUNDER-WAVE", COSTUMES[form][1]]
        cond = getattr(mon, "condition", None)
        if isinstance(cond, dict):
            for c in CONDITIONS:
                cond[c] = max(int(cond.get(c, 0)), COSPLAY_CONDITION)
    story.story_flags[COSPLAY_GOT] = True
    return said


def change_costume(game, slot, to):
    """Rebuild the Cosplay Pikachu in party slot `slot` in costume `to`: the old costume's move goes, the new one's comes."""
    story = game.story_manager
    p = story.player_team[slot]
    old = str(getattr(p, "form", "cosplay"))
    moves = [m for m in (getattr(p, "moves", None) or []) if m != COSTUMES.get(old, (0, None))[1]]
    rec = story._pokemon_record(p)
    rec["form"] = to
    sid = next((int(k) for k, m in game.loader.area_data["FORM_MAP"].items() if m.get("id") == COSPLAY and m.get("form") == to), None)
    if sid:   # (each costume is its own number: the record must name the new one)
        rec["id"] = sid
    new = story._load_pokemon(rec, game.loader)
    move = COSTUMES[to][1]
    if move and move not in moves:
        moves = (moves + [move]) if len(moves) < 4 else moves[:3] + [move]
    new.moves = moves or ["THUNDER-SHOCK"]
    story.player_team[slot] = new
    return new


def costume_event(state_, ev, show):
    game, story = state_.game, state_.game.story_manager
    if ev.get("cosplay") == "gift":
        if story.story_flags.get(COSPLAY_GOT):
            show(["Pikachu lover: Is my Pikachu happy with you? I'm sure it is!"])
            return
        said = give_cosplay(game)
        show(["Pikachu lover: Oh! Your outfit is just like my Pikachu's costume!",
              "Pikachu lover: You were wonderful out there. Would you take my Pikachu with you? It loves the stage!",
              said])
        return
    slot = _cosplay_slot(story)
    if slot is None:
        show(["Breeder: I dress up Cosplay Pikachu for the stage. Come back with one in your team!"])
        return
    if ev.get("costume") in COSTUMES:
        p = change_costume(game, slot, ev["costume"])
        name, move = COSTUMES[ev["costume"]]
        show([f"Breeder: Ta-da! It's {name}!"] + ([f"{p.display_name} learned {move.replace('-', ' ').title()}!"] if move else []))
        return
    now = str(getattr(story.player_team[slot], "form", ""))
    opts = [{"text": name, "action": "EVENT", "event": {"world": "spectacular", "costume": k}}
            for k, (name, _) in COSTUMES.items() if k != now]
    say = getattr(state_, "show_message", None)
    if say is None or not hasattr(state_, "_create_hover_menu"):
        show(["Breeder: Which costume would Pikachu like?"])
        return
    say(["Breeder: What a cute Pikachu! Which costume would it like to wear?"],
        callback=lambda: state_._create_hover_menu(opts, None))


def cosplay_condition(story, arg):
    if arg == "cosplay_gift":
        return bool(story.story_flags.get(ENTERED)) and not story.story_flags.get(COSPLAY_GOT)
    if arg == "cosplay_owner":
        return bool(story.story_flags.get(COSPLAY_GOT))
    return False
