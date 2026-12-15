"""Alola's side content conditions (Alola batch 16, 12-01; the region hook "world:alola_side:<arg>").
    surf_top        a Mantine Surf course scored 3,000 or more (the Surf Spot's scoreboard: its Comet Shard)
    stickers_<n>    n or more Totem Stickers in the Bag (Samson Oak's Totem-sized Pokemon)
    cells_<n>       n or more Zygarde Cells (Cores count as one) in the Bag (the Zygarde Cube's Zygarde)
"""
SURF_TOP = 3000


def _count(story, *items):
    inv = getattr(story, "inventory", {}) or {}
    return sum(int(inv.get(i, 0) or 0) for i in items)


def condition(story, arg):
    flags = story.story_flags
    if arg == "surf_top":
        return any(int(flags.get("mantine_surf_best_%d" % n, 0) or 0) >= SURF_TOP for n in (1, 2, 3, 4))
    if arg.startswith("stickers_"):
        return _count(story, "TOTEM_STICKER") >= int(arg[9:])
    if arg.startswith("cells_"):
        return _count(story, "ZYGARDE_CELL", "ZYGARDE_CORE") >= int(arg[6:])
    return bool(condition_b19(story, arg))   # (batch 19: the buyer, a cleared area)


# Route 3's pile of Berries by the Berry tree (12-01, ROADMAP_ALOLA 18b; USUM part 4, in our words): once a day you pick
# a Berry from it - and a Crabrawler that was guarding it jumps out (USUM's "Berry pile" encounter: 100%). The first pick
# ever is the big pile's Lum Berry. {"world": "alola_side", "berry_pile": {"key": flag, "crab": [id, lo, hi]}}
# A pile's own Berries (batch 19: Poni Wilds' three trees, USUM's lists): "berries": [...], "first": the big pile's Berry.
PILE_BERRIES = ["ORAN_BERRY", "SITRUS_BERRY", "PECHA_BERRY", "ASPEAR_BERRY", "PERSIM_BERRY"]


def event(state, ev, lines, show):
    import datetime
    import random
    game = state.game
    story = game.story_manager
    for _k, _fn in B19.items():   # (batch 19's keys, below)
        if ev.get(_k):
            return _fn(state, ev, lines, show)
    pile = ev.get("berry_pile")
    if not pile:
        return show(list(lines or ["..."]))
    today = datetime.date.today().isoformat()
    key = pile.get("key", "al_berry_pile")
    if story.story_flags.get(key) == today:
        return show(["(The pile has been picked over. More Berries will fall by tomorrow.)"])
    first = not story.story_flags.get(key + "_ever")
    story.story_flags[key] = today
    story.story_flags[key + "_ever"] = True
    berry = pile.get("first", "LUM_BERRY") if first else random.choice(pile.get("berries") or PILE_BERRIES)
    story.add_item(berry, 1) if hasattr(story, "add_item") else story.inventory.__setitem__(berry, story.inventory.get(berry, 0) + 1)
    said = list(lines or []) + ["{player_name} found a %s in the pile!" % berry.replace("_", " ").title(),
                                "(Something in the pile moves... A Crabrawler leaps out!)"]
    from src.states.overworld.common import _resolve_lines
    from src.world import kalos_story
    sid, lo, hi = pile.get("crab", [739, 10, 13])
    return kalos_story._wild(state, {"wild": [[sid, 100, lo, hi]]}, _resolve_lines(game, said), show)


# ---------------------------------------------------------------------------------------- batch 19 (12-01, the world side)
# USUM's map-side extras (ROADMAP_ALOLA 19; Bulbapedia's USUM walkthrough, in our words). Each an "alola_side" event key:
#   wild_flag      {"id", "level", "flag", "nature"?}: a wild Pokemon met on the map, its flag set once it's beaten or
#                  caught (the Ditto Five: each one a Ditto in disguise, Lv. 29).
#   buyer          {"key", "items", "price"}: Paniola's old man by the Center - one item he wants today, bought once for the
#                  price; then he's gone till tomorrow (condition "buyer_here").
#   daily_berry    {"key", "berries"}: the Thrifty Megamart's free sample, a random Berry once a day.
#   fossil_shop    {"key", "sun", "moon", "price"}: Olivia's shop's Fossil seller - one of each, by the side you picked.
#   fossil_restore {"level"}: Route 8's Fossil Restoration Center - a Fossil from the Bag brought back to life.
# Conditions: "buyer_here"; "cleared:<AREA>" every trainer in the area's pool beaten (Black Belt Greg's battle);
# "has_mon:<species>[:<form>]" one with you of that species (any form, or only that form: "has_mon:26:alolan" - the
# Z-Crystal collectors who want to see one).
FOSSIL_MONS = {"HELIX_FOSSIL": 138, "DOME_FOSSIL": 140, "ROOT_FOSSIL": 345, "CLAW_FOSSIL": 347, "SKULL_FOSSIL": 408,
               "ARMOR_FOSSIL": 410, "COVER_FOSSIL": 564, "PLUME_FOSSIL": 566, "JAW_FOSSIL": 696, "SAIL_FOSSIL": 698}


def _today():
    import datetime
    return datetime.date.today().isoformat()


def _label(item):
    from src.pokemon import forms
    return forms.item_label(item)


def buyer_wants(key, items):
    """Today's item the buyer asks for (the same all day)."""
    import random
    return random.Random("%s@%s" % (key, _today())).choice(list(items))


def condition_b19(story, arg):
    if arg == "buyer_here":
        return story.story_flags.get("al_paniola_buyer") != _today()
    if arg.startswith("cleared:"):
        area = arg[8:]
        pool = (story.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area) or {}).get("trainer_pool") or []
        return bool(pool) and len(story.defeated_trainers.get(area, set())) >= len(pool)
    if arg.startswith("has_mon:"):
        from src.pokemon import zpower
        want = arg[8:].split(":")
        for p in story.player_team:
            if p is None or getattr(p, "is_egg", False):
                continue
            meta, form = zpower._species_form(p)
            if meta == int(want[0]) and (len(want) < 2 or form == want[1]):
                return True
        return False
    return None


def _wild_flag(state, ev, lines, show):
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    game = state.game
    w = ev["wild_flag"]
    mon = Pokemon(game.loader.fetch_specific(int(w["id"])), game.assets, size_mult=3.125)
    mon.level = int(w.get("level", 29))
    if w.get("nature"):
        from src.pokemon import natures
        natures.set_nature(mon, w["nature"])
    mon.current_hp = mon.get_max_hp()

    class OneOnOne(WildBattleState):   # (a story Pokemon, one on one: never the S.O.S. field - S10's hook is for
        pass                           #  WildBattleState itself; its flag is the plain battle's win / catch, gap G9)

    def go():
        battle = OneOnOne(game, mon, game.story_manager.current_area_key)
        battle.victory_flag = w["flag"]   # (set once it's beaten or caught: battle.py's boss win / catch)
        if hasattr(state, "_play_data"):
            battle.play_state_data = state._play_data()
        else:
            battle.back_to_town = True
        game.change_state(battle)
    _say_then(state, list(lines or []), go)


def _buyer(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    b = ev["buyer"]
    want, price = buyer_wants(b.get("key", "al_paniola_buyer"), b["items"]), int(b.get("price", 5000))
    ask = list(lines or []) + ["Old man: Today I'm after a %s. I'll pay $%s for one. Will you sell?" % (_label(want), format(price, ","))]

    def picked(k):
        if k != "yes":
            story.story_flags["al_paniola_buyer"] = _today()
            return show(["Old man: Ah, well. Maybe another day, then."])
        if story.inventory.get(want, 0) <= 0:
            return show(["Old man: You don't have one? Never mind - I'll ask again later."])
        story.inventory[want] -= 1
        story.money = getattr(story, "money", 0) + price
        story.story_flags["al_paniola_buyer"] = _today()
        show(["You handed over the %s and received $%s!" % (_label(want).upper(), format(price, ",")),
              "Old man: Splendid! That's my shopping done for today."])
    _say_then(state, ask, lambda: game.change_state(PickListState(game, state, "SELL?", [("YES", "yes"), ("NO", "no")], picked)))


def _daily_berry(state, ev, lines, show):
    import random
    story = state.game.story_manager
    d = ev["daily_berry"]
    key = d.get("key", "al_megamart_berry")
    if story.story_flags.get(key) == _today():
        return show(["Shopkeeper: One free sample a day! Come back tomorrow."])
    story.story_flags[key] = _today()
    berry = random.choice(list(d["berries"]))
    story.inventory[berry] = story.inventory.get(berry, 0) + 1
    show(list(lines or []) + ["%s received a %s!" % (getattr(state.game, "player_name", "You"), _label(berry))])


def _fossil_shop(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    f = ev["fossil_shop"]
    side = "sun" if story.special_condition("world:alola_story:version_sun") else "moon"
    key, price = f.get("key", "al_konikoni_fossil"), int(f.get("price", 7000))
    left = [x for x in f[side] if not story.story_flags.get("%s_%s" % (key, x))]
    if not left:
        return show(["Clerk: You've one of every Fossil we stock. Take good care of them!"])

    def picked(item):
        if not item:
            return show(["Clerk: Come back any time."])
        if getattr(story, "money", 0) < price:
            return show(["Clerk: That's $%s, I'm afraid - you're a little short." % format(price, ",")])
        story.money -= price
        story.story_flags["%s_%s" % (key, item)] = True
        story.inventory[item] = story.inventory.get(item, 0) + 1
        show(["%s bought the %s for $%s!" % (getattr(game, "player_name", "You"), _label(item), format(price, ",")),
              "Clerk: The Fossil Restoration Center on Route 8 can bring it back to life."])
    rows = [(_label(x).upper(), x) for x in left]
    _say_then(state, list(lines or []), lambda: game.change_state(PickListState(game, state, "$%s EACH" % format(price, ","), rows, picked)))


def _fossil_restore(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import story_events
    game = state.game
    story = game.story_manager
    have = [x for x in FOSSIL_MONS if story.inventory.get(x, 0) > 0]
    if not have:
        return show(list(lines or []) + ["Breeder: Bring me a Fossil and I'll bring the Pokemon inside it back to life!"])

    def picked(item):
        if not item:
            return show(["Breeder: Whenever you're ready!"])
        story.inventory[item] -= 1
        said = story_events.gift_pokemon(game, FOSSIL_MONS[item], int(ev["fossil_restore"].get("level", 15)))
        show(["Breeder: The %s... Here goes! Whirr, whirr..." % _label(item), "It came back to life!", said])
    rows = [(_label(x).upper(), x) for x in have]
    _say_then(state, list(lines or []) + ["Breeder: Which Fossil shall I restore?"],
              lambda: game.change_state(PickListState(game, state, "RESTORE", rows, picked)))


B19 = {"wild_flag": _wild_flag, "buyer": _buyer, "daily_berry": _daily_berry, "fossil_shop": _fossil_shop,
       "fossil_restore": _fossil_restore, "memory": None, "memory_panel": None}


# ------------------------------------------------------------------------- after closing (12-01, ROADMAP_ALOLA A2)
# Rainbow Rocket's castle, the East Wing's memory rooms (USUM: press the button in the middle and the floor lights a run of
# coloured panels; step on them in that order - a wrong one and you start over, and the button makes a new run). Here
# you press the panels (people on the map) instead of stepping on them.
#   memory        {"key", "n", "flag"}: the button: a new run of n colours, shown; the flag is set once it's done
#   memory_panel  {"key", "colour", "flag"}: one panel: right - the next in the run; the last one sets the flag
MEMORY_COLOURS = ["RED", "BLUE", "GREEN", "YELLOW"]


def _memory(state, ev, lines, show):
    import random
    story = state.game.story_manager
    m = ev["memory"]
    if story.story_flags.get(m["flag"]):
        return show(["(The panels stay lit. The way on is open.)"])
    run = [random.choice(MEMORY_COLOURS) for _ in range(int(m.get("n", 4)))]
    story.story_flags[m["key"]] = run
    story.story_flags[m["key"] + "_at"] = 0
    return show(list(lines or []) + ["(You press the button. The floor panels light up one by one...)",
                                     "(" + ", ".join(c.title() for c in run) + ".)",
                                     "(Now press the panels in that order!)"])


def _memory_panel(state, ev, lines, show):
    story = state.game.story_manager
    p = ev["memory_panel"]
    flags = story.story_flags
    if flags.get(p["flag"]):
        return show(["(The %s panel glows softly.)" % p["colour"].lower()])
    run = flags.get(p["key"]) or []
    at = int(flags.get(p["key"] + "_at") or 0)
    if not run:
        return show(["(A %s floor panel. Nothing happens - press the button in the middle of the room first.)" % p["colour"].lower()])
    if run[at] != p["colour"]:
        flags[p["key"]] = []
        flags[p["key"] + "_at"] = 0
        return show(["(Bzzt! The panels go dark. Wrong order - press the button to try again.)"])
    at += 1
    flags[p["key"] + "_at"] = at
    if at >= len(run):
        flags[p["flag"]] = True
        return show(["(Ding! Every panel lights up at once - the gate ahead slides open!)"])
    return show(["(The %s panel lights up. %d more.)" % (p["colour"].lower(), len(run) - at)])


B19["memory"] = _memory
B19["memory_panel"] = _memory_panel

# The North-east Wing's Meowth statues (USUM: one sees you, you're back at the room's start; push the button on its back
# and it turns). statue_turn {"key"}: a quarter turn each press - its "turn" flags <key>_1 / _2 / _3 (npc.py) say which way.
def _statue_turn(state, ev, lines, show):
    flags = state.game.story_manager.story_flags
    k = ev["statue_turn"]["key"]
    n = (int(flags.get(k) or 0) + 1) % 4
    flags[k] = n
    for i in (1, 2, 3):
        flags["%s_%d" % (k, i)] = (n == i)
    return show(list(lines or []) + ["(You press the button on the statue's back. Clunk - it turns.)"])


B19["statue_turn"] = _statue_turn

# After Rainbow Rocket's castle: the Janitor outside the mansion gives each castle item you missed (janitor_items
# {"items": [[its ball's flag, item], ...]}), setting the balls' flags so they're gone from the castle too.
def _janitor_items(state, ev, lines, show):
    story = state.game.story_manager
    got = []
    for flag, item in ev["janitor_items"]["items"]:
        if story.story_flags.get(flag):
            continue
        story.story_flags[flag] = True
        story.add_item(item, 1) if hasattr(story, "add_item") else story.inventory.__setitem__(item, story.inventory.get(item, 0) + 1)
        got.append(_label(item))
    if not got:
        return show(list(lines or []) + ["Janitor: ...But it looks like you'd already found the lot. Good eye!"])
    return show(list(lines or []) + ["Janitor: These must be yours, then - take them!",
                                     "(You got: %s.)" % ", ".join(got)])


B19["janitor_items"] = _janitor_items

# The Aether Base's Reassembly Unit (Ultra Sun / Ultra Moon: no Cells on the maps - Dexio's Cube starts with 40 and a 10%
# Zygarde; more come from splitting Zygarde, the ones caught in Resolution Cave). zygarde_split {}: the last Zygarde in
# your party that isn't the Power Construct one (6002) comes apart into its Cells - 10% Forme 10, 50% Forme 50.
ZYGARDE_CELLS = {6001: 10, 718: 50}


def _zygarde_split(state, ev, lines, show):
    story = state.game.story_manager
    party = story.player_team
    left = [p for p in party if p is not None]
    i = next((k for k in range(len(party) - 1, -1, -1)
              if party[k] is not None and int(getattr(party[k], "id", 0) or 0) in ZYGARDE_CELLS), None)
    if i is None:
        return show(list(lines or []) + ["Scientist: Bring a Zygarde in your party - not the Complete one - and the Unit "
                                         "can break it down into Cells for your Cube."])
    if len(left) <= 1:
        return show(["Scientist: That Zygarde is the only Pokemon with you. Bring another along first!"])
    p = party.pop(i)
    n = ZYGARDE_CELLS[int(p.id)]
    story.add_item("ZYGARDE_CELL", n) if hasattr(story, "add_item") else story.inventory.__setitem__(
        "ZYGARDE_CELL", story.inventory.get("ZYGARDE_CELL", 0) + n)
    return show(list(lines or []) + ["(The Reassembly Unit hums... %s comes apart into %d Zygarde Cells!)" % (p.display_name, n),
                                     "(The Cells flow into your Zygarde Cube.)"])


B19["zygarde_split"] = _zygarde_split


# Hau'oli's traveller, for a Greninja he gave before 12-12 (its set Ability wasn't in the game's data, so it came with
# Torrent or Protean). bond {"flag"}: the first Greninja in your party without it gets Battle Bond, once.
def _bond(state, ev, lines, show):
    from src.pokemon import abilities as ablib
    story = state.game.story_manager
    mon = next((p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)
                and int(getattr(p, "id", 0) or 0) == 658 and ablib.ability(state.game, p) != "BATTLEBOND"), None)
    if mon is None:
        return show(["Traveller: Look after Greninja for me! Bring it by some time - I never showed you what your bond can do."])
    mon.ability_slot = ablib.SPECIAL_SLOT
    story.story_flags[ev["bond"]["flag"]] = True
    return show(["Traveller: There's my old partner! Look how it watches you... Its bond with you has woken up.",
                 f"{mon.display_name}'s Ability became Battle Bond!",
                 "Traveller: Knock out a foe with it, and you'll see!"])


B19["bond"] = _bond
