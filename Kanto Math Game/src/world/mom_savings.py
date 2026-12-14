"""Mom's savings, as HeartGold / SoulSilver (Jordan 12-13: "build it like canon, with her purchases").

At home in New Bark Town, once she has given you the Pokegear, Mom offers to save some of your prize money. While saving
is on, a quarter of every trainer battle's prize goes to her (in Johto and Kanto: her phone's reach); she holds up to
$999,999, and you can put money in or take it out whenever you visit her.

Now and then she spends some of it on you (HGSS's own lists):
  - once each, when the savings first reach a mark: Super Potion ($900), Repel ($4,000), Super Potion ($7,000),
    Silk Scarf ($10,000), Moon Stone ($15,000), Hyper Potion ($19,000), Choice Scarf ($30,000), Muscle Band ($40,000),
    Focus Sash ($50,000) - each at HGSS's price
  - otherwise, each time a battle's share takes the savings past the next $3,000 mark: five of one random damage-halving
    Berry, for $100
She rings you to say so (src/world/phone.py ring), and the deliveryman at any Poke Mart hands the parcel over (the town's
shop: town._open_shop). Up to five parcels wait; while five do, she buys no Berries (a once-only item waits its turn).

Saved in story_flags: mom_asked, mom_saving (on/off), mom_savings ($), mom_bought (once-only marks done),
mom_berry_mark (next $3,000 mark), mom_parcels [[item, n]...], mom_calls [item...] (calls to make)."""
import random

CAP = 999_999
REGIONS = ("JOHTO", "KANTO")
ONCE = [(900, 600, "SUPER_POTION"), (4000, 270, "REPEL"), (7000, 600, "SUPER_POTION"), (10000, 100, "SILK_SCARF"),
        (15000, 3000, "MOON_STONE"), (19000, 900, "HYPER_POTION"), (30000, 200, "CHOICE_SCARF"),
        (40000, 200, "MUSCLE_BAND"), (50000, 200, "FOCUS_SASH")]
BERRY_STEP, BERRY_COST, BERRY_COUNT = 3000, 100, 5
BERRIES = ["OCCA_BERRY", "PASSHO_BERRY", "WACAN_BERRY", "RINDO_BERRY", "YACHE_BERRY", "CHOPLE_BERRY", "KEBIA_BERRY",
           "SHUCA_BERRY", "COBA_BERRY", "PAYAPA_BERRY", "TANGA_BERRY", "CHARTI_BERRY", "KASIB_BERRY", "HABAN_BERRY",
           "COLBUR_BERRY", "BABIRI_BERRY", "CHILAN_BERRY"]
MAX_PARCELS = 5
AMOUNTS = (100, 1000, 10000, 100000)


def _f(story):
    return story.story_flags


def savings(story):
    return int(_f(story).get("mom_savings", 0) or 0)


def _name(key):
    from src.world import hms
    return hms.item_name(key)


def money(n):
    return f"${int(n):,}"


def saving(game, amount=1):
    """A battle's prize share goes to Mom now: saving is on, you're in her reach and she has room."""
    story = game.story_manager
    return (amount > 0 and bool(_f(story).get("mom_saving")) and str(story.get_current_region()).upper() in REGIONS
            and savings(story) < CAP)


def on_prize(game, amount):
    """A trainer battle's prize just landed in your wallet: Mom takes her quarter, then perhaps goes shopping. The $ sent."""
    story = game.story_manager
    if not saving(game, amount):
        return 0
    share = min(max(1, int(amount) // 4), CAP - savings(story), story.money)
    if share <= 0:
        return 0
    story.money -= share
    _f(story)["mom_savings"] = savings(story) + share
    shop(story)
    return share


def _parcel(story, item, n):
    f = _f(story)
    f.setdefault("mom_parcels", []).append([item, n])
    f.setdefault("mom_calls", []).append(item)


def shop(story, rng=random):
    """After a deposit from a battle: one once-only item whose mark is reached, else Berries at the next $3,000 mark."""
    f = _f(story)
    parcels = f.setdefault("mom_parcels", [])
    done = f.setdefault("mom_bought", [])
    have = savings(story)
    mark = int(f.get("mom_berry_mark", BERRY_STEP) or BERRY_STEP)
    passed = have >= mark
    if passed:
        f["mom_berry_mark"] = (have // BERRY_STEP + 1) * BERRY_STEP   # (the mark only rises: a missed one stays missed)
    if len(parcels) >= MAX_PARCELS:
        return None
    for i, (trigger, cost, item) in enumerate(ONCE):
        if i not in done and have >= trigger and have >= cost:
            done.append(i)
            f["mom_savings"] = have - cost
            _parcel(story, item, 1)
            return item
    if passed and have >= BERRY_COST:
        berry = rng.choice(BERRIES)
        f["mom_savings"] = have - BERRY_COST
        _parcel(story, berry, BERRY_COUNT)
        return berry
    return None


def call_lines(story):
    """Mom rings about something she bought (once a purchase): lines, or []."""
    calls = _f(story).get("mom_calls") or []
    if not calls:
        return []
    item = calls.pop(0)
    what = f"some {_name(item)}s" if item in BERRIES else f"a {_name(item)}"
    return ["Ring, ring! It's Mom!",
            f"Mom: Hi, honey! I spotted {what} while I was shopping, so I bought it with your savings. Sorry!",
            "Mom: I've sent it on. The deliveryman at any Poke Mart will have it for you!"]


def deliver(story):
    """At a Poke Mart in Mom's reach: the deliveryman hands over every waiting parcel. Lines, or []."""
    if str(story.get_current_region()).upper() not in REGIONS:
        return []
    parcels = _f(story).get("mom_parcels") or []
    if not parcels:
        return []
    out = ["Deliveryman: Ah, there you are! Your mom asked me to bring you this."]
    for item, n in parcels:
        story.add_item(item, n)
        out.append(f"You received {_name(item)}" + (f" x{n}!" if n > 1 else "!"))
    _f(story)["mom_parcels"] = []
    return out


# ---- Mom, at home ------------------------------------------------------------------------------------------------------

def is_johto_mom(state):
    story = state.game.story_manager
    return "NEW_BARK" in str(getattr(state, "area_key", "")) and story.inventory.get("POKEGEAR", 0) > 0


def visit(state, then):
    """Talking to Mom at home: the first time, she offers to save; after that, 'is this about your money?'."""
    from src.states.systems.pick_list import PickListState
    game, story = state.game, state.game.story_manager
    f = _f(story)
    if not f.get("mom_asked"):
        def first(v):
            f["mom_asked"] = True
            f["mom_saving"] = v == "yes"
            f.setdefault("mom_savings", 0)
            game.data.save()
            state.show_message(["Mom: Leave it to me! I'll put some of every prize away. Money matters on a long trip!"]
                               if v == "yes" else ["Mom: All right. Come and see me if you change your mind!"], callback=then)
        state.show_message(["Mom: I want to help with your journey too. I know! Shall I save some of your prize money for you?"],
                           callback=lambda: game.change_state(PickListState(game, state, "SAVE YOUR MONEY WITH MOM?",
                                                                            [("YES, PLEASE", "yes"), ("NO THANKS", "no")], first)))
        return
    menu(state, then)


def menu(state, then):
    from src.states.systems.pick_list import PickListState
    game, story = state.game, state.game.story_manager
    f = _f(story)
    on = bool(f.get("mom_saving"))
    rows = [("SAVE MONEY", "save"), ("TAKE OUT MONEY", "take"),
            ("STOP SAVING PRIZES" if on else "SAVE PRIZE MONEY", "toggle")]

    def picked(v):
        if v is None:
            return then()
        if v == "toggle":
            f["mom_saving"] = not on
            game.data.save()
            return state.show_message(["Mom: OK! I'll save some of every prize for you." if not on else
                                       "Mom: All right, I'll stop. The money I have stays safe here!"], callback=then)
        _amount(state, v, then)

    title = f"MOM'S SAVINGS: {money(savings(story))}"
    game.change_state(PickListState(game, state, title, rows, picked))


def _amount(state, how, then):
    from src.states.systems.pick_list import PickListState
    game, story = state.game, state.game.story_manager
    f = _f(story)
    have, held = savings(story), int(story.money)
    room = held if how == "save" else have
    if how == "save":
        room = min(room, CAP - have)
        if have >= CAP:
            return state.show_message(["Mom: I've saved so much, I can't fit in any more!"], callback=then)
        if room <= 0:
            return state.show_message(["Mom: Oh! You don't have any money to save. Spend it wisely, OK?"], callback=then)
    elif room <= 0:
        return state.show_message(["Mom: Oh! There's nothing saved yet."], callback=then)
    rows = [(money(a), a) for a in AMOUNTS if a < room] + [(f"ALL ({money(room)})", room)]

    def picked(n):
        if not n:
            return then()
        if how == "save":
            story.money -= n
            f["mom_savings"] = have + n
            mark = int(f.get("mom_berry_mark", BERRY_STEP) or BERRY_STEP)   # (a mark passed by saving it yourself:
            if have + n >= mark:                                             #  no Berries for that one, HGSS)
                f["mom_berry_mark"] = ((have + n) // BERRY_STEP + 1) * BERRY_STEP
            line = f"Mom: {money(n)} - it's safe with me. Take care of yourself!"
        else:
            story.money += n
            f["mom_savings"] = have - n
            line = f"Mom: Here's {money(n)}. Don't spend it on silly things, OK?"
        game.data.save()
        state.show_message([line], callback=then)

    game.change_state(PickListState(game, state, "HOW MUCH TO SAVE?" if how == "save" else "HOW MUCH TO TAKE OUT?", rows, picked))
