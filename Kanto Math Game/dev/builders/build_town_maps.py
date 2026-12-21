"""Custom walkable maps (Jordan, 11-06): towns and routes drawn in our own route-map style, laid out after
the Pokemon Journeys V18 maps (used only as a guide: they're hand-built and Jordan confirmed each layout).
Wide open, no fog, no ledges (a ledge is a fence with gaps).

Each map is a grid of characters (ART below); src/dungeon/art.py draws it and says what you can walk on:
  T tree   r rock   ~ sea   # fence          (in the way)
  . ground  = sand path  s beach  " tall grass  f flowers   (walkable; wild Pokemon live in the tall grass)
  a capital letter: a building (each its own rectangle), D its door
  < > ^ v  a way out (EXITS says where to)   N someone standing (PEOPLE: which town option, in order)
BUILDINGS: a building letter's kind (center, mart, lab, home: yours, house: locked, gate, or a town option's
"door" name). Writes assets/town_maps.json.
    python dev/builders/build_town_maps.py
    python dev/builders/build_town_maps.py --only=sinnoh        (one region alone, or several: --only=kanto,sevii)
--only checks and rebuilds just those regions' maps and keeps every other region's as it was last written, so a map
someone else is in the middle of changing can't stop your build. A map deleted from a region's file stays in the JSON
until a full build.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # (the game folder: src.dungeon.art, for whose door is whose)

# One file a region (dev/builders/town_maps/<region>.py), in story order.
REGIONS = ["kanto", "johto", "hoenn", "sinnoh", "sevii", "orre", "orange", "unova", "kalos", "alola", "hisui", "galar", "paldea", "decolore", "made"]   # (galar: Pokemon Shield's own floor collision, 12-06; alola: Ultra Moon's own walk area, 11-30; unova: B2W2 via RMXP, 11-19; made: the map maker's, from its Export; orange: 5.7, 11-17; kalos: Pokemon X's own grids, 11-29)


ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
CHECKED = None  # (with --only: the keys of the maps being rebuilt; the rest are kept as last written)


def all_maps():
    import importlib
    global CHECKED
    out = {}
    if ONLY:
        assert all(r in REGIONS for r in ONLY), f"--only: one of {REGIONS}"
        with open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8") as f:
            out = json.load(f)
        CHECKED = set()
    for region in ONLY or REGIONS:
        if not ONLY and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town_maps", region + ".py")):
            print(f"  (no town_maps/{region}.py on this branch yet: {region} skipped)")   # (a region whose maps live on its own branch
            continue                                                                       #  till it merges: Kalos, 11-29)
        maps = importlib.import_module(f"town_maps.{region}").MAPS
        out.update(maps)
        if ONLY:
            CHECKED |= set(maps)
    return out


MAPS = all_maps()


def check(key, m):
    art = m["art"]
    w = len(art[0])
    bad = [(i, len(r)) for i, r in enumerate(art) if len(r) != w]
    assert not bad, f"{key}: rows not {w} wide: {bad}"
    for ch in set("".join(art)) - set("Tr~#.=s\"f<>^vNDw!lkc+-Xoqbuapihmgjeyzdtx%&$/n*_(),@[]{}:|;0123456789?'`«»"):  # (` a ready-made piece's footprint; « » bike ramps)  # (? a crate: Orre's S.S. Libra; ' round stones: the Jagged Pass)
        from src.dungeon import art as _a
        cells = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == ch or
                 (c == "D" and (_a.door_owner(art, x, y) == ch or (_a.door_owner(art, x, y) is None and 0 <= y - 1 and art[y - 1][x] == ch)))]
        xs = [x for x, _y in cells]
        ys = [y for _x, y in cells]
        box = [(x, y) for y in range(min(ys), max(ys) + 1) for x in range(min(xs), max(xs) + 1)]
        assert all(art[y][x] in (ch, "D", "N") for x, y in box), f"{key}: building {ch} isn't a rectangle"   # (N: someone stood on its face - Route 209's Hallowed Tower stone, 12-14)
        assert ch in m.get("buildings", {}), f"{key}: building {ch} has no kind"
    assert sum(r.count("N") for r in art) == len(m.get("people", [])), f"{key}: N count vs people"
    assert sum(r.count("!") for r in art) == len(m.get("signs", [])), f"{key}: sign count vs signs"
    assert sum(r.count("X") for r in art) == len(m.get("trainer_spots", [])), f"{key}: X count vs trainer_spots"


OPEN = set('.=s"f<>^vNw+-Xobuapedx%$/n,[]{}:|;1345689')  # (o: the sea you Surf; b: a boulder, pushed aside with Strength)


def reachable(key, m):
    """Every way out, door, sign and person can be got to from the first way out (nothing walled off)."""
    if m.get("dive") is not None or m.get("surface") is not None:  # (a sea and its seabed: Dive joins them anywhere, pools ringed by rocks and all)
        return
    art = m["art"]
    h, w = len(art), len(art[0])
    cells = lambda ch: [(x, y) for y in range(h) for x in range(w) if art[y][x] in ch]
    exits = [t for t in cells("".join(c for c in m.get("exits", {}) if not c.isupper()) + "+-1")]
    lead = {c for c in m.get("exits", {}) if c.isupper()}
    lead_doors = [(x, y) for x, y in cells("D") if any(art[y + b][x + a] in lead for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + b < h and 0 <= x + a < w)]
    if not exits or m.get("parts"):  # (every way out a building's door: Ilex Forest's two gates; or a map in parts, one reached only by a cave mouth: Ever Grande's League side) start from those doors too
        exits = exits + lead_doors
    if not exits:  # (the only way out a parked motorbike, kind "cycle": Orre's towns, left by riding)
        bikes = {k for k, v in m.get("buildings", {}).items() if v == "cycle"}
        exits = [(x, y) for x, y in cells("D") if any(art[y + b][x + a] in bikes for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + b < h and 0 <= x + a < w)]
    if not exits:  # (the only way out a gatehouse room's far door: Aspertia's gate to Route 19, B2W2 11-19)
        _gate = {r for r, room in (m.get("rooms") or {}).items() if any(not str(v).startswith(("OUT:", "ROOM:")) for v in (room.get("exits") or {}).values())}
        exits = [tuple(int(v) for v in d.split(",")) for d, r in (m.get("inside") or {}).items() if r in _gate]
    if not exits and m.get("landings"):  # (an island you're flown to and from: Soaring's Mirage spots, from the spot you land on)
        exits = [tuple(t) for t in m["landings"]]
    assert exits, f"{key}: no way out"
    starts = exits if m.get("parts") or m.get("split") else exits[:1]  # (a floor in separate parts, each reached by its own ladder; "split": a route in two parts, each from its own edge: Route 38's south path)
    starts = starts + [(x, y - 1) for x, y in map(tuple, m.get("back_doors", []))]  # (a yard reached only through a house's back door: Fuchsia's pond)
    starts = starts + [tuple(t) for t in m.get("landings", [])]  # (a spot reached only by falling through a hole above: Mt. Pyre)
    seen, todo = set(starts), list(starts)
    _here = str(key).split("__")[-1]
    scene_pads = {(s["trigger"]["zone"][0], s["trigger"]["zone"][1]): (s["room"][1], s["room"][2])   # (a tile whose scene moves you
                  for s in m.get("scenes") or [] if isinstance(s.get("trigger"), dict) and len(s["trigger"].get("zone") or []) == 4   #  to another spot of
                  and s["trigger"]["zone"][:2] == s["trigger"]["zone"][2:] and isinstance(s.get("room"), list)                       #  this same room: Amity
                  and len(s["room"]) == 3 and s["room"][0] == _here}                                                             #  Square's hut pads, Sinnoh 11-25)
    for s in m.get("scenes") or []:   # (a ride on a one-tile trigger: carried along its "you" path to where it ends - a grind
        z = (s.get("trigger") or {}).get("zone") if isinstance(s.get("trigger"), dict) else None   # rail, a bike slope: Kalos 12-14)
        you = next((c["you"] for c in s.get("cast") or [] if isinstance(c, dict) and c.get("you")), None)
        if z and len(z) == 4 and z[:2] == z[2:] and you and (z[0], z[1]) not in scene_pads:
            scene_pads[(z[0], z[1])] = tuple(you[-1][:2])
    hops = {tuple(int(v) for v in t.split(",")) for t in m.get("hops") or ()}   # (stepping pillars: hopped two tiles, both ways)
    while todo:
        x, y = todo.pop()
        for dx, dy in (((1, 0), (-1, 0), (0, 1), (0, -1)) if (x, y) in hops else ()):
            o = (x + 2 * dx, y + 2 * dy)
            if o in hops and o not in seen and art[o[1]][o[0]] in OPEN:
                seen.add(o)
                todo.append(o)
        if (x, y) in scene_pads and scene_pads[(x, y)] not in seen:
            seen.add(scene_pads[(x, y)])
            todo.append(scene_pads[(x, y)])
        pad = (m.get("links") or {}).get(f"{x},{y}")  # (a warp pad on this same map: on to its far pad)
        if pad and not isinstance(pad[0], str) and (pad[1], pad[2]) not in seen and not m.get("floors"):  # (a pad into another room: that room is checked on its own)
            seen.add((pad[1], pad[2]))
            todo.append((pad[1], pad[2]))
        for wp in m.get("warps") or []:   # (a same-map ride, dungeon.py "warps": a tunnel or a drop - Wela Volcano Park, Alola 11-30)
            if tuple(wp["at"]) == (x, y) and tuple(wp["to"]) not in seen:
                seen.add(tuple(wp["to"]))
                todo.append(tuple(wp["to"]))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            far = (m.get("links") or {}).get(f"{n[0]},{n[1]}") if 0 <= n[0] < w and 0 <= n[1] < h and art[n[1]][n[0]] == "D" and not m.get("floors") else None
            if far and (far[1], far[2]) not in seen:  # (a gatehouse walked through: in by this door, out by its other one)
                seen.add((far[1], far[2]))
                todo.append((far[1], far[2]))
            room = (m.get("inside") or {}).get(f"{n[0]},{n[1]}") if 0 <= n[0] < w and 0 <= n[1] < h and art[n[1]][n[0]] == "D" else None
            for d, r in ((m.get("inside") or {}).items() if room else ()):  # (a building with a room and several doors: in by one, out by any other. Kanto's gatehouses)
                t = tuple(int(v) for v in d.split(","))
                if r == room and t not in seen:
                    seen.add(t)
                    todo.append(t)
            if 0 <= n[0] < w and 0 <= n[1] < h and {"«": (-1, 0), "»": (1, 0)}.get(art[n[1]][n[0]]) == (dx, dy):   # (a bike ramp, ridden its way:
                for k in (1, 3):                                                                                   #  off it a tile on, or three in top gear)
                    land = (n[0] + dx * k, n[1] + dy * k)
                    if 0 <= land[0] < w and 0 <= land[1] < h and land not in seen and art[land[1]][land[0]] in OPEN:
                        seen.add(land)
                        todo.append(land)
            lp = (m.get("leaps") or {}).get("%d,%d,%s" % (n[0], n[1], {(1, 0): "r", (-1, 0): "l", (0, 1): "d", (0, -1): "u"}[(dx, dy)]))
            if lp and tuple(lp[:2]) not in seen:   # (a ramp taken its way: flung to its landing - Icirrus Gym, White 12-13)
                seen.add(tuple(lp[:2]))
                todo.append(tuple(lp[:2]))
            if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and (art[n[1]][n[0]] in OPEN or art[n[1]][n[0]] in "_()$027?'/"):  # (a ledge: crossed one way, near enough here; a waterfall: climbed with Waterfall; a crate: pushed aside; a Rock Climb wall)
                seen.add(n)
                todo.append(n)
    near = lambda t: any((t[0] + dx, t[1] + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    cut = [("exit", t) for t in exits if t not in seen and not near(t)]
    # (someone behind a counter is talked to across it: in a room, or a cave's desk - the Cliff Edge Gate's Safari desk, 11-22)
    over = lambda t: any(0 <= t[1] + dy < h and 0 <= t[0] + dx < w and art[t[1] + dy][t[0] + dx] == "m"
                                                      and (t[0] + 2 * dx, t[1] + 2 * dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    at = lambda x, y: art[y][x] if 0 <= y < h and 0 <= x < w else "c"
    over2 = lambda t: m.get("theme") == "room" and any(at(t[0] + dx, t[1] + dy) == "m" and at(t[0] + 2 * dx, t[1] + 2 * dy) == "m" and (t[0] + 3 * dx, t[1] + 3 * dy) in seen
                                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))  # (a counter two tiles deep)
    # (someone or an item on a shore you surf to: the Resort Area's Nugget, 11-20. Reached over the water, "~")
    wet, todo = set(seen), list(seen)
    while todo:
        x, y = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and n not in wet and (art[n[1]][n[0]] in OPEN or art[n[1]][n[0]] == "~"):
                wet.add(n)
                todo.append(n)
    by_surf = lambda t: any((t[0] + dx, t[1] + dy) in wet for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    # ("look_only": ["x,y", ...] - someone to see, not talk to, out of reach as in the game: Lorelei's dolls on her top
    #  shelf, FireRed's Four Island; Kanto 11-23)
    look = {tuple(int(v) for v in str(s).split(",")) for s in m.get("look_only", [])}
    cut += [(what, t) for what, ch in (("door", "D"), ("sign", "!"), ("person", "N")) for t in cells(ch)
            if not near(t) and not (ch == "N" and (t in look or over(t) or over2(t) or by_surf(t))) and not (ch == "D" and by_surf(t))]   # (a door you surf to: the Castelia Sewers in summer)
    assert not cut, f"{key}: out of reach {cut[:6]}"


def preview(key, m):
    """dev/builders/out/maps/<key>.png: the map as the game draws it, at half size (for a look)."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame
    sys.path.insert(0, os.getcwd())
    from src.dungeon import art
    if not pygame.display.get_init():
        pygame.display.init()
        pygame.display.set_mode((1, 1))
    if max(len(m["art"]), len(m["art"][0])) > 300:   # (12-07: Paldea's whole-area maps, 512 tiles a side - at 56 px a
        return                                          #  picture of gigabytes; drawn live in 3D, no flat look to check)
    surf = art.surface(m["art"], m.get("buildings", {}), 56, m.get("roofs"), m.get("theme"))
    art.draw_overheads(surf, m, 56)
    surf = pygame.transform.smoothscale(surf, (surf.get_width() // 2, surf.get_height() // 2))
    out = os.path.join("dev", "builders", "out", "maps")
    os.makedirs(out, exist_ok=True)
    pygame.image.save(surf, os.path.join(out, f"{key}.png"))


def safe_write(target, text, tries=8):
    """Write a whole file safely: to a temporary file beside it, then swapped in. Windows now and then refuses a write
    (OSError 22: another program holding the file a moment): wait and try again; never leave the file half written."""
    import time
    tmp = target + ".tmp"
    for i in range(tries):
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            os.replace(tmp, target)
            return
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(0.5 * (i + 1))


def shut_undrawn(maps):
    """Shut the tiles with nothing drawn under them (dev/builders/undrawn_tiles.json, written by dev/tools/undrawn_tiles.py from
    the ground sweep: past a room's wall, off a ledge's rim). Returns the maps it changed."""
    with open(os.path.join("dev", "builders", "undrawn_tiles.json"), encoding="utf-8") as f:
        todo, got = json.load(f), set()
    for name, tiles in sorted(todo.items(), key=lambda q: not q[0].startswith("sand ")):
        sand = name.startswith("sand ")   # (12-17, Alola: dry beach the import took for water - you surfed over the sand)
        key, _, room = name.replace("sand ", "").partition(":")
        m = maps.get(key)
        m = m and ((m.get("rooms") or {}).get(room) if room else m)
        if not m or "art" not in m:
            print(f"  (undrawn_tiles: no map {name})")
            continue
        art = [list(r) for r in m["art"]]
        for x, y in (map(int, t.split(",")) for t in tiles.split()):
            if y < len(art) and x < len(art[y]) and art[y][x] in ("o" if sand else '.",s'):
                art[y][x] = "." if sand else "c"
                got.add(key)
        m["art"] = ["".join(r) for r in art]
    return got


def main():
    shut = shut_undrawn(MAPS)
    for key, m in MAPS.items():
        if CHECKED is not None and key not in CHECKED | shut:
            continue
        parts = [(f"{key}_{i + 1}", dict(m, floors=None, **f)) for i, f in enumerate(m["floors"])] if m.get("floors")             else [(key, m)]
        parts += [(f"{key}__{r}", room) for r, room in (m.get("rooms") or {}).items()]  # (the rooms inside a town's buildings: each a map of its own)
        for d, r in (m.get("inside") or {}).items():
            x, y = (int(v) for v in d.split(","))
            assert m["art"][y][x] in "D1" and r in m["rooms"], f"{key}: inside {d} -> {r}: no door there, or no such room"   # (1: a route's room door, dungeon.with_rooms - Route 228's Regi ruins, 12-14)
        for name, part in parts:  # (a map of floors: each floor its own)
            check(name, part)
            reachable(name, part)
            preview(name, part)
            print(f"  {name}: {len(part['art'][0])} x {len(part['art'])}")
    __import__("place_hyper_trainers").apply(MAPS)   # (12-14: Hyper Training in the closed regions' battle lobbies - their looks are
    #  in dungeon_sprites.json already; dev/builders/place_hyper_trainers.py)
    __import__("place_trade_board").apply(MAPS)   # (12-15: Hisui's trade notices, by the Trading Post)
    safe_write(os.path.join("assets", "data", "town_maps.json"), json.dumps(MAPS, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
