# Alola gap G1 (12-14, Tip A; kanto_handoff/ALOLA_GAPS_12-14.md, Jordan's answers in GAP_DECISIONS_1213.md): Mr. Hyper
# (Lv. 100, Bottle Caps), Silvally's Memories (its type, its picture, Multi-Attack), the Battle Tree's Super courses at
# Lv. 50, Samson Oak's Totem-sized prizes, Looker's $1,000,000, the Alola Photo Club. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g1
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.overworld import common as _cm

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
flags["move_offer_alola"] = True   # (hub 12-21: the call that asks a new Champion where to go next is another suite's; it opened over Mr. Hyper)
from src.pokemon.data import Pokemon
from src.world import alola_gaps


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def mon(pid, lv=50, **kw):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    p.level = lv
    for k, v in kw.items():
        setattr(p, k, v)
    p.current_hp = p.get_max_hp()
    return p


def pick(value, n=200):
    """The pop-up's choice (the PickListState now showing)."""
    st = until(["PickListState"], n)
    if type(st).__name__ != "PickListState":
        return False
    st.pick(value)
    settle(60)
    return True


print("1) Mr. Hyper (USUM: Hau'oli's Shopping Mall, after the title; Lv. 100 only)")
mall = _tm["HAUOLI_CITY"]["rooms"]["mall"]
_mh = [c for c in _opts_of(mall["people"]) if c.get("text") == "Mr. Hyper"]
check(len(_mh) == 2 and any((c.get("event") or {}).get("hyper") and c.get("condition") == ["beat_alola_champion"] for c in _mh),
      "Mr. Hyper stands in the mall, training only once you're Champion")
flags["beat_alola_champion"] = True
ivs0 = {"HP": 3, "ATTACK": 5, "DEFENSE": 31, "SPATK": 7, "SPDEF": 9, "SPEED": 11}
low, top = mon(25, 60, ivs=dict(ivs0)), mon(6, 100, ivs=dict(ivs0))
story.player_team[:] = [low, top]
story.inventory.pop("BOTTLE_CAP", None); story.inventory.pop("GOLD_BOTTLE_CAP", None)
st = town("HAUOLI_CITY", (19, 28), room="mall")
check(talk(st, "Mr. Hyper") and pick(0) and "isn't Lv. 100" in heard(), f"a Lv. 60 Pokemon is turned away ({heard()[-80:]})")
st = town("HAUOLI_CITY", (19, 28), room="mall")
talk(st, "Mr. Hyper"); pick(1)
check("Bring me a Bottle Cap" in heard(), "no Bottle Cap, no training")
story.inventory["BOTTLE_CAP"] = 1
hp0 = top.get_max_hp()
st = town("HAUOLI_CITY", (19, 28), room="mall")
talk(st, "Mr. Hyper"); pick(1)
_rows = [v for _l, v in getattr(g.current_state, "choices", [])]
check(_rows == ["HP", "ATTACK", "SPATK", "SPDEF", "SPEED"], f"the stats not yet at the top are offered ({_rows})")
pick("SPEED")
check(top.ivs["SPEED"] == 31 and top.ivs["HP"] == 3 and "BOTTLE_CAP" not in story.inventory, "a Bottle Cap: Speed to the top, used up")
story.inventory["GOLD_BOTTLE_CAP"] = 1
st = town("HAUOLI_CITY", (19, 28), room="mall")
talk(st, "Mr. Hyper"); pick(1)
_rows = [v for _l, v in getattr(g.current_state, "choices", [])]
check(_rows == ["ALL"], f"only a Gold Bottle Cap in the Bag: every stat at once ({_rows})")
pick("ALL")
check(all(v == 31 for v in top.ivs.values()) and top.get_max_hp() > hp0 and "GOLD_BOTTLE_CAP" not in story.inventory,
      "a Gold Bottle Cap: every stat to the top (more HP), used up")
story.inventory["BOTTLE_CAP"] = 1
st = town("HAUOLI_CITY", (19, 28), room="mall")
talk(st, "Mr. Hyper"); pick(1)
check("already as strong" in heard() and story.inventory.get("BOTTLE_CAP") == 1, "nothing left to train: the cap is kept")
flags.pop("beat_alola_champion", None)
st = town("HAUOLI_CITY", (19, 28), room="mall")
talk(st, "Mr. Hyper")
check("Become Champion" in heard(), "before the title he only talks")

print("2) Silvally's Memories (RKS System)")
from src.pokemon import forms, items as itemlib
check(len(itemlib.MEMORY_TYPES) == 17 and all(os.path.exists(f"assets/graphics/sprites/pokemon/mega/{s}773_{t.lower()}.png")
                                              for t in itemlib.MEMORY_TYPES.values() for s in ("", "back/", "shiny/", "back/shiny/")),
      "17 Memories, each with its pictures (front, back, shiny)")
b = battle("HAUOLI_CITY", 773, 19)
sv = b.player_pokemon
sv.held_item = "FIRE_MEMORY"
pix0 = pygame.image.tobytes(sv.image, "RGBA")
b.mv_mask_form(sv)
check(sv.types == ["FIRE"] and pygame.image.tobytes(sv.image, "RGBA") != pix0, f"holding the Fire Memory: Fire type, its own picture ({sv.types})")
from src.pokemon import moves as movelib
check(b.held_move_type(sv, "MULTI-ATTACK", movelib.info(g, "MULTI-ATTACK"))["type"] == "FIRE"
      and b.held_move_type(sv, "TACKLE", movelib.info(g, "TACKLE"))["type"] == "NORMAL", "Multi-Attack is Fire too; other moves aren't")
b.player_won = True; b.exit_battle()
check(sv.types == ["NORMAL"] and not forms.is_changed(sv), "after the battle it's Normal again (the Memory still held)")
b = battle("HAUOLI_CITY", 773, 19)
b.mv_mask_form(b.player_pokemon)
check(b.player_pokemon.types == ["NORMAL"], "no Memory: Normal")
b = battle("HAUOLI_CITY", 25, 19)
b.player_pokemon.held_item = "WATER_MEMORY"
b.mv_mask_form(b.player_pokemon)
check(b.player_pokemon.types == ["ELECTRIC"], "a Memory on any other Pokemon does nothing")
b.player_won = True; b.exit_battle()
st_ = _cm._start_event_battle(g, "ALOLA_POKEMON_LEAGUE", {"name": "Gladion", "class": "PKMN_TRAINER", "sprite": "sm_gladion.png",
                                                          "team": [773], "levels": [60], "held": ["WATER_MEMORY"]}, None)
fb = getattr(st_, "next_state", None) or st_
fb.mv_mask_form(fb.opponent_team[0])
check(fb.opponent_team[0].types == ["WATER"], f"a Trainer's Silvally with a Memory takes its type too ({fb.opponent_team[0].types})")

print("3) The Battle Tree's Super courses at Lv. 50")
from src.world import frontier
info = frontier.next_trainer(g, "tree_super")
check(info.get("battle_options", {}).get("level_cap") == 50 and set(info.get("levels") or []) == {50},
      f"Super Singles: every foe Lv. 50, yours capped at 50 ({info.get('levels')}, {info.get('battle_options')})")
info = frontier.next_trainer(g, "tree_double_super")
check((info.get("battle_options") or {}).get("level_cap") == 50, "Super Doubles too")
info = frontier.next_trainer(g, "tree")
check(not (info.get("battle_options") or {}).get("level_cap"), "the normal course stays as it was")

print("4) Samson Oak's Totem-sized Pokemon")
_so = [c for c in _opts_of(_tm["HEAHEA_BEACH"]["people"]) if c.get("text") == "Samson Oak" and (c.get("event") or {}).get("totem_gift")]
check(len(_so) == 11 and not any((c.get("event") or {}).get("gift_pokemon") for c in _opts_of(_tm["HEAHEA_BEACH"]["people"])),
      f"each of his prizes (11 entries: six counts, by side) is Totem-sized ({len(_so)})")
story.player_team[:] = [mon(25)]
story.inventory["TOTEM_STICKER"] = 20
flags.pop("al_samson20", None); flags.pop("al_samson20_0", None); flags.pop("al_samson20_1", None)
ev = dict(next(c for c in _so if "20" in c["event"]["flag"])["event"])
shown = []
alola_gaps.event(g.current_state, ev, ev.get("lines"), shown.extend)
got = story.player_team[-1]
plain = mon(got.id, 30)
check(getattr(got, "totem", False) and got.size == 255 and got.level == 30 and got.image.get_width() > plain.image.get_width(),
      f"the prize is Totem-sized: the biggest size, drawn bigger ({got.display_name}, {got.image.get_width()} vs {plain.image.get_width()})")
rec = story._pokemon_record(got)
back = story._load_pokemon(rec, g.loader)
check(rec.get("totem") and back.totem and back.size == 255 and back.image.get_width() == got.image.get_width(),
      "saved and loaded, still Totem-sized")
got.ivs, plain.ivs = dict(got.ivs), dict(got.ivs)
check(got.get_stat("ATTACK") == plain.get_stat("ATTACK"), "its stats are its own (the same as a normal-sized one's)")

print("5) Looker's reward: $1,000,000")
_wk = [c for c in _opts_of(_tm["AETHER_PARADISE"]["rooms"]["lab_b"]["people"]) if (c.get("event") or {}).get("flag") == "al_ub_done"]
check(_wk and _wk[0]["event"]["gift_item"] == {"money": 1000000, "BEAST_BALL": 10}
      and not any("Big Nugget" in ln for ln in _wk[0]["event"]["lines"]), "Wicke hands over Looker's $1,000,000 and ten Beast Balls")

print("6) The Alola Photo Club (Hau'oli City)")
H = _tm["HAUOLI_CITY"]
check("photo" in H["rooms"] and "photo_studio" in H["rooms"] and "photo" in H["inside"].values()
      and H["rooms"]["photo"]["exits"].get("^") == "ROOM:photo_studio", "door 305 opens on the club's lobby, the studio behind it")
check(any((c.get("event") or {}).get("photo") for c in _opts_of(H["rooms"]["photo_studio"]["people"])), "the photographer in the studio")
from src.states import photo_club
_out = os.path.join("dev", "checks", "out", "alola_g1_photos")
photo_club.folder = lambda game: _out
story.player_team[:] = [mon(25, 30)]
flags.pop("al_photos", None)
st = town("HAUOLI_CITY", (11, 8), room="photo_studio")
check(talk(st, "Photographer") and pick(0) and pick("hama1") and pick("side"), "pick a Pokemon, a backdrop and a pose")
cur = until(["PhotoState"], 100)
check(type(cur).__name__ == "PhotoState" and cur.pic.get_size() == (photo_club.W + 24, photo_club.H + 64), "the photo is shown")
pygame.image.save(g.screen, "dev/checks/out/alola_g1_photo.png")
cur.t = 99
cur.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)])
settle(60)
_files = os.listdir(_out) if os.path.isdir(_out) else []
check(flags.get("al_photos") == 1 and any(f.endswith(".png") for f in _files) and "saved" in heard(),
      f"put away, and saved as a picture ({_files[-1:] if _files else None})")
for ps, _n in photo_club.POSES:
    check(photo_club.compose(g, story.player_team[0], "kusa1", ps).get_size() == (photo_club.W + 24, photo_club.H + 64), f"pose {ps}")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
