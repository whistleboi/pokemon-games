# Jordan's sign-off answers for Paldea (12-15): League Points at Marts and item shops (src/states/systems/mart.py, paldea_lp.py),
# the fourth auction and Atticus's ninja suits (paldea_auction.py, paldea_ninja.py), the Black Fog in Dalizapa Passage
# (black_fog.py, walked_legend.py), Kubfu's two scrolls, and the sandwich ingredients' own icons.
#   bash dev/checks/run.sh paldea_signoff
import datetime
import json
import os
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.systems import PokeMartState
from src.states.systems.bag import BagState
from src.pokemon.data import Pokemon as _P
from src.world import black_fog, paldea_auction as auc, paldea_lp, paldea_ninja
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story = g.story_manager
flags = story.story_flags
flags["paldea_version"] = "SCARLET"
mon = lambda n, lv=50: (lambda p: (setattr(p, "level", lv), setattr(p, "current_hp", p.get_max_hp()), p)[2])(_P(g.loader.fetch_specific(n), g.assets))
shot = lambda n: os.environ.get("SHOTS") and pygame.image.save(g.screen, os.path.join(os.environ["SHOTS"], n + ".png"))


def pick(i):
    """Choose a row of the list on screen, by its words."""
    st = until(("PickListState",))
    st.pick(next(v for t, v in st.choices if i in t))
    settle(10)


def rows():
    return [t for t, _v in until(("PickListState",)).choices]


print("1) League Points at the shops")
story.current_area_key = "PALDEA_MESAGOZA"
story.money, flags["league_points"] = 5000, 900
back = g.current_state
m = PokeMartState(g, back, stock=["POTION$300", "REVIVE$2000"])
g.change_state(m)
m.draw(); shot("mart_shelf")
m.init_purchase("POTION")
check(m.btn_pay in g.ui_manager.elements, "a PAY WITH button on the card")
m.toggle_pay(); m.max_qty(); m.draw(); shot("mart_lp")
check(m.qty == 3 and m._by_lp(), f"900 LP: three Potions at 300 ({m.qty})")
had = story.inventory.get("POTION", 0)
m.confirm_purchase()
check(paldea_lp.lp(story) == 0 and story.money == 5000 and story.inventory.get("POTION", 0) == had + 3, "paid in points, no money gone")
m.init_purchase("REVIVE"); m.confirm_purchase()
check(story.money == 5000 and "League Points" in " ".join(m.dialogue_box.text_lines), "too few points: no sale")
m.init_purchase("REVIVE"); m.toggle_pay(); m.confirm_purchase()
check(story.money == 3000, "and money still pays")
m.mode = "SELL"
check(not m._takes_lp(), "selling is for money")
check(not PokeMartState(g, back, stock=["POTION"], tutor_sale=True)._takes_lp(), "a tutor's sale is for money")
story.current_area_key = "PALLET_TOWN"
check(not PokeMartState(g, back, stock=["POTION"])._takes_lp(), "no League Points outside Paldea")
story.current_area_key = "MOSSUI_TOWN"
no = [paldea_lp.refused(story) for _ in range(4)]
check(all(no) and len({n[0] for n in no}) == 3, "Peachy's: refused, three times and the rest of that day")
flags[paldea_lp.PEACHY_FLAG][1] = "2000-01-01"
check(paldea_lp.refused(story) is None, "taken from the next day")

print("2) the fourth auction")
story.player_team[:] = [mon(25)]
check(auc.legend_row(story) is None, "no legend: nothing up")
story.player_team.append(mon(891)); story.player_team.append(mon(492))
names = {auc.LEGEND_LOTS[i][0] for i in auc.legend_rows(story)}
check(names == {"SCROLL_OF_DARKNESS", "SCROLL_OF_WATERS", "GRACIDEA"}, f"Kubfu and Shaymin: their items ({names})")
first = auc.legend_row(story)
check(auc.legend_row(story) == first and auc.legend_row(story, True) != first, "the same all day; the next one on asking")
flags["pd_kofu_test"] = True
story.money = 10 ** 6
story.current_area_key = "PALDEA_PORTO_MARINADA"
st = town("PALDEA_PORTO_MARINADA", (64, 57))
auc.event(st, {"venue": 4}, [], lambda l: None)
check(rows()[0] == "Open at $500" and rows()[-2:] == ["See another lot", "Not today"], f"{rows()}")
pick("See another")
check(rows()[0] == "Open at $500", "another lot, the same terms")
item = auc.LEGEND_LOTS[auc.legend_row(story)][0]
pick("Not today")
check(not auc.sold_today(story, 4) and type(g.current_state).__name__ != "PickListState", "leaving costs nothing")
auc.event(st, {"venue": 4}, [], lambda l: None)
for _ in range(60):
    pick("to $" if "Open" not in rows()[0] else "Open at $1,000")
    for _k in range(40):
        settle(2)
        if type(g.current_state).__name__ == "PickListState" or auc.sold_today(story, 4):
            break
    if auc.sold_today(story, 4):
        break
check(auc.sold_today(story, 4) and story.inventory.get(item) == 1 and len(flags[auc.GOT_FLAG]) == 1, f"won: {item}, ${10 ** 6 - story.money:,}")
check(item not in {auc.LEGEND_LOTS[i][0] for i in auc.legend_rows(story)}, "and never up again")
from src.pokemon import items as itemlib
lost = [i for i, _p in auc.LEGEND_LOTS if g.assets.get_item_image(i) is None]
check(not lost, f"every lot has its icon ({lost})")
check(not [i for i, _p in auc.LEGEND_LOTS if not itemlib.describe(i)], "and its words")

print("3) Kubfu's scrolls")
story.inventory["SCROLL_OF_WATERS"] = 1
bag = BagState(g, st)
check(bag.usable("SCROLL_OF_WATERS") and bag._item_works("SCROLL_OF_WATERS", story.player_team[1])
      and not bag._item_works("SCROLL_OF_WATERS", story.player_team[0]), "a scroll is for Kubfu")
g.change_state(bag)
bag.on_pokemon_select_scroll(0, "SCROLL_OF_WATERS")
check(story.inventory["SCROLL_OF_WATERS"] == 1, "no effect on Pikachu")
bag.on_pokemon_select_scroll(1, "SCROLL_OF_WATERS")
u = story.player_team[1]
check(int(u.id) in (892, 8005) and story.inventory["SCROLL_OF_WATERS"] == 0, f"Kubfu -> {u.species_name} ({u.id}), the scroll used up")

print("4) Atticus's ninja suits")
flags["pd_atticus"] = flags["pd_ud_done"] = True
check(paldea_ninja.sheets(g) == {"male": "g5_ninja_m.png", "female": "g5_ninja_f.png"}, "the two suits' sheets")
from src.states.overworld.dungeon import player_sheet
own = player_sheet(g)
story.money = 150000
st = town("PALDEA_PORTO_MARINADA", (64, 57))
def look(name, area, at):   # (SHOTS=<folder>: pictures of the new spots, walked)
    if not os.environ.get("SHOTS"):
        return
    keep = g.current_state
    g.walk_towns = True
    g.__dict__.pop("walk_routes", None)
    from src.states.overworld import walk_town as _wt
    t = town(area, at)
    for _ in range(40):
        t.update(); t.draw()
    print("   ", name, type(t).__name__, getattr(t, "pos", None))
    shot(name)
    g.walk_towns = False
    g.change_state(keep)


look("market", "PALDEA_PORTO_MARINADA", (68, 58))
paldea_ninja.event(st, {}, [], None)
check(len(rows()) == 2 and all("$100,000" in r for r in rows()), f"{rows()}")
pick("SUIT (F)")
check(story.money == 50000 and player_sheet(g) == paldea_ninja.sheets(g)["female"], "bought and worn")
settle(60); paldea_ninja.event(g.current_state, {}, [], None)
check(rows()[-1] == "WEAR YOUR OWN CLOTHES", f"{rows()}")
pick("OWN CLOTHES")
check(player_sheet(g) == own, "and off again")
settle(60); paldea_ninja.event(g.current_state, {}, [], None)
pick("SUIT (M)")
check(story.money == 50000 and player_sheet(g) == own, "the other one: not enough money")

print("5) who stands where")
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
pm, dz = T["PALDEA_PORTO_MARINADA"]["people"], T["PALDEA_DALIZAPA"]["people"]
flat = lambda l: [o for x in l for o in (x if isinstance(x, list) else [x])]
check(any((o.get("event") or {}).get("venue") == 4 for o in flat(pm)) and any((o.get("event") or {}).get("world") == "paldea_ninja" for o in flat(pm)),
      "the market: the fourth auctioneer and Atticus")
fog = next((o for o in flat(dz) if o.get("text") == "The Black Fog"), None)
check(bool(fog), "Dalizapa: the Black Fog")

print("6) the Black Fog")
story.player_team[:] = [mon(25, 60)]
flags.pop("black_fog_banished_dalizapa", None)
check(black_fog.condition(story, "dalizapa"), "there till it's banished")
spot = next((x, y) for k, (x, y) in enumerate(sorted(((a, b) for b, r in enumerate(T["PALDEA_DALIZAPA"]["art"]) for a, c in enumerate(r) if c == "N"),
                                                     key=lambda t: (t[1], t[0]))) if dz[k] is fog)
st = town("PALDEA_DALIZAPA", (spot[0], spot[1] + 2), face=(0, -1))
look("fog_map", "PALDEA_DALIZAPA", (spot[0] - 2, spot[1]))
from src.world import walked_legend
walked_legend.event(st, fog["event"], [], None)
b = until(("WildBattleState",))
check(b.opponent_pokemon.level == 62 and b.no_catch and "FOG" in b.opponent_pokemon.display_name.upper(), f"level {b.opponent_pokemon.level}, {b.opponent_pokemon.display_name}, not to be caught")
balls = story.balls_left
b.opponent_pokemon.current_hp = b.opponent_hp = 0
b.trigger_outro(True)
check(flags.get("black_fog_banished_dalizapa") and story.balls_left == balls + 10 and "balls" not in story.inventory, f"banished: ten Poke Balls ({story.balls_left - balls})")
check(not black_fog.condition(story, "dalizapa"), "banished: not back the same day")
flags["black_fog_back_dalizapa"] = "2000-01-01"
import random as _r
roll = _r.Random("fog@%s@dalizapa" % datetime.date.today().isoformat()).random() < black_fog.RETURN_CHANCE
check(black_fog.condition(story, "dalizapa") == roll, "another day: one time in ten")

print("7) the sandwich ingredients' icons")
from src.world import paldea_sandwich as sw
ing = json.load(open("assets/data/paldea_sandwich.json", encoding="utf-8"))["ingredients"]
lost = [i["name"] for i in ing if g.assets.get_item_image(sw.key(i["name"])) is None]
check(not lost and len(ing) == 58, f"{len(ing)} ingredients, each its own icon ({lost})")

print("8) the wild Tera Pokemon (Scarlet's fixed ones, back every midnight)")
from src.world import paldea_tera as pt
opts = [(k, o) for k, m in T.items() if isinstance(m, dict) for p in m.get("people") or () for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict)]
tera = [(k, o["event"]["tera"]) for k, o in opts if (o.get("event") or {}).get("world") == "paldea_tera"]
fixed = [t for _k, t in tera if not t["key"].startswith("stellar_")]
check(len(fixed) == 110 and len({t["key"] for t in fixed}) == 110 and len({t["key"] for _k, t in tera}) == 122,
      f"110 set ones and 12 Stellar crystals ({len(fixed)}, {len({t['key'] for _k, t in tera})})")
check(all(t["moves"] if "moves" in t else True for t in fixed) and {(t["id"], t["level"], t["tera"]) for t in fixed} >=
      {(149, 75, "STEEL"), (403, 14, "ICE"), (2057, 32, "ELECTRIC"), (2016, 75, "FIRE"), (840, 15, "BUG")}, "species, levels and Tera Types as Bulbapedia lists them")
where, sneasel = next((k, t) for k, t in tera if t["id"] == 215)
check(where == "PALDEA_DALIZAPA" and pt.condition(story, sneasel["key"]), f"Sneasel waits at {where}")
st = town(where, (293, 100))
story.player_team = [mon(1007, 80)] + [None] * 5
story.balls_left = 20
pt.event(st, {"tera": sneasel}, [], None)
b = until(("WildBattleState",))
until(("WildBattleState",), 400) if b is None else None
foe = b.opponent_pokemon
check(foe.level == 41 and sum(v == 31 for v in foe.ivs.values()) >= 3 and foe.size >= 192, f"Lv {foe.level}, three perfect IVs, a big one ({foe.size})")
for _ in range(600):
    if getattr(foe, "_tera_types", None) and b.phase == "MENU":
        break
    settle(2)
check(foe.types == ["FIGHTING"] and getattr(foe, "_tera_types", None) == ["DARK", "ICE"], f"Terastallized as it came out ({foe.types}, was {getattr(foe, '_tera_types', None)})")
b.throw_from_bag()
check(not getattr(b, "_mid_battle_throw", False) and story.balls_left == 20, "no Ball while the jewel holds")
check(pt.crack(foe, int(b.opp_max_hp * 0.5), b.opp_max_hp) == [], "half its HP: the jewel holds")
got = pt.crack(foe, int(b.opp_max_hp * 0.2), b.opp_max_hp)
check(got and foe.types == ["DARK", "ICE"] and not pt.sealed(foe, b.opp_max_hp, b.opp_max_hp), f"a fifth left: {got}")
lp0 = paldea_lp.lp(story)
b.opponent_hp = foe.current_hp = 0
said_ = pt.over(b)
check(paldea_lp.lp(story) - lp0 == 2600 and "2,600" in said_ and not pt.condition(story, sneasel["key"]), f"beaten: gone for today, {said_}")
flags[pt.FLAG]["day"] = "2000-01-01"
check(pt.condition(story, sneasel["key"]), "past midnight: back")
st = town(where, (293, 100))
story.player_team = [mon(1007, 80)] + [None] * 5
pt.event(st, {"tera": sneasel}, [], None)
b = until(("WildBattleState",)); foe = b.opponent_pokemon
for _ in range(600):
    if getattr(foe, "_tera_types", None) and b.phase == "MENU":
        break
    settle(2)
b.opponent_hp = foe.current_hp = min(b.opp_max_hp, 80 + int(b.opp_max_hp * pt.JEWEL) - 2)   # (one Night Shade from Lv 80: to just under a fifth)
said.clear(); b.chosen_move = "NIGHT-SHADE"; b.stages(b.player_pokemon)["ACCURACY"] = 6; b._answer_mode = "max_roll"; b.resolve_turn(True)
for _ in range(600):
    settle(2)
    if b.phase == "MENU" and not getattr(getattr(b, "dialogue_box", None), "visible", False):
        break
check(0 < b.opponent_hp <= b.opp_max_hp * pt.JEWEL and "shattered" in heard() and foe.types == ["DARK", "ICE"], f"a fought turn breaks the jewel ({b.opponent_hp}/{b.opp_max_hp}; {heard()[-160:]})")
story.balls_left = 20
b.throw_from_bag()
check(bool(getattr(b, "_mid_battle_throw", False)), "and then a Ball can be thrown")
import numpy as _np8
off = []
for k, m in T.items():   # (baked heights are used only where the water tiles agree: else Casseroya works them out again, minutes)
    pf = os.path.splitext(os.path.basename(str((((m.get("roofs") or {}) if isinstance(m, dict) else {}).get("_picture") or {}).get("f") or "")))[0]
    if not pf.startswith("P_") or not os.path.isfile(f"assets/3d/paldea/{pf}.npz") or not m.get("wet"):
        continue
    low = _np8.load(f"assets/3d/paldea/{pf}.npz", allow_pickle=True)["pre_low"]
    wet = {tuple(t) for t in m["wet"]}
    sea = "o~x" + "".join(m.get("surf_exits") or ())
    if any(bool(low[y, x]) != (c in sea or (x, y) in wet) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c != "#"):
        off.append(k)
check(not off and sum(len(m.get("wet") or ()) for m in T.values() if isinstance(m, dict)) == 17, f"those on the water keep it water ({off or 'all agree'})")
flags.pop(pt.FLAG, None)
check([pt.points(n) for n in (14, 18, 24, 41, 49, 72, 86)] == [1900, 2000, 2200, 2600, 2800, 3000, 3200], "League Points by level")
sp = next(t["key"] for _k, t in tera if t["key"].startswith("stellar_"))
many = sum(1 for _k, t in tera if t["key"] == sp)
out = lambda: [i for i in range(many) if pt.condition(story, "%s:%d/%d" % (sp, i, many))]
first = out()
flags[pt.FIRST] = [sp]
after = out()
check(first == [0] and len(after) == 1 and after != [0], f"a Stellar crystal: its own first ({first}), then one of its others a day ({after} of {many})")
b2 = type("B", (), {"opponent_pokemon": pt.make(g, {"key": sp, "id": 330, "level": 75, "tera": "STELLAR"}), "opponent_hp": 0, "game": g})()
n0 = story.inventory.get("STELLAR_TERA_SHARD", 0)
check("10 Stellar" in pt.over(b2) and story.inventory.get("STELLAR_TERA_SHARD", 0) == n0 + 10 and out() == [], "ten Stellar Tera Shards")
import random as _rw
from src.pokemon import variants as _var
plain = [_var.for_new(g, mon(915, 5), "PALDEA_AREA_TWO") for _ in range(60)]
check(not any(getattr(p, "_story_tera", False) or getattr(p, "_tera_types", None) for p in plain), "an ordinary wild one never comes Terastallized")
look("tera_map", where, next((x - 2, y) for k, m in T.items() if k == where for (y, x), p in zip(
    sorted((b_, a_) for b_, r in enumerate(m["art"]) for a_, c in enumerate(r) if c == "N"), m["people"])
    for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict) and ((o.get("event") or {}).get("tera") or {}).get("key") == sneasel["key"]))

print("8b) what you walk on and what's in your way is drawn (12-15: Mesagoza's streets were left out, the monument unseen on its route)")
import random as _r8
from src.dungeon import live3d as _l8
for k in ("PALDEA_MESAGOZA", "PALDEA_MESAGOZA_WEST", "PALDEA_MESAGOZA_EAST", "PALDEA_ACADEMY"):
    pic = T[k]["roofs"]["_picture"]
    sc = _l8.scene_of(g, pic["f"], pic.get("at"))
    tiles = [(x, y) for y, r in enumerate(T[k]["art"]) for x, c in enumerate(r) if c in '."s/^v<>']
    wh, n = sc._pre["pre_wh"], 0
    for x, y in _r8.Random(1).sample(tiles, 120):
        got_ = sc.ground_under(x + 0.5, y + 0.5, float(wh[y, x]) + 1.0)
        n += got_ is None or abs(got_ - float(wh[y, x])) > 1.0
    check(n <= 10, f"{k}: a floor drawn where you walk ({n} of 120 without)")
from src.states.overworld import PlayState as _PS
_was = (getattr(g, "dungeon_routes", None), getattr(g, "live3d_headless", None))
g.dungeon_routes = g.live3d_headless = g.walk_towns = True
for flag, want in ((None, 1), ("pd_kt_monument_broken", 1)):
    flags.pop("pd_kt_monument_broken", None); flags.pop("pd_kt_monument_fixed", None)
    if flag:
        flags[flag] = True
    story.current_area_key = "APPLE_HILLS"; g.walk_town_pos = g.walk_town_room = None
    g.arrive_floor = ("APPLE_HILLS", 0, [132, 36])
    g.change_state(_PS(g)); until(("DungeonState",)); settle(20)
    st = g.current_state
    got_ = st._dl_props(st._dl_live()[0], st._dl_height)
    name = "sv_loyal_rubble" if flag else "sv_loyal_monument"
    check(len(got_) == want and got_[0][0] is _l8.prop(g, name), f"Apple Hills, on the route: {name} stands there")
flags.pop("pd_kt_monument_broken", None)
g.dungeon_routes, g.live3d_headless = _was

print("9) Tera Raids: Scarlet's odds")
from src.world import paldea_raids as rd
cr = rd.crystals(g)
check(set(cr) == {"", "su1", "su2"} and all(len(v) > 5 for v in cr.values()), f"crystals {({k: len(v) for k, v in cr.items()})}")
flags.pop(rd.SIX, None); flags.pop(rd.WINS, None); flags["pd_ace_won"] = True
check(not any(rd.black(g, c) for v in cr.values() for c in v), "no black crystal before the ten wins")
said9 = [rd.count_win(story, 5 - i % 2) for i in range(10)]
check(not any(said9[:9]) and said9[9] and flags[rd.SIX], f"the tenth 4- or 5-star win: {said9[9][:1]}")
check([sum(rd.black(g, c) for c in v) for v in cr.values()] == [1, 1, 1], "then one black crystal a day in each land")
ad = g.loader.area_data["MAX_RAID"]
check(ad["star_odds_by_badges"][-2:] == [[9, [0, 0, 40, 35, 25]], [10, [0, 0, 30, 40, 30]]] and ad["progress_flags"] == {"pd_six_star": 10} and rd.VISIT_LP[5] == 1500, "the odds and the League Points")

print("10) the mainland's wild Pokemon by version")
from src.world import paldea_outbreaks as ob, version_pools as vp
sp_ = g.loader.area_data["STORY_PROGRESSION"]
main_ = [a for a in ob._areas(g, 0)]
pools = {s: {a: set(ob._pool(g, a, s)) for a in main_} for s in ("SCARLET", "VIOLET")}
S_, V_ = (set().union(*pools[s].values()) for s in ("SCARLET", "VIOLET"))
check({"246", "434", "633", "765", "874", "425"} <= S_ - V_ and {"371", "316", "885", "766", "875", "200"} <= V_ - S_, f"Scarlet's own {sorted(S_ - V_, key=int)}, Violet's {sorted(V_ - S_, key=int)}")
for side, theirs in (("SCARLET", V_ - S_), ("VIOLET", S_ - V_)):
    flags["paldea_version"] = side
    g.__dict__.pop("_pd_outbreaks", None)
    days = [ob.today(g, "2027-01-%02d" % d) for d in range(1, 31)]
    n = [sum(str(s) in theirs for a, s in t.items() if a in main_) for t in days]
    seen = {s for t in days for s in t.values() if str(s) in theirs}
    check(min(n) == max(n) == 1 and len(seen) >= 8, f"{side.title()}: one outbreak a day of the other version's own ({len(seen)} kinds in 30 days)")
from src.world import paldea_raids as _rd2
from src.states.overworld.walk_town import custom
_cr = {str(o["raid"][1]) for a, m in custom(g).items() if isinstance(m, dict) for p in m.get("people") or ()
       for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict) and o.get("raid")}   # (Area Zero's event crystals)
_own = {}
for a, r in sp_.items():
    if isinstance(r, dict) and r.get("version_pools") and not r.get("other_side"):   # (the rift's: the other side's own on purpose - paldea_rift)
        for s in ("SCARLET", "VIOLET"):
            for _b, _n in (r["version_pools"].get(s) or {}).items():
                _own.setdefault(s, set()).update(g.loader.area_data.get(_n) or {})
for side, other in (("SCARLET", "VIOLET"), ("VIOLET", "SCARLET")):
    flags["paldea_version"] = side
    den_ = dict(g.loader.area_data["MAX_RAID"]["dens"], **g.loader.area_data["MAX_RAID"]["version_dens"][side])
    raids = {k for a in ("PALDEA_AREA_TWO", "APPLE_HILLS", "SAVANNA_BIOME") for t in _rd2.den(g, a, den_).values() for k in t}
    need = _own[other] - _own[side]
    check(len(need) >= 20 and not need - raids - _cr, f"{side.title()}: every one of the other version's own ({len(need)}), Kitakami's and the sea's too, is in a raid crystal (missing {sorted(need - raids - _cr, key=int)})")
flags["paldea_version"] = "SCARLET"

print("11) the Club Room's visitors: first gifts, trades after three visits, who waits for how many trades")
from src.world import paldea_coaches as pc, blueberry_club as bbc, battle_points as bpl, paldea_teachers as pt, kalos_pss as pss
from src.states.overworld.common import _start_event_battle
from src.world import galar_marks as gm
from src.pokemon import abilities as abl, natures
for k in [k for k in flags if k.startswith(("pd_bb_c", "pd_bb_re_")) or k in (pc.KEY, pt.FLAG)]:
    flags.pop(k)
flags["pd_mochi_done"] = flags["pd_bb_club"] = True
D = pc.data()
check(len(D["trades"]) == 30 and {k for k, *_ in bbc.COACHES} <= set(D["trades"]) and len(D["random"]) == 14, "30 trades, 14 random rewards")
for who in D["trades"]:
    m, t = pc.make(g, who), D["trades"][who]
    ok = (int(m.id) == t["id"] and m.level == t["level"] and natures.of(m) == t["nature"] and all(v in (t["ivs"][k_], 31) for k_, v in m.ivs.items()) and m.moves == t["moves"]
          and m.tera_type == t["tera"] and m.gender == t["gender"] and abl.ability(g, m))
    rec = story._pokemon_record(m)
    b = story._load_pokemon(json.loads(json.dumps(rec)), g.loader)
    same = (b.name, b.types, b.level, b.ivs, b.moves, b.tera_type, b.gender, natures.of(b), b.ribbons, b.traded, b.is_shiny, b.ability_slot)
    was = (m.name, m.types, m.level, m.ivs, m.moves, m.tera_type, m.gender, natures.of(m), m.ribbons, m.traded, m.is_shiny, m.ability_slot)
    if not (ok and same == was):
        check(False, f"{who}'s {m.name} ({m.id}) as Scarlet has it, and after a save {ok} {[(x, y) for x, y in zip(was, same) if x != y]}")
check(pc.make(g, "nemona").types == ["FIGHTING"] and pc.make(g, "cyrano").is_shiny and abl.ability(g, pc.make(g, "miriam")) == "REGENERATOR",
      f"Nemona's Combat Breed {pc.make(g, 'nemona').types}, Cyrano's shiny Blitzle, Miriam's Regenerator {abl.ability(g, pc.make(g, 'miriam'))}")
check(gm.named(pc.make(g, "rika")) == "Rika's WOOPER", gm.named(pc.make(g, "rika")))
# who may come
bpl.add_bp(story, 9000)
check(all(bbc.ready(story, k) for k in "katy brassius iono kofu larry ryme tulip grusha nemona arven penny".split()), "eight from the start, three after Mochi Mayhem")
check("3 trades" in bbc.invite(story, "clavell") and "5 trades" in bbc.invite(story, "rika") and "8 trades" in bbc.invite(story, "geeta")
      and not bbc.invited(story), "the others wait for trades")
club = lambda: T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["club"]
opt = lambda name: [o for o in flat(club()["people"]) if o.get("text") == name]
holds = lambda c: not holds(c[4:]) if c.startswith("not:") else bool(flags.get(c) or (":" in c and story.special_condition(c)))
now_ = lambda name: next((o for o in opt(name) if all(holds(c) for c in o.get("condition") or [])), None)
check(all(any((o.get("event") or {}).get("who") for o in opt(n)) for n in ("Katy", "Lacey", "Kieran", "Director Cyrano")), "each has the trade to offer")
bbc.invite(story, "katy")


def win_day(name, who):
    """A day's battle with them, won: what it paid."""
    o = now_(name)
    info = dict(o["event"]["battle"])
    intro = _start_event_battle(g, "TERARIUM_CENTRAL_PLAZA", info, None)
    b = getattr(intro, "next_state", None) or intro
    b.after_battle(b, False)
    n0 = pc.visits(story, who)
    b.after_battle(b, True)
    flags["pd_bb_cbeat_" + who] = True
    return dict(b.__dict__.get("rewards") or info.get("rewards") or {}), n0, pc.visits(story, who)


_day = pc.today
got_, n0, n1 = win_day("Katy", "katy")
check(got_.get("SWEET_HERBA_MYSTICA") == 3 and (n0, n1) == (0, 1), f"Katy's first: three Sweet Herba Mystica, a loss no visit {got_} {n0} {n1}")
pays = []
for i in (2, 3):
    check(now_("Katy")["event"].get("world") != "paldea_coaches", f"visit {i}: no trade yet")
    pc.today = lambda i=i: "2027-02-%02d" % i
    pays.append(win_day("Katy", "katy")[0])
R = {a: b for a, b in D["random"]}
check(all(len(set(p) & set(R)) == 1 and "SWEET_HERBA_MYSTICA" not in p for p in pays) and pc.visits(story, "katy") == 3, f"then a random one each time {pays}")
check(now_("Katy")["event"] == {"world": "paldea_coaches", "who": "katy", "name": "Katy"}, "after three visits: the trade")
# the trade, through its menus
story.player_team = [mon(25), mon(150), mon(16)]
story.player_team[2].is_shiny = True
story.pc_pokemon = [mon(19)]
st = town("TERARIUM_CENTRAL_PLAZA", tuple(club()["landings"][0]), room="club"); settle(30)
pc.event(st, now_("Katy")["event"], [], lambda l: said.extend(l))
rows(); settle(10)
check("LV. 15 COMBEE" in g.current_state.title, g.current_state.title)
shot("coach_trade")
g.current_state.pick("yes"); settle(20)
check([r.split(" Lv")[0] for r in rows()] == ["Pikachu", "Rattata"], f"not Mewtwo, not the shiny Pidgey {rows()}")
shot("coach_trade_pick")
pick("Pikachu")
k_ = story.player_team[0]
check(int(k_.id) == 415 and k_.traded and pc.trades(story) == 1 and now_("Katy")["event"].get("world") is None, f"Pikachu for Combee; no second trade {k_.name} {said[-2:]}")
pc.event(g.current_state, {"who": "katy"}, [], lambda l: None)
check(pc.swap(g, "katy", "pc", 0) is None, "nor by asking again")
# "not now": the battle instead, the offer again tomorrow
flags[pc.KEY]["lacey"] = {"n": 3}
check(now_("Lacey")["event"].get("who") == "lacey", "Lacey offers hers")
settle(80); pc.event(g.current_state, now_("Lacey")["event"], [], lambda l: None); until(("PickListState",)); g.current_state.pick(None); settle(20)
check(now_("Lacey")["event"].get("battle") and not pc.traded(story, "lacey"), "not now: today's battle")
pc.today = lambda: "2027-02-09"
check(now_("Lacey")["event"].get("who") == "lacey", "tomorrow the offer again")
for k, n in (("lacey", 2), ("iono", 3), ("kofu", 4), ("larry", 5)):
    flags[pc.KEY][k] = {"n": 3, "traded": 1}
    if n == 3:
        check(bbc.ready(story, "clavell") and bbc.ready(story, "jacq") and not bbc.ready(story, "rika"), "three trades: Clavell and Jacq")
        check("know you better" in bbc.invite(story, "tyme"), "Ms. Tyme wants to be friends first")
        flags.setdefault(pt.FLAG, {})["tyme"] = len(pt.STORIES["tyme"])
        check(bbc.ready(story, "tyme") and not bbc.ready(story, "dendra"), "then she comes")
check(bbc.ready(story, "rika") and bbc.ready(story, "poppy") and not bbc.ready(story, "geeta") and not now_("Director Cyrano"), "five: Rika and Poppy")
for k in ("ryme", "tulip", "grusha"):
    flags[pc.KEY][k] = {"n": 3, "traded": 1}
check(bbc.ready(story, "geeta") and not now_("Director Cyrano"), "eight: Geeta")
for k in ("rika", "poppy"):
    flags[pc.KEY][k] = {"n": 3, "traded": 1}
check(now_("Director Cyrano")["event"].get("battle"), "ten: Director Cyrano")
flags["pd_bb_cyrano"] = True
check(now_("Director Cyrano")["event"].get("who") == "cyrano", "and his trade after that one battle")
pc.today = _day

print("12) the looks: night-only Pokemon, the Dreaded Den's own floor, the Navi base's one gate, the moving sea")
from src.world import game_clock as _gc
for area in ("PALDEA_AREA_ONE_ROAD", "PALDEA_AREA_FOUR", "PALDEA_GLASEADO"):
    _a = sp_[area]
    for hour in (12, 22):
        _n = (_gc.wild_pool_keys(_a, hour) or [None])[0] or _a["wild_pool_percentages"]
        for side, sp in (("SCARLET", "425"), ("VIOLET", "200")):
            got = g.loader.area_data[_a["version_pools"][side].get(_n, _n)]
            check((sp in got) == (hour == 22) and len(got) > 15, f"{area} {side} at {hour}:00: {sp} {'out' if hour == 22 else 'away'}")
_raid = __import__("json").load(open("assets/data/paldea_systems.json", encoding="utf-8"))["raids"]["2"]
check({425, 200} <= {r["id"] for r in _raid}, "by day both are still met in 2-star Tera Raids")
_tm = g.loader.area_data.get("TOWN_MAPS") or __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
_dd = _tm["DREADED_DEN"]
_wh = __import__("numpy").load("assets/3d/paldea/P_DREADED_DEN.npz")["pre_wh"]
_fl = [(x, y) for y, r in enumerate(_dd["art"]) for x, c in enumerate(r) if c != "c"]
check(12 <= len(_fl) <= 30 and all(166 < _wh[y, x] < 169 for x, y in _fl) and "ONI_MOUNTAIN" in _dd["exits"].values(), f"the Dreaded Den: {len(_fl)} tiles, all its own floor, the way out there")
check(not any("PALDEA_GLASEADO" in str(v) for v in _tm["PALDEA_NAVI_BASE"]["exits"].values()) and "PALDEA_TAGTREE" in _tm["PALDEA_NAVI_BASE"]["exits"].values()
      and "PALDEA_NAVI_BASE" not in _tm["PALDEA_GLASEADO"]["exits"].values(), "the Navi base: in by Tagtree only")
import os as _os
check(sum(f.endswith(".npz") for f in _os.listdir("assets/3d/paldea/water")) > 20 and all(_os.path.exists(f"assets/3d/paldea/water/P_AREA_ZERO_{k}.mist.npz") for k in ("UPPER", "LOWER")), "the moving sea's and Area Zero's haze files are there")

print(f"##### {len(fails)} failures")
for f in fails:
    print("   FAILED:", f)
