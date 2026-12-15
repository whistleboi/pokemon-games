"""Scarlet's mass outbreaks (Paldea; F9, 12-12): each day a few areas of Paldea - and of Kitakami and the Terarium, once you've
been - are full of one of their own wild Pokemon. Beat or catch enough of it there and it's over till tomorrow's; on the way
its Shiny chance grows twice, as in Scarlet (one more roll, then two more).

Scarlet's steps are 30 and 60 beaten, over at about 100-120: ours are a third of that, a battle here being longer. The areas
and species are drawn from the date, so every save sees the same ones. src/world/swarms.py asks here (adjust, pick_wild), so
the outbreak meets you everywhere a swarm would."""
import datetime
import random

FLAG = "pd_outbreaks"     # {"day": iso, "n": {area: beaten}}
STEPS, END = (10, 20), 36
SHARE = 0.6               # of the area's wild Pokemon
GROUPS = (("", 4), ("pd_kt_arrived", 2), ("pd_bb_flown", 2))   # (the flag each land opens with, areas a day)
KITAKAMI = ("WISTFUL_FIELDS", "FELLHORN_GORGE", "INFERNAL_PASS", "ONI_MOUNTAIN", "MOSSFELL_CONFLUENCE", "APPLE_HILLS",
            "KITAKAMI", "KITAKAMI_REVELERS_ROAD", "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_TIMELESS_WOODS")
TERARIUM = ("SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME")
NOT = ("INLET_GROTTO", "PALDEA_ALFORNADA_CAVERN", "ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", "CHILLING_WATERHEAD", "ONIS_MAW")


def _day():
    return datetime.date.today().isoformat()


def _pool(game, area, side=None):
    """The area's wild species you meet on land, this save's side of them (or the side given)."""
    ad = game.loader.area_data
    a = (ad.get("STORY_PROGRESSION") or {}).get(area) or {}
    name_ = a.get("wild_pool_percentages") or ""
    if side or a.get("version_pools"):
        from src.world import version_pools
        name_ = ((a.get("version_pools") or {}).get(side or version_pools.side(game.story_manager) or "") or {}).get(name_, name_)
    pool = ad.get(name_) or {}
    if not pool:
        for slots in (a.get("wild_tables") or {}).values():
            for s in slots if isinstance(slots, list) else ():
                if isinstance(s, (list, tuple)) and s:
                    pool = dict(pool, **{str(s[0]): 1})
    return pool


def _fit(game, sp):
    """An outbreak is of an ordinary Pokemon: no legendary, Paradox or form of its own."""
    from src.pokemon import balance
    return str(sp).isdigit() and int(sp) <= 1025 and not balance.is_legendary(int(sp)) and not (
        984 <= int(sp) <= 995 or 1005 <= int(sp) <= 1010 or 1020 <= int(sp) <= 1023)


def _areas(game, n):
    if n:
        return list((KITAKAMI, TERARIUM)[n - 1])
    out = []
    for k, a in (game.loader.area_data.get("STORY_PROGRESSION") or {}).items():
        if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k.startswith("PALDEA_") \
                and "_SEA_" not in k and "AREA_ZERO" not in k and k not in NOT:
            out.append(k)
    return sorted(out)


def _others(game, areas):
    """[(area, species)]: the other version's own Pokemon, where that version meets them (Jordan 12-15: its exclusives come in
    outbreaks and raids)."""
    from src.world import version_pools
    other = {"SCARLET": "VIOLET", "VIOLET": "SCARLET"}.get(version_pools.side(game.story_manager))
    if not other:
        return []
    mine = {s for a in areas for s in _pool(game, a)}
    return [(a, int(s)) for a in areas for s in sorted(set(_pool(game, a, other)) - mine, key=int) if _fit(game, s) or s in ("2055", "2056")]


def today(game, day=None):
    """{area: species} of today's outbreaks, over ones too. Paldea's last one is always of the other version's own."""
    from src.world import version_pools
    day = (day or _day()) + "|" + str(version_pools.side(game.story_manager) or "")
    cache = game.__dict__.setdefault("_pd_outbreaks", {})
    if day not in cache:
        cache.clear()
        cache[day] = [None] * len(GROUPS)
    out, flags = {}, game.story_manager.story_flags
    for n, (flag, many) in enumerate(GROUPS):
        if flag and not flags.get(flag):
            continue
        if cache[day][n] is None:
            rng, got = random.Random(f"outbreak@{day}@{n}"), {}
            areas = [a for a in _areas(game, n) if any(_fit(game, s) for s in _pool(game, a))]
            for a in rng.sample(areas, min(many, len(areas))):
                got[a] = int(rng.choice(sorted((s for s in _pool(game, a) if _fit(game, s)), key=int)))
            theirs = _others(game, areas) if n == 0 else []
            if theirs:   # (a species first, then one of its places: each comes round as often)
                sp = rng.choice(sorted({s for _a, s in theirs}))
                got.pop(next(reversed(got)), None)
                got[rng.choice([a for a, s in theirs if s == sp])] = sp
            cache[day][n] = got
        out.update(cache[day][n])
    return out


def beaten(story, area):
    kept = story.story_flags.get(FLAG)
    return int(kept["n"].get(area, 0)) if isinstance(kept, dict) and kept.get("day") == _day() else 0


def here(game, area):
    """The species breaking out in this area now, or None."""
    sp = today(game).get(area)
    return sp if sp and beaten(game.story_manager, area) < END else None


def rolls(game, area):
    """How many times the usual Shiny chance the outbreak's Pokemon have now."""
    return 1 + sum(1 for s in STEPS if beaten(game.story_manager, area) >= s)


def shiny_times(game, pid):
    """The loader's: the Shiny chance of a wild `pid` met where you are, times this."""
    area = game.story_manager.current_area_key
    return rolls(game, area) if here(game, area) == int(pid) else 1


def note(game, mon, rng=random):
    """One of them was beaten or caught. What to say of it ("" for nothing)."""
    story = game.story_manager
    area = story.current_area_key
    sp = here(game, area)
    if sp is None or int(getattr(mon, "id", 0) or 0) != sp:
        return ""
    n = beaten(story, area) + 1
    kept = story.story_flags.get(FLAG)
    if not isinstance(kept, dict) or kept.get("day") != _day():
        kept = story.story_flags[FLAG] = {"day": _day(), "n": {}}
    kept["n"][area] = n
    if n >= END:
        return f"The {name(game, sp)} outbreak is over!"
    if n in STEPS:
        return f"The {name(game, sp)} outbreak is thinning out!"
    return ""


def name(game, sp):
    return str((game.assets.pokemon_names or {}).get(str(sp), "Pokemon")).split("-")[0].title()


def banner(game, area):
    """What to flash as you arrive, or ""."""
    sp = here(game, area)
    return f"Mass outbreak! {name(game, sp)} everywhere!" if sp else ""


def news(game):
    """Today's outbreaks, as the League's staff at a Center tell them."""
    prog, out = game.loader.area_data.get("STORY_PROGRESSION") or {}, []
    for area, sp in today(game).items():
        if here(game, area):
            out.append(f"{name(game, sp)} at {(prog.get(area) or {}).get('route_name') or area.replace('_', ' ').title()}!")
    return ["League Staff: Here are today's mass outbreaks."] + out if out else \
        ["League Staff: Every mass outbreak is over for today. Check back tomorrow!"]
