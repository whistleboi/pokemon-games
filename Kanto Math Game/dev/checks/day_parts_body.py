# ---- One game-wide day / night (12-14, Jordan via the hub): src/world/game_clock.py names the clock's parts of the day
#      and every region asks it - music, wild Pokemon, battle backgrounds, evolutions, story "time:", the phones, tints.
#      Folded in without changing what players see: every hour, the old rules and the clock agree.
#   bash dev/checks/run.sh day_parts
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import datetime
from src.world import game_clock as gc
from src.world import johto_phone, leader_phone, night_tint
from src.pokemon import evolution
from src.core.assets import AssetManager


def at(h):
    return datetime.datetime(2026, 12, 14, h, 30)


print("1) The parts of the day")
want = {h: ("late_night" if h < 4 else "morning" if h < 10 else "day" if h < 17 else "evening" if h < 20 else "night") for h in range(24)}
check(all(gc.part(at(h)) == want[h] for h in range(24)), "late night 0-4, morning 4-10, day 10-17, evening 17-20, night 20-24")
check(gc.part(7) == "morning" and gc.part(at(23)) == "night", "an hour or a datetime")
check(set(gc.NAMES) >= {"morning", "day", "evening", "night", "late_night"}, f"at least morning, day, evening, night, and a late night ({gc.NAMES})")

print("2) The old rules, every hour, unchanged")
old_night = lambda h: h < 6 or h >= 20   # noqa: E731
old_tag = lambda h: "night" if h < 6 or h >= 20 else "eve" if h >= 17 else ""   # noqa: E731
old_three = lambda h: "morning" if 4 <= h < 10 else "day" if 10 <= h < 20 else "night"   # noqa: E731
old_four = lambda h: "morning" if 4 <= h < 10 else "day" if h < 17 else "evening" if h < 20 else "night"   # noqa: E731
check(all(gc.is_night(at(h)) == old_night(h) == evolution.is_night(at(h)) for h in range(24)), "night 8 PM-6 AM: wild tables, evolutions, Dusk Ball")
check(all(AssetManager.time_of_day(at(h)) == old_tag(h) for h in range(24)), "battle backgrounds: night, eve, day")
check(all(johto_phone.time_of_day(at(h)) == old_three(h) for h in range(24)), "Johto's phone: SoulSilver's three times")
check(all(leader_phone._time_of(h) == ("night" if h < 4 else old_four(h)) for h in range(24)),
      "the Gym Leaders' phone: four times (12-14, Johto: the night runs to 4:00, as in HGSS)")

print("3) Music: the plain keys as before, a region's MORNING / LATE_NIGHT first where it gives them")
dn = {"DAY": "d", "NIGHT": "n"}
check(all(gc.music_pick(dn, t=at(h)) == ("n" if old_night(h) else "d") for h in range(24)), "DAY / NIGHT tracks: as before")
de = {"DAY": "d", "NIGHT": "n", "EVE": "e"}
check(all(gc.music_pick(de, t=at(h)) == {"night": "n", "eve": "e"}.get(old_tag(h), "d") for h in range(24)), "with an EVE track: as before")
full = {"DAY": "d", "NIGHT": "n", "MORNING": "m", "LATE_NIGHT": "l"}
got = [gc.music_pick(full, t=at(h)) for h in range(24)]
check(got == ["l"] * 4 + ["m"] * 6 + ["d"] * 10 + ["n"] * 4, f"Hisui-style MORNING and LATE_NIGHT keys used in their hours ({''.join(got)})")
check(gc.music_pick({"DAY": "d", "NIGHT": "n", "MORNING": "m"}, tag="night", t=at(14)) == "n", "a patched night stays night (the music's own tag wins)")

print("4) Wild Pokemon tables")
area = {"morning_pool_percentages": "M", "day_pool_percentages": "D", "night_pool_percentages": "N", "wild_pool_percentages": "W"}


def old_keys(h, a):
    out = []
    if a.get("morning_pool_percentages") and 4 <= h < 10:
        out.append(a["morning_pool_percentages"])
    if old_night(h) and a.get("night_pool_percentages"):
        out.append(a["night_pool_percentages"])
    if not old_night(h) and a.get("day_pool_percentages"):
        out.append(a["day_pool_percentages"])
    return out


for a in (area, {"day_pool_percentages": "D", "night_pool_percentages": "N"}, {"wild_pool_percentages": "W"}, {"morning_pool_percentages": "M"}):
    check(all(gc.wild_pool_keys(a, at(h)) == old_keys(h, a) for h in range(24)), f"tables tried in the old order {sorted(a)}")
from src.states.overworld import route_encounters as _re
import inspect
check("game_clock.wild_pool_keys" in inspect.getsource(_re), "the encounters ask the clock")

print("5) Story conditions")
check(all(gc.time_condition("night", at(h)) == old_night(h) and gc.time_condition("day", at(h)) == (not old_night(h)) for h in range(24)), "time:night / time:day as before")
check(gc.time_condition("morning", at(6)) and not gc.time_condition("morning", at(12)), "time:morning")
check(gc.time_condition("evening,late_night", at(2)) and gc.time_condition("evening,late_night", at(18)) and not gc.time_condition("evening,late_night", at(12)), "several parts")
_real = gc.now
gc.now = lambda: at(22)
check(story.special_condition("time:night") is True, "the story asks the clock (time:night at 22:30)")
gc.now = lambda: at(7)
check(story.special_condition("time:morning") is True, "...and time:morning at 7:30")

print("6) Tints by the clock")
_rules = night_tint._RULES
root = getattr(getattr(g, "assets", None), "assets_dir", None) or "assets"
saved = night_tint._RULES.get(root)
night_tint._RULES[root] = [{"maps": ["TEST_MAP"], "parts": ["night", "late_night"], "tint": [0.5, 0.5, 0.9]},
                           {"maps": ["FLAG_MAP"], "flag": "x_night_flag"}]
gc.now = lambda: at(22)
check(night_tint.tint_for(g, "TEST_MAP") == (0.5, 0.5, 0.9), "a rule by parts tints the map at night")
gc.now = lambda: at(13)
check(night_tint.tint_for(g, "TEST_MAP") is None, "...and not by day")
check(night_tint.tint_for(g, "TEST_MAP", room="center") is None, "never in a room")
check(night_tint.tint_for(g, "FLAG_MAP") is None, "a flag rule: off while the flag is off")
story.story_flags["x_night_flag"] = True
check(night_tint.tint_for(g, "FLAG_MAP") == night_tint.NIGHT, "...on with its flag, any hour, as before")
story.story_flags.pop("x_night_flag", None)
if saved is None:
    night_tint._RULES.pop(root, None)
else:
    night_tint._RULES[root] = saved

print("7) One clock: Ultra Moon's 12-hour shift reaches every part")
gc.now = _real
_shift = gc.shift_hours
gc.shift_hours = lambda: 12
real_h = datetime.datetime.now().hour
check(gc.part() == gc.part((real_h + 12) % 24), "the parts follow the game's clock, shift and all")
gc.shift_hours = _shift
print(f"##### {fails} failures")
