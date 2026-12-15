# Paldea's walked story, part 27 (12-09): D2's second half, from part 26's save. Perrin the photographer (Mossui Town) and the
# Bloodmoon Beast: her battle, the Timeless Woods' Ariados, the photos in the fog, catching Ursaluna, her Choice Scarf and
# Hisuian Growlithe. (The Glitterati's seven meetings moved to part 27b, 12-10, for time.)
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_27
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(26)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
import os
MT, KW = "MOSSUI_TOWN", "KITAKAMI_TIMELESS_WOODS"


def talk_to(area, label):
    st = town(area, open_tile(area))
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k)); settle(30)
    said.clear(); st._talk(k); settle(150)
    return k


print("94) Perrin and the Bloodmoon Beast")
from src.world import paldea_dex as _pdx   # (12-09: Perrin waits for 150 in the Kitakami Pokedex, as in Scarlet)
_kd = _pdx.kitakami_dex(story)
check(len(_kd) == len(set(_kd)) == 200, f"the Kitakami Pokedex: 200 ({len(_kd)})")
_dl = story.get_region_start("PALDEA").get("dex_list") or []
check(len(_dl) > 400 and set(_kd) <= set(_dl), f"the Paldea Pokedex: Paldea's 400, then Kitakami's own ({len(_dl)})")
if len(_pdx.registered(story, _kd)) < 150:
    talk_to(MT, "Perrin")
    check(any("150" in str(s) for s in said) and not flags.get("pd_kt_perrin"),
          f"under 150 Kitakami entries ({len(_pdx.registered(story, _kd))}), Perrin waits {said[-1:]}")
_seen = g.data.data.setdefault("seen_pokemon", [])
_seen += [p for p in _kd if p not in _seen]   # (seeing them all isn't enough: Perrin counts catches, F3 12-10)
check(not _pdx.condition(story, "kitakami:150") or len(_pdx.registered(story, _kd)) >= 150, "sightings alone don't count")
_dex = g.data.data.setdefault("pokedex", {})
for _p in _kd:
    _dex.setdefault("%d-normal" % _p, {"id": _p, "name": g.assets.pokemon_names.get(str(_p), str(_p)), "form": "normal", "shiny": False, "gmax": False})   # (the Kitakami Pokedex caught)
check(_pdx.condition(story, "kitakami:150"), "150 Kitakami catches: Perrin will talk")
check(talk_event(MT, "kitakami_perrin"), "Perrin, the photographer from Sinnoh, in Mossui")
fight([(164, 68), (470, 70)], "Perrin (Noctowl Lv 68, Leafeon Lv 70)")
check(flags.get("pd_kt_perrin"), "Perrin: meet her in the Timeless Woods")
said.clear()
st = town(KW, (425, 245)); settle(20)   # (G14 12-15: the meeting, played: Perrin and Growlithe, then Ariados out of the trees)
cur = until(BATTLES, 3000)
check(any("cutie" in str(s) for s in said), f"Perrin in the Timeless Woods, Growlithe her model {said[:2]}")
b = getattr(cur, "next_state", None) or cur
_o = (getattr(b, "opponent_team", None) or [None])[0]
check(_o is not None and int(_o.id) == 168 and int(_o.level) == 65, f"an Ariados ambush, Lv 65 ({type(b).__name__} {_o and (_o.id, _o.level)})")
win(cur); no_evolve(); settle(300)
check(flags.get("pd_kt_ariados"), "the Ariados driven off")
from src.world import paldea_photos as _pho
check(talk_to(KW, "Perrin") and flags.get("pd_kt_camp"), f"her camp: the photo survey explained {said[-1:]}")
flags[_pho.SHOTS] = [e for e in _pho.SAID][:_pho.NEED]   # (the survey itself, photo by photo: paldea_canon's G14 block)
_pho.finish(town(KW, _pho.CAMP_YOU)); settle(400)
check(flags.get("pd_kt_photos") and any("Pokemon Searcher" in str(s) for s in said), f"ten kinds photographed: one sign left, up north {said[-1:]}")
said.clear()
st = town(KW, (418, 178)); settle(30)
for _ in range(60):   # (the Beast's entrance, played to its battle)
    if flags.get("pd_kt_beast_seen") or type(g.current_state).__name__ in BATTLES + ("WildBattleState",):
        break
    settle(40)
check(any("red moon" in str(s) for s in said), f"the Bloodmoon Beast steps out of the fog {said[-2:]}")
cur = until(BATTLES + ("WildBattleState",), 900)
check(flags.get("pd_kt_beast_seen") and type(getattr(cur, "next_state", None) or cur).__name__ == "WildBattleState", f"...and straight into its battle ({type(cur).__name__})")
flags["pd_kt_beast_seen"] = True
st = town(KW, open_tile(KW)); settle(20)
k = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict)
          and ((c.get("event") or {}).get("legend") or {}).get("id") == 9001 and st._shown(c)), None)
check(k is not None, "the Bloodmoon Beast, out of the fog")
from src.states.overworld.dungeon import mon_look, follower_names
_lk = next((c.get("_look") for o in [st.people.get(k)] if o for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("legend")), "")
class _UM: pass
_um = _UM(); (_um.id, _um.form), _um.is_shiny, _um.gender = mon_look(_lk or "mon:0"), False, None
check(_lk == "mon:901:bloodmoon" and follower_names(g, _um)[0] == "901_bloodmoon"
      and os.path.isfile(os.path.join("assets", "graphics", "dungeon", "followers", "901_bloodmoon.png")), f"drawn with its Bloodmoon sheet ({_lk})")
if k is not None:
    st = town(KW, beside(st, k)); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == 9001 and int(_o.level) == 70
          and (_o.base_stats or {}).get("SPECIAL-ATTACK") == 135 and getattr(_o, "back_image", None) is not None,
          f"a wild battle with Bloodmoon Ursaluna Lv 70, its own form (9001: stats, back picture - F6) ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if _o is not None:
        _m = _o.__dict__.get("_hp_mult")
        _o.__dict__.pop("_hp_mult", None); _one = _o.get_max_hp(); _o.__dict__["_hp_mult"] = _m
        check(_m == 5 and _o.get_max_hp() == 5 * _one and b._sure_catch(), f"five times its HP ({_o.get_max_hp()} vs {_one}) and a sure catch (F6)")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)   # (beaten, not caught)
    check(flags.get("pd_kt_ursaluna") and flags.get("legend_rematch_pd_kt_ursaluna"), "beaten, not caught: it's back another day")
    _ur = lambda st: any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict)
                         and ((c.get("event") or {}).get("legend") or {}).get("id") == 9001)
    check(not _ur(town(KW, open_tile(KW))), "today the woods are quiet")
    flags["legend_rematch_pd_kt_ursaluna"] -= 1   # (the next day)
    check(_ur(town(KW, open_tile(KW))), "the next day, the Bloodmoon Beast is back")
    flags.pop("legend_rematch_pd_kt_ursaluna", None)   # (caught: the battle's catch takes its rematch away - battle.py)
check(flags.get("pd_kt_ursaluna"), "the Bloodmoon Beast caught")
_had = story.inventory.get("CHOICE_SCARF", 0)
_n58 = sum(1 for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039))
check(talk_to(MT, "Perrin") and flags.get("pd_kt_perrin_done"), f"back to Perrin {said[-2:]}")
_g = [p for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039)]
check(story.inventory.get("CHOICE_SCARF", 0) > _had and len(_g) > _n58 and int(_g[-1].id) == 2039
      and int(_g[-1].level) == 15, f"a Choice Scarf and a Hisuian Growlithe Lv 15 ({_g and (_g[-1].id, _g[-1].level)})")

gs_write_save(27)
if not GS_MAKING:   # (F6 12-12: forms a Pokemon is born with - src/pokemon/variants.py; after the save, so it isn't in it)
    print("97) born forms: by gender, by chance, by place (F6)")
    import random as _rv
    from src.pokemon.data import Pokemon as _P
    from src.pokemon import variants as _var, evolution as _evo
    def _mk(i, gd=None):
        m = _P(g.loader.fetch_specific(i), g.assets, size_mult=2.5); m.level = 30
        if gd: m.gender = gd
        return m
    _f = _var.for_new(g, _mk(916, "F")); _m = _var.for_new(g, _mk(916, "M"))
    check(_f.id == 9002 and _f.base_stats.get("HP") == 115 and _f.gender == "F" and _f.back_image is not None and _m.id == 916,
          f"a female Oinkologne is its Female form, its own stats; a male stays ({_f.id} {_f.base_stats.get('HP')}, {_m.id})")
    _e, _w = _var.for_new(g, _mk(422), "PALDEA_EAST_ONE"), _var.for_new(g, _mk(422), "PALDEA_WEST_TWO")
    check(_e.id == 9009 and _w.id == 422 and _evo.evolution_options(g, _e) and _var.EVOLVES.get(_e.id) == 9010,
          f"Shellos is the East Sea form in the east, the West Sea one elsewhere, and evolves East ({_e.id} {_w.id})")
    _t = {(_var.pick(978, rng=_rv.Random(k)) or 978) for k in range(60)}
    _d = sum(_var.pick(982, rng=_rv.Random(k)) is not None for k in range(20000))
    check(_t == {978, 9007, 9008} and 120 < _d < 280, f"Tatsugiri's three looks {sorted(_t)}; Three-Segment Dudunsparce 1 in 100 ({_d} in 20000)")
    from src.states.battle import WildBattleState as _WB
    _b = _WB(g, _mk(876, "F"), "PALDEA_EAST_ONE")
    check(_b.opponent_pokemon.id == 9003 and _b.opponent_pokemon.name == "INDEEDEE", f"met in the wild in its form ({_b.opponent_pokemon.id})")
    print(f"##### {len(fails)} failures")
