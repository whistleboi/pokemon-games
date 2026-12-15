# Alola batch 16 (alola-ahead, 12-01): the side content - Pikachu Valley, the Kantonian Gym, Mantine Surf's last courses
# and the Surf Spot, Ula'ula Beach's BP tent, Seafolk's gifts / trade / Z-Noodles / tutors, Route 15's Sandygast boy and
# Route 14's sand girl, the Battle Agency; (16b) the SM Totems' rematches, Totem Stickers, Zygarde Cells; (16c) Island
# Scan, Battle Bond Greninja.
# Screenshots: dev/checks/out/alola_b16_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b16
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.overworld import common as _cm

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _find(people, pred):
    return [c for c in _opts_of(people) if pred(c)]


def _team(battle, flag, area):
    try:
        st = _cm._start_event_battle(g, area, dict(battle), flag)
        nxt = getattr(st, "next_state", None) or st
        return [(p.id, p.level) for p in (getattr(nxt, "opponent_team", None) or [])]
    except Exception as e:
        return repr(e)


# (12-06, Checks' review: the live-scene test is one loop over every Alola place in alola_pilot section 1)


print("1) 16a: Pikachu Valley, the Kantonian Gym")
PV = _tm["PIKACHU_VALLEY"]
check(PV["exits"].get("e") == "ALOLA_ROUTE_4" and _tm["ALOLA_ROUTE_4"]["exits"].get("g") == "PIKACHU_VALLEY",
      "Pikachu Valley, in from Route 4's north edge (Ultra Moon's zone 157)")
_q = _find(PV["people"], lambda c: (c.get("event") or {}).get("quiz"))
_g = _find(PV["people"], lambda c: ((c.get("event") or {}).get("choose") or {}).get("pokemon"))
_z = _find(PV["people"], lambda c: (c.get("event") or {}).get("gift_item") == {"PIKASHUNIUM_Z": 1})
check(_q and len(_q[0]["event"]["quiz"]) == 3 and _g and _g[0]["condition"][0] == "al_pikachu_quiz" and _z,
      "the Trial Guide's Pikachu quiz, the capped Pikachu, the Pikashunium Z")
# (12-09) USUM's seven cap Pikachu: pick one from the Guide, never shiny, holding a Pretty Wing, with the Pikachu Cap;
# its own battle sprite and walking sheet; only a cap Pikachu takes the Pikashunium Z, and it never evolves
from src.states.systems.pick_list import PickListState as _PL16
from src.pokemon import zpower as _zp16, evolution as _ev16
_caps = [c["value"] for c in _g[0]["event"]["choose"]["choices"]] if _g else []
check(_caps == list(range(7045, 7052)) and all(os.path.exists(f"assets/graphics/sprites/pokemon/altform/{n}") and os.path.exists(f"assets/graphics/sprites/pokemon/altform/back/{n}")
      and os.path.exists(f"assets/graphics/dungeon/followers/{n}") for n in (g.loader.FORM_ART.get(i) for i in _caps)),
      "seven caps to pick (7045-7051), each with its battle sprites and walking sheet")
_saved16 = dict(story.story_flags)
story.story_flags["al_pikachu_quiz"] = True; story.story_flags.pop("al_pikachu_cap", None)
_n16 = len(story.player_team); _inv16 = story.inventory.get("PIKACHU_CAP", 0)
st = town("PIKACHU_VALLEY", (24, 35))
_sp16 = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict)
              and ((c.get("event") or {}).get("choose") or {}).get("pokemon") and st._shown(c)), None)   # (the quiz Guide, not the trailer one)
said.clear(); st._talk(_sp16) if _sp16 is not None else None; settle(80)
_pk = until(("PickListState",), 300)
check(isinstance(_pk, _PL16) and "CAP" in _pk.title and len(_pk.rows) == 7, f"the Guide asks which cap ({getattr(_pk, 'title', type(_pk).__name__)})")
if isinstance(_pk, _PL16):
    _pk.pick(7050); settle(80)
_mon = story.player_team[-1] if len(story.player_team) > _n16 else None
check(_mon is not None and int(_mon.id) == 7050 and str(_mon.form) == "alola_cap" and _mon.level == 21
      and _mon.held_item == "PRETTY_WING" and not getattr(_mon, "shiny", False) and story.inventory.get("PIKACHU_CAP", 0) == _inv16 + 1
      and story.story_flags.get("al_pikachu_cap"), f"an Alola Cap Pikachu, Lv. 21 with a Pretty Wing, and the Pikachu Cap "
      f"({getattr(_mon, 'id', None)}, {getattr(_mon, 'form', None)}, {getattr(_mon, 'held_item', None)})")
if _mon is not None:
    _mon.held_item = "PIKASHUNIUM_Z"
    _plain = type("P", (), {"id": 25, "form": "normal", "held_item": "PIKASHUNIUM_Z"})()
    check(_zp16.species_z(_mon, "THUNDERBOLT") and not _zp16.species_z(_plain, "THUNDERBOLT") and not _ev16.evolution_options(g, _mon),
          "the Pikashunium Z works for the cap Pikachu only; a cap Pikachu doesn't evolve")
    story.player_team.remove(_mon)
story.inventory["PIKACHU_CAP"] = _inv16
story.story_flags.clear(); story.story_flags.update(_saved16)
KG = _tm["MALIE_CITY"]["rooms"].get("kantonian_gym") or {}
check("kantonian_gym" in _tm["MALIE_CITY"]["inside"].values(), "Malie City's door 306: the Kantonian Gym")
_kg = {(c["event"]["flag"]): c["event"]["battle"] for c in _opts_of(KG.get("people") or []) if (c.get("event") or {}).get("battle")}
check(len(_kg) == 12, f"four Gym Trainers, the Leader, Ryuki - and their rematch teams after the title ({len(_kg)})")
t = _team(_kg.get("al_kg_leader", {}), "al_kg_leader", "MALIE_CITY")
check(t == [(67, 29)], f"the Leader: Machoke Lv. 29 ({t})")
t = _team(_kg.get("al_ryuki2", {}), "al_ryuki2", "MALIE_CITY")
check(isinstance(t, list) and [x[0] for x in t] == [445, 780, 776, 149, 784] and t[0][1] == 58, f"Ryuki after the title ({t})")

print("2) 16a: Mantine Surf, Ula'ula Beach, Seafolk, Routes 14 / 15, the Battle Agency")
_ms = []
for k, m in _tm.items():
    for r in [m] + list((m.get("rooms") or {}).values()):
        for c in _opts_of(r.get("people") or []):
            ev = c.get("event") if isinstance(c.get("event"), dict) else {}
            if ev.get("minigame") == "mantine_surf":
                _ms.append((k, ev["course"], ev["travel"]))
check({(c, t) for _k, c, t in _ms} >= {(3, "PONI_WILDS"), (4, "BIG_WAVE_BEACH")}, f"all four courses ({sorted(_ms)})")
_ss = _find(_tm["ULAULA_BEACH"]["people"], lambda c: (c.get("event") or {}).get("flag") == "al_surf_comet")
story.story_flags["mantine_surf_best_2"] = 3200
check(_ss and story.special_condition("world:alola_side:surf_top"), "the Surf Spot's Comet Shard for 3,000 points")
_bt = _find(_tm["ULAULA_BEACH"]["people"], lambda c: ((c.get("event") or {}).get("tutor") or {}).get("bp"))
check(len(_bt) == 1, "Ula'ula Beach's BP tent")
SV = _tm["SEAFOLK_VILLAGE"]
_sv = [c for r in [SV] + list(SV["rooms"].values()) for c in _opts_of(r.get("people") or [])]
check(any((c.get("event") or {}).get("gift_pokemon") == 142 for c in _sv) and any((c.get("event") or {}).get("trade") for c in _sv)
      and any((c.get("event") or {}).get("pay") == 500 for c in _sv)
      and sum(1 for c in _sv if (c.get("event") or {}).get("tutor")) >= 2,
      "Seafolk: Aerodactyl, the Shellos trade, the Z-Noodles (Heart Scale), the Draco Meteor / Dragon Ascent tutors")
_sb = _find(_tm["ALOLA_ROUTE_15"]["people"], lambda c: (c.get("event") or {}).get("flag") == "al_r15_sandygast")
_sg = _find(_tm["ALOLA_ROUTE_14"]["people"], lambda c: (c.get("event") or {}).get("flag") == "al_r14_sand")
check(_sb and "not:world:alola_story:version_sun" in _sb[0]["condition"] and _sg, "Route 15's Sandygast boy (Moon side), Route 14's sand girl")
_ag = _find(_tm["FESTIVAL_PLAZA"]["people"], lambda c: (c.get("event") or {}).get("agency"))   # (12-14, Tip G2: moved to
check(_ag and not _find(_tm["ROYAL_AVENUE"]["people"], lambda c: c.get("facility") == "agency"),   #  Festival Plaza - alola_g11)
      "the Battle Agency: at Festival Plaza's castle gate, no longer Royal Avenue's counter")

print("3) 16b: the SM Totems' rematches, Totem Stickers, Zygarde Cells")
_parts = [(k, None, m) for k, m in _tm.items()] + [(k, r, v) for k, m in _tm.items() for r, v in (m.get("rooms") or {}).items()]
_tot = {(k, r) for k, r, m in _parts for c in _opts_of(m.get("people") or [])
        if str(((c.get("event") or {}) if isinstance(c.get("event"), dict) else {}).get("flag", "")).startswith("al_smt_")
        and ((c.get("event") or {}).get("battle") or {}).get("totem")}
check(len({k for k, r in _tot}) == 7, f"Sun and Moon's seven Totems, each in its den after the title ({sorted(_tot)})")
_hid = [v for k, r, m in _parts for v in (m.get("hidden") or {}).values()]
check(_hid.count("TOTEM_STICKER") >= 90, f"Totem Stickers where Ultra Moon puts them ({_hid.count('TOTEM_STICKER')} of its 98)")
check(_hid.count("ZYGARDE_CELL") == 0 and _hid.count("ZYGARDE_CORE") == 0,   # (12-02, Jordan: Ultra Sun / Ultra Moon only)
      f"no Zygarde Cells or Cores on the maps, as in Ultra Sun / Ultra Moon ({_hid.count('ZYGARDE_CELL')} + {_hid.count('ZYGARDE_CORE')})")
_so = [c for c in _opts_of(_tm["HEAHEA_BEACH"]["people"]) if c.get("text") == "Samson Oak" and c.get("event")]
check(len(_so) >= 10 and any("al_samson100" in str(c["condition"]) for c in _so) and len([c for c in _opts_of(_tm["HEAHEA_BEACH"]["people"]) if c.get("text") == "Samson Oak" and not (c.get("event", {}).get("gift_pokemon") or c.get("event", {}).get("totem_gift"))]) == 1, f"Samson Oak's Totem-sized Pokemon ({len(_so)})")
story.inventory["TOTEM_STICKER"] = 40
check(story.special_condition("world:alola_side:stickers_40") and not story.special_condition("world:alola_side:stickers_50"),
      "the sticker count: 40, not yet 50")
_ab = _tm["ALOLA_ROUTE_16"]["rooms"]["aether_base"]
_dx = [c for c in _opts_of(_ab["people"]) if (c.get("event") or {}).get("flag") == "al_dexio_cube"]
_sn = [c for c in _opts_of(_ab["people"]) if (c.get("event") or {}).get("flag") in ("al_sina_cube", "al_cube50", "al_cube100")]
check(_dx and _dx[0]["condition"][0] == "RESOLUTION_CAVE_boss_defeated" and 6001 in _dx[0]["event"]["battle"]["team"] and len(_sn) == 3,
      "the Aether Base: Dexio (Ultra Moon 623, after Zygarde's caught), Sina's Cube, Zygarde for 50 and 100 Cells")

print("4) 16c: Island Scan, Battle Bond Greninja")
_sc = [k for k, m in _tm.items() for r, v in (m.get("rooms") or {}).items() if r == "center"
       for c in _opts_of(v.get("people") or []) if (c.get("event") or {}).get("world") == "alola_scan"]
check(len(_sc) >= 12, f"a scanner in every Alola Center ({len(_sc)})")
from src.world import alola_scan as _as, alola_scan_data as _asd, beast_hunt as _bh
import datetime as _dt
_d = _dt.date(2026, 12, 3)   # (a Thursday)
_e = _as.today_entry("AKALA", _d)
check(_e is not None and _e[1] == 3 and _e[2] in _tm, f"Akala's Thursday: {_e}")
story.current_area_key = "HEAHEA_CITY"
story.story_flags.pop("al_scan_date", None)
_shown = []
from types import SimpleNamespace as _NS
_as.event(_NS(game=g), {"world": "alola_scan"}, [], lambda ls: _shown.extend(ls))
_v = story.story_flags.get(_as.FLAG)
check(isinstance(_v, dict) and _as.ISLAND_OF.get(_v["area"]) == "AKALA" and _as.waiting(story), f"a scan: today's Akala Pokemon, for an hour ({_shown})")
_shown.clear()
_as.event(_NS(game=g), {"world": "alola_scan"}, [], lambda ls: _shown.extend(ls))
check(any("tomorrow" in l for l in _shown), "once a day")
_p = _bh.roll(g, _v["area"])
check(_p is not None and _p.id == _v["id"] and _as.FLAG not in story.story_flags, f"it waits in {_v['area']}: met once ({getattr(_p, 'id', None)})")
_hc = _opts_of(_tm["HAUOLI_CITY"]["people"])
_gt = [c for c in _hc if (c.get("event") or {}).get("flag") == "al_gren_calm"]
_gg = [c for c in _hc if (c.get("event") or {}).get("flag") == "al_gren_done"]
check(_gt and _gt[0]["event"]["battle"].get("totem") and _gg and _gg[0]["event"]["gift_ability"] == "BATTLEBOND",
      "Hau'oli's traveller: calm his Totem-sized Greninja, and it's yours - with Battle Bond")


print("16d) Battle Bond: Greninja becomes Ash-Greninja for the rest of a battle (12-12)")


def _fold_battle_bond():
    import random
    from src.pokemon import abilities as ablib, forms, items as itemlib, moves as movelib
    from src.pokemon.data import Pokemon
    from src.world import story_events
    team0, pc0 = list(story.player_team), list(story.pc_pokemon)

    def gren(slot=ablib.SPECIAL_SLOT, shiny=False, foe=19):
        b = battle("HAUOLI_CITY", 658, foe)
        p = Pokemon(g.loader.fetch_specific(658, is_shiny=shiny), g.assets, size_mult=2.5)
        p.level, p.ability_slot = 50, slot
        p.is_shiny = shiny
        p.current_hp = p.get_max_hp()
        story.player_team[:] = [p]
        b.player_pokemon = p
        b.player_hp = b.player_max_hp = p.get_max_hp()
        b.opponent_hp = b.opp_max_hp = b.opponent_pokemon.get_max_hp()
        return b, p

    def hit(b, p, name="TACKLE", ko=True):
        b.opponent_hp = 1 if ko else 9999
        b.opp_max_hp = 9999
        for _ in range(20):   # (a miss: again)
            dmg, lines, _c = b._use_move(p, b.opponent_pokemon, name, "GRENINJA", "FOE", b.opp_max_hp, b.opponent_hp)
            if dmg:
                break
        return lines

    def pix(s):
        return pygame.image.tobytes(s, "RGBA")

    story.player_team[:] = []
    story_events.gift_pokemon(g, 658, level=36, ability="BATTLEBOND")
    p = story.player_team[-1]
    check(ablib.ability(g, p) == "BATTLEBOND" and p.ability_slot == ablib.SPECIAL_SLOT,
          f"the traveller's Greninja really has Battle Bond ({ablib.ability(g, p)})")
    check(all(ablib.key_for(g, 658, s) != "BATTLEBOND" for s in (0, 1, 2)), "a caught or hatched one never does")
    check(not itemlib.use_ability_item(g, p, "ABILITY_PATCH")[0] and ablib.ability(g, p) == "BATTLEBOND", "an Ability Patch leaves the bond alone")

    looks = {}
    for shiny in (False, True):
        word = "shiny" if shiny else "normal"
        b, p = gren(shiny=shiny)
        before = (p.display_name, p.form, list(p.types), dict(p.base_stats), pix(p.image), pix(p.back_image), p.get_max_hp())
        hit(b, p, ko=False)
        check(p.form == "normal", f"{word}: no knock-out, no change")
        lines = hit(b, p)
        check(p.form == "ash" and p.display_name == "ASH-GRENINJA" and any("became Ash-Greninja" in l for l in lines), f"{word}: a knock-out, and it's Ash-Greninja ({lines[-2:]})")
        check((p.base_stats["ATTACK"], p.base_stats["SPECIAL-ATTACK"], p.base_stats["SPEED"]) == (145, 153, 132) and p.get_max_hp() == before[6]
              and ablib.ability(g, p) == "BATTLEBOND", f"{word}: its stats, the same HP, still Battle Bond")
        looks[shiny] = (pix(p.image), pix(p.back_image))
        check(looks[shiny][0] != before[4] and looks[shiny][1] != before[5], f"{word}: its own pictures, front and back")
        again = hit(b, p)
        check(p.form == "ash" and not any("bond with its Trainer" in l for l in again), f"{word}: another knock-out changes nothing more")
        b.player_won = True
        b.exit_battle()
        check((p.display_name, p.form, list(p.types), dict(p.base_stats), pix(p.image), pix(p.back_image), p.get_max_hp()) == before
              and not forms.is_changed(p) and ablib.ability(g, p) == "BATTLEBOND", f"{word}: the battle ends, and it's Greninja again")
    check(looks[False] != looks[True], "the shiny one has its own colours")

    for slot, who in ((0, "Torrent"), (ablib.HIDDEN_SLOT, "Protean")):
        b, p = gren(slot)
        hit(b, p)
        check(p.form == "normal" and not forms.is_changed(p), f"a Greninja with {who} never changes")
    b, p = gren()
    b.vol(p)["ability"] = "NONE"
    hit(b, p)
    check(p.form == "normal", "nor with its Ability suppressed (Gastro Acid)")

    b, p = gren()
    d0 = b.mv_prepare(p, b.opponent_pokemon, "WATER-SHURIKEN", movelib.info(g, "WATER-SHURIKEN"))
    hit(b, p)
    d = b.mv_prepare(p, b.opponent_pokemon, "WATER-SHURIKEN", movelib.info(g, "WATER-SHURIKEN"))
    p.held_item = "LOADED_DICE"
    check((d0["power"], d0["min_hits"], d0["max_hits"]) == (15, 2, 5) and d["power"] == 20
          and {b.held_hit_count(p, d, b._hit_count(d)) for _ in range(30)} == {3}, "Water Shuriken: power 20, always three hits as Ash-Greninja")
    p.held_item = None
    check(not b.player_form_option(), "no Mega Evolution once it's Ash-Greninja")
    forms.revert_form(p)

    b, p = gren()
    old_back = pix(p.back_image)
    b.opponent_hp, b.chosen_move = 1, "SWIFT"   # (never misses)
    b.catch_offer_ready = lambda: False
    b.player_attack()
    held = p.form == "ash" and p.display_name == "GRENINJA" and pix(p.back_image) == old_back
    for _ in range(600):
        if not getattr(b, "_move_seq", None):
            break
        b.update()
    check(held and p.display_name == "ASH-GRENINJA" and pix(p.back_image) != old_back and b.action_menu.pokemon_name == "ASH-GRENINJA",
          "on screen it changes once its attack has landed, not before")
    forms.revert_form(p)

    # the foe's too
    b, p = gren()
    foe = Pokemon(g.loader.fetch_specific(658), g.assets, size_mult=2.5)
    foe.level, foe.ability_slot = 50, ablib.SPECIAL_SLOT
    b.opponent_pokemon = foe
    b.opponent_hp = b.opp_max_hp = foe.current_hp = foe.get_max_hp()
    for _ in range(20):
        if b._use_move(foe, p, "TACKLE", "FOE", "GRENINJA", b.player_max_hp, 1)[0]:
            break
    check(foe.form == "ash", "a foe's Battle Bond works the same way")

    # a Greninja given before 12-12
    from src.world import alola_side
    old = Pokemon(g.loader.fetch_specific(658), g.assets); old.ability_slot = 0
    story.player_team[:] = [old]
    shown = []
    st = type("_S", (), {})(); st.game = g
    alola_side.event(st, {"bond": {"flag": "al_gren_bond"}}, [], shown.extend)
    check(ablib.ability(g, old) == "BATTLEBOND" and story.story_flags.pop("al_gren_bond", None), "an older save: the traveller wakes its Battle Bond")
    story.player_team[:], story.pc_pokemon[:] = team0, pc0


_fold_battle_bond()



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_a6_zygarde():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    from src.world import alola_side

    class _S:
        pass

    st = _S(); st.game = g
    said = []
    show = lambda ls: said.append(list(ls))   # noqa: E731
    print("A6) Zygarde as Ultra Sun / Ultra Moon have it")
    _abr = T["ALOLA_ROUTE_16"]["rooms"]["aether_base"]
    check(any((o.get("event") or {}).get("zygarde_split") for o in opts(_abr)), "the Aether Base's Reassembly Unit")
    from src.pokemon.data import Pokemon
    _team0 = list(story.player_team)
    _cells0 = story.inventory.get("ZYGARDE_CELL", 0)
    story.player_team[:] = [_team0[0], Pokemon(g.loader.fetch_specific(6001), g.assets)] if _team0 else [Pokemon(g.loader.fetch_specific(25), g.assets), Pokemon(g.loader.fetch_specific(6001), g.assets)]
    alola_side.event(st, {"zygarde_split": True}, [], show)
    check(story.inventory.get("ZYGARDE_CELL", 0) == _cells0 + 10 and len(story.player_team) == 1, "a 10% Zygarde splits into 10 Cells")
    story.player_team[:] = _team0
    story.inventory["ZYGARDE_CELL"] = _cells0


_fold_a6_zygarde()

print(f"\n##### {len(fails)} failures")
