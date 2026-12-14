# ---- memory over a long walk (12-14, hub: each area's map stayed in reference cycles Python's collector reached late,
#      about 70 MB per area; a long play session walking area to area grew the same way - on a phone that matters)
exec(open("dev/checks/dungeon_lib.py").read())
import gc
import psutil
from src.core import area_memory

g.dungeon_routes = g.walk_towns = True
proc = psutil.Process()


def rss():
    return proc.memory_info().rss // 2**20


_prog = g.loader.area_data["STORY_PROGRESSION"]
areas = [k for k, a in _prog.items() if isinstance(a, dict) and str(a.get("region") or "").upper() in ("KANTO", "JOHTO")
         and not a.get("soaring")][:64]
check(len(areas) >= 50, f"50+ areas to walk ({len(areas)})")


def walk(on):
    g.area_gc = on
    gc.collect()
    area_memory._last.clear()
    start = rss()
    seen = [start]
    came = None
    for a in areas:
        try:
            kanto(a, came)
            for _ in range(3):
                g.current_state.update()
                g.current_state.draw()
        except Exception as e:
            print("   (skip", a, repr(e)[:60], ")")
        came = a
        seen.append(rss())
    return start, max(seen), seen[-1]


print("1) Without letting go (the old way)")
s0, peak0, end0 = walk(False)
print(f"   start {s0} MB, peak {peak0} MB, end {end0} MB: grew {end0 - s0} MB")
gc.collect()
print("2) Letting go of each area as you leave it")
s1, peak1, end1 = walk(True)
print(f"   start {s1} MB, peak {peak1} MB, end {end1} MB: grew {end1 - s1} MB; {area_memory.collections} collections, {area_memory.spent_ms} ms in all")
check(peak1 - s1 < 1200, f"a {len(areas)}-area walk keeps memory down (peak +{peak1 - s1} MB; without: +{peak0 - s0} MB)")
check(peak1 - s1 < (peak0 - s0) * 0.6 or peak0 - s0 < 600, f"much less than without ({peak1 - s1} vs {peak0 - s0} MB)")
check(area_memory.spent_ms < 400 * max(1, area_memory.collections), f"each collection short enough to hide in the crossfade ({area_memory.spent_ms // max(1, area_memory.collections)} ms each)")
check(area_memory.collections > 0, f"it collected on the way ({area_memory.collections} times, {area_memory.spent_ms} ms in all)")
print(f"##### {fails} failures")
