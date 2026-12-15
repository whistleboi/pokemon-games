"""The Pokewalker (HeartGold / SoulSilver; Johto gaps 12-14). Ours lives in the Bag (Elm's aide hands it over in New Bark):
there is no step counter to clip on, so the steps are the ones you walk in the game.

Send a Pokemon on a Stroll along one of the courses (assets/data/pokewalker_courses.json - Bulbapedia's course pages, read by
kanto_handoff/johto_map_tools/j_pokewalker.py). It leaves your team. While it strolls every step you take counts: 1 watt a 20
steps, and the steps you've walked today (from midnight) decide which of the course's Pokemon and items can turn up - a
Pokemon of a course's favoured type needs a quarter fewer for its Pokemon. Spend watts on the Poke Radar (10: find and catch
one of the course's Pokemon) and Dowsing (3: find one of its items): up to three of each are held till you bring your Pokemon
home. Back home it gains a point of experience a step (one level at most, and it doesn't evolve or learn moves that way), and
1 friendship for 5000 steps or more; what it caught and found comes too, and the watts collected unlock the next course - one a
Stroll, as the game does (the later ones only with the National Pokedex). Night Sky's Edge opens when you own a Jirachi;
Beyond the Sea and the event courses (the game's downloads) stay shut.
State: story flags "pokewalker" (the Stroll), "pokewalker_total" (every watt brought home), "pokewalker_open" (courses opened).
The Poke Radar and Dowsing screens: src/states/systems/pokewalker_screens.py."""
import json
import os
import random

ITEM = "POKEWALKER"
_DATA = {}
EVENT_HANDLES = ("gift_item", "flag")


def event(state, ev, lines, show):
    """Elm's aide in New Bark: the Potions (as before) and the Pokewalker - also for a game that had the Potions already."""
    story = state.game.story_manager
    flags = story.story_flags
    out = []
    if not flags.get("got_potions_elm_aide"):
        story.add_item("POTION", 5)
        flags["got_potions_elm_aide"] = True
        out += ["Elm's aide: You're off to see Mr. Pokemon? Then you'll want these, in case your Pokemon gets hurt.",
                "You got 5 Potions!"]
    if not story.inventory.get(ITEM):
        story.add_item(ITEM, 1)
        out += ["Elm's aide: And the Professor wants you to have this: a Pokewalker! Send a Pokemon on a Stroll in it,",
                "Elm's aide: and every step you take counts. Your Pokemon finds things, meets Pokemon, and comes home stronger.",
                "You got the Pokewalker! It's in your Bag."]
    show(out or ["Elm's aide: Use a Potion when your Pokemon is hurt. Good luck out there!"])


def data():
    if not _DATA:
        p = os.path.join("assets", "data", "pokewalker_courses.json")
        _DATA.update(json.load(open(p, encoding="utf-8")))
    return _DATA


def courses():
    return data()["courses"]


def rules():
    return data()["rules"]


def _today():
    from src.world import johto_phone
    return johto_phone.now().strftime("%Y-%m-%d")


def state(story):
    """The Stroll now ({} when no Pokemon is out), its today's steps reset at midnight."""
    st = story.story_flags.setdefault("pokewalker", {})
    if st.get("mon") and st.get("day") != _today():
        st["day"], st["today"] = _today(), 0
    return st


def strolling(story):
    return bool(story.story_flags.get("pokewalker", {}).get("mon"))


def _natdex(story):
    return bool(story.story_flags.get("unlocked_national_dex"))


def _owns(story, pid):
    mons = list(story.player_team) + list(getattr(story, "pc_pokemon", []) or [])
    for st in (getattr(story, "region_stores", {}) or {}).values():
        mons += list(st.get("team") or []) + list(st.get("pc") or [])
    return any(p is not None and int(getattr(p, "id", 0) or 0) == pid for p in mons)


def is_open(story, i):
    c = courses()[i]
    if c["unlock"] == "default" and not c["watts"]:
        return True
    if c["name"] == "Night Sky's Edge":   # (the game: when a Jirachi comes into your game)
        return _owns(story, 385)
    return i in (story.story_flags.get("pokewalker_open") or [])


def open_courses(story):
    return [i for i in range(len(courses())) if is_open(story, i)]


def next_course(story):
    """The next course the watts brought home can open (in the game's order), or None."""
    total = int(story.story_flags.get("pokewalker_total", 0))
    for i, c in enumerate(courses()):
        if is_open(story, i) or c["unlock"] not in ("default", "ndex"):
            continue
        if c["unlock"] == "ndex" and not _natdex(story):
            return None
        return i if total >= c["watts"] else None
    return None


def favoured(mon, course):
    return any(str(t).upper() in course["types"] for t in (getattr(mon, "types", None) or []))


def _mon_types(game, rec):
    try:
        from src.pokemon.data import Pokemon
        return list(Pokemon(game.loader.fetch_specific(int(rec["id"])), game.assets).types or [])
    except Exception:
        return []


def send(game, mon, i):
    """Send a team Pokemon on course i. Returns the lines."""
    story = game.story_manager
    if mon not in story.player_team or len([p for p in story.player_team if p]) < 2:
        return ["You need another Pokemon with you to send this one on a Stroll."]
    c = courses()[i]
    st = story.story_flags["pokewalker"] = {
        "mon": story._pokemon_record(mon), "course": i, "steps": 0, "earned": 0,
        "watts": int(story.story_flags.get("pokewalker", {}).get("watts", 0) or 0),   # (the device keeps its watts)
        "day": _today(), "today": 0, "caught": [], "found": [], "fav": favoured(mon, c),
        # (the game picks one Pokemon of each group for the whole Stroll, 12-14 Bulbapedia)
        "picks": {g: random.choice([k for k, p in enumerate(c["pokemon"]) if p["group"] == g] or [0]) for g in "ABC"}}
    story.player_team.remove(mon)
    return [f"{mon.name} set off on a Stroll to {c['name']}!", f"\"{c['text']}\""] if c.get("text") else [f"{mon.name} set off on a Stroll to {c['name']}!"]


def on_step(game):
    """A step in the game, while a Pokemon is out on a Stroll: its steps, today's steps and the watts."""
    story = getattr(game, "story_manager", None)
    if story is None or not strolling(story):
        return
    st = state(story)
    st["steps"] = int(st.get("steps", 0)) + 1
    st["today"] = int(st.get("today", 0)) + 1
    if st["steps"] % rules()["steps_per_watt"] == 0:
        st["watts"] = int(st.get("watts", 0)) + 1
        st["earned"] = int(st.get("earned", 0)) + 1


def walker_mon(game):
    """The strolling Pokemon (a copy, read from the Stroll), or None."""
    st = game.story_manager.story_flags.get("pokewalker", {})
    if not st.get("mon"):
        return None
    return game.story_manager._load_pokemon(st["mon"], game.loader)


def _new_mon(game, rec):
    from src.pokemon.data import Pokemon
    mon = Pokemon(game.loader.fetch_specific(int(rec["id"])), game.assets, size_mult=2.5)
    mon.level = int(rec["level"])
    mon.xp = 0
    known = set(json.load(open(os.path.join("assets", "data", "moves.json"), encoding="utf-8")))
    mv = [m for m in rec.get("moves", []) if m in known]
    if mv:
        mon.moves = mv
        mon.pp = {}
    if rec.get("gender") in ("M", "F"):
        mon.gender = rec["gender"]
    mon.current_hp = mon.get_max_hp()
    return mon


def _home(game, mon):
    story = game.story_manager
    mon.caught_region = mon.caught_region if getattr(mon, "caught_region", None) else story.get_current_region()
    if len([p for p in story.player_team if p]) < 6:
        story.player_team.append(mon)
        return "team"
    slot = next((k for k, p in enumerate(story.pc_pokemon) if p is None), None)
    if slot is None:
        story.pc_pokemon.append(mon)
    else:
        story.pc_pokemon[slot] = mon
    return "PC"


def bring_home(game):
    """Return from the Stroll: the Pokemon, what it caught and found, the watts; maybe a course opens. Returns the lines."""
    story = game.story_manager
    st = state(story)
    if not st.get("mon"):
        return ["No Pokemon is out on a Stroll."]
    mon = story._load_pokemon(st["mon"], game.loader)
    steps = int(st.get("steps", 0))
    lines = [f"{mon.name} came home from its Stroll! ({steps:,} steps)"]
    before = mon.level
    mon.gain_xp(steps, cap=mon.level + 1)   # (a point a step, one level at most - the rest is lost, as the game)
    mon.evo_due = False                     # (it doesn't evolve from a Stroll)
    if mon.level > before:
        lines.append(f"{mon.name} grew to Lv. {mon.level}!")
    if steps >= rules()["friendship_steps"]:
        from src.pokemon import items
        items.friend_gain(mon, 1)
    where = _home(game, mon)
    if where == "PC":
        lines.append(f"{mon.name} was sent to the PC.")
    for rec in st.get("caught", []):
        p = _new_mon(game, rec)
        p.caught_region = story.get_current_region()
        game.data.mark_seen(p.id)
        game.data.add_pokemon(p)
        lines.append(f"{p.name} (Lv. {p.level}) came along too! It went to your {_home(game, p)}.")
    for it in st.get("found", []):
        story.add_item(it, 1)
        from src.pokemon import items
        lines.append(f"You got the {items.display_name(it) if hasattr(items, 'display_name') else it.replace('_', ' ').title()}!")
    story.story_flags["pokewalker_total"] = int(story.story_flags.get("pokewalker_total", 0)) + int(st.get("earned", 0))
    lines.append(f"{int(st.get('earned', 0)):,} watts collected ({story.story_flags['pokewalker_total']:,} in all).")
    nxt = next_course(story)
    if nxt is not None:
        story.story_flags.setdefault("pokewalker_open", []).append(nxt)
        lines.append(f"A new course opened: {courses()[nxt]['name']}!")
    story.story_flags["pokewalker"] = {"watts": int(st.get("watts", 0))}
    return lines


# ---------------------------------------------------------------- what turns up (the Poke Radar and Dowsing use these)
def reachable(st, course, group):
    """The Stroll's Pokemon of a group, if today's steps reach it (a quarter fewer for a favoured-type walker), else None."""
    k = st.get("picks", {}).get(group)
    if k is None or k >= len(course["pokemon"]):
        return None
    p = course["pokemon"][k]
    need = p["steps"] * (1 - rules()["favoured_step_cut"]) if st.get("fav") else p["steps"]
    return p if int(st.get("today", 0)) >= need else None


def radar_find(st, course, rounds, rng=random):
    """The Pokemon a Poke Radar run of `rounds` cleared rounds meets: 1 group C, 2 C or B, 3 B or A, 4 A (Bulbapedia), the
    rarer one only by its chance and when today's steps reach it; else the next commoner one there is."""
    want = {1: ["C"], 2: ["B", "C"], 3: ["A", "B"], 4: ["A"]}[max(1, min(4, rounds))]
    for g in want:
        p = reachable(st, course, g)
        if p and (g == want[-1] or rng.random() * 100 < (p["chance"] or 50)):
            return p
    for g in "CBA":
        p = reachable(st, course, g)
        if p:
            return p
    return None


def dowse_item(st, course, rng=random):
    """The item a Dowsing run hides: one of the course's items the day's steps reach, weighed by its chance."""
    today = int(st.get("today", 0))
    ok = [it for it in course["items"] if today >= it["steps"]]
    if not ok:
        return None
    return rng.choices([it["item"] for it in ok], [max(1, it["chance"] or 1) for it in ok])[0]


def spend(story, w):
    st = state(story)
    if int(st.get("watts", 0)) < w:
        return False
    st["watts"] = int(st["watts"]) - w
    return True


def keep(story, kind, thing):
    """Hold a caught Pokemon ("caught") or a found item ("found"): three at most - the oldest goes. Returns what was let go."""
    st = state(story)
    lst = st.setdefault(kind, [])
    lst.append(thing)
    if len(lst) > rules()["hold_pokemon" if kind == "caught" else "hold_items"]:
        return lst.pop(0)
    return None


# ---------------------------------------------------------------- the menu (from the Bag)
def _say(game, back, lines):
    if hasattr(back, "_back_to_bag"):
        back._back_to_bag(None)
    else:
        game.change_state(back)
    if lines:
        game.show_dialogue(lines)


def status_lines(game):
    story = game.story_manager
    st = state(story)
    if not st.get("mon"):
        return [f"The Pokewalker: no Pokemon is out. {int(st.get('watts', 0)):,} watts on it, {int(story.story_flags.get('pokewalker_total', 0)):,} brought home."]
    c = courses()[st["course"]]
    name = st["mon"].get("nickname") or st["mon"].get("name") or "Your Pokemon"
    return [f"{name} is on a Stroll at {c['name']}. {int(st['steps']):,} steps, {int(st.get('today', 0)):,} of them today.",
            f"Watts: {int(st.get('watts', 0)):,}. Caught {len(st.get('caught', []))}/3, found {len(st.get('found', []))}/3."]


def open_walker(game, back):
    from src.states.systems.pick_list import PickListState
    story = game.story_manager
    st = state(story)
    r = rules()
    if st.get("mon"):
        rows = [(f"POKE RADAR ({r['radar_watts']} W)", "radar"), (f"DOWSING ({r['dowse_watts']} W)", "dowse"),
                ("CHECK", "check"), ("RETURN FROM STROLL", "home")]

        def picked(v):
            if v is None:
                return
            if v == "check":
                return _say(game, back, status_lines(game))
            if v == "home":
                lines = bring_home(game)
                game.data.save()
                return _say(game, back, lines)
            from src.states.systems import pokewalker_screens as scr
            cost = r["radar_watts"] if v == "radar" else r["dowse_watts"]
            if not spend(story, cost):
                return _say(game, back, [f"Not enough watts: that takes {cost}, and the Pokewalker has {int(st.get('watts', 0))}."])
            game.change_state((scr.RadarState if v == "radar" else scr.DowseState)(game, back))
        return game.change_state(PickListState(game, back, f"POKEWALKER  {int(st.get('watts', 0)):,} W", rows, picked))

    rows = [(f"{c['name'].upper()}", i) for i, c in enumerate(courses()) if is_open(story, i)]

    def course_picked(i):
        if i is None:
            return
        team = [p for p in story.player_team if p and not p.__dict__.get("is_egg")]
        mrows = [(f"{p.name} Lv{p.level}" + ("  (favoured)" if favoured(p, courses()[i]) else ""), k) for k, p in enumerate(team)]

        def mon_picked(k):
            if k is None:
                return
            lines = send(game, team[k], i)
            game.data.save()
            _say(game, back, lines)
        game.change_state(PickListState(game, back, "WHO GOES?", mrows, mon_picked))
    game.change_state(PickListState(game, back, "PICK A COURSE", rows, course_picked))
