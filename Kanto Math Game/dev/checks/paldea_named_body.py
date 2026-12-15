# Paldea's named people on sheets of their own (Sprites 12-15, Jordan's sign-off answers): Youssef, MC Sledge, the Treasure
# Eatery's regular, Peachy, Shige, Aya, Reese, Synclaire and the Coastal instructor, drawn after Scarlet's models
# (dev/builders/paldea_named.py) - each stands on the map wearing it. And the five Starmobile pictures are in the built maps.
#   SHOTS=<folder> bash dev/checks/run.sh paldea_named    (with pictures)
import json
import os
from src.core.sprite_paths import char_sheet
from src.states.overworld import dungeon as dn
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
F = story.story_flags
F["received_starter_paldea"] = True
OUT = os.environ.get("SHOTS")


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


WHO = {"Youssef": ("PALDEA_NAVI_BASE", None, "@student_youssef", 3), "MC Sledge": ("PALDEA_MONTENEVERA", None, "g5_mc_sledge.png", 3),
       "Regular": ("PALDEA_MEDALI", "shop_16", "g5_eatery_regular.png", 2), "Peachy": ("MOSSUI_TOWN", None, "g5_peachy.png", 3),
       "Shige": ("MOSSUI_TOWN", None, "g5_shige.png", 2), "Aya": ("MOSSUI_TOWN", None, "g5_aya.png", 2),
       "Reese": ("TERARIUM_CENTRAL_PLAZA", "club", "g5_reese.png", 1), "Synclaire": ("TERARIUM_CENTRAL_PLAZA", None, "g5_synclaire.png", 1),
       "Instructor": ("COASTAL_BIOME", None, "g5_bb_instructor.png", 2)}
for who, (area, room, sheet, n) in WHO.items():
    m = T[area]["rooms"][room] if room else T[area]
    looks = [o["_look"] for o in walk(m["people"]) if o.get("text") == who and o.get("_look")]
    check(len(looks) == n and set(looks) == {"sheet:" + sheet}, f"{who}: {looks}")
    drawn = dn.sprite_map(g)["figures"].get(f"{area}:{who}") or {}
    check(drawn.get("sheet") == sheet, f"   drawn so: {drawn}")
    for v in ("SCARLET", "VIOLET"):
        F["paldea_version"] = v
        name = dn.scene_sheet(g, sheet)
        p = char_sheet(g, name)
        im = pygame.image.load(p).convert_alpha() if os.path.isfile(p) else None
        cell = lambda r, f: pygame.image.tostring(im.subsurface((f * 32, r * 48, 32, 48)), "RGBA")
        check(im is not None and im.get_size() == (128, 192) and all(len({cell(r, f) for f in range(4)}) == 3 for r in range(4)),
              f"   {v.title()}: {name} stands and steps both ways, all four ways")
F["paldea_version"] = "VIOLET"; uva = dn.scene_sheet(g, "@student_youssef")
F["paldea_version"] = "SCARLET"
check("uva" in uva and "naranja" in dn.scene_sheet(g, "@student_youssef"), "Youssef wears his save's Academy")
got = {o["sprite"] for k in T if k.startswith("PALDEA_") for o in walk(T[k]) if str(o.get("sprite", "")).startswith("alt:966")}
check(got == {"alt:966_starmobile_" + c for c in ("segin", "schedar", "navi", "ruchbah", "caph")}, f"the Starmobiles in the built maps ({len(got)})")
if OUT:
    said = []
    exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
    from src.states.overworld import CityState, PlayState
    FLAGS = {"Synclaire": ["pd_ud_done"], "Reese": ["pd_bb_club"], "Shige": ["pd_mochi_out"], "Aya": ["pd_mochi_out"], "Regular": ["pd_larry_signup"],
             "Instructor": ["pd_bb_terarium"]}
    for who, (area, room, sheet, n) in WHO.items():
        for f in FLAGS.get(who, ()):
            F[f] = True
        m = T[area]["rooms"][room] if room else T[area]
        st = town(area, (2, 2), room=room)
        k = next(k for k, o in st.people.items() if any(isinstance(c, dict) and c.get("text") == who for c in _opts(o)))
        st = town(area, (k[0], k[1] + 2), room=room, face=(0, -1)); settle(60)
        st.draw()
        pygame.image.save(g.screen, os.path.join(OUT, f"named_{who.replace(' ', '_')}.png"))
print("##### %d failures" % len(fails))
