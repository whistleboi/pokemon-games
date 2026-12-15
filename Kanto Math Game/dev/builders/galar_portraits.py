"""Galar's trainer class portraits (12-07; Jordan: 2D fan-made Gen 8 sprites): the sprites dev/builders/town_maps/galar_looks.py
names, from Pokemon Showdown's credited trainer sprites (play.pokemonshowdown.com/sprites/trainers; CREDITS.md), saved as
assets/graphics/sprites/trainers/sd_<name>.png. Only the missing ones are fetched (--force: all again).

    python -I dev/builders/galar_portraits.py
"""
import os
import sys
import urllib.request
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "town_maps"))
import galar_looks as L

OUT = os.path.join(GAME, "assets", "graphics", "sprites", "trainers")
URL = "https://play.pokemonshowdown.com/sprites/trainers/%s.png"


def main():
    got, bad = 0, []
    for name in L.sprites():
        out = os.path.join(OUT, L.picture(name))
        if name.endswith(".png"):   # (the game's own pictures, not Showdown's: Black 2's classes, Rose, Oleana)
            got += os.path.exists(out)
            continue
        if os.path.exists(out) and "--force" not in sys.argv:
            got += 1
            continue
        try:
            req = urllib.request.Request(URL % name, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=30).read()
        except Exception as ex:
            bad.append((name, str(ex)))
            continue
        if not data.startswith(b"\x89PNG"):
            bad.append((name, "not a PNG"))
            continue
        with open(out, "wb") as f:
            f.write(data)
        got += 1
    print(got, "of", len(L.sprites()), "sprites;", "missing:", bad)
    print("route trainers:", area_data(), "sprites changed; walking sheets:", walk_sheets())


def area_data():
    """The walked routes' trainers (assets/data/galar_area_data.json trainer_pool) take their class's sprite as the maps' do
    (town_maps/galar.py _class_portraits). Only the "sprite" values change, in place: the file's own layout stays."""
    import json
    import re
    path = os.path.join(GAME, "assets", "data", "galar_area_data.json")
    raw = open(path, "rb").read().decode("utf-8")
    sp = json.loads(raw).get("STORY_PROGRESSION", {})
    todo = []
    for _a, v in sp.items():
        for t in v.get("trainer_pool") or []:
            new = L.pick(t.get("class"), t.get("name"), t.get("sprite"))
            if new and new != t.get("sprite"):
                todo.append((t["name"], t["sprite"], new))
    pos, out, n = 0, [], 0
    for name, old, new in todo:   # (in the file's order: each name, then its own "sprite" after it)
        i = raw.index(json.dumps(name), pos)
        m = re.compile(r'"sprite":\s*%s' % re.escape(json.dumps(old))).search(raw, i)
        assert m and raw.find("}", i) > m.start(), (name, old)
        out.append(raw[pos:m.start()] + '"sprite": ' + json.dumps(new))
        pos, n = m.end(), n + 1
    if n:
        open(path, "wb").write((("".join(out)) + raw[pos:]).encode("utf-8"))
    return n


def walk_sheets():
    """Each battle sprite's walking sheet on the maps: assets/data/dungeon_sprites.json "trainers_GALAR" (the engine's
    per-region table, dungeon.py _trainer_img), from galar_looks.WALK. Only that key is rewritten."""
    import json
    path = os.path.join(GAME, "assets", "data", "dungeon_sprites.json")
    raw = open(path, "rb").read().decode("utf-8-sig")
    d = json.loads(raw)
    table = L.walk_sheets()
    chars = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    lost = [v for v in table.values() if not os.path.exists(char_at(chars, v))]
    assert not lost, lost
    if d.get("trainers_GALAR") == table:
        return len(table)
    import re
    nl = "\r\n" if "\r\n" in raw else "\n"
    block = '"trainers_GALAR": {' + nl + ("," + nl).join("    %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in sorted(table.items())) \
        + nl + "  }"
    if '"trainers_GALAR"' in raw:   # (this key's own block, as written here before)
        raw = re.sub(r'"trainers_GALAR": \{.*?\n  \}', lambda _m: block, raw, count=1, flags=re.S)
    else:   # (the file's other keys stay as they are: the new key goes in before the closing brace)
        end = raw.rstrip().rfind("}")
        raw = raw[:end].rstrip() + "," + nl + "  " + block + nl + raw[end:]
    assert json.loads(raw)["trainers_GALAR"] == table
    open(path, "wb").write(raw.encode("utf-8"))
    return len(table)


if __name__ == "__main__":
    main()
