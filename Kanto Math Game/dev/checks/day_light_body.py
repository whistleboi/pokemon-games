# The light through the day on walked outdoor maps (12-14, Systems 2; Dev Map DN): src/world/day_light.py + assets/data/
# day_light.json. Johto's light is SoulSilver's own (data/arealight.narc, kanto_handoff/johto_map_tools/j_day_light.py):
# midday as drawn, a blue night, an orange dusk, blended so it never jumps; outdoors only; a story night wins; regions with
# no entry yet stay as drawn. Sinnoh's is Platinum's (the same table, kanto_handoff/sinnoh_map_tools/s_day_light.py).
#   bash dev/checks/run.sh day_light
import json
from src.states.overworld import CityState
from src.world import day_light as DL, night_tint as NT

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.day_night = True   # (Checks 12-14: harness_head keeps maps as drawn for every other suite; this one tests the light)
story.starting_region = "JOHTO"
data = json.load(open("assets/data/day_light.json", encoding="utf-8"))
H = lambda h, m=0: h * 60 + m   # noqa: E731

print("1) Johto's light from SoulSilver")
keys = (data.get("JOHTO") or {}).get("keys") or []
check(len(keys) >= 12 and "arealight" in data["JOHTO"].get("from", ""), f"SoulSilver's outdoor light set, {len(keys)} keys")
check(all(0 <= m < 1440 and len(v) == 3 and all(0 < c <= 1 for c in v) for m, v in keys), "every key a minute of the day and three multipliers in 0-1")
noon = DL.light(g, "JOHTO", None, H(13, 30))
check(noon is None, "13:30: as drawn (the game's brightest light is the map's own picture)")
night = DL.light(g, "JOHTO", None, H(2))
check(night and max(night) < 0.8 and night[2] > night[0] and night[2] > night[1], f"2:00: darker and blue ({night})")
dusk = DL.light(g, "JOHTO", None, H(18, 15))
check(dusk and dusk[0] > dusk[1] > dusk[2], f"18:15: the dusk is orange ({dusk})")
morn = DL.light(g, "JOHTO", None, H(6, 30))
check(morn and morn[2] > morn[0], f"6:30: SoulSilver's cool morning ({morn})")
steps = [DL.light(g, "JOHTO", None, m) or DL.DAY for m in range(0, 1440, 5)]
jump = max(max(abs(a - b) for a, b in zip(steps[i], steps[i - 1])) for i in range(len(steps)))
check(jump < 0.06, f"blended: never more than a small change in five minutes (largest {jump:.3f}), round midnight too")
check(DL.at([[0, [0.5, 0.5, 0.5]], [720, [1, 1, 1]]], 360) == (0.75, 0.75, 0.75), "halfway between two keys: halfway")
check(DL.at([[60, [0.4, 0.4, 0.4]], [1380, [0.6, 0.6, 0.6]]], 0) == (0.5, 0.5, 0.5), "  - across midnight as well")

print("2) Where it shows")
check(DL.light(g, "NO_SUCH_REGION", None, H(2)) is None, "a region with no light: as drawn")
check(DL.light(g, "JOHTO", "CHERRYGROVE_CITY", H(2)) is not None, "a Johto town outdoors: lit by the hour")
caves = [a for a, d in g.loader.area_data.get("STORY_PROGRESSION", {}).items() if str(d.get("battle_type")).lower() == "cave" and story.area_region(a) == "JOHTO"]
check(caves and all(DL.light(g, "JOHTO", a, H(2)) is None for a in caves), f"Johto's caves: never ({len(caves)}: {caves[:3]}...)")
story.day_night = False
check(DL.light(g, "JOHTO", None, H(2)) is None, "story.day_night False: always as drawn")
story.day_night = True


class _St:
    game, area_key, town_map, room = g, "CHERRYGROVE_CITY", {}, None


st = _St()
real = DL._minute
DL._minute = lambda t=None: float(H(2)) if t is None else real(t)   # (the clock held at 2:00 for the rest)
check(NT.of_state(st) == DL.light(g, "JOHTO", "CHERRYGROVE_CITY"), "the walkers' night_tint.of_state gives the hour's light")
st.room = "center"
check(NT.of_state(st) is None, "  - never in a room")
st.room = None
story.story_flags["_dl_test_night"] = True
st.town_map = {"night_tint": {"flag": "_dl_test_night", "tint": [0.2, 0.2, 0.5]}}
check(NT.of_state(st) == (0.2, 0.2, 0.5), "  - a story night wins over it")
story.story_flags.pop("_dl_test_night", None)
st.town_map = {}
cam = NT.dress(st, {"eye": (0, 0, 0)})
check(cam.get("night") == DL.light(g, "JOHTO", "CHERRYGROVE_CITY"), "the live camera carries it (cam['night']: lamps and windows stay lit)")


def settle(n=12):
    for _ in range(n):
        g.current_state.update(); g.current_state.draw()


def mean(surf):
    a = pygame.surfarray.array3d(surf)
    return tuple(float(a[..., i].mean()) for i in range(3))


print("3) In the game: Cherrygrove at 2:00 and at 13:30")
story.current_area_key = "CHERRYGROVE_CITY"; story.story_flags["visited_CHERRYGROVE_CITY"] = True
g.walk_town_pos = None; g.walk_town_room = None
g.change_state(CityState(g)); settle()
s = g.current_state
check(type(s).__name__ == "WalkTownState", f"Cherrygrove walked ({type(s).__name__})")
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(13, 30)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.85 and at_night[2] / max(1, sum(at_night)) > by_day[2] / max(1, sum(by_day)),
      f"darker and bluer at night ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")

print("4) Sinnoh: Platinum's light (the very same table as SoulSilver's)")
sk = (data.get("SINNOH") or {}).get("keys") or []
check(sk == keys and "Platinum" in data["SINNOH"].get("from", ""), f"Platinum's outdoor light set, as SoulSilver's ({len(sk)} keys)")
check(DL.light(g, "SINNOH", "TWINLEAF_TOWN", H(2)) == DL.light(g, "JOHTO", "CHERRYGROVE_CITY", H(2)), "2:00 in Twinleaf: Johto's night")
scaves = [a for a, d in g.loader.area_data.get("STORY_PROGRESSION", {}).items() if str(d.get("battle_type")).lower() in ("cave", "distortion") and story.area_region(a) == "SINNOH"]
check(scaves and all(DL.light(g, "SINNOH", a, H(2)) is None for a in scaves), f"Sinnoh's caves and the Distortion World: never ({len(scaves)})")
story.starting_region = "SINNOH"
story.current_area_key = "TWINLEAF_TOWN"; story.story_flags["visited_TWINLEAF_TOWN"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(2)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(13, 30)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.85, f"Twinleaf walked: darker at 2:00 than at 13:30 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("5) Unova: Black 2's light, moving with the season")
import datetime as _dt
us = (data.get("UNOVA") or {}).get("seasons") or {}
check(sorted(us) == ["AUTUMN", "SPRING", "SUMMER", "WINTER"] and "Black 2" in data["UNOVA"].get("from", ""), f"Black 2's outdoor light, a set per season ({sorted(us)})")
check(all(len({m for m, _v in k}) == len(k) >= 12 and all(0 < c <= 1 for _m, v in k for c in v) for k in us.values()), "each season: twelve keys or more, one per minute, multipliers in 0-1")
D = lambda mo, h, mi=0: _dt.datetime(2026, mo, 1, h, mi)   # noqa: E731  (Black 2's month -> season: Feb summer, Apr winter)
su, wi = DL.light(g, "UNOVA", "ASPERTIA_CITY", D(2, 20, 30)), DL.light(g, "UNOVA", "ASPERTIA_CITY", D(4, 20, 30))
check(su and su[0] > su[2] * 1.5, f"a summer 20:30 in Aspertia: still the orange evening {su}")
check(wi and wi[2] > wi[0], f"a winter 20:30: already the blue night {wi}")
sp6, wi6 = DL.light(g, "UNOVA", "ASPERTIA_CITY", D(1, 6, 30)), DL.light(g, "UNOVA", "ASPERTIA_CITY", D(4, 6, 30))
check(sum(sp6) > sum(wi6), f"6:30: spring's morning brighter than winter's night ({round(sum(sp6), 2)} vs {round(sum(wi6), 2)})")
ucaves = [a for a, d in g.loader.area_data.get("STORY_PROGRESSION", {}).items() if str(d.get("battle_type")).lower() == "cave" and story.area_region(a) == "UNOVA"]
check(ucaves and all(DL.light(g, "UNOVA", a, D(1, 2)) is None for a in ucaves), f"Unova's caves: never ({len(ucaves)})")
story.starting_region = "UNOVA"; story.story_flags["unova_version"] = "BLACK_2"   # (past the Black 2 / White 2 choice)
story.current_area_key = "ASPERTIA_CITY"; story.story_flags["visited_ASPERTIA_CITY"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(2)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(15, 30)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.8, f"Aspertia walked: darker at 2:00 than at 15:30 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("6) Kalos: X's field lights, the sun's and the night's")
kk = (data.get("KALOS") or {}).get("keys") or []
check(len(kk) >= 8 and "a/0/6/6" in data["KALOS"].get("from", ""), f"X's field light: {len(kk)} keys")
check(DL.light(g, "KALOS", "VANIVILLE_TOWN", H(14)) is None, "14:00: as drawn (X's sun light)")
kn = DL.light(g, "KALOS", "VANIVILLE_TOWN", H(23))
check(kn and kn[0] < 0.6 and kn[2] > kn[1] > kn[0], f"23:00: X's night light, darker and blue {kn}")
ke = DL.light(g, "KALOS", "VANIVILLE_TOWN", H(19))
check(ke and sum(kn) < sum(ke) < 3, f"19:00 (evening): between the two {ke}")
check(DL.light(g, "KALOS", None, H(20, 40)) == ke and DL.light(g, "KALOS", None, H(21)) == kn, "evening lasts till 21:00, then the night (Gen VI's hours)")
check(DL.light(g, "KALOS", None, H(10, 30)) == ke and DL.light(g, "KALOS", None, H(11)) is None, "morning 4:00-11:00, then the day")
story.starting_region = "KALOS"; story.story_flags["kalos_version"] = "X"   # (past the X / Y choice)
story.current_area_key = "VANIVILLE_TOWN"; story.story_flags["visited_VANIVILLE_TOWN"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(14)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.85, f"Vaniville walked: darker at 23:00 than at 14:00 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("7) Alola: Ultra Moon's own light curves")
ak = (data.get("ALOLA") or {}).get("keys") or []
check(len(ak) >= 12 and "GFBENV" in data["ALOLA"].get("from", ""), f"Ultra Moon's outside light record: {len(ak)} keys")
check(DL.light(g, "ALOLA", "IKI_TOWN", H(13)) is None, "13:00: as drawn")
an = DL.light(g, "ALOLA", "IKI_TOWN", H(23))
check(an and an[2] > an[1] > an[0] and an[0] < 0.4, f"23:00: the game's dark blue night {an}")
ad = DL.light(g, "ALOLA", "IKI_TOWN", H(17, 34))
check(ad and ad[0] > 0.9 and ad[2] < 0.5, f"17:34: the orange dusk {ad}")
check(DL.light(g, "ALOLA", None, H(18, 30)) == an and sum(DL.light(g, "ALOLA", None, H(7))) > sum(an) + 1, "night from 18:00, dawn by 7:00 (Gen VII's hours)")
story.starting_region = "ALOLA"; story.story_flags["alola_version"] = "ULTRA_MOON"   # (past the version choice)
story.current_area_key = "IKI_TOWN"; story.story_flags["visited_IKI_TOWN"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(13)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.75, f"Iki Town walked: darker at 23:00 than at 13:00 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("8) Galar: Shield's field sun lights")
gk = (data.get("GALAR") or {}).get("keys") or []
check(len(gk) >= 8 and "lightpreset" in data["GALAR"].get("from", ""), f"Shield's light presets: {len(gk)} keys")
check(DL.light(g, "GALAR", "POSTWICK", H(14)) is None and DL.light(g, "GALAR", "POSTWICK", H(8)) is None, "8:00 and 14:00: as drawn (Shield's morning is its day)")
ge = DL.light(g, "GALAR", "POSTWICK", H(19, 30))
check(ge and ge[0] > ge[1] > 0.5 and ge[0] > ge[2], f"19:30: the warm evening {ge}")
gn = DL.light(g, "GALAR", "POSTWICK", H(23))
check(gn and gn[2] > gn[1] > gn[0] and gn[0] < 0.5, f"23:00: the blue night {gn}")
check(DL.light(g, "GALAR", None, H(5, 50)) == gn and DL.light(g, "GALAR", None, H(20, 20)) == gn, "night 20:00-6:00 (Sword and Shield's hours)")
story.starting_region = "GALAR"; story.story_flags["galar_version"] = "SHIELD"
story.current_area_key = "POSTWICK"; story.story_flags["visited_POSTWICK"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(14)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.8, f"Postwick walked: darker at 23:00 than at 14:00 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("9) Paldea: Scarlet's sun through the day")
pk = (data.get("PALDEA") or {}).get("keys") or []
check(len(pk) >= 8 and "master.trlgt" in data["PALDEA"].get("from", ""), f"Scarlet's master light file: {len(pk)} keys")
check(DL.light(g, "PALDEA", "LOS_PLATOS", H(12)) is None and DL.light(g, "PALDEA", "LOS_PLATOS", H(16)) is None, "8:00-17:00: as drawn")
pe = DL.light(g, "PALDEA", "LOS_PLATOS", H(18, 30))
check(pe and pe[0] > pe[1] > pe[2], f"18:30: the orange evening {pe}")
pn = DL.light(g, "PALDEA", "LOS_PLATOS", H(23))
check(pn and pn[2] > pn[1] > pn[0] and pn[0] < 0.4, f"23:00: the blue night {pn}")
pm = DL.light(g, "PALDEA", None, H(6, 30))
check(pm and pn[0] < pm[0] < 1.0, f"6:30: dawn between night and day {pm}")
story.starting_region = "PALDEA"; story.story_flags["paldea_version"] = "SCARLET"
story.current_area_key = "LOS_PLATOS"; story.story_flags["visited_LOS_PLATOS"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(12)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.8, f"Los Platos walked: darker at 23:00 than at noon ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("10) Hisui: Legends: Arceus's light, area by area")
he = data.get("HISUI") or {}
check(len(he.get("sets") or {}) >= 6 and "light.gfpak" in he.get("from", ""), f"an area light set each: {sorted(he.get('sets') or {})}")
check("lifted" in he.get("from", "") and he.get("maps", {}).get("ASPIRATION_HILL") == "ha_area01" and he.get("maps", {}).get("ARENAS_APPROACH") == "ha_area05",
      "maps take their area's set by their scene's sky; lifted for the game's exposure (Jordan: Lifted)")
check(DL.light(g, "HISUI", "ASPIRATION_HILL", H(15)) is None and DL.light(g, "HISUI", "HISUI_JUBILIFE", H(14)) is None, "12:00-18:00: as drawn")
hm = DL.light(g, "HISUI", "ASPIRATION_HILL", H(8))
check(hm and all(0.6 < c < 0.95 for c in hm), f"8:00: the softer morning {hm}")
hv = DL.light(g, "HISUI", "ASPIRATION_HILL", H(19, 30))
check(hv and hv[0] > hv[1] > hv[2], f"19:30: the orange evening {hv}")
hn = DL.light(g, "HISUI", "ASPIRATION_HILL", H(23)); hi = DL.light(g, "HISUI", "ARENAS_APPROACH", H(23))
check(hn and hi and sum(hi) > sum(hn), f"23:00: the Icelands' snow night lighter than the Fieldlands' ({hi} vs {hn})")
check(DL.light(g, "HISUI", "HISUI_JUBILIFE", H(23)) == tuple(he["keys"][0][1]), "Jubilife (no scene of its own name): the entry's own keys, Jubilife's area")
story.starting_region = "HISUI"
story.current_area_key = "HISUI_JUBILIFE"; story.story_flags["visited_HISUI_JUBILIFE"] = True; story.story_flags["hi_village_seen"] = True
g.walk_town_pos = None; g.walk_town_room = None
DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
g.change_state(CityState(g)); settle()
at_night = mean(g.screen)
DL._minute = lambda t=None: float(H(14)) if t is None else real(t)
settle(4)
by_day = mean(g.screen)
check(sum(at_night) < sum(by_day) * 0.8, f"Jubilife walked: darker at 23:00 than at 14:00 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)})")
DL._minute = real

print("11) The gentle cycle: Kanto, Hoenn, Orre, Orange (their games had no day and night)")
check(all((data.get(r) or {}).get("use") == "GENTLE" for r in ("KANTO", "HOENN", "ORRE", "ORANGE")), "the four use GENTLE")
gn = DL.light(g, "KANTO", None, H(23))
check(gn and gn[2] > gn[0] and all(DL.light(g, r, None, H(23)) == gn for r in ("HOENN", "ORRE", "ORANGE")), f"23:00: one soft blue night {gn}")
_sourced = [min(DL.at(DL.keys_of(data[r]), m)[0] for m in range(0, 1440, 15)) for r in ("JOHTO", "UNOVA", "KALOS", "ALOLA", "GALAR", "PALDEA")]
check(gn[0] > max(_sourced), f"  - milder than every game's own night (darkest red {round(max(_sourced), 3)})")
check(DL.light(g, "HOENN", None, H(12)) is None and DL.light(g, "ORANGE", None, H(17)) is None, "7:00-18:30: as drawn")
ge = DL.light(g, "ORRE", None, H(19, 30))
check(ge and ge[0] > ge[2], f"19:30: a light warm dusk {ge}")
for region, town_key, flag in (("KANTO", "PALLET_TOWN", None), ("HOENN", "LITTLEROOT_TOWN", ("hoenn_version", "OMEGA_RUBY"))):
    story.starting_region = region
    if flag:
        story.story_flags[flag[0]] = flag[1]
    story.current_area_key = town_key; story.story_flags["visited_" + town_key] = True
    g.walk_town_pos = None; g.walk_town_room = None
    DL._minute = lambda t=None: float(H(23)) if t is None else real(t)
    g.change_state(CityState(g)); settle()
    at_night = mean(g.screen)
    DL._minute = lambda t=None: float(H(14)) if t is None else real(t)
    settle(4)
    by_day = mean(g.screen)
    check(sum(at_night) < sum(by_day) * 0.9, f"{town_key} walked: darker at 23:00 ({tuple(round(c) for c in at_night)} vs {tuple(round(c) for c in by_day)}, {type(g.current_state).__name__})")
    DL._minute = real

print(f"##### {len(fails)} failures")
