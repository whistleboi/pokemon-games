# Legends: Z-A's 26 new Megas in the shared data (11-30, card clean-main-kalos-za-mega-forms; needed by Kalos batch 14):
# forms, stats and stones (import_za_megas.py, 11-06), their own abilities and the battle pictures there are
# (za_mega_extras.py). Glue after harness_head.py:
#   bash dev/checks/run.sh za_megas
import json
from src.pokemon import abilities, forms, items as itemlib
from src.states import battle_abilities

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


ZA = [36, 71, 121, 149, 154, 160, 227, 478, 500, 530, 545, 560, 604, 609, 652, 655, 658, 668, 670, 687, 689, 691, 701,
      718, 780, 870]
NO_ABILITY = {718}   # (Mega Zygarde's ability: given nowhere yet)
ART = {36, 71, 121, 149, 154, 160, 227, 478}   # (Pokemon Orre 2.1.1's pictures; the rest show their species till art is found)
mf = json.load(open("assets/mega_forms.json", encoding="utf-8"))
keys = set(g.loader.area_data["GAME_CONFIG"]["KEY_ITEMS"])
abtab = abilities.table(g)

print("1) the 26 forms")
za = {int(k): e for k, v in mf.items() for e in v if e.get("source") == "Legends: Z-A"}
check(sorted(za) == ZA, f"mega_forms.json has Z-A's 26 Megas ({len(za)})")
for pid in ZA:
    e = za.get(pid, {})
    st = e.get("stats") or {}
    ok = (e.get("form") == "mega" and e.get("types") and len(st) == 6 and all(isinstance(v, int) for v in st.values())
          and e.get("item") in keys and itemlib.describe(e["item"]).startswith("A Mega Stone."))
    check(ok, f"{e.get('name')}: {'/'.join(e.get('types') or [])}, {sum(st.values())} total, its stone {e.get('item')} "
              f"in the Bag with its text")
check(za[121]["stats"]["ATTACK"] == 100 and za[121]["ability"] == "HUGEPOWER",
      "Mega Starmie: Attack 100 with Huge Power (Z-A has no abilities, so it shows 140 there)")

print("2) their abilities")
for pid in ZA:
    if pid in NO_ABILITY:
        check("ability" not in za[pid], f"{za[pid]['name']}: no ability until a source gives one")
        continue
    ab = za[pid].get("ability")
    check(ab in abtab, f"{za[pid]['name']}: {abtab.get(ab, {}).get('name')}")
check({"DRAGONIZE", "FIREMANE"} <= battle_abilities.IMPLEMENTED, "Dragonize and Fire Mane work in battle")
mon = mk(160)
before = abilities.ability(g, mon)
forms.apply_form(g.assets, mon, za[160])
during = abilities.ability(g, mon)
forms.revert_form(mon)
check(during == "DRAGONIZE" and abilities.ability(g, mon) == before,
      f"Mega Evolving switches the ability ({before} -> {during} -> {abilities.ability(g, mon)})")

print("3) battle pictures")
base = g.assets.mega_sprites_dir
for pid in sorted(ART):
    n = f"{pid}_mega.png"
    have = [os.path.isfile(os.path.join(base, *p, n)) for p in ((), ("shiny",), ("back",), ("back", "shiny"))]
    check(all(have), f"{za[pid]['name']}: front, back and shiny ({have})")

print(f"##### {fails} failures")
