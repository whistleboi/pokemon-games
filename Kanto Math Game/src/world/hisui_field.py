"""Hisui's field, frame by frame (canon gaps G2, 12-14): what Legends: Arceus does while you walk about.

Called each frame from src/world/hisui_distortion_fx.py's draw (the walked map's own per-frame Hisui hook, both views):
- an ordinary mass outbreak on this map (src/world/hisui_outbreaks.py mo_today): its Pokemon stand round its spot,
  hisui_outbreaks.MO_AT_ONCE at a time, at the place's own wild level - walk into one and it's a battle as any;
- the space-time distortions' clock (src/world/hisui_distortions.py tick): forming, the warning, opening, its waves and
  items, closing.
Never stops the game: anything going wrong here just skips the frame.
"""
import random

from src.world import hisui_distortions, hisui_outbreaks

NEAR = 4   # (tiles round an outbreak's spot its Pokemon stand in)


def area_of(ds):
    """The PLA area ("ha_area01".."ha_area05") of the walked map, from its area data (dev/builders/hisui_areas.py)."""
    return str((getattr(ds, "area_data", None) or {}).get("hisui_area") or "")


def tick(ds):
    try:
        if str(ds.game.story_manager.get_current_region() or "").upper() != "HISUI" or not hasattr(ds, "run"):
            return
        area = area_of(ds)
        hisui_distortions.tick(ds, area)
        _outbreak(ds, area)
        from src.world import hisui_craft
        hisui_craft.field(ds)   # (the crafting materials lying about, back each day: G4)
        _glide(ds)
        from src.world import hisui_spawns
        hisui_spawns.tick(ds)   # (the game's own spawners, their groups, times and weathers: G10a)
        from src.world import hisui_grit
        hisui_grit.watch(ds)   # (who has noticed you: the sneak throws, G5)
        from src.world import hisui_field_acts
        hisui_field_acts.tick(ds)   # (the ones eating, stunned, lured or asleep stay put, noticing nothing: G11b)
        from src.world import hisui_research
        hisui_research.tick(ds)   # (research tasks: a met Pokemon's catch, evolutions - G11)
        from src.world import hisui_temper
        hisui_temper.tick(ds)   # (skittish ones flee, aggressive ones hit you, blacking out: G10b)
    except Exception:
        pass


def _free(ds, x, y, rng, near=NEAR):
    """An open tile near (x, y) on this floor, nobody on it (None: none)."""
    f = ds.run.floor
    tiles = [(x + dx, y + dy) for dx in range(-near, near + 1) for dy in range(-near, near + 1)]
    rng.shuffle(tiles)
    for t in tiles:
        if (0 <= t[0] < f.w and 0 <= t[1] < f.h and f.walkable(*t) and t != tuple(ds.run.player)
                and not f.mover_at(*t) and t not in f.exits and t not in f.items):
            return t
    return None


def _outbreak(ds, area):
    o = hisui_outbreaks.mo_today(ds.game).get(area) if area else None
    if not o or o["map"] != ds.area_key:
        return
    f = ds.run.floor
    here = [m for m in f.movers if m.kind == "wild" and getattr(m.payload, "_hisui_mo", None) == area
            and not getattr(m, "gone", False)]
    want = min(hisui_outbreaks.MO_AT_ONCE, o["left"]) - len(here)
    if want <= 0:
        return
    from src.dungeon.core import Mover
    rng = random.Random()
    for _ in range(want):
        at = _free(ds, int(o["at"][0]), int(o["at"][1]), rng)
        if at is None:
            return
        base = ds._wild_for_pool(rng) if hasattr(ds, "_wild_for_pool") else None
        p = hisui_outbreaks.mo_spawn(ds.game, area, getattr(base, "level", 10) or 10, rng)
        if p is None:
            return
        m = Mover("wild", at[0], at[1], p)
        m.temper = "wander"
        f.movers.append(m)


def _glide(ds):
    """Braviary's glide (G6): once you're off, it lasts by how far it goes, Braviary under you; landed, on foot again."""
    from src.world import hisui_rides
    story = ds.game.story_manager
    a = getattr(ds, "_air", None)
    if a and getattr(ds, "anim", 0) > 0 and a.get("kind") == "glide":
        if not a.get("_hisui"):
            n = hisui_rides.glide_frames(a["from"], a["to"])
            if n != a["n"]:   # (12-17: faster now - shorter, too)
                ds.anim = max(1, ds.anim + n - a["n"])
                a["n"] = n
            a["_hisui"] = True
            a["arc"] = 0.15   # (a long, flat glide: hardly a rise)
            story.story_flags[hisui_rides.GLIDING] = True
        elif ds.anim > 1:   # (12-17: the arrows held steer it - up is away from the camera, as on foot)
            from src.world import third_cam
            way = third_cam.screen_way(getattr(ds, "KEYS", {}) or {})
            if way:
                hisui_rides.steer(ds, a, third_cam.by_screen(way, third_cam.view_yaw(ds)))
    elif story.story_flags.get(hisui_rides.GLIDING):
        story.story_flags.pop(hisui_rides.GLIDING, None)

