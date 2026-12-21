"""The Pokétch (Platinum's Pokémon Watch; Sinnoh G5, 12-14): the Pokétch Company president's gift in Jubilife for the
three clowns' Coupons (the town's "Pokétch Company" option sets "got_poketch"). Opened from the MENU (POKETCH), drawn
by src/states/poketch.py: its apps one at a time, the red button for the next.

The apps and where Platinum gives them (Bulbapedia's Platinum walkthrough, parts 3-6, saved in sources/sinnoh; the
givers' own lines in sinnoh_map_tools/out/people). Here each comes at the same point of the journey, without the trip
to its giver:
- Digital Watch: the Pokétch's own first app.
- Dowsing Machine: Dawn / Lucas at the foot of Mt. Coronet on Route 207 (with the VS Seeker) - on reaching Route 207.
  Tap the screen: buried items near where you tap show up (the map's "hidden" items not found yet).
- Friendship Checker: the woman in Eterna City's Pokemon Center - on reaching Eterna City. Tap a Pokemon: its hearts.
- Berry Searcher: the girl in the Berry Master's house on Route 208 - on reaching Route 208. This map's soft soil
  (a route's patches, a town's "berry_soil") and how each plant is coming along.
- Day-Care Checker: the Day Care fan in Solaceon Town - on reaching Solaceon. Who's at the Day Care, their levels, an Egg.
- Marking Map: the president again, after the Relic Badge (Hearthome) - with the Relic Badge. Sinnoh's map: where you
  are, the roaming Pokemon (src/world/roamers.py, once Sinnoh's roam), and six marks to put anywhere.
State: story_flags "poketch_app" (the app showing), "poketch_seen" [apps already announced], "poketch_marks"
{mark: [x, y]} (the Marking Map's marks, on the region map picture's pixels)."""
import time

APPS = (("WATCH", "Digital Watch"), ("DOWSING", "Dowsing Machine"), ("FRIENDSHIP", "Friendship Checker"),
        ("BERRY", "Berry Searcher"), ("DAYCARE", "Day-Care Checker"), ("MARKING", "Marking Map"))
NAMES = dict(APPS)
# (what unlocks each app: a place reached, or a badge - where Platinum hands it over)
UNLOCK = {"DOWSING": ("visited", "SINNOH_ROUTE_207"), "FRIENDSHIP": ("visited", "ETERNA_CITY"),
          "BERRY": ("visited", "SINNOH_ROUTE_208"), "DAYCARE": ("visited", "SOLACEON_TOWN"),
          "MARKING": ("badge", "RELIC")}
FROM = {"DOWSING": "Professor Rowan's assistant gave you the Dowsing Machine app on Route 207!",
        "FRIENDSHIP": "A woman in Eterna's Pokemon Center gave you the Friendship Checker app!",
        "BERRY": "A girl at the Berry Master's house gave you the Berry Searcher app!",
        "DAYCARE": "A Day Care fan in Solaceon gave you the Day-Care Checker app!",
        "MARKING": "The Pokétch Company sent you the Marking Map app!"}
MARKS = ("circle", "triangle", "square", "heart", "star", "diamond")   # (Platinum's six marks)
DOWSE_RADIUS = 4          # (tiles around the spot you tap)
VIEW_W, VIEW_H = 16, 12   # (the dowsing and Berry screens: 16 x 12 tiles around you, the DS screen's 256 x 192)


def has_poketch(story):
    return bool(story.story_flags.get("got_poketch")) or story.inventory.get("POKETCH", 0) > 0


def _badges(story):
    out = set()
    for names in (getattr(story, "badges", None) or {}).values():
        out |= {str(n).upper() for n in names or []}
    return out


def unlocked(story):
    """The apps you have, in the Pokétch's order."""
    out = []
    for key, _name in APPS:
        how = UNLOCK.get(key)
        if how is None or (how[0] == "visited" and story.story_flags.get(f"visited_{how[1]}")) \
                or (how[0] == "badge" and how[1] in _badges(story)):
            out.append(key)
    return out


def new_apps(story):
    """Apps you have that the Pokétch hasn't announced yet (each once); marks them seen."""
    seen = story.story_flags.setdefault("poketch_seen", [])
    have = unlocked(story)
    fresh = [k for k in have if k not in seen and k in FROM]
    seen.extend(k for k in have if k not in seen)
    return fresh


def opener(game):
    """The MENU's POKETCH: a callback, or None before you have one."""
    if not has_poketch(game.story_manager):
        return None

    def open_it():
        from src.states.poketch import PoketchState
        game.change_state(PoketchState(game, game.current_state))
    return open_it


# ------------------------------------------------------------------ what the apps read from the map you're on
def world_of(state):
    """The walked map behind the menus (a town or room, or a route): the first state back that has you on it."""
    seen = set()
    while state is not None and id(state) not in seen:
        seen.add(id(state))
        if getattr(state, "run", None) is not None and hasattr(state.run, "player"):
            return state
        if getattr(state, "player", None) is not None and hasattr(state, "area_key") and hasattr(state, "grid"):
            return state
        state = getattr(state, "previous_state", None)
    return None


def here(state):
    """(x, y) you stand on, or None."""
    if state is None:
        return None
    if getattr(state, "run", None) is not None:
        return tuple(state.run.player)
    return tuple(state.player)


def hidden_items(story, state):
    """[(x, y)] of this map's buried items not found yet (read as the Itemfinder reads them: src/world/itemfinder.py)."""
    from src.world import daily_hidden
    if state is None:
        return []
    area = getattr(state, "area_key", "")
    if getattr(state, "run", None) is not None:
        run = state.run
        m = run.recipe.get("art") or {}
        m = (m["floors"][run.index] if run.index < len(m["floors"]) else {}) if m.get("floors") else m
        hidden = m.get("hidden") or {}
        flag = lambda x, y: f"hidden_{area}_{run.index}_{x}_{y}"
    else:
        hidden = state._hidden_now() if hasattr(state, "_hidden_now") else {}
        room = getattr(state, "room", None) or ""
        flag = lambda x, y: f"hidden_{area}_{room}_{x}_{y}"
    out = []
    for key in hidden or {}:
        try:
            x, y = (int(v) for v in str(key).split(","))
        except ValueError:
            continue
        if not daily_hidden.found(story, flag(x, y)):
            out.append((x, y))
    return out


def dowse(items, spot, radius=DOWSE_RADIUS):
    """The items within `radius` tiles of the tapped spot (Platinum's Dowsing Machine: tap, and it ripples out)."""
    return [(x, y) for x, y in items if abs(x - spot[0]) + abs(y - spot[1]) <= radius]


def soil(story, state):
    """[(x, y, stage)] of this map's soft soil: stage None (empty), 0-3 growing, 4 ripe (src/world/berries.py)."""
    from src.world import berries
    if state is None:
        return []
    area = getattr(state, "area_key", "")
    if getattr(state, "run", None) is not None:
        spots = dict(getattr(state, "_soil", {}) or {})
    elif getattr(state, "room", None):
        spots = {}
    else:
        spots = {(int(x), int(y)): b for x, y, b in (getattr(state, "town_map", None) or {}).get("berry_soil") or []}
    return [(x, y, berries.stage(berries.record(story, area, (x, y), first))) for (x, y), first in sorted(spots.items())]


def ground(state):
    """walkable(x, y) for the screens' faint map, or None."""
    if state is None:
        return None
    if getattr(state, "run", None) is not None:
        floor = state.run.floor
        return lambda x, y: floor.inside(x, y) and floor.walkable(x, y)
    grid = getattr(state, "grid", None) or []
    open_ground = set('.s"f,apdeNXv^<>D')
    return lambda x, y: 0 <= y < len(grid) and 0 <= x < len(grid[y]) and grid[y][x] in open_ground


def friendship(mon):
    """0-3 hearts: how close a Pokemon feels to you (Platinum's Friendship Checker; here its friendship - catches made
    with it along, src/pokemon/evolution.py FRIENDSHIP_CATCHES - or its Amie affection, whichever is further on)."""
    from src.pokemon import evolution
    f = int(getattr(mon, "friendship", 0) or 0) / max(1, evolution.FRIENDSHIP_CATCHES)
    a = int(getattr(mon, "affection", 0) or 0) / 150
    k = max(f, a)
    return 3 if k >= 1 else 2 if k >= 0.5 else 1 if k > 0 else 0


FRIEND_LINES = {3: "It really likes you! It must be happy with you.", 2: "It's getting comfortable with you.",
                1: "It's starting to get used to you.", 0: "It needs to spend more time with you."}


def daycare(story):
    """(the Pokemon at this region's Day Care, an Egg waiting?) (src/pokemon/breeding.py)."""
    from src.pokemon import breeding
    dc = breeding.daycare(story)
    return list(dc.get("mons") or []), bool(dc.get("egg"))


def marks(story):
    return story.story_flags.setdefault("poketch_marks", {})


def put_mark(story, mark, xy):
    """Put a mark at xy on the map (the same spot again takes it off)."""
    m = marks(story)
    if m.get(mark) == [int(xy[0]), int(xy[1])]:
        m.pop(mark)
    else:
        m[mark] = [int(xy[0]), int(xy[1])]


def roamers_on_map(story):
    """[(species, [x, y])] of Sinnoh's roaming Pokemon where the Poketch's map shows them (none till they roam)."""
    try:
        from src.world import roamers
        return list(roamers.markers(story, "SINNOH", roamers.POKETCH_AT))
    except Exception:
        return []


def clock_text(now=None):
    t = time.localtime(now)
    return f"{t.tm_hour:02d}:{t.tm_min:02d}"
