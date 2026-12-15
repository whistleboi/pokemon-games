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
real = paldea_ninja.sheets
if not real(g):   # (the Sprites lane's sheets aren't on this branch yet: any two sheets stand in for the test)
    print("   (stand-in sheets)")
    paldea_ninja.sheets = lambda game: {"male": "g5_atticus.png", "female": "pd_kofu.png"}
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
paldea_ninja.sheets = real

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

print(f"##### {len(fails)} failures")
for f in fails:
    print("   FAILED:", f)
