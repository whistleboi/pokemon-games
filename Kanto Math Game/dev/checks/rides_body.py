# Riding your Pokemon on the map (12-02, the hub for Jordan: "Make riding sprite bases for regions with riding pokemon";
# Jordan: you seated on a big mount, "the side and back view of the player needs to be visible"; src/world/rides.py).
#   bash dev/checks/run.sh rides
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os as _os
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from src.states.overworld import PlayState as _PS
from src.states.overworld import dungeon as _dn
from src.world import rides as _rides

print("1) the ride sheets, and you on each one, every way")
_bad = [n for n in _rides.SEATS if not _os.path.isfile("assets/graphics/dungeon/rides/%s.png" % n)]
check(not _bad, f"a walking sheet for every ride ({len(_rides.SEATS)}; missing {_bad})")
_pl = pygame.image.load(char_sheet("assets", "pt_hero.png")).convert_alpha()
_hidden = []
import numpy as _np
for n in _rides.SEATS:
    for row, f in enumerate(((0, 1), (-1, 0), (1, 0), (0, -1))):
        cell = pygame.transform.scale(_pl.subsurface((0, row * 48, 32, 48)), (96, 144))
        img = _rides.compose(g, n, f, 0, cell)
        blank = cell.copy(); blank.fill((0, 0, 0, 0)); blank.set_at((48, 140), (1, 1, 1, 255))   # (a rider of one pixel: the mount alone)
        alone = _rides.compose(g, n, f, 0, blank)
        # (how much of you shows: the pixels where you on it differ from it alone, against your own size, head to hips)
        if img is None or alone is None or img.get_size() != alone.get_size():
            seen = (img.get_bounding_rect().h if img else 0) > 0 and 1.0
        else:
            d = _np.abs(pygame.surfarray.array3d(img).astype(int) - pygame.surfarray.array3d(alone).astype(int)).sum(2) > 30
            mine = (pygame.surfarray.pixels_alpha(cell) > 0).sum() * _rides.CUT
            seen = d.sum() / max(1, mine)
        if seen < (0.35 if row == 0 else 0.6):   # (facing you, your head and shoulders; else most of you)
            _hidden.append((n, f, round(float(seen), 2)))
check(not _hidden, f"you show on every ride from every side - your head over its back or head ({_hidden[:6]})")

print("2) which ride, by what you're doing")
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.story_flags.update({"kalos_version": "X", "alola_version": "SUN"})


def _on(region, area, **flags):
    story.enter_region(region)
    for f in ("hi_ride_wyrdeer", "hi_ride_basculegion", "al_ride_tauros", "al_ride_sharpedo", "xy_ride_rhyhorn", "xy_ride_mamoswine", "xy_ride_skiddo"):
        story.story_flags.pop(f, None)
    story.story_flags.update(flags)
    story.current_area_key = area; story.story_flags["visited_" + area] = True
    g.walk_town_pos = g.walk_town_room = None
    g.change_state(_PS(g))
    for _ in range(4):
        g.current_state.update()
    return g.current_state


_real_run = _dn.running
t = _on("HISUI", "HORSESHOE_PLAINS", hi_ride_wyrdeer=True)
check(_rides.active(t) == "wyrdeer", f"Hisui's fields with Wyrdeer: on Wyrdeer ({_rides.active(t)})")
t = _on("HISUI", "HORSESHOE_PLAINS")
check(_rides.active(t) is None, "...not yet given: on foot")
_dn.running = lambda: True
t = _on("ALOLA", "ALOLA_ROUTE_13", al_ride_tauros=True)
check(_rides.active(t) == "tauros", f"an Alola route, running, Tauros registered: on Tauros ({_rides.active(t)})")
_dn.running = lambda: False
check(_rides.active(t) is None, "...walking: on foot")
_dn.running = _real_run
t = _on("KALOS", "KALOS_ROUTE_9", xy_ride_rhyhorn=True)
check(_rides.active(t) == "rhyhorn", f"Kalos's Route 9 on Rhyhorn ({_rides.active(t)})")
t.facing = (-1, 0); t.draw()
me = t._player_img()
check(me is not None and me.get_height() > 120 and me in _dn.PERSON_FRAMES, f"...drawn as you on Rhyhorn ({None if me is None else me.get_size()})")
t = _on("KALOS", "KALOS_ROUTE_9")
me = t._player_img()
check(me is not None and me.get_height() < 100, "off it: you on foot again")
print(f"##### {fails} failures")
