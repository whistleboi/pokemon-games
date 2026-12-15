# ---- Hyper Training, every region (12-14, Jordan via the hub): Bottle Caps work only traded to a Hyper Training master,
#      never from the Bag. src/world/hyper_training.py (a rule per region: who, words, the level); Alola's Mr. Hyper runs
#      through it; one trainer in each closed region's battle lobby (dev/builders/place_hyper_trainers.py).
#   bash dev/checks/run.sh hyper_training
import copy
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
from src.pokemon.data import Pokemon
from src.pokemon import items as itemlib
from src.world import hyper_training as ht, alola_gaps
from src.states.systems import bag as baglib
flags = story.story_flags
flags["unova_version"] = "BLACK_2"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_figs = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


def mon(pid, lv, **kw):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets)
    p.level = lv
    for k, v in kw.items():
        setattr(p, k, v)
    p.current_hp = p.get_max_hp()
    return p


def pick(value, n=200):
    st = until(["PickListState"], n)
    if type(st).__name__ != "PickListState":
        return False
    st.pick(value)
    settle(60)
    return True


LOW = {"HP": 3, "ATTACK": 5, "DEFENSE": 31, "SPATK": 7, "SPDEF": 9, "SPEED": 11}

print("1) The Bag: caps are items, but can't be used from it")
p = mon(25, 100, ivs=dict(LOW))
check(itemlib.known("BOTTLE_CAP") and itemlib.known("GOLD_BOTTLE_CAP"), "both caps are still items")
ok, line = itemlib.use_more(g, p, "BOTTLE_CAP")
check(not ok and p.ivs == LOW and "Hyper Training" in line, f"a Bottle Cap from the Bag: nothing ({line})")
check(not itemlib.use_more(g, p, "GOLD_BOTTLE_CAP")[0] and p.ivs == LOW, "  - nor a Gold Bottle Cap")
_src = open("src/states/systems/bag.py", encoding="utf-8").read()
check(_src.count("not in itemlib.CAPS") == 3, "the Bag offers neither cap a Pokemon (its three item checks)")
check("Hyper Training" in itemlib.MORE_ITEMS["BOTTLE_CAP"]["text"], "the caps' Bag text says where they work")

print("2) The shared rule: the level by game, the trade")
check(ht.rule("ALOLA")["level"] == 100 and ht.rule("PALDEA")["level"] == 50 and ht.rule("SINNOH")["who"] == "Veteran",
      "Lv. 100 (Sun / Moon to Brilliant Diamond), Lv. 50 (Scarlet / Violet); Brilliant Diamond's Veteran")
check(not ht.can_train(mon(25, 99, ivs=dict(LOW)), 100) and ht.can_train(p, 100), "below the level: no training")
story.inventory["BOTTLE_CAP"] = 1
ht.train(story, p, "SPEED")
check(p.ivs["SPEED"] == 31 and p.ivs["HP"] == 3 and "BOTTLE_CAP" not in story.inventory, "a Bottle Cap: one stat to the top, used up")
story.inventory["GOLD_BOTTLE_CAP"] = 1
ht.train(story, p, "ALL")
check(set(p.ivs.values()) == {31} and not ht.can_train(p, 100), "a Gold Bottle Cap: every stat; nothing left to train")
check("hyper_training" in open("src/world/alola_gaps.py", encoding="utf-8").read(), "Alola's Mr. Hyper runs through it")

print("3) The six closed regions: a trainer in each battle lobby, after the title")
from importlib import util as _u
_spec = _u.spec_from_file_location("pht", "dev/builders/place_hyper_trainers.py"); pht = _u.module_from_spec(_spec); _spec.loader.exec_module(pht)
for key, room, floor, _n, region, champ, sheet in pht.PLACES:
    part = pht._part(_tm, key, room, floor)
    ns = sorted((y, x) for y, r in enumerate(part["art"]) for x, c in enumerate(r) if c == "N")
    got = [(t, o) for t, o in zip(ns, part["people"]) if any(isinstance(c, dict) and c.get(pht.MARK) for c in pht._opts(o))]
    o = pht._opts(got[0][1]) if len(got) == 1 else []
    train_opt = next((c for c in o if (c.get("event") or {}).get("world") == "hyper_training"), {})
    check(len(got) == 1 and train_opt.get("condition") == ([champ] if champ else None) and train_opt["event"]["region"] == region
          and (not champ or any(c.get("condition") == ["not:" + champ] for c in o))
          and _figs.get(f"{key}:{train_opt.get('text')}", {}).get("sheet") == sheet,
          f"{region}: {train_opt.get('text')} in {key}{'/' + room if room else ''} at {got[0][0][::-1] if got else None}, trains after {champ}")
_once = copy.deepcopy(_tm)
pht.apply(_once)
check(json.dumps(_once, sort_keys=True) == json.dumps(_tm, sort_keys=True), "placing again changes nothing (a rebuild keeps one each)")

print("4) Walked up to: Unova's in the PWT lobby, Orre's at the Pyrite Colosseum, Galar's at Wyndon's Battle Tower")
flags["galar_version"] = "SHIELD"
for region, area, room, champ in (("UNOVA", "PWT", "lobby", "beat_unova_champion"), ("ORRE", "PYRITE_TOWN", "arena", None),
                                  ("GALAR", "WYNDON", "battle_tower", "beat_galar_champion")):   # (Systems 2, 12-14: the right-hand desk)
    who = ht.rule(region)["who"]
    story.starting_region = region
    top = mon(6, 100, ivs=dict(LOW))
    story.player_team[:] = [top]
    story.inventory["BOTTLE_CAP"] = 1
    flags.pop(champ or "-", None)
    spot = next(t for (k, r, f, t, rg, c, s) in pht.PLACES if rg == region)
    st = town(area, (2, 2), room=room)
    if champ:
        check(talk(st, who) and "Champions" in heard() and top.ivs == LOW, f"{region}: before the title it only talks")
        flags[champ] = True; flags[f"move_offer_{region.lower()}"] = True   # (no move offer call)
        st = town(area, (2, 2), room=room)
    else:
        check(not any(c.get("condition") for o in st.people.values() for c in (o if isinstance(o, list) else [o])
                      if isinstance(c, dict) and c.get("text") == who), f"{region}: no title wait (Orre keeps its title for the post-game)")
    talk(st, who)
    check(pick(0) and pick("ATTACK") and top.ivs["ATTACK"] == 31 and "BOTTLE_CAP" not in story.inventory,
          f"{region}: after it, a Bottle Cap trains Attack to the top ({heard()[-60:]!r})")
    flags.pop(champ or "-", None)
print(f"##### {len(fails)} failures")
