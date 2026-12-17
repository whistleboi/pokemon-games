# No freeze while you walk (12-17): the Journal's way worked out a few ms a frame, wild Pokemon placed from a kept table.
# The same answers as at once. src/world/think.py, src/world/guide_look.py, src/dungeon/core.py (_far_spots)
#   bash dev/checks/run.sh smooth_walk
import gc, json, random, time
said = []; fails = []


def check(ok, msg):
    print("  " + (" ok  " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


from src.states.overworld import CityState, PlayState
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.dungeon import core
from src.world import think, guide_look as GL, guide_arrow as GA
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
flags = story.story_flags
flags.update({"galar_version": "SHIELD", "paldea_version": "SCARLET", "kalos_version": "X", "xy_woke": True, "received_starter_kalos": True})
story.repel_routes = 99999
TM = json.load(open("assets/data/town_maps.json", encoding="utf8"))

print("1) a job: stopped in the middle, the same answer")


def count(n):
    out = {}
    for i in range(n):
        out[i] = i * 2
        think.tick()
    return sum(out.values()), len(think.spent(out))


job = think.Job(lambda: count(60000)); turns = 0
while not job.done:
    job.run(1); turns += 1
check(job.value == count(60000) and turns > 5, f"over {turns} turns: {job.value}")
check(gc.isenabled(), "the garbage collector is back on after it")
job = think.Job(lambda: count(10 ** 9)); job.run(1)
check(not gc.isenabled() and not job.ready, "held back while one is at work")
think.frame_over(); think.frame_over()
check(gc.isenabled(), "...and on again once a frame goes by without it")
job.stop()
check(job.done and gc.isenabled(), "one nobody wants any more ends")
job = think.Job(lambda: 1 // 0)
try:
    job.run(5); check(False, "an error is told")
except ZeroDivisionError:
    check(True, "an error in it comes out where it's run")

print("2) where a wild Pokemon comes: the same tile from the same dice")


def plain(floor, rng, far, least):
    ok = [(x, y) for y in range(floor.h) for x in range(floor.w) if not floor.occupied(x, y) and (x, y) != floor.start
          and floor.walkable(x, y) and abs(x - far[0]) + abs(y - far[1]) >= least]
    grass = [t for t in ok if floor.tile(*t) == core.GRASS]
    if grass and rng.random() < 0.75:
        ok = grass
    return rng.choice(ok) if ok else None


bad = 0
for s in range(60):
    r = random.Random(s); w, h = r.randint(70, 110), r.randint(64, 80); f = core.Floor(w, h); p = r.choice([0, 0.03, 0.5, 0.9])
    for y in range(h):
        for x in range(w):
            if r.random() < p:
                f.tiles[y][x] = r.choice([core.FLOOR, core.GRASS, core.WATER, core.SURF]) if s % 3 else core.FLOOR
    for k in range(5):
        f.exits[(r.randrange(w), r.randrange(h))] = "A"
        f.movers.append(core.Mover("wild", r.randrange(w), r.randrange(h), None))
    f.movers[0].size = 2
    for k in range(4):
        f.tiles[r.randrange(h)][r.randrange(w)] = r.choice([core.WALL, core.GRASS])   # (a tree cut, a boulder pushed)
        at, d = (r.randrange(w), r.randrange(h)), r.choice([0, 1, 5, 9])
        a, b = random.Random(s * 9 + k), random.Random(s * 9 + k)
        bad += plain(f, a, at, d) != core._free_tile(f, b, prefer_grass=True, far_from=at, min_dist=d) or a.random() != b.random()
check(not bad, f"240 spots on 60 floors, {bad} different")

print("3) the Journal's way in pieces: the same as at once")


def ground(key):
    a = TM[key]["art"]
    return [(x, y) for y in range(2, len(a) - 2) for x in range(2, len(a[y]) - 2) if all(a[y + j][x + i] in '.,' for j in (-1, 0, 1) for i in (-1, 0, 1))]


def forget(st):
    for k in [k for k in st.__dict__ if k.startswith(("_look_", "_step_key", "_step_big", "_step_hit", "_way_", "_fig_", "_guide_", "_open_kept", "_route_tiles", "_trail"))]:
        st.__dict__.pop(k)


def put(st, t):
    if hasattr(st, "run"):
        st.run.player = st.anim_from = st.partner = st.partner_from = t
    else:
        st.player = st.anim_from = st.partner = st.partner_from = t


real_ticks = pygame.time.get_ticks
for region, key in (("PALDEA", "PALDEA_AREA_TWO"), ("PALDEA", "PALDEA_AREA_ONE_NORTH"), ("HISUI", "HORSESHOE_PLAINS"), ("GALAR", "GALAR_ROUTE_3"),
                    ("KALOS", "KALOS_ROUTE_3"), ("KALOS", "LUMIOSE_CITY"), ("ALOLA", "HAUOLI_CITY"), ("PALDEA", "LOS_PLATOS")):
    story.starting_region = region; story.badges.setdefault(region, [])
    spots = ground(key); r = random.Random(7)
    town_ = g.loader.area_data["STORY_PROGRESSION"][key].get("area_type") == "town"
    st = town(key, spots[len(spots) // 2]) if town_ else walked(key, spots[len(spots) // 2])
    pygame.time.get_ticks = lambda: 50000   # (the clock still: one second's answer)
    same, pieces, worst, at_once, got = 0, 0, 0.0, 0.0, []
    for t in r.sample(spots, 3):
        put(st, t); forget(st); t0 = time.perf_counter()
        was = st._guide_spot(); at_once = max(at_once, time.perf_counter() - t0); trail = list(getattr(st, "_trail", None) or ())
        forget(st)
        for _ in range(20000):
            t0 = time.perf_counter(); GL._run(st, 2.0); worst = max(worst, time.perf_counter() - t0); pieces += 1
            if st.__dict__.get("_look_job") is None:
                break
        same += GL.spot(st) == was and list(getattr(st, "_trail", None) or ()) == trail
        got.append(was)
    check(same == 3 and any(got), f"{key}: {same} of 3 the same, way and all ({got[-1]}; at once {at_once * 1000:.0f} ms, in {pieces} pieces the longest {worst * 1000:.0f} ms)")
    if at_once > 0.1:
        check(worst < at_once * 0.6, f"   {key}: no piece near as long as the whole")
    pygame.time.get_ticks = real_ticks

print("4) asked for")
st = walked("PALDEA_AREA_TWO", ground("PALDEA_AREA_TWO")[9000]); forget(st)
press = GL.PRESS; GL.PRESS = 1.0
st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q, unicode="q", mod=0)])
early = getattr(st, "_guide_arrow", None); n = 0
while not getattr(st, "_guide_arrow", None) and n < 3000:
    GL.frame(st); n += 1
check(early is None and getattr(st, "_guide_arrow", None), f"Q before it's found: the arrow goes as soon as it is ({n} frames on)")
GL.PRESS = press; st._guide_arrow = None
st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q, unicode="q", mod=0)])
check(getattr(st, "_guide_arrow", None), "Q with it found: at once")
forget(st); GL._run(st, 1.0); job = st._look_job
hit = st._guide_spot()
check(job.done and hit, f"asked outright in the middle of it: finished, and answered ({hit})")
forget(st); GL._run(st, 1.0); job = st._look_job
st = walked("KALOS_ROUTE_3", ground("KALOS_ROUTE_3")[50]); GL.frame(st)
check(job.done, "a place you've left: its search ends")

print(f"##### {len(fails)} failures")
