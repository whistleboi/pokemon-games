# Hoenn G9 (12-14): Omega Ruby / Alpha Sapphire's Contest Spectaculars (src/world/spectacular.py, src/states/spectacular.py;
# move data kanto_handoff/hoenn_rom_tools/h_g9_contest_moves.py).
#   cat dev/checks/harness_head.py dev/checks/hoenn_contest_body.py > dev/checks/out/check_hoenn_contest.py
import os
import random as _r
from src.world import spectacular as sp

fails = 0
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
SHOTS = os.environ.get("CONTEST_SHOTS")


def check(c, m):
    global fails
    if not c:
        fails += 1
    print(("   ok  " if c else "   FAIL ") + m)


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


def E(name, intro, moves, **kw):
    return sp.Entry(name, name.upper(), intro, moves, **kw)


print("a) ORAS's move data and the wheel")
D = sp.data()
check(len(D["moves"]) == 621 and len(D["effects"]) == 36, f"every ORAS move (621) and its effect (36 kinds) ({len(D['moves'])}, {len(D['effects'])})")
check(sp.move_info("OUTRAGE") == ("COOL", "EASILY_STARTLED_AFTER", 6, 0) and sp.move_info("ICE-BEAM")[1:] == ("STARTLE_PREV_BADLY", 1, 4),
      f"each its own condition, hearts and effect (Outrage {sp.move_info('OUTRAGE')}, Ice Beam {sp.move_info('ICE-BEAM')})")
check(sp.combo("AGILITY", "ELECTRO-BALL") and sp.combo("THUNDER-WAVE", "HEX") and not sp.combo("TACKLE", "GROWL"),
      f"ORAS's combinations ({len(D['combos'])} leads)")
check([sp.relation(c, "COOL") for c in sp.CONDITIONS] == [1, 0, -1, -1, 0], "Cool: Beautiful and Tough beside it, Cute and Clever across")

print("b) the Introduction Round")
cond = {"COOL": 100, "BEAUTY": 40, "TOUGH": 60, "CUTE": 200, "SMART": 200}
check(sp.intro_points(cond, "COOL") == 150 and sp.intro_points(cond, "COOL", "COOL") == 170 and sp.intro_points(cond, "COOL", "CUTE") == 150,
      "the contest's condition + half of each beside it; +20 for its own Scarf only (ORAS)")
check(sp.intro_hearts(171, "SUPER") == 5 and sp.intro_hearts(10, "NORMAL") == 0 and sp.intro_hearts(700, "MASTER") == 8,
      "its hearts from the rank's table (Super 171 points: 5)")

print("c) the Talent Round")
a, b = E("a", 90, ["THUNDERBOLT"]), E("b", 50, ["GROWL"])
t = sp.Talent("COOL", [a, b], _r.Random(1))
t.play_turn({a: ("THUNDERBOLT", True), b: ("GROWL", True)})
check(a.turn_gain == 4 and t.excite == 0, f"turn 1, best intro first; a Cool move +1 excitement, a Cute one across -1 ({a.turn_gain}, excite {t.excite})")
t.play_turn({a: ("THUNDERBOLT", True), b: ("GROWL", True)})
check(a.turn_gain == 3, f"the same move twice: -1 heart and no excitement (ORAS) ({a.turn_gain})")
x = E("x", 90, ["SPARK", "THUNDERBOLT"])
t = sp.Talent("COOL", [x], _r.Random(1))
for i in range(5):
    t.play_turn({x: (["SPARK", "THUNDERBOLT"][i % 2], True)})
check(t.excite == 0 and x.hearts == 4 * 5 + sp.TALENT, f"five Cool appeals fill the meter: a Spectacular Talent, +5, meter back to 0 ({x.hearts})")
m = E("m", 90, ["SPARK", "THUNDERBOLT"], mega=True)
t = sp.Talent("COOL", [m], _r.Random(1))
for i in range(5):
    t.play_turn({m: (["SPARK", "THUNDERBOLT"][i % 2], True)})
check(m.hearts == 4 * 5 + sp.TALENT_MEGA and m.mega_done and any("Mega Evolved" in s for s in t.log),
      f"holding its Mega Stone: it Mega Evolves, +8 ({m.hearts})")
c = E("c", 90, ["AGILITY", "ELECTRO-BALL"])
t = sp.Talent("CUTE", [c], _r.Random(1))
t.play_turn({c: ("AGILITY", True)})
t.play_turn({c: ("ELECTRO-BALL", True)})
check(c.turn_gain == sp.move_info("ELECTRO-BALL")[2] + 2 + sp.COMBO_BONUS and any("combination" in s for s in t.log),
      f"Agility then Electro Ball: a combination, +3 (and +2 for going first, which also excites a Cute crowd) ({c.turn_gain}; {t.log[-2:]})")
p, q = E("p", 90, ["TACKLE"]), E("q", 50, ["ICE-BEAM"])
t = sp.Talent("TOUGH", [p, q], _r.Random(1))
t.play_turn({p: ("TACKLE", True), q: ("ICE-BEAM", True)})
check(p.turn_gain == 4 - 4, f"Ice Beam badly startles the one before it (-4) ({p.turn_gain})")
p, q = E("p", 90, ["PROTECT"]), E("q", 50, ["ICE-BEAM"])
t = sp.Talent("BEAUTY", [p, q], _r.Random(1))
t.play_turn({p: ("PROTECT", True), q: ("ICE-BEAM", True)})
check(p.turn_gain == 2 and any("kept its cool" in s for s in t.log), f"Protect: not startled once that turn ({p.turn_gain})")
d = E("d", 90, ["DRAGON-DANCE", "TACKLE"])
t = sp.Talent("TOUGH", [d], _r.Random(1))
t.play_turn({d: ("DRAGON-DANCE", True)})
t.play_turn({d: ("TACKLE", True)})
check(d.stars == 1 and d.turn_gain == 4 + 1, f"Dragon Dance pumps it up: +1 on every move after (Tackle {d.turn_gain})")
f, s_ = E("f", 10, ["QUICK-ATTACK"]), E("s", 90, ["TACKLE"])
t = sp.Talent("COOL", [f, s_], _r.Random(1))
t.play_turn({f: ("QUICK-ATTACK", True), s_: ("TACKLE", True)})
check(t.order[0] is f, f"Quick Attack: first next turn ({[e.name for e in t.order]})")
w = E("w", 90, ["THUNDERBOLT"])
t = sp.Talent("COOL", [w], _r.Random(1))
t.play_turn({w: ("THUNDERBOLT", False)})
check(w.hearts == 0 and t.excite == 0, "a wrong answer: a nervous flop, no hearts, no excitement")
check(sp.totals([E("u", 100, []), E("v", 50, [])])[0][1] == 100, "results: Introduction points + 20 a Talent heart")

print("d) a whole Normal Rank contest in a Hoenn hall")
from src.states.contest import ContestHallState as _CH
from src.states.spectacular import SpectacularState as _SS
story.current_area_key = "VERDANTURF_TOWN"
hall = _CH(g, g.current_state)
mon = mk(25)
story.player_team = [mon]
mon.moves = ["THUNDERBOLT", "SPARK", "QUICK-ATTACK", "AGILITY"]
st = _SS(g, hall, mon, "COOL", "NORMAL")
st._start_move_anim = lambda *a, **k: False
g.change_state(st)
seen, guard, drawn = [], 0, set()
while g.current_state is st and guard < 400:
    guard += 1
    st.update()
    if st.phase not in drawn:
        drawn.add(st.phase)
        st.draw()
    if st.phase == "CHOOSE" and not st.dialogue_box.visible:
        if st.turn == 3:
            shot("contest_talent")
        st.choose_move(st.turn % len(st.moves))
        seen.append("MATH")
        st.on_answer(st.options.index(st.answer))
    else:
        cb = st.dialogue_box.callback
        st.dialogue_box.callback = None
        if cb is None:
            break
        cb()
me = next(e for e in st.entries.values() if e.is_player)
check(hall.region == "HOENN" and st.talent.turn == 5 and seen.count("MATH") == 5 and me.hearts > 0,
      f"five Talent turns, each a move and a sum ({st.talent.turn} turns, {me.hearts} hearts, phases {sorted(drawn)})")
check(set(m for m, _ in st.moves) == {"THUNDERBOLT", "SPARK", "QUICK-ATTACK", "AGILITY"}, "it appeals with the moves it knows")
check(all(len(e.moves) >= 1 and all(m in D["moves"] for m in e.moves) for e in st.entries.values() if not e.is_player),
      "the rivals' moves are ORAS moves from their own learnsets")

check(isinstance(story.story_flags.get(sp.FANS_FLAG), dict) and story.story_flags[sp.FANS_FLAG].get("area") == "VERDANTURF_TOWN"
      and story.story_flags[sp.FANS_FLAG].get("n") == sp.FANS["NORMAL"], f"...and afterwards its fans wait in that town's lobby ({story.story_flags.get(sp.FANS_FLAG)})")

print("e) the four walkable Contest Halls (ORAS: Slateport, Verdanturf, Fallarbor, Lilycove)")
import json as _json
from src.states.overworld import CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS
g.dungeon_routes = True
g.walk_towns = True
said = []
exec(open("dev/checks/events_lib.py", encoding="utf-8").read())
MAPS = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
for _k in ("SLATEPORT_CITY", "VERDANTURF_TOWN", "FALLARBOR_TOWN", "LILYCOVE_CITY"):
    _l = MAPS[_k]["rooms"].get("contest_lobby") or {}
    _n = sum(r.count("N") for r in _l.get("art", []))
    check(_l and _n == len(_l["people"]) and any(isinstance(q, dict) and q.get("text") == "Fans" for q in _l["people"])
          and (_k == "LILYCOVE_CITY" or "door:contest" in _l["people"]),
          f"{_k}: a walkable Contest Hall lobby, Emerald's own (13_4): its reception, visitors and fans' spot ({_n} spots)")
    if _k != "LILYCOVE_CITY":
        _tp = MAPS[_k]["rooms"]["tent"]["people"]
        check(any(isinstance(q, dict) and (q.get("event") or {}).get("lobby") == "contest_lobby" for q in _tp) and "door:contest" not in _tp,
              f"{_k}: the Tent's counter leads into the Contest Hall")
story.story_flags.pop(sp.FANS_FLAG, None)
story.player_team = [mon]
t = town("SLATEPORT_CITY", "HOENN_ROUTE_109", "tent")
w = meet(t, "Contest Hall guide")
check(g.current_state is t and t.room == "contest_lobby" and w and "right through here" in w[0],
      f"Slateport: the Tent's Contest Hall guide takes you into the Contest Hall ({t.room}, {w and w[:1]})")
_ppl = t._people()
check(not any(o.get("text") == "Fans" for o in _ppl.values()), "...no fans before a contest")
_rec = _ppl.get((15, 2)) or {}
check("contest" in str(_rec).lower(), f"...the reception at the desk is the town's Contest Hall ({str(_rec)[:80]})")
frames(2)
shot("contest_lobby_slateport")
sp.after_contest(story, "SLATEPORT_CITY", "HYPER")
t._go("contest_lobby", ""); frames(2)
check(any(o.get("text") == "Fans" for o in t._people().values()), "...after a Hyper Rank contest the fans are by the door")
frames(2)
shot("contest_lobby_fans")
_before = sum(story.inventory.values())
w = meet(t, "Fans")
_got = sum(story.inventory.values()) - _before
check(_got == sp.FANS["HYPER"] and w and "7 fans" in w[0], f"...7 fans, each with a gift from ORAS's Hyper Rank list ({_got}; {w and w[:2]})")
check(not sp.condition(story, "fans"), "...and then they go home")
from src.world import berries as _be
_known = set()
for _v in list(vars(__import__("src.pokemon.items", fromlist=["x"])).values()) + list(vars(_be).values()):
    if isinstance(_v, dict):
        _known |= {k for k in _v if isinstance(k, str)}
_miss = [k for k in sum(sp.FAN_GIFTS.values(), []) + sp.ANY_RANK_GIFTS if k not in _known]
check(not _miss, f"every fan gift is an item the game knows ({_miss})")
_bad = []
for _r in sp.RANKS:
    _h = _CH(g, g.current_state)
    _st = _SS(g, _h, mon, "COOL", _r)
    _bad += [c.pokemon.id for c in _st.contestants if not c.is_player and __import__("src.pokemon.balance", fromlist=["x"]).is_legendary(c.pokemon.id)]
check(not _bad, f"no legendary Pokemon enters a contest (Rayquaza's catch rate is 45) ({_bad})")


print("f) the stars: Lisia, Chaz, Wallace (ORAS)")
import random as _rand
class _Zero(_rand.Random):
    def random(self):
        return 0.0
check(sp.stars_for(story, "COOL", "NORMAL", _Zero()) == [], "nobody special in Normal Rank")
check([x[0] for x in sp.stars_for(story, "COOL", "SUPER", _Zero())] == ["Chaz"], "Chaz and Macherie may enter Super Rank and up")
for _c in sp.CONDITIONS:
    story.story_flags[f"contest_won_{_c}_MASTER"] = True
story.story_flags["hall_of_fame_records"] = [{"region": "HOENN"}]
_st3 = sp.stars_for(story, "BEAUTY", "MASTER", _Zero())
check([x[0] for x in _st3] == ["Lisia", "Wallace", "Chaz"] and _st3[0][5] == ["DAZZLING-GLEAM", "DRACO-METEOR", "ROUND", "MIST"]
      and _st3[1][5] == ["AQUA-RING", "AQUA-TAIL", "BLIZZARD", "ROUND"] and _st3[2][5][1] == "RETURN",
      f"Master Rank Beauty after all five Master wins and the Hall of Fame: Lisia, Wallace and Chaz, with the games' moves ({[x[:3] for x in _st3]})")
check([x[0] for x in sp.stars_for(story, "TOUGH", "MASTER", _Zero())] == ["Lisia", "Chaz"], "Wallace only enters Beauty")
_old = sp.STAR_CHANCE
sp.STAR_CHANCE = 1.0
_h = _CH(g, g.current_state)
_s = _SS(g, _h, mon, "BEAUTY", "MASTER")
sp.STAR_CHANCE = _old
_by = {c.name: e for c, e in _s.entries.items()}
check({"Lisia", "Wallace", "Chaz"} <= set(_by) and _by["Lisia"].mon == "ALI" and _by["Lisia"].mega and not _by["Wallace"].mega
      and _by["Chaz"].mon == "MACHERIE" and _by["Lisia"].moves == sp.LISIA_ALI["BEAUTY"],
      f"...on stage: Ali holds his Altarianite and Mega Evolves at a Spectacular Talent; Macherie, Milotic ({ {k: (e.mon, e.mega) for k, e in _by.items()} })")
for _k in [k for k in story.story_flags if k.startswith("lisia_")]:
    story.story_flags.pop(_k)
_l1 = sp.lisia_lines(story, "NORMAL", True, False)
_l2 = sp.lisia_lines(story, "NORMAL", True, False)
_l3 = sp.lisia_lines(story, "MASTER", True, True)
check(_l1 and not _l2 and any("All five Master" in x for x in _l3) and any("You beat Ali" in x for x in _l3),
      f"Lisia talks after your first win at each rank, all five Master Ranks, and beating her ({len(_l1)}, {len(_l2)}, {len(_l3)})")

print("g) Cosplay Pikachu (ORAS)")
from src.pokemon import evolution as _evo
story.story_flags.pop(sp.COSPLAY_GOT, None)
story.story_flags.pop(sp.ENTERED, None)
story.player_team = [mk(25)]
t = town("LILYCOVE_CITY", "HOENN_ROUTE_121", "contest_lobby")
check(not any(o.get("text") in ("Pikachu lover", "Costume Breeder") for o in t._people().values()), "...nobody before your first contest")
story.story_flags[sp.ENTERED] = True
t._go("contest_lobby", ""); frames(2)
w = meet(t, "Pikachu lover")
_p = story.player_team[-1]
check(sp.is_cosplay(_p) and _p.form in ("rock_star", "pop_star") and _p.level == 20 and not _p.is_shiny and _p.gender == "F"
      and _p.moves[:3] == ["QUICK-ATTACK", "ELECTRO-BALL", "THUNDER-WAVE"] and min(_p.condition.get(c, 0) for c in sp.CONDITIONS) >= sp.COSPLAY_CONDITION,
      f"after your first contest a Pikachu lover gives you Cosplay Pikachu: Lv 20, female, never Shiny, conditions raised ({_p.form}, {_p.level}, {_p.moves}, {w and w[-1:]})")
check(_evo.evolution_options(g, _p) == [], "...it never evolves")
t._go("contest_lobby", ""); frames(2)
check(any(o.get("text") == "Costume Breeder" for o in t._people().values()), "...and then the Breeder who changes costumes stands there")
frames(2)
shot("contest_cosplay_breeder")
said.clear()
sp.event(t, {"costume": "libre"}, [], lambda x: said.extend(x))
_p = story.player_team[-1]
check(_p.form == "libre" and "FLYING-PRESS" in _p.moves and "METEOR-MASH" not in _p.moves and "DRAINING-KISS" not in _p.moves and _p.level == 20,
      f"...Pikachu Libre: the old costume's move goes, Flying Press comes ({_p.form}, {_p.moves}, {said[:1]})")
sp.event(t, {"costume": "cosplay"}, [], lambda x: None)
_p = story.player_team[-1]
check(_p.form == "cosplay" and "FLYING-PRESS" not in _p.moves, f"...no costume: Flying Press goes too ({_p.moves})")
t._go("contest_lobby", ""); frames(2)
w = meet(t, "Costume Breeder")
_menu = getattr(g.current_state, "hover_menu", None) or getattr(g.current_state, "_hover_menu", None)
frames(2)
shot("contest_costume_menu")
check(w is not None and any("Which costume" in x for x in w), f"...talking to the Breeder: which costume? ({w and w[:1]})")


print("h) Pokeblocks as Omega Ruby / Alpha Sapphire (the Kit's colours, + and Rainbow blocks) and the Berry Blender")
from src.pokemon import contest as _pc, breeding as _br
from src.states.berry_patch import blocks_from as _bf
_f = mk(25)
_f.condition = {c: 0 for c in sp.CONDITIONS}
_f.sheen = 0
_pc.feed_pokeblock(_f, "RED_POKEBLOCK", oras=True)
_a = _f.condition["COOL"]
_pc.feed_pokeblock(_f, "RED_POKEBLOCK_PLUS", oras=True)
_b = _f.condition["COOL"]
_pc.feed_pokeblock(_f, "RAINBOW_POKEBLOCK", oras=True)
check(_a == 8 and _b == 24 and _f.condition["TOUGH"] == 8 and _f.condition["COOL"] == 32 and _f.sheen == 0,
      f"feeding in Hoenn: a block +8, a + block +16, Rainbow all five; no sheen ({_a}, {_b}, {_f.condition})")
_f.condition = {c: 60 for c in sp.CONDITIONS}
_pc.feed_pokeblock(_f, "BLUE_POKEBLOCK", oras=True)
_g = mk(25); _g.condition = {c: 0 for c in sp.CONDITIONS}; _g.sheen = 0
_pc.feed_pokeblock(_g, "BLUE_POKEBLOCK")
check(_f.condition["BEAUTY"] == 66 and _g.condition["BEAUTY"] == _pc.POKEBLOCK_GAIN and _g.sheen > 0,
      f"...less once the conditions add up to 256 (+6); other regions keep their own rules ({_f.condition['BEAUTY']}, {_g.condition['BEAUTY']})")
_cnt = lambda d: sum(d.values())
_x = _bf(["CHERI_BERRY", "FIGY_BERRY", "CHESTO_BERRY"], _rand.Random(1))
check(_cnt(_x) == 3 and all(k.startswith("RED_POKEBLOCK") for k in _x), f"the Kit: as many blocks as Berries, the colour used most ({_x})")
_x = _bf(["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY"], _rand.Random(1))
check(all(k.startswith("RAINBOW_POKEBLOCK") for k in _x) and _cnt(_x) == 4, f"...four colours: Rainbow ({_x})")
_x = _bf(["SPELON_BERRY", "PECHA_BERRY"], _rand.Random(1))
check(_cnt(_x) == 2 and all(k.startswith("PINK_POKEBLOCK") for k in _x), f"...each Berry its ORAS colour (Spelon is pink) ({_x})")
_plus = sum(_bf(["CHERI_BERRY", "CHESTO_BERRY"], _rand.Random(i)).get("RED_POKEBLOCK_PLUS", 0) + _bf(["CHERI_BERRY", "CHESTO_BERRY"], _rand.Random(i)).get("BLUE_POKEBLOCK_PLUS", 0) for i in range(200))
_plus2 = sum(_cnt({k: v for k, v in _bf(["SITRUS_BERRY", "OCCA_BERRY"] if "OCCA_BERRY" in __import__("src.pokemon.poffin", fromlist=["x"]).BERRIES else ["SITRUS_BERRY", "POMEG_BERRY"], _rand.Random(i)).items() if k.endswith("_PLUS")}) for i in range(200))
check(_plus < _plus2, f"...rarer Berries make + blocks more often ({_plus} vs {_plus2} of 400)")
_bk, _cols = __import__("src.states.spectacular", fromlist=["x"]).blend("CHERI_BERRY", ["CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY"], 3, _rand.Random(1))
check(_bk == "RAINBOW_POKEBLOCK_PLUS", f"the Blender: four colours make Rainbow; three right sums, a + block ({_bk})")
_bk, _ = __import__("src.states.spectacular", fromlist=["x"]).blend("CHERI_BERRY", ["CHERI_BERRY", "CHESTO_BERRY", "CHESTO_BERRY"], 0, _rand.Random(1))
check(_bk.startswith("RED_POKEBLOCK"), f"...a tie: your own Berry's colour ({_bk})")
for _k in ("SLATEPORT_CITY", "VERDANTURF_TOWN", "FALLARBOR_TOWN", "LILYCOVE_CITY"):
    _l = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))[_k]["rooms"]["contest_lobby"]
    _ev = [e for e in (_l.get("sign_events") or {}).values() if (e.get("event") or {}).get("blender")]
    _ns = sum(r.count("!") for r in _l["art"])
    check(len(_ev) == 4 and _ns == len(_l.get("signs") or []), f"{_k}: a Berry Blender on each of the lobby's four tables ({len(_ev)})")
story.inventory["CHERI_BERRY"] = 1
t = town("LILYCOVE_CITY", "HOENN_ROUTE_121", "contest_lobby")
t.player = t.anim_from = (25, 7); t.anim = 0; t.walk_goal = None
frames(2)
shot("contest_blenders")
sp.event(t, {"blender": True}, [], lambda x: None)
_bl = g.current_state
check(type(_bl).__name__ == "BerryBlenderState", f"...reading one opens the Blender ({type(_bl).__name__})")
frames(2)
_before = {k: v for k, v in story.inventory.items() if "POKEBLOCK" in k}
_bl.chose("CHERI_BERRY")
_asked, _guard = 0, 0
while g.current_state is _bl and _guard < 60:
    _guard += 1
    if _bl.math_ui is not None and getattr(_bl.math_ui, "visible", True) and _bl.asked == _asked:
        if _asked == 1:
            _bl.dialogue_box.set_visibility(False); frames(1); shot("contest_blender_sum")
        _asked += 1
        _bl.on_answer(_bl.options.index(_bl.answer))
    elif _bl.dialogue_box.callback is not None:
        _cb = _bl.dialogue_box.callback; _bl.dialogue_box.callback = None
        _cb()
    else:
        break
_after = {k: v for k, v in story.inventory.items() if "POKEBLOCK" in k}
_new = [k for k in _after if _after[k] > _before.get(k, 0)]
check(_asked == 3 and len(_new) == 1 and _new[0].endswith("_PLUS") and "CHERI_BERRY" not in story.inventory,
      f"...your Berry and three partners', three quick sums, all right: a + Pokeblock ({_asked}, {_new})")
story.player_team = []
story.story_flags.pop(sp.COSPLAY_GOT, None)
sp.give_cosplay(g)
_cp = story.player_team[-1]
_ok, _why = _br.compatible(g, _cp, mk(132))
check(sp.is_cosplay(_cp) and not _ok, f"Cosplay Pikachu can't have Eggs, even with Ditto (No Eggs Discovered) ({_why})")

print(f"\n##### {fails} failures")
