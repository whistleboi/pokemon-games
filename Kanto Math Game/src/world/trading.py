"""Trading in every region (12-15, Jordan: the PSS's Wonder Trade "into all regions, through device menu"), played alone as
Kalos's PSS is (src/world/kalos_pss.py: its rules for what may leave you, and its swap).

- Wonder Trade, once a day in each region: a surprise from the region's own Pokedex and wild tables. Jordan: "weights according
  to base stat total, the higher the base stat total the lower the chance": halved every HALF points (weight). A Legendary:
  LEGEND of the trades, once you're the region's Champion (before that a story may still ask whether you've caught one).
- Version Trade, once a day in the regions whose wild Pokemon go by version (Alola, Galar, Paldea): somebody from the other
  version offers one of theirs, named, for one of yours - your version's own where you've been to a place that has one. Only what
  lives where you've been; those you haven't caught come first.
- Paradox Pokemon come by neither: the other time's wait for a story of their own (Paldea, after the game; its crystals stay).
- Hisui has no device for it (Jordan: "some sort of bulletin board... since it is in the past"): the notice board by Simona's
  Trading Post in Jubilife Village, {"world": "trading"} (dev/builders/place_trade_board.py).
- Lumiose City (Legends Z-A: its own region on Kalos's maps while it's played) has its own, from where you've been: the Wild
  Zones you've visited and the Hyperspace rifts you've opened, with what those grow into; its gifts and fossils from the title on.
- Side places are their own region's: story.get_current_region() already says so (Sevii KANTO, Decolore UNOVA, Sinjoh SINNOH, the
  Isle of Armor and the Crown Tundra GALAR, Kitakami and the Terarium PALDEA, Hyperspace KALOS or LUMIOSE by the game under way;
  a border gate the region you came from). A region with no line in NAMES has no TRADE, never another region's.
Saved in story_flags["trades"][region]: the day's record. Screen: src/states/trading.py. Check: dev/checks/trading_body.py."""
import datetime
import random

KEY = "trades"
HALF = 100        # (a Pokemon with 100 more in base stats comes half as often)
LEGEND = 0.01     # a Legendary: one Wonder Trade in a hundred
PARADOX = set(range(984, 996)) | {1005, 1006, 1009, 1010} | set(range(1020, 1024))
SPECIAL = 9000    # (ids from here are an island's or a story's own looks: Pinkan Pokemon)

# each region's own name for it: (the screen's title, the line under it)
NAMES = {
    "KANTO": ("TRADE CENTER", "The Cable Club, by Pokedex"), "ORANGE": ("TRADE CENTER", "The Cable Club, by Pokedex"),
    "JOHTO": ("GLOBAL TRADE STATION", "Goldenrod's GTS, by Pokegear"), "HOENN": ("PSS TRADES", "The PokeNav Plus's PSS"),
    "SINNOH": ("GLOBAL TERMINAL", "Jubilife's GTS, by Poketch"), "UNOVA": ("GLOBAL TRADE STATION", "The C-Gear's wireless"),
    "ALOLA": ("FESTIVAL TRADES", "Festival Plaza, by Rotom Dex"), "GALAR": ("Y-COMM TRADES", "The Y-Comm, by Rotom Phone"),
    "PALDEA": ("POKE PORTAL", "The Poke Portal, by Rotom Phone"), "ORRE": ("P*DA TRADES", "The P*DA's mail network"),
    "HISUI": ("TRADE NOTICES", "The board by the Trading Post"), "LUMIOSE": ("LINK PLAY", "Lumiose City's trades"),
    "KALOS": ("PSS", "The Player Search System"),
}
SURPRISE = {"GALAR": "SURPRISE TRADE", "PALDEA": "SURPRISE TRADE", "HISUI": "MYSTERY SWAP"}   # (Galar's and Paldea's own name for it)
OWN_SCREEN = ("KALOS", "HISUI")   # (the PSS does it; the board does it)
SIDES = {"ALOLA": {"SUN": "Moon", "MOON": "Sun"}, "GALAR": {"SWORD": "Shield", "SHIELD": "Sword"},
         "PALDEA": {"SCARLET": "Violet", "VIOLET": "Scarlet"}}
HISUI_PEOPLE = ("a Diamond Clan hunter", "a Pearl Clan fisher", "a Ginkgo Guild peddler", "a Security Corps guard", "a Medical Corps nurse",
                "a farmer from the village", "a traveller from far away", "a Survey Corps scout")


def today():
    return datetime.date.today().isoformat()


def region_of(story):
    """The region whose trades you're on: exactly where the story says you are."""
    return str(story.get_current_region()).upper()


def wonder_name(region):
    return SURPRISE.get(region, "WONDER TRADE")


def open_here(story):
    """The MENU's TRADE: you may catch Pokemon here, and the region hasn't a place of its own for it."""
    region = region_of(story)
    return region in NAMES and region not in OWN_SCREEN and story.catch_unlocked()


def day(game, region=None):
    """Today's record here: {"day", "wonder", "offer", "offered", "swapped"}."""
    story = game.story_manager
    region = region or region_of(story)
    book = story.story_flags.get(KEY)
    if not isinstance(book, dict):
        book = story.story_flags[KEY] = {}
    rec = book.get(region)
    if not isinstance(rec, dict) or rec.get("day") != today():
        rec = book[region] = {"day": today(), "wonder": None, "offer": None, "offered": False, "swapped": None}
    if not rec["offered"] or (rec["offer"] is None and not rec["swapped"]):   # (none yet: you've been somewhere new since)
        rec["offered"] = True
        rec["offer"] = make_offer(game, region, random.Random("%s|%s|%s" % (story.trainer_id, region, today())))
    return rec


# ------------------------------------------------------------------ what there is
def _pool(game, name):
    v = game.loader.area_data.get(name) if isinstance(name, str) else None
    return {int(x) for x in v if str(x).isdigit()} if isinstance(v, dict) and v and all(str(x).isdigit() for x in v) else set()


def _names(node):
    """Every pool name an area carries, wherever it sits (a floor's, the surf's, the night's...)."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _names(v)
    elif isinstance(node, (list, tuple)):
        for v in node:
            yield from _names(v)


def _areas(game, region):
    """The region's areas (Kanto's own carry no "region"). The Wild Zones are Lumiose's, not Kalos's; Hyperspace's districts wear
    whichever rift was last open, so they're left to _lumiose."""
    out = {}
    for k, a in game.loader.area_data.get("STORY_PROGRESSION", {}).items():
        home = "LUMIOSE" if k.startswith("WILD_ZONE_") else str(a.get("region") or "KANTO").upper()
        if home == region and not k.startswith("HYPERSPACE"):
            out[k] = a
    return out


def _lives(game, area):
    return set().union(*(_pool(game, n) for n in _names(area)))


def _lumiose(game):
    """What Lumiose's Wonder Trade can bring by now: what lives where you've been, and what it grows into."""
    from src.pokemon import evolution
    from src.world import donuts
    story = game.story_manager
    places = {k: _lives(game, a) for k, a in _areas(game, "LUMIOSE").items()}
    rifts = {k: _lives(game, a) for k, a in donuts.themes(game).items()}
    here = set().union(*(v for k, v in places.items() if _been(story, [k])), *(v for k, v in rifts.items() if donuts.opened(game, k)))
    if not here:
        return here
    pairs = [tuple(int(x) for x in k.split(">")) for k in evolution._data(game).get("pairs", {}) if all(x.isdigit() for x in k.split(">"))]
    dex = species(game, "LUMIOSE")

    def families(some):
        some = set(some)
        for _ in range(2):
            some |= {b for a, b in pairs if a in some}
        return some
    if story.is_region_champion("LUMIOSE"):   # (what lives in no zone or rift at all: gifts, fossils, Legendaries)
        here |= dex - families(set().union(*places.values(), *rifts.values()))
    return families(here) & dex


_SPECIES, _SIDE = {}, {}


def species(game, region):
    """Everything the region's Wonder Trade can bring, Legendaries too: its Pokedex and what lives wild there."""
    if region not in _SPECIES:
        from src.states.systems.pokedex import region_dex
        cfg = game.loader.area_data.get("REGION_START", {}).get(region, {})
        got = set(region_dex(cfg)) if cfg else set()
        for a in _areas(game, region).values():
            for n in _names(a):
                got |= _pool(game, n)
        top = 721 if region == "KALOS" else SPECIAL   # (the PSS's own limit: no kind X and Y never saw)
        _SPECIES[region] = {p for p in got if 0 < p <= top and p not in PARADOX and total(game, p)}
    return _SPECIES[region]


def _meta(game, pid):
    return int((game.loader.area_data.get("FORM_MAP", {}).get(str(pid)) or {}).get("id") or pid)


def total(game, pid):
    """A species' base stats added up (a form without its own: its species')."""
    sets = game.assets.movesets
    for p in (pid, _meta(game, pid)):
        stats = (sets.get(str(p)) or {}).get("stats")
        if stats:
            return sum(int(v) for v in stats.values())
    return 0


def weight(game, pid):
    return 2.0 ** (-(total(game, pid) - 300) / HALF)


def legendary(game, pid):
    from src.world import levels
    return levels.is_legendary(pid) or levels.is_legendary(_meta(game, pid))


def _grown_enough(game, pid, level):
    """No kind a Pokemon of that level couldn't have grown into."""
    from src.pokemon import evolution
    low = evolution._data(game).get("min_level", {})
    return int(low.get(str(pid), low.get(str(_meta(game, pid)), 1))) <= level


def wonder_species(game, region, level, rng=random):
    """What the Wonder Trade brings, for a Pokemon of that level."""
    everything = sorted(_lumiose(game) if region == "LUMIOSE" else species(game, region))
    if not everything:
        return None
    legends = [p for p in everything if legendary(game, p)]
    if legends and game.story_manager.is_region_champion(region) and rng.random() < LEGEND:
        pool = legends
    else:
        rare = set(legends)
        plain = [p for p in everything if p not in rare]
        pool = [p for p in plain if _grown_enough(game, p, level)] or plain
    return rng.choices(pool, [weight(game, p) for p in pool])[0]


# ------------------------------------------------------------------ the Wonder Trade
def waiting(game, region):
    """Why there's no Wonder Trade yet, or "": in Lumiose, till you've been to a Wild Zone."""
    return "Visit a Wild Zone first!" if region == "LUMIOSE" and not _lumiose(game) else ""


def wonder_ready(game, region=None):
    return not day(game, region).get("wonder")


def partner(region, rng=random):
    from src.world import kalos_pss as pss
    if region == "HISUI":
        return rng.choice(HISUI_PEOPLE)
    return "%s of %s" % (rng.choice(pss.PEOPLE), rng.choice(pss.TOWNS))


def wonder(game, where, i, rng=random):
    """The day's Wonder Trade: (old, new, who it came from), or None."""
    from src.world import kalos_pss as pss
    region = region_of(game.story_manager)
    rec = day(game, region)
    if rec["wonder"] or not any(w == where and k == i for w, k, _p in pss.yours(game)):
        return None
    box = game.story_manager.player_team if where == "party" else game.story_manager.pc_pokemon
    new = wonder_species(game, region, box[i].level, rng)
    got = pss.swap(game, where, i, new) if new else None
    if not got:
        return None
    who = partner(region, rng)
    rec["wonder"] = [who, pss.mon_name(got[1])]
    return got[0], got[1], who


# ------------------------------------------------------------------ the Version Trade
def my_side(story, region):
    """Your version's key here, or None (a region whose wild Pokemon don't go by version, or none picked)."""
    if region not in SIDES:
        return None
    from src.world import version_pools
    if region_of(story) != region:
        return None
    side = version_pools.side(story)
    return side if side in SIDES[region] else None


def _sides(game, region):
    """({side: {species: the areas it lives in}}, what both sides have), from the areas' "version_pools"."""
    if region not in _SIDE:
        by, both, split = {s: {} for s in SIDES[region]}, set(), set()
        areas = {k: a for k, a in _areas(game, region).items() if not a.get("other_side")}   # (Paldea's rift: the other version's
        #  Pokemon met there on purpose - they stay that version's own for a trade; 12-17)
        for k, a in areas.items():
            for s, swaps in (a.get("version_pools") or {}).items():
                for base, own in swaps.items():
                    split |= {base, own}
                    for p in _pool(game, own):
                        by.setdefault(s, {}).setdefault(p, set()).add(k)
        for a in areas.values():
            for n in _names({x: y for x, y in a.items() if x != "version_pools"}):
                if n not in split:
                    both |= _pool(game, n)
        _SIDE[region] = by, both
    return _SIDE[region]


def exclusives(game, region, side):
    """{species: the areas it lives in}: that version's own, met nowhere in the other's wild tables. No Legendary, no Paradox."""
    by, both = _sides(game, region)
    others = set().union(*(set(v) for s, v in by.items() if s != side))
    return {p: where for p, where in by.get(side, {}).items()
            if p not in others and p not in both and p not in PARADOX and p < SPECIAL and not legendary(game, p)}


def _been(story, where):
    return any(story.story_flags.get("visited_" + k) for k in where)


def _caught(game):
    return {int(v["id"]) for v in (game.data.data.get("pokedex") or {}).values() if isinstance(v, dict) and str(v.get("id")).isdigit()}


def make_offer(game, region, rng):
    """{"who", "want", "give"}: one of the other version's for one of yours, or None."""
    story = game.story_manager
    mine = my_side(story, region)
    if not mine or not story.catch_unlocked():
        return None
    theirs = next(s for s in SIDES[region] if s != mine)
    gives = sorted(p for p, where in exclusives(game, region, theirs).items() if _been(story, where))
    if not gives:
        return None
    have = _caught(game)
    give = rng.choice([p for p in gives if p not in have] or gives)
    wants = sorted(p for p, where in exclusives(game, region, mine).items() if _been(story, where))
    if not wants:   # (nothing of your version's own lives where you've been yet: something ordinary that does)
        by, _both = _sides(game, region)
        wants = sorted(p for p, where in by[mine].items() if _been(story, where) and p != give and p not in PARADOX and not legendary(game, p))
    if not wants:
        return None
    return {"who": partner(region, rng), "want": rng.choice(wants), "give": give}


def take_offer(game, where, i):
    """The Version Trade: (old, new, who), or None."""
    from src.world import kalos_pss as pss
    rec = day(game)
    o = rec["offer"]
    if not o or not any(w == where and k == i for w, k, _p in pss.yours(game, o["want"])):
        return None
    got = pss.swap(game, where, i, o["give"])
    if not got:
        return None
    rec["offer"], rec["swapped"] = None, [o["who"], pss.mon_name(got[1])]
    return got[0], got[1], o["who"]


def missing(game, region):
    """(the other version's own you've caught, how many there are), or None."""
    mine = my_side(game.story_manager, region)
    if not mine:
        return None
    theirs = set(exclusives(game, region, next(s for s in SIDES[region] if s != mine)))
    return len(theirs & _caught(game)), len(theirs)


# ------------------------------------------------------------------ opening it
def opener(game, state):
    """The MENU's TRADE entry's action, or None where there isn't one."""
    if not open_here(game.story_manager):
        return None

    def go():
        from src.states.trading import TradeState
        game.change_state(TradeState(game, game.current_state, state))
    return go


def event(state, ev, lines, show):
    """The notice board in Jubilife Village."""
    from src.states.trading import TradeState
    state.game.change_state(TradeState(state.game, state, state))
