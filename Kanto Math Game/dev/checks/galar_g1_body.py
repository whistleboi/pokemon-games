# Galar canon gaps, tip A (12-14, Jordan's picks - ROADMAP_GALAR "Canon gaps" G1-G3): the quick fixes (the Mine's
# Heavy-Duty Boots, Route 5's Absorb Bulb, Stow's Cracked Pot, the trial Slowpoke's +6 Speed, "Linear" the Duraludon), the
# story's missing moments (Team Yell's cheers in Eric's battles, the Motostoke send-off, Bede against Hop, Sonia at Stow, the
# Champion Cup walk-out, Route 8's Falinks troop, the unplaced battle themes) and the gifts and trades (Isaac's Rotom
# Catalog, Paula's Old Letter to Frank and the Reaper Cloth, the Applin boy, Mymo, the twig weavers' Cuff and Wreath, Hyde's
# Porygon). Lean: a fresh Shield game, no save, no battle fought out.
#   bash dev/checks/run.sh galar_g1
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import galar_story, galar_rotom
from src.pokemon import forms, items as itemlib

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
flags = story.story_flags
flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
inv = story.inventory
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def people(m):
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    return [((x, y), o) for (y, x), o in zip(ns, m["people"])]


def opts(o):
    return o if isinstance(o, list) else [o]


def where(area, room, text_or_flag):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    for (x, y), o in people(m):
        if any(isinstance(c, dict) and (c.get("text") == text_or_flag or text_or_flag in json.dumps(c)) for c in opts(o)):
            return x, y
    return None


def beside(area, room, xy):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    x, y = xy
    return next(((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] in '.",s'), None)


def visit(area, room, text, flag=None):
    xy = where(area, room, flag or text)
    if xy is None or beside(area, room, xy) is None:
        check(False, f"{text} stands in {area} {room or ''} ({xy})")
        return False
    st = town(area, beside(area, room, xy), room=room)
    ok = talk(st, text)
    settle(300)
    return ok


print("1) G1: the quick fixes")
check(where("GALAR_MINE", None, "gl_gm_boots") is not None, "the Galar Mine: Heavy-Duty Boots")
check(where("STOW_ON_SIDE", None, "gl_st_pot") == (32, 52), "Stow-on-Side: the Cracked Pot ball at (32,52)")
r5 = next(k for k in _tm if k.endswith("ROUTE_5") and "GALAR" in k)
check(_tm[r5].get("hidden", {}).get("120,27") == "ABSORB_BULB" or "ABSORB_BULB" in _tm[r5].get("hidden", {}).values(),
      f"Route 5's hidden Absorb Bulb ({r5})")
_slow = [c for k, m in _tm.items() if k.startswith("ISLE") for c in json.dumps(m).split('"boss"')[1:] if '"SPE": 6' in c[:400]]
check(len(_slow) >= 1, f"the trial Slowpoke: Speed +6 as the battle opens ({len(_slow)})")
_fro = [c for _xy, o in people(_tm["WYNDON"]) for c in opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("trade", {}).get("want") == 873]
_fro += [c for r in _tm["WYNDON"]["rooms"].values() for _xy, o in people(r) for c in opts(o)
         if isinstance(c, dict) and (c.get("event") or {}).get("trade", {}).get("want") == 873]
check(bool(_fro) and _fro[0]["event"]["trade"].get("nickname") == "Linear" and _fro[0]["event"]["trade"].get("level") == 50,
      "the Frosmoth trade: Duraludon \"Linear\", Lv 50")

print("2) G2: the story's moments")
for _who, _ in (("eric_1", 0), ("eric_2", 0), ("eric_3", 0)):
    _c = [c for r in [_tm["WYNDON"]] + list(_tm["WYNDON"]["rooms"].values()) for _xy, o in people(r) for c in opts(o)
          if isinstance(c, dict) and (c.get("event") or {}).get("cheer_battle") == "galar_wy_" + _who]
    check(len(_c) == 1 and _c[0].get("_from_event") == "galar_wy_" + _who, f"Eric's battle {_who[-1]}: Team Yell's cheer")
_said = []


class _Box:
    def reset(self, lines): _said[:] = list(lines)
    def set_visibility(self, v): pass


class _B:
    turn_count, player_hp, opponent_hp, player_pokemon, phase = 1, 10, 10, object(), "X"
    dialogue_box = _Box()
    def _turn_quiz(self): return "orig"
    def change_stages(self, mon, ch): return ["%s rose sharply!" % s for s, n in ch if n == 2]


_b = galar_story.cheer(_B(), galar_story.CHEERS["galar_wy_eric_2"])
check(_b._turn_quiz() is True and _said[0] == galar_story.CHEER_LINE and len(_said) == 3 and _b.phase == "RESOLVE_TURN",
      f"the cheer at the first turn's end: +2 Defense and Sp. Def ({_said})")
check(_b._turn_quiz() == "orig", "once only: then the battle's own turn end")
_sc = {sc.get("flag"): (k, sc) for k, m in _tm.items() for mm in [m] + list((m.get("rooms") or {}).values())
       for sc in (mm.get("scenes") or [])}
for _f, _what in (("gl_mo_sendoff", "Motostoke's send-off (Milo, Nessa, Kabu; Hop)"), ("gl_wa_bede_hop", "Bede against Hop by the Wild Area steps"),
                  ("gl_st_sonia", "Sonia at Stow-on-Side: the crash"), ("gl_wy_walkout", "the Champion Cup walk-out")):
    check(_f in _sc and len(_sc[_f][1].get("cast", [])) >= 3, f"{_what} ({_sc.get(_f, ('-',))[0]})")
r8 = next(k for k, m in _tm.items() if "mon:870" in json.dumps(m.get("people", [])))
_mv = _tm[r8].get("moves", {})
check(sum(1 for v in _mv.values() if v.get("m") == "trail") == 5 and any(v.get("m") == "wander" for v in _mv.values()),
      f"Route 8's Falinks troop: a head that wanders, five that follow ({r8})")
_mu = json.load(open("assets/audio/music/galar/music.json", encoding="utf-8"))
check(_mu.get("flags", {}).get("defeated_hop_semis") == "or_vs_vs21" and _mu["flags"].get("defeated_marnie_semis") == "or_vs_vs23"
      and _mu["flags"].get("gl_ioa_final") == "ri_vs_vs26", f"Hop's, Marnie's and Mustard's own themes ({_mu.get('flags')})")
check(_mu["legends"].get("894") == "ri_vs_vs33" and _mu["legends"].get("2029") == "ri_vs_vs34"
      and _mu["classes"].get("LairBattleState") == "ri_vs_vs36", "the Regis, the Galarian birds, the Max Lair")
import os
check(all(os.path.exists("assets/audio/music/galar/%s%s.ogg" % (t, s)) for t in ("or_vs_vs21", "or_vs_vs23", "ri_vs_vs26", "ri_vs_vs33",
                                                                              "ri_vs_vs34", "ri_vs_vs36") for s in ("", "_intro")),
      "each theme's loop and intro")

print("3) G3: gifts and trades")
flags["gl_wy_isaac"] = True
inv.pop("ROTOM_CATALOG", None)
_room = next(rn for rn, r in _tm["WYNDON"]["rooms"].items() if "gl_wy_catalog" in json.dumps(r.get("people", [])))
visit("WYNDON", _room, "League Staff Isaac", "gl_wy_catalog")
check(inv.get("ROTOM_CATALOG") == 1 and flags.get("gl_wy_catalog"), f"Isaac: the Rotom Catalog ({heard()[:70]})")
check(itemlib.info("ROTOM_CATALOG").get("world_item") == "galar_rotom", "a Bag key item: the catalog's menu")
rot = mk(479); rot.level = 30; rot.moves = ["THUNDER-SHOCK", "THUNDER-WAVE"]
story.player_team = [rot]
_l = galar_rotom.change(g, 0, "wash")
check(story._pokemon_record(story.player_team[0]).get("form") == "wash", f"Rotom into the washing machine ({_l[:2]})")
check("HYDRO-PUMP" in story.player_team[0].moves, f"Hydro Pump learned ({story.player_team[0].moves})")
_l = galar_rotom.change(g, 0, "normal")
check("HYDRO-PUMP" not in story.player_team[0].moves, f"the light bulb: back to Rotom ({_l[:1]})")

inv.pop("OLD_LETTER", None); inv.pop("CHOICE_SCARF", None); inv.pop("REAPER_CLOTH", None)
visit("HAMMERLOCKE", None, "Paula")
check(inv.get("OLD_LETTER") == 1, f"Paula: the Old Letter ({heard()[:60]})")
check(itemlib.describe("OLD_LETTER"), "the Old Letter has its words")
st = town("HAMMERLOCKE", beside("HAMMERLOCKE", None, where("HAMMERLOCKE", None, "gl_hl_reaper")))
check(not any("gl_hl_reaper" in json.dumps(c) for o in st.people.values() for c in opts(o) if isinstance(c, dict) and st._shown(c)),
      "no Reaper Cloth before the letter's delivered")
visit("BALLONLEA", "house_1", "Frank")
check(inv.get("CHOICE_SCARF") == 1 and not inv.get("OLD_LETTER") and flags.get("gl_bl_scarf"), f"Frank: the letter for a Choice Scarf ({heard()[:60]})")
st = town("HAMMERLOCKE", beside("HAMMERLOCKE", None, where("HAMMERLOCKE", None, "gl_hl_reaper")))
check(any("gl_hl_reaper" in json.dumps(c) for o in st.people.values() for c in opts(o) if isinstance(c, dict) and st._shown(c)),
      "then the Reaper Cloth where Paula stood")

inv.pop("SWEET_APPLE", None)
visit("HAMMERLOCKE", None, "Boy", "gl_hl_applin")
check(not inv.get("SWEET_APPLE") and not flags.get("gl_hl_applin"), "the Applin boy: nothing without an Applin")
app = mk(840); app.level = 20
story.player_team = [rot, app]
visit("HAMMERLOCKE", None, "Boy", "gl_hl_applin")
check(inv.get("SWEET_APPLE") == 1 and not inv.get("TART_APPLE"), f"with an Applin: Shield's Sweet Apple ({heard()[:60]})")

_ed = [c for _xy, o in people(_tm["SPIKEMUTH"]) for c in opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "gl_sp_trade"]
check(_ed and _ed[0]["event"]["trade"] == {"want": 862, "give": 122, "nickname": "Mymo", "level": 40},
      "Edmund at Spikemuth: Mr. Mime \"Mymo\" (Lv 40) for an Obstagoon")

check(itemlib.describe("GALARICA_TWIG"), "the Galarica Twig has its words")
for _area, _flag, _need, _give in (("ISLE_SEA_SOUTHEAST", "gl_ioa_cuff", 8, "GALARICA_CUFF"), ("CROWN_TUNDRA_EAST", "gl_ct_wreath", 15, "GALARICA_WREATH")):
    _c = next(c for _xy, o in people(_tm[_area]) for c in opts(o) if isinstance(c, dict) and _flag in json.dumps(c))
    _St = type("S", (), {"game": g})
    inv["GALARICA_TWIG"] = _need - 1; inv.pop(_give, None); _said = []
    galar_story.event(_St(), _c["event"], list(_c["event"]["lines"]), lambda ls: _said.extend(ls))
    check(not inv.get(_give) and inv["GALARICA_TWIG"] == _need - 1, f"{_area}: one twig short, nothing ({_said[-1:]})")
    inv["GALARICA_TWIG"] = _need + 2
    galar_story.event(_St(), _c["event"], list(_c["event"]["lines"]), lambda ls: _said.extend(ls))
    check(inv.get(_give) == 1 and inv["GALARICA_TWIG"] == 2 and flags.get(_flag), f"{_area}: {_need} twigs for the {_give} ({_said[-1:]})")
    galar_story.event(_St(), _c["event"], list(_c["event"]["lines"]), lambda ls: _said.extend(ls))
    check(inv.get(_give) == 1, "once only")
_tw = sum(1 for k, m in _tm.items() if k.startswith(("ISLE", "CROWN")) for v in (m.get("hidden") or {}).values() if v == "GALARICA_TWIG")
check(_tw >= 23, f"enough hidden twigs for both ({_tw})")

story.player_team = [rot]
visit("ISLE_OF_ARMOR", "dojo", "Hyde")
check(len(story.player_team) == 1, "Hyde: no Porygon before Mustard's final trial")
flags["gl_ioa_final"] = True
visit("ISLE_OF_ARMOR", "dojo", "Hyde", "gl_ioa_porygon")
_p = story.player_team[-1]
check(_p.id == 137 and _p.level == 25 and flags.get("gl_ioa_porygon"), f"after it: Porygon, Lv 25 ({_p.id}, {_p.level}; {heard()[:50]})")
from src.pokemon import abilities as _ab
check(_p.ability_slot == _ab.HIDDEN_SLOT and str(_ab.key_for(g, 137, _ab.HIDDEN_SLOT)).upper() == "ANALYTIC",
      f"with its Hidden Ability, Analytic ({_p.ability_slot}, {_ab.key_for(g, 137, _ab.HIDDEN_SLOT)})")

print(f"##### {len(fails)} failures")
