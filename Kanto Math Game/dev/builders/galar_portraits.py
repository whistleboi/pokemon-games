"""Galar's trainer class portraits (12-07; Jordan: 2D fan-made Gen 8 sprites): the sprites dev/builders/town_maps/galar_looks.py
names, from Pokemon Showdown's credited trainer sprites (play.pokemonshowdown.com/sprites/trainers; CREDITS.md), saved as
assets/sprites/trainers/sd_<name>.png. Only the missing ones are fetched (--force: all again).

    python -I dev/builders/galar_portraits.py
"""
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "town_maps"))
import galar_looks as L

OUT = os.path.join(GAME, "assets", "sprites", "trainers")
URL = "https://play.pokemonshowdown.com/sprites/trainers/%s.png"


def main():
    got, bad = 0, []
    for name in L.sprites():
        out = os.path.join(OUT, L.picture(name))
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


if __name__ == "__main__":
    main()
