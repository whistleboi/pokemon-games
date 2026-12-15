"""Hisui's research tasks (Legends: Arceus's Pokedex tasks; Hisui canon gaps G11, 12-15).

The game's own task table (assets/data/hisui_research.json, dev/builders/hisui_research.py): each species' tasks, each a
row of goals ("caught 1, 2, 4, 10, 15") worth 10 points a goal (20 for the double-arrow ones; Arceus's 100). A goal is
worth points / 10 research levels; level 10 = Complete (+100 points), every goal = Perfect. Counts gather before a
species is caught, as in the game, and only a caught species' goals are credited.

What counts (story_flags["hi_research"]["n"][species][task]):
- a catch on a walked Hisui map (watched from the encounter: tick / watch): caught; an alpha; large / small (its size,
  rolled at the catch: over 195 / 59 or less, the size classes' XL+ / XS-); heavy / light (a weight roll of its own, the
  same scale - ours: we keep no weight); the time of day (game_clock: morning, day = midday, evening, night + late
  night; "daylight" = all but night); in the air (a Flying type, the throw hooks' "flying"); unseen (it hadn't noticed
  you); its forms (each form / gender-different look caught, counted once);
- in a Hisui battle (attach: the battle's _use_move, wrapped on the battle only): a move it used that worked ("seen it
  use"), an Agile / Strong Style move; a foe knocked out ("defeated", by the battle's own on_faint hook on the foe) and the
  type of the move that last hit it;
- an evolution (the "evolved" Feat count rising: whichever party slots changed species - both species count);
- at a report: the request tasks (hi_rq<n>_done) and Arceus's part (Arceus caught).
Sleeping, food, stun items, Scatter Bangs, Pokeshi Dolls and leaping out of trees / ore / snow / leaves / tussocks need
the field actions the walked maps don't have yet (G11b): those tasks show, at 0 - every species still reaches level 10.

Points are credited when you report to Professor Laventon (Galaxy Hall 1F: {"world": "hisui_research", "report": true}).
Ranks: the story's beats give stars 1-6 as they always have (hisui_story "rank"); past the sixth, Cyllene promotes you
on research points alone ({"world": "hisui_research", "promote": true}, condition "world:hisui_research:promote"), at
the game's own thresholds (15,000 / 20,000 / 30,000 / 60,000), with the game's gifts for the ninth and full stars.
Arceus and every non-mythical species Complete: Cyllene's Shiny Charm (condition "shiny_charm", event "shiny_charm").
"""
import json
import os
import random

REGION = "HISUI"
KEY = "hi_research"
LEVEL_MAX = 10
COMPLETE_BONUS = 100
STORY_TOP = 6                         # (stars 1-6: the story's own beats; points promote past it)
RANK_GIFTS = {9: {"RARE_CANDY": 10, "GRIT_PEBBLE": 20}, 10: {"RARE_CANDY": 20, "GRIT_ROCK": 10}}   # (the game's)
LARGE, SMALL = 195, 59                # (size over / at most: the size classes' XL and up, XS and down)
NOT_FOR_CHARM = {489, 490, 491, 492, 493}   # (the mythicals: Phione, Manaphy, Darkrai, Shaymin; Arceus counts apart)
ARCEUS = 493
TIMES = {"morning": "morning", "day": "midday", "evening": "evening", "night": "night", "late_night": "night"}
FIELD_ONLY = ("catch_sleeping", "give_food", "stun_with_items", "scare_with_scatter_bang", "lure_with_pokeshi",
              "leap_from_trees", "leap_from_leaves", "leap_from_snow", "leap_from_ore", "leap_from_tussocks")
_WEIGHT_RNG = random.Random()

_DATA = None
_PARTY = {}                           # (id(story) -> (evolved count, [species by party slot]))


def data():
    global _DATA
    if _DATA is None:
        with open(os.path.join("assets", "data", "hisui_research.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def ranks():
    return data()["ranks"]


def tasks(sid):
    return data()["tasks"].get(str(int(sid)), [])


def labels():
    return data().get("labels", {})


def label(t, game=None, sid=None):
    """A task's line in the game's own words ("Times you've seen it use Gust")."""
    lb = labels()
    kind, what = t[0], t[1]
    if kind == "catch_at_time":
        return lb.get("time:" + str(what), "Number caught")
    if kind == "species_quest":
        return lb.get("quest:%d" % int(sid or 0), lb.get("unknown", "Method unknown"))
    s = lb.get(kind, kind.replace("_", " ").capitalize())
    if "{move}" in s:
        name = str(what or "").replace("-", " ").title()
        try:
            name = (game.assets.moves.get(str(what).upper()) or {}).get("name") or name
        except Exception:
            pass
        s = s.replace("{move}", name)
    return s.replace("{type}", str(what or "").title())


def _here(story):
    try:
        return story.get_current_region() == REGION
    except Exception:
        return False


def _store(story):
    st = story.story_flags.setdefault(KEY, {})
    for k, v in (("n", {}), ("paid", {}), ("done", []), ("points", 0), ("forms", {})):
        st.setdefault(k, v)
    return st


def species(mon):
    """Its species for research: a regional form counts as its species (Hisuian Growlithe is Growlithe's entry)."""
    from src.pokemon.evolution import base_id
    try:
        return int(base_id(mon))
    except Exception:
        return int(getattr(mon, "id", 0) or 0)


def _key(move):
    from src.world.hisui_styles import key
    return key(move)


# ------------------------------------------------------------------------------------------------ counting
def _matches(t, kind, what):
    if t[0] != kind:
        return False
    if kind == "use_move":
        return t[1] == _key(what)
    if kind == "defeat_with_type":
        return t[1] == str(what or "").upper()
    if kind == "catch_at_time":
        return t[1] == what or (t[1] == "daylight" and what in ("morning", "midday", "evening"))
    return True


def note(story, sid, kind, what=None, n=1):
    """n more of a kind of task done for a species (every task of that kind it has; a move or type must match)."""
    if not _here(story) or not sid:
        return 0
    ts = tasks(sid)
    hit = 0
    for i, t in enumerate(ts):
        if _matches(t, kind, what):
            cnt = _store(story)["n"].setdefault(str(int(sid)), {})
            cnt[str(i)] = cnt.get(str(i), 0) + n
            hit += 1
    return hit


def _set(story, sid, kind, value):
    for i, t in enumerate(tasks(sid)):
        if t[0] == kind:
            cnt = _store(story)["n"].setdefault(str(int(sid)), {})
            cnt[str(i)] = max(cnt.get(str(i), 0), int(value))


def count(story, sid, i):
    return int(_store(story)["n"].get(str(int(sid)), {}).get(str(i), 0))


def _form_key(mon):
    form = str(getattr(mon, "form", None) or "normal")
    g = getattr(mon, "gender", None)
    return form + ("/" + str(g) if g in ("M", "F", "male", "female") else "")


def caught(story, mon, info=None):
    """A Pokemon caught in Hisui: its catch tasks (info: what the map saw - alpha, noticed, flying, part of the day)."""
    if not _here(story) or mon is None:
        return
    if getattr(mon.__dict__.get("on_faint"), "_hi_rs", False):
        mon.__dict__.pop("on_faint", None)   # (ours now: the battle's knock-out hook goes)
    info = info or {}
    sid = species(mon)
    note(story, sid, "catch")
    if info.get("alpha", getattr(mon, "alpha", False)):
        note(story, sid, "catch_alpha")
    size = getattr(mon, "size", None)
    if size is not None:
        if int(size) > LARGE:
            note(story, sid, "catch_large")
        elif int(size) <= SMALL:
            note(story, sid, "catch_small")
    weight = _WEIGHT_RNG.randint(0, 128) + _WEIGHT_RNG.randint(0, 127)   # (data.roll_size's own spread)
    if weight > LARGE:
        note(story, sid, "catch_heavy")
    elif weight <= SMALL:
        note(story, sid, "catch_light")
    part = info.get("part")
    if part is None:
        from src.world import game_clock
        part = game_clock.part()
    note(story, sid, "catch_at_time", TIMES.get(part, part))
    if info.get("flying"):
        note(story, sid, "catch_in_air")
    if not info.get("noticed", True):
        note(story, sid, "catch_unseen")
    forms = _store(story)["forms"].setdefault(str(sid), [])
    fk = _form_key(mon)
    if fk not in forms:
        forms.append(fk)
    _set(story, sid, "forms", len(forms))


def _snapshot(ds, mover):
    from src.world import game_clock, hisui_grit
    mon = getattr(mover, "payload", None)
    hooks = hisui_grit.throw_hooks(ds, mover)
    return {"alpha": bool(getattr(mon, "alpha", False)), "noticed": bool(hooks.get("noticed")),
            "flying": bool(hooks.get("flying")), "part": game_clock.part()}


def watch(ds, mover):
    """A wild Pokemon met on the map (an encounter, or a battle starting): what's needed to count its catch later."""
    if mover is None or getattr(mover, "payload", None) is None:
        return
    st = ds.__dict__.setdefault("_hi_rs", {})
    if st.get("mover") is not mover:
        st["mover"], st["info"] = mover, _snapshot(ds, mover)


def tick(ds):
    """Each frame on a walked Hisui map (hisui_field.tick): the met Pokemon's catch, once it's over; evolutions."""
    story = ds.game.story_manager
    enc = getattr(ds, "encounter", None)
    if enc is not None:
        watch(ds, enc)
    st = ds.__dict__.get("_hi_rs") or {}
    mover = st.get("mover")
    if mover is not None and enc is not mover and getattr(ds, "mode", "MAP") == "MAP":
        st.pop("mover", None)
        info = st.pop("info", None)
        mon = getattr(mover, "payload", None)
        if mon is not None and getattr(mon, "caught_ball", None) and not getattr(mon, "_hi_rs_counted", False):
            mon._hi_rs_counted = True
            caught(story, mon, info)
    _evolutions(story)


def _evolutions(story):
    try:
        n = int(story.__dict__.get("feat_counts", {}).get(REGION, {}).get("evolved", 0))
    except Exception:
        return
    team = [species(p) if p is not None else 0 for p in (story.player_team or [])]
    was = _PARTY.get(id(story))
    _PARTY[id(story)] = (n, team)
    if was is None or n <= was[0]:
        return
    for i, sid in enumerate(team):
        old = was[1][i] if i < len(was[1]) else 0
        if old and sid and old != sid:
            note(story, old, "evolve")
            note(story, sid, "evolve")


# ------------------------------------------------------------------------------------------------ battles
def attach(battle):
    """A Hisui battle (wild: hisui_grit.wild_battle; a Trainer's: overworld/common.py): its moves and knockouts count.
    Wraps this battle's own _use_move (never the class)."""
    try:
        story = battle.game.story_manager
    except Exception:
        return
    if not _here(story) or battle.__dict__.get("_hi_rs_on"):
        return
    battle._hi_rs_on = True
    battle._hi_rs_down = set()
    battle._hi_rs_type = {}
    for foe in (getattr(battle, "opponent_team", None) or [getattr(battle, "opponent_pokemon", None)]):
        _on_faint(battle, story, foe)
    orig = battle._use_move

    def _use_move(attacker, defender, name, *a, **k):
        before = _hp(battle, defender)
        out = orig(attacker, defender, name, *a, **k)
        try:
            _after_move(battle, story, attacker, defender, name, before, out)
        except Exception:
            pass
        return out
    battle._use_move = _use_move


def _on_faint(battle, story, foe):
    """The battle's own knock-out hook on the foe (battle._foe_on_faint: "on_faint", Systems 2's): counts it defeated
    when it really goes down - a hook already there (a Noble's) is asked first and kept."""
    if foe is None:
        return
    prev = foe.__dict__.get("on_faint")
    if getattr(prev, "_hi_rs", False):
        return

    def hook(b):
        got = prev(b) if callable(prev) else False
        if not got:
            try:
                _defeated(b, story, foe)
            except Exception:
                pass
        return got
    hook._hi_rs = True
    foe.on_faint = hook


def _defeated(battle, story, foe):
    if id(foe) in battle._hi_rs_down:
        return
    battle._hi_rs_down.add(id(foe))
    sid = species(foe)
    note(story, sid, "defeat")
    t = battle._hi_rs_type.get(id(foe))
    if t:
        note(story, sid, "defeat_with_type", t)


def _hp(battle, mon):
    if mon is None:
        return 0
    try:
        return battle._hp(mon)
    except Exception:
        return getattr(mon, "current_hp", 0)


def _move_type(battle, name):
    d = getattr(battle, "_mv_last_d", None) or {}
    if d.get("type"):
        return str(d["type"]).upper()
    try:
        return str((battle.game.assets.moves.get(str(name).upper()) or {}).get("type") or "").upper()
    except Exception:
        return ""


def _after_move(battle, story, attacker, defender, name, before, out):
    lines = out[1] if isinstance(out, tuple) and len(out) > 1 else []
    failed = False
    try:
        failed = bool(battle.vol(attacker).get("last_failed"))
    except Exception:
        pass
    a_sid = species(attacker) if attacker is not None else 0
    if a_sid and not failed:
        note(story, a_sid, "use_move", name)
        said = " ".join(str(x) for x in lines or [])
        if "Agile Style move" in said:
            note(story, a_sid, "agile_style")
        elif "Strong Style move" in said:
            note(story, a_sid, "strong_style")
    ours = any(defender is p for p in (story.player_team or []))
    dmg = out[0] if isinstance(out, tuple) and out else 0
    if defender is not None and not ours and dmg:
        battle._hi_rs_type[id(defender)] = _move_type(battle, name)   # (the move that hit it last: its knock-out's type)
        if not getattr(defender.__dict__.get("on_faint"), "_hi_rs", False):   # (a foe sent out later: its hook too)
            _on_faint(battle, story, defender)


# ------------------------------------------------------------------------------------------------ levels, reports
def _caught_species(story):
    fm = story.game.loader.area_data.get("FORM_MAP", {}) if getattr(story.game, "loader", None) else {}
    out = set()
    for v in (story.game.data.data.get("pokedex", {}) or {}).values():
        if isinstance(v, dict) and v.get("caught", True) and v.get("id") is not None:
            pid = int(v["id"])
            out.add(int((fm.get(str(pid)) or {}).get("id", pid)) if pid >= 2000 else pid)
    return out


def _sync(story):
    """The tasks counted from the story: requests done, Arceus's part."""
    flags = story.story_flags or {}
    for sid, n in data().get("quests", {}).items():
        if flags.get("hi_rq%d_done" % int(n)):
            _set(story, int(sid), "species_quest", 1)
    if ARCEUS in _caught_species(story):
        _set(story, ARCEUS, "part_of_arceus", 1)


def goals_met(t, c):
    return sum(1 for g in t[2] if c >= g)


def level_of(story, sid, paid=False):
    """Its research level (0-10): from goals reported (paid) or from all goals met so far."""
    ts = tasks(sid)
    pd = _store(story)["paid"].get(str(int(sid)), {})
    lv = 0
    for i, t in enumerate(ts):
        g = int(pd.get(str(i), 0)) if paid else goals_met(t, count(story, sid, i))
        lv += g * (int(t[3]) // 10)
    return min(LEVEL_MAX, lv)


def complete(story, sid):
    return int(sid) in [int(x) for x in _store(story)["done"]]


def perfect(story, sid):
    ts = tasks(sid)
    pd = _store(story)["paid"].get(str(int(sid)), {})
    return bool(ts) and all(int(pd.get(str(i), 0)) >= len(t[2]) for i, t in enumerate(ts))


def points(story):
    return int(_store(story)["points"])


def report(story):
    """Credit every caught species' new goals: [(species, level before, level after, points)], total points."""
    _sync(story)
    st = _store(story)
    have = _caught_species(story)
    rows, total = [], 0
    for sid in sorted(int(s) for s in data()["tasks"]):
        if sid not in have:
            continue
        ts = tasks(sid)
        pd = st["paid"].setdefault(str(sid), {})
        lv0 = level_of(story, sid, paid=True)
        got = 0
        for i, t in enumerate(ts):
            met = goals_met(t, count(story, sid, i))
            new = met - int(pd.get(str(i), 0))
            if new > 0:
                got += new * int(t[3])
                pd[str(i)] = met
        if not pd:
            st["paid"].pop(str(sid), None)
        lv1 = level_of(story, sid, paid=True)
        if lv1 >= LEVEL_MAX and sid not in st["done"]:
            st["done"].append(sid)
            got += COMPLETE_BONUS
        if got:
            rows.append((sid, lv0, lv1, got))
            total += got
    st["points"] = int(st["points"]) + total
    return rows, total


def rank_by_points(story):
    return max(i for i, need in enumerate(ranks()) if points(story) >= need)


def can_promote(story):
    from src.world import hisui_story
    r = hisui_story.rank(story)
    return STORY_TOP <= r < len(ranks()) - 1 and points(story) >= ranks()[r + 1]


def charm_ready(story):
    want = {int(s) for s in data()["tasks"]} - NOT_FOR_CHARM
    return complete(story, ARCEUS) and all(complete(story, s) for s in want)


# ------------------------------------------------------------------------------------------------ the region hooks
def condition(story, arg):
    if arg == "promote":
        return can_promote(story)
    if arg == "shiny_charm":
        return charm_ready(story) and not (story.story_flags or {}).get("hi_shiny_charm")
    if arg.startswith("complete:"):
        return complete(story, int(arg[9:]))
    return False


def _name(game, sid):
    try:
        return str(game.loader.fetch_specific(int(sid))["name"]).replace("-", " ").title()
    except Exception:
        return "#%d" % int(sid)


def _rating(story):
    """Professor Laventon's word on the Pokedex as it stands (ours, on how many entries are Complete)."""
    n = len(_store(story)["done"])
    if n >= 200:
        return "Laventon: Nearly every entry complete... You've written the book on Hisui's Pokemon!"
    if n >= 100:
        return "Laventon: Over a hundred complete entries! The Pokedex is becoming something truly special."
    if n >= 30:
        return "Laventon: Your entries are getting thorough. Keep studying each one up close!"
    if n >= 1:
        return "Laventon: A complete entry or two already. That's the spirit of research!"
    return "Laventon: Catch, battle and watch them closely - every task fills in an entry."


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    if ev.get("report"):
        rows, total = report(story)
        out = ["Laventon: Let's have a look at that Pokedex of yours!"]
        if not rows:
            out.append("Laventon: Nothing new since last time. Go and see more of Hisui's Pokemon!")
        for sid, lv0, lv1, got in rows[:5]:
            tag = " Complete!" if lv1 >= LEVEL_MAX and lv0 < LEVEL_MAX else ""
            out.append("%s: Research Level %d -> %d (+%d).%s" % (_name(game, sid), lv0, lv1, got, tag))
        if len(rows) > 5:
            out.append("...and %d more entries besides (+%d in all)." % (len(rows) - 5, sum(r[3] for r in rows[5:])))
        if rows:
            out.append("{player_name} earned %d research points! (%d in all)" % (total, points(story)))
            out.append(_rating(story))
            if can_promote(story):
                out.append("Laventon: That's enough for a new rank, I'd say. Go and tell Cyllene!")
        show([s.replace("{player_name}", game.player_name) for s in list(lines or []) + out])
        return True
    if ev.get("promote"):
        if not can_promote(story):
            return False
        from src.world import hisui_story
        n = hisui_story.rank(story) + 1
        have = story.badges.setdefault(REGION, [])
        if "STAR_%d" % n not in have:
            have.append("STAR_%d" % n)
        story.story_flags["unlocked_hisui_badges"] = True
        out = ["Cyllene: %d research points. The numbers speak for themselves." % points(story),
               "{player_name} is now a %d-star member of the Galaxy Team!" % n]
        for item, k in RANK_GIFTS.get(n, {}).items():
            story.add_item(item, k)
            out.append("{player_name} received %s x%d!" % (item.replace("_", " ").title(), k))
        show([s.replace("{player_name}", game.player_name) for s in list(lines or []) + out])
        return True
    if ev.get("shiny_charm"):
        if not charm_ready(story) or story.story_flags.get("hi_shiny_charm"):
            return False
        story.story_flags["hi_shiny_charm"] = True
        story.add_item("SHINY_CHARM", 1)
        show([s.replace("{player_name}", game.player_name) for s in list(lines or []) + [
            "Cyllene: Every entry complete - and Arceus besides. Take this, with the whole Survey Corps' thanks.",
            "{player_name} received the Shiny Charm!"]])
        return True
    return False


# ------------------------------------------------------------------------------------------------ the Pokedex
_ICONS = {}


def icon(name, h=None):
    """One of the game's own task-screen pieces (assets/graphics/hisui_research, dev/builders/hisui_research_ui.py)."""
    import pygame
    k = (name, h)
    if k not in _ICONS:
        try:
            img = pygame.image.load(os.path.join("assets", "graphics", "hisui_research", name + ".png")).convert_alpha()
        except Exception:
            img = None
        if img is not None and h:
            img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * h / img.get_height())), int(h)))
        _ICONS[k] = img
    return _ICONS[k]


def mark(story, sid):
    """"perfect", "complete" or None: the Pokedex's mark for a species."""
    if perfect(story, sid):
        return "perfect"
    return "complete" if complete(story, sid) else None


def list_mark(dex, screen, fr, e, y):
    """The Pokedex list (Hisui's view): the game's Complete / Perfect ball beside an entry."""
    if getattr(dex, "dex_view", None) != REGION or e.get("status", 0) != 2:
        return
    story = dex.game.story_manager
    m = mark(story, dex._species(e["id"]))
    img = icon("icon_list_" + m, int(24 * fr.k)) if m else None
    if img is not None:
        screen.blit(img, fr.p(430, y + 4))


def tasks_button(entry):
    """The entry page's TASKS button (Hisui's view only): its research tasks (src/states/systems/hisui_research_screen.py)."""
    if getattr(entry.dex, "dex_view", None) != REGION or not tasks(entry.species):
        return None
    from src.ui.panels import CommandButton
    from src.ui import theme
    side = max(110, int(entry.frame.ox) - 20)

    def _open():
        from src.states.systems.hisui_research_screen import HisuiResearchState
        entry.game.change_state(HisuiResearchState(entry.game, entry, entry.species, entry.name))
    return CommandButton((10, 108, side, 56), "TASKS", entry.game.assets.fonts["button"], _open,
                         bg_color=theme.POKEMON, autosize=False)


def entry_mark(entry, screen):
    """The entry's INFO page (Hisui's view): its research level and the game's Complete / Perfect mark."""
    if getattr(entry.dex, "dex_view", None) != REGION or entry.page != 1 or not entry.owned or not tasks(entry.species):
        return
    fr, story = entry.frame, entry.game.story_manager
    lv = level_of(story, entry.species, paid=True)
    m = mark(story, entry.species)
    fonts = entry.game.assets.fonts
    entry.frame.text(screen, "Research Level %d%s" % (lv, {"perfect": "  Perfect!", "complete": "  Complete!"}.get(m, "")),
                     480, 92, 1, font=fonts.get("label", fonts["button"]))
    img = icon("icon_list_" + m, int(34 * fr.k)) if m else None
    if img is not None:
        screen.blit(img, fr.p(448, 30))
