"""A walking sheet from a 3D model: unpack it, shoot it in Blender, draw the pixels (shoot_lib.py, pixel_lib.py)."""
import glob, os, subprocess, tempfile, zipfile

from pixel_lib import Sheet

HOME = "C:/Users/Dad/Games/Python Games/pokemon-games/"
BLENDER = HOME + "kanto_handoff/tools/blender/blender.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "../../../assets/graphics/dungeon/followers")


def make(name, model, shoot, cell, inks, argv=(), unpack=None, **how):
    """model: a zip in sources/ (or unpack(folder) puts the model's files there). argv: [out folder] [a folder that keeps the pictures]"""
    out = argv[0] if argv else OUT
    with tempfile.TemporaryDirectory() as tmp:
        if len(argv) > 1:
            tmp = argv[1]
        src, shots = tmp + "/model", tmp + "/shots"
        os.makedirs(src, exist_ok=True); os.makedirs(shots, exist_ok=True)
        if unpack:
            unpack(src)
        else:
            zipfile.ZipFile(HOME + "sources/" + model).extractall(src)
            src = os.path.dirname(glob.glob(src + "/**/*.fbx", recursive=True)[0])
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", f"{HERE}/{shoot}", "--", src, shots, name],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])
        normal, shiny = Sheet(shots, cell, inks, **how).sheets()
    os.makedirs(out + "/shiny", exist_ok=True)
    normal.save(f"{out}/{name}.png"); shiny.save(f"{out}/shiny/{name}.png")
    print(name + ": normal and shiny")
