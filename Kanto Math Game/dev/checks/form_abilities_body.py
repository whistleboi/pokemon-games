# ---- Regional forms' own abilities (12-15, Systems 2; found by Paldea): a form kept as its base id + a form name
#      (a Hisuian Typhlosion saved as 157 "hisuian") takes that form's own species_data entry (Frisk), not the base
#      species' (Flash Fire) - in battle, on the Pokedex page, with the Capsule / Patch, and after a reload.
#   bash dev/checks/run.sh form_abilities

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.pokemon import abilities as ab
from src.pokemon import items as itemlib
from src.pokemon.data import Pokemon

L = g.loader
S = ab.species_table(g)
FM = L.area_data.get("FORM_MAP", {})


def build(pid, form, slot):
    p = Pokemon(L.fetch_specific(pid, form=form, is_shiny=False), g.assets, size_mult=2.5)
    p.ability_slot = slot
    return p


def reload(p):
    return story._load_pokemon(story._pokemon_record(p), L)


print("1) Hisuian Typhlosion, kept as 157 'hisuian': Blaze / Frisk, before and after a reload")
p = build(157, "hisuian", 2)
check(ab.ability(g, p) == "FRISK", f"hidden ability is Frisk (got {ab.ability(g, p)})")
check(ab.is_hidden(g, p), "it counts as its hidden ability")
q = reload(p)
check(q.id == 157 and q.form == "hisuian" and ab.ability(g, q) == "FRISK", f"reloaded: still Frisk (got {q.id} {q.form} {ab.ability(g, q)})")
check(ab.choices(g, 157, "hisuian") == (["BLAZE"], "FRISK"), "the Pokedex page lists Blaze / Frisk")
p0 = build(157, "normal", 2)
check(ab.ability(g, p0) == "FLASHFIRE", f"a Johto Typhlosion keeps Flash Fire (got {ab.ability(g, p0)})")

print("2) Every regional form with its own entry, built as base id + form name, slots 0 / 1 / 2, reloaded")
bad, n = [], 0
for fid, m in FM.items():
    if m.get("form") not in ("alolan", "galarian", "hisuian", "paldean") or fid not in S:
        continue
    base, form = int(m["id"]), m["form"]
    if base == 128 or base == 555:   # (Paldean Tauros' three breeds share one set; Darmanitan's Zen has its own id)
        continue
    e = S[fid]
    for slot in (0, 1, 2):
        want = ab.key_for(g, int(fid), slot)
        try:
            p = build(base, form, slot)
            got, back = ab.ability(g, p), ab.ability(g, reload(p))
        except Exception as ex:
            got = back = f"ERR {ex}"
        n += 1
        if got != want or back != want:
            bad.append(f"{m.get('name')} slot {slot}: {got}/{back} != {want}")
check(not bad and n > 100, f"{n} form-slot cases match their own entry" + (f"; {bad[:4]}" if bad else ""))

print("3) Paldean Tauros (any breed) and Hisuian Basculin")
for form in ("paldean_combat", "paldean_aqua", "paldean_blaze"):
    p = build(128, form, 0)
    check(ab.ability(g, p) == "INTIMIDATE", f"Tauros {form}: Intimidate (got {ab.ability(g, p)})")
check(S.get("2059", {}).get("abilities") == ["RATTLED", "ADAPTABILITY"] and S["2059"].get("hidden") == "MOLDBREAKER",
      "Hisuian Basculin has Rattled / Adaptability / Mold Breaker")
p = build(550, "hisuian", 0)
check(ab.ability(g, p) == "RATTLED", f"a Hisuian Basculin built as 550 'hisuian': Rattled (got {ab.ability(g, p)})")
check(ab.key_for(g, 2008, 2) == "SANDFORCE" and ab.key_for(g, 2017, 2) == "HARVEST",
      "Alolan Diglett's hidden is Sand Force, Alolan Exeggutor's Harvest")

print("4) Capsule and Patch go by the form's set")
p = build(157, "hisuian", 0)
ok, line = itemlib.use_ability_item(g, p, "ABILITY_PATCH")
check(ok and ab.ability(g, p) == "FRISK", f"the Patch gives Frisk ({line})")
p = build(52, "galarian", 0)
ok, line = itemlib.use_ability_item(g, p, "ABILITY_CAPSULE")
check(ok and ab.ability(g, p) == "TOUGHCLAWS", f"a Capsule on Galarian Meowth: Tough Claws ({line})")

print("5) Forms with no entry of their own keep the base species' set (Blue-Striped Basculin has its own: Rock Head)")
p = build(550, "blue_striped", 0)
check(ab.ability(g, p) == "ROCKHEAD", f"Blue-Striped Basculin: Rock Head (got {ab.ability(g, p)})")
for pid, form in ((25, "rock_star"), (676, "heart")):
    try:
        p = build(pid, form, 0)
        check(ab.ability(g, p) == ab.key_for(g, pid, 0), f"{pid} {form}: {ab.ability(g, p)}")
    except Exception as ex:
        check(False, f"{pid} {form}: {ex}")

print()
print(f"##### {len(fails)} failures")
