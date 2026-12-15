"""Kalos's people (Jordan 11-29: fan-made 2D sprites standing in Pokemon X's 3D towns): copies the walking sheets Jordan
saved in pokemon-games/sources/kalos into assets/graphics/dungeon/characters as kx_<name>.png. All are Essentials 4 x 4 sheets of
64 px cells (rows down, left, right, up), an adult about 48 px tall.

Sources (credited in CREDITS.md): Taiga's Trainer Collection (X/Y) 1.0 (Eevee Expo resource 1125; sources/kalos/taiga/XY),
wergan's DeviantArt "Kalos" gallery (sources/kalos/wergan), Zender1752's DeviantArt sheets (ZENDER). A person X uses but no source has yet is listed in MISSING
(and stands in the game as the sheet named there till one is found).

    python dev/builders/kalos_people.py
"""
import os
import shutil
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))


def _sources():
    d = GAME
    for _ in range(8):
        cand = os.path.join(d, "sources", "kalos")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise SystemExit("sources/kalos not found above " + GAME)


# kx name -> (source folder under sources/kalos, file)
SHEETS = {
    "shauna": ("taiga/XY", "trRivalShauna.png"), "tierno": ("taiga/XY", "trRivalTierno.png"),
    "trevor": ("taiga/XY", "trRivalTrevor.png"), "calem": ("taiga/XY", "trPlayerCalem.png"),
    "serena": ("taiga/XY", "trPlayerSerena.png"), "youngster": ("taiga/XY", "trYoungster.png"),
    "lass": ("taiga/XY", "trLass.png"), "clerk": ("taiga/XY", "NPCClerk.png"), "woman": ("taiga/XY", "NPCWoman.png"),
    "woman_1": ("taiga/XY", "NPCWoman_1.png"), "man": ("taiga/XY", "NPCMan.png"), "man_1": ("taiga/XY", "NPCMan_1.png"),
    "man_2": ("taiga/XY", "NPCMan_2.png"), "gardener": ("taiga/XY", "trGardener.png"),
    "schoolboy": ("taiga/XY", "NPCSchoolBoy.png"), "schoolgirl": ("taiga/XY", "NPCSchoolgirl.png"),
    "teenager": ("taiga/XY", "NPCTeenager.png"), "preschooler": ("taiga/XY", "NPCPreeschooler.png"),
    "backpacker": ("taiga/XY", "NPCBackpacker.png"), "stylist": ("taiga/XY", "NPCStylist.png"),
    "pokefan_f": ("taiga/XY", "trPokefan_F.png"),
    # batch 1 (11-29): Santalune Forest to Route 4
    "viola": ("taiga/XY", "trGymLeaderViola.png"), "sina": ("taiga/XY", "NPCSina.png"), "dexio": ("taiga/XY", "NPCDexio.png"),
    "gym_guide": ("taiga/XY", "NPCGymGuy.png"), "nurse": ("taiga/XY", "NPCReceptionist.png"),
    "roller_f": ("taiga/XY", "trRollerskater_F.png"), "roller_m": ("taiga/XY", "trRollerskater_M.png"),
    "rising_star_m": ("taiga/XY", "trRisingStar.png"), "rising_star_f": ("taiga/XY", "trRisingStar_F.png"),
    "pokefan_m": ("taiga/XY", "trPokefan_M.png"), "preschooler_f": ("taiga/XY", "trPreschooler_F.png"),
    "preschooler_m": ("taiga/XY", "trPreschooler_M.png"), "ace_f": ("taiga/XY", "trAceTrainer_F.png"),
    "ace_m": ("taiga/XY", "trAceTrainer_M.png"), "beauty": ("taiga/XY", "NPCBeauty.png"),
    "school_boy_t": ("taiga/XY", "trSchoolBoy.png"), "school_girl_t": ("taiga/XY", "trSchoolGirl.png"),
    "stylist_1": ("taiga/XY", "NPCStylist_1.png"), "mr_bonding": ("taiga/XY", "NPCMrBonding.png"),
    # batch 2 (11-29): Lumiose
    "lysandre": ("taiga/XY", "trTeamFlareLysandre.png"), "diantha": ("taiga/XY", "trChampionDiantha.png"),
    "scientist_f": ("taiga/XY", "trScientist_F.png"), "scientist_m": ("taiga/XY", "trScientist_M.png"),
    "gentleman": ("taiga/XY", "trGentleman.png"), "waitress": ("taiga/XY", "trWaitress.png"),
    "punk_f": ("taiga/XY", "trPunkF.png"), "punk_m": ("taiga/XY", "trPunkM.png"), "lady": ("taiga/XY", "trLady.png"),
    "korrina": ("wergan", "KALOS - Cornelia (wergan).png"),
    "grant": ("wergan", "KALOS - Lino (wergan).png"), "flare_m": ("taiga/XY", "trTeamFlareGrunt_M.png"),
    "flare_f": ("taiga/XY", "trTeamFlareGrunt_F.png"), "fisher": ("taiga/XY", "trFisher.png"),
    "swimmer_f": ("taiga/XY", "trSwimmer_F_walking.png"), "swimmer_m": ("taiga/XY", "trSwimmer_M_walking.png"),
    "blackbelt": ("taiga/XY", "trBlackbelt.png"), "beauty_t": ("taiga/XY", "trBeauty.png"), "tourist_m": ("taiga/XY", "trTouristM.png"),
    # 11-30 (step 0f: every X person model matched to its trainer class, roadmap): batch 6 and the classes X uses later
    "ramos": ("taiga/XY", "trGymLeaderRamos.png"), "ranger_m": ("taiga/XY", "trRanger_M.png"),
    "ranger_f": ("taiga/XY", "trRanger_F.png"), "aliana": ("taiga/XY", "trTeamFlareAliana.png"),
    "flare_admin_m": ("taiga/XY", "trTeamFlareAdmin_M.png"), "flare_admin_f": ("taiga/XY", "trTeamFlareAdmin_F.png"),
    "az": ("taiga/XY", "trAZ.png"), "worker_1": ("taiga/XY", "trWorker_1.png"), "worker_2": ("taiga/XY", "trWorker_2.png"),
    "breeder_m": ("taiga/XY", "trPokemonbreederM.png"), "breeder_f": ("taiga/XY", "trPokemonBreederF.png"),
    "hiker": ("taiga/XY", "trHiker.png"), "battle_girl": ("taiga/XY", "trBattleGirl.png"),
    "veteran_m": ("taiga/XY", "trVeteranM.png"), "veteran_f": ("taiga/XY", "trVeteranF.png"),
    "hex_maniac": ("taiga/XY", "trHexmaniac.png"), "psychic": ("taiga/XY", "trPsychic.png"), "twins": ("taiga/XY", "trTwins.png"),
    "artist_m": ("taiga/XY", "trARTIST.png"), "artist_f": ("taiga/XY", "trArtist_F.png"),
    "fairy_tale_girl": ("taiga/XY", "trFairytalegirl.png"), "furisode_1": ("taiga/XY", "trFurisodeGirl_Blossom.png"),
    "furisode_2": ("taiga/XY", "trFurisodeGirl_Kali.png"), "furisode_3": ("taiga/XY", "trFurisodeGirl_Katherine.png"),
    "furisode_4": ("taiga/XY", "trFurisodeGirl_Linnea.png"),
    # batch 8 (11-30): Laverre to Frost Cavern
    "valerie": ("taiga/XY", "trGymLeaderValerie.png"), "mable": ("taiga/XY", "trTeamFlareMable.png"),
    "celosia": ("taiga/XY", "trTeamFlareCelosia.png"), "bryony": ("taiga/XY", "trTeamFlareBryony.png"), "olympia": ("taiga/XY", "trGymLeaderOlympia.png"), "wulfric": ("taiga/XY", "trGymLeaderWulfric.png"),
    # batch 13 (11-30): the Looker Bureau
    "emma": ("taiga/XY", "NPCEmma.png"), "essentia": ("taiga/XY", "trEssentia.png"), "xerosic": ("taiga/XY", "trTeamFlareXerosic.png"),
    "malva": ("taiga/XY", "trEliteFourMalva.png"), "butler": ("taiga/XY", "trButler.png"), "maid": ("taiga/XY", "trMaid.png"),
    # 11-30 (Region Checklist: no stand-ins): the rest of the Elite Four, Taiga's own sheets (they were stand-ins)
    "drasna": ("taiga/XY", "trEliteFourDrasna.png"), "siebold": ("taiga/XY", "trEliteFourSiebold.png"),
    "wikstrom": ("taiga/XY", "trEliteFourWikstrom.png"),
}

# Who X has that no saved source draws yet (11-29), and the stand-in used meanwhile (Jordan: "let me know")
MISSING = {}   # (11-30: Alexa, the last one, is drawn below - _alexa)
# (11-30: Malva, Drasna, Siebold and Wikstrom have Taiga's sheets above; Malva's had been overwritten by her stand-in here)   # (11-29: Mom is pm_mom.png, the player's Mom in every region - Jordan; not one of these)


# Zender1752's DeviantArt sheets (sources/kalos, credited): a big 3 x 4 grid of 48 x 64 cells on flat green (rows up,
# down, left, right; columns step, stand, step), saved as JPEG - keyed out, scaled to our ~44 px figures, laid out as ours.
ZENDER = {"sycamore": "pokemon_xy_prof_sycamore_overworld_sprite_by_zender1752_dataxs3-fullview.jpg",
          "clemont": "pokemon_xy_clemont_citron_overworld_sprite_by_zender1752_dacmr0u-fullview.jpg",   # (batch 7)
          "bonnie": "pokemon_xy_bonnie_eureka_overworld_sprite_by_zender1752_dacmr0w-fullview.jpg"}


def _zender(path, out):
    import pygame
    im = pygame.image.load(path)
    w, h = im.get_size()
    is_bg = lambda c: int(c[1]) > int(c[0]) + 14 and int(c[1]) > int(c[2]) + 14   # noqa: E731  (any of the sheet's greens: cells and grid lines)
    lines = lambda n, at: [i for i in range(n) if sum(not is_bg(at(i, j)) for j in range(0, (h if n == w else w), 2)) == 0]   # noqa: E731
    gap_x = lines(w, lambda i, j: im.get_at((i, j)))
    big_x0 = max(x for x in gap_x if x < w // 2) + 1      # (the big grid starts right of the gap after the small one)
    xs = [x for x in range(big_x0, w) if is_bg(im.get_at((x, h // 2))) and all(is_bg(im.get_at((x, y))) for y in range(0, h, 3))]
    cols, start = [], big_x0
    for x in xs + [w]:
        if x - start >= 30:
            cols.append((start, x))
        start = x + 1
    ys = [y for y in range(h) if all(is_bg(im.get_at((x, y))) for x in range(big_x0, w, 3))]
    rows, start = [], 0
    for y in ys + [h]:
        if y - start >= 30:
            rows.append((start, y))
        start = y + 1
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    order = {0: 3, 1: 0, 2: 1, 3: 2}          # (their rows up, down, left, right -> ours down, left, right, up)
    for r, (y0, y1) in enumerate(rows[:4]):
        for k, c in enumerate((1, 0, 1, 2)):  # (ours: stand, step, stand, step)
            x0, x1 = cols[c]
            cell = pygame.Surface((x1 - x0, y1 - y0), pygame.SRCALPHA)
            for yy in range(y1 - y0):
                for xx in range(x1 - x0):
                    px = im.get_at((x0 + xx, y0 + yy))
                    if not is_bg(px):
                        cell.set_at((xx, yy), (px[0], px[1], px[2], 255))
            bb = cell.get_bounding_rect()
            fig = cell.subsurface(bb)
            k_ = 44.0 / max(1, bb.h)
            fig = pygame.transform.scale(fig, (max(1, round(bb.w * k_)), 44))
            sheet.blit(fig, (k * 64 + (64 - fig.get_width()) // 2, order[r] * 64 + 56 - 44))
    pygame.image.save(sheet, out)


# Legends: Z-A's cast (batch 14, 11-30): Zender1752's "Legends Z-A characters 3" sheet (sources/kalos, credited) is one front
# view each, 7 x 3 on flat green - keyed out, scaled to our ~44 px figures and set in all sixteen cells (they stand and face
# you); Corbeau has his own walking sheet ("ZA CORBEAU.png": the big 4 x 4 on its right, 64 px cells, rows down, left,
# right, up). Names by (row, column) of the big sheet; the ones marked ? are best guesses till Jordan names them.
ZA_SHEET = "pokemon_legends_za_characters_3_by_zender1752_dkzqeog-fullview.jpg"
ZA_CAST = {"taunie": (0, 2), "urbain": (0, 3), "lida": (0, 4), "naveen": (0, 5), "az_za": (0, 6),
           "emma_za": (1, 0), "jett": (1, 1), "vinnie": (1, 2), "canari": (1, 3), "tarragon": (1, 4), "ivor": (1, 5),
           "gwynn": (1, 6), "philippe": (2, 0), "jacinthe": (2, 2), "lebanne": (2, 3),
           "griselle": (2, 4), "grisham": (2, 5), "l_za": (2, 6)}   # (named by Jordan 11-30; (2, 1) is Corbeau, who has his own
# walking sheet below. Josee is made from Taunie's hair and Ivor (_josee); Z-A's Mable comes from MABLE_SHEET)


def _za_fig(im, box):
    """One figure from a sheet cell (PIL, RGBA): the green keyed out, and only the tallest run of rows kept - the Z-A
    sheet's cells bleed into their neighbours above and below."""
    c = im.crop(box).convert("RGBA")
    px = c.load()
    w, h = c.size
    for y in range(h):
        for x in range(w):
            r, g, b, _a = px[x, y]
            if g > r + 14 and g > b + 14:
                px[x, y] = (0, 0, 0, 0)
    rows = [any(px[x, y][3] for x in range(w)) for y in range(h)] + [False]
    runs, s = [], None
    for y, v in enumerate(rows):
        if v and s is None:
            s = y
        if not v and s is not None:
            runs.append((s, y))
            s = None
    a, b = max(runs, key=lambda t: t[1] - t[0])
    c = c.crop((0, a, w, b))
    return c.crop(c.getbbox())


def _za_sheet(fig, out):
    """A figure set in all sixteen 64 px cells, 44 px tall (they stand and face you)."""
    from PIL import Image
    k = 44.0 / fig.height
    f = fig.resize((max(1, round(fig.width * k)), 44), Image.NEAREST)
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for rr in range(4):
        for cc in range(4):
            sheet.paste(f, (cc * 64 + (64 - f.width) // 2, rr * 64 + 12), f)
    sheet.save(out)


def _josee(taunie, ivor):
    """Josee (Jordan 11-30: "use ivor with taunie's style of hair, blonde"): Taunie's head, her hair recoloured with
    Ivor's blonde by brightness, on Ivor's body."""
    from PIL import Image
    pal = sorted({ivor.getpixel((x, y))[:3] for y in range(40) for x in range(ivor.width)
                  if ivor.getpixel((x, y))[3] and ivor.getpixel((x, y))[0] > 120 and ivor.getpixel((x, y))[1] > 80
                  and ivor.getpixel((x, y))[2] < 120}, key=sum)
    head = taunie.crop((0, 0, taunie.width, 72))
    px = head.load()
    for y in range(head.height):
        for x in range(head.width):
            r, g, b, a = px[x, y]
            if a and max(r, g, b) >= 60 and ((r - g > 40 and b < r) or (y < 50 and r > 150 and g > 90 and b < 200 and b <= g)):
                px[x, y] = min(pal, key=lambda q: abs(sum(q) - (r + g + b) * 1.05)) + (a,)
    body = ivor.crop((0, 76, ivor.width, ivor.height))
    w = max(head.width, body.width)
    fig = Image.new("RGBA", (w, head.height + body.height), (0, 0, 0, 0))
    fig.paste(body, ((w - body.width) // 2, head.height), body)
    fig.paste(head, ((w - head.width) // 2, 0), head)
    return fig


MABLE_SHEET = "dkrhq04-3d804ed0-d5e3-4247-a968-75c871edfaa6.gif"   # (a 5 x 5 sheet of 64 px fronts; Z-A's Mable: row 4, column 4 -
#                                                                    Jordan 11-30, "2nd from bottom, 2nd from right")


def _za_cast(src, out):
    from PIL import Image
    im = Image.open(os.path.join(src, ZA_SHEET)).convert("RGBA")
    cw, ch = im.width / 7.0, im.height / 3.0
    figs = {}
    for name, (r, c) in ZA_CAST.items():
        figs[name] = _za_fig(im, (int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))
        _za_sheet(figs[name], char_at(out, "kx_%s.png" % name))
    _za_sheet(_josee(figs["taunie"], figs["ivor"]), char_at(out, "kx_josee.png"))
    m = Image.open(os.path.join(src, MABLE_SHEET)).convert("RGBA")
    _za_sheet(_za_fig(m, (192, 192, 256, 256)), char_at(out, "kx_mable_za.png"))
    import pygame
    im = pygame.image.load(os.path.join(src, "ZA CORBEAU.png"))
    w, h = im.get_size()
    is_bg = lambda c: int(c[1]) > int(c[0]) + 14 and int(c[1]) > int(c[2]) + 14   # noqa: E731
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    x_big = w - 256
    for rr in range(4):
        for cc in range(4):
            cell = pygame.Surface((64, 64), pygame.SRCALPHA)
            for yy in range(64):
                for xx in range(64):
                    px = im.get_at((x_big + cc * 64 + xx, rr * 64 + yy))
                    if not is_bg(px):
                        cell.set_at((xx, yy), (px[0], px[1], px[2], 255))
            bb = cell.get_bounding_rect()
            if bb.h:
                k = 44.0 / bb.h
                fig = pygame.transform.scale(cell.subsurface(bb), (max(1, round(bb.w * k)), 44))
                sheet.blit(fig, (cc * 64 + (64 - fig.get_width()) // 2, rr * 64 + 56 - 44))
    pygame.image.save(sheet, char_at(out, "kx_corbeau.png"))

# Alexa (Jordan 11-30, through the hub: "draw Alexa from sources/kalos/Reporter_OD.png with a palette swap to Alexa's colours"):
# Reporter_OD.png is one front frame of Diamond / Pearl's Reporter; her whole walking sheet is the game's own pt_reporter.png
# (the same drawing, every direction), so that sheet is recoloured - the teal hair to Alexa's ash brown, the navy dress to
# her black jacket, the red trim to her crimson top, the lavender to grey (her X art and X overworld sprite, Bulbapedia) -
# and set in a kx_ sheet's 64 px cells, 2 x (48 px tall, as Taiga's adults), feet on their line (y 60).
ALEXA_COLOURS = {(65, 123, 106): (166, 136, 100), (82, 172, 148): (210, 186, 142), (65, 74, 74): (106, 82, 62),
                 (57, 57, 74): (42, 38, 42), (90, 90, 115): (78, 72, 78), (123, 65, 65): (178, 46, 78),
                 (90, 49, 57): (124, 28, 54), (255, 139, 98): (214, 82, 110), (172, 82, 82): (178, 46, 78),
                 (172, 164, 205): (176, 176, 170)}


def _alexa(out):
    import pygame
    src = pygame.image.load(char_at(out, "pt_reporter.png"))
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    for r in range(4):
        for c in range(4):
            cell = src.subsurface((c * 32, r * 48, 32, 48)).copy()
            for y in range(48):
                for x in range(32):
                    p = cell.get_at((x, y))
                    if p.a and (p.r, p.g, p.b) in ALEXA_COLOURS:
                        cell.set_at((x, y), ALEXA_COLOURS[(p.r, p.g, p.b)] + (p.a,))
            big = pygame.transform.scale(cell, (64, 96))
            bb = big.get_bounding_rect()
            if bb.h:
                fig = big.subsurface(bb)
                sheet.blit(fig, (c * 64 + (64 - fig.get_width()) // 2, r * 64 + 60 - fig.get_height()))
    pygame.image.save(sheet, char_at(out, "kx_alexa.png"))

# Legends Z-A's cast, full walking sheets (Jordan 12-01: saved in sources/kalos, named by him) -> kxz_<name>.png. Drawn
# bigger than the kx_ townsfolk (an adult about 58 px; AZ 100 and Ivor 72 on taller cells, as the artist drew them), so
# they have their own set in src/states/overworld/dungeon.py's SET_ADULT ("kxz_"): the same height on the map as everyone
# else, AZ and Ivor still taller.
ZA_HD = {"player_m": "dkknxey", "naveen": "dkknymu", "lida": "dkknz1t", "taunie": "dkknzhd", "urbain": "dkknzrg",
         "emma_za": "dkko0ad", "mable_za": "dkko12g", "corbeau": "dkko1gf", "jett": "dkko27m", "vinnie": "dkko360",
         "az_za": "dkko45n", "canari": "dkqjz0w", "tarragon": "dkqjz1j", "philippe": "dkqjz2b", "ivor": "dkqjznv",
         "l_za": "dkr7um2", "gwynn": "dkrhnja", "lebanne": "dkrhnkl", "jacinthe": "dkrhnkt", "griselle": "dkrhnkv",
         "grisham": "dkrhq5o"}
# Josee: Ivor's sheet, his pale hair turned her orange-gold (Jordan's "use for josee hair swap.png"), the trousers white
JOSEE_FROM_IVOR = {(255, 248, 180): (255, 206, 128), (255, 240, 159): (255, 216, 146), (216, 181, 127): (224, 142, 72),
                   (130, 97, 89): (140, 70, 54), (175, 159, 153): (242, 238, 238), (146, 125, 116): (204, 196, 198),
                   (107, 80, 80): (150, 140, 144)}
# Asami: Jordan's kimono sheet ("use for asami.png") in her Z-A colours - black hair, a navy gi with light blue trim
ASAMI_COLOURS = {(96, 112, 144): (46, 46, 60), (56, 80, 72): (26, 26, 36), (232, 232, 248): (250, 228, 212),
                 (238, 238, 247): (252, 232, 218), (248, 248, 248): (255, 240, 228), (248, 56, 48): (38, 56, 124),
                 (192, 56, 56): (26, 36, 86), (120, 64, 64): (30, 34, 70), (120, 64, 48): (42, 48, 92),
                 (72, 160, 48): (76, 118, 196), (72, 120, 56): (50, 82, 150), (232, 216, 40): (120, 180, 236),
                 (192, 176, 16): (70, 124, 196)}


def _recolour(path, colours, out, face=None, brows=False):
    """A sheet with its colours swapped; face (colours, cheek, lips): the kimono sheet's makeup marks (one light red,
    shared with the trim) become a blush where they touch the face, its lips rose."""
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    src = im.copy().load()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = src[x, y]
            if p[3] and p[:3] in colours:
                px[x, y] = colours[p[:3]] + (p[3],)
    if brows:   # (Gurkinn: the white brows over his eyes blonde; the same white higher up is his head's shine)
        for y in range(im.height):
            for x in range(im.width):
                if src[x, y][3] and src[x, y][:3] in GURKINN_BROWS and y % 64 >= 28:
                    px[x, y] = GURKINN_BROWS[src[x, y][:3]] + (src[x, y][3],)
    if face:
        skin, mark, cheek, lips = face
        near = lambda x, y, cols: any(0 <= x + dx < im.width and 0 <= y + dy < im.height and src[x + dx, y + dy][3]
                                      and src[x + dx, y + dy][:3] in cols for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(im.height):
            for x in range(im.width):
                if src[x, y][3] and src[x, y][:3] == mark:
                    px[x, y] = (cheek if near(x, y, skin) else ASAMI_TRIM) + (255,)
        for y in range(im.height):   # (the trim colour left touching the face: the lips)
            for x in range(im.width):
                if px[x, y][:3] == ASAMI_TRIM and any(0 <= x + dx < im.width and 0 <= y + dy < im.height
                                                      and px[x + dx, y + dy][:3] in SKIN_AFTER
                                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = lips + (255,)
    im.save(out)


ASAMI_TRIM = (96, 138, 206)
GURKINN_BROWS = {(232, 232, 248): (246, 220, 128), (168, 160, 200): (206, 170, 74)}
SKIN_AFTER = {(250, 228, 212), (252, 232, 218), (255, 240, 228), (238, 196, 178), (248, 208, 184), (240, 192, 168),
              (247, 207, 182)}

# The Battle Maison's four Chatelaines (X; 12-01): the Kalos lady's sheet in each sister's colours from her own battle portrait
# (sd_<name>.png) - Nita gold, Evelyn blue, Dana pink, Morgan green - coat, hat and hair
_LADY_CLOTH = [(208, 184, 157), (177, 154, 127), (129, 102, 97), (70, 56, 53)]
_LADY_HAIR = [(238, 233, 154), (168, 183, 106), (105, 115, 68)]
CHATELAINES = {"nita": ([(250, 222, 116), (224, 172, 62), (170, 122, 40), (92, 64, 24)], [(255, 238, 150), (236, 198, 84), (170, 128, 40)]),
               "evelyn": ([(132, 172, 222), (72, 120, 182), (46, 80, 132), (26, 40, 72)], [(96, 134, 194), (52, 88, 152), (28, 48, 92)]),
               "dana": ([(242, 164, 174), (208, 102, 122), (152, 62, 82), (82, 30, 46)], [(248, 174, 184), (216, 114, 132), (152, 66, 86)]),
               "morgan": ([(142, 202, 172), (72, 152, 122), (40, 102, 82), (20, 58, 46)], [(152, 212, 182), (82, 162, 132), (40, 102, 82)])}


def _chatelaines(out):
    for name, (cloth, hair) in CHATELAINES.items():
        colours = dict(zip(_LADY_CLOTH, cloth))
        colours[(127, 110, 119)] = cloth[2]
        colours.update(zip(_LADY_HAIR, hair))
        _recolour(char_at(out, "kx_lady.png"), colours, char_at(out, "kx_chatelaine_%s.png" % name))


def _za_hd(src, out):
    for name, f in ZA_HD.items():
        path = next(os.path.join(src, n) for n in os.listdir(src) if n.startswith(f + "-"))
        shutil.copyfile(path, char_at(out, "kxz_%s.png" % name))
    _recolour(char_at(out, "kxz_ivor.png"), JOSEE_FROM_IVOR, char_at(out, "kxz_josee.png"))
    _recolour(os.path.join(src, "use for asami.png"), ASAMI_COLOURS, char_at(out, "kxz_asami.png"),
              face=({(232, 232, 248), (238, 238, 247), (248, 248, 248)}, (248, 120, 88), (238, 196, 178), (198, 118, 118)))


def main():
    src = _sources()
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    for name, (folder, f) in SHEETS.items():
        shutil.copyfile(os.path.join(src, folder, f), char_at(out, "kx_%s.png" % name))
    for name, f in ZENDER.items():
        _zender(os.path.join(src, f), char_at(out, "kx_%s.png" % name))
    _za_cast(src, out)
    _alexa(out)
    _za_hd(src, out)
    _chatelaines(out)
    _recolour(os.path.join(src, "use for gurkinn, blonde eyebrows.png"), {}, char_at(out, "kx_gurkinn.png"), brows=True)
    for name, (_who, stand_in) in MISSING.items():
        shutil.copyfile(char_at(out, "kx_%s.png" % stand_in), char_at(out, "kx_%s.png" % name))
    print("wrote %d sheets (%d stand-ins: %s)" % (len(SHEETS) + len(MISSING), len(MISSING), ", ".join(w for w, _ in MISSING.values())))


if __name__ == "__main__":
    main()
