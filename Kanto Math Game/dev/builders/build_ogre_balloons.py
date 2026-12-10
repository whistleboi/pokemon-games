"""Ogre Oustin's balloons from Scarlet itself (Jordan 12-09: "use the actual ogerpon balloon assets"): the game's own
ogre balloon model, chara/model_ob/ob1010_onibaloon/ob1010_00.trmdl, drawn from the front with each of its four
textures (its .trmmt's material sets: normal = obj_00, tex_00..02 = obj_00_00..02) into a sprite each:
assets/graphics/ogre_oustin/balloon_<n>.png, n as the file orders them. Which mask each is (its colour) is read off the picture
and written to assets/graphics/ogre_oustin/balloons.json ({"0": [r, g, b], ...}); the game matches them to its four colours.

Needs Jordan's Scarlet files and kanto_handoff/paldea_rom_tools (svpak, svmodel). Run from the game folder:
    python dev/builders/build_ogre_balloons.py"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

TOOLS = r"C:\Users\Dad\Games\Python Games\pokemon-games\kanto_handoff\paldea_rom_tools"
sys.path.insert(0, TOOLS)
import svmodel  # noqa: E402

DIR = "chara/model_ob/ob1010_onibaloon/"
ALBEDO = ["ob1010_00_obj_00_alb.bntx", "ob1010_00_obj_00_00_alb.bntx", "ob1010_00_obj_00_01_alb.bntx",
          "ob1010_00_obj_00_02_alb.bntx"]
SIZE = 256        # (px: the sprite's height)
TURN = 0.0        # (degrees about the upright: 0 = the mask's face toward you)


def tex(path):
    return np.asarray(svmodel.texture(DIR + path, 1024), np.float32) / 255.0


def draw(model, alb, ao, turn=TURN):
    pos = np.concatenate([p["pos"] for p in model["parts"]])
    uv = np.concatenate([p["uv"] for p in model["parts"]])
    tris, at = [], 0
    for p in model["parts"]:
        tris.append(p["idx"].reshape(-1, 3) + at)
        at += len(p["pos"])
    tris = np.concatenate(tris)
    a = math.radians(turn)
    x = pos[:, 0] * math.cos(a) + pos[:, 2] * math.sin(a)
    z = -pos[:, 0] * math.sin(a) + pos[:, 2] * math.cos(a)
    y = pos[:, 1]
    lo, hi = np.array([x.min(), y.min()]), np.array([x.max(), y.max()])
    k = (SIZE - 8) / max(hi - lo)
    W = int((hi[0] - lo[0]) * k) + 8
    sx, sy = (x - lo[0]) * k + 4, (hi[1] - y) * k + 4
    rgb = np.zeros((SIZE, W, 3), np.float32)
    alpha = np.zeros((SIZE, W), np.float32)
    depth = np.full((SIZE, W), -1e9, np.float32)
    light = np.array([-0.35, 0.55, 0.75]); light /= np.linalg.norm(light)
    th, tw = alb.shape[:2]
    ah, aw = ao.shape[:2]
    for t in tris:
        P = np.stack([sx[t], sy[t]], 1)
        n = np.cross(np.array([x[t[1]] - x[t[0]], y[t[1]] - y[t[0]], z[t[1]] - z[t[0]]]),
                     np.array([x[t[2]] - x[t[0]], y[t[2]] - y[t[0]], z[t[2]] - z[t[0]]]))
        nl = np.linalg.norm(n)
        if nl < 1e-12:
            continue
        n /= nl
        shade = 0.55 + 0.45 * abs(float(n @ light))
        x0, y0 = np.floor(P.min(0)).astype(int)
        x1, y1 = np.ceil(P.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, SIZE - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, ay_), (bx, by), (cx, cy) = P
        d = (by - cy) * (ax_ - cx) + (cx - bx) * (ay_ - cy)
        if abs(d) < 1e-9:
            continue
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d
        w1 = ((cy - ay_) * (gx - cx) + (ax_ - cx) * (gy - cy)) / d
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue
        zz = w0 * z[t[0]] + w1 * z[t[1]] + w2 * z[t[2]]
        sub = depth[y0:y1 + 1, x0:x1 + 1]
        win = inside & (zz > sub)
        if not win.any():
            continue
        u = w0 * uv[t[0], 0] + w1 * uv[t[1], 0] + w2 * uv[t[2], 0]
        v = w0 * uv[t[0], 1] + w1 * uv[t[1], 1] + w2 * uv[t[2], 1]
        tu = np.clip((u % 1.0) * tw, 0, tw - 1).astype(int)
        tv = np.clip((v % 1.0) * th, 0, th - 1).astype(int)   # (trinity.load turned V already: the top row first)
        col = alb[tv, tu, :3]
        occ = ao[np.clip((v % 1.0) * ah, 0, ah - 1).astype(int), np.clip((u % 1.0) * aw, 0, aw - 1).astype(int), 0]
        col = col * (0.6 + 0.4 * occ)[..., None] * shade
        sub[win] = zz[win]
        rgb[y0:y1 + 1, x0:x1 + 1][win] = col[win]
        alpha[y0:y1 + 1, x0:x1 + 1][win] = 1.0
    out = np.dstack([np.clip(rgb, 0, 1) * 255, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    model = svmodel.load(DIR + "ob1010_00.trmdl")
    ao = tex("ob1010_00_obj_00_ao.bntx")
    out = os.path.join("assets", "graphics", "ogre_oustin")
    os.makedirs(out, exist_ok=True)
    cols = {}
    for i, name in enumerate(ALBEDO):
        img = draw(model, tex(name), ao, float(os.environ.get("TURN", TURN)))
        img.save(os.path.join(out, f"balloon_{i}.png"))
        px = np.asarray(img).reshape(-1, 4)
        px = px[px[:, 3] > 0][:, :3].astype(int)
        sat = px.max(1) - px.min(1)
        main_c = px[sat >= np.percentile(sat, 60)].mean(0) if len(px) else np.zeros(3)
        cols[str(i)] = [int(c) for c in main_c]
        print(f"balloon_{i}.png {img.size} colour {cols[str(i)]}")
    with open(os.path.join(out, "balloons.json"), "w", encoding="utf-8") as f:
        json.dump(cols, f, indent=1)


if __name__ == "__main__":
    main()
