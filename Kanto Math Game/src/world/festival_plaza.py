"""Festival Plaza (Sun / Moon, Ultra Sun / Ultra Moon; Alola gap G11, 12-14, Jordan: a walkable 3D plaza from Ultra Moon's
own file, 2D people and stall keepers). Offline, as the game plays with no one connected:

- You reach it from the MENU once Lillie has shown you Route 1's Pokemon Center (sm_center_tour), and the MENU takes you
  back to where you were. Sophocles owns it and greets you on your first visit.
- Visitors on the ring have requests (a new set every hour, by the real clock): take them to the right kind of shop, answer
  a questionnaire, or listen to a story. Each pays Festival Coins (FC), the plaza's money.
- Your Plaza Rank climbs with every FC you've ever earned (spending doesn't lower it), by Bulbapedia's table; one rank per
  coin payout. At each new rank Sophocles has a reward: one of the shops grows by a star (the star odds are the game's), or,
  if the shop he found isn't better, an item by its level (Pearl / Nugget / Big Pearl / Big Nugget).
- The seven shops (Ultra Moon's own models round the ring), each starting at one star, as the game prices them:
  Lottery Shop (one free draw a day: ten prizes, better with stars; sometimes a bonus draw), Haunted House (10 FC: your
  Pokemon finds an item, sometimes two), Bouncy House (six courses, once a day each: effort points in one stat),
  Food Stall (Rare Kitchen meals: a level, once a day each, no evolving or new moves), Goody Shop (Ball Sets, once a day
  each), Fortune-Teller Tent (10 FC, once a day: luck at the lottery, the haunted house or the plaza's requests).
  The Dye House is left out (12-14, Jordan: no clothes to dye in this game) - its pad stands empty.
- The Battle Agency's desk at the castle gate (src/world/battle_agency.py; it replaced Royal Avenue's counter).
- Episode RR's prologue (USUM): after the title Sophocles runs into your house - the plaza's been hacked. Team Rainbow
  Rocket's castle (Ultra Moon's own jf_shiro_rr, FESTIVAL_PLAZA_RR.npz), its Grunts, one beaten at the Agency with
  rentals; Sophocles throws them out and gives you an Eject Button. The castle keeps their look till you ask him to change it.
Left out: missions and Festival Tickets (they need other players), VIPs, the castle's inside.
Everything is kept in the story flag "al_plaza"."""
import datetime
import random

FLAG = "al_plaza"
UNLOCK = "sm_center_tour"   # (Lillie's Route 1 Pokemon Center tour: the game opens the plaza there)
RR_LOOK = "al_plaza_rr_look"   # (the castle in Team Rainbow Rocket's look: the map's picture "when" - alola_gaps.py G11)
AREA = "FESTIVAL_PLAZA"
START = (20, 33)            # (the foot of the castle's front steps: alola_geo.json FESTIVAL_PLAZA "start")
RNG = random
NOW = None                  # (checks set a datetime here)

SHOPS = {   # kind: (name, keeper's welcome)
    "lottery": ("Lottery Shop", "Step right up! One free draw a day!"),
    "haunted": ("Haunted House", "Ooh... send a Pokemon through, and who knows what it'll bring back? 10 FC a visit."),
    "bouncy": ("Bouncy House", "Bounce, bounce! A course trains one stat. Each course once a day!"),
    "food": ("Food Stall", "Welcome to the Rare Kitchen! A meal here and a Pokemon grows a level."),
    "goody": ("Goody Shop", "Ball Sets, fresh every day!"),
    "fortune": ("Fortune-Teller Tent", "I'll read where your luck lies today... for 10 FC."),
}
STAR = "*"

# Plaza Rank: FC you must have earned in all to leave each rank (Bulbapedia's table)
_FIRST = [6, 16, 31, 61, 101, 151, 211, 281, 361, 451]
_STEPS = [(20, 100), (30, 120), (40, 150), (50, 180), (60, 210), (70, 240), (80, 270), (90, 270), (100, 270), (999, 300)]
# star odds of the shop Sophocles finds, by rank band (1, 2, 3, 4, 5 stars), Bulbapedia's
_ODDS = [(2, (100, 0, 0, 0, 0)), (4, (75, 19, 6, 0, 0)), (5, (75, 15, 10, 0, 0)), (6, (50, 38, 12, 0, 0)), (8, (50, 36, 14, 0, 0)),
         (10, (50, 32, 18, 0, 0)), (20, (30, 40, 22, 7, 1)), (30, (25, 40, 24, 9, 2)), (40, (20, 35, 31, 11, 3)),
         (50, (15, 30, 38, 13, 4)), (60, (10, 25, 45, 15, 5)), (70, (10, 20, 47, 17, 6)), (80, (10, 15, 49, 19, 7)),
         (90, (10, 15, 46, 21, 8)), (100, (10, 15, 43, 23, 9)), (999, (10, 15, 40, 25, 10))]
GIFTS = {1: "PEARL", 2: "PEARL", 3: "NUGGET", 4: "BIG_PEARL", 5: "BIG_NUGGET"}

LOTTERY = ["BIG_NUGGET", "NUGGET", "PP_MAX", "PP_UP", "MAX_REVIVE", "MAX_ELIXIR", "MAX_ETHER", "ULTRA_BALL", "FULL_HEAL",
           "BERRY_JUICE"]   # (prizes 1-10: Gold Rush's 1 and 2)
HAUNTED = ["BOTTLE_CAP", "PP_UP", "MAX_REVIVE", "MAX_ELIXIR", "HEART_SCALE", "BEAN", "HP_UP", "IRON", "CALCIUM", "PROTEIN",
           "CARBOS", "ZINC", "FULL_HEAL", "HYPER_POTION", "ULTRA_BALL", "HARD_STONE"]   # (rarest first; BEAN: a Patterned Bean)
BOUNCY = [("Course A: HP", "HP"), ("Course B: Attack", "ATTACK"), ("Course C: Defense", "DEFENSE"),
          ("Course D: Sp. Atk", "SPATK"), ("Course E: Sp. Def", "SPDEF"), ("Course F: Speed", "SPEED")]
BOUNCY_COST = {1: (5, 4), 2: (10, 8), 3: (15, 16), 4: (30, 32), 5: (50, 64)}   # stars: (FC, effort points)
MEALS = [(1, "Rare Breakfast", 4, 29), (2, "Rare Lunch", 10, 39), (3, "Rare Brunch", 20, 49), (4, "Rare Dessert", 30, 59),
         (5, "Rare Appetizer", 40, 69)]   # (stars needed, meal, FC, highest level it works on)
BALL_SETS = [(1, "Ball Set A", 12, "POKE_BALLS"), (1, "Ball Set D", 24, "DIVE_BALL"), (2, "Ball Set B", 24, "GREAT_BALL"),
             (2, "Ball Set E", 24, "NEST_BALL"), (2, "Ball Set F", 24, "REPEAT_BALL"), (2, "Ball Set G", 24, "TIMER_BALL"),
             (3, "Ball Set C", 48, "ULTRA_BALL"), (3, "Ball Set H", 24, "DUSK_BALL"), (3, "Ball Set I", 24, "HEAL_BALL"),
             (3, "Ball Set J", 24, "QUICK_BALL")]   # (stars needed, set, FC, twelve of)
LUCK = {"decent": 2, "good": 3, "pretty good": 4}
FORTUNE_FC = HAUNTED_FC = 10

# Guests' requests: (whisper, request, the shops that satisfy it, FC) - the game's seven recommendations
RECOMMEND = [("I'm hungry!", "We're hungry. Take us somewhere yummy!", {"food"}),
             ("I want to shop!", "Do you know a good place to shop?", {"goody"}),
             ("I want to make my Pokemon happy!", "Where could my Pokemon have a good time?", {"bouncy", "food", "haunted"}),
             ("I want to see great skills!", "Where can I see someone really good at their work?", {"food", "fortune"}),
             ("I want to treat myself!", "Where can I spoil myself a little?", {"fortune", "goody", "lottery"}),
             ("I want to be excited!", "Take me somewhere thrilling!", {"fortune", "haunted", "lottery"}),
             ("I want my Pokemon to play!", "Where can my Pokemon play?", {"bouncy", "haunted"})]
QUESTIONS = [("Which do you like better, sunrise or sunset?", ["Sunrise", "Sunset", "Both!"]),
             ("What do you do first when you reach a new town?", ["Heal up", "Shop", "Explore"]),
             ("Which Alolan food sounds best?", ["Malasada", "Shaved ice", "Pancakes"]),
             ("What matters most in a battle?", ["Power", "Speed", "Strategy"]),
             ("Where would you go on a day off?", ["The beach", "The mountains", "Home"]),
             ("Which island do you like best?", ["Melemele", "Akala", "Ula'ula", "Poni"])]
STORIES = ["I raised my first Pokemon from an Egg. It hatched the day I turned ten!",
           "My Pokemon and I have been to every island now. Poni was the wildest!",
           "I lost my first Grand Trial three times. The fourth time... I won!",
           "Last week a wild Pikipek stole my hat. I still haven't got it back.",
           "My grandma still beats me in battles. Every single time.",
           "I saw a Shiny Pokemon once. It ran before I could even throw a ball!"]
RECOMMEND_FC, QUESTION_FC, STORY_FC = 5, 10, 5
GUESTS = 10   # (visitor spots on the map: dev/builders/town_maps/alola_gaps.py G11)


def _now():
    return NOW or datetime.datetime.now()


def _today():
    return _now().date().isoformat()


def unlocked(story):
    try:
        if str(story.get_current_region()).upper() != "ALOLA":
            return False
    except Exception:
        return False
    return bool((story.story_flags or {}).get(UNLOCK))


def state(story):
    s = story.story_flags.get(FLAG)
    if not isinstance(s, dict):
        s = story.story_flags[FLAG] = {}
    s.setdefault("fc", 0)
    s.setdefault("earned", 0)
    s.setdefault("rank", 1)
    s.setdefault("due", 0)
    s.setdefault("shops", {k: 1 for k in SHOPS})
    s.setdefault("used", {})
    s.setdefault("done", {})
    s.setdefault("luck", None)
    return s


# ---------------------------------------------------------------- rank and coins
def need(rank):
    """Total FC earned to leave rank (Bulbapedia's table)."""
    if rank <= 10:
        return _FIRST[rank - 1]
    total = _FIRST[-1]
    r = 10
    for top, step in _STEPS:
        while r < min(rank, top):
            r += 1
            total += step
        if r >= rank:
            break
    return total


def requests_open(rank):
    """How many visitors have requests at once: 5 to rank 10, then one more each band, 10 from rank 51."""
    for top, n in ((10, 5), (19, 6), (30, 7), (40, 8), (50, 9)):
        if rank <= top:
            return n
    return 10


def pay(story, n):
    """Give FC (lines). Rank goes up at most once a payout, as in the game; Sophocles then has a reward."""
    s = state(story)
    n = int(n)
    s["fc"] += n
    s["earned"] += n
    out = ["You got %d FC! (Festival Coins: %d)" % (n, s["fc"])]
    if s["earned"] >= need(s["rank"]):
        s["rank"] += 1
        s["due"] = s["rank"]
        out.append("Your Festival Plaza Rank went up to %d! Sophocles may have something for you." % s["rank"])
    return out


def spend(story, n):
    s = state(story)
    if s["fc"] < n:
        return False
    s["fc"] -= n
    return True


def star_roll(rank, rng=None):
    rng = rng or RNG
    odds = next(o for top, o in _ODDS if rank <= top)
    return rng.choices([1, 2, 3, 4, 5], weights=odds)[0]


def reward(story, rng=None):
    """Sophocles's reward for the latest rank (lines), or None: a shop gains stars, else an item by the roll's level."""
    rng = rng or RNG
    s = state(story)
    if not s["due"]:
        return None
    s["due"] = 0
    stars = star_roll(s["rank"], rng)
    kind = rng.choice(sorted(SHOPS))
    name = SHOPS[kind][0]
    if stars > s["shops"].get(kind, 1):
        s["shops"][kind] = stars
        return ["Sophocles: Rank %d! I found someone who runs a %s %s - they'll take over the one here!" % (s["rank"], STAR * stars, name),
                "The %s is now %s!" % (name, STAR * stars)]
    item = GIFTS[stars]
    story.add_item(item)
    from src.world import hms
    return ["Sophocles: Rank %d! The %s %s I found wasn't any better than ours... so have this instead!" % (s["rank"], STAR * stars, name),
            "You received a %s!" % hms.item_name(item)]


# ---------------------------------------------------------------- once-a-day uses
def used(story, key):
    return state(story)["used"].get(key) == _today()


def use(story, key):
    state(story)["used"][key] = _today()


def luck(story, where):
    """The multiplier from today's fortune at where (1: none)."""
    lk = state(story).get("luck")
    if not lk or lk.get("day") != _today() or lk.get("where") != where:
        return 1
    return LUCK.get(lk.get("deg"), 1)


# ---------------------------------------------------------------- the shops' draws
def _weights(n, stars):
    """Rarest first: the better prizes grow likelier with each star."""
    return [(k + 1) * (1.0 + 0.5 * (stars - 1)) ** ((n - 1 - k) / (n - 1)) for k in range(n)]


def lottery_draw(stars, lucky=1, rng=None):
    rng = rng or RNG
    st = min(7, stars + (lucky - 1))
    prizes = [rng.choices(LOTTERY, weights=_weights(len(LOTTERY), st))[0]]
    if lucky > 1 or rng.random() < 0.1:
        prizes.append(rng.choices(LOTTERY, weights=_weights(len(LOTTERY), st))[0])
    return prizes


def haunted_finds(stars, lucky=1, rng=None):
    rng = rng or RNG
    st = min(7, stars + (lucky - 1))
    got = [rng.choices(HAUNTED, weights=_weights(len(HAUNTED), st))[0]]
    if lucky > 1 or rng.random() < 0.15:
        got.append(rng.choices(HAUNTED, weights=_weights(len(HAUNTED), st))[0])
    return got


def fortune(rng=None):
    rng = rng or RNG
    return rng.choice(["lottery", "haunted", "plaza"]), rng.choices(list(LUCK), weights=(60, 30, 10))[0]


def _give(story, item, n=1):
    """(line): into the Bag (a Patterned Bean to Poke Pelago, Poke Balls to the ball count)."""
    from src.world import hms
    if item == "BEAN":
        from src.world import pelago
        pelago.add_beans(story, "patterned", n)
        return "A Patterned Bean went to Poke Pelago!"
    if item == "POKE_BALLS":
        story.balls_left = int(story.balls_left) + n
        return "You received %d Poke Balls!" % n
    story.add_item(item, n)
    return "You received %s%s!" % ("%d " % n if n > 1 else "a ", hms.item_name(item) + ("s" if n > 1 else ""))


# ---------------------------------------------------------------- guests
def _hour():
    return _now().strftime("%Y-%m-%d %H")


def request(story, slot):
    """This hour's request of visitor slot, or None: ("recommend", i) / ("question", i) / ("story", i)."""
    s = state(story)
    hour = _hour()
    if s["done"].get(str(slot)) == hour:
        return None
    have = random.Random(hour).sample(range(GUESTS), k=GUESTS)[:requests_open(s["rank"])]   # (who has one: the hour's)
    if slot not in have:
        return None
    r = random.Random("%s|%d" % (hour, slot))   # (what they want: theirs)
    kind = r.choices(["recommend", "question", "story"], weights=(5, 3, 2))[0]
    return kind, r.randrange(len(RECOMMEND if kind == "recommend" else QUESTIONS if kind == "question" else STORIES))


def finish(story, slot, base):
    state(story)["done"][str(slot)] = _hour()
    return pay(story, base * luck(story, "plaza"))


# ---------------------------------------------------------------- coming and going
def go(game, state_):
    """From the MENU: into the plaza, remembering where you were."""
    story = game.story_manager
    s = state(story)
    s["back"] = {"area": story.current_area_key, "spot": dict(getattr(game, "last_spot", None) or {})}
    game.walk_town_pos = (AREA, START, (0, -1))
    game.walk_town_room = None
    state_.go_to_area(AREA, "Welcome to Festival Plaza!")


def leave(game, state_):
    """Back to where you came from (the MENU in the plaza, or Sophocles)."""
    story = game.story_manager
    back = state(story).get("back") or {}
    area = back.get("area") or "HAUOLI_OUTSKIRTS"
    if area == AREA:
        area = "HAUOLI_OUTSKIRTS"
    if back.get("spot"):
        game._restore_spot(back["spot"], area)
    state_.go_to_area(area)


def menu(game, state_):
    if getattr(game.story_manager, "current_area_key", None) == AREA:
        leave(game, state_)
    else:
        go(game, state_)


# ---------------------------------------------------------------- the people ({"world": "festival_plaza", ...})
def event(state_, ev, lines, show):
    game, story = state_.game, state_.game.story_manager
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    s = state(story)

    def pick(title, rows, done):
        game.change_state(PickListState(game, state_, title, rows, done))

    from src.world import battle_agency as ba
    if ev.get("rr_start"):   # (Episode RR's prologue: Sophocles at your door)
        def off():
            story.story_flags[ba.RR_ON] = True
            story.story_flags[RR_LOOK] = True
            go(game, state_)
        _say_then(state_, ["Sophocles: %s! Somebody's taken over Festival Plaza - my plaza!" % getattr(game, "player_name", "Hey"),
                           "Sophocles: Come with me, quick!"], off)
        return True
    if ev.get("agency"):
        ba.desk(state_, show)
        return True
    if ev.get("rr_grunt"):
        ba.rr_fight(state_, show)
        return True
    if ev.get("sophocles") and story.story_flags.get(ba.RR_ON):
        show(["Sophocles: They've locked everyone's Pokemon - but not the Battle Agency's rentals!",
              "Sophocles: Beat that Grunt at the gate while I get my admin access back!"])
        return True
    if ev.get("sophocles"):
        got = reward(story)
        head = got or ["Sophocles: Festival Plaza Rank %d - %d FC to go to the next. You have %d FC." % (
            s["rank"], max(0, need(s["rank"]) - s["earned"]), s["fc"])]

        def chose(v):
            if v == "leave":
                leave(game, state_)
            elif v == "shops":
                show(["%s: %s" % (SHOPS[k][0], STAR * s["shops"].get(k, 1)) for k in SHOPS])
            elif v == "look":
                story.story_flags[RR_LOOK] = not story.story_flags.get(RR_LOOK)
                show(["Sophocles: There! The castle has %s now." % ("Team Rainbow Rocket's look" if story.story_flags[RR_LOOK]
                                                                  else "its own look back")])
        rows = [("How are the shops?", "shops")]
        if story.story_flags.get(ba.RR_DONE):
            rows.append(("Change the castle's look", "look"))
        _say_then(state_, head, lambda: pick("SOPHOCLES", rows + [("Leave the plaza", "leave"), ("Nothing", None)], chose))
        return True

    if ev.get("guest") is not None:
        slot = int(ev["guest"])
        who = ev.get("name") or "Visitor"
        req = request(story, slot)
        if req is None:
            show(["%s: %s" % (who, ev.get("idle") or "What a fun plaza! I could stay here all day.")])
            return True
        kind, i = req
        if kind == "story":
            show(["%s: Listen! Listen! %s" % (who, STORIES[i]), "%s: Thanks for listening!" % who] + finish(story, slot, STORY_FC))
            return True
        if kind == "question":
            q, answers = QUESTIONS[i]

            def answered(v):
                if v is None:
                    show(["%s: Oh, maybe later then!" % who])
                    return
                show(["%s: %s? I'll remember that. Thanks!" % (who, v)] + finish(story, slot, QUESTION_FC))
            _say_then(state_, ["%s: Tell me! Tell me! %s" % (who, q)], lambda: pick("YOUR ANSWER", [(a, a) for a in answers], answered))
            return True
        whisper, ask, good = RECOMMEND[i]

        def recommended(k):
            if k is None:
                show(["%s: I'll keep looking, then." % who])
                return
            if k in good:
                show(["%s: The %s? Perfect! I'm off!" % (who, SHOPS[k][0])] + finish(story, slot, RECOMMEND_FC))
            else:
                state(story)["done"][str(slot)] = _hour()
                show(["%s: The %s...? Hmm, that's not quite it. I'll find my own way." % (who, SHOPS[k][0])])
        _say_then(state_, ["%s: %s %s" % (who, whisper, ask)],
                  lambda: pick("RECOMMEND A SHOP", [(SHOPS[k][0], k) for k in SHOPS], recommended))
        return True

    kind = ev.get("shop")
    if kind not in SHOPS:
        show(lines or ["..."])
        return True
    name, hello = SHOPS[kind]
    stars = s["shops"].get(kind, 1)
    keeper = "%s %s" % (STAR * stars, name)
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]

    if kind == "lottery":
        if used(story, "lottery"):
            show(["%s: You've had today's draw! Come back tomorrow." % keeper])
            return True
        use(story, "lottery")
        prizes = lottery_draw(stars, luck(story, "lottery"))
        out = ["%s: %s" % (keeper, hello)]
        if len(prizes) > 1:
            out.append("%s: Oh! A bonus draw - two prizes!" % keeper)
        show(out + [_give(story, p) for p in prizes])
        return True

    if kind == "haunted":
        def sent(p):
            if p is None:
                show(["%s: Too scared? Heh heh..." % keeper])
                return
            if not spend(story, HAUNTED_FC):
                show(["%s: That's %d FC. You have %d." % (keeper, HAUNTED_FC, s["fc"])])
                return
            finds = haunted_finds(stars, luck(story, "haunted"))
            show(["%s went into the %s..." % (p.name, name), "...%s came back with something!" % p.name]
                 + [_give(story, f) for f in finds])
        _say_then(state_, ["%s: %s" % (keeper, hello)], lambda: pick("WHO GOES IN?", [(p.name, p) for p in team], sent))
        return True

    if kind == "bouncy":
        fc, ev_n = BOUNCY_COST[stars]
        rows = [("%s  %d FC" % (c, fc), (c, stat)) for c, stat in BOUNCY if not used(story, "bouncy_" + stat)]
        if not rows:
            show(["%s: Every course has had its turn today! Come back tomorrow." % keeper])
            return True

        def course(c):
            if c is None:
                show(["%s: Come bounce another time!" % keeper])
                return

            def who(p):
                from src.pokemon import super_training as st
                if p is None:
                    show(["%s: Come bounce another time!" % keeper])
                    return
                if st.full(p, c[1]):
                    show(["%s: %s can't train that stat any more!" % (keeper, p.name)])
                    return
                if not spend(story, fc):
                    show(["%s: That's %d FC. You have %d." % (keeper, fc, s["fc"])])
                    return
                use(story, "bouncy_" + c[1])
                got = st.add(p, c[1], ev_n, doubled=False)
                show(["%s bounced and bounced!" % p.name, "%s's %s grew stronger! (+%d)" % (p.name, c[0].split(": ")[1], got)])
            pick("WHO BOUNCES?", [(p.name, p) for p in team], who)
        _say_then(state_, ["%s: %s" % (keeper, hello)], lambda: pick("BOUNCY HOUSE", rows, course))
        return True

    if kind == "food":
        rows = [("%s  %d FC (to Lv. %d)" % (m, fc, top + 1), (m, fc, top)) for need_, m, fc, top in MEALS
                if need_ <= stars and not used(story, "meal_" + m)]
        if not rows:
            show(["%s: We're sold out for today! Come back tomorrow." % keeper])
            return True

        def meal(m):
            if m is None:
                show(["%s: Come back hungry!" % keeper])
                return
            fits = [p for p in team if p.level <= m[2]]
            if not fits:
                show(["%s: That meal only works on Pokemon up to Lv. %d." % (keeper, m[2])])
                return

            def ate(p):
                if p is None:
                    show(["%s: Come back hungry!" % keeper])
                    return
                if not spend(story, m[1]):
                    show(["%s: That's %d FC. You have %d." % (keeper, m[1], s["fc"])])
                    return
                use(story, "meal_" + m[0])
                was = getattr(p, "evo_due", False)
                p.level_up(1)
                p.evo_due = was   # (a Rare Kitchen meal: no evolving or new moves, as in the game)
                show(["%s ate the %s!" % (p.name, m[0]), "%s grew to Lv. %d!" % (p.name, p.level)])
            pick("WHO EATS?", [("%s  Lv. %d" % (p.name, p.level), p) for p in fits], ate)
        _say_then(state_, ["%s: %s" % (keeper, hello)], lambda: pick("RARE KITCHEN", rows, meal))
        return True

    if kind == "goody":
        rows = [("%s  %d FC" % (n_, fc), (n_, fc, it)) for need_, n_, fc, it in BALL_SETS
                if need_ <= stars and not used(story, "goody_" + n_)]
        if not rows:
            show(["%s: Sold out for today! Come back tomorrow." % keeper])
            return True

        def bought(b):
            if b is None:
                show(["%s: Come again!" % keeper])
                return
            if not spend(story, b[1]):
                show(["%s: That's %d FC. You have %d." % (keeper, b[1], s["fc"])])
                return
            use(story, "goody_" + b[0])
            show(["You bought %s for %d FC." % (b[0], b[1]), _give(story, b[2], 12)])
        _say_then(state_, ["%s: %s" % (keeper, hello)], lambda: pick("BALL SHOP", rows, bought))
        return True

    if kind == "fortune":
        lk = s.get("luck")
        if lk and lk.get("day") == _today():
            show(["%s: Today you'll have %s luck %s." % (keeper, lk["deg"], _WHERE[lk["where"]])])
            return True

        def told(v):
            if not v:
                show(["%s: The cards will wait." % keeper])
                return
            if not spend(story, FORTUNE_FC):
                show(["%s: That's %d FC. You have %d." % (keeper, FORTUNE_FC, s["fc"])])
                return
            where, deg = fortune()
            s["luck"] = {"day": _today(), "where": where, "deg": deg}
            show(["%s: I see... today you'll have %s luck %s!" % (keeper, deg, _WHERE[where])])
        _say_then(state_, ["%s: %s" % (keeper, hello)], lambda: pick("YOUR FORTUNE?", [("Yes (%d FC)" % FORTUNE_FC, True), ("No", False)], told))
        return True

    show(["%s: %s" % (keeper, hello)])
    return True


_WHERE = {"lottery": "at the Lottery Shop", "haunted": "at the Haunted House", "plaza": "with the plaza's visitors"}
