# The five Starmobiles' own battle pictures (Sprites 12-15, Jordan's sign-off answers): drawn from Scarlet's models, worn by
# the story battle's Revavroom (wear_picture) and shown as its Trainer opens it. dev/builders/starmobiles.py.
# 12-17: their map walking sheets (dev/builders/starmobile_walks.py), worn by that Revavroom (ow_look); in the OVERWORLD
# battle style the fight is on the map (titan_view.OnMapView: "on_map"), the car facing you.
#   bash dev/checks/run.sh paldea_starmobiles
import os
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


from src.world import story_events as SE
from src.states.overworld import common as C
from src.vfx.animations import battle_sprite
g.live3d_headless = True
F = story.story_flags
F["received_starter_paldea"] = True
F["paldea_version"] = "SCARLET"
story.inventory["TERA_ORB"] = 1
story.current_area_key = "PALDEA_AREA_TWO"
story.player_team = [mk(909)]
for p in story.player_team:
    p.level = 60; p.current_hp = p.get_max_hp()
plain = pygame.image.tostring(mk(966).image, "RGBA")
seen = set()
OUT = os.environ.get("SHOTS")
for ev, crew in (("paldea_starmobile", "segin"), ("paldea_schedar_starmobile", "schedar"), ("paldea_navi_starmobile", "navi"),
                 ("paldea_ruchbah_starmobile", "ruchbah"), ("paldea_caph_starmobile", "caph")):
    info = SE.EVENTS[ev]["battle"]
    pic = g.assets.alt_picture("966_starmobile_" + crew)
    check(pic is not None and pic.get_width() == pic.get_height() and pic.get_bounding_rect().height == 144, f"{crew}: its picture")
    intro = C._start_event_battle(g, story.current_area_key, info, "x")
    b = intro.next_state
    foe = b.opponent_team[0]
    raw = pygame.image.tostring(foe.image, "RGBA")
    check(foe.id == 966 and raw != plain and raw not in seen, f"{crew}: the Revavroom wears it, and no other crew's")
    seen.add(raw)
    img = battle_sprite(foe, "opponent")
    check(img.get_bounding_rect().height <= 720 * .41 and img.get_bounding_rect().height > 240, f"{crew}: big, and on the screen {img.get_size()}")
    if OUT:
        g.change_state(intro)
        for _ in range(90):
            intro.update()
        intro.draw()
        pygame.image.save(g.screen, os.path.join(OUT, f"{crew}_intro.png"))
        g.change_state(b)
        drive(b, 500, stop=lambda: False) if "stop" in drive.__code__.co_varnames else drive(b, 500)
        b.draw()
        pygame.image.save(g.screen, os.path.join(OUT, f"{crew}_battle.png"))
check(pygame.image.tostring(mk(966).image, "RGBA") == plain, "an ordinary Revavroom keeps its own")

print("2) on the map")
import json
from src.states.overworld import titan_view as TV
from src.states.overworld import dungeon as dn
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


baked = [o for k in T for o in walk(T[k]) if str(o.get("sprite", "")).startswith("alt:966")]
check(len(baked) == 5 and all(o.get("on_map") for o in baked), f"the built maps' five battles are fought on the map ({len(baked)})")
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
F["pd_cassiopeia_1"] = True
st = town("PALDEA_SEGIN_BASE", (20, 20))
check(hasattr(st, "_follower_img"), f"a walked map: {type(st).__name__}")
looks = set()
for ev, crew in (("paldea_starmobile", "segin"), ("paldea_schedar_starmobile", "schedar"), ("paldea_navi_starmobile", "navi"),
                 ("paldea_ruchbah_starmobile", "ruchbah"), ("paldea_caph_starmobile", "caph")):
    p = "assets/graphics/dungeon/followers/966_starmobile_%s.png" % crew
    im = pygame.image.load(p).convert_alpha()
    cell = lambda r, f: pygame.image.tostring(im.subsurface((f * 96, r * 96, 96, 96)), "RGBA")
    check(im.get_size() == (384, 384) and all(len({cell(r, f) for f in range(4)}) == 2 for r in range(4))
          and len({cell(r, 0) for r in range(4)}) == 4, f"{crew}: its sheet - four sides, each dipping on its wheels")
    info = SE.EVENTS[ev]["battle"]
    for style in ("TRADITIONAL", "OVERWORLD"):
        story.battle_style = style
        g.change_state(st)
        b = C._start_event_battle(g, "PALDEA_SEGIN_BASE", info, "x").next_state
        foe = b.opponent_team[0]
        view = getattr(b, "titan_view", None)
        if style == "TRADITIONAL":
            check(view is None, f"   classic: the battle screen")
            continue
        img = st._follower_img(foe, (0, 1))
        looks.add(pygame.image.tostring(img, "RGBA") if img else None)
        check(type(view).__name__ == "OnMapView" and view.sprite(foe, "opponent") is not None and img is not None,
              f"   overworld: on the map, the car facing you {img.get_size() if img else None}")
        if OUT:
            g.change_state(b)
            drive(b, 300, stop=lambda: False) if "stop" in drive.__code__.co_varnames else drive(b, 300)
            b.draw()
            pygame.image.save(g.screen, os.path.join(OUT, f"{crew}_on_map.png"))
check(len(looks) == 5 and None not in looks, "five cars, each its own")
plainimg = st._follower_img(mk(966), (0, 1))
check(plainimg is not None and pygame.image.tostring(plainimg, "RGBA") not in looks, "an ordinary Revavroom walks as itself")
story.battle_style = "TRADITIONAL"
print("##### %d failures" % len(fails))
