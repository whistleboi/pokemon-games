"""Paldea's trainer battle pictures (12-12, F7; Jordan: Showdown's Gen 9 set): the sprites dev/builders/town_maps/paldea_looks.py
names, from Pokemon Showdown's credited trainer sprites (play.pokemonshowdown.com/sprites/trainers; CREDITS.md), saved unedited
as assets/graphics/sprites/trainers/sd_<name>.png. Only the missing ones are fetched (--force: all again).

    python -I dev/builders/paldea_portraits.py
"""
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "town_maps"))
import paldea_looks as L   # noqa: E402

OUT = os.path.join(GAME, "assets", "graphics", "sprites", "trainers")
URL = "https://play.pokemonshowdown.com/sprites/trainers/%s.png"


def main():
    got, bad = 0, []
    for name in L.sprites():
        out = os.path.join(OUT, L.picture(name))
        if not os.path.exists(out) or "--force" in sys.argv:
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
    print(got, "of", len(L.sprites()), "sprites; missing:", bad)


if __name__ == "__main__":
    main()
