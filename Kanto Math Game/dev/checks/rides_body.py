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
_bad = [n for n in _rides.SEATS if _rides._sheet(g, n) is None] + [n for n in _rides.SHEETS if _rides._sheet(g, n + "_shiny") is None]
_bad += [n for n in (set(_rides.PARTNERS.values()) | set(_rides.SURFERS.values())) if n not in _rides.SEATS]   # (12-12)
check(not _bad, f"a walking sheet for every ride ({len(_rides.SEATS)}; missing {_bad})")
_who = g.loader.area_data["GAME_CONFIG"]["PLAYABLE_CHARACTERS"]
_players = _dn.sprite_map(g)["players"]
_none = [w for w in _who if w not in _rides.riders(g) or w not in _players]
check(not _none, f"every character you can be has a riding picture and a walking sheet of their own ({len(_who)}; missing {_none})")
_hidden, _off = [], []
for w in _who:   # (12-12: your riding picture painted one colour, to count what the mount leaves showing and where its middle is)
    g.player_character = w
    walk = pygame.image.load(char_sheet("assets", _players[w])).convert_alpha()
    cw, ch = walk.get_width() // 4, walk.get_height() // 4
    pic = _rides._sheet(g, "riders/" + w)
    paint = pygame.mask.from_surface(pic).to_surface(setcolor=(255, 0, 255, 255), unsetcolor=(0, 0, 0, 0))
    for n in _rides.SEATS:
        for row, f in enumerate(((0, 1), (-1, 0), (1, 0), (0, -1))):
            cell = walk.subsurface((0, row * ch, cw, ch)); cell = cell.subsurface(cell.get_bounding_rect())
            k = _dn.person_scale(_players[w], cw, ch) or 3.6
            cell = pygame.transform.scale(cell, (round(cell.get_width() * k), round(cell.get_height() * k)))
            _rides._cache.clear(); _rides._cache[("sheet", "riders/" + w)] = paint
            img = _rides.compose(g, n, f, 0, cell)
            me = pygame.mask.from_threshold(img, (255, 0, 255), (1, 1, 1, 255))
            mine = pygame.mask.from_surface(cell).count()
            if me.count() < mine * (0.45 if row == 0 else 0.6):   # (facing you, your head and shoulders; else most of you)
                _hidden.append((w, n, f, round(me.count() / mine, 2)))
            box = me.get_bounding_rects()
            if n in ("lapras", "wyrdeer") and row in (0, 3):   # (Jordan 12-12: "centered on lapras front and back, and wyrdeer front")
                _m = pygame.mask.from_surface(img); _b = _m.get_bounding_rects()[0]
                _l, _r = min(q.left for q in box), max(q.right for q in box)
                _c = abs((_l + _r) / 2 - _b.centerx)
                if _c > 4:
                    _off.append((w, n, f, _c))
_rides._cache.clear()
check(not _hidden, f"you show on every ride from every side, whoever you are ({len(_hidden)}: {_hidden[:6]})")
check(not _off, f"you sit in the middle of Lapras and Wyrdeer, front and back ({_off[:6]})")
g.player_character = "red"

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


def _with(pid, shiny=False, form="normal"):
    m = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    m.is_shiny, m.form = shiny, form
    story.player_team = [m]


print("3) Kanto: the Pokemon behind you carries you (Let's Go's 18, Jordan 12-12); Hoenn: ORAS's three surfers")
check(len(_rides.PARTNERS) == 18, f"Let's Go's 18 ({len(_rides.PARTNERS)})")
_dn.running = lambda: True
_with(59)
t = _on("KANTO", "KANTO_ROUTE_1")
check(_rides.active(t) == "arcanine" and t.follower() is None, f"running on Route 1, Arcanine first: on Arcanine, none behind you ({_rides.active(t)}, {t.follower()})")
check(t._player_img().get_height() > 120, "...drawn as you on Arcanine")
_dn.running = lambda: False
check(_rides.active(t) is None and t.follower() is story.player_team[0], "...walking: on foot, Arcanine behind you")
_dn.running = lambda: True
_with(143, shiny=True)
check(_rides.active(t) == "snorlax_shiny" and t._player_img().get_height() > 120, f"a shiny Snorlax: ridden in its own colours ({_rides.active(t)})")
_with(59, form="hisui")
check(_rides.active(t) is None, "Hisuian Arcanine: not one of them")
_with(25)
check(_rides.active(t) is None, "Pikachu: on foot")
_with(59); story.player_team[0].current_hp = 0
check(_rides.active(t) is None, "a fainted Arcanine: on foot")
_with(59)
check(_rides.active(_on("KANTO", "MT_MOON")) is None, "Mt. Moon: on foot in a cave")
check(_rides.active(_on("KANTO", "VIRIDIAN_CITY")) is None, "a city: on foot")
check(_rides.active(_on("JOHTO", "JOHTO_ROUTE_29")) is None, "Johto: on foot")
_real_water = _rides.on_water
_rides.on_water = lambda state: True
t = _on("KANTO", "KANTO_ROUTE_19")
_champ = story.story_flags.pop("beat_champion", None)
_got = {}
for pid in (59, 130, 131, 6, 142, 149):
    _with(pid); _got[pid] = _rides.active(t)
check(_got == {59: None, 130: "gyarados_water", 131: "lapras_water", 6: None, 142: None, 149: None}, f"on the sea: Gyarados and Lapras ({_got})")
story.story_flags["beat_champion"] = True
for pid in (6, 142, 149):
    _with(pid); _got[pid] = _rides.active(t)
check([_got[p] for p in (6, 142, 149)] == ["charizard_water", "aerodactyl_water", "dragonite_water"], f"...the Champion's flyers too ({_got})")
check(all(_rides.swimming(n) for n in _got.values() if n) and not _rides.swimming("gyarados"), "...with no Surf mount under you")
if _champ is None:
    story.story_flags.pop("beat_champion", None)
t = _on("HOENN", "HOENN_ROUTE_106")
for pid in (320, 319, 382, 279):
    _with(pid); _got[pid] = _rides.active(t)
check([_got[p] for p in (320, 319, 382, 279)] == ["wailmer_water", "sharpedo_water", "kyogre_water", None], f"Hoenn's sea ({_got})")
check(t._player_img() is not None, "...and you're drawn")
_rides.on_water = _real_water
_dn.running = _real_run
check(_rides.picture(g, "mantine", (1, 0)) is not None, "Mantine Surf: you on Mantine")
_soar = __import__("src.states.overworld.soaring3d", fromlist=["Soaring3DState"])
_me = _soar.Soaring3DState._rider(type("S", (), {"game": g})())
check(_me is not None and _me.get_height() >= 30, f"Soaring: you seated on Latios's back ({_me and _me.get_size()})")
print(f"##### {fails} failures")
