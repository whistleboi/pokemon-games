# Kalos canon gap G8 (12-15, ROADMAP_KALOS "Canon gaps", the hub's go): X's boutiques and Coiffure Clips - whole-outfit
# recolours of Calem's and Serena's sheets (the Sprites lane's, ddc8ca6ad) sold by town, changed into at any boutique;
# hair colours at the salon; what you wear is your walking sheet (story flag player_look, dungeon.player_sheet).
# src/world/kalos_outfits.py; builder dev/builders/town_maps/kalos.py "G8". Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g8
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.overworld.dungeon import player_sheet
from src.states.systems.pick_list import PickListState
from src.world import kalos_outfits as ko

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g8_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
story.money = 200000
flags.update({"received_starter_kalos": True, "kalos_version": "X"})


def opts(o):
    return o.get("any") if isinstance(o, dict) and "any" in o else o if isinstance(o, list) else [o]


def side(area, room, text):
    m = _tm[area]["rooms"][room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and str(c.get("text", "")).rstrip() == text for c in opts(o)):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def shop(area, room, text):
    st = town(area, side(area, room, text), room=room)
    said.clear(); talk(st, text); settle(60)
    return until(("PickListState",), 200)


def pick(pk, label_has):
    v = next((v for lab, v in pk.choices if label_has in lab), None)
    pk.pick(v); settle(80)
    return v


print("1) the sheets")
check(player_sheet(g, "calem") == "kx_calem.png" and player_sheet(g, "serena") == "kx_serena.png",
      f"Calem and Serena walk as themselves ({player_sheet(g, 'calem')}, {player_sheet(g, 'serena')})")
check(all(ko.has_sheet(g, c, o) for c in ("calem", "serena") for o in ("o1", "o2", "o3", "o4", "o5")), "five outfits each")
check(all(ko.has_sheet(g, c, None, h) for c in ("calem", "serena") for h in ("h1", "h2", "h3", "h4")), "four hair colours each")
for town_, want in ko.STOCK.items():
    check(ko.stocked(g, town_) == want, f"{town_}: stocks {want}")

print("2) Santalune's boutique: buy, wear")
m0 = story.money
pk = shop("SANTALUNE_CITY", "boutique", "Shop assistant")
check(isinstance(pk, PickListState) and any("CLASSIC RED" in lab for lab, _v in pk.choices), f"the shop's list ({getattr(pk, 'choices', None)})")
if isinstance(pk, PickListState):
    pick(pk, "CLASSIC RED")
check("o4" in ko.owned(story) and story.money == m0 - 12000, f"bought the Classic Red ({story.money - m0})")
check(player_sheet(g) == "kx_calem_o4.png" and ko.worn(story, "calem") == ("o4", None), f"wearing it ({player_sheet(g)})")
st = town("SANTALUNE_CITY", (10, 12)); settle(30)
img = st._player_img() if hasattr(st, "_player_img") else None
check(img is not None, "on the street in it")
shot("01_red")

print("3) Couture: the doorman, the dear one")
flags["xy_style"] = 0
pk = shop("LUMIOSE_PLAZAS_SOUTH", "couture", "Sales clerk")
check(isinstance(pk, PickListState) and any("MIDNIGHT BLACK" in lab for lab, _v in pk.choices), "Boutique Couture's black (past the doorman)")
if isinstance(pk, PickListState):
    pick(pk, "MIDNIGHT BLACK")
check("o1" in ko.owned(story) and player_sheet(g) == "kx_calem_o1.png" and flags.get("xy_style", 0) >= 10,
      f"the black, and style for it ({flags.get('xy_style')})")
barred = _tm["LUMIOSE_PLAZAS_SOUTH"]["rooms"]["couture"].get("barred") or []
check(barred and "style:100" in json.dumps(barred), "the doorman still bars the unstylish")

print("4) changing, the salon")
pk = shop("CYLLAGE_CITY", "boutique", "Shop assistant")
if isinstance(pk, PickListState):
    check(any("WEAR CLASSIC RED" in lab for lab, _v in pk.choices) and any("YOUR OWN" in lab for lab, _v in pk.choices),
          "any boutique: change into what you own, or your own clothes")
    pick(pk, "YOUR OWN")
check(player_sheet(g) == "kx_calem.png", f"your own clothes back ({player_sheet(g)})")
m0 = story.money
pk = shop("LUMIOSE_SOUTH_WEST", "salon", "Stylist")
check(isinstance(pk, PickListState) and any("BLONDE" in lab for lab, _v in pk.choices), f"Coiffure Clips: Calem's colours ({getattr(pk, 'choices', None)})")
if isinstance(pk, PickListState):
    pick(pk, "BLONDE")
check(player_sheet(g) == "kx_calem_h1.png" and story.money == m0 - ko.HAIR_PRICE, f"blonde ({player_sheet(g)})")
shot("02_blonde")
ko.wear(g, "o4", "h1")
check(player_sheet(g) in ("kx_calem_o4_h1.png", "kx_calem_o4.png"), f"an outfit and a colour: both if there's a sheet, else the outfit ({player_sheet(g)})")

print("5) Serena")
g.player_character = "serena"
check(player_sheet(g) == "kx_serena.png", "Serena's own sheet (Calem's look is his)")
pk = shop("LUMIOSE_SOUTH_WEST", "salon", "Stylist")
check(isinstance(pk, PickListState) and any("DARK BROWN" in lab for lab, _v in pk.choices) and not any("BLONDE" in lab for lab, _v in pk.choices),
      "her own colours (blonde is hers already)")
if isinstance(pk, PickListState):
    pk.pick(None); settle(40)
g.player_character = "calem"

print(f"##### {len(fails)} failures")
