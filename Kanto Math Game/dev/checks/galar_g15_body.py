# Galar canon gaps, G15 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Sword / Shield's curry - key ingredients, one to ten
# Berries, Bulbapedia's 151 kinds and rarity rules, the taste ratings, the Curry Dex; the Galar camp cooks it
# (src/world/galar_curry.py, src/states/galar_camp.py). Lean: no save.
#   bash dev/checks/run.sh galar_g15
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_curry as gc

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
story.story_flags.update({"starter_galar": 810, "galar_version": "SHIELD"})

print("1) the 151 curries (Bulbapedia's table)")
names = [gc.name_of(n) for n in range(1, 152)]
check(len(set(names)) == 151 and names[0] == "Curry" and names[6] == "Sausage Curry" and names[7] == "Spicy Sausage Curry"
      and names[149] == "Sour Burger-Steak Curry" and names[150] == "Gigantamax Curry", "numbered as the Curry Dex: 1 Curry ... 151 Gigantamax")
check(gc.kind(None, ["CHERI_BERRY"]) == (2, "Spicy Curry") and gc.kind("SAUSAGES", ["PECHA_BERRY", "PECHA_BERRY"]) == (10, "Sweet Sausage Curry"),
      "the ingredient names it, the Berries' strongest flavour its taste")
check(gc.kind("BREAD", ["CHERI_BERRY", "CHESTO_BERRY"])[1] == "Toast Curry", "a tie at the top: plain")
check(gc.kind("GIGANTAMIX", ["CHERI_BERRY"])[0] == 151, "Gigantamix: the Gigantamax Curry")
check(all(g.assets.get_item_image(k) is not None for k in gc.KEYS), "Shield's icons for all 25 ingredients")
from src.pokemon import items as _it
check(all(_it.known(k) for k in gc.KEYS), "...and they're items")

print("2) rarity: friendship and Exp.")
check(gc.friendship(["ORAN_BERRY", "SITRUS_BERRY"]) == 2 and gc.friendship(["STARF_BERRY"]) == 15, "half the Berries' rarity, rounded up")
check(gc.exp_points("MOOMOO_CHEESE", ["ORAN_BERRY"]) == 25 and gc.exp_points("GIGANTAMIX", ["STARF_BERRY", "STARF_BERRY"]) == 50,
      "6 x ingredient + Berries, at most 50")
check([gc.rating(s, 6) for s in (0, 2, 3, 5, 6)] == [0, 1, 2, 3, 4], "the taste ratings")

print("3) cooking at a Galar camp")
from src.pokemon.data import Pokemon
p = Pokemon(g.loader.fetch_specific(812), g.assets, size_mult=3.125); p.level = 30; p.current_hp = 1; p.status = "PAR"
p.pp = {"TACKLE": 0}
story.player_team = [p]
story.inventory.update({"SAUSAGES": 1, "PECHA_BERRY": 3})
from src.states.galar_camp import GalarCampState
here = g.current_state
c = GalarCampState(g, here)
g.change_state(c)
c.show_berries()
pl = g.current_state
check(type(pl).__name__ == "PickListState" and pl.title == "KEY INGREDIENT", "first, the key ingredient")
pl.pick("SAUSAGES")
for _ in range(2):
    g.current_state.pick("PECHA_BERRY")
g.current_state.pick("cook")
check(story.inventory.get("SAUSAGES", 0) == 0 and story.inventory.get("PECHA_BERRY") == 1 and c.phase == "COOK",
      "the ingredient and two Berries go in the pot")
for _k in range(3):   # (the three stages, each answered at once)
    c.ask()
    c.on_answer(c.options.index(c.answer))
c.dialogue_box.callback()   # (the last line said: the curry's ready)
check(c.result and c.result[0] == 10 and c.result[2] == 4, f"three quick stages: Sweet Sausage Curry, Charizard Class ({c.result})")
check(p.current_hp == p.get_max_hp() and not p.status, "everyone healed and cured")
check(gc.dex(story).get("10", {}).get("best") == c.result[2] and gc.dex(story)["10"]["with"] == 812, "into the Curry Dex, with your Pokemon")
c.show_menu()
c.show_dex()
check(type(g.current_state).__name__ == "PickListState" and "1 / 151" in g.current_state.title, f"the Curry Dex: 1 / 151 ({g.current_state.title})")
g.current_state.draw(); pygame.image.save(g.screen, "dev/checks/out/galar_g15_dex.png")
print(f"##### {len(fails)} failures")
