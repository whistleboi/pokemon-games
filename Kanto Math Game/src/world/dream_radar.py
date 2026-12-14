"""Pokemon Dream Radar (12-13, Jordan's gap card: "a Dream Radar point-and-click game made from the real .cia's art").

The 3DS app's rules, kept here; the Interdream Zone itself is src/states/dream_radar.py. Art, music and text come from the
app's own file (kanto_handoff/dream_radar_tools/export.py -> assets/graphics/dream_radar, assets/audio/music/dream_radar,
assets/data/dream_radar_text.json). Reached from the C-Gear in today's Unova (the app ran beside Black 2 / White 2).

As the app (Bulbapedia's page): Dream Clouds (pink, or stormy ones that can hold a Pokemon or an item) burst into Dream
Orbs; orbs are spent in Professor Burnet's Development Lab on the Beam / Energy Pack / Visoscope upgrades (five levels)
and the three support items. Extensions open with the orbs collected: Retrieval, Eureka alpha / beta / gamma (Tornadus,
Thundurus, Landorus in Therian Forme), Dowsing, the Simulators; then the Temporal / Spatial / Renegade / Rainbow / Diving
Extensions (Dialga, Palkia, Giratina, Ho-Oh, Lugia) and the three Special Extensions by button code. The orb colours
(pink; green after Tornadus, orange after Thundurus, blue after Landorus) steer the next exploration's Pokemon.
Research data (6 Pokemon, 6 item kinds, the legends apart) is sent to the game: Pokemon at a level by the Unova Badges
(5 / 10 / 20 / 30 / 40), with their Hidden Ability (Rotom has none), the Forces of Nature in Therian Forme; each legend
once a save.

Stand-ins (on the end-of-region verify list): the Gen 4 extensions open after Landorus without a DS card (there is none
to insert); no Play Coins (clouds come back one per five minutes, as the app, without the coin refill); the Dream Ball is
named in the text only (the game keeps no ball per Pokemon)."""
import datetime
import json
import os
import random
import time

COLORS = ["pink", "green", "orange", "blue"]
LEVEL_COST = [0, 100, 500, 1000, 1500]          # (to reach Lv 1..5)
BEAM_COLOR = [(255, 230, 60), (90, 230, 90), (240, 70, 60), (180, 90, 240), (70, 150, 255)]
ENERGY = [120, 150, 180, 210, 240]               # (the app's capture time; a tenth of a second each here: 12-24 s)
CLOUDS = [10, 15, 20, 25, 30]
SUPPORT = {"vortex": ("Vortex Charge", 100, "Holds Pokemon in place to make them easy to catch."),
           "dragnet": ("Dragnet Charge", 50, "Slows down a Pokemon's movements temporarily."),
           "recharge": ("Energy Recharge", 50, "Restores the energy spent while catching Pokemon.")}
UPGRADES = {"beam": ("Beam Upgrade", "Increases the power of your Beam for catching Pokemon."),
            "energy": ("Energy Upgrade", "Increases the amount of time for catching Pokemon."),
            "scope": ("Scope Upgrade", "Increases the number of Dream Clouds that can be found.")}
REGEN_S = 300                                    # (one cloud back every five minutes)

# (the 23 items, the app's own order: item_<n>.png)
ITEMS = ["RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD", "PP_UP", "LEPPA_BERRY", "REVIVE", "MAX_REVIVE",
         "SUN_STONE", "MOON_STONE", "FIRE_STONE", "WATER_STONE", "THUNDER_STONE", "LEAF_STONE", "SACRED_ASH", "RARE_CANDY",
         "STAR_PIECE", "HEART_SCALE", "DAWN_STONE", "KINGS_ROCK", "LIFE_ORB", "FOCUS_SASH", "EVIOLITE"]
ITEMS_AT = {0: [0, 1, 2, 3, 4, 5, 6], 1: [7, 8, 9], 2: [10, 11, 12, 13], 3: [14, 15]}   # (by stage: legends caught)
SIM_ITEMS = {641: [16, 17, 4, 7, 15, 20], 642: [16, 17, 15, 18, 19, 21], 645: [16, 17, 15, 20, 21, 22]}

# (the sphere Pokemon: species -> (stage it appears from, preferred colours))
MONS = {333: (0, "pink green"), 425: (0, "pink green"), 447: (0, "pink green"), 517: (0, "pink"), 561: (0, "pink green"),
        174: (1, "pink green"), 213: (1, "pink green"),
        120: (2, "pink orange"), 137: (2, "pink orange"), 280: (2, "green orange"), 436: (2, "pink green"),
        175: (3, "green"), 238: (3, "blue"), 442: (3, "pink blue"), 479: (3, "pink orange")}
NO_HIDDEN = {479}
FORCES = [641, 642, 645]
GEN4 = {"temporal": 483, "spatial": 484, "renegade": 487, "rainbow": 250, "diving": 249}
SPECIAL = {"special_a": (374, ["UP", "RIGHT", "DOWN", "LEFT", "X", "R", "L"]),
           "special_b": (79, ["UP", "DOWN", "RIGHT", "LEFT", "Y", "R", "L"]),
           "special_c": (163, ["R", "L", "Y", "X", "LEFT", "RIGHT", "Y", "X"])}
NAMES = {641: "Tornadus", 642: "Thundurus", 645: "Landorus", 483: "Dialga", 484: "Palkia", 487: "Giratina", 250: "Ho-Oh",
         249: "Lugia", 374: "Beldum", 79: "Slowpoke", 163: "Hoothoot", 333: "Swablu", 425: "Drifloon", 447: "Riolu",
         517: "Munna", 561: "Sigilyph", 174: "Igglybuff", 213: "Shuckle", 120: "Staryu", 137: "Porygon", 280: "Ralts",
         436: "Bronzor", 175: "Togepi", 238: "Smoochum", 442: "Spiritomb", 479: "Rotom"}

# (extension key -> (name, orbs to enter, description); the app's)
EXTENSIONS = {
    "basic": ("Basic Extension", 0, "A balanced searching device."),
    "retrieval": ("Retrieval Extension", 100, "This search extension makes it easier to find Pokemon."),
    "eureka_a": ("Eureka Extension α", 0, "The alpha version of an extension for finding the mystery Pokemon."),
    "dowsing": ("Dowsing Extension", 100, "This search extension reacts to Pokemon that are holding something."),
    "eureka_b": ("Eureka Extension β", 0, "The beta version of an extension for finding the mystery Pokemon."),
    "eureka_g": ("Eureka Extension γ", 0, "The gamma version of an extension for finding the mystery Pokemon."),
    "sim_a": ("Simulator α", 400, "The simulator was created to research Tornadus's traits."),
    "sim_b": ("Simulator β", 600, "The simulator was created to research Thundurus's traits."),
    "sim_g": ("Simulator γ", 800, "The simulator was created to research Landorus's traits."),
    "temporal": ("Temporal Extension", 0, "This extension was made as part of an experiment about time."),
    "spatial": ("Spatial Extension", 0, "This extension was made as part of an experiment about space."),
    "renegade": ("Renegade Extension", 0, "This extension was developed for research on alternate worlds."),
    "rainbow": ("Rainbow Extension", 0, "This extension was developed to research light and happiness."),
    "diving": ("Diving Extension", 0, "This extension was developed to research the sea's quiet and rage."),
    "special_a": ("Special Extension A", 0, "This extension was developed to research magnetism."),
    "special_b": ("Special Extension B", 0, "This extension was developed while thinking about a calm shore."),
    "special_c": ("Special Extension C", 0, "This extension was developed to research the planet's rotation."),
}
LEGEND_OF = {"eureka_a": 641, "eureka_b": 642, "eureka_g": 645, "sim_a": 641, "sim_b": 642, "sim_g": 645,
             **GEN4, **{k: v[0] for k, v in SPECIAL.items()}}


def state(story):
    f = story.story_flags
    if not isinstance(f.get("dr"), dict):
        f["dr"] = {"total": 0, "orbs": 0, "lv": {"beam": 1, "energy": 1, "scope": 1}, "sup": {k: 0 for k in SUPPORT},
                   "legends": [], "at": {}, "clouds": CLOUDS[0], "cloud_t": time.time(), "fav": "pink",
                   "data": {"mons": [], "legends": [], "items": {}}, "sent": [], "special": ["", 0], "credits": False,
                   "met": False, "caught": 0, "explorations": 0}
    return f["dr"]


def max_clouds(dr):
    return CLOUDS[dr["lv"]["scope"] - 1]


def regen(dr, now=None):
    """Clouds come back, one per five minutes, up to the Visoscope's count."""
    now = time.time() if now is None else now
    top = max_clouds(dr)
    if dr["clouds"] >= top:
        dr["cloud_t"] = now
        return
    n = int((now - dr.get("cloud_t", now)) // REGEN_S)
    if n > 0:
        dr["clouds"] = min(top, dr["clouds"] + n)
        dr["cloud_t"] = now if dr["clouds"] >= top else dr["cloud_t"] + n * REGEN_S


def stage(dr):
    return sum(1 for m in FORCES if m in dr["legends"])


def colors(dr):
    return COLORS[:1 + stage(dr)]


def since(dr, legend):
    return dr["total"] - dr["at"].get(str(legend), dr["total"])


def extensions(dr):
    """The extensions open now, in the app's list order."""
    L, out = dr["legends"], ["basic"]
    if dr["total"] >= 200:
        out.append("retrieval")
    if dr["total"] >= 400 and 641 not in L:
        out.append("eureka_a")
    if 641 in L and since(dr, 641) >= 200:
        out.append("dowsing")
    if 641 in L and since(dr, 641) >= 1000 and 642 not in L:
        out.append("eureka_b")
    if 642 in L and since(dr, 642) >= 1600 and 645 not in L:
        out.append("eureka_g")
    if 645 in L and dr.get("credits"):
        out += ["sim_a", "sim_b", "sim_g"]
    if 645 in L:
        out += [k for k, m in GEN4.items() if m not in L]
    return out


def special_left(dr, today=None):
    today = today or datetime.date.today().isoformat()
    day, n = dr.get("special") or ["", 0]
    return 3 - (n if day == today else 0)


def use_special(dr, today=None):
    today = today or datetime.date.today().isoformat()
    day, n = dr.get("special") or ["", 0]
    dr["special"] = [today, (n if day == today else 0) + 1]


def code_match(keys):
    """The Special Extension whose button code ends the keys typed at the title, or None."""
    for k, (_m, code) in SPECIAL.items():
        if keys[-len(code):] == code:
            return k
    return None


def stormy_share(ext):
    """How many of the clouds are stormy, and of a stormy cloud's insides how many are Pokemon (the rest items)."""
    if ext in LEGEND_OF:
        return 1.0, 0.5
    return {"basic": (0.2, 0.5), "retrieval": (0.35, 0.7), "dowsing": (0.35, 0.3)}.get(ext, (0.2, 0.5))


def pick_mon(dr, rng=random):
    """A sphere Pokemon for this exploration: open by stage, weighted to the last exploration's main orb colour."""
    st, fav = stage(dr), dr.get("fav", "pink")
    pool = [(m, 4 if fav in c.split() else 1) for m, (s, c) in MONS.items() if s <= st]
    tot = sum(w for _m, w in pool)
    r = rng.random() * tot
    for m, w in pool:
        r -= w
        if r <= 0:
            return m
    return pool[-1][0]


def pick_item(dr, ext, rng=random):
    if ext in ("sim_a", "sim_b", "sim_g"):
        return rng.choice(SIM_ITEMS[LEGEND_OF[ext]])
    pool = [i for s, items in ITEMS_AT.items() if s <= stage(dr) for i in items]
    return rng.choice(pool)


def orbs_from(cloud_kind, size, clouds_now, rng=random):
    """The app's orb counts: pink 3 (4-5 at its biggest), stormy 4; fewer when the zone holds fewer clouds."""
    n = 4 if cloud_kind == "storm" else (3 + (rng.random() < 0.6) + (rng.random() < 0.4) if size > 0.9 else 3)
    if clouds_now <= 3:
        n = max(2, n - 1)
    return n


def add_orbs(dr, by_color):
    n = sum(by_color.values())
    dr["total"] += n
    dr["orbs"] += n
    if n:
        dr["fav"] = max(by_color, key=lambda c: (by_color[c], -COLORS.index(c)))


def catch(dr, what):
    """A catch into the research data: ("mon", id) / ("legend", id) / ("item", index). Returns a line."""
    data = dr["data"]
    kind, v = what
    dr["caught"] = dr.get("caught", 0) + 1
    if kind == "legend":
        if v not in dr["legends"]:
            dr["legends"].append(v)
            dr["at"][str(v)] = dr["total"]
        if v not in data["legends"] and v not in dr["sent"]:
            data["legends"].append(v)
        return "%s was caught! (Research data: legendary Pokemon)" % NAMES[v]
    if kind == "mon":
        data["mons"].append(v)
        return "%s was caught!" % NAMES[v]
    data["items"][str(v)] = data["items"].get(str(v), 0) + 1
    return "%s was found!" % item_name(v)


def overfull(dr):
    data = dr["data"]
    return len(data["mons"]) > 6 or len(data["items"]) > 6


def badge_level(story):
    n = len(story.badges.get("UNOVA") or [])
    return 5 if n == 0 else 10 if n <= 2 else 20 if n <= 4 else 30 if n <= 6 else 40


def item_name(i):
    return _text().get("Item", {}).get("ITEM_%02d" % i) or ITEMS[i].replace("_", " ").title()


def send(game):
    """Send Research Data: the Pokemon (the legends always, then up to six in all) and the items into the game."""
    from src.world import story_events
    story = game.story_manager
    dr = state(story)
    data, lines = dr["data"], []
    lv = badge_level(story)
    legends = [m for m in data["legends"] if m not in dr["sent"]]
    mons = data["mons"][:max(0, 6 - len(legends))]
    left = data["mons"][len(mons):]
    for m in legends + mons:
        had = {id(p) for p in list(story.player_team) + list(story.pc_pokemon) if p is not None}
        said = story_events.gift_pokemon(game, m, lv, ability=None if m in NO_HIDDEN else "hidden")
        if m in FORCES:   # (the Interdream Zone's Forces of Nature: Therian Forme - the one just sent)
            for where in (story.player_team, story.pc_pokemon):
                for i, p in enumerate(where):
                    if p is not None and id(p) not in had:
                        rec = story._pokemon_record(p)
                        rec["form"] = "therian"
                        where[i] = story._load_pokemon(rec, game.loader)
        if m in legends:
            dr["sent"].append(m)
        lines.append(said.replace("!", " (in a Dream Ball, Lv %d)!" % lv, 1))
    for k, n in data["items"].items():
        key = ITEMS[int(k)]
        story.inventory[key] = story.inventory.get(key, 0) + n
        lines.append("%s x%d went into the Bag." % (item_name(int(k)), n))
    dr["data"] = {"mons": left, "legends": [], "items": {}}
    if left:
        lines.append("(%d Pokemon stayed in the research data: only six can be sent at a time.)" % len(left))
    return lines or ["There is no research data to send."]


_TEXT = None


def _text():
    global _TEXT
    if _TEXT is None:
        try:
            p = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "dream_radar_text.json")
            _TEXT = json.load(open(p, encoding="utf-8"))
        except Exception:
            _TEXT = {}
    return _TEXT


def say(key, group="Event", n=None):
    """One of the app's own lines, its control codes made plain: pages split at [0.4]."""
    s = _text().get(group, {}).get(key, "")
    s = s.replace("[0.3]", "").replace("[2.1]", "the Beam button").replace("[2.8]", "").replace("é", "e")
    if n is not None:
        s = s.replace("[3.3]", str(n))
    pages = []
    for page in s.split("[0.4]"):
        while "[" in page and "]" in page[page.index("["):]:
            a = page.index("["); b = page.index("]", a)
            page = page[:a] + page[b + 1:]
        page = " ".join(page.split())
        if page:
            pages.append(page)
    return pages


def can_open(game):
    """The C-Gear's Dream Radar: today's Unova (the app ran beside Black 2 / White 2)."""
    story = game.story_manager
    region = str(story.get_current_region() or "").upper()
    area = str(getattr(story, "current_area_key", "") or "")
    return region == "UNOVA" and not area.startswith("PAST_")


def open_radar(bag_or_state, back, then):
    from src.states.dream_radar import DreamRadarState
    game = bag_or_state.game
    game.change_state(DreamRadarState(game, back, then=then))
