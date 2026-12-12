"""The Black Fog's battle pictures, front and back, from the same shape as its walking sheets (draw_black_fog_walk.py):
python dev/builders/draw_black_fog_battle.py [sprites/pokemon folder]"""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "model_walks")]
from draw_black_fog_walk import INKS, hollow
from make import BLENDER
from pixel_lib import Sheet
from usum import unpack

INKS = {**INKS, "r": ((2, 3, 4), ["9a90b0"] * 4, ["9a90b0"] * 4, "", "", .01)}


def face(o, view, step):
    """By hand: a pinprick pupil in each eye."""
    if view != "front":
        for q in [q for q in o if o[q][0] == "m"]:
            o[q] = ("b", 1)
        return
    hollow(o, 14)
    left = {p for p in o if o[p][0] == "e"}
    while left:
        eye, todo = [], [left.pop()]
        while todo:
            p = todo.pop(); eye.append(p)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = (p[0] + i, p[1] + j)
                    if q in left:
                        left.discard(q); todo.append(q)
        if len(eye) < 6:
            continue
        cx, cy = (round(sum(p[k] for p in eye) / len(eye)) for k in (0, 1))
        for i in range(-1, 3):
            for j in range(-1, 3):
                if o.get((cx + i, cy + j), "-")[0] == "e":
                    o[cx + i, cy + j] = ("p", 0) if 0 <= i < 2 and 0 <= j < 2 else ("r", 0) if i in (0, 1) or j in (0, 1) else ("e", 2)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else HERE + "/../../assets/graphics/sprites/pokemon"
    with tempfile.TemporaryDirectory() as tmp:
        for d in ("model", "shots"):
            os.makedirs(f"{tmp}/{d}")
        unpack(93, 0)(tmp + "/model")
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", HERE + "/model_walks/fog_shoot.py",
                            "--", tmp + "/model", tmp + "/shots"], env={**os.environ, "FOG": "battle"}, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
        s = Sheet(tmp + "/shots", 96, INKS, jump=.2, same=.3, touch=face)
        os.makedirs(out + "/back", exist_ok=True)
        s.paint(s.drawn("front0"), 0).save(out + "/10501.png"); s.paint(s.drawn("back0"), 0).save(out + "/back/10501.png")
    print("10501: front and back")
