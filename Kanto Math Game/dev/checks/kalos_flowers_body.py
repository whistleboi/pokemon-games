# Flabebe, Floette and Florges in their flower colours (Jordan 12-01: "Add the floette colors";
# dev/builders/import_flower_forms.py): X's flower patches give their colour, each colour has its own art and walking
# sheet, and evolves into its own colour.
#   bash dev/checks/run.sh kalos_flowers
import os
import random
from src.world import wild_tables
from src.pokemon import evolution
from src.states.overworld.dungeon import follower_names

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


fm = g.loader.area_data.get("FORM_MAP", {})
COLOURS = ("yellow", "orange", "blue", "white")
ids = {(int(v["id"]), v["form"]): int(k) for k, v in fm.items() if int(v.get("id", 0)) in (669, 670, 671) and v.get("form") in COLOURS}
check(len(ids) == 12, f"12 colour forms in FORM_MAP ({len(ids)})")

print("1) the flower patches give their colour (X: red / yellow on Route 4, yellow / purple on Route 7)")
sp = g.loader.area_data["STORY_PROGRESSION"]
for area, kind, want in (("KALOS_ROUTE_4", "yellow", 6017), ("KALOS_ROUTE_7", "purple", 6019), ("KALOS_ROUTE_4", "red", 669)):
    got = {wild_tables.pick(sp[area], kind, random.Random(i))[0] for i in range(400)}
    check(want in got and (want == 669 or 669 not in got), f"{area} {kind} flowers: {sorted(got)}")

print("2) each colour's own art, name and walking sheet")
for (sid, colour), fid in sorted(ids.items()):
    raw = g.loader._fetch_raw(id_pool=[fid], area_data=sp["KALOS_ROUTE_4"])
    p = Pokemon(raw, g.assets, size_mult=3.125)
    names = follower_names(g, p)
    sheet = "%d_%s" % (sid, colour)
    check(str(getattr(p, "form", "")) == colour
          and os.path.isfile("assets/graphics/sprites/pokemon/%d.png" % fid) and sheet in names
          and os.path.isfile("assets/graphics/dungeon/followers/%s.png" % sheet),
          f"{fid}: {p.display_name} (form {getattr(p, 'form', None)}), sheet {names[:2]}")

print("3) a colour evolves into its own colour (a Kalos game: its species are Kalos's - and Lumiose City's 1-870 dex no longer claims them)")
story.visited_region_set.add("KALOS")
check(evolution.native_region(g, 670) == "KALOS" and evolution.native_region(g, 722) == "ALOLA", "home regions by the narrowest dex range")
for fid, into in ((6017, ("FLOETTE_YELLOW", 670)), (6023, ("FLORGES_BLUE", 671))):
    raw = g.loader._fetch_raw(id_pool=[fid], area_data=sp["KALOS_ROUTE_4"])
    p = Pokemon(raw, g.assets, size_mult=3.125)
    opts = evolution.evolution_options(g, p)
    check(any(e == into[0] and t == into[1] for e, t, _r in opts), f"{raw.get('name')} -> {[e for e, _t, _r in opts]}")
check(g.assets.get_pokemon_image(670, "yellow", False, placeholder=False) is not None, "a yellow Floette (evolved, form 'yellow') has its picture")

print(f"##### {len(fails)} failures")
