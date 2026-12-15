# Galar canon gaps, G7 (12-14, ROADMAP_GALAR "Canon gaps"): marks and titles as Sword / Shield have them - the mark check
# in the games' order (Rare, a personality mark, Uncommon, the weather's, the time's, Fishing), the Mark Charm's extra
# goes, the title a Pokemon wears in battle ("Wild NICKIT the Peckish appeared!", "Go! ... the Peckish!"), the Summary's
# title line, ribbon titles, and the Mark Charm from Armor Station's Doctor for the Isle of Armor Pokedex.
# Lean: a fresh Shield game, no save; one wild battle opened on Route 1, none fought out.
#   bash dev/checks/run.sh galar_g7
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import galar_marks as gm
from src.pokemon.data import Pokemon
from src.pokemon.contest import ribbon_label

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
flags = story.story_flags
flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
inv = story.inventory
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def mon(pid, lv=10):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=3.125)
    p.level = lv
    return p


print("1) the marks")
check(len(gm.MARKS) == 44 and len(gm.PERSONALITY) == 28, f"44 marks, 28 of them personality marks ({len(gm.MARKS)})")
check(gm.time_mark(7) == "DAWN" and gm.time_mark(12) == "LUNCHTIME" and gm.time_mark(18) == "LUNCHTIME"
      and gm.time_mark(19) == "DUSK" and gm.time_mark(20) == "SLEEPY_TIME" and gm.time_mark(5) == "SLEEPY_TIME",
      "the time marks by Sword/Shield's hours")


class _Always:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v

    def choice(self, s):
        return s[0]


check(gm.pick(rng=_Always(0.0)) == "RARE", "the Rare Mark is tried first")
check(gm.pick(rng=_Always(0.999)) is None, "nothing lands: no mark")
_seq = iter([0.5, 0.5, 0.5, 0.01])   # (Rare, personality, Uncommon miss; the weather's lands)


class _Seq(_Always):
    def random(self):
        return next(_seq)


check(gm.pick(weather="RAINY", rng=_Seq(0)) == "RAINY", "a rainy day: the Rainy Mark in its turn")
_seq = iter([0.5, 0.5, 0.5, 0.01])
check(gm.pick(weather=None, hour=8, rng=_Seq(0)) == "DAWN", "a clear day skips the weather: the time's mark next")
_seq = iter([0.5] * 5 + [0.01])
check(gm.pick(weather="RAINY", fishing=True, hour=8, rng=_Seq(0)) == "FISHING", "on a rod: the Fishing Mark last")
_r = random.Random(7)
_plain = sum(1 for _ in range(40000) if gm.pick(None, False, False, 12, _r))
_r = random.Random(7)
_charm = sum(1 for _ in range(40000) if gm.pick(None, False, True, 12, _r))
check(1600 <= _plain <= 2450 and 2.4 < _charm / _plain < 3.1,
      f"about 1 in 20 marked; the Mark Charm near three times that ({_plain}, {_charm} of 40000)")

print("2) a wild Pokemon in Galar")
story.current_area_key = "GALAR_ROUTE_1"
_got = None
for _ in range(400):
    p = mon(819)
    if gm.roll(g, p, "GALAR_ROUTE_1", rng=random.Random(_ + 1)):
        _got = p
        break
check(_got is not None and _got.title and _got.title.startswith("MARK_") and _got.title in _got.ribbons,
      f"a marked wild Pokemon wears its mark as its title ({getattr(_got, 'title', None)})")
check(ribbon_label(_got.title).endswith("Mark") and gm.named(_got).startswith("SKWOVET the "),
      f"shown with the ribbons, named with its title ({ribbon_label(_got.title)}; {gm.named(_got)})")
check(gm.roll(g, _got, "GALAR_ROUTE_1", rng=random.Random(1)) is None and sum(1 for r in _got.ribbons if r.startswith("MARK_")) == 1,
      "one mark a Pokemon, never two")
_reg = story.get_current_region
story.get_current_region = lambda: "KANTO"
check(gm.roll(g, mon(19), "ROUTE_1", rng=_Always(0.0)) is None, "outside Galar: no marks")
story.get_current_region = _reg
_w = gm.weather_mark(g, "GALAR_ROUTE_1")
check(_w in (None, "CLOUDY", "MISTY", "RAINY", "STORMY", "SNOWY", "BLIZZARD", "DRY", "SANDSTORM"), f"today's weather as a mark ({_w})")
check(gm.weather_mark(g, "GALAR_ROUTE_1") == _w, "the same all day in a place")

from src.states.battle import WildBattleState
import src.world.galar_marks as _gmm
_orig = _gmm.pick
_gmm.pick = lambda *a, **k: "JOYFUL"
_fish = mon(129)
_fish._hooked = True
_seen = {}
_pk = _gmm.pick
_gmm.pick = lambda w=None, fishing=False, charm=False, hour=None, rng=None: (_seen.update(fishing=fishing) or "JOYFUL")
b = WildBattleState(g, _fish, "GALAR_ROUTE_1")
_gmm.pick = _orig
check(_seen.get("fishing") is True, "a Pokemon hooked on a rod counts as fishing")
check(any("Wild MAGIKARP the Joyful appeared!" == m for m in b._form_msgs), f"the battle opens with its title ({b._form_msgs[:2]})")
_boss = mon(144)
_gmm.pick = lambda *a, **k: "JOYFUL"
WildBattleState(g, _boss, "GALAR_ROUTE_1", is_boss_battle=True)
_gmm.pick = _orig
check(not getattr(_boss, "title", None), "a set encounter (a legend's battle) never has a mark")

print("3) titles")
p = story.player_team[0]
p.ribbons = ["MARK_RAINY", "COOL_NORMAL", "TOWER_MASTER"]
p.title = None
check(gm.titles_of(p) == ["MARK_RAINY", "TOWER_MASTER"], f"a ranked contest ribbon gives no title ({gm.titles_of(p)})")
check(gm.next_title(p) == "the Sodden" and gm.next_title(p) == "the Tower Master" and gm.next_title(p) == ""
      and gm.next_title(p) == "the Sodden", "the Summary's click: each title, then none, then round again")
check(gm.named(p, upper=False).endswith(" the Sodden"), f"Go! with its title ({gm.named(p, upper=False)})")
from src.states.systems.summary import PokemonDetailState as SummaryState
s = SummaryState(g, p, g.current_state)
g.change_state(s); s.show_tab("INFO"); s.update(); s.draw()
check(getattr(s, "title_rect", None) is not None, "the Summary's INFO card shows the title line")
_t = p.title
s.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=s.title_rect.center)])
check(p.title != _t, f"clicking it changes the title ({_t} -> {p.title})")
p.title = "MARK_RAINY"
from types import SimpleNamespace
from src.states.battle import TrainerIntroState
_io = SimpleNamespace(next_state=SimpleNamespace(is_doubles=False, player_pokemon=p, opponent_pokemon=p))
_out = TrainerIntroState._out_names(_io, "player")
check(_out.endswith(" the Sodden"), f"sent out with its title ({_out})")

print("4) the Mark Charm")
st = _tm["ISLE_OF_ARMOR"]["rooms"]["station"]
_doc = [c for o in st["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and c.get("text") == "Doctor"]
_gift = [c for c in _doc if (c.get("event") or {}).get("gift_item") == {"MARK_CHARM": 1}]
check(len(_doc) == 3 and len(_gift) == 1 and "world:galar_marks:isle_dex" in _gift[0]["condition"],
      "Armor Station's Doctor: the Mark Charm for the Isle of Armor Pokedex")
check(len(gm.ISLE_DEX) == 211 and len(set(gm.ISLE_DEX)) == 211 and len(gm.ISLE_NEEDED) == 210 and 893 not in gm.ISLE_NEEDED,
      "the Isle of Armor Pokedex: 211, Zarude not needed")
check(not story.special_condition("world:galar_marks:isle_dex"), "not before every one is caught")
_dex = g.data.data.setdefault("pokedex", {})
_keep = dict(_dex)
for i in gm.ISLE_NEEDED:
    _dex[str(i)] = {"id": i}
check(story.special_condition("world:galar_marks:isle_dex"), "every one caught: the Doctor's ready")
_dex.clear(); _dex.update(_keep)
from src.pokemon import items as itemlib
check(itemlib.describe("MARK_CHARM"), "the Mark Charm has its description")

print(f"##### {len(fails)} failures")
