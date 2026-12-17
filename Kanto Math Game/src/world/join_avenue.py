"""Join Avenue (Black 2 / White 2; batch 3b, 11-21, Jordan: "Black 2's offline rules"): you manage a new shopping street.

As in the game without other players: a few visitors come each day (3 here), each with a dream, one of the shop kinds.
Invite a visitor to open their shop on a free lot (8 lots). Recommend a shop to a visitor: if it's the kind they like,
the shop and the avenue grow more popular; if not, they leave. A shop's rank (1-10) comes from its popularity and opens
more of its goods; the avenue's rank (1-100) from all of it, with rewards on the way. The Nursery can only open after
the Hall of Fame, at avenue rank 15 or more. Everything is kept in the story flag "join_avenue".

Hooks: common._run_story_event hands {"join_avenue": "owner" | "assistant" | "visitor" | "shop", ...} events here.
The map (dev/builders/town_maps/unova.py JOIN_AVENUE) stands 3 visitor spots and 8 shopkeepers (one a lot)."""
import datetime
import random

LOTS = 8
VISITORS_A_DAY = 3
KINDS = {   # kind: (shop name, the dream, goods by shop rank: rank 1 first, each rank adds the next items)
    "market": ("Market", "I'd love to sell things that make Trainers' journeys easier!",
               ["POTION", "ANTIDOTE", "PARALYZE_HEAL", "SUPER_POTION", "FULL_HEAL", "HYPER_POTION", "REVIVE", "MAX_POTION",
                "FULL_RESTORE", "MAX_REVIVE"]),
    "florist": ("Flower Shop", "I want to grow lovely Berries and share them with everyone!",
                ["ORAN_BERRY", "PECHA_BERRY", "CHERI_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "CHESTO_BERRY", "PERSIM_BERRY",
                 "LUM_BERRY", "SITRUS_BERRY", "LEPPA_BERRY"]),
    "cafe": ("Cafe", "I want to cook delicious meals that make Pokemon happy!",
             ["BERRY_JUICE", "FRESH_WATER", "SODA_POP", "LEMONADE", "MOOMOO_MILK", "LAVA_COOKIE", "CASTELIACONE", "OLD_GATEAU",
              "RAGE_CANDY_BAR", "RARE_CANDY"]),
    "dojo": ("Dojo", "I want to train other people's Pokemon and make them strong!",
             ["HEALTH_WING", "MUSCLE_WING", "RESIST_WING", "GENIUS_WING", "CLEVER_WING", "SWIFT_WING", "PROTEIN", "IRON",
              "CARBOS", "HP_UP"]),
    "antique": ("Antique Shop", "I want to collect rare things and surprise everyone!",   # (goods: ANTIQUE below - these only for the old Mart list)
                ["RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD", "FIRE_STONE", "WATER_STONE", "THUNDER_STONE",
                 "LEAF_STONE", "MOON_STONE", "SUN_STONE"]),
    "raffle": ("Raffle Shop", "I want to run a raffle where anyone can win something great!",   # (sells nothing: RAFFLE)
               ["POKE_BALLS", "GREAT_BALL", "NET_BALL", "DUSK_BALL", "QUICK_BALL", "TIMER_BALL", "HEAL_BALL", "ULTRA_BALL",
                "REPEAT_BALL", "LUXURY_BALL"]),
    "salon": ("Beauty Salon", "I want to groom Pokemon until they shine!",   # (sells nothing: SALON)
              ["SHOAL_SALT", "SHOAL_SHELL", "HEART_SCALE", "PEARL", "BIG_PEARL", "STARDUST", "STAR_PIECE", "NUGGET",
               "PEARL_STRING", "COMET_SHARD"]),
    "nursery": ("Nursery", "I want to look after Eggs and help them hatch!",
                ["EVERSTONE", "DESTINY_KNOT", "POWER_WEIGHT", "POWER_BRACER", "POWER_BELT", "POWER_LENS", "POWER_BAND",
                 "POWER_ANKLET", "LAX_INCENSE", "FULL_INCENSE"]),   # (11-24: Black 2's Nursery sells no charms: breeding incenses)
}
# The Antique Shop (11-30, B2W2's own - Bulbapedia's Join Avenue table): it sells unidentified things, and its owner appraises
# what you buy into a Hard Stone or a surprise item. (min shop rank, name, price, contents for every owner, contents by the
# owner's variation A-D). Rocks hold the Fossils (the Cover and Plume Fossils: variations C and D), Boxes the evolution items,
# Stones the evolution stones. The Rocks' and Stones' two variation lists are shared A / B and C / D (the page lists two).
_ROCK = (["HARD_STONE", "FLOAT_STONE", "EVERSTONE", "RARE_BONE"],
         {"A": ["HELIX_FOSSIL", "ROOT_FOSSIL", "ARMOR_FOSSIL", "OLD_AMBER", "ROCK_GEM"],
          "B": ["HELIX_FOSSIL", "ROOT_FOSSIL", "ARMOR_FOSSIL", "OLD_AMBER", "ROCK_GEM"],
          "C": ["DOME_FOSSIL", "CLAW_FOSSIL", "SKULL_FOSSIL", "COVER_FOSSIL", "PLUME_FOSSIL"],
          "D": ["DOME_FOSSIL", "CLAW_FOSSIL", "SKULL_FOSSIL", "COVER_FOSSIL", "PLUME_FOSSIL"]})
_BOX = (["HARD_STONE", "TINY_MUSHROOM", "BIG_MUSHROOM", "HEART_SCALE", "PEARL", "BIG_PEARL", "SACRED_ASH"],
        {"A": ["MAGMARIZER", "PROTECTOR", "REAPER_CLOTH"], "B": ["KINGS_ROCK", "DEEP_SEA_SCALE", "DEEP_SEA_TOOTH"],
         "C": ["ELECTIRIZER", "PRISM_SCALE", "DUBIOUS_DISC"], "D": ["METAL_COAT", "DRAGON_SCALE", "UPGRADE"]})
_STONE = (["HARD_STONE", "FLOAT_STONE", "EVERSTONE"],
          {"A": ["WATER_STONE", "THUNDER_STONE", "MOON_STONE", "DUSK_STONE", "DAWN_STONE"],
           "B": ["WATER_STONE", "THUNDER_STONE", "MOON_STONE", "DUSK_STONE", "DAWN_STONE"],
           "C": ["FIRE_STONE", "LEAF_STONE", "SUN_STONE", "SHINY_STONE", "ODD_KEYSTONE"],
           "D": ["FIRE_STONE", "LEAF_STONE", "SUN_STONE", "SHINY_STONE", "ODD_KEYSTONE"]})
_CHUNK = (["HARD_STONE", "RED_SHARD", "GREEN_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "NUGGET",
           "BIG_NUGGET"], {})
ANTIQUE = [(1, "Chunk C Rank", 500, _CHUNK), (3, "Chunk B Rank", 750, _CHUNK), (6, "Chunk A Rank", 1500, _CHUNK),
           (9, "Chunk S Rank", 2000, _CHUNK),
           (3, "Jagged Rock", 300, _ROCK), (7, "Rugged Rock", 400, _ROCK), (8, "Rough Rock", 500, _ROCK), (10, "Polished Rock", 600, _ROCK),
           (1, "Super Big Box", 350, _BOX), (4, "Big Box", 450, _BOX), (7, "Ordinary Box", 650, _BOX), (10, "Small Box", 750, _BOX),
           (2, "Dirty Stone", 200, _STONE), (5, "Black Stone", 300, _STONE), (8, "Dingy Stone", 400, _STONE), (10, "Dusty Stone", 500, _STONE)]


# The Raffle Shop (12-13, Jordan: as B2W2's - Bulbapedia's Join Avenue prize table): a free raffle once a day, its prize
# drawn by the shop's rank (chances in %, ranks 1-10). It sells nothing.
RAFFLE = [("MASTER_BALL", [0.0061, 0.0122, 0.0153, 0.0305, 0.061, 0.0916, 0.1221, 0.1526, 0.1831, 0.2136]),
          ("RARE_CANDY", [0.15, 0.31, 0.61, 0.92, 1.22, 1.53, 2.29, 3.05, 3.81, 4.58]),
          ("PP_MAX", [1.22, 1.37, 1.53, 1.68, 1.83, 2.44, 3.05, 3.66, 4.27, 4.88]),
          ("PP_UP", [1.83, 2.14, 2.44, 2.75, 3.36, 3.97, 4.27, 4.58, 4.88, 5.19]),
          ("MAX_REVIVE", [2.14, 2.44, 2.75, 3.05, 3.36, 3.66, 3.97, 4.27, 4.58, 5.49]),
          ("MAX_ELIXIR", [2.44, 2.75, 3.05, 3.36, 3.66, 3.97, 4.27, 4.58, 4.88, 5.8]),
          ("MAX_ETHER", [3.97, 4.27, 4.58, 4.88, 5.19, 5.49, 5.8, 6.1, 6.41, 6.71]),
          ("ULTRA_BALL", [6.1, 7.63, 9.16, 10.68, 12.21, 13.73, 15.26, 16.78, 18.31, 19.84]),
          ("FULL_HEAL", [9.16, 12.21, 15.26, 18.31, 21.36, 24.41, 27.47, 30.52, 33.57, 36.62]),
          ("BERRY_JUICE", [72.99, 66.88, 60.62, 54.35, 47.75, 40.7, 33.5, 26.3, 19.1, 10.67])]


def raffle_draw(rank_, rng=random):
    """The day's prize at a shop of this rank."""
    weights = [w[max(1, min(10, rank_)) - 1] for _i, w in RAFFLE]
    return rng.choices([i for i, _w in RAFFLE], weights=weights)[0]


# The Beauty Salon (12-13, as B2W2's - Bulbapedia's services table): grooming that raises a Pokemon's friendship, the
# Makeups also lowering one stat's effort values (by 50, 100 or 255). (service, stat, EVs off, friendship, price, the
# shop rank it needs for owner variation A, for B). The page's cut and Makeup 2 / 3 rows don't say which owners offer them:
# both do here. A Pokemon at full friendship is turned away, as in the game. Owners C / D are A / B (the page has two).
_STATS = [("Slender", "HP"), ("Calm", "ATTACK"), ("Gentle", "DEFENSE"), ("Mellow", "SPATK"), ("Warm", "SPDEF"), ("Slow", "SPEED")]
SALON = ([("Brushing", None, 0, 10, 1000, 1, 1), ("Shampoo", None, 0, 20, 1500, 1, 1), ("Smile Cut", None, 0, 30, 2000, 1, 1),
          ("Beauty Cut", None, 0, 40, 2500, 2, 2), ("Royal Cut", None, 0, 50, 3000, 2, 2)]
         + [(f"{n} Makeup", st, 50, 10, 4000, a, b) for (n, st), a, b in zip(_STATS, (1, 3, 4, 5, 6, 7), (7, 6, 5, 4, 3, 1))]
         + [(f"{n} Makeup 2", st, 100, 20, 8000, r, r) for (n, st), r in zip(_STATS, (9, 8, 8, 9, 8, 8))]
         + [(f"{n} Makeup 3", st, 255, 30, 20000, 10, 10) for n, st in _STATS])


def salon_menu(lot):
    """The services this owner's salon offers at its rank."""
    r, ab = shop_rank(lot), (0 if variant(lot) in "AC" else 1)
    return [s for s in SALON if r >= s[5 + ab]]


def groom(mon, service):
    """A service on a Pokemon: friendship up (to 255), the Makeup's stat EVs down. False at full friendship (turned away)."""
    if int(getattr(mon, "friendship", 0) or 0) >= 255:
        return False
    _n, stat, off, up = service[:4]
    mon.friendship = min(255, int(getattr(mon, "friendship", 0) or 0) + up)
    if stat:
        evs = dict(getattr(mon, "evs", None) or {})
        evs[stat] = max(0, int(evs.get(stat, 0) or 0) - off)
        mon.evs = evs
        if hasattr(mon, "recalc_stats"):
            mon.recalc_stats()
    return True


def variant(lot):
    """The owner's variation (A-D), fixed by their name (B2W2: each owner's shop finds its own kind of surprise)."""
    return "ABCD"[sum(map(ord, str(lot.get("owner", "")))) % 4]


def appraise(lot, which, rng=random):
    """What the owner finds in it: a Hard Stone or a surprise item, from every owner's list and theirs."""
    _r, _n, _p, (common, by) = which
    return rng.choice(list(common) + list(by.get(variant(lot), [])))


def antique_stock(lot):
    return [a for a in ANTIQUE if a[0] <= shop_rank(lot)]


NAMES = ["Kirk", "Rosa", "Dean", "Amira", "Lewis", "Pia", "Omar", "Celia", "Hank", "Mina", "Theo", "Lila", "Ravi", "Noor",
         "Bram", "Iris", "Jude", "Vera", "Otto", "Sana"]
REWARDS = {2: "POTION", 3: "GREAT_BALL", 5: "HYPER_POTION", 8: "RARE_CANDY", 10: "NUGGET", 15: "PP_UP", 20: "MASTER_BALL",
           30: "PP_MAX", 50: "BIG_NUGGET", 100: "COMET_SHARD"}


def _today():
    return datetime.date.today()


def data(story):
    d = story.story_flags.get("join_avenue")
    if not isinstance(d, dict):
        d = {"pop": 0, "lots": [None] * LOTS, "day": None, "visitors": [], "rewarded": []}
        story.story_flags["join_avenue"] = d
    return d


def rank(d):
    return max(1, min(100, 1 + int(d.get("pop", 0)) // 20))


def shop_rank(lot):
    return max(1, min(10, 1 + int(lot.get("pop", 0)) // 30))


def kinds_open(story, d):
    """The shop kinds a visitor may dream of now (the Nursery: after the Hall of Fame, at rank 15)."""
    ks = [k for k in KINDS if k != "nursery"]
    if story.story_flags.get("beat_unova_champion") and rank(d) >= 15:
        ks.append("nursery")
    return ks


def visitors(story):
    """Today's visitors [{name, dream, likes, done}], rolled once a day."""
    d = data(story)
    today = _today().isoformat()
    if d.get("day") != today:
        rng = random.Random("join_avenue@" + today)
        ks = kinds_open(story, d)
        d["day"] = today
        d["visitors"] = [{"name": rng.choice(NAMES), "dream": rng.choice(ks), "likes": rng.choice(ks), "done": False}
                         for _ in range(VISITORS_A_DAY)]
    return d["visitors"]


LOOKS = {"market": "b2_c52.png", "florist": "b2_c22.png", "cafe": "b2_c65.png", "dojo": "b2_c46.png", "antique": "b2_c44.png",
         "raffle": "b2_c58.png", "salon": "b2_c96.png", "nursery": "b2_c33.png"}   # (Black 2 townsfolk matching each dream)


# Black 2's own storefronts (zone 490's pack, models 189-212: three a kind, bigger as the shop's rank grows), stood in
# each lot's alcove (5 x 7 tiles) by the live 3D view (kanto_handoff/unova_map_tools/props3d.py -> prop_490_<model>.npz)
STOREFRONT = {"market": 189, "cafe": 192, "florist": 195, "antique": 198, "raffle": 201, "dojo": 204, "nursery": 207, "salon": 210}
LOT_SIGNS = [(9, 9), (17, 16), (9, 23), (17, 30), (9, 37), (17, 44), (9, 51), (17, 58)]


def storefronts(story):
    """[(prop name, (x, z) of the model's origin in tiles, mirrored)] for every open shop."""
    out = []
    for n, lot in enumerate(data(story)["lots"]):
        if not lot or n >= len(LOT_SIGNS):
            continue
        r = shop_rank(lot)
        mid = STOREFRONT[lot["kind"]] + (0 if r <= 3 else 1 if r <= 7 else 2)
        sx, sy = LOT_SIGNS[n]
        left = sx < 13
        out.append(("490_%d" % mid, (6.0 if left else 21.0, sy + 2.0), not left))
    return out


def visitor_is(story, slot, kind):
    """Story condition "ja_visitor:<slot>:<kind>": today's visitor at that spot dreams of that kind (their look follows)."""
    vs = visitors(story)
    return 0 <= slot < len(vs) and vs[slot]["dream"] == kind


def _grow(story, d, lot, amount):
    """Popularity for a shop and the avenue; the avenue's rank rewards as it climbs. Returns the reward lines."""
    before = rank(d)
    if lot is not None:
        lot["pop"] = int(lot.get("pop", 0)) + amount
    d["pop"] = int(d.get("pop", 0)) + amount
    out = []
    if rank(d) > before:
        out.append(f"Join Avenue's rank went up to {rank(d)}!")
        for r, item in sorted(REWARDS.items()):
            if before < r <= rank(d) and r not in d["rewarded"]:
                d["rewarded"].append(r)
                story.add_item(item)
                out.append(f"Jacci: A reward for the avenue's rank {r}: a {item.replace('_', ' ').title()}!")
    return out


def event(state, ev, lines, show):
    game, story = state.game, state.game.story_manager
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    d = data(story)
    kind = ev.get("join_avenue")
    name = getattr(game, "player_name", "You")
    if kind == "owner":
        if story.story_flags.get("b2_join_manager"):
            show(["Owner: The avenue's in your hands now. I'm counting on you!"])
            return
        from src.states.systems.text_prompt import TextPromptState

        def moved(text):
            d["moved"] = text or "Wow!"
            story.story_flags["b2_join_manager"] = True
            show([f"Owner: \"{d['greeting']}\"... \"{d['moved']}\"... I knew it! Who else could manage this avenue?",
                  f"Owner: From today, {name} manages Join Avenue!",
                  "Owner: Visitors come every day. Hear their dreams, invite them to open shops, and recommend shops to them.",
                  "Owner: My assistants Jacci and Future will help you. I must be off. Good luck, manager!"])

        def greeting(text):
            d["greeting"] = text or "Hello!"
            _say_then(state, ["Owner: A fine greeting! And what would you say when something truly moves you?"],
                      lambda: game.change_state(TextPromptState(game, state, "JOIN AVENUE", "When something truly moves you, you say...", moved)))
        _say_then(state, ["Owner: Welcome to Join Avenue! It's brand new, and no shops have opened yet.",
                          "Owner: I run several avenues, and I'm far too busy for this one. Would you be its manager?",
                          "Owner: You will? Thank you! Tell me what kind of person you are. How would you greet everyone?"],
                  lambda: game.change_state(TextPromptState(game, state, "JOIN AVENUE", "Your greeting for everyone...", greeting)))
        return
    if not story.story_flags.get("b2_join_manager"):
        show(["The avenue's still waiting for a manager. Try the office at the south end."])
        return
    if kind == "assistant":
        open_ = [l for l in d["lots"] if l]
        show([f"Jacci: {d.get('greeting') or 'Hello!'} Join Avenue is rank {rank(d)}, manager! {len(open_)} of {LOTS} lots have shops.",
              "Future: Visitors come every day. Invite them to open shops, and recommend the kind of shop they like!"]
             + ([f"Jacci: Next reward at rank {min(r for r in REWARDS if r > rank(d))}."] if any(r > rank(d) for r in REWARDS) else []))
        return
    if kind == "visitor":
        vs = visitors(story)
        i = int(ev.get("slot", 0))
        if i >= len(vs) or vs[i].get("done"):
            show(["They've gone on their way. More visitors will come tomorrow!"])
            return
        v = vs[i]
        dream = KINDS[v["dream"]][1]
        free = [n for n, l in enumerate(d["lots"]) if not l]
        shops = [(n, l) for n, l in enumerate(d["lots"]) if l]
        choices = []
        if free and v["dream"] in kinds_open(story, d):
            choices.append((f"Invite: open a {KINDS[v['dream']][0]}", ("invite", free[0])))
        for n, l in shops:
            choices.append((f"Recommend the {KINDS[l['kind']][0]} ({l['owner']})", ("recommend", n)))
        if not choices:
            show([f"{v['name']}: {dream}"])
            return

        def picked(c):
            game.change_state(state)
            if c is None:
                show([f"{v['name']}: Maybe another time, then."])
                return
            act, n = c
            v["done"] = True
            if act == "invite":
                d["lots"][n] = {"kind": v["dream"], "owner": v["name"], "pop": 0}
                story.story_flags[f"ja_lot_{n}"] = True
                from src.world import feats as _feats
                _feats.note(story, "ja_shops")   # (Black 2's shop-owner Medals, 12-13)
                show([f"{v['name']}: Really? I can open my {KINDS[v['dream']][0]} here? {d.get('moved') or 'Wow!'} Thank you, manager!"]
                     + _grow(story, d, d["lots"][n], 10))
                return
            lot = d["lots"][n]
            from src.world import feats as _feats
            _feats.note(story, "ja_guided")   # (Black 2's guide Medals: visitors guided, 12-13)
            if lot["kind"] == v["likes"]:
                show([f"{v['name']}: The {KINDS[lot['kind']][0]}? That's just what I wanted! I'll go right now!",
                      f"The {KINDS[lot['kind']][0]} became more popular!"] + _grow(story, d, lot, 15))
            else:
                show([f"{v['name']}: Hmm, a {KINDS[lot['kind']][0]}... not really my thing. I'll be going.",
                      f"(They seemed to want a {KINDS[v['likes']][0]}.)"] + _grow(story, d, None, 2))
        _say_then(state, [f"Visitor {v['name']}: {d.get('greeting') or 'Hello!'} Is this Join Avenue? {dream}"],
                  lambda: game.change_state(PickListState(game, state, "MANAGER", choices, picked)))
        return
    if kind == "shop":
        n = int(ev.get("lot", 0))
        lot = d["lots"][n] if n < len(d["lots"]) else None
        if not lot:
            show(["An empty lot. A visitor's dream could open a shop here."])
            return
        r = shop_rank(lot)
        if lot["kind"] == "antique":   # (B2W2's: unidentified things, appraised by the owner)
            def bought(c):
                game.change_state(state)
                if c is None:
                    show([f"{lot['owner']}: Come by again! Who knows what turns up?"])
                    return
                if story.money < c[2]:
                    show([f"{lot['owner']}: That's ${c[2]:,}... you've got ${story.money:,}. Come back with a little more!"])
                    return
                from src.world import hms
                got = appraise(lot, c)
                if not story.has_room(got):
                    show([f"{lot['owner']}: Let's have a look... Oh! It's a {hms.item_name(got)}!",
                          "...But your Bag can't hold any more of those. No charge, then!"])
                    return
                story.money -= c[2]
                story.add_item(got)
                show([f"You bought the {c[1]} for ${c[2]:,}.", f"{lot['owner']}: Let's have a look... Oh! It's a {hms.item_name(got)}!",
                      f"You received the {hms.item_name(got)}!"] + _grow(story, d, lot, 1))
            choices = [(f"{a[1]}  ${a[2]:,}", a) for a in antique_stock(lot)]
            _say_then(state, [f"{lot['owner']}: Welcome to my Antique Shop! (Shop rank {r}) Buy something, and I'll appraise it for you."],
                      lambda: game.change_state(PickListState(game, state, "ANTIQUE SHOP", choices, bought)))
            return
        if lot["kind"] == "raffle":   # (B2W2's: a free raffle once a day, its prize by the shop's rank)
            today = _today().isoformat()
            if lot.get("raffle_day") == today:
                show([f"{lot['owner']}: You've had today's draw! Come back tomorrow for another try."])
                return
            lot["raffle_day"] = today
            got = raffle_draw(r)
            story.add_item(got)
            from src.world import hms
            show([f"{lot['owner']}: Welcome to my Raffle Shop! (Shop rank {r}) One free draw a day - here goes!",
                  f"{lot['owner']}: And the prize is... a {hms.item_name(got)}!", f"You received the {hms.item_name(got)}!"]
                 + _grow(story, d, lot, 1))
            return
        if lot["kind"] == "salon":   # (B2W2's: grooming for friendship; the Makeups lower a stat's effort values)
            menu = salon_menu(lot)
            team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]

            def served(svc, mon):
                game.change_state(state)
                if mon is None:
                    show([f"{lot['owner']}: Come again!"])
                    return
                if story.money < svc[4]:
                    show([f"{lot['owner']}: The {svc[0]} is ${svc[4]:,}... you've got ${story.money:,}."])
                    return
                if not groom(mon, svc):
                    show([f"{lot['owner']}: {mon.name} already adores you! There's nothing more I could do."])
                    return
                story.money -= svc[4]
                show([f"{lot['owner']}: A {svc[0]} for {mon.name}! ...There! Doesn't {mon.name} look happy?",
                      f"You paid ${svc[4]:,}."] + _grow(story, d, lot, 1))

            def chose(svc):
                game.change_state(state)
                if svc is None:
                    show([f"{lot['owner']}: Come again!"])
                    return
                game.change_state(PickListState(game, state, "WHICH POKEMON?", [(p.name, p) for p in team],
                                                lambda mon: served(svc, mon)))
            choices = [(f"{s[0]}  ${s[4]:,}", s) for s in menu]
            _say_then(state, [f"{lot['owner']}: Welcome to my Beauty Salon! (Shop rank {r}) Let me make your Pokemon shine."],
                      lambda: game.change_state(PickListState(game, state, "BEAUTY SALON", choices, chose)))
            return
        goods = KINDS[lot["kind"]][2][:r]
        from src.pokemon import items as _items
        goods = [g for g in goods if _items.info(g) or _items.price(g)]

        def go():
            from src.states.systems import PokeMartState
            game.change_state(PokeMartState(game, state, stock=goods))
        _say_then(state, [f"{lot['owner']}: Welcome to my {KINDS[lot['kind']][0]}! (Shop rank {r})"], go)
        return
    show(lines or ["..."])
