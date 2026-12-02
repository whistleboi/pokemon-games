# A {"world": module} story event keeps its own "flag" and "gift_item" (12-02, the hub: they went missing on the way to the
# module - Mai's Wyrdeer flute; src/states/overworld/common.py _run_story_event, a module's EVENT_HANDLES).
#   bash dev/checks/run.sh world_events
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import sys as _sys
import types as _types
from src.states.overworld import common as _common

seen = {}


def _mod(name, handles=None):
    m = _types.ModuleType("src.world." + name)

    def event(state, ev, lines, show):
        seen[name] = list(lines)
        if handles:   # (a module that sees to them itself)
            if ev.get("flag"):
                story.story_flags[ev["flag"]] = True
            for k, n in (ev.get("gift_item") or {}).items():
                story.inventory[k] = story.inventory.get(k, 0) + n
        show(lines)
    m.event = event
    if handles:
        m.EVENT_HANDLES = handles
    _sys.modules["src.world." + name] = m


_mod("_wtest_plain")
_mod("_wtest_own", ("flag", "gift_item"))


class _St:
    game = g


shown = []
print("1) a module that doesn't see to them: given, flagged, its lines say so")
before = story.inventory.get("POTION", 0)
_common._run_story_event(_St(), {"world": "_wtest_plain", "flag": "wt_plain", "gift_item": {"POTION": 2}, "lines": ["Hi."]},
                         lambda c: True, shown.append)
check(story.story_flags.get("wt_plain") is True, "its flag is set")
check(story.inventory.get("POTION", 0) == before + 2, "its gift is in the Bag")
check(any("POTION" in str(x).upper() for x in seen.get("_wtest_plain", [])), f"the module was handed the gift's line to show ({seen.get('_wtest_plain')})")
_common._run_story_event(_St(), {"world": "_wtest_plain", "flag": "wt_plain", "gift_item": {"POTION": 2}, "lines": ["Hi."], "done": ["Bye."]},
                         lambda c: True, shown.append)
check(story.inventory.get("POTION", 0) == before + 2, "once: talking again gives nothing more")

print("2) a module that sees to them itself (EVENT_HANDLES): not twice")
before = story.inventory.get("ETHER", 0)
_common._run_story_event(_St(), {"world": "_wtest_own", "flag": "wt_own", "gift_item": {"ETHER": 1}, "lines": ["Hi."]},
                         lambda c: True, shown.append)
check(story.inventory.get("ETHER", 0) == before + 1 and story.story_flags.get("wt_own") is True, "one Ether, its flag set")

print("3) the modules that see to them declare it")
from src.world import battle_buffet, hisui_story, kalos_story, musical
check("flag" in kalos_story.EVENT_HANDLES, "Kalos's Sky Trainers: their flag is the battle's, set when you win")
check(set(hisui_story.EVENT_HANDLES) == {"flag", "gift_item"}, "Hisui's: Mai's flute and the ranks")
check("flag" in battle_buffet.EVENT_HANDLES and "flag" in musical.EVENT_HANDLES, "the Battle Buffet's daily flag, the Musical's guitar")
print(f"##### {fails} failures")
