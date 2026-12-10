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
mf = json.load(open("assets/data/mega_forms.json", encoding="utf-8"))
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

print("4) the new abilities in battle (11-30, as Bulbapedia has them)")
import random   # noqa: E402
g.data.save = lambda *a, **k: None


def fresh(me=4, foe=19, lv=30):
    b = battle("KANTO_ROUTE_1", me, foe)
    b.player_pokemon.level = b.opponent_pokemon.level = lv
    b.player_hp = b.player_max_hp = b.player_pokemon.get_max_hp()
    b.opponent_hp = b.opp_max_hp = b.opponent_pokemon.get_max_hp()
    return b


def use(b, name, foe=False):
    me, them = (b.opponent_pokemon, b.player_pokemon) if foe else (b.player_pokemon, b.opponent_pokemon)
    return b._use_move(me, them, name, "ME", "FOE", b.player_max_hp if foe else b.opp_max_hp,
                       b.player_hp if foe else b.opponent_hp)


def give(b, mon, key):
    b.vol(mon)["ability"] = key


def avg(setup, move="TACKLE", n=40):
    random.seed(7)
    total = 0
    for _ in range(n):
        b = fresh()
        setup(b)
        total += use(b, move)[0]
    return total / n


check(not {"MAGICBOUNCE", "INNARDSOUT", "MEGASOL", "STALWART", "PIERCINGDRILL", "EELEVATE", "INFILTRATOR", "PROTEAN",
           "FAIRYAURA"} - battle_abilities.IMPLEMENTED, "all nine are listed as working")
b = fresh()
give(b, b.opponent_pokemon, "MAGICBOUNCE")
_, lines, _ = use(b, "GROWL")
check(b.stages(b.player_pokemon)["ATTACK"] == -1 and b.stages(b.opponent_pokemon)["ATTACK"] == 0
      and any("bounced" in ln for ln in lines), f"Magic Bounce sends Growl back ({lines[-2:]})")
b = fresh()
b.player_pokemon.level = 100
give(b, b.opponent_pokemon, "INNARDSOUT")
b.opponent_hp = 11
dmg, lines, _ = use(b, "TACKLE")
check(dmg >= 11 and b.player_hp == b.player_max_hp - 11 and any("Innards Out" in ln for ln in lines),
      f"Innards Out: knocked out, it hits back for the 11 HP it had ({b.player_max_hp - b.player_hp})")
b = fresh()
b.weather = "RAIN"
give(b, b.player_pokemon, "MEGASOL")
check(b.move_weather(b.player_pokemon) == "SUN" and b.mv_skips_charge(b.player_pokemon, "SOLAR-BEAM")
      and b.move_weather(b.opponent_pokemon) == "RAIN", "Mega Sol: its moves see harsh sunlight (Solar Beam at once), even in rain")
rain = avg(lambda b: setattr(b, "weather", "RAIN"), "EMBER")
sol = avg(lambda b: (setattr(b, "weather", "RAIN"), give(b, b.player_pokemon, "MEGASOL")), "EMBER")
check(sol > rain * 2.5, f"Mega Sol's Ember in the rain: x1.5, not x0.5 ({rain:.1f} -> {sol:.1f})")
b = fresh()
b.vol(b.opponent_pokemon)["substitute"] = 50
give(b, b.player_pokemon, "STALWART")
dmg, _, _ = use(b, "TACKLE")
check(dmg > 0 and b.vol(b.opponent_pokemon).get("substitute") == 50, "Stalwart hits past a substitute (Champions 1.3.0)")
b = fresh()
b.is_doubles = True
b.vol(b.opponent_pokemon)["center_of_attention"] = True
give(b, b.player_pokemon, "STALWART")
check(b.redirect_target(b.player_pokemon, "FOE2", {"target": "selected-pokemon"}) == "FOE2",
      "Stalwart ignores Follow Me's pull")
b.is_doubles = False
plain = avg(lambda b: None)
drilled = avg(lambda b: (b.vol(b.opponent_pokemon).__setitem__("protected", "PROTECT"), give(b, b.player_pokemon, "PIERCINGDRILL")))
b = fresh()
b.vol(b.opponent_pokemon)["protected"] = "PROTECT"
blocked, _, _ = use(b, "TACKLE")
check(blocked == 0 and 0.15 * plain < drilled < 0.35 * plain,
      f"Piercing Drill: a contact move through Protect for a quarter ({plain:.1f} -> {drilled:.1f}; without it {blocked})")
b = fresh()
give(b, b.opponent_pokemon, "EELEVATE")
dmg, lines, _ = use(b, "MUD-SLAP")
check(dmg == 0 and not b.grounded(b.opponent_pokemon), "Eelevate: off the ground, Ground moves miss it")
b = fresh()
b.player_pokemon.level = 100
give(b, b.player_pokemon, "EELEVATE")
b.opponent_hp = 1
_, lines, _ = use(b, "TACKLE")
check(any(v == 1 for v in b.stages(b.player_pokemon).values()) and any("Eelevate" in ln for ln in lines),
      "and a knock-out raises its highest stat")
walled = avg(lambda b: b.side(b.opponent_pokemon).__setitem__("reflect", 5))
infil = avg(lambda b: (b.side(b.opponent_pokemon).__setitem__("reflect", 5), give(b, b.player_pokemon, "INFILTRATOR")))
check(infil > walled * 1.7, f"Infiltrator ignores Reflect ({walled:.1f} -> {infil:.1f})")
b = fresh()
b.vol(b.opponent_pokemon)["substitute"] = 50
give(b, b.player_pokemon, "INFILTRATOR")
use(b, "GROWL")
check(b.stages(b.opponent_pokemon)["ATTACK"] == -1, "and goes past a substitute")
b = fresh()
give(b, b.player_pokemon, "PROTEAN")
_, lines, _ = use(b, "TACKLE")
t1 = list(b.player_pokemon.types)
use(b, "EMBER")
check(t1 == ["NORMAL"] and b.player_pokemon.types == ["NORMAL"] and any("Protean" in ln for ln in lines),
      f"Protean: the move's type, once each time it comes in (Gen IX) ({t1} -> {b.player_pokemon.types})")
b = fresh()
d = {"type": "FAIRY", "power": 40, "category": "SPECIAL"}
base_m = b.ability_power_mult(b.player_pokemon, b.opponent_pokemon, "FAIRY-WIND", d)
give(b, b.opponent_pokemon, "FAIRYAURA")
aura = b.ability_power_mult(b.player_pokemon, b.opponent_pokemon, "FAIRY-WIND", d)
give(b, b.player_pokemon, "AURABREAK")
broke = b.ability_power_mult(b.player_pokemon, b.opponent_pokemon, "FAIRY-WIND", d)
check(abs(aura / base_m - 5448 / 4096) < 1e-6 and abs(broke / base_m - 0.75) < 1e-6,
      f"Fairy Aura: every Fairy move x1.33 (Aura Break: x0.75) ({aura / base_m:.3f}, {broke / base_m:.3f})")

print(f"##### {fails} failures")
