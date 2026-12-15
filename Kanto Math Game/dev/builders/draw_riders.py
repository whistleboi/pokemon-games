"""python -I dev/builders/draw_riders.py <sitting pictures folder> : you riding a Pokemon, one picture a way for every
character you can be -> assets/graphics/dungeon/rides/riders/<character>.png (3 cells of 32 x 32: facing down, left, up; right
is left mirrored) and riders.json (how tall each walking picture is, so the game draws the rider at your own size).

SP1, Jordan 12-12 ("the goal is to have ride sheets for every character available to the player"). The method was learned
from how fan ride sheets differ from their bases (kanto_handoff/ROADMAP_SPRITES.md, SP1 "Method"); no pixel of theirs is used:
- your head is the game's own, unchanged; arms reach forward to the mount, a bent leg lies down its side;
- the mount is two layers, you between them (src/world/rides.py): its neck or head covers your hands and lap.
SITTING: the games' own pictures of each hero sitting on a Surf Pokemon, read from Jordan's files (pokemon-games/
ride_bases/6_sitting: FireRed, Emerald, SoulSilver, White, Black 2; Ash and Wes: the sheets the game already has); from the
side the legs are redrawn here. WHO: drawn by hand on the walking sheet's head (no sitting picture in the same outfit)."""
import json
import os
import sys
from PIL import Image

CH = "assets/graphics/dungeon/characters/"
# rows from your chin to your lowest pixel, facing down (the mount's head covers what's under the chin)
CHIN = {"lucas": 8, "dawn": 8, "blue": 9, "silver": 8, "red": 5, "leaf": 5, "ethan": 5, "lyra": 5, "brendan": 6, "may": 6,
        "hilbert": 6, "hilda": 6, "nate": 6, "rosa": 6, "ash": 5, "wes": 14}
OUT = "assets/graphics/dungeon/rides/riders"
ROW = {"down": 0, "left": 1, "up": 3}
# the rows under the head, in the letters of "pal" (a colour of that character's own sheet); they start at column X0
X0 = 3
WHO = {
    "lucas": {"sheet": "sinnoh/pt_hero.png",
        "pal": {'K': 'c53939', 'R': 'f66a4a', 'r': '7b4141', 'd': '000000', 'T': 'eeeeff', 'w': 'cdcdde', 'W': '394141', 'v': 'aca4cd',
                'b': 'dea47b', 'n': 'ffd5bd', 'Y': 'cd9c39', 'p': '4a6262', 'q': '628bd5', 'z': 'ffde5a'},
        "down": (21, """
......dTYdrbbbrdYTd
.....dTTYWKRKKvWYTTd
.....dTvWWRRvvWWWvTd
.....dnndWKRWWWWdnnd
.....dnndpqqqqqpdnnd
.....ddqqpdddddpqqdd
......dqpd.....dpqd
......dKKd.....dKKd"""),
        "left": (21, """
..........rrrdYYYzd
.........rKrvYdYzrd
.......ddTTTvWdYzrd
......dnnTvdWWdYzYd
.......ddddqqWddYd
........dqqqqpd.d
........dqqpdd
........dqpd
.......dKKKd"""),
        "up": (20, """
.......dzYKdddKYzd
......dTYYrrrrrYYTd
.....dTTvrzzrzzrvTTd
.....dTvWYzrrrzYWvTd
......ddWYYrYrYYWdd
.....dqqdYYrYrYYdqqd
....dqqqpdYrrrYdpqqqd
....dqqpd.ddddd.dpqqd
....dKKd.........dKKd""")},
    "dawn": {"sheet": "sinnoh/pt_heroine.png",
        "pal": {'K': 'aca4cd', 'R': '39628b', 'r': 'eeeeff', 's': '000000', 'd': 'cdcdde', 't': '394152', 'T': 'ee94c5', 'w': 'c56a9c',
                'W': 'dea47b', 'v': 'ffde5a', 'b': 'ffd5bd', 'B': '7b4141', 'n': 'cd9c39', 'Y': 'f66a4a', 'y': 'c53939'},
        "down": (21, """
.....ssBvsBWWWBsWss
.....ssWWnYyyyYsWWss
......sWWnvKdKYsWWs
......sbbsvvttysbbs
.....sbbsTTTTTTTsbbs
.....sssbBwwwwwBbsss
......sTws.....swTs
......swws.....swws"""),
        "left": (21, """
.........BBBsssststsss
..........Byyys.sss
........sBWWYBnss
......sbbWWBByvvBs
.......ssssTTBvvTs
........sbbTTwnnns
........sbbBwwsss
........sTwss
.......swwws"""),
        "up": (23, """
.....sWWstststsnvvWs
......ssBstssstBvvss
.......sBTwtttwTnns
.....sbbsTTTTTTTsbbs
....sbbBswwwwwwwsBbbs
....sTws.sssssss.swTs
....swws.........swws""")},
    "blue": {"sheet": "kanto/g5_kanto_player_blue.png", "x0": 0,
        "pal": {'K': '583008', 'R': '000000', 's': 'a86800', 'T': 'f8d0b8', 'w': 'd89870', 'W': 'c8c8c8', 'b': '784040', 'B': '888888',
                'n': '484848', 'Y': '303030'},
        "down": (36, """
..........RnnWWwwWWnnR
..........RnYnWbbWnYnR
.........RnYRnnYYnnRYnR
.........RwTRnnYYnnRTwR
.........RTTRKBBBBKRTTR
.........RssRsKKKKsRssR
.........RssKR....RKssR
.........RYYR......RYYR
..........RR........RR"""),
        "left": (36, """
............RnnWWnR
...........RnnWWnYR
..........RnYRnnnYR
.........RwnRnnnYnR
.........RTTRKnYYnR
..........RRsssKKBR
.........RssssKRRR
.........RssKRR
.........RsKR
........RYYYR
.........RRR"""),
        "up": (36, """
..........RnnWWWWWWnnR
..........RnYnnnnnnYnR
.........RnYRnnnnnnRYnR
.........RwTRYnnnnYRTwR
.........RRsKBBWWBBKsRR
........RsssKsKKKKsKsssR
........RssKRRRRRRRRKssR
........RYYR........RYYR
.........RR..........RR""")},
    "silver": {"sheet": "johto/hg_gsrivel.png", "x0": 0,
        "pal": {'K': '621020', 'R': 'cd4a4a', 'r': 'a41839', 'd': '000000', 't': 'dea47b', 'w': '523162', 'v': 'ffd5bd', 'b': '733941',
                'B': '41416a', 'n': '202941', 'Y': '291852'},
        "down": (38, """
........nBBnBnnrnnBnBBn
.......dnrBdBBnrnBBdBrnd
.......dnBrdrBnRnBrdrBnd
.......dbtdwYrrnrrYwdtbd
.......dttdwwYYYYYwwdttd
.......dwwYd.......dYwwd
.......dKKd.........dKKd
........dd...........dd"""),
        "left": (38, """
............nBdBBnd
...........nBddRBKd
..........dBndrrBKd
.........dvtdwwrYYd
.........dvvdwwwwYd
..........ddwwwYddd
.........dwwwYd
.........dYwd
........dKKKd
.........ddd"""),
        "up": (37, """
.........KdnKKBBBKKndK
........nBBBBBBBBBBBBBn
.......dnrndBBBBBBBdnrnd
.......dnBddrBBBBBrddBnd
.......dbtdwYrrrrrYwdtbd
......dddYwwYYYYYYYwwYddd
......dwwwYdddddddddYwwwd
......dwwYd.........dYwwd
......dKKd...........dKKd
.......dd.............dd""")},
}
# the side view's arms and legs, over the game's sitting picture: (walking sheet, its pixel size, the picture's row where the
# new rows start - counted from its top - and the rows)
SITTING = {
    "red": ("trchar000_1.png", 2, 13, {'d': '000000', 'P': 'c53939', 'x': 'b4b4d5', 'z': '7b4141', 'b': 'de9473', 'y': '6a2929', 'a': '39397b',
                                       'e': 'bd9c39', 'f': 'ffde5a', 'g': '73a4c5'}, """
..........dzzbPddyefzd
..........dbbddaadyzed
...........ddgaagaddd
..........dgaagadd
..........daagdd
.........dPxad
.........dPPPd
..........ddd"""),
    "leaf": ("trchar001.png", 2, 13, {'s': '000000', 'Y': '39397b', 'y': 'b4b4d5', 'P': 'eeeeff', 'p': 'c53939', 'q': '7b4141', 'z': 'de9473',
                                      'a': 'ffc594', 'c': 'bd9c39', 'b': '6a2929'}, """
..........szaYcYsqqqqs
..........sassppcsbss
...........sappppczs
..........saazpsss
..........saass
.........sPPys
.........spPps
..........sss"""),
    "ethan": ("johto/hg_hero.png", 1, 17, {'K': '000000', 'R': '4a6262', 'r': '394141', 't': '7b4141', 'w': 'dea47b', 'b': 'ffd5bd', 'B': 'bdb4d5',
                                           'v': 'eeeeff', 'n': 'c53939', 'Y': 'f66a4a'}, """
........twbtnnYYRRKBvK
........tbbKKnKrRKKBBK
.........KKrRRRrKrrKK
.........KrRRrKKBBK
.........KrRrKKKKK
........KBBBK
.........KKK"""),
    "lyra": ("johto/hg_heroine.png", 1, 18, {'R': '39628b', 'r': 'eeeeff', 's': 'cdcdde', 't': '000000', 'T': '5a2020', 'w': 'cd3939',
                                             'W': '7b4141', 'v': 'dea47b', 'b': 'ffd5bd', 'B': '394152', 'n': 'cd9c39', 'Y': 'ffde5a'}, """
.........WvvtwwnWBt
........WvbtwtYYWt
........WbbtRBYYTTt
.........ttRRBBnWTt
........tvbRBBttt
........trrstt
........twwst
........tww wt
.........ttt""".replace("tww wt", "twwwt")),
    "brendan": ("hoenn/em_0.png", 1, 15, {'t': '4a9452', 'T': '000000', 'w': '7b4141', 'W': 'de9473', 'b': 'ffc594', 'B': 'c54141', 'd': '102039',
                                          'Y': '293962', 'n': 'ff625a'}, """
...........wWbBnTddTT
...........wWWTTdYddT
............TTYYYddT
...........TYYYdTT
...........TYdTT
..........TBtBT
...........TTT"""),
    "may": ("hoenn/em_89.png", 1, 14, {'d': 'cdcdde', 't': 'ffffff', 'w': '000000', 'v': 'ffdecd', 'b': 'dea494', 'n': '293941', 'Y': 'c54141',
                                       'K': '4a3139', 'r': '41ac20', 's': '6ad541'}, """
...........wvvdYYwwKrnsw
..........wttwnYYYYKwrrw
...........wwnnnnnYwwww
..........wvvbnnww
..........wvbww
.........wYYrw
..........www"""),
    "hilbert": ("unova/w1_hilbert.png", 1, 17, {'K': '392939', 'R': '41415a', 'r': 'ee6a6a', 'T': '000000', 'w': '9c5a6a', 'v': '624131',
                                                'b': 'ffd5bd', 'n': '39529c', 'Y': '73a4e6', 'y': '417bc5', 'd': 'acbdd5', 't': '5a5a83', 'B': 'd59c73'}, """
...........KnRYnyYYyTT
..........KnYYTYyyYdtT
..........vbnTTTnYRdtT
..........KKTRRRRRRTT
..........TRRRRKTT
..........TRRKT
.........TrrrwT
..........TTTT"""),
    "hilda": ("unova/w1_hilda.png", 1, 17, {'K': '412939', 'R': '000000', 's': 'ffffff', 'd': '624139', 'T': 'ee5a9c', 'w': '7b5a52', 'W': 'c55283',
                                            'b': '7b4a31', 'B': 'd59c73', 'n': 'ffd5bd', 'Y': '417bc5', 'y': '39529c'}, """
..........RBdBKRKwsYR
.........RnBRdRWsWTWR
.........RnnRRsYYWTTR
..........RRBnnYyyRR
.........RBnnBRRR
.........RBnBR
.........RKbKR
........RbbbKR
.........RRRR"""),
    "nate": ("b2_nate.png", 1, 19, {'K': '392020', 'r': '000000', 'd': 'bd4a29', 't': 'ffffff', 'T': 'ee7341', 'w': 'bdc5d5', 'v': 'ffd5bd',
                                    'b': 'd59c73', 'B': '292952', 'n': '9c9c9c', 'Y': '395acd', 'y': '204183'}, """
..........KbYBnYYyyBtBr
.........rvbBYYnyBBwwBr
.........rvvrrBBwwnBrr
..........rrnnnnnnrr
.........rnnnnrrrr
.........rBBBr
........rTTTdr
.........rrrr"""),
    "rosa": ("b2_rosa.png", 1, 20, {'K': '523129', 's': '000000', 'd': 'b4c5de', 't': '83394a', 'T': 'de6273', 'w': 'ffffff', 'W': 'd59c73',
                                    'v': 'ffd5bd', 'b': '292929', 'B': '7383bd', 'n': '4a4a4a', 'Y': 'eecd6a'}, """
.........svWKstwwtYsns
.........svvssTwYYtss
..........ssbnYYYYts
.........sbnnbssss
.........sbnbs
........sdddBs
.........ssss"""),
    "ash": ("orange/ash_oi.png", 1, 13, {'d': 'a4acd5', 't': 'eeeeff', 'T': '080808', 'v': 'de9473', 'B': '2941a4', 'n': '418b52', 's': '313939',
                                         'r': 'e65a52', 'Y': '4162d5'}, """
..........TnvBYTTsnrrT
..........TvvTBddTssnT
...........TTdddddTTnT
..........TddddsTTTT
..........TddsT
.........TttrT
..........TTT"""),
    "wes": ("orre/orre_wes.png", 1, 15, {'b': '282828', 'B': '0e233d', 'n': '100b0a', 'Y': '383838', 'y': 'c03848', 'P': '1d4360', 'p': '171717',
                                         'W': 'a02020', 'q': '484848', 'x': '386098', 'z': '686a78', 'a': '889090'}, """
..bbBPPWWpPBYb
.bYqbBPxBpPBqb
..bbBBPxPpxBb
....BPxxxxPB
...BPxxPBBB
...BPPBB
..pqqYp
.pqYYYp
.pppppp"""),   # (his sheet is drawn at twice the pixel: these rows too)
}


def rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def put(out, y, x0, rows, pal, k=1):
    """The rows drawn from row y down; what was there (and below) goes."""
    for yy in range(y, out.height):
        for x in range(out.width):
            out.putpixel((x, yy), (0, 0, 0, 0))
    for j, line in enumerate(rows.strip("\n").split("\n")):
        for i, c in enumerate(line):
            if c != ".":
                out.paste(rgba(pal[c]), (x0 + i * k, y + j * k, x0 + i * k + k, y + j * k + k))


def walking(sheet, px):
    """The walking sheet's standing pictures (down, left, up) at its own pixels."""
    i = Image.open(CH + sheet).convert("RGBA")
    i = i.resize((i.width // px, i.height // px), 0)
    cw, ch = i.width // 4, i.height // 4
    return {w: i.crop((0, r * ch, cw, r * ch + ch)) for w, r in ROW.items()}


def foot(im, h=48):
    """im on a 32 x h cell, its lowest pixel on the bottom row, as it stands across."""
    b = im.getbbox()
    out = Image.new("RGBA", (32, h), (0, 0, 0, 0))
    out.paste(im.crop((0, b[1], im.width, b[3])), ((32 - im.width) // 2, h - (b[3] - b[1])))
    return out


def rider(who, sit):
    """{way: your riding picture}, {way: your walking picture's height in the same pixels}."""
    out = {}
    if who in WHO:
        w = WHO[who]
        walk = walking(w["sheet"], 1)
        for way in ROW:
            last, rows = w[way]
            last = last + 16 if last < 30 else last   # (Platinum's rows counted from the 32 px frame)
            im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
            im.paste(walk[way], (0, 0))
            put(im, last + 1, w.get("x0", X0), rows, w["pal"])
            out[way] = im
    else:
        sheet, px, at, pal, rows = SITTING[who]
        walk = walking(sheet, px)
        s = Image.open(os.path.join(sit, "sit_%s.png" % who)).convert("RGBA")
        for k, way in enumerate(ROW):
            im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
            im.paste(s.crop((k * 32, 0, k * 32 + 32, s.height)), (0, 0))
            if way == "left" and at:
                put(im, im.getbbox()[1] + at * (2 if who == "wes" else 1), 0, rows, pal, 2 if who == "wes" else 1)
            out[way] = im
    return {w: foot(i) for w, i in out.items()}, {w: walk[w].getbbox()[3] - walk[w].getbbox()[1] for w in ROW}


def main(sit):
    os.makedirs(OUT, exist_ok=True)
    try:   # (the outfits' lines stay: ninja_suits.py, 12-15)
        with open(os.path.join(OUT, "riders.json"), encoding="utf-8") as f:
            tall = json.load(f)
    except (OSError, ValueError):
        tall = {}
    for who in list(WHO) + list(SITTING):
        pics, h = rider(who, sit)
        s = Image.new("RGBA", (96, 48), (0, 0, 0, 0))
        for k, way in enumerate(ROW):
            s.paste(pics[way], (k * 32, 0))
        s.save(os.path.join(OUT, who + ".png"))
        hips = pics["left"].crop((0, 39, 32, 42)).getbbox()   # (your body from the side, over the legs)
        mid = lambda b: (b[0] + b[2]) / 2
        tall[who] = {"tall": [h["down"], h["left"], h["up"]], "chin": CHIN[who],
                     "mid": [mid(pics["down"].getbbox()), mid(hips), mid(pics["up"].getbbox())]}
        print(who, tall[who], {w: p.getbbox() for w, p in pics.items()})
    with open(os.path.join(OUT, "riders.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(tall, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1])
