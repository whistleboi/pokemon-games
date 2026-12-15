"""Prize money in Paldea as Scarlet / Violet pay it (F11, 12-12): the trainer's own rate from the game's file x their highest
level x 4 - a student at Lv. 8 $256, Tulip $8,100 (assets/data/paldea_prizes.json, made by kanto_handoff/paldea_rom_tools/
prize_rates.py). Looked up by name and level; a name at another level takes its nearest; a name Scarlet hasn't got, its
class's rate. Titans and other lone Pokemon pay nothing, as there."""
import json
import os

TITLES = ("Gym Trainer ", "Top Champion ", "Top ", "Champion ", "Director ", "Elite Four ", "Gym Leader ")
_DATA = None


def _data():
    global _DATA
    if _DATA is None:
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "paldea_prizes.json"), encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = {"rates": {}, "classes": {}}
        names = {}
        for k, rate in d["rates"].items():
            name, top = k.replace("\u2019", "'").rsplit("|", 1)
            names.setdefault(name, {})[int(top)] = rate
        _DATA = {"names": names, "classes": d["classes"]}
    return _DATA


def rate(name, cls, top):
    d = _data()
    if cls == "POKEMON":
        return 0
    name = str(name or "").replace("\u2019", "'")
    for t in TITLES:
        if name.startswith(t):
            name = name[len(t):]
            break
    by = d["names"].get(name)
    if by:
        return by[min(by, key=lambda lv: (abs(lv - top), lv))]
    return d["classes"].get(str(cls or ""), d["classes"].get("", 15))


def prize(story, name, cls, top):
    """The money for a win against this trainer, or None outside Paldea / for a wild Pokemon (the shared rule)."""
    try:
        if cls == "WILD" or str(story.get_current_region()).upper() != "PALDEA":
            return None
    except Exception:
        return None
    return rate(name, cls, top) * int(top) * 4
