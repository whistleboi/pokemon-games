# [REF: Journal - what's new]
"""What's waiting in the Journal, and the little book on the left of the map that says so (Jordan, 12-20: "a marker on the
left of the screen that alerts a player when they have a new mission, have achieved a new feat, have some sort of interaction
with the journal ... click to receive the journal feat rewards").

News, of the region you're in:
  feat   a Feat's tier reached: its reward waits in the FEATS tab till you collect it there (src/world/feats.py)
  story  a new chapter          side   a new errand          done   an errand finished
  fame   a new Fame Checker note (Kanto, Sevii)              mail   a new P*DA e-mail (Orre)
Each goes once its tab has been looked at; a Feat's only once collected. The book sits beside MENU with how many there are;
as something new comes in, a slip of paper slides over the Journal's card and says what. A click on either, or J, opens the
Journal at it. What's been seen: story_flags["journal_seen"] = {region: {"done": [ids], "fame": n, "mail": n}}, and
notified_missions for the missions themselves."""
import math

import pygame

KEY = pygame.K_j
EVERY_MS, SLIP_MS, SLIDE_MS = 2000, 4600, 320
TAB = {"feat": "FEATS", "story": "STORY", "side": "SIDE", "done": "SIDE", "fame": "FAME", "mail": "mail"}
HEAD = {"feat": "Feat reached!", "story": "New chapter", "side": "New errand", "done": "Errand done", "fame": "New note",
        "mail": "New e-mail"}


def _notes(game):
    """{"fame": notes known, "mail": e-mails} where the region's Journal has them."""
    from src.world import fame_checker
    out = {}
    if str(game.story_manager.get_current_region()).upper() == "ORRE":
        from src.states.systems import pda
        out["mail"] = len(pda.rows(game, "mail"))
    elif fame_checker.on(game):
        out["fame"] = sum(1 for p in fame_checker.rows(game) for known, _t in p["facts"] if known)
    return out


def _seen(story, entries, notes):
    """What's been looked at in this region (a save from before the marker: all there is, so it isn't one long list)."""
    region = str(story.get_current_region()).upper()
    book = story.story_flags.setdefault("journal_seen", {})
    if region not in book:
        done = [m["id"] for m in entries if m["status"] == "COMPLETED"]
        book[region] = {"done": done, **notes}
        if done:
            story.notified_missions += [m["id"] for m in entries if m["id"] not in story.notified_missions]
    return book[region]


def look(game):
    """[(kind, what it is, its name)], the most pressing first."""
    from src.world import feats
    story = game.story_manager
    entries, notes = story.get_all_journal_entries(), _notes(game)
    seen = _seen(story, entries, notes)
    feats.reach(story)
    out = [("feat", f"{f['id']}:{i}", f"{f.get('name', f['id'])} - {feats.TIER_NAMES[min(i, 4)]}") for f, i in feats.ready(story)]
    main = lambda m: str(m.get("type", "")).upper() == "MAIN"
    fresh = [m for m in entries if m["status"] == "ACTIVE" and m["id"] not in story.notified_missions]
    out += [("story", m["id"], m["text"]) for m in fresh if main(m)] + [("side", m["id"], m["text"]) for m in fresh if not main(m)]
    out += [("done", m["id"], m["text"]) for m in entries if m["status"] == "COMPLETED" and not main(m) and m["id"] not in seen["done"]]
    for kind, n in notes.items():
        if n > seen.get(kind, 0):
            out.append((kind, str(n), "The Fame Checker" if kind == "fame" else "The P*DA's MAIL"))
    return out


def looked(game, tab):
    """A tab of the Journal has been opened: its news is read (a Feat waits to be collected)."""
    story = game.story_manager
    entries, notes = story.get_all_journal_entries(), _notes(game)
    seen = _seen(story, entries, notes)
    for m in entries:
        if (str(m.get("type", "")).upper() == "MAIN") == (tab == "STORY") and tab in ("STORY", "SIDE"):
            if m["id"] not in story.notified_missions:
                story.notified_missions.append(m["id"])
            if m["status"] == "COMPLETED" and m["id"] not in seen["done"]:
                seen["done"].append(m["id"])
    kind = {"FAME": "fame", "mail": "mail"}.get(tab)
    if kind in notes:
        seen[kind] = notes[kind]
    game.__dict__.pop("_journal_news", None)


# ---------------------------------------------------------------- the marker on the map
def news(game):
    """look(), kept for two seconds (and dropped as soon as the Journal changes it). A new one since then: its slip."""
    now = pygame.time.get_ticks()
    region = game.story_manager.get_current_region()
    kept = game.__dict__.get("_journal_news")
    if kept and kept[1] == region and 0 <= now - kept[0] < EVERY_MS:
        return kept[2]
    found = look(game)
    game._journal_news = (now, region, found)
    known = game.__dict__.get("_journal_known")
    if known and known[0] == region and known[2] is game.story_manager:
        for n in found:
            if n[:2] not in known[1]:
                game.__dict__.setdefault("_journal_slips", []).append(n)
    else:   # (just loaded, or another region: the marker says it, no slip for each)
        game._journal_slips, known = [], (region, set(), game.story_manager)
    game._journal_known = (region, known[1] | {n[:2] for n in found}, game.story_manager)
    return found


def _on(state):
    """The walked maps, not in a contest or a co-op guest's view."""
    return hasattr(state, "_guide_spot") and not getattr(state, "contest", None)


def rect(state):
    """The little book's place, right of MENU, or None with nothing new."""
    return pygame.Rect(204, 52, 80, 66) if _on(state) and news(state.game) else None


def _slip(state):
    """The slip out now: (its news, how far out 0..1), or None."""
    game, now = state.game, pygame.time.get_ticks()
    slips = game.__dict__.get("_journal_slips") or []
    if not slips:
        return None
    if game.__dict__.get("_journal_slip_t") is None:
        game._journal_slip_t = now
        snd = getattr(game.assets, "page_sfx", None)
        if snd:
            snd.play()
    t = now - game._journal_slip_t
    if t >= SLIP_MS:
        slips.pop(0)
        game._journal_slip_t = None
        return None
    k = min(1.0, t / SLIDE_MS, (SLIP_MS - t) / SLIDE_MS)
    return slips[0], 1 - (1 - k) ** 3


SLIP = pygame.Rect(8, 124, 280, 110)   # (over the Journal's card)


def open_book(state, item=None):
    """The Journal, at the news picked (the most pressing)."""
    from src.states.systems.journal import JournalState
    game = state.game
    found = news(game)
    item = item or (found[0] if found else None)
    game._journal_slips, game._journal_slip_t = [], None
    game.change_state(JournalState(game, state, TAB[item[0]] if item else None, item[1] if item else None))


def event(state, e):
    """J, or a click on the book or the slip. True: used."""
    if not _on(state):
        return False
    if e.type == pygame.KEYDOWN and e.key == KEY:
        open_book(state)
        return True
    if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
        slip = _slip(state)
        if slip and SLIP.collidepoint(e.pos):
            open_book(state, slip[0])
            return True
        r = rect(state)
        if r is not None and r.collidepoint(e.pos):
            open_book(state)
            return True
    return False


def draw(state, screen):
    if not _on(state):
        return
    found = news(state.game)
    r = rect(state)
    if r is not None:
        _draw_book(state.game, screen, r, found)
    slip = _slip(state)
    if slip:
        _draw_slip(state.game, screen, *slip)


def _draw_book(game, screen, r, found):
    from src.ui import book
    t = pygame.time.get_ticks()
    hover = r.collidepoint(pygame.mouse.get_pos())
    colour = book.COVERS.get(str(game.story_manager.get_current_region() or "").upper(), book.COVERS["KANTO"])
    glow = 0.5 + 0.5 * math.sin(t / 260)
    halo = pygame.Surface((r.w + 20, r.h + 20), pygame.SRCALPHA)
    for i in range(22):   # (fading out to nothing)
        pygame.draw.ellipse(halo, (255, 206, 90, int((i / 21) ** 1.6 * (55 + 65 * glow))), halo.get_rect().inflate(-i * 3, -i * 3))
    screen.blit(halo, (r.x - 10, r.y - 10))
    hop = abs(math.sin(t / 190)) * 6 if t % 2400 < 600 else 0   # (a hop now and then)
    b = pygame.Rect(0, 0, 54, 46)
    b.center = (r.centerx - 4, r.centery + 3 - int(hop))
    pygame.draw.rect(screen, (20, 14, 10), b.move(2, 4), border_radius=6)
    pygame.draw.rect(screen, book.mix(colour, (255, 255, 255), 0.18 if hover else 0.06), b, border_radius=6)
    pygame.draw.rect(screen, book.PARCH, (b.x + 5, b.bottom - 9, b.w - 7, 6))   # (the pages' edge)
    pygame.draw.line(screen, book.MUTED, (b.x + 6, b.bottom - 6), (b.right - 4, b.bottom - 6))
    pygame.draw.rect(screen, book.mix(colour, (0, 0, 0), 0.35), (b.x, b.y, 7, b.h), border_top_left_radius=6, border_bottom_left_radius=6)
    pygame.draw.rect(screen, book.GOLD, b.inflate(-18, -20).move(3, -3), 2, border_radius=3)
    pygame.draw.polygon(screen, book.GOLD, [(b.centerx + 3 + 6 * math.sin(a), b.centery - 3 - 6 * math.cos(a)) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)])
    pygame.draw.rect(screen, (252, 236, 190) if hover else book.GOLD, b, 2, border_radius=6)
    c = (b.right - 1, b.y + 2)   # (how many)
    pygame.draw.circle(screen, (20, 14, 10), (c[0] + 1, c[1] + 2), 14)
    pygame.draw.circle(screen, (206, 48, 44), c, 14)
    pygame.draw.circle(screen, (255, 246, 226), c, 14, 2)
    f = book.caps(game, 19)
    n = str(len(found)) if len(found) < 10 else "9+"
    w = f.render(n, True, (255, 255, 255))
    screen.blit(w, w.get_rect(center=c))


def _draw_slip(game, screen, item, out):
    from src.ui import book
    from src.ui.dialogue import wrap_text
    kind, _id, name = item
    col = book.TABS.get(TAB[kind], book.TABS["SIDE"])
    s = pygame.Surface((SLIP.w + 6, SLIP.h + 6), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 110), (4, 5, SLIP.w, SLIP.h), border_radius=6)
    pygame.draw.rect(s, book.PARCH, (0, 0, SLIP.w, SLIP.h), border_radius=6)
    pygame.draw.rect(s, col, (0, 0, 10, SLIP.h), border_top_left_radius=6, border_bottom_left_radius=6)
    pygame.draw.rect(s, book.BRASS, (0, 0, SLIP.w, SLIP.h), 2, border_radius=6)
    book.text(s, HEAD[kind], book.caps(game, 19), 24, 10, col)
    f = book.hand(game, 23)
    for i, line in enumerate(wrap_text(str(name), f, SLIP.w - 44)[:2]):
        book.text(s, line, f, 24, 32 + i * 24)
    foot = "Click to collect" if kind == "feat" else "Click to read"
    book.text(s, foot, book.hand(game, 18), SLIP.w - 14, SLIP.h - 26, book.MUTED, align="right")
    screen.blit(s, (SLIP.x - int((1 - out) * (SLIP.right + 10)), SLIP.y))
