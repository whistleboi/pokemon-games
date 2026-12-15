# The five Starmobiles' own battle pictures (Sprites 12-15, Jordan's sign-off answers): drawn from Scarlet's models, worn by
# the story battle's Revavroom (wear_picture) and shown as its Trainer opens it. dev/builders/starmobiles.py.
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
print("##### %d failures" % len(fails))
