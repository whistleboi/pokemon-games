# Kalos's trainer portraits (11-30, Region Checklist; Jordan 11-30: "All 2d fan made sprites. Find a comparable 5th Gen
# sprite for basic trainer classes missing"): every Kalos trainer wears a 2D sprite - X's classes from the fan remake
# Everlasting X Devastating Y (assets/graphics/sprites/trainers/exdy_<class>.png, picked by the class X stands each trainer as),
# the named people their own, any other class its Gen 5 sprite (kanto_handoff/kalos_map_tools/xportraits2d.py: the area
# data's sprites and kalos_portraits.json, which kalos.py's last block dresses the maps' own battles from).
# Screenshots: dev/checks/out/kalos_portrait_*.png
#   bash dev/checks/run.sh kalos_portraits
import json
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
import os
import pygame
from src.states.battle import TrainerBattleState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("KALOS")
D = os.path.join("assets", "graphics", "sprites", "trainers")
TAB = json.load(open(os.path.join("dev", "builders", "town_maps", "kalos_portraits.json"), encoding="utf-8"))
A = g.loader.area_data["STORY_PROGRESSION"]
T = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))


def battles(o):
    if isinstance(o, dict):
        if isinstance(o.get("team"), list) and isinstance(o.get("sprite"), str):
            yield o
        for v in o.values():
            yield from battles(v)
    elif isinstance(o, list):
        for v in o:
            yield from battles(v)


print("1) the 2D sprites")
pics = sorted(f for f in os.listdir(D) if f.startswith("exdy_"))
check(len(pics) >= 60 and not any(f.startswith("kx_tp_") for f in os.listdir(D)),
      f"{len(pics)} of Everlasting X Devastating Y's trainer sprites; X's model renders gone")
lass = pygame.image.load(os.path.join(D, "exdy_lass.png"))
check(lass.get_width() == lass.get_height() and lass.get_at((0, 0))[3] == 0 and lass.get_bounding_rect().bottom >= lass.get_height() - 2,
      "square, see-through round the figure, feet at the bottom (Lass)")
used = {s_ for t in TAB.values() for s_ in t.values()}
check(all(os.path.isfile(os.path.join(D, s_)) for s_ in used), f"every sprite the table names is there ({len(used)})")

print("2) worn as X has them")
kal = [a for a in A.values() if isinstance(a, dict) and str(a.get("region", "")).upper() == "KALOS"]
ab = [b for a in kal for b in battles(a)]
two = [b for b in ab if b["sprite"].startswith("exdy_")]
check(len(two) >= 200, f"{len(two)} of the {len(ab)} trainers in Kalos's areas wear Everlasting X Devastating Y's sprites")
r3 = next(b for b in A["KALOS_ROUTE_3"]["trainer_pool"] if b["name"] == "Schoolboy Brighton")
check(r3["sprite"] == "exdy_schoolboy.png", f"Route 3's Schoolboy Brighton: a Schoolboy ({r3['sprite']})")
r22 = next(b for b in A["KALOS_ROUTE_22"]["trainer_pool"] if b["name"] == "Rising Star Louise")
check(r22["sprite"] == "exdy_risingstar_f.png", f"Route 22's Rising Star Louise: a Rising Star, not an Ace Trainer ({r22['sprite']})")
gym = A["SANTALUNE_CITY"].get("gym") or {}
lead = next((b for b in battles(gym) if "Viola" in str(b.get("name"))), None)
check(lead and lead["sprite"] == "viola.png", f"Viola keeps her own sprite ({lead and lead['sprite']})")
el = [b["sprite"] for b in battles(A["KALOS_POKEMON_LEAGUE"]) if b.get("class") in ("ELITE_FOUR", "CHAMPION")]
check(set(el) >= {"malva.png", "siebold.png", "wikstrom.png", "drasna.png", "diantha.png"},
      f"the Elite Four and Diantha in theirs ({sorted(set(el))})")
mb = [b for k, m in T.items() if str((A.get(k) or {}).get("region", "")).upper() == "KALOS" for b in battles(m)]
for who, want in (("Trevor", "trevor.png"), ("Mable", "mable.png"), ("Aliana", "exdy_teamflare_aliana.png")):
    got = {b["sprite"] for b in mb if who in str(b.get("name")) and b.get("class") != "POKEMON"}
    check(got == {want}, f"the maps' own battles too: {who} ({got})")
for who, want in (("Xerosic", "sd_xerosic.png"), ("Taunie", "sd_taunie.png"), ("Corbeau", "sd_corbeau.png"), ("Celosia", "da_celosia.png"), ("Vinnie", "px_vinnie.png"), ("Philippe", "sd_philippe.png")):
    got = {b["sprite"] for b in mb if who in str(b.get("name")) and b.get("class") != "POKEMON"}
    check(got == {want}, f"Showdown's (or DeviantArt's) sprite where Everlasting X Devastating Y has none: {who} ({got})")
from src.world import frontier as _fr
# (12-01: the menu-era BATTLE_MAISON_KALOS and its four Chatelaine battles went; the walked Maison battles Nita (singles)
#  and Evelyn (doubles) through frontier.py, Dana and Morgan only talk - their sprites stay for when triples / rotations come)
cha = [_fr.BRAINS["kmaison"][1], _fr.BRAINS["kmaison2"][1]]
check(cha == ["sd_nita.png", "sd_evelyn.png"]
      and all(os.path.isfile(os.path.join("assets", "graphics", "sprites", "trainers", "sd_%s.png" % n)) for n in ("dana", "morgan")),
      f"the Chatelaines: the Maison's two brains, and Dana's and Morgan's sprites ready ({cha})")
chef = {b["sprite"] for b in mb if str(b.get("name")).startswith("Chef ")}
check(chef == {"exdy_chef.png"}, f"Lumiose's restaurant Chefs ({chef})")
mon = [b for b in mb if b.get("class") == "POKEMON"]
check(all(not b["sprite"].startswith("exdy_") for b in mon), "a Pokemon's own battle keeps its picture (no trainer)")

print("3) in a battle")
story.player_team = [mk(650)]
for who, spr in (("Viola", "viola.png"), ("Lass", "exdy_lass.png")):
    b = TrainerBattleState(g, [mk(664)], trainer_img_name=spr, trainer_class="LASS", trainer_name=who)
    g.change_state(b)
    for _ in range(30):
        g.current_state.update()
    b.show_trainer, b.trainer_slide_offset = True, 0   # (the picture as the trainer stands in, before the first throw)
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_portrait_{who.lower()}.png")
    img = g.assets.get_trainer_image(spr)
    check(img is not None and img.get_height() == int(g.assets.height * 0.6), f"{who}: the portrait loads at the battle's size")

print("3) every area trainer walks on its own Kalos sheet (hub 12-08: kanto_handoff/standin_sprites/kalos.md)")
# (the route walker draws a trainer from dungeon_sprites.json trainers_KALOS - by "name:", else by its battle sprite;
#  without one it stands as its shrunken battle portrait. Jordan 12-08: a basic class Kalos has no sheet for wears Black 2's
#  (b2_c*: the sea Swimmers, Tourist, Chef, Owner, Rich Boy, Garcon); only named people wait for their own on kalos.md.)
from src.states.overworld.dungeon import sprite_map as _spm
_own = _spm(g).get("trainers_KALOS") or {}
NO_SHEET_YET = set()   # (12-08: Frost Cavern's Hiker Alain is a Hiker - he wore Alain's portrait by his first name)
_bare, _n, _miss = [], 0, []
for _k, _a in A.items():
    if not (isinstance(_a, dict) and _a.get("region") == "KALOS"):
        continue
    for _b in battles(_a):
        _n += 1
        _sh = _own.get("name:%s" % _b.get("name")) or _own.get(_b["sprite"])
        if _sh and not os.path.isfile(char_sheet("assets", _sh)):
            _miss.append(_sh)
        if not _sh and _b["sprite"] not in NO_SHEET_YET:
            _bare.append((_k, _b.get("name"), _b["sprite"]))
check(_n > 200 and not _bare, f"Kalos: every area trainer has its Kalos walking sheet ({_n}; bare: {len(_bare)} {_bare[:5]})")
check(not _miss, f"Kalos: every walking sheet named is in assets/graphics/dungeon/characters {sorted(set(_miss))[:5]}")
_sw = [b.get("name") for a in A.values() if isinstance(a, dict) and a.get("region") == "KALOS" for b in battles(a)
       if b["sprite"].startswith("exdy_swimmer") and not str(_own.get("name:%s" % b.get("name"), "")).startswith("kx_swimmer")]
check(_sw and [_own.get(s) for s in ("exdy_swimmer_m.png", "exdy_swimmer_f.png")] == ["b2_c38.png", "b2_c39.png"],
      f"Kalos: the sea Swimmers ({len(_sw)}) swim as Black 2's Swimmers, not X's beach walker")
_ppl = [(p.get("text"), p.get("_look"), (p.get("event") or {}).get("battle") or {}) for _k, _m in T.items()
        if isinstance(A.get(_k), dict) and A[_k].get("region") == "KALOS"
        for _mm in [_m] + list((_m.get("rooms") or {}).values()) for _o in (_mm.get("people") or [])
        for p in (_o if isinstance(_o, list) else [_o]) if isinstance(p, dict) and isinstance(p.get("event"), dict)]
_ppl += [(p.get("text"), p.get("_look"), st) for _k, _m in T.items()   # (12-14 G1: Rintaro's Full Course, its Gourmets in the
         if isinstance(A.get(_k), dict) and A[_k].get("region") == "KALOS"     #  course's stages one after another)
         for _mm in [_m] + list((_m.get("rooms") or {}).values()) for _o in (_mm.get("people") or [])
         for p in (_o if isinstance(_o, list) else [_o]) if isinstance(p, dict) and isinstance(p.get("event"), dict)
         for st in ((p["event"].get("course") or {}).get("stages") or [])]
_gm = [(lk, b.get("sprite")) for tx, lk, b in _ppl if b.get("class") == "GOURMET"]
check(len(_gm) == 18 and all(lk == "sheet:b2_c44.png" and s in ("b2_gentleman.png", "b2_socialite.png") for lk, s in _gm),
      f"Le Nah's Gourmets: Black 2's Gentleman / Socialite, walking and in battle ({len(_gm)})")
_want = {"Bird Keeper": "sheet:b2_c71.png", "Driver Zach": "sheet:b2_c68.png", "Office Worker Yvon": "sheet:b2_c52.png",
         "Safety Group Rep": "sheet:b2_c52.png"}
_got = {tx: lk for tx, lk, b in _ppl if tx in _want}
check(_got == _want, f"Bird Keeper, Driver, Office Workers walk as Black 2's Pilot, Depot Agent, Clerk {_got}")
check(all(b.get("sprite") != "b2_lass.png" for tx, lk, b in _ppl), "the Rust Syndicate Grunt fights as X's Punk Guy, not Black 2's Lass")
# (12-08: Jordan's own Gemini sheets, cut to Gen 5 size by dev/builders/gemini_gen5.py - kanto_handoff/standin_sprites/kalos.md)
_g5 = {"Rust Syndicate Grunt": "g5_rust_grunt_m.png", "Waiter Rintaro": "g5_rintaro.png"}
_fig = _spm(g).get("figures") or {}
check({tx: lk for tx, lk, b in _ppl if tx in _g5} == {k: "sheet:" + v for k, v in _g5.items()}
      and all(_fig.get("LUMIOSE_CITY:" + k, {}).get("sheet") == v for k, v in _g5.items())
      and all(os.path.isfile(char_sheet("assets", v)) for v in _g5.values()),
      "the Rust Syndicate Grunt and Waiter Rintaro walk on Jordan's Gemini sheets (g5_), in the town table too")
_ha = [b for a in A.values() if isinstance(a, dict) and a.get("region") == "KALOS" for b in battles(a) if b.get("name") == "Hiker Alain"]
check(_ha and all(b["sprite"] == "exdy_hiker.png" for b in _ha) and _own.get("exdy_hiker.png") == "kx_hiker.png",
      "Frost Cavern's Hiker Alain fights and walks as a Hiker, not as Alain")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
