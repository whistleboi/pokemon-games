# Natures (12-13, Jordan: "have systems make a natures patch"): every Pokemon has one of the games' 25 natures with their
# stat effects (src/pokemon/natures.py), shown on the summary, saved, and rolled into a save's Pokemon that had none.
#   bash dev/checks/run.sh natures
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import random
from src.pokemon import natures, items as itemlib, variants, breeding
from src.pokemon.data import Pokemon

print("1) the games' 25 natures")
check(len(natures.NATURES) == 25 and len(set(natures.NATURES)) == 25, "25 natures")
check(set(natures.NEUTRAL) == {"HARDY", "DOCILE", "SERIOUS", "BASHFUL", "QUIRKY"}, f"five even ones {natures.NEUTRAL}")
canon = {"ADAMANT": ("ATTACK", "SPATK"), "TIMID": ("SPEED", "ATTACK"), "BOLD": ("DEFENSE", "ATTACK"),
         "MODEST": ("SPATK", "ATTACK"), "JOLLY": ("SPEED", "SPATK"), "CALM": ("SPDEF", "ATTACK"), "BRAVE": ("ATTACK", "SPEED"),
         "LAX": ("DEFENSE", "SPDEF"), "NAIVE": ("SPEED", "SPDEF"), "SASSY": ("SPDEF", "SPEED"), "QUIET": ("SPATK", "SPEED")}
bad = {n: natures.stats_of(n) for n, want in canon.items() if natures.stats_of(n) != want}
check(not bad, f"each raises and lowers its games' stats {bad}")
bad = [n for n, pair in itemlib.NATURE_STATS.items() if natures.stats_of(n) != pair]
check(not bad, f"the Mints' table agrees {bad}")
check(natures.norm("adamant") == "ADAMANT" and natures.norm("Nope") is None, "names in any case")

print("2) every new Pokemon has one, with nothing more drawn from random")
mons = [mk(pid) for pid in (1, 4, 7, 25, 133, 150, 252, 387, 495, 650, 722, 810, 906)]
check(all(natures.norm(m.__dict__.get("nature")) for m in mons), "a nature on each")
random.seed(42); random.random(); want = random.random()
random.seed(42); random.random()
for i in range(500):
    natures.roll(i, {"HP": i % 32})
check(random.random() == want, "rolling a nature draws nothing from random")
seen = {natures.roll(pid, {k: random.randint(0, 31) for k in Pokemon.IV_KEYS}) for pid in range(1, 400)}
check(len(seen) == 25, f"all 25 turn up ({len(seen)})")
p = mons[3]
check(natures.roll(p.id, p.ivs) == natures.roll(p.id, dict(p.ivs)), "the same genes, the same nature")

print("3) the stat effect: x1.1 up, x0.9 down, HP never")
p = mk(25); p.level = 50; p.mint = None
p.nature = "HARDY"
even = {k: p.stat_value(k) for k in ("ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
hp = p.get_max_hp()
p.nature = "ADAMANT"
check(p.stat_value("ATTACK") == int(even["ATTACK"] * 1.1) and p.stat_value("SPATK") == int(even["SPATK"] * 0.9)
      and p.stat_value("SPEED") == even["SPEED"] and p.get_max_hp() == hp,
      f"Adamant: Atk {even['ATTACK']}->{p.stat_value('ATTACK')}, SpA {even['SPATK']}->{p.stat_value('SPATK')}, HP same")
p.nature = "TIMID"
check(p.stat_value("SPEED") == int(even["SPEED"] * 1.1) and p.stat_value("ATTACK") == int(even["ATTACK"] * 0.9), "Timid: Speed up, Attack down")
check(p.stat_value("SPECIAL-ATTACK") == p.stat_value("SPATK"), "the long stat names too")

print("4) a Mint changes the stats, not the nature")
p.nature = "ADAMANT"
ok, line = itemlib.use_more(g, p, "JOLLY_MINT")
check(ok and p.nature == "ADAMANT" and p.stat_value("SPEED") == int(even["SPEED"] * 1.1) and p.stat_value("ATTACK") == even["ATTACK"],
      f"Jolly Mint on an Adamant one: grows as Jolly, still Adamant {line!r}")
check(natures.label(p) == "Adamant (Jolly Mint)", f"the summary says so: {natures.label(p)!r}")
check(not itemlib.use_more(g, p, "JOLLY_MINT")[0], "the same Mint again: no effect")
ok, _ = itemlib.use_more(g, p, "SERIOUS_MINT")
check(ok and all(p.stat_value(k) == v for k, v in even.items()), "Serious Mint: even stats")
p.mint = None; p.nature = "TIMID"
check(not itemlib.use_more(g, p, "TIMID_MINT")[0], "its own nature's Mint: no effect")

print("5) saved, and rolled into an older save's Pokemon")
p = mk(133); p.nature = "BRAVE"
rec = story._pokemon_record(p)
check(rec.get("nature") == "BRAVE", "the record keeps it")
back = story._load_pokemon(dict(rec), g.loader)
check(back.nature == "BRAVE", "it loads back")
old = dict(rec); old.pop("nature")
one, two = story._load_pokemon(dict(old), g.loader), story._load_pokemon(dict(old), g.loader)
check(natures.norm(one.nature) and one.nature == two.nature == natures.roll(133, one.ivs),
      f"no nature in the save: one from its genes, the same each load ({one.nature})")
check(story._pokemon_record(one)["nature"] == one.nature, "and kept from the next save on")
q = mk(25); q.__dict__.pop("nature", None)
check(natures.of(q) in natures.NATURES and q.nature == natures.of(q), "an old object without one gets one")

print("6) evolution, Shedinja, Eggs, Toxtricity, trainers")
src = open("src/states/systems/evolution_scene.py", encoding="utf-8").read()
import re as _re
_kept = _re.search(r'for attr in \(("level".*?)\):', src, _re.S)
check(_kept and '"nature"' in _kept.group(1) and '("ivs", "caught_region", "nature")' in src, "evolving (and Shedinja) keep the nature")
a, b = mk(133), mk(133)
a.gender, b.gender = "F", "M"
a.nature, b.nature = "MODEST", "JOLLY"
a.held_item, b.held_item = "EVERSTONE", None
egg = breeding.make_egg(g, a, b, rng=random.Random(3))
check(egg.nature == "MODEST", f"an Everstone parent passes its nature ({egg.nature})")
a.held_item = None
egg = breeding.make_egg(g, a, b, rng=random.Random(3))
check(egg.nature == natures.roll(egg.id, egg.ivs), "else its own, from its genes")
check(variants.pick(849, nature="TIMID") == variants.LOW_KEY and variants.pick(849, nature="ADAMANT") is None,
      "Toxtricity: Low Key from a Timid Toxel, Amped from an Adamant one")
from src.pokemon import forms
t = [mk(25), mk(1)]
forms.mark_trainer_team(t, {"team_natures": ["adamant", None]})
check(t[0].nature == "ADAMANT" and not t[0].mint, f"a trainer set's nature is its nature ({t[0].nature}, mint {t[0].mint})")

print("7) the summary shows it")
from src.ui import theme
from src.states.systems import PokemonDetailState
said = []
real = theme.shadow_text
def spy(screen, text, *a, **k):
    said.append((str(text), k.get("color")))
    return real(screen, text, *a, **k)
theme.shadow_text = spy
try:
    p = mk(25); p.nature = "ADAMANT"; p.mint = None
    story.player_team = [p]
    sm = PokemonDetailState(g, p, g.current_state); g.change_state(sm)
    sm.show_tab("INFO"); sm.draw()
    texts = [t for t, _ in said]
    check("Nature" in texts and "Adamant" in texts, "INFO: a Nature row")
    said.clear(); sm.show_tab("STATS"); sm.draw()
    tint = dict(said)
    check(tint.get("Attack +") and tint.get("Sp. Atk -") and tint["Attack +"] != tint["Sp. Atk -"],
          "STATS: the raised stat and the lowered one marked in their colours")
finally:
    theme.shadow_text = real

print(f"##### {fails} failures")
