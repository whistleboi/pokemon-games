# Galar step 0 (12-06, the helper): the readers for Jordan's Pokemon Shield file still read it as found.
# The readers are kanto_handoff/galar_rom_tools (they import hisui_rom_tools' plafs / gfpak / pltext / plamusic):
# swfs.py (the NSP -> the RomFS, cached in its cache/romfs), swnames.py (place names), gfbmdl.py (models, UV v up),
# swcol.py (floor / wall collision), swplace.py (placement), swgrid.py (the walk grid), swcontent.py (wild tables,
# trainers, items), swmusic.py (music), swpeople.py (people's looks). Galar's batches build on these numbers, so a change
# to a reader that breaks one shows here first. It reads the file's cache only, never the game's data. Skipped (said,
# not failed) on a PC without the cache. Lean: one area (a_0101, the pilot). Glue after harness_head.py:
#   bash dev/checks/run.sh galar_tools
import sys as _sys

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_T = os.path.join(_handoff(), "galar_rom_tools")
if not os.path.isdir(os.path.join(_T, "cache", "romfs", "bin")):
    print("   (no Pokemon Shield cache on this PC: python -I swfs.py extract first - skipped)")
else:
    _sys.path.insert(0, os.path.join(_handoff(), "hisui_rom_tools"))
    _sys.path.insert(0, _T)
    import swfs as _fs, swnames as _sn, swcol as _sc, swplace as _sp, swcontent as _ct, swmusic as _sm, swpeople as _pe

    print("1) the RomFS and the place names")
    _n = sum(1 for _l in open(os.path.join(_T, "cache", "files.txt"), encoding="utf-8"))
    check(_n == 50494, f"the NSP's RomFS, with the v1.3.2 update over it, lists every file ({_n} of 50,494)")
    _z = dict((z, n) for z, n, _s in _sn.places().get("a_0101", {}).get("zones", []))
    check(_z.get("z_t0101") == "Postwick" and _z.get("z_t0201") == "Wedgehurst" and _z.get("z_r0101") == "Route 1",
          f"a_0101's zones by the game's own names ({_z.get('z_t0101')}, {_z.get('z_r0101')}, {_z.get('z_t0201')})")

    print("2) collision and placement")
    _col = _sc.area_collision("a_0101")
    _mats = {m for m, _v, _t in _col["floor"]}
    check("col_ishidatami" in _mats and "col_kawa" in _mats and len(_col["wall"]) > 0,
          f"a_0101's floor (paving, river...) and wall collision ({len(_mats)} floor materials)")
    _zs = {z["zone"]: z for z in _sp.read("a_0101")}
    _pw = _zs.get("z_t0101", {"records": {}})["records"]
    check(any(e["id"] == "z_t0101_RIVAL" for e in _pw.get("npc", [])) and _zs["z_t0101"]["bgm"] == "Play_bgm_or_fi_t01",
          "Postwick's placement: Hop stands there, its music event is Play_bgm_or_fi_t01")
    _st = sorted(e["species"] for e in _pw.get("pokemon", []) if e["species"] in (810, 813, 816))
    check(_st == [810, 813, 816], f"the three starters are placed in Postwick ({_st})")

    print("3) content, music, people")
    _c = _ct.content("a_0101", ["z_r0101", "z_r0201", "z_t0201"])
    _sym = next(iter(_c["z_r0101"]["wild_symbol"].values()), {}).get("Normal", {})
    check(_sym.get("lv") == (3, 6) and (50, 819, 0) in _sym.get("slots", []),
          f"Route 1's walking Pokemon through its spawners: Lv {_sym.get('lv')}, Skwovet 50%")
    _jake = [t for t in _c["z_r0201"]["trainers"] if t["id"] == "TRID_TANPAN_01"]
    check(_jake and _jake[0]["name"] == "Jake" and _jake[0]["team"][0]["species"] == "Skwovet" and _jake[0]["team"][0]["level"] == 6,
          "Route 2's Youngster Jake: Skwovet Lv. 6 (trainer_data + trainer_poke)")
    check(any(i["item"] == "Revive" for i in _c["z_t0201"]["hidden_items"]), "Wedgehurst's hidden Revive (item_hash_to_index)")
    _ms = [_sm.streams("Play_bgm_or_fi_%s" % k) for k in ("t01", "r01", "t02")]
    check(all(_ms) and len({m[0] for m in _ms}) == 3, f"Postwick, Route 1 and Wedgehurst each reach their own music ({[m[0] for m in _ms]})")
    _pp = _pe.people("a_0101")
    _hop = [p["look"] for p in _pp if p["id"] == "z_t0101_RIVAL"]
    check(len(_pp) >= 50 and _hop == ["tr0002_00_friend"] and all(p["look"][:2] in ("tr", "pc", "nc") for p in _pp),
          f"every pilot person's look by the game's model name ({len(_pp)}; Hop {_hop})")

print("4) Galar's own music (Shield's place music; dev/builders/galar_music.py, the region checklist 12-07)")
import json as _json
from src.core import music as _mu
MJ = _json.load(open("assets/music/galar/music.json", encoding="utf-8"))
_all = list(MJ["areas"].values()) + list(MJ["rooms"].values()) + list(MJ["kinds"].values())
check(len(MJ["areas"]) >= 30 and all(os.path.exists("assets/music/galar/%s.ogg" % t) for t in _all),
      f"every walked map has its own track, each there ({len(MJ['areas'])} maps, {len(MJ['rooms'])} rooms, {len(set(_all))} tracks)")
mm = g.music if hasattr(g, "music") and hasattr(g.music, "region_track") else _mu.MusicManager(g)
story.current_area_key = "POSTWICK"
tr = mm.region_track("town", "GALAR") or ""
check(tr.replace("\\", "/").endswith("galar/or_fi_t01.ogg"), f"Postwick plays Postwick's theme ({tr})")
check((mm.region_track("center", "GALAR") or "").endswith("or_fc_pokecen.ogg"), "a Pokemon Center plays Shield's Center theme")
check(MJ["areas"].get("POSTWICK") != MJ["areas"].get("WYNDON"), "towns differ (Postwick, Wyndon)")

print("5) No menu-era buttons doubling the walked maps (the region checklist 12-07)")
_tm = _json.load(open("assets/town_maps.json", encoding="utf-8"))
_sp = g.loader.area_data.get("STORY_PROGRESSION", {})
_left = ["%s: %s" % (a, o.get("text")) for a, v in _sp.items() if v.get("region") == "GALAR" and a in _tm
         for o in (v.get("explore_options") or []) + (v.get("route_menu") or [])
         if o.get("action") in ("BOSS", "EVENT", "NPC", "DAYCARE") and _json.dumps(o.get("text"))[1:-1] not in _json.dumps(_tm[a])
         and o.get("text") != "Follow the Jungle Call"]   # (Zarude: a mythical's boss spot, kept as Alola's)
check(not _left, f"every story button on a walked Galar map is one of its people's ({_left})")
_nur = _tm["GALAR_ROUTE_5"]["rooms"]["nursery"]["people"]
check(any(isinstance(p, dict) and p.get("action") == "DAYCARE" for p in _nur), "Route 5's Nursery: the lady inside runs it")

print("6) Trainer class portraits, 2D Gen 8 sprites (the region checklist 12-07, Jordan: dev/builders/galar_portraits.py)")
import sys as _sys
_sys.path.insert(0, "dev/builders/town_maps")
import galar_looks as _gl
_own = {"leon.png", "hop.png", "bede.png", "marnie.png", "milo.png", "nessa.png", "kabu.png", "bea_fighting_allister_ghost.png",
        "opal.png", "gordie_rock_melony_ice.png", "piers.png", "raihan.png", "mustard.png", "peony.png", "sordward.png",
        "shielbert.png", "rose.png", "oleana.png", "eternatus.png", "{rival_character}"}   # (the named cast's own pictures)
_pics = []


def _walk_pics(o):
    if isinstance(o, dict):
        if isinstance(o.get("sprite"), str) and ("team" in o or "levels" in o):
            _pics.append((o.get("name"), o["sprite"]))
        for v in o.values():
            _walk_pics(v)
    elif isinstance(o, list):
        for v in o:
            _walk_pics(v)


for a, v in _sp.items():
    if v.get("region") == "GALAR" and a in _tm:
        _walk_pics(_tm[a])
_wrong = []


def _walk_cls(o):
    if isinstance(o, dict):
        c = o.get("class")
        if c in _gl.CLASSES and isinstance(o.get("sprite"), str) and ("team" in o or "levels" in o) \
                and str(o.get("name", "")).split()[-1:] not in [[n] for n in _gl.NAMED]:
            if o["sprite"] not in {_gl.picture(x) for x in _gl.CLASSES[c]} | {_gl.picture(x) for x in _gl.CLASSES["WORKER"]}:
                _wrong.append("%s (%s)" % (o.get("name"), o["sprite"]))
        for v in o.values():
            _walk_cls(v)
    elif isinstance(o, list):
        for v in o:
            _walk_cls(v)


for a, v in _sp.items():
    if v.get("region") == "GALAR" and a in _tm:
        _walk_cls(_tm[a])
_borrowed = sorted(set(_wrong))
_missing = sorted({p[1] for p in _pics if p[1] != "{rival_character}" and not os.path.exists(os.path.join("assets", "sprites", "trainers", p[1]))})
check(len(_pics) > 150 and not _borrowed, f"every class trainer on a walked Galar map wears their class's 2D Gen 8 sprite ({len(_pics)} trainers; {_borrowed[:4]})")
check(not _missing, f"each picture is there ({_missing})")
_names = {n: s for n, s in _pics}
check(_names.get("Allister") == "sd_allister.png" and _names.get("Melony") == "sd_melony.png" and _names.get("Klara") == "sd_klara.png",
      "Allister and Melony: their own pictures, not Bea's and Gordie's; Klara hers")
_route = [(t.get("name"), t.get("class"), t.get("sprite")) for a, v in _sp.items() if v.get("region") == "GALAR" and a in _tm
          for t in v.get("trainer_pool") or []]
_rwrong = [f"{n} ({s})" for n, c, s in _route if _gl.pick(c, n, s) not in (None, s)]
check(len(_route) > 60 and not _rwrong, f"the routes' trainers too: their class's 2D sprite ({len(_route)}; {_rwrong[:4]})")
check(g.loader.area_data["STORY_PROGRESSION"]["GALAR_ROUTE_2"]["trainer_pool"][0]["sprite"] == "sd_youngster-gen8.png"
      and any(n == "Worker Yvonne" and s == "sd_workerf-gen8.png" for n, c, s in _route),
      "  Route 2's Youngster Jake and Worker Yvonne (a woman, though her old stand-in was a man)")
from src.states.overworld import dungeon as _dg
_walk = _dg.sprite_map(g).get("trainers_GALAR") or {}
_need = {s for _n, _c, s in _route + [(None, None, p[1]) for p in _pics] if s.startswith("sd_") or s.startswith("acetrainer_")}
_nowalk = sorted(s for s in _need if not os.path.exists(os.path.join("assets", "dungeon", "characters", _walk.get(s, "-"))))
check(not _nowalk, f"each trainer's walking sheet on the maps (dungeon_sprites trainers_GALAR, {len(_walk)}; none: {_nowalk})")
_looks = {}


def _walk_looks(o):
    if isinstance(o, dict):
        if isinstance(o.get("_look"), str) and o.get("text"):
            _looks.setdefault(str(o["text"]).split(":")[0], set()).add(o["_look"])
        for v in o.values():
            _walk_looks(v)
    elif isinstance(o, list):
        for v in o:
            _walk_looks(v)


for a, v in _sp.items():
    if v.get("region") == "GALAR" and a in _tm:
        _walk_looks(_tm[a])
check(_looks.get("Mustard", set()) <= {"sheet:gl_mustard.png", "sheet:gl_mustard_battle.png"} and _looks.get("Mustard")
      and _looks.get("Peony") == {"sheet:gl_peony.png"} and _looks.get("Avery") == {"sheet:gl_avery.png"},
      f"Jordan's sheets for Mustard, Peony and Avery ({_looks.get('Mustard')}, {_looks.get('Peony')}, {_looks.get('Avery')})")
_yell = _looks.get("Team Yell Grunt", set())
check(_yell and _yell <= {"sheet:gl_yell_m.png", "sheet:gl_yell_f.png"}, f"Team Yell in their own sheets ({_yell})")

print(f"\n##### {len(fails)} failures")
