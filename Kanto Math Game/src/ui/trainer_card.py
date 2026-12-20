"""The Trainer Card (Jordan, 11-04): ID No., name, money, Pokedex, play time, Champion titles, the
trainer's picture and the region's badges. The save screen shows the game being played; the load
screen shows the file about to be loaded (read from the file, before it is loaded)."""
import pygame
from src.ui import theme
from src.ui.mon_tags import fit_sprite


def facts_live(game):
    """The card for the game being played."""
    story = game.story_manager
    area = story.get_current_area_data() or {}
    return {
        "name": str(getattr(game, "player_name", "TRAINER")),
        "char": getattr(game, "player_character", "red"),
        "trainer_id": getattr(story, "trainer_id", 0),
        "money": story.money,
        "dex": _dex_count(game.data.data.get("pokedex", {})),
        "seconds": int(getattr(story, "play_seconds", 0)),
        "titles": _titles(game, story.story_flags),
        "region": story.get_current_region(),
        "earned": _earned(story.badges, story.story_flags, story.get_current_region()),
        "party": [(p.id, getattr(p, "form", "normal"), getattr(p, "is_shiny", False))
                  for p in story.player_team[:6] if p is not None],
        "place": area.get("route_name") or (story.current_area_key or "").replace("_", " ").title(),
        "league": _league(story),
    }


def facts_region(game, region):
    """The card for one region of the game being played (the Trainer Card screen's pages, Jordan 12-20: the card cycles
    through every region you've been to): the same trainer, money and time, with that region's badges, Pokedex, Journal,
    League standing and the party kept in that region's storage."""
    story = game.story_manager
    region = str(region).upper()
    out = facts_live(game)
    out["region"] = region
    out["earned"] = _earned(story.badges, story.story_flags, region)
    try:
        from src.states.systems.pokedex import region_dex
        ids = set(region_dex(story.get_region_start(region)))
        caught = {v["id"] for v in game.data.data.get("pokedex", {}).values() if isinstance(v, dict) and v.get("id") in ids}
        if ids:
            out["region_dex"] = (len(caught), len(ids))
    except Exception:
        pass
    try:
        from src.states.systems.home_menu import journal_progress
        done, total = journal_progress(story, region)
        if total:
            out["journal"] = (done, total)
    except Exception:
        pass
    out["champion"] = bool(story.is_region_champion(region))
    if region != str(story.get_current_region()).upper():
        out["league"] = None
    if story.store_key(region) != story.active_store:   # (another storage: that region's own party)
        st = (getattr(story, "region_stores", {}) or {}).get(story.store_key(region)) or {}
        out["party"] = []   # (none kept there yet: an empty row, not this region's party)
        for p in (st.get("team") or []):
            if isinstance(p, dict):   # (a store still as saved)
                p_id, form, shiny, egg = p.get("id"), p.get("form", "normal"), p.get("shiny", False), p.get("is_egg")
            else:
                p_id, form, shiny, egg = getattr(p, "id", None), getattr(p, "form", "normal"), getattr(p, "is_shiny", False), getattr(p, "is_egg", False)
            if p_id and not egg and len(out["party"]) < 6:
                out["party"].append((p_id, form, shiny))
    return out


def _league(story):
    """Paldea's League Card (src/world/paldea_phone.py), once you've made one; else None."""
    if str(story.get_current_region()).upper() != "PALDEA" or not isinstance(story.story_flags.get("pd_league_card"), dict):
        return None
    from src.world import paldea_phone
    return paldea_phone.facts(story)


def facts_from_save(game, data):
    """The card for a save file's data (the dict in game_data_*.json), without loading it."""
    story = data.get("story") or {}
    key = story.get("current_area_key") or ""
    area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(key, {}) or {}
    # (where the save IS: Kanto's areas name no region, and the last region a badge was won in may be another: a League Redo)
    region = str(area.get("region") or ("KANTO" if area else story.get("active_badge_region") or story.get("starting_region") or "KANTO")).upper()
    store = (story.get("region_stores") or {}).get(story.get("active_store") or "", {})
    team = store.get("team") or story.get("player_team") or []
    return {
        "name": str(story.get("player_name", "TRAINER")),
        "char": story.get("player_char", "red"),
        "trainer_id": int(story.get("trainer_id") or 0),
        "money": int(story.get("money", 0)),
        "dex": _dex_count(data.get("pokedex", {})),
        "seconds": int(story.get("play_seconds", 0)),
        "titles": _titles(game, story.get("story_flags") or {}),
        "region": region,
        "earned": _earned(story.get("badges") or {}, story.get("story_flags") or {}, region),
        "party": [(p.get("id"), p.get("form", "normal"), p.get("shiny", False))
                  for p in team[:6] if isinstance(p, dict) and p.get("id")],
        "place": area.get("route_name") or key.replace("_", " ").title(),
    }


def _earned(badges, flags, region):
    """A region's won badges; Paldea's are its Gym Leaders' flags (the Badge Case's Victory Road, 12-20)."""
    out = list((badges or {}).get(region, []))
    if str(region).upper() == "PALDEA":
        from src.world.paldea_story import GYM_FLAGS
        out += [f for f in GYM_FLAGS if (flags or {}).get(f) and f not in out]
    return out


def _dex_count(dex):
    return len({v["id"] for v in dex.values() if isinstance(v, dict) and "id" in v})


def _titles(game, flags):
    starts = game.loader.area_data.get("REGION_START", {})
    sm = game.story_manager
    return sum(1 for r, cfg in starts.items() if not cfg.get("travel_only") and flags.get(sm.champion_flag(r)))


_BADGE_CASE = {}  # one badge case per game: its badge art for every region


def _badge_case(game):
    case = _BADGE_CASE.get(id(game))
    if case is None:
        from src.states.systems.badge_case import BadgeCaseState
        case = _BADGE_CASE[id(game)] = BadgeCaseState(game, None)
    return case


class TrainerCard:
    def __init__(self, game, facts):
        self.game, self.facts = game, facts
        assets = game.assets
        img = assets.get_player_image(facts["char"] or "red")
        self.trainer_img = fit_sprite(img, 230, 250) if img else None
        self.party_icons = []
        for pid, form, shiny in facts["party"]:
            try:
                icon = assets.get_pokemon_image(pid, form, shiny)
            except Exception:
                icon = None
            self.party_icons.append(fit_sprite(icon, 58, 58) if icon else None)
        self.badges = []  # (sprite, earned) for each Gym of the region
        self.accent = (70, 92, 150)
        try:
            case = _badge_case(game)
            region = facts["region"]
            self.accent = case.REGION_COLORS.get(region, self.accent)
            badge_map = case.region_maps.get(region, {})
            for i in range(1, max(badge_map.values(), default=0) + 1):
                sprite = case.badge_sprites.get(region, {}).get(i)
                self.badges.append((pygame.transform.smoothscale(sprite, (52, 52)) if sprite else None,
                                    any(badge_map.get(b) == i for b in facts["earned"])))
        except Exception:  # (a region without a badge case page: no badge row)
            pass
        self.league = facts.get("league")   # (Paldea's League Card: its colour, frame, title and photo - G11 12-15)
        if self.league:
            self.accent = tuple(self.league["bg"])
            if self.league.get("photo"):
                try:
                    self.trainer_img = fit_sprite(pygame.image.load(self.league["photo"]).convert(), 250, 250)
                except (pygame.error, OSError):
                    pass

    def rows(self):
        f = self.facts
        secs = f["seconds"]
        out = [("NAME", f["name"]), ("MONEY", f"${f['money']:,}"), ("POKEDEX", str(f["dex"])),
               ("PLAY TIME", f"{secs // 3600}:{secs // 60 % 60:02d}"), ("CHAMPION TITLES", str(f["titles"]))]
        if f.get("region_dex"):   # (a region's own page, the Trainer Card screen: its Pokedex and its League)
            caught, total = f["region_dex"]
            out[2] = (f"{str(f['region']).upper()} DEX", f"{caught} / {total}")
        if f.get("journal"):
            done, total = f["journal"]
            out.append(("JOURNAL", f"{done} / {total}"))
        if "champion" in f:
            out[4] = ("LEAGUE", "Champion" if f["champion"] else "Challenger")
        if getattr(self, "league", None):
            out[1] = ("TITLE", self.league["title"])
        return out

    def draw(self, screen, c):
        """The card in rect c (made for 764 x 448, any size works): the Royal RPG look (Jordan 12-20, src/ui/rpg.py) -
        a gilded frame with gems in the region's colour, a header band, the facts on a parchment inset, the trainer
        on a lit pedestal in a frame of their own, the region's badges on round plates along the bottom."""
        from src.ui import rpg
        f, accent = self.game.assets.fonts, tuple(self.accent)[:3]
        c = pygame.Rect(c)
        k = min(c.w / 764.0, c.h / 448.0)
        rpg.gilded_frame(screen, c, accent, fill=rpg.LEATHER)
        if getattr(self, "league", None):   # (Paldea's League Card: its own background colour inside the frame)
            lay = pygame.Surface(c.inflate(-16, -16).size, pygame.SRCALPHA)
            lay.fill((*accent, 70))
            screen.blit(lay, c.inflate(-16, -16).topleft)
        band = pygame.Rect(c.x + 16, c.y + 16, c.w - 32, int(46 * k))
        pygame.draw.rect(screen, theme.shade(accent, 0.8), band, border_radius=6)
        hi = pygame.Surface((band.w, band.h // 2), pygame.SRCALPHA)
        hi.fill((255, 255, 255, 24))
        screen.blit(hi, band.topleft)
        pygame.draw.rect(screen, rpg.GOLD, band, 2, border_radius=6)
        if getattr(self, "league", None) and self.league.get("frame"):
            pygame.draw.rect(screen, self.league["frame"], c.inflate(-6, -6), 4, border_radius=10)
        title = "LEAGUE CARD" if getattr(self, "league", None) else "TRAINER CARD"
        tf = f["button"] if k >= 0.95 else f["s_med"]
        rpg.ink_text(screen, title, tf, band.x + 18, band.centery)
        region = str(self.facts.get("region") or "").upper()
        if region:
            x = band.x + 30 + tf.size(title)[0]
            rpg.corner_gem(screen, x, band.centery, rpg.GOLD, 6)
            rpg.gold_text(screen, region, f["label"], x + 14, band.centery, color=rpg.GOLD_LIGHT)
        rpg.gold_text(screen, f"ID No. {self.facts['trainer_id']:05d}", f["label"], band.right - 16,
                      band.centery, align="right", color=rpg.GOLD_LIGHT)

        body_top = band.bottom + int(14 * k)
        strip_h = int(78 * k)
        strip = pygame.Rect(c.x + 22, c.bottom - 22 - strip_h, c.w - 44, strip_h)
        spot_w = int(c.w * 0.36)
        spot = pygame.Rect(c.right - 24 - spot_w, body_top, spot_w, strip.y - 14 - body_top)
        facts = pygame.Rect(c.x + 22, body_top, spot.x - 16 - (c.x + 22), spot.h)
        rpg.inset(screen, facts)
        rows = self.rows()
        rh = facts.h / max(1, len(rows))
        lf, vf0 = f["label"], f["s_med"]
        for i, (label, value) in enumerate(rows):
            y = int(facts.y + i * rh)
            mid = int(y + rh / 2)
            rpg.gold_text(screen, label, lf, facts.x + 16, mid)
            vf = vf0 if vf0.size(value)[0] <= facts.w - lf.size(label)[0] - 50 else lf
            rpg.ink_text(screen, value, vf, facts.right - 14, mid, align="right")
            if i < len(rows) - 1:
                rpg.divider(screen, facts.x + 10, int(y + rh), facts.w - 20)
        rpg.gilded_frame(screen, spot, accent, fill=rpg.LEATHER_DARK, shadow=False)
        glow = pygame.Surface(spot.size, pygame.SRCALPHA)
        for r in range(int(spot.h * 0.48), 0, -12):
            pygame.draw.circle(glow, (*accent, 9), (spot.w // 2, int(spot.h * 0.48)), r)
        pygame.draw.ellipse(glow, (*accent, 60), (spot.w * 0.18, spot.h - 44, spot.w * 0.64, 24))
        screen.blit(glow, spot.topleft)
        if self.trainer_img:
            img = self.trainer_img
            room = spot.h - (64 if self.facts.get("champion") else 28)   # (room under the CHAMPION plaque)
            if img.get_height() > room or img.get_width() > spot.w - 24:
                img = fit_sprite(img, spot.w - 24, room)
            screen.blit(img, img.get_rect(midbottom=(spot.centerx, spot.bottom - 20)))
        if self.facts.get("champion"):
            plaque = pygame.Rect(0, 0, min(spot.w - 30, 150), 26)
            plaque.midtop = (spot.centerx, spot.y + 12)
            pygame.draw.rect(screen, theme.shade(accent, 0.75), plaque, border_radius=6)
            pygame.draw.rect(screen, rpg.GOLD, plaque, 1, border_radius=6)
            rpg.ink_text(screen, "CHAMPION", f["caption"], plaque.centerx, plaque.centery,
                         align="center", color=rpg.GOLD_LIGHT)

        # The region's badges along the bottom, on round plates.
        rpg.gilded_frame(screen, strip, accent, fill=rpg.LEATHER_DARK, gems=True, shadow=False, radius=8)
        if not self.badges:
            rpg.ink_text(screen, "No Gym badges in this region", f["label"], strip.centerx,
                         strip.centery, align="center", color=rpg.INK_DIM)
            return
        inner = strip.inflate(-50, 0)
        step = inner.w / len(self.badges)
        rr = int(min(step / 2 - 4, strip.h / 2 - 9))
        for i, (sprite, earned) in enumerate(self.badges):
            cx = int(inner.x + step * (i + 0.5))
            cy = strip.centery
            pygame.draw.circle(screen, (50, 38, 30), (cx, cy), rr)
            pygame.draw.circle(screen, rpg.GOLD if earned else (90, 70, 50), (cx, cy), rr, 2)
            if sprite:
                img = pygame.transform.smoothscale(sprite, (int(rr * 1.7), int(rr * 1.7)))
                if earned:
                    rpg.shine(screen, (cx, cy), rr + 8)
                else:
                    img.fill((60, 50, 44), special_flags=pygame.BLEND_RGB_MULT)
                    img.set_alpha(110)
                screen.blit(img, img.get_rect(center=(cx, cy)))

    def draw_party(self, screen, x, y, w):
        """The party's icons in a row of six gilded boxes, w wide."""
        from src.ui import rpg
        cell = w // 6
        for i in range(6):
            r = pygame.Rect(x + i * cell, y, cell - 6, cell - 6)
            pygame.draw.rect(screen, rpg.LEATHER_DARK, r, border_radius=6)
            pygame.draw.rect(screen, rpg.GOLD_DARK, r, 2, border_radius=6)
            icon = self.party_icons[i] if i < len(self.party_icons) else None
            if icon:
                if icon.get_width() > r.w - 4 or icon.get_height() > r.h - 4:
                    icon = fit_sprite(icon, r.w - 4, r.h - 4)
                screen.blit(icon, icon.get_rect(center=r.center))
