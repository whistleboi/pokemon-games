# Hisui batch 9, Jubilife's systems (12-02, Jordan's answers to questions 11-16): src/world/hisui_village.py - Simona's
# Trading Post (Merit Points for Pokemon given away, its shelf), Marie's Pastures (storage), Lucille's Shiny Charm (a
# complete Hisui Pokedex); the Clothier and Hairdresser rooms; every camp's supplies; the Miss Fortune sisters' daily
# ambushes after the credits. Glue after harness_head.py:  bash dev/checks/run.sh hisui_village
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
from src.world import hisui_village as hv
from src.pokemon.data import Pokemon


def opts(m, text):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == text]


class _S:
    pass


st = _S(); st.game = g
heard = []

print("1) Simona's Trading Post: Merit Points for Pokemon given away")
for _f in ("received_starter_hisui", "hi_joined"):
    flags[_f] = True
story.get_current_region = lambda: "HISUI"
st = town("HISUI_JUBILIFE", (40, 30))
raw = g.loader.fetch_specific(399, "normal")
extra = Pokemon(raw, g.assets); extra.level = 23
story.player_team.append(extra)
n0, mp0 = len([p for p in story.player_team if p]), hv.points(story)
hv.event(st, {"trade_give": True}, ["Simona: Which one?"], heard.extend)
settle(20)
pm = g.current_state
check(type(pm).__name__ == "PokemonPartyMenuState", f"the party to pick from ({type(pm).__name__})")
pm.on_select(len(story.player_team) - 1)
settle(10)
check(len([p for p in story.player_team if p]) == n0 - 1 and hv.points(story) == mp0 + hv.merit(extra) == mp0 + 50 + 10 * (extra.level // 5),
      f"given away: {hv.merit(extra)} Merit Points ({hv.points(story)})")
heard.clear()
hv.event(st, {"trade_give": True}, [], heard.extend)
check(any("only partner" in l for l in heard), "never your last Pokemon")
flags[hv.MP] = 1005
hv.event(st, {"trade_shop": True}, [], heard.extend)
settle(20)
pk = g.current_state
check(type(pk).__name__ == "PickListState" and [v for _l, v in pk.choices][:2] == ["POKE_BALLS", "RARE_CANDY"],
      "the shelf (PLA's: Poke Balls first), Merit Points marked")
rc = story.inventory.get("RARE_CANDY", 0)
pk.done("RARE_CANDY"); settle(10)
check(story.inventory.get("RARE_CANDY", 0) == rc + 1 and hv.points(story) == 5, "a Rare Candy for 1,000 Merit Points (PLA's price)")
hv.event(st, {"trade_shop": True}, [], heard.extend); settle(10)
lc = story.inventory.get("LINKING_CORD", 0)
g.current_state.done("LINKING_CORD"); settle(10)
check(hv.points(story) == 5 and story.inventory.get("LINKING_CORD", 0) == lc, "not enough points: nothing traded")

print("2) Marie's Pastures, Lucille's charm")
st = town("HISUI_JUBILIFE", (40, 30))
hv.event(st, {"pastures": True}, [], heard.extend); settle(30)
check(type(g.current_state).__name__ == "PCState", f"the Pastures: your storage ({type(g.current_state).__name__})")
heard.clear()
st = town("HISUI_JUBILIFE", (40, 30))
hv.event(st, {"charm": True}, [], heard.extend)
check(not story.inventory.get("SHINY_CHARM") and any("Fill your Pokedex" in l for l in heard), "no charm before the Pokedex is done")
dex = g.data.data.setdefault("pokedex", {})
saved = dict(dex)
from src.world import hisui_story as _hs
for i in story.get_region_start("HISUI")["dex_list"]:
    dex[str(i)] = {"id": i, "caught": True}
hv.event(st, {"charm": True}, [], heard.extend)
check(story.inventory.get("SHINY_CHARM") == 1, "the Shiny Charm for a complete Hisui Pokedex")
dex.clear(); dex.update(saved)

print("3) on the maps")
jub = _tm["HISUI_JUBILIFE"]
check({"clothier", "hairdresser"} <= set(jub["rooms"]) and opts(jub["rooms"]["clothier"], "Anthe"),
      "the Clothier and the Hairdresser: rooms with their keepers")
check(bool(opts(jub, "Simona")) and bool(opts(jub, "Marie")) and bool(opts(jub, "Lucille")), "Simona, Marie and Lucille in the village")
camps = [k for k, m in _tm.items() if k in g.loader.area_data["STORY_PROGRESSION"]
         and g.loader.area_data["STORY_PROGRESSION"][k].get("region") == "HISUI"
         and {o.get("action") for o in m["people"] if isinstance(o, dict)} >= {"HEAL", "SHOP"}]   # (each on its own tile: a
check(len(camps) >= 10, f"every camp sells supplies, a shopkeeper beside the healer ({len(camps)})")   #  shared spot shows only the first; 12-02)
amb = [(k, c["text"]) for k, m in _tm.items() for o in m.get("people", []) for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and str((c.get("event") or {}).get("flag", "")).startswith("hi_ambush_")]
check(len(amb) >= 12 and all(c in ("Coin", "Charm", "Clover") for _k, c in amb),
      f"the Miss Fortune sisters' ambushes ({len(amb)}, once a day each after the credits)")

print("4) what hisui-2's requests lean on")
_sp = g.loader.area_data["STORY_PROGRESSION"]
ex = _sp["HISUI_JUBILIFE"].get("extra_stock") or []
check({"MUSHROOM_CAKE", "BEAN_CAKE", "STICKY_GLOB", "STEALTH_SPRAY"} <= {e["item"] for e in ex}
      and [e["condition"] for e in ex if e.get("condition") and not e["item"].endswith("_BALL")] == ["hi_store_wares_%d" % i for i in range(1, 5)],
      "PLA's crafted goods sold in Jubilife; Choy's new wares by hi_store_wares_1..4")
from src.pokemon import items as _it
check(all(0 < _it.price(k) < 1000 for k in ("MUSHROOM_CAKE", "BEAN_CAKE", "STICKY_GLOB")), "priced like the Mart's own")
cl = opts(jub["rooms"]["clothier"], "Anthe")
check(any("not:hi_clothier_open" in c["condition"] for c in cl) and any("hi_clothier_open" in c["condition"] for c in cl),
      "the Clothier opens with hi_clothier_open (the Hairdresser with hi_hairdresser_open)")
farm = [c for c in opts(jub, "Colza") if (c.get("event") or {}).get("daily")]
check(len(farm) == 3 and [c["condition"][0] for c in farm] == ["hi_farm_1", "hi_farm_2", "hi_farm_3"],
      "the Farm: Colza's harvest once a day, more with each plot (hi_farm_1..3)")
from src.minigames import balloon_race as _br
ult = [c for o in _tm["MOONVIEW_ARENA"]["people"] for c in (o if isinstance(o, list) else [o])
       if (c.get("event") or {}).get("course") == "ultimate"]
check(_br.COURSES["ultimate"][1] == 40 and ult and ult[0]["condition"] == ["hi_balloon_ha_area04"],
      "the Ultimate Balloon Race: 40 balloons, after Moonview's own (prize flag hi_balloon_ultimate)")
print(f"##### {len(fails)} failures")
