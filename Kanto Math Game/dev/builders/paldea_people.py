"""Paldea's people (ROADMAP_PALDEA pilot, 12-06): fan-made 2D walking sheets for the live 3D Paldea, as Galar. Writes
assets/graphics/dungeon/characters/pd_<name>.png: Essentials 4 x 4 sheets of 64 px cells, an adult about 50 px tall (the engine
sizes pd_ people by SET_ADULT ("pd_", 50)).

Sources: the DeviantArt sheets Jordan saved in pokemon-games/sources/paldea (12-06), named by Jordan on cards (the
numbers are the files in name order). Already 4 x 4 x 64 px: copied as they are. Two are gifs with both versions'
clothes, frame 0 Violet (purple), frame 1 Scarlet (orange): Director Clavell and Clive -> pd_<name>_violet /
pd_<name>_scarlet. Penny's sheet is two sheets one above the other: Penny, then Cassiopeia with her hood up.
Peony's sheet is in the folder by mistake (Jordan: "he should not be there"): skipped.

    python dev/builders/paldea_people.py
"""
import os
import sys

from PIL import Image, ImageSequence
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import alola_people as ap    # noqa: E402  (where the sources folder is)

# file prefix (the DeviantArt id) -> our name (Jordan's answers 12-06)
SHEETS = {
    "dhq02tz": "ryme", "dhq04nq": "geeta", "dhq060a": "nemona", "dhqkxa1": "backpacker", "dhskkck": "sada",
    "dhskkne": "turo", "djeqm25": "artist", "djeqmpk": "dragon_tamer", "dlruqus": "iono", "dlruvyw": "katy",
    "dlruwfz": "tulip", "dlruwli": "grusha", "dlrv4rq": "arven", "dlrv6bc": ("penny", "cassiopeia"),
    "dlzjcsh": "brassius", "dlzjcya": "kofu", "dlzjd48": "larry", "dm65rzt": "clavell", "dm65som": "clive",
    "dmf3c3q": "tyme", "dmf3ccr": "salvatore", "dmkwcew": "hassel", "dmkwcqg": "saguaro", "dn98d2d": "raifort",
    "dn98jwn": "poppy", "dnfocuq": "rika",
}
SKIP = {"dlzje6z": "Peony (Galar's)"}
VERSIONS = ("violet", "scarlet")   # (a gif's frames, in order)


def main():
    src = os.path.join(os.path.dirname(ap._sources()), "paldea")
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    files = {f.split("-")[0]: f for f in os.listdir(src) if f.lower().endswith((".png", ".gif"))}
    wrote = []
    for key, name in SHEETS.items():
        im = Image.open(os.path.join(src, files[key]))
        if getattr(im, "n_frames", 1) > 1:
            for v, fr in zip(VERSIONS, ImageSequence.Iterator(im)):
                fr.convert("RGBA").crop((0, 0, 256, 256)).save(char_at(out, "pd_%s_%s.png" % (name, v)))
                wrote.append("%s_%s" % (name, v))
            continue
        im = im.convert("RGBA")
        if isinstance(name, tuple):   # (two sheets, one above the other)
            for i, n in enumerate(name):
                im.crop((0, im.height - 256, 256, im.height) if i else (0, 0, 256, 256)).save(
                    char_at(out, "pd_%s.png" % n))
                wrote.append(n)
            continue
        assert im.size == (256, 256), (key, im.size)
        im.save(char_at(out, "pd_%s.png" % name))
        wrote.append(name)
    print("wrote %d pd_ sheets: %s" % (len(wrote), ", ".join(wrote)))


if __name__ == "__main__":
    main()
