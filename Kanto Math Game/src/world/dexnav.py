"""The DexNav's hidden Pokemon (ORAS; Jordan 11-19: "Add the dex nav, and add 1-3 mons. Add the later gen mons after the
player becomes champion"; G4 12-13: the whole DexNav, as Bulbapedia's DexNav page sets it out). With the DexNav (POKE_NAV,
from your rival on Route 101), walking a Hoenn route or cave now and then shows a Pokemon hiding nearby: a tail in the
grass, or a Pokemon moving about a cave's floor, deep sand or the water. Sneak up to it and it's yours to battle.

Who hides (pool): the area's own Pokemon of that ground (its grass / cave pool, its Surf pool), from the start in the grass;
on a cave's floor, deep sand or the water ("mobile" hidden Pokemon) once you hold the Balance Badge (ORAS). On top, the
area's DexNav-only Pokemon (kanto_handoff/hoenn_rom_tools/hdexnav.py: "dexnav_pool_percentages" / "..._surf_..."):
Gen 1-3 after Groudon / Kyogre (cave_of_origin_cleared), later generations once you're Hoenn's Champion (Jordan).
Sneaking: within 4 tiles of it, running (Shift), riding or cycling scares it off (the 4 tiles straight N/S/E/W of it are
safe to step onto). It slips away after a while, or if you walk 24 tiles off, leave, or start another battle.
Search Level (a species' own): how many of it you've seen in battle in Hoenn (or met on the map), up to 999. It raises the
odds of a Hidden Ability, an egg move first, a held item and "potential" (more IVs at 31) - ORAS's table, SEARCH below -
and it shows more about the hidden Pokemon as you near it: level, then first move (2+), ability / item (3+), potential (5+).
Chain: every hidden Pokemon caught or beaten in a row; any other end (it ran, you ran, it slipped away, you scared it,
another battle) breaks it. +1 level for every 5 in the chain (back to +0 at each 100). The boost (every 5th of a chain, or
4% of any): +10 levels, an egg move, one more star of potential (to 3), four more shiny checks.
Shiny: checks against a target from the Search Level (+6 a level to 100, +2 to 200, +1 on; / 100, out of 10000); one
check, +2 with the Shiny Charm, +4 boosted, +5 on the 50th of a chain, +10 on the 100th.
Ours: every Pokemon already has two IVs at 31 (Jordan 11-02), so potential adds its stars on top of those two.
State: story_flags["dexnav"] {"seen": {species: n}, "chain": n, "out": bool}; on the map screen ds._dexnav
{"spot", "kind", "species", "left", "floor", "mon", "info", "told"}."""
import random

CHANCE = 1 / 30      # (each step: about one hidden Pokemon every thirty steps where the area has them)
LIFETIME = 60        # (steps before it slips away: ORAS's 100 seconds or so)
NEAR = (5, 8)        # (how far from you it appears)
SNEAK = 4            # (ring 0: within it you must sneak, and the DexNav shows the Pokemon's details)
LOST = 24            # (walk this far off and the signal's lost: ring 5)
STORY_FLAG = "cave_of_origin_cleared"
LATE_FLAG = "beat_hoenn_champion"
MOBILE_BADGE = "BALANCE"
BOOST_CHANCE = 0.04
# Search Level from -> (Hidden Ability, egg move, common item, rare item, potential 3, 2, 1) in percent (ORAS)
SEARCH = [(0, (0, 20, 40, 10, 0, 0, 0)), (5, (0, 50, 40, 10, 0, 0, 10)), (10, (5, 55, 45, 15, 0, 10, 15)),
          (25, (15, 60, 50, 20, 5, 15, 20)), (50, (20, 65, 50, 20, 5, 20, 15)), (100, (25, 80, 50, 30, 10, 25, 10))]
EXCLUSIVE_SHARE = 25  # (percent of the hidden Pokemon from the area's DexNav-only list, once it opens)


def owned(story):
    return story.inventory.get("POKE_NAV", 0) > 0


def _data(story):
    d = story.story_flags.get("dexnav")
    if not isinstance(d, dict):
        d = story.story_flags["dexnav"] = {"seen": {}, "chain": 0, "out": False}
    d.setdefault("seen", {})
    d.setdefault("chain", 0)
    return d


def search_level(story, species):
    return int(_data(story)["seen"].get(str(int(species)), 0))


def seen(game, species, n=1):
    """A Pokemon of this species seen in a Hoenn battle (or met on the map): its Search Level goes up."""
    story = game.story_manager
    if str(story.get_current_region()).upper() != "HOENN" or not species:
        return
    s = _data(story)["seen"]
    k = str(int(species))
    s[k] = min(999, int(s.get(k, 0)) + n)


def chain(story):
    return int(_data(story).get("chain", 0))


def _break(story, ds=None, why=None):
    d = _data(story)
    lost, d["chain"], d["out"] = d.get("chain", 0), 0, False
    if ds is not None and lost >= 2 and why:
        ds.flash(f"{why} The DexNav chain of {lost} broke.")


def _mobile_ok(story):
    try:
        return story.has_badge(MOBILE_BADGE)
    except Exception:
        return MOBILE_BADGE in (story.badges.get("HOENN") or [])


def pool(game, area_key, kind="land", ds=None, mobile=False):
    """The area's hidden Pokemon you can meet now ({species: weight}) on that ground: its own Pokemon, and its DexNav-only
    ones once they open. mobile: a cave's floor, deep sand or the water (after the Balance Badge)."""
    data = game.loader.area_data
    story = game.story_manager
    area = (data.get("STORY_PROGRESSION", {}) or {}).get(area_key) or {}
    if mobile and not _mobile_ok(story):
        own = {}
    else:
        name = (area.get("surf_pool_percentages") if kind == "surf" else None) or area.get("wild_pool_percentages")   # (a sea route: its one pool)
        if kind != "surf" and ds is not None:   # (a floor's own Pokemon: a seabed's)
            from src.dungeon import core
            layout = ds.recipe.get("layout") if isinstance(getattr(ds, "recipe", None), dict) else None
            fl = layout[core.CURRENT_FLOOR].get("pool") if layout and core.CURRENT_FLOOR < len(layout) else None
            name = fl or name
        from src.world import levels
        own = {str(k): float(v) for k, v in (data.get(name) or {}).items()
               if str(k).isdigit() and float(v) > 0 and not levels.is_legendary(int(k))}
    excl = {}
    flags = story.story_flags
    for sp, w in (data.get(area.get("dexnav_surf_pool_percentages" if kind == "surf" else "dexnav_pool_percentages")) or {}).items():
        if not str(sp).isdigit():
            continue
        late = int(sp) > 386
        if (late and flags.get(LATE_FLAG)) or (not late and flags.get(STORY_FLAG)):
            excl[str(sp)] = float(w) or 1.0
    if not own:
        return excl
    if not excl:
        return own
    to, te = sum(own.values()), sum(excl.values())
    out = {k: v * (100 - EXCLUSIVE_SHARE) / to for k, v in own.items()}
    for k, v in excl.items():
        out[k] = out.get(k, 0) + v * EXCLUSIVE_SHARE / te
    return out


def _state(ds):
    if getattr(ds, "_dexnav", None) is None:
        ds._dexnav = {"spot": None}
    return ds._dexnav


def _kind_here(ds):
    from src.dungeon import core
    t = ds.run.floor.tile(*ds.run.player)
    return "surf" if t in (core.SURF, core.WATER) else "land"


def _hide_tiles(ds, kind):
    """(tiles, mobile): where it can show itself around you."""
    from src.dungeon import core
    f = ds.run.floor
    px, py = ds.run.player
    cave = f.style in ("cave", "mountain", "tunnel")
    want = (core.SURF, core.WATER) if kind == "surf" else ((core.GRASS,) if not cave else (core.GRASS, core.FLOOR))
    out = []
    for dx in range(-NEAR[1], NEAR[1] + 1):
        for dy in range(-NEAR[1], NEAR[1] + 1):
            if NEAR[0] <= max(abs(dx), abs(dy)) <= NEAR[1]:
                t = (px + dx, py + dy)
                if f.inside(*t) and f.tile(*t) in want and f.walkable(*t) and f.mover_at(*t) is None:
                    out.append(t)
    return out, kind == "surf" or cave


def _row(level):
    return next(v for lo, v in reversed(SEARCH) if level >= lo)


def _target(level):
    base = 6 * min(level, 100) + 2 * max(0, min(level, 200) - 100) + max(0, level - 200)
    return -(-base // 100)   # (rounded up: ORAS's)


def make(game, area_key, species, n, rng=None, ds=None):
    """The hidden Pokemon itself, ready before you reach it: (Pokemon, info). n: its place in the chain (1 = first)."""
    from src.pokemon.data import Pokemon
    from src.pokemon import abilities, wild_items
    from src.world import levels
    rng = rng or random
    story = game.story_manager
    area_data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(area_key) or {}
    raw = game.loader._fetch_raw(id_pool=[int(species)], area_data=getattr(ds, "area_data", None) or area_data)
    if not raw:
        return None, {}
    p = Pokemon(raw, game.assets, size_mult=3.125)
    lvl = search_level(story, p.id)
    ha, egg, common, rare, p3, p2, p1 = _row(lvl)
    boost = (n > 1 and n % 5 == 0) or rng.random() < BOOST_CHANCE
    info = {"search": lvl, "boost": boost}
    # level: the area's own for that Pokemon (ORAS's DexNav slot if it has one), the chain's +1 per five, the boost's +10
    kinds = (area_data.get("wild_levels") or {}).get("kinds") or {}
    kind = "dexnav" if str(p.id) in (kinds.get("dexnav") or {}) else None
    levels.set_wild(game, p, area_key, kind=kind)
    p.level = min(100, p.level + (n % 100) // 5 + (10 if boost else 0))
    # Hidden Ability
    if rng.random() * 100 < ha and abilities.species(game, p.id, getattr(p, "form", None)).get("hidden"):
        p.ability_slot = abilities.HIDDEN_SLOT
        info["hidden_ability"] = True
    # an egg move first
    eggs = wild_items.egg_moves(game, p)
    if eggs and (boost or rng.random() * 100 < egg):
        mv = str(rng.choice(eggs)).upper()
        p.preset_moves = [mv]
        p.moves = []
        p.move_pool = list(dict.fromkeys(list(getattr(p, "move_pool", None) or []) + [mv]))
        info["egg_move"] = mv
    # a held item
    t = wild_items.table(game, p)
    p._wild_rolled = True
    r = rng.random() * 100
    item = t.get("common") if t.get("common") and r < common else t.get("rare") if t.get("rare") and r < common + rare else None
    if item:
        p.held_item = item
        p._wild_held = item
        info["item"] = item
    # potential: stars of IVs at 31 (3 tried first, then 2, then 1), on top of everyone's two
    stars = 3 if rng.random() * 100 < p3 else 2 if rng.random() * 100 < p2 else 1 if rng.random() * 100 < p1 else 0
    if boost:
        stars = min(3, stars + 1)
    if stars:
        keys = [k for k in p.IV_KEYS if p.ivs.get(k) != p.PERFECT_IV]
        getattr(rng, "shuffle", random.shuffle)(keys)
        for k in keys[:stars]:
            p.ivs[k] = p.PERFECT_IV
    info["stars"] = stars
    # shiny
    checks = 1 + (2 if getattr(game.loader, "shiny_charm_active", False) else 0) + (4 if boost else 0) \
        + (5 if n == 50 else 0) + (10 if n == 100 else 0)
    tv = _target(lvl)
    if tv and any(getattr(rng, "randrange", random.randrange)(10000) < tv for _ in range(checks)):
        p.is_shiny = True
        info["shiny"] = True
    p._dexnav = True
    p.current_hp = p.get_max_hp()
    return p, info


def details(game, p, info):
    """What the DexNav shows once you're close: more as its Search Level grows."""
    lvl = info.get("search", 0)
    bits = [f"Lv {p.level}{'!' if info.get('boost') else ''}"]
    if lvl >= 2:
        from src.pokemon import moves as _mv
        first = info.get("egg_move") or (_mv.default_moves(game, p) or ["?"])[0]
        bits.append(f"{str(first).replace('-', ' ').title()}{'!' if info.get('egg_move') else ''}")
    if lvl >= 3:
        if info.get("hidden_ability"):
            bits.append("Hidden Ability!")
        elif info.get("item"):
            bits.append(str(info["item"]).replace("_", " ").title())
    if lvl >= 5:
        bits.append(("*" * info.get("stars", 0) or "-") + ("!" if info.get("stars", 0) >= 3 else ""))
    return "  ".join(bits)


def _scared(ds, spot):
    """Moving fast within ring 0: running, cycling or riding (the four straight tiles at the edge are safe to step on)."""
    px, py = ds.run.player
    dx, dy = abs(px - spot[0]), abs(py - spot[1])
    if max(dx, dy) > SNEAK or (min(dx, dy) == 0 and max(dx, dy) == SNEAK):
        return False
    from src.states.overworld import dungeon as _dg
    from src.world import rides
    fast = _dg.running()
    try:
        fast = fast or bool(ds._cycling())
    except Exception:
        pass
    try:
        fast = fast or bool(rides.active(ds))
    except Exception:
        pass
    return fast


def on_step(ds, rng=None):
    """After a step: onto the hiding spot, the Pokemon jumps out (True); else it may appear, slip away or be scared off."""
    story = ds.game.story_manager
    if not owned(story) or str(story.get_current_region()).upper() != "HOENN" or not hasattr(ds, "run"):
        return False
    rng = rng or random
    st = _state(ds)
    d = _data(story)
    if st.get("spot") and (st.get("floor") != ds.run.index or not d.get("out")):
        st["spot"] = None   # (another floor, or another battle came between: gone)
    if st.get("spot"):
        sp = tuple(st["spot"])
        if tuple(ds.run.player) == sp:
            return _meet(ds, st)
        px, py = ds.run.player
        dist = max(abs(px - sp[0]), abs(py - sp[1]))
        st["left"] -= 1
        if _scared(ds, sp):
            st["spot"] = None
            ds.flash("You moved too fast! The hidden Pokemon fled...")
            _break(story)
        elif st["left"] <= 0 or dist > LOST:
            st["spot"] = None
            ds.flash("The hidden Pokemon slipped away...")
            _break(story)
        elif dist <= SNEAK and not st.get("told"):
            st["told"] = True
            p = st["mon"]
            ds.flash(f"DexNav: {p.display_name.upper()}  " + details(ds.game, p, st["info"]))
        return False
    if getattr(ds, "encounter", None) is not None or getattr(ds, "contest", None) or getattr(ds, "safari", None):
        return False
    if rng.random() >= CHANCE:
        return False
    kind = _kind_here(ds)
    tiles, mobile = _hide_tiles(ds, kind)
    if not tiles:
        return False
    pl = pool(ds.game, ds.area_key, kind, ds=ds, mobile=mobile)
    if not pl:
        return False
    sp = int(rng.choices(list(pl), weights=list(pl.values()))[0])
    p, info = make(ds.game, ds.area_key, sp, chain(story) + 1, rng=rng, ds=ds)
    if p is None:
        return False
    st.update(spot=rng.choice(tiles), kind=kind, species=sp, left=LIFETIME, floor=ds.run.index, mon=p, info=info, told=False)
    d["out"] = True
    n = chain(story)
    ds.flash(("DexNav: something is hiding nearby! Sneak up on it..." if kind == "land" else
              "DexNav: something is moving in the water!") + (f"  (chain {n})" if n else ""))
    if p.cry:
        p.cry.play()
    return False


def _meet(ds, st):
    from src.dungeon.core import Mover
    t = tuple(st["spot"])
    p = st.get("mon")
    st["spot"] = None
    if p is None:
        return False
    m = Mover("wild", t[0], t[1], p)
    ds.run.floor.movers.append(m)
    ds._meet_wild(m)
    return True


def ended(game, foe, how):
    """A battle or a throw ended ("won", "caught", "fled", "lost", "broke"...): a hidden Pokemon caught or beaten adds to
    the chain; any other end breaks it - and so does another battle while a hidden Pokemon is out."""
    story = game.story_manager
    if not owned(story):
        return
    d = _data(story)
    if getattr(foe, "_dexnav", False):
        foe._dexnav = False
        if how in ("won", "caught"):
            d["chain"] = min(999, chain(story) + 1)
            d["out"] = False
            return
        _break(story)
        return
    if d.get("out"):
        _break(story)


def leave(ds):
    st = getattr(ds, "_dexnav", None)
    if st and st.get("spot"):
        _break(ds.game.story_manager)   # (left the area with it still out)
    if st:
        ds._dexnav = None


def draw(ds, screen, at):
    """The hiding spot: a tail flicking in the grass (Platinum's rustling grass frames), or rings on the water."""
    import pygame
    st = getattr(ds, "_dexnav", None)
    if not st or not st.get("spot") or st.get("floor") != getattr(ds.run, "index", None):
        return
    r = at(*st["spot"])
    ms = pygame.time.get_ticks()
    if st.get("kind") == "surf":
        k = (ms // 160) % 3
        for i in range(2):
            rad = max(4, r.w // 6 + (k + i * 2) * r.w // 10)
            pygame.draw.circle(screen, (235, 245, 255), r.center, rad, 2)
        return
    from src.world import poke_radar
    fr = poke_radar._frames("rustle", (r.w, r.h))
    if fr:
        screen.blit(fr[(ms // 120) % len(fr)], r)
    else:
        pygame.draw.circle(screen, (250, 230, 120), r.center, r.w // 4)
