# Kalos's trainer portraits (11-30, Region Checklist; Jordan 11-30: "render X's own"): X has no 2D pictures for its trainers
# - in battle each stands as their 3D model - so every class X stands its trainers in, and the story's named people, are
# rendered from X's own models (kanto_handoff/kalos_map_tools/xtrainers.py bake: assets/sprites/trainers/kx_tp_<model>.png)
# and worn by the trainers X has them as (xtrainers.py apply: the area data's sprites; kalos_portraits.json, which kalos.py's
# last block dresses the maps' own battles from). Screenshots: dev/checks/out/kalos_portrait_*.png
#   bash dev/checks/run.sh kalos_portraits
import json
import os
import pygame
from src.states.battle import TrainerBattleState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("KALOS")
D = os.path.join("assets", "sprites", "trainers")
TAB = json.load(open(os.path.join("dev", "builders", "town_maps", "kalos_portraits.json"), encoding="utf-8"))
A = g.loader.area_data["STORY_PROGRESSION"]
T = json.load(open(os.path.join("assets", "town_maps.json"), encoding="utf-8"))


def battles(o):
    if isinstance(o, dict):
        if isinstance(o.get("team"), list) and isinstance(o.get("sprite"), str):
            yield o
        for v in o.values():
            yield from battles(v)
    elif isinstance(o, list):
        for v in o:
            yield from battles(v)


print("1) X's own pictures")
pics = sorted(f for f in os.listdir(D) if f.startswith("kx_tp_"))
sizes = {pygame.image.load(os.path.join(D, f)).get_size() for f in pics}
check(len(pics) >= 75 and sizes == {(192, 192)}, f"{len(pics)} portraits from X's models, each 192 x 192 ({sizes})")
alpha = pygame.image.load(os.path.join(D, "kx_tp_15.png"))
check(alpha.get_at((2, 2))[3] == 0 and alpha.get_bounding_rect().height > 150,
      "see-through round the figure, the figure filling the height (Viola)")
used = {s for t in (TAB["by_key"], TAB["by_name"], TAB["by_class"], TAB["by_person"]) for s in t.values()}
check(all(os.path.isfile(os.path.join(D, s)) for s in used), f"every portrait the table names is there ({len(used)})")

print("2) worn as X has them")
kal = [a for a in A.values() if isinstance(a, dict) and str(a.get("region", "")).upper() == "KALOS"]
ab = [b for a in kal for b in battles(a)]
kx = [b for b in ab if b["sprite"].startswith("kx_tp_")]
check(len(kx) >= 240, f"{len(kx)} of the {len(ab)} trainers in Kalos's areas wear X's models")
r3 = next(b for b in A["KALOS_ROUTE_3"]["trainer_pool"] if b["name"] == "Schoolboy Brighton")
check(r3["sprite"] == "kx_tp_48.png", f"Route 3's Schoolboy Brighton: the Schoolboy X stands him as ({r3['sprite']})")
gym = A["SANTALUNE_CITY"].get("gym") or {}
lead = next((b for b in battles(gym) if "Viola" in str(b.get("name"))), None)
check(lead and lead["sprite"] == "kx_tp_15.png", f"Viola wears her own model ({lead and lead['sprite']})")
el = [b["sprite"] for b in battles(A["KALOS_POKEMON_LEAGUE"]) if b.get("class") in ("ELITE_FOUR", "CHAMPION")]
check(set(el) >= {"kx_tp_10.png", "kx_tp_11.png", "kx_tp_12.png", "kx_tp_13.png", "kx_tp_14.png"},
      f"the Elite Four and Diantha in theirs ({sorted(set(el))})")
mb = [b for k, m in T.items() if str((A.get(k) or {}).get("region", "")).upper() == "KALOS" for b in battles(m)]
for who, want in (("Trevor", "kx_tp_5.png"), ("Mable", "kx_tp_29.png"), ("Xerosic", "kx_tp_28.png")):
    got = {b["sprite"] for b in mb if who in str(b.get("name")) and b.get("class") != "POKEMON"}
    check(got == {want}, f"the maps' own battles too: {who} ({got})")
mon = [b for b in mb if b.get("class") == "POKEMON"]
check(all(not b["sprite"].startswith("kx_tp_") for b in mon), "a Pokemon's own battle keeps its picture (no trainer)")

print("3) in a battle")
story.player_team = [mk(650)]
for who, spr in (("Viola", "kx_tp_15.png"), ("Lass", "kx_tp_71.png")):
    b = TrainerBattleState(g, [mk(664)], trainer_img_name=spr, trainer_class="LASS", trainer_name=who)
    g.change_state(b)
    for _ in range(30):
        g.current_state.update()
    b.show_trainer, b.trainer_slide_offset = True, 0   # (the picture as the trainer stands in, before the first throw)
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_portrait_{who.lower()}.png")
    img = g.assets.get_trainer_image(spr)
    check(img is not None and img.get_height() == int(g.assets.height * 0.6), f"{who}: the portrait loads at the battle's size")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
