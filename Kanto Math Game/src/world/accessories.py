"""Platinum's Accessories and the Fashion Case (Sinnoh canon gap G8-2, 12-14). The Super Contest's Visual round scores the
Accessories you dress your Pokemon in against a theme (src/world/super_contest.py). Data: assets/data/super_contest_accessories.json.

Where they come from, as in Platinum:
  - the Fashion Case: Jubilife TV's man, once Team Galactic is chased out of Jubilife (with a few Accessories in it - ours);
  - Jubilife TV 2F, Veilstone Dept. Store 1F and Pastoria's Parasol Lady: a mask each, by your first partner;
  - the Massage Girl in Veilstone: once a day she massages your lead Pokemon and finds one of 16 Accessories;
  - Floaroma's flower shop: Accessories for Berries (Platinum's prices; up to 9 of the first 11, 1 of the big ones);
  - Amity Square: every 200 steps your lead picks something up (80% an Accessory by its species' table, 20% a Berry),
    and a man there gives five Berries or one Accessory once a day;
  - Eterna Forest (the Big Tree), Route 206's gate (the Flag), Keira at the Contest Hall (Glitter Powder);
  - winning a Super Contest rank the first time (src/states/super_contest.py).
Each Accessory is kept up to 9 (the big ones on the last three pages: 1). Backdrops are left out (no score).

World events {"world": "accessories", "give": "Flag"} / "fashion_case" / "mask" / "massage" / "flower" / "amity_man".
Conditions "world:accessories:case" (you have the Fashion Case)."""
import datetime as _dt
import json
import os
import random

CASE = "sc_case"                 # story flag: {accessory name: count}
HAVE_CASE = "sc_fashion_case"
STEPS = "sc_amity_steps"
FOUND = "sc_amity_found"         # an Amity pickup waiting for you to take
MASSAGE_DAY = "sc_massage_day"
MAN_DAY = "sc_amity_man_day"
PICKUP_STEPS = 200

_DATA = None


def data():
    global _DATA
    if _DATA is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "..", "assets", "data", "super_contest_accessories.json"), encoding="utf-8") as fh:
            _DATA = json.load(fh)
    return _DATA


def _day():
    return _dt.date.today().toordinal()


def case(story):
    c = story.story_flags.get(CASE)
    if not isinstance(c, dict):
        c = story.story_flags[CASE] = {}
    return c


def has_case(story):
    return bool(story.story_flags.get(HAVE_CASE))


def cap(name):
    return data()["accessories"][name]["max"]


def give(story, name, n=1):
    """Add up to n (never past the cap). Returns how many went in."""
    c = case(story)
    room = max(0, cap(name) - c.get(name, 0))
    k = min(n, room)
    if k:
        c[name] = c.get(name, 0) + k
    return k


def take(story, name, n=1):
    c = case(story)
    c[name] = max(0, c.get(name, 0) - n)
    if not c[name]:
        c.pop(name)


def owned(story):
    """[(name, count)] in the Fashion Case's page order."""
    acc = data()["accessories"]
    return sorted(((k, v) for k, v in case(story).items() if v > 0), key=lambda kv: acc[kv[0]]["n"])


def starter(story):
    """Your Sinnoh first partner (the rival took the one strong against it)."""
    rid = int(story.rival_starter_id("SINNOH", 0) or 0)
    return {390: 387, 393: 390, 387: 393}.get(rid, 387)


def condition(story, arg):
    if arg == "case":
        return has_case(story)
    return False


def _got(name, k):
    return f"You put the {name} in the Fashion Case!" if k else f"Your Fashion Case is already full of {name}s."


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    if ev.get("fashion_case"):
        story.story_flags[HAVE_CASE] = True
        story.inventory["FASHION_CASE"] = 1
        for name in data()["case_start"]:
            give(story, name)
        show(lines + ["You received the Fashion Case!", "There were a few Accessories inside already."])
        return
    if ev.get("give"):
        name = ev["give"]
        show(lines + [_got(name, give(story, name))])
        return
    if ev.get("mask"):
        name = data()["masks"][ev["mask"]][str(starter(story))]
        show(lines + [f"It's a {name}!", _got(name, give(story, name))])
        return
    if ev.get("massage"):
        show(lines + massage(story))
        return
    if ev.get("amity_man"):
        show(lines + amity_man(story))
        return
    if ev.get("flower"):
        _flower(state_, lines, show)
        return
    show(lines)


# -- the Massage Girl (Veilstone) ---------------------------------------------------------------------------------
def massage(story, rng=random):
    if story.story_flags.get(MASSAGE_DAY) == _day():
        return ["Massage Girl: Drop by again tomorrow if you'd like."]
    mon = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    if mon is None:
        return ["Massage Girl: I'd only break an Egg if I tried to massage it!"]
    story.story_flags[MASSAGE_DAY] = _day()
    mon.friendship = min(255, int(getattr(mon, "friendship", 0) or 0) + 3)   # (Platinum: friendlier; how much - ours)
    name = getattr(mon, "display_name", "It").upper()
    out = ["Massage Girl: OK, just relax...", f"{name} looks happy and relaxed."]
    left = [a for a in data()["massage"] if case(story).get(a, 0) < cap(a)]
    if left and has_case(story):
        a = rng.choice(left)
        give(story, a)
        out += ["Massage Girl: Oh! I found this while I was at it.", _got(a, 1)]
    return out


# -- Floaroma's flower shop: Accessories for Berries ----------------------------------------------------------------
def flower_rows(story):
    from src.pokemon import forms
    rows = []
    for name, berry, cost in data()["flower_shop"]:
        if case(story).get(name, 0) >= cap(name):
            continue
        have = story.inventory.get(berry, 0)
        rows.append((f"{name}: {cost} {forms.item_label(berry)} (you have {have})", name))
    return rows


def trade(story, name):
    _, berry, cost = next(r for r in data()["flower_shop"] if r[0] == name)
    if story.inventory.get(berry, 0) < cost:
        from src.pokemon import forms
        return [f"Clerk: Sorry, that takes {cost} {forms.item_label(berry)}."]
    story.inventory[berry] -= cost
    if not story.inventory[berry]:
        story.inventory.pop(berry)
    give(story, name)
    return ["Clerk: Here you go!", _got(name, 1)]


def _flower(state_, lines, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, story = state_.game, state_.game.story_manager
    if not has_case(story):
        show(lines + ["Clerk: Oh, you'll need a Fashion Case to keep Accessories in."])
        return
    rows = flower_rows(story)
    if not rows:
        show(lines + ["Clerk: Wow! You've traded for every Accessory I have!"])
        return

    def picked(name):
        if name:
            show(trade(story, name))
    _say_then(state_, lines + ["Clerk: Which Accessory would you like?"],
              lambda: game.change_state(PickListState(game, state_, "TRADE BERRIES FOR", rows, picked)))


# -- Amity Square --------------------------------------------------------------------------------------------------
def amity_man(story, rng=random):
    if story.story_flags.get(MAN_DAY) == _day():
        return ["Man: That's all for today. Come again tomorrow!"]
    story.story_flags[MAN_DAY] = _day()
    from src.pokemon import forms
    berry, acc = rng.choice(data()["amity_man"])
    if acc and has_case(story) and rng.random() < 0.5 and give(story, acc):
        return ["Man: My Pokemon found this. You have it!", _got(acc, 1)]
    story.inventory[berry] = story.inventory.get(berry, 0) + 5
    return ["Man: My Pokemon found these. You have them!", f"You received 5 {forms.item_label(berry)}!"]


def pickup(story, species, rng=random):
    """What your lead brings back: ("acc", name) or ("berry", item), or None if its table is full."""
    ap = data()["amity_pickup"]
    grp = next((g for g in ap["groups"] if int(species) in g["species"]), None)
    if grp and has_case(story) and rng.random() < 0.8:
        pool = [(a, w) for a, w in zip(grp["items"], ap["_weights"]) if case(story).get(a, 0) < cap(a)]
        if pool:
            return "acc", rng.choices([a for a, _ in pool], [w for _, w in pool])[0]
    return "berry", rng.choice([r[0] for r in data()["amity_man"]])


def on_step(ds):
    """Each step (dungeon.py); counts only in Amity Square: every 200 your lead finds something (shown at once)."""
    run = getattr(ds, "run", None)
    m = (getattr(run, "recipe", None) or {}).get("art") or {}
    if m.get("title") != "Amity Square":
        return None
    story = ds.game.story_manager
    n = int(story.story_flags.get(STEPS, 0) or 0) + 1
    story.story_flags[STEPS] = n
    if n % PICKUP_STEPS:
        return None
    mon = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    if mon is None:
        return None
    got = pickup(story, getattr(mon, "id", 0))
    name = getattr(mon, "display_name", "It").upper()
    if got[0] == "acc":
        give(story, got[1])
        msg = f"{name} found a {got[1]}! It went in the Fashion Case."
    else:
        from src.pokemon import forms
        story.inventory[got[1]] = story.inventory.get(got[1], 0) + 1
        msg = f"{name} found a {forms.item_label(got[1])}!"
    flash = getattr(ds, "flash", None)
    if flash:
        flash(msg)
    return msg
