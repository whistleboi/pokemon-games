"""Kanto's walkable maps for dev/builders/build_town_maps.py: every one rebuilt from the FireRed file by the Hoenn method
(firered.py, written by kanto_handoff/kanto_rom_tools/kgen.py: change a map there and rerun it, not here). The hand-drawn
maps that were here and frlg.py's first FireRed pass were all replaced by those, and deleted 11-16 (git history has them)."""
from .firered import KANTO as _FIRERED

MAPS = dict(_FIRERED)

# Faraway Island opened up for its Omega Ruby remake (12-07, the Hoenn pilot: oras_remake.py), last.
from . import oras_remake as _REMAKE  # noqa: E402
_REMAKE.apply(MAPS)

# HeartGold / SoulSilver's incenses on Kanto's ground (12-17): Rose on Route 15, Sea and Odd in Cerulean Cave, Rock in Diglett's
# Cave, Luck in Vermilion. (map, floor, x, y, the route's own figure: pokemon_area_data.json's route_menu - or a person)


def _add_ball(m, x, y, who):
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    assert m["art"][y][x] == ".", (who, x, y, m["art"][y][x])
    m["art"] = [r[:x] + "N" + r[x + 1:] if b == y else r for b, r in enumerate(m["art"])]
    m.setdefault("people", []).insert(sum(1 for t in ns if t < (y, x)), who)


_add_ball(MAPS["KANTO_ROUTE_15"], 45, 14, "ROSE INCENSE")
for _f, _x, _y, _n in ((0, 33, 10, "SEA INCENSE"), (1, 30, 3, "ODD INCENSE")):
    _add_ball(MAPS["CERULEAN_CAVE"]["floors"][_f], _x, _y, _n)
    MAPS["CERULEAN_CAVE"]["figure_floors"][_n] = _f
_add_ball(MAPS["DIGGLETT_CAVE"]["floors"][1], 47, 38, "ROCK INCENSE")
MAPS["DIGGLETT_CAVE"].setdefault("figure_floors", {})["ROCK INCENSE"] = 1
_add_ball(MAPS["VERMILLION_CITY"], 10, 19, {
    "text": "LUCK INCENSE", "action": "EVENT", "no_tag": True, "found": True, "flag_condition": "not got_luckincense_vermilion",
    "event": {"lines": ["A Luck Incense, blown in on the sea wind!"], "gift_item": {"LUCK_INCENSE": 1}, "flag": "got_luckincense_vermilion"},
    "_look": "sheet:b2_item_ball.png"})
