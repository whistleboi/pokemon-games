"""Galar's people (ROADMAP_GALAR pilot, 12-06): fan-made 2D walking sheets for the live 3D Galar, as Hisui. Writes
assets/graphics/dungeon/characters/gl_<name>.png: Essentials 4 x 4 sheets of 64 px cells, an adult about 54 px tall (Hisui's
size: the engine sizes gl_ people by SET_ADULT ("gl_", 54)).

Sources (credited in CREDITS.md): Zender1752's DeviantArt Sword / Shield overworld sheets saved by Jordan in
pokemon-games/sources/galar ("free use, credit appreciated"), cut by hisui_people.zender (big 3 x 4 grid on a flat colour).
Bea's JPEG (269 x 417) is laid out differently - the cutter misreads it: cut by hand for batch 6.
The trainer-class PNGs there (trCafemaster ...) are added when a batch needs them. Who still needs a sheet:
kanto_handoff/galar_check/PEOPLE_LOOKS.md (Jordan gathers; stand-ins until close). Jordan's Gemini-made sheets
(12-08): gemini() below.

    python dev/builders/galar_people.py
"""
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import alola_people as ap    # noqa: E402
import hisui_people as hp    # noqa: E402  (the Zender cutter, 54 px adults)

ZENDER = {
    "victor": "pokemon_sword_shield_male_mc_overworld_sprite_by_zender1752_ddfgneo-fullview.jpg",
    "gloria": "pokemon_sword_shield_female_mc_overworld_sprite_by_zender1752_dd0xauu-fullview.jpg",
    "hop": "pokemon_sword_shield_hop_overworld_sprite_by_zender1752_ddfyhnz-fullview.jpg",
    "leon": "poekmon_sw_sh_leon_overworld_sprite_commission__by_zender1752_df8qnn0-fullview.jpg",
    "sonia": "pokemon_sword_shield_sonia_overworld_sprite_by_zender1752_ddf8w6c-fullview.jpg",
    "sonia_prof": "pokemon_swsh_sonia_pofessor_overworld_sprite_by_zender1752_de7ulnr-fullview.jpg",
    "marnie": "pokemon_sword_shield_marnie_overworld_sprite_by_zender1752_ddl0zk0-fullview.jpg",
    "nessa": "pokemon_swsh_nessa_overworld_sprite_by_zender1752_ddw2cts-fullview.jpg",
    "klara": "pokemon_sword_shield_klara_overworld_sprite_by_zender1752_de60ezk-fullview.jpg",
    "rose": "pokemon_swsh_chairman_rose_overworld_sprite_by_zender1752_ddyn5o3-fullview.jpg",
    "oleana": "pokemon_swsh_oleana_overworld_sprite_by_zender1752_ddyq9d4-fullview.jpg",
    "lass": "pokemon_sword_shield_lass_tranier_overworld_sprite_by_zender1752_dd110v0-fullview.jpg",
}


# Jordan's later sheets (12-06 evening; DeviantArt uploads named by their ids, CREDITS.md): already 4 x 4 walking sheets
# of 64 px cells, see-through, adults 48-60 px with hair - copied as they are. Opal's is one column of four facings beside
# her portrait on black: the column is cut, its background flood-filled away from the edges (her black outline stays),
# and each facing repeated across its row (she stands still).
PLAIN = {
    "milo": "dfz1jsv-eea509d2-6885-4b6a-acc5-b47646bf81a6.png",
    "yell_f": "dg3t5z5-80fa9216-5a45-416d-8318-ca51e2021d57.png",
    "yell_m": "dg3t620-b3faa2df-0535-40ea-b4e3-1fe5727bd3fe.png",
    "kabu": "dgvhizp-ccf1b263-61bb-409a-b6ce-d4145b5a0e71.png",
    "raihan": "dlzjdyn-7399c8bb-c222-45be-92b7-9d93ebbee60e.png",
    "piers": "dlzjens-6f852a8c-2b9d-48d7-9ae3-0d2565c1609a.png",
    "allister": "dmu6gya-1dc5cd93-57f6-4fc1-8057-fd12069aad3a.png",
    "bede": "dmu6hb1-fc186ea9-d2b8-4b9e-8483-e3debb6fe42f.png",
    "melony": "dmyvbyz-0d0cd3f2-059a-40c5-ae36-e6885f4281e3.png",
    # (12-07, Jordan named them: the Crown Tundra's Peony, the Isle's Mustard - day to day, in battle, as the old
    #  Champion -, Avery, a woman doctor, Ryme)
    "peony": "dlzje6z-4a89e610-13c2-4475-ad74-da41771e6669.png",
    "mustard": "dn98lwd-0b61c740-15eb-411b-afa8-dc8bee6a7dc6.png",
    "mustard_battle": "dn98mq2-01e410c1-ea07-4b3e-8263-19914548e3bb.png",
    "mustard_champion": "dn98mu9-fbe24be4-553c-4344-b554-465234908bad.png",
    "avery": "dn98kjw-255e6a69-5272-4499-926c-d36d0e84158f.png",
    "doctor_f": "dmknh76-df5f53f9-f5ea-4e34-9a19-6ef049db713c.png",
    "ryme": "dhq026k-0d7209ab-bbd2-4b17-ae67-8bc0de9c14ab.png",
    # (the Sword / Shield trainer-class sheets Jordan saved beside them, 4 x 4 as given)
    "cafemaster": "trCafemaster.png", "cameraman": "trCameraman.png", "dancer_f": "trDancer_F.png",
    "doctor_f2": "trDocotrF.png", "doctor_m": "trDoctorM.png", "fisher_f": "trFisherF.png",
    "gentleman": "trGentleman.png", "madame": "trMadame.png", "model": "trModel.png",
    "breeder_f": "trPokemonbreederF.png", "breeder_m": "trPokemonbreederM.png", "postman": "trPostman.png",
    "reporter": "trReporter.png",
}
COLUMN = {"opal": "dlrv6v5-fb5ffd57-d7e1-4daa-bcee-f6671bbf2ef4.gif"}


def _keyed_column(path):
    import pygame
    im = pygame.image.load(path).convert_alpha()
    col = im.subsurface((0, 0, 64, im.get_height())).copy()
    bg = col.get_at((0, 0))
    w, h = col.get_size()
    seen, todo = set(), [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or col.get_at((x, y))[:3] != bg[:3]:
            continue
        seen.add((x, y)); col.set_at((x, y), (0, 0, 0, 0))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    for r in range(4):
        for c in range(4):
            sheet.blit(col, (c * 64, r * 64), (0, r * 64, 64, 64))
    return sheet


# Jordan's Gemini-made sheets (12-08: he gives Gemini a sprite base and the character's pictures). 1024 x 1024: a 4 x 4
# grid of 256 px frames (rows down / left / right / up) drawn at 4x on a mottled grey-brown backdrop with a soft smudge
# round each figure. gemini() keys the backdrop out and shrinks each frame to 64 px: the backdrop is a plane fitted to
# the frame's edges; a pixel is backdrop if the edge flood reaches it through colours near that plane (the colour cut),
# and a pixel is figure if it lies inside the dark outline (gaps closed by 3) - the two are joined, since pale hair can
# sit close to the backdrop and the outline isn't always whole. Smudge left on the rim is peeled, specks dropped, feet
# set on the cell's row 62, and a frame that came out much smaller than its row's standing frame (the outline and the
# colours both open) takes that frame's upper body.
GEMINI = {"magnolia": "gemini_magnolia.png", "sordward": "gemini_sordward.png", "shielbert": "gemini_shielbert.png",
          "league_staff": "gemini_league_staff.png"}


def _label(mask):
    from collections import deque
    import numpy as np
    h, w = mask.shape
    lab = np.zeros((h, w), int)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        lab[y0, x0] = n
        q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    q.append((yy, xx))
    return lab, n


def _edge_reached(mask):
    import numpy as np
    lab, _ = _label(mask)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    return np.isin(lab, list(edge))


def _grow(m, k):
    import numpy as np
    for _ in range(k):
        p = np.pad(m, 1)
        m = m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def _plane(cell):
    import numpy as np
    h, w, _ = cell.shape
    ys, xs = np.mgrid[0:h, 0:w]
    m = np.zeros((h, w), bool)
    m[:6] = m[-6:] = True
    m[:, :6] = m[:, -6:] = True
    a = np.c_[xs[m], ys[m], xs[m] * ys[m], np.ones(m.sum())]
    full = np.c_[xs.ravel(), ys.ravel(), (xs * ys).ravel(), np.ones(h * w)]
    out = np.zeros(cell.shape)
    for k in range(3):
        coef = np.linalg.lstsq(a, cell[:, :, k][m], rcond=None)[0]
        out[:, :, k] = (full @ coef).reshape(h, w)
    return out


def gemini(path, out, dark=95, gap=3):
    import numpy as np
    from PIL import Image
    from gemini_gen5 import snap, palette
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    assert a.shape[:2] == (1024, 1024), (path, a.shape)
    frames = {}
    for r in range(4):
        for c in range(4):
            cell = a[r * 256:(r + 1) * 256, c * 256:(c + 1) * 256]
            dist = np.sqrt(((cell - _plane(cell)) ** 2).sum(2))
            lum = cell.mean(2)
            rim = np.r_[dist[:6].ravel(), dist[-6:].ravel(), dist[:, :6].ravel(), dist[:, -6:].ravel()]
            near = max(22.0, np.percentile(rim, 99) + 6)
            fg = ~_edge_reached(~_grow((lum < dark) & (dist >= near), gap))       # inside the outline
            fg |= ~_edge_reached((lum >= 70) & (dist < near))                     # unlike the backdrop
            for _ in range(gap + 3):                                              # peel the smudge
                p = np.pad(fg, 1)
                rimpx = fg & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
                fg &= ~(rimpx & ((dist < near) | (lum < dark) & (dist < near * 1.8)))
            lab, n = _label(fg)
            if n:
                size = np.bincount(lab.ravel())[1:]
                fg = np.isin(lab, [i + 1 for i, s in enumerate(size) if s >= size.max() * 0.03])
            alpha = fg.reshape(64, 4, 64, 4).mean(axis=(1, 3)) >= 0.5
            col = snap(cell, fg, 64, 64).astype(np.uint8)   # (12-09: each pixel its block's middle, not a blend - gemini_gen5.snap)
            frames[r, c] = (col, alpha)
    sheet = np.zeros((256, 256, 4), np.uint8)
    for r in range(4):
        col0, a0 = frames[r, 0]
        for c in range(4):
            col, al = frames[r, c]
            if c and al.sum() < 0.85 * a0.sum():
                top = int(np.nonzero(a0.any(1))[0].max() * 0.75)
                col, al = col.copy(), al.copy()
                col[:top], al[:top] = col0[:top], a0[:top]
            blk = np.dstack([col, al * 255]).astype(np.uint8)
            blk = np.roll(blk, 62 - np.nonzero(al.any(1))[0].max(), axis=0)
            sheet[r * 64:(r + 1) * 64, c * 64:(c + 1) * 64] = blk
    Image.fromarray(palette(sheet)).save(out)   # (near shades merged, a dark rim: gemini_gen5.palette)


def plain(src, out):
    import pygame
    pygame.init()
    if not pygame.display.get_surface():
        pygame.display.set_mode((1, 1), pygame.HIDDEN)
    for name, f in PLAIN.items():
        im = pygame.image.load(os.path.join(src, f)).convert_alpha()
        assert im.get_size() == (256, 256), (name, im.get_size())
        pygame.image.save(im, char_at(out, "gl_%s.png" % name))
    for name, f in COLUMN.items():
        pygame.image.save(_keyed_column(os.path.join(src, f)), char_at(out, "gl_%s.png" % name))
    return len(PLAIN) + len(COLUMN)


def main():
    src = os.path.join(os.path.dirname(ap._sources()), "galar")
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    bad = []
    for name, f in ZENDER.items():
        try:
            hp.zender(os.path.join(src, f), char_at(out, "gl_%s.png" % name))
        except (ValueError, FileNotFoundError) as e:
            bad.append("%s: %s" % (name, e))
    print("wrote %d gl_ sheets%s" % (len(ZENDER) - len(bad), ("; failed: " + "; ".join(bad)) if bad else ""))
    print("and %d sheets as given" % plain(src, out))
    for name, f in GEMINI.items():
        gemini(os.path.join(src, f), char_at(out, "gl_%s.png" % name))
    print("and %d Gemini sheets" % len(GEMINI))


if __name__ == "__main__":
    main()
