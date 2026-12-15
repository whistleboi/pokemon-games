"""Cyrano's Gen 5 walking sheet (hub 12-12, Jordan "Yes, use it"; run: python dev/builders/make_cyrano.py
assets/graphics/dungeon/characters/b2_c52.png assets/graphics/dungeon/characters/paldea/g5_cyrano.png), from Black 2's Clerk (b2_c52) repainted to his battle picture (cyrano.png)."""
import sys
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert("RGBA"); px = im.load()
A=(0,0,0,255); B=(41,32,24,255); C=(90,90,90,255); D=(32,24,16,255); E=(57,49,32,255); F=(49,49,49,255)
G=(255,213,189,255); H=(82,65,41,255); I=(213,156,115,255); J=(123,74,49,255); K=(115,115,115,255)
L=(32,106,172,255); M=(255,255,255,255); N=(205,205,205,255); O=(16,57,98,255)
HAIR = {B, D, E, H}
def c(*r): return tuple(r) + (255,)
WHITE, PALE, SHADE, DARKW = c(250,249,255), c(226,224,236), c(169,160,185), c(118,105,128)
BLUE, BLUED, BLUEL = c(54,82,190), c(35,53,139), c(101,131,248)
# Colours from Scarlet's model (tr1060_bbprincipal): skin = its face_skin layer tint (dark brown), grey hair, white
# open coat over a peach shirt and blue bow tie, navy lining and knee breeches, blue shirt sleeves, white stockings and
# shoes. The hat keeps the blue band Jordan OK'd (the model's is red).
SKIN = {G: c(140,94,78), I: c(110,72,62), J: c(74,46,42)}
GREY = {B: c(124,120,124), E: c(158,154,158), D: c(88,84,90), H: c(196,192,196)}
CROWN = {H: WHITE, E: WHITE, B: PALE, D: SHADE}
BAND = {H: BLUEL, E: BLUE, B: BLUE, D: BLUED}
COAT = {C: PALE, K: WHITE, F: SHADE, N: PALE, M: WHITE}
SLEEVE = {C: BLUE, K: BLUEL, F: BLUED, M: BLUEL, N: BLUE}
NAVY = {C: c(52,58,84), K: c(70,78,108), F: c(32,34,50), N: c(70,78,108), M: c(70,78,108), L: c(52,58,84), O: c(32,34,50)}
PEACH, PEACHD = c(250,190,160), c(220,148,124)
STOCK = {C: PALE, K: WHITE, F: SHADE}
CASE_X = {(0,0):(6,10),(0,1):(7,11),(0,2):(6,10),(0,3):(5,9),(3,0):(21,25),(3,1):(22,26),(3,2):(21,25),(3,3):(20,24)}
out = im.copy(); po = out.load()
for r in range(4):
    for f in range(4):
        ox, oy = f*32, r*48
        g = lambda x, y: px[ox+x, oy+y] if 0 <= x < 32 and 0 <= y < 48 else (0,0,0,0)
        y0 = next(y for y in range(48) if any(g(x, y) in HAIR for x in range(32)))
        for y in range(48):
            for x in range(32):
                p = g(x, y)
                if not p[3]: continue
                q, dy = p, y - y0
                mid = 15.5
                if p in HAIR and dy <= 7:
                    q = CROWN[p] if dy <= 3 else BAND[p] if dy <= 5 else WHITE if dy == 6 else PALE
                elif p in HAIR and dy >= 25:                 # (a shoe's sole from behind, in hair colours too: white shoes)
                    q = SHADE if p == D else PALE
                elif p in HAIR and dy >= 14:                 # (Black 2 shades an arm in hair colours)
                    q = BLUED if p in (D, B) else BLUE
                elif p in HAIR:
                    q = GREY[p]
                elif p in SKIN and dy >= 24:                # (the feet: white shoes)
                    q = WHITE if p == G else PALE if p == I else SHADE
                elif p in SKIN:
                    q = SKIN[p]
                elif p == A or dy < 14:
                    q = p
                elif dy >= 23:                               # (legs: navy breeches, then white stockings)
                    q = NAVY.get(p, p) if dy <= 24 else STOCK.get(p, p)
                elif r in (0, 3) and abs(x - mid) >= 4.5:    # (front and back: the arms, blue sleeves)
                    q = SLEEVE.get(p, p)
                elif r == 0:                                 # (front: open coat, peach shirt, blue bow tie, navy lining)
                    if p in (M, N) and dy <= 17:
                        q = PEACH if p == M else PEACHD
                    elif p == L:
                        q = BLUE if dy <= 16 else PEACH if dy <= 19 else NAVY[L]
                    elif p == O:
                        q = BLUED
                    elif dy >= 19 and abs(x - mid) <= 2.5:
                        q = NAVY.get(p, p)
                    else:
                        q = COAT.get(p, p)
                elif r == 3:
                    q = COAT.get(p, p)
                else:                                        # (sides: shirt front, blue arm, white coat)
                    if p == L:
                        q = PEACH if dy <= 19 else NAVY[L]
                    elif p == N and dy <= 17:
                        q = BLUE
                    elif p == C:
                        q = BLUE
                    elif p == M:
                        q = BLUEL
                    else:
                        q = COAT.get(p, p)
                po[ox+x, oy+y] = q
        # (no briefcase in the model: Black 2's case under his hand taken out, front and back; at the sides it hid his legs)
        cb = CASE_X.get((r, f))
        for y in range(48):
            for x in range(32):
                dy = y - y0
                if cb and dy >= 23 and cb[0] <= x <= cb[1]:
                    po[ox+x, oy+y] = (0, 0, 0, 0)
                elif r in (1, 2) and dy >= 21 and g(x, y) in (A, F) and all(g(x+a, y+b)[3] for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
                    po[ox+x, oy+y] = NAVY[C] if dy <= 24 else PALE
        # the wide brim (Scarlet's model tr1060_bbprincipal: the brim 1.7 times the head's width, flat): an ellipse round the
        # crown's foot, the crown standing over its back half; the front half over the forehead
        top = [x for x in range(32) if g(x, y0)[3]]
        cx = (min(top) + max(top)) / 2.0
        yc = y0 + 6
        ra, rb = 13.4, (1.5 if r in (1, 2) else 2.6)
        crown = {(x, y) for y in range(y0 - 1, yc + 1) for x in range(32)
                 if po[ox+x, oy+y] in set(CROWN.values()) | set(BAND.values()) or (po[ox+x, oy+y] == A and y < yc - 1)}
        brim = {(x, y) for y in range(yc - 3, yc + 4) for x in range(32)
                if ((x + .5 - cx - .5) / ra) ** 2 + ((y - yc) / rb) ** 2 <= 1}
        for (x, y) in brim:
            if (x, y) in crown and y < yc:
                continue
            po[ox+x, oy+y] = WHITE if y < yc else PALE if y == yc else SHADE
        for (x, y) in brim:
            if (x, y) in crown and y < yc:
                continue
            if any((x+a, y+b) not in brim and (x+a, y+b) not in crown for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
                po[ox+x, oy+y] = A
        for x in range(32):   # (its shadow on the face just under it)
            q = po[ox+x, oy+yc+3] if yc + 3 < 48 else None
            if q in SKIN.values(): po[ox+x, oy+yc+3] = SKIN[J]
        if cb:   # (the case's handle, one row under the hand, left by the cut above: cleared below the hand's last row)
            hand = [y for y in range(48) for x in range(cb[0], cb[1] + 1) if po[ox+x, oy+y] in SKIN.values()]
            if hand:
                for y in range(max(hand) + 2, 48):
                    for x in range(cb[0], cb[1] + 1):
                        po[ox+x, oy+y] = (0, 0, 0, 0)
out.save(OUT)
