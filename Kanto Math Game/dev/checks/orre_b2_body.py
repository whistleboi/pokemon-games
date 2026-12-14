
# Orre batch 2 played (11-20, kanto_handoff/orre_check/BATCH_2.md): Pyrite Cave and Miror B., Plusle back to Duking,
# Fateen, Agate Village, the Relic Cave and Skrub, purifying at the Relic Stone. bash dev/checks/run_par.sh orre_b2
import json as _json
from src.states.overworld import CityState as _CS, PlayState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.pokemon import catching
from src.world import shadow

fails = []
g.dungeon_routes = True
g.walk_towns = True
said = []


exec(open("dev/checks/orre_lib.py", encoding="utf-8").read())   # (meet, _fight, step_into_zone, town, _note, frames, check, mine: shared, Checks C5)


def play(n=3000):
    quiet = 0
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "PokemonPartyMenuState" and getattr(st, "on_select", None):   # (one fainted: send in the next able)
            nxt = next((i for i, p in enumerate(story.player_team) if p and p.current_hp > 0 and p is not getattr(getattr(st, "previous_state", None), "player_pokemon", None)), 0)
            st.on_select(nxt)
            continue
        if hasattr(st, "math_ui") and hasattr(st, "phase"):
            _fight(st); quiet = 0
        elif getattr(st, "npc_active", False):
            _note(st)
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); quiet = 0
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            _note(st); st.dialogue_box.advance(); quiet = 0
        elif getattr(getattr(st, "scenes", None), "playing", None):
            quiet = 0
        else:
            quiet += 1
            if quiet > 40:
                return
        st.update(); st.draw()


def route(area, came, floor=0):
    core.ENTRANCE_INDEX, core.ENTRANCE_COUNT = 0, 0
    story.current_area_key, story.last_area_key = area, came
    p = PlayState(g)
    g.states["play"] = p
    g.change_state(p)
    frames(3); play()
    p = g.current_state
    if floor:
        p.run.enter_floor(floor); frames(2)
    return p


_MV = _json.load(open("assets/data/moves.json", encoding="utf-8"))
story.story_flags = {k: True for k in ("orre_opening_seen", "orre_beat_willie", "orre_rui_joined", "got_snag_machine", "received_starter_orre",
                                        "orre_power_on", "has_pyrite_badge", "orre_beat_nore", "orre_plusle_taken", "orre_beat_doken")}
F = story.story_flags
story.badges = {"ORRE": ["PYRITE"]}
story.inventory = {"SNAG_MACHINE": 1, "POKE_BALL": 60}
story.player_team = [mk(196), mk(197), mk(150)]
for p in story.player_team:
    p.level = 100
    p.heal_full()
TR = _json.load(open("dev/builders/data/orre_trainers.json", encoding="utf-8"))
_known = _MV

print("1) The disc's trainers in our data")
bad = sorted({mv for b in TR.values() for ms in b.get("team_moves", []) for mv in ms if mv not in _known})
check(not bad, f"every move one the game knows ({bad})")
pc = [t["name"] for t in g.loader.area_data["STORY_PROGRESSION"]["PYRITE_CAVE"]["trainer_pool"] if not t.get("when_flags")]   # (P1: the after-Dakim twins stand on the same spots)
check(len(pc) == 13 and "Rider Sosh" in pc and "Hunter Zalo" in pc and "Cipher Peon Sema" in pc, f"Pyrite Cave's 13 ({pc})")
rc = [t["name"] for t in g.loader.area_data["STORY_PROGRESSION"]["RELIC_CAVE"]["trainer_pool"]]
check(rc[:3] == ["Cipher Peon Doven", "Cipher Peon Silton", "Cipher Peon Kass"], f"the Relic Cave's three peons ({rc})")   # (then XD's four on the climb, R3b 11-29)

print("2) Pyrite Cave: its trainers' Shadows, Miror B., the items")
p = route("PYRITE_CAVE", "PYRITE_TOWN")
for who in ("Rider Twan", "Rider Sosh", "Hunter Zalo"):
    route("PYRITE_CAVE", "PYRITE_TOWN")
    meet(g.current_state, who)
check(all(F.get(f"snagged_shadow_{n}") for n in ("meditite", "dunsparce", "swablu")), "Shadow Meditite, Dunsparce and Swablu snagged")
route("PYRITE_CAVE", "PYRITE_TOWN")
said_s = meet(g.current_state, "Snatch box") or []
check(not F.get("orre_miror_tm_snatch") and any("locked" in ln for ln in said_s), "Miror B.'s box stays shut while he's there")
route("PYRITE_CAVE", "PYRITE_TOWN")
meet(g.current_state, "PYRITE CAVE: MIROR B.")
check(F.get("orre_miror_cave") and F.get("snagged_shadow_sudowoodo"), "Miror B. beaten, his Shadow Sudowoodo snagged")
for it, inv, n in (("Snatch box", "TM299", 1), ("Macho Brace", "MACHO_BRACE", 1), ("Ein File P", "EIN_FILE_P", 1),
                   ("Hyper Potions", "HYPER_POTION", 2), ("Ethers", "ETHER", 3), ("Ultra Balls", "ULTRA_BALL", 3),
                   ("Full Heal", "FULL_HEAL", 1), ("Max Potion", "MAX_POTION", 1), ("Carbos", "CARBOS", 1), ("Zinc", "ZINC", 1),
                   ("Protein", "PROTEIN", 1), ("Iron", "IRON", 1)):
    before = story.inventory.get(inv, 0)
    route("PYRITE_CAVE", "PYRITE_TOWN")
    meet(g.current_state, it)
    check(story.inventory.get(inv, 0) == before + n, f"{it} picked up")

route("PYRITE_CAVE", "PYRITE_TOWN")
meet(g.current_state, "Cipher Peon Mirakle B.")
check(F.get("orre_mirakle_b"), "Mirakle B., Miror B.'s would-be successor, waits in his room afterwards")


def _here(area, came, names):
    p = route(area, came)
    found = set()
    for i in range(p.run.n_floors):
        for m in p.run.made(i).movers:
            pl = m.payload
            n = pl[1].get("name") if isinstance(pl, tuple) and len(pl) > 1 and isinstance(pl[1], dict) else (pl.get("text") if isinstance(pl, dict) else None)
            if n in names:
                found.add(n)
    return found


F["orre_part2"] = True   # (story rework 11-24: Evice beaten ends Part 1; Reath and Ferma come back in Part 2)
F.pop("orre_mirakle_b", None)
seen = _here("PYRITE_CAVE", "PYRITE_TOWN", {"Cipher Peon Mirakle B.", "Miror B. Peon Reath", "Miror B. Peon Ferma"})
check(seen == {"Miror B. Peon Reath", "Miror B. Peon Ferma"}, f"after Evice: Reath and Ferma in his place, not Mirakle B. ({sorted(seen)})")
for who, flag in (("Miror B. Peon Reath", "orre_cave_reath"), ("Miror B. Peon Ferma", "orre_cave_ferma")):
    route("PYRITE_CAVE", "PYRITE_TOWN")
    meet(g.current_state, who)
    check(F.get(flag), f"{who}'s rematch")
F.pop("orre_part2", None)

print("3) Back in Pyrite: Plusle, Fateen, the ride north")
t = town("PYRITE_TOWN", "PYRITE_CAVE")
meet(t, "Duking")
check(F.get("orre_duking_plusle") and 311 in mine(), "Duking gives you Plusle (his own gift, kept)")
t = town("PYRITE_TOWN", "PYRITE_CAVE")
step_into_zone(t, (30, 85))
check(F.get("orre_fateen"), "Fateen sees trouble in the north as you go to leave")
cond = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["PYRITE_TOWN"]["travel_options"] if o["target_area"] == "AGATE_VILLAGE")["condition"]
check(t._check_menu_condition(cond), "the bike rides on to Agate")

print("4) Agate: Eagun, the Relic Cave, Skrub, the Relic Stone")
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
check((36, 27) in t.barred, "a man keeps you out of the Relic Cave")
ac = g.loader.area_data["STORY_PROGRESSION"]["AGATE_VILLAGE"]
rel = next(o for o in ac["travel_options"] if o["target_area"] == "RELIC_CAVE")["condition"]
check(not t._check_menu_condition(rel), "...and its way in is shut")
meet(t, "Village Elder")
check(F.get("met_agate_elder"), "Eagun and Beluh; Cipher pushed into the cave")
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
check((36, 27) not in t.barred and t._check_menu_condition(rel), "the cave is open now")
pur = next(o for o in ac["explore_options"] if o["text"] == "Purify at the Relic Stone")["condition"]
check(not t._check_menu_condition(pur), "no purifying before Skrub")
for who in ("Cipher Peon Doven", "Cipher Peon Skrub"):
    route("RELIC_CAVE", "AGATE_VILLAGE")
    meet(g.current_state, who)
check(F.get("orre_beat_skrub") and F.get("snagged_shadow_hitmontop"), "Skrub beaten, his Shadow Hitmontop snagged")
for it, inv, n in (("Silk Scarf", "SILK_SCARF", 1), ("Ultra Balls", "ULTRA_BALL", 2)):
    before = story.inventory.get(inv, 0)
    route("RELIC_CAVE", "AGATE_VILLAGE")
    meet(g.current_state, it)
    check(story.inventory.get(inv, 0) == before + n, f"{it} picked up")
t = town("AGATE_VILLAGE", "RELIC_CAVE")
check(t._check_menu_condition(pur), "the Relic Stone purifies now")
meet(t, "Beluh")
_srch = F.get("orre_beluh_search") and not F.get("orre_beluh_tablet")
meet(town("AGATE_VILLAGE", "RELIC_CAVE"), "Senilor")   # (G5, 12-13: Colosseum's Small Tablet - Senilor's Celebi tale first)
meet(town("AGATE_VILLAGE", "RELIC_CAVE"), "Beluh")
check(_srch and F.get("orre_senilor_celebi") and F.get("orre_beluh_tablet") and story.inventory.get("SMALL_TABLET") == 1,
      "Beluh looks for the Small Tablet, Senilor tells of Celebi, then she gives it: the Relic Stone, the Mt. Battle e-mail")
mtb = next(o for o in ac["travel_options"] if o["target_area"] == "MT_BATTLE")["condition"]
check(t._check_menu_condition(mtb), "Mt. Battle opens")
for who, flag in (("Fun Old Man Skof", "orre_agate_skof"), ("Cooltrainer Dury", "orre_agate_dury")):
    t = town("AGATE_VILLAGE", "RELIC_CAVE")
    meet(t, who)
    check(F.get(flag), f"{who} beaten")
for it, inv in (("Quick Claw", "QUICK_CLAW"), ("Ein File C", "EIN_FILE_C")):
    t = town("AGATE_VILLAGE", "RELIC_CAVE")
    meet(t, it)
    check(story.inventory.get(inv), f"{it} picked up")

print("5) An older save already past Agate")
story.story_flags = {"got_snag_machine": True, "has_pyrite_badge": True, "orre_miror_cave": True, "met_agate_elder": True,
                     "orre_dakim_mt_battle": True}
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
check(t._check_menu_condition(pur) and t._check_menu_condition(mtb) and t._check_menu_condition(rel), "purifying, Mt. Battle and the cave all open")

print(f"##### {len(fails)} failures")
for f in fails:
    print("  -", f)
