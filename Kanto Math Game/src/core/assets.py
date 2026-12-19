# [REF-0011: Asset Manager]
import os
import pygame
import random
import base64
import io
import json
from src.utils import Utils, MultiFont
from src.config import POKEMON_GSC_BASE64, WHITE, VOLUME, RED, sfx_volume


class AssetManager:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        script_dir = os.path.dirname(os.path.abspath(__file__))

        possible_dirs = [
            script_dir,
            os.path.dirname(script_dir),
            os.path.dirname(os.path.dirname(script_dir)),
        ]

        self.assets_dir = None
        for base in possible_dirs:
            candidate = os.path.join(base, "assets")
            if os.path.exists(candidate):
                self.assets_dir = candidate
                self.base_dir = base
                break

        if not self.assets_dir:
            self.assets_dir = os.path.join(script_dir, "assets")
            self.base_dir = script_dir

        print(f"DEBUG: Script running from → {script_dir}")
        print(f"DEBUG: Assets folder found at → {self.assets_dir}")

        if os.path.exists(self.assets_dir):
            visible = os.listdir(self.assets_dir)
            json_files = [f for f in visible if f.endswith(".json")]
            msg = f"✓ Assets folder FOUND! {len(visible)} items "
            print(
                msg +
                f"({len(json_files)} JSON files)"
            )
            print(f"   JSONs: {json_files}")
        else:
            print(f"✗ CRITICAL: Assets folder missing at {self.assets_dir}")

        self.sprites_dir = Utils.get_actual_path(os.path.join(self.assets_dir, "graphics"), "sprites")
        self.pokemon_sprites_dir = Utils.get_actual_path(
            self.sprites_dir, "pokemon"
        )
        self.back_sprites_dir = Utils.get_actual_path(
            self.pokemon_sprites_dir, "back"
        )
        self.shiny_back_sprites_dir = Utils.get_actual_path(
            self.back_sprites_dir, "shiny"
        )
        self.shiny_sprites_dir = Utils.get_actual_path(
            self.pokemon_sprites_dir, "shiny"
        )
        self.mega_sprites_dir = Utils.get_actual_path(
            self.pokemon_sprites_dir, "mega")
        self.gmax_sprites_dir = Utils.get_actual_path(
            self.pokemon_sprites_dir, "gmax")
        self.alt_sprites_dir = Utils.get_actual_path(
            self.pokemon_sprites_dir, "altform"
        )
        self.items_sprites_dir = Utils.get_actual_path(
            self.sprites_dir, "items")
        self.trainers_dir = Utils.get_actual_path(self.assets_dir, "trainers")

        if not os.path.exists(self.trainers_dir):
            check_path = Utils.get_actual_path(self.sprites_dir, "trainers")
            if os.path.exists(check_path):
                self.trainers_dir = check_path
        self.player_trainers_dir = Utils.get_actual_path(
            self.trainers_dir, "player")
        self.backgrounds_dir = Utils.get_actual_path(
            os.path.join(self.assets_dir, "graphics"), "backgrounds")
        self.kanto_backgrounds_dir = Utils.get_actual_path(
            self.backgrounds_dir, "kanto"
        )
        self.johto_backgrounds_dir = Utils.get_actual_path(
            self.backgrounds_dir, "johto"
        )
        self.battle_backgrounds_dir = Utils.get_actual_path(
            self.backgrounds_dir, "battle"
        )
        self.overworld_dir = Utils.get_actual_path(
            self.assets_dir, "overworld")
        self.sounds_dir = Utils.get_actual_path(os.path.join(self.assets_dir, "audio"), "sounds")
        if not os.path.exists(self.sounds_dir):
            self.sounds_dir = Utils.get_actual_path(
                self.pokemon_sprites_dir, "sounds")
        self.cries_dir = Utils.get_actual_path(self.sounds_dir, "cries")

        self.sprite_map = Utils.index_files(self.pokemon_sprites_dir)
        self.back_sprite_map = Utils.index_files(self.back_sprites_dir)
        self.shiny_back_sprite_map = Utils.index_files(
            self.shiny_back_sprites_dir)
        self.shiny_sprite_map = Utils.index_files(self.shiny_sprites_dir)
        self.mega_sprite_map = Utils.index_files(self.mega_sprites_dir)
        self.gmax_sprite_map = Utils.index_files(self.gmax_sprites_dir)
        self.alt_sprite_map = Utils.index_files(self.alt_sprites_dir)
        self.cry_map = Utils.index_files(self.cries_dir)
        self.item_map = Utils.index_files(self.items_sprites_dir)
        self.trainer_map = Utils.index_files(self.trainers_dir)
        
        # ARCHITECT: Use recursive indexing for battle backgrounds to support nested 
        # regional, gym, and elite folders automatically.
        self.battle_bg_map = {}
        for root, _, files in os.walk(self.battle_backgrounds_dir):
            for f in files:
                if f.lower().endswith(".png"):
                    self.battle_bg_map[f.lower()] = os.path.relpath(os.path.join(root, f), self.battle_backgrounds_dir)

        self.kanto_bg_map = Utils.index_files(self.kanto_backgrounds_dir)
        self.johto_bg_map = Utils.index_files(self.johto_backgrounds_dir)
        self.badges_dir = Utils.get_actual_path(os.path.join(self.assets_dir, "graphics"), "badges")
        self.player_trainer_map = Utils.index_files(self.player_trainers_dir)
        self.sound_map = Utils.index_files(self.sounds_dir)

        self.font_path = Utils.get_actual_path(
            os.path.join(self.assets_dir, "fonts"), "pokemon_gsc.ttf")   # (12-09: one copy; the three old copies were the same file)
        # The game draws on one fixed 1280x720 canvas on every device (see Game), so every
        # layout uses the same sizes; phones and tablets just see it scaled up.
        self.is_pc = True
        self.font_scale = 0.5
        self.fonts = {
            "big": self._load_font(int(
                width * 0.065 * self.font_scale), bold=True),
            "med": self._load_font(int(
                width * 0.06 * self.font_scale), bold=True),
            "s_med": self._load_font(int(
                width * 0.04 * self.font_scale), bold=True),
            "num": self._load_font(int(
                width * 0.06 * self.font_scale), bold=True),
            "small": self._load_font(int(
                width * 0.02 * self.font_scale), bold=True),
            "tiny": self._load_font(int(
                width * 0.015 * self.font_scale), bold=True),
            # The redesigned battle screen and menus (src/ui/theme.py): labels and buttons.
            "caption": self._load_font(16, bold=True),
            "label": self._load_font(20, bold=True),
            "button": self._load_font(28, bold=True),
            "dialog": self._load_font(32, bold=True),
        }

        from src.ui import theme
        theme.FONTS = self.fonts  # (old Buttons pick a readable size from these)
        self.ball_imgs = self._load_balls()
        self.ui_ball = pygame.transform.scale(
            self.ball_imgs[0], (int(width * 0.04), int(width * 0.04))
        )
        self.go_img = self._load_go_img()

        self.shiny_sfx = self._load_sound("shiny.ogg")
        self.heal_sfx = self._load_sound("heal.ogg")
        self.page_sfx = self._load_sound("page_flip.wav")   # (the Journal's page turn: our own, dev/builders/make_page_flip_sound.py)
        self.alert_sfx = self._load_sound("scene_alert.wav")   # (a story scene starts: someone's noticed you; our own chime)
        self.ui_sfx = {k: self._load_sound(f"ui_{k}.wav") for k in ("select", "back", "correct", "wrong")}
        self.music_playlist = self._load_music()
        self.game_text = {}

        self.movesets = {}
        self.pokemon_names = self._load_pokemon_data()

    def _form_id(self, base, form):
        """Our id for a species' form ((50, "alolan") -> 2008), from every region's FORM_MAP."""
        cache = self.__dict__.get("_form_ids")
        if cache is None:
            from src.ui import theme
            game = theme.GAME
            fm = game.loader.area_data.get("FORM_MAP", {}) if game is not None and getattr(game, "loader", None) else {}
            cache = {(int(m.get("id", 0)), str(m.get("form", "")).lower()): int(k) for k, m in fm.items()}
            if fm:
                self._form_ids = cache
        return cache.get((int(base), str(form).lower()))

    def alt_picture(self, name):
        """A picture in altform/ by its file's name ("966_starmobile_segin"), or None."""
        f = self.alt_sprite_map.get(f"{name}.png".lower())
        return pygame.image.load(os.path.join(self.alt_sprites_dir, f)).convert_alpha() if f else None

    def get_pokemon_image(self, p_id, form, is_shiny, placeholder=True):
        """Retreives the correct sprite surface from assets based on
        metadata."""
        target_dir = self.pokemon_sprites_dir
        target_map = self.sprite_map
        fname_lower = f"{p_id}.png"
        if form == "eternamax":   # (Eternamax Eternatus: its picture is filed as 890's Gigantamax)
            form = "gmax"

        if p_id >= 2000 and fname_lower in target_map:
            form = "normal"
        elif p_id < 2000 and form not in ("normal", "gmax", "primal") and not str(form).startswith("mega"):
            fid = self._form_id(p_id, form)  # a regional form's art is under its own id (Alolan Diglett: 2008)
            if fid and f"{fid}.png" in target_map:
                p_id, form, fname_lower = fid, "normal", f"{fid}.png"
            elif fid:  # a form whose art is in altform/ under another name (the loader's FORM_ART)
                from src.pokemon.loader import PokemonLoader
                art = PokemonLoader.FORM_ART.get(fid)
                if art and art in self.alt_sprite_map:
                    return pygame.image.load(os.path.join(self.alt_sprites_dir, self.alt_sprite_map[art])).convert_alpha()

        if form == "normal" and fname_lower not in target_map:
            padded_name = f"{int(p_id):03d}.png"
            if padded_name in target_map:
                fname_lower = padded_name

        if form == "normal":
            target_dir = self.pokemon_sprites_dir
            target_map = self.sprite_map

        elif form.startswith("mega") or form == "primal":
            target_dir = self.mega_sprites_dir
            target_map = self.mega_sprite_map

            if form == "mega":
                fname_lower = f"{p_id}_mega.png"
            elif form == "primal":
                fname_lower = f"{p_id}_primal.png"
            else:
                suffix = form[4:].lstrip("_")
                fname_lower = f"{p_id}_mega_{suffix}.png".lower()

        elif form == "gmax":
            target_dir = self.gmax_sprites_dir
            target_map = self.gmax_sprite_map

            if "_" in form and form != "gmax":
                fname_lower = f"{p_id}_{form}.png".lower()
            else:
                fname_lower = f"{p_id}_gmax.png"

        elif form != "normal":
            if p_id != 201:
                target_dir = self.alt_sprites_dir
                target_map = self.alt_sprite_map
            sep = "-" if p_id == 201 else "_"
            fname_lower = f"{p_id}{sep}{form}.png".lower()

        if is_shiny:
            shiny_fname = self.shiny_sprite_map.get(fname_lower)
            if shiny_fname:
                path = os.path.join(self.shiny_sprites_dir, shiny_fname)
                if os.path.exists(path):
                    return pygame.image.load(path).convert_alpha()

        actual_fname = target_map.get(fname_lower)
        if actual_fname:
            path = os.path.join(target_dir, actual_fname)
            if os.path.exists(path) and not os.path.isdir(path):
                return pygame.image.load(path).convert_alpha()

        if form not in ("normal", None) and p_id < 2000:  # a form with no art of its own: the species' picture
            base = self.get_pokemon_image(p_id, "normal", is_shiny, placeholder=False)
            if base is not None:
                return base
        if not placeholder:
            return None
        s = pygame.Surface((100, 100), pygame.SRCALPHA)
        pygame.draw.circle(s, (100, 100, 100), (50, 50), 40)
        return s

    def get_badge_image(self, badge_index, region="kanto"):
        """Loads [region]_X.png for badges 1-8."""
        fname = f"{region.lower()}_{badge_index}.png"
        path = Utils.get_actual_path(self.badges_dir, fname)
        if os.path.exists(path):
            return pygame.image.load(path).convert_alpha()

        path = Utils.get_actual_path(self.items_sprites_dir, fname)
        if os.path.exists(path):
            return pygame.image.load(path).convert_alpha()
        return None

    def get_item_image(self, item_name):
        """Smart look-up for item sprites using various naming conventions."""
        if not item_name:
            return None

        base = item_name.lower()
        if base.startswith("hm_"):  # every HM: the HM disc (Jordan, 11-03)
            base = "hm-disc"
        elif base.startswith("battle_cd_"):  # (XD's Battle CDs: one disc picture for all 50)
            base = "battle-cd"
        elif base.startswith("dynamax_crystal_"):  # (Galar's twelve Dynamax Crystals: Shield's one picture, G12)
            base = "dynamax-crystal"
        elif len(base) >= 4 and base.startswith("tm") and base[2:].isdigit():  # (TM001 on: one list in every region)  # a TM: its move type's disc
            from src.pokemon import tms
            from src.ui import theme
            info = tms.info(theme.GAME, item_name) if theme.GAME is not None else {}
            base = f"tm-{str(info.get('type', 'normal')).lower()}"
        candidates = [
            f"{base}.png",
            f"{base.replace('_', '-')}.png",
            f"{base.replace('_', '')}.png",
            (f"{base}-ball.png" if "ball" in base and "-ball" not in base
             else None)
        ]

        for cand in candidates:
            if cand and cand in self.item_map:
                path = os.path.join(
                    self.items_sprites_dir, self.item_map[cand])
                return pygame.transform.scale(
                    pygame.image.load(path).convert_alpha(), (40, 40))

        return None

    def get_random_battle_background(self, battle_type, area_name=""):
        if not battle_type:
            return None

        candidates = []
        battle_type_lower = battle_type.lower()
        area_name_lower = (
            area_name.lower().replace(" ", "_").replace("_city", "")
            if area_name
            else ""
        )

        override_bg = None
        if "power_plant" in area_name_lower:
            override_bg = "battle_power_plant.png"
        elif "diglett" in area_name_lower:
            override_bg = "battle_diglett_cave.png"
        elif "safari" in area_name_lower:
            override_bg = "battle_safari_zone.png"

        if override_bg and override_bg in self.battle_bg_map:
            path = os.path.join(
                self.battle_backgrounds_dir,
                self.battle_bg_map[override_bg]
            )
            try:
                return pygame.image.load(path).convert()
            except Exception:
                pass

        if "gym" in battle_type_lower and area_name_lower:
            target_fname = f"battle_gym_{area_name_lower}.png"
            if target_fname in self.battle_bg_map:
                path = os.path.join(self.battle_backgrounds_dir, self.battle_bg_map[target_fname])
                try:
                    return pygame.image.load(path).convert()
                except Exception:
                    pass
            # No art for this gym yet: the generic arena, not another town's gym.
            return self.get_generic_background("battle_gym")

        battle_type_lower = {"water": "ocean", "outdoor": "field"}.get(battle_type_lower, battle_type_lower)

        prefix = f"battle_{battle_type_lower}"
        for fname_lower, fname_actual in self.battle_bg_map.items():
            if fname_lower.startswith(prefix):
                candidates.append(fname_actual)
        candidates = self._for_time_of_day(candidates)

        if candidates:
            chosen_bg = random.choice(candidates)
            path = os.path.join(self.battle_backgrounds_dir, chosen_bg)
            try:
                return pygame.image.load(path).convert()
            except Exception:
                return None

        return self.get_generic_background(f"battle_{battle_type_lower}")

    @staticmethod
    def time_of_day(now=None):
        """"night" (8pm-6am), "eve" (5pm-8pm) or "" (day), from the game's clock (src/world/game_clock.py)."""
        from src.world import game_clock
        return game_clock.battle_tag(now)

    def _for_time_of_day(self, files, now=None):
        """Battle backgrounds for this time of day: the evening or night ones (named ..._eve.png /
        ..._night.png, from Pokemon Journeys) when it's then and there are some, else the daytime ones."""
        def tag(f):
            stem = os.path.splitext(os.path.basename(f))[0].lower()
            return next((t for t in ("eve", "night") if stem.endswith("_" + t)), "")
        now_tag = self.time_of_day(now)
        timed = [f for f in files if now_tag and tag(f) == now_tag]
        return timed or [f for f in files if not tag(f)]

    def get_league_background(self, name):
        """A Pokemon Journeys league arena for an Elite Four or Champion room without its own art:
        the same one every time for the same room."""
        import zlib
        kind = "champion" if "champion" in str(name).lower() else "elite"
        files = sorted(f for n, f in self.battle_bg_map.items() if n.startswith(f"battle_{kind}_j"))
        if not files:
            return None
        rel = files[zlib.crc32(str(name).lower().encode()) % len(files)]
        try:
            return pygame.image.load(os.path.join(self.battle_backgrounds_dir, rel)).convert()
        except Exception:
            return None

    # One Pokemon Center and one shop for every town of a region, before any town's own (Jordan): Kalos's
    # Center has its shop inside (10-30); Orre's are Pokemon Orre's Phenac Center and Mart (11-01,
    # dev/builders/render_orre_backgrounds.py). Nurse Joy and the clerk are in the pictures.
    REGION_BUILDINGS = {"KALOS": {"center": "kalos_center.png", "mart": "kalos_center.png"},
                        "ORRE": {"center": "orre_center.png", "mart": "orre_mart.png"},
                        # Johto's are SoulSilver's own Center and Mart, the rooms every Johto town walks in (11-22,
                        # dev/builders/make_johto_buildings.py); the Goldenrod Dept. Store has its own floors.
                        "JOHTO": {"center": "johto_center.png", "mart": "johto_mart.png"}}

    # A town whose shop is not the region's one (Goldenrod's Dept. Store, its own ground floor in SoulSilver).
    AREA_BUILDINGS = {"GOLDENROD_CITY": {"mart": "goldenrod_dept_store.png"}}

    def get_region_building(self, region, kind="center", area=None):
        """The region's shared Pokemon Center ('center') or shop ('mart') picture (a town's own first, AREA_BUILDINGS), or None."""
        name = self.AREA_BUILDINGS.get(str(area or "").upper(), {}).get(kind) or             self.REGION_BUILDINGS.get(str(region or "").upper(), {}).get(kind)
        return self.get_background(name) if name else None

    # A Pokemon Center and Mart for the towns of a region (or sub-region) without their own picture, before
    # the stand-ins (11-04, dev/builders/render_interiors.py: Pokemon Journeys' rooms). No one is in them.
    REGION_DEFAULT_BUILDINGS = {
        "KANTO": {"center": "kanto_center.png", "mart": "kanto_mart.png"},
        "SEVII": {"center": "kanto_center.png", "mart": "kanto_mart.png"},
        "JOHTO": {"center": "kanto_center.png", "mart": "kanto_mart.png"},
        "ORANGE": {"center": "kanto_center.png", "mart": "kanto_mart.png"},
        "HOENN": {"center": "hoenn_center.png", "mart": "hoenn_mart.png"},
    }

    def get_region_default_building(self, area_data, kind="center"):
        """The Center ('center') or Mart ('mart') picture for a town of this area's region (its sub-region's
        first) that has none of its own, or None."""
        for region in (area_data.get("subregion"), area_data.get("region") or "KANTO"):
            name = self.REGION_DEFAULT_BUILDINGS.get(str(region or "").upper(), {}).get(kind)
            if name:
                return self.get_background(name)
        return None

    # Stand-in art for places that don't have their own yet (backgrounds/generic).
    GENERIC_BACKGROUNDS = {
        "center": "pokemoncenter.png", "mart": "mart1.png",
        "gym": "generic/gym.png", "lab": "generic/lab.png", "house": "generic/house.png",
        "building": "generic/building.png", "town": "generic/town.png",
        "battle_gym": "generic/battle_gym.png", "battle_elite": "generic/battle_elite.png",
        "battle_indoor": "generic/battle_indoor.png", "battle_sand": "generic/battle_sand.png",
    }

    def generic_kind(self, name):
        """Which stand-in suits a missing background, from its file name."""
        n = str(name).lower()
        if n.startswith("battle_"):
            if "gym" in n:
                return "battle_gym"
            if any(k in n for k in ("elite", "champion", "will", "league")):
                return "battle_elite"
            return "battle_indoor"
        for kind, keys in (("center", ("center", "pokecenter")), ("mart", ("mart", "shop")),
                           ("gym", ("gym",)), ("lab", ("lab",)),
                           ("house", ("mom", "home", "house"))):
            if any(k in n for k in keys):
                return kind
        return "building"

    def get_generic_background(self, kind):
        rel = self.GENERIC_BACKGROUNDS.get(kind) or self.GENERIC_BACKGROUNDS.get(self.generic_kind(kind))
        if not rel or not self.backgrounds_dir:
            return None
        path = os.path.join(self.backgrounds_dir, *rel.split("/"))
        try:
            return pygame.image.load(path).convert()
        except Exception:
            return None

    def get_trainer_image(self, name):
        name_lower = name.lower()
        real_name = self.trainer_map.get(name_lower)

        if not real_name and not name_lower.endswith(".png"):
            real_name = self.trainer_map.get(f"{name_lower}.png")

        if not real_name and "." in name_lower:
            base = name_lower.rsplit(".", 1)[0]
            real_name = self.trainer_map.get(base)
            if not real_name:
                real_name = self.trainer_map.get(f"{base}.png")

        if real_name:
            path = os.path.join(self.trainers_dir, real_name)
            try:
                img = pygame.image.load(path).convert_alpha()
                h = int(self.height * 0.6)
                w = int(img.get_width() * (h / img.get_height()))
                return pygame.transform.scale(img, (w, h))
            except Exception:
                pass
        return None

    def get_player_image(self, name, back=False, frames=False):
        """A player sprite. A back sprite may be a strip of square frames side by side (a throw, as
        in Essentials, e.g. ash_back.png): its first frame, or every frame with frames=True."""
        suffix = "_back.png" if back else ".png"
        fname = f"{name.lower()}{suffix}"
        real_name = self.player_trainer_map.get(fname)
        if not real_name:
            return None
        img = pygame.image.load(os.path.join(self.player_trainers_dir, real_name)).convert_alpha()
        w, h = img.get_size()
        strip = [img]
        if back and w >= 2 * h and w % h == 0:
            strip = [img.subsurface((i * h, 0, h, h)).copy() for i in range(w // h)]
        return strip if frames else strip[0]

    def get_cry(self, p_id):
        cry_fname = f"{p_id}.ogg"
        cry_fname_pad = f"{p_id:04d}.ogg"
        real_cry = self.cry_map.get(cry_fname) or self.cry_map.get(
            cry_fname_pad)
        if real_cry:
            return os.path.join(self.cries_dir, real_cry)
        return None

    def _load_font(self, size, bold=False):
        # The UI restyle (11-21, after Solar Eclipse): Power Clear drawn as a pixel font
        # (src/ui/fonts.py PixelFont); the old Pokemon GSC font below stays as the backup.
        pixel = Utils.get_actual_path(os.path.join(self.assets_dir, "fonts"), "power_clear_bold.ttf")
        if os.path.exists(pixel):
            try:
                from src.ui.fonts import PixelFont
                try:
                    fallback = pygame.font.SysFont("Arial", size, bold=bold)
                except Exception:
                    fallback = pygame.font.Font(None, size)
                font = PixelFont(pixel, size, fallback=fallback)
                font.render("Test", False, WHITE)
                return font
            except Exception as e:
                print(f"Failed to load font {pixel}: {e}")
        primary_font = None
        candidates = [  # the rebuilt font has a proper accented e (Pokémon)
            self.font_path,
        ]
        from src.ui.fonts import TightFont
        for path in candidates:
            if primary_font:
                break
            if os.path.exists(path):
                try:
                    font = TightFont(path, size)  # the games' proportional spacing
                    font.render("Test", False, WHITE)
                    primary_font = font
                except Exception as e:
                    print(f"Failed to load font {path}: {e}")

        if not primary_font:
            try:
                font_data = base64.b64decode(POKEMON_GSC_BASE64)
                font_file = io.BytesIO(font_data)
                font = pygame.font.Font(font_file, size)
                font.render("Test", False, WHITE)
                primary_font = font
                print("✓ Primary font loaded from embedded data.")
            except Exception as e:
                print(f"Embedded font failed: {e}")

        if not primary_font:
            print("Using system font as primary backup.")
            primary_font = pygame.font.SysFont("Verdana", size, bold=bold)

        try:
            primary_font.set_bold(bold)
        except (AttributeError, pygame.error):
            pass

        try:
            fallback_font = pygame.font.SysFont("Arial", size, bold=bold)
        except Exception:
            fallback_font = pygame.font.Font(None, size)

        return MultiFont(primary_font, fallback_font)

    def get_text(self, key, default=None, **kwargs):
        """Retrieves text from loaded GAME_TEXT, formatting with kwargs. Falls
        back to 'default' if key is missing, or returns 'key' string if both
        are missing."""
        if key in self.game_text:
            text = self.game_text[key]
        else:
            text = default if default is not None else key

        if isinstance(text, list):
            if kwargs:
                return [self._format(line, kwargs) for line in text]
            return text

        if kwargs:
            return self._format(text, kwargs)
        return text

    @staticmethod
    def _format(line, kwargs):
        """str.format that leaves tokens it wasn't given ({friend_name}...) for a later pass."""
        class Keep(dict):
            def __missing__(self, k):
                return "{" + k + "}"
        try:
            return line.format_map(Keep(kwargs))
        except Exception:
            return line

    MAP_KINDS = ("towns", "routes")  # rendered map backgrounds: backgrounds/<region>/towns|routes

    def map_backgrounds(self):
        """{(kind, area key): path} for every rendered town/route background, kept in its region's
        folder (backgrounds/<region>/towns and backgrounds/<region>/routes; dev/builders/
        render_journeys_backgrounds.py, render_orre_backgrounds.py, clean_kalos_maps.py)."""
        if getattr(self, "_map_bg_paths", None) is None:
            self._map_bg_paths = {}
            root = self.backgrounds_dir
            for region in sorted(os.listdir(root)) if root and os.path.isdir(root) else []:
                for kind in self.MAP_KINDS:
                    folder = os.path.join(root, region, kind)
                    if os.path.isdir(folder):
                        for f in os.listdir(folder):
                            if f.lower().endswith(".png"):
                                self._map_bg_paths[(kind, f[:-4].lower())] = os.path.join(folder, f)
        return self._map_bg_paths

    def background_ahead(self, kind, area_key):
        """get_journeys_background's picture read from disk ahead, on a worker thread (12-18, Jordan "cut pauses": Galar's
        Wild Area's, read on the step into it); the main thread only converts it."""
        name = str(area_key).lower()
        raw = self.__dict__.setdefault("_journeys_raw", {})
        for key, path in list(self.map_backgrounds().items()):   # (its own and its zones' - <key>_<zone>: the Wild Area's)
            if key[0] != kind or not (key[1] == name or key[1].startswith(name + "_")):
                continue
            if key in raw or key in self.__dict__.get("_journeys_bgs", {}) or not path:
                continue
            try:
                raw[key] = pygame.image.load(path)
            except pygame.error:
                pass

    def get_journeys_background(self, kind, area_key):
        """A town ('towns') or route ('routes') background rendered from a fan game's maps (Pokemon
        Journeys, Pokemon Orre) or the cleaned X/Y maps, from its region's folder. None where there
        isn't one."""
        cache = self.__dict__.setdefault("_journeys_bgs", {})
        key = (kind, str(area_key).lower())
        raw = self.__dict__.get("_journeys_raw", {}).pop(key, None)
        if key not in cache and raw is not None:   # (read ahead: background_ahead)
            cache[key] = raw.convert()
        if key not in cache:
            path = self.map_backgrounds().get(key)
            try:
                cache[key] = pygame.image.load(path).convert() if path else None
            except pygame.error:
                cache[key] = None
        return cache[key]

    def _region_bg_map(self):
        """Every background in a region folder (backgrounds/hoenn, backgrounds/sinnoh, ...)."""
        if getattr(self, "_region_bgs", None) is None:
            self._region_bgs = {}
            if self.backgrounds_dir and os.path.isdir(self.backgrounds_dir):
                for entry in sorted(os.listdir(self.backgrounds_dir)):
                    folder = os.path.join(self.backgrounds_dir, entry)
                    if entry.lower() in ("battle", "kanto", "johto", "generic") or not os.path.isdir(folder):
                        continue
                    for root, dirs, files in os.walk(folder):
                        if root == folder:  # its rendered maps are looked up by get_journeys_background
                            dirs[:] = [d for d in dirs if d.lower() not in self.MAP_KINDS]
                        for f in files:
                            if f.lower().endswith(".png"):
                                rel = os.path.relpath(os.path.join(root, f), self.backgrounds_dir)
                                self._region_bgs.setdefault(f.lower(), rel)
        return self._region_bgs

    def get_background(self, name, from_overworld=False):
        if not name:
            return None
            
        # ARCHITECT: Support lists of backgrounds (e.g. Ilex Forest or League backgrounds)
        if isinstance(name, list):
            if not name:
                return None
            name = random.choice(name)
            
        name_lower = name.lower()

        search_configs = [
            (self.johto_backgrounds_dir, self.johto_bg_map),
            (self.kanto_backgrounds_dir, self.kanto_bg_map),
            (self.backgrounds_dir, self._region_bg_map()),
            (self.battle_backgrounds_dir, self.battle_bg_map),
            (self.backgrounds_dir, Utils.index_files(
                self.backgrounds_dir) if self.backgrounds_dir else {}),
            (self.overworld_dir, Utils.index_files(
                self.overworld_dir) if self.overworld_dir else {})
        ]

        if from_overworld:
            search_configs.insert(0, search_configs.pop())

        for bg_dir, bg_map in search_configs:
            if bg_dir and bg_map and name_lower in bg_map:
                path = os.path.join(bg_dir, bg_map[name_lower])
                return pygame.image.load(path).convert()

        # Not found: try the other names art may have been saved under
        # (cinnabar_city.png for cinnabar_island.png, rock_city for rock_tunnel_city, ...).
        for alt in self._background_aliases(name_lower):
            for bg_dir, bg_map in search_configs:
                if bg_dir and bg_map and alt in bg_map:
                    return pygame.image.load(os.path.join(bg_dir, bg_map[alt])).convert()
        return None

    BG_SUFFIXES = ("_center", "_mart", "_gym", "_lab", "_mom", "")

    def _background_aliases(self, name):
        """Other file names the same background might use, most likely first."""
        import difflib
        base = name[:-4] if name.endswith(".png") else name
        suffix = next(sfx for sfx in self.BG_SUFFIXES if not sfx or base.endswith(sfx))
        place = base[:len(base) - len(suffix)] if suffix else base
        words = place.split("_")
        places, stems = [], []
        for kind in ("_island", "_town", "_village", "_city"):
            if place.endswith(kind):
                stem = place[:-len(kind)]
                places += [stem + k for k in ("_city", "_town", "_island", "_village") if k != kind]
                stems.append(stem)
        if len(words) > 2 and len(words[0]) > 2:
            places.append(f"{words[0]}_{words[-1]}")      # rock_tunnel_city -> rock_city
            places.append(f"{words[0]}_city")
        places.append(place.replace("_", ""))              # ever_grande -> evergrande
        if len(words) >= 2:
            places.append("".join(words[:-1]) + "_" + words[-1])  # ever_grande_city -> evergrande_city
        places += stems                                    # the bare name last (it may be a dungeon)
        out = [f"{p}{suffix}.png" for p in dict.fromkeys(places) if p and p != place]
        # Close spelling (fallabor_town_center.png for fallarbor_town_center.png): same start only.
        known = set(self.kanto_bg_map) | set(self.johto_bg_map) | set(self._region_bg_map())
        same_kind = [k for k in known if (k[:-4].endswith(suffix) if suffix else
                                          not any(k[:-4].endswith(x) for x in self.BG_SUFFIXES if x))]
        for cand in [f"{p}{suffix}.png" for p in [place] + places]:
            out += [m for m in difflib.get_close_matches(cand, same_kind, n=3, cutoff=0.9) if m[:4] == cand[:4]]
        return list(dict.fromkeys(out))

    def _load_balls(self):
        imgs = []
        for fname_lower, fname_actual in self.item_map.items():
            if fname_lower.endswith("-ball.png"):
                try:
                    path = os.path.join(self.items_sprites_dir, fname_actual)
                    img = pygame.image.load(path).convert_alpha()
                    imgs.append(pygame.transform.scale(img, (85, 85)))
                except Exception as e:
                    print(f"Failed to load ball image {fname_actual}: {e}")

        if not imgs:
            fallback = pygame.Surface((85, 85), pygame.SRCALPHA)
            pygame.draw.circle(fallback, RED, (42, 42), 35)
            imgs = [fallback]
        return imgs

    def _load_go_img(self):
        img_path = os.path.join(self.base_dir, "1.png")
        if os.path.exists(img_path):
            try:
                raw_img = pygame.image.load(img_path).convert()
                scale_h = int(self.height * 0.4)
                scale_w = int(
                    raw_img.get_width() * (scale_h / raw_img.get_height()))
                return pygame.transform.scale(raw_img, (scale_w, scale_h))
            except Exception:
                pass
        return None

    def _load_sound(self, name):
        if name not in self.sound_map:  # same sound saved as another format (Shiny.mp3)
            stem = os.path.splitext(name)[0].lower()
            name = next((k for k in self.sound_map
                         if os.path.splitext(k)[0] == stem), name)
        if name in self.sound_map:
            try:
                s = pygame.mixer.Sound(
                    os.path.join(self.sounds_dir, self.sound_map[name])
                )
                s.set_volume(sfx_volume())
                return s
            except Exception:
                pass
        return None

    def _load_music(self):
        files = [
            self.sound_map[f]
            for f in self.sound_map
            if f.startswith("kanto_") and f.endswith(".ogg")
        ]
        paths = [os.path.join(self.sounds_dir, f) for f in files]
        random.shuffle(paths)
        return paths

    def _load_pokemon_data(self):
        names = {}
        names_path = Utils.find_json_file(
            os.path.join(self.assets_dir, "data"), "pokemon_names.json")
        if names_path:
            try:
                with open(names_path, "r", encoding="utf-8-sig") as f:
                    names = json.load(f)
            except Exception:
                pass

        path = Utils.find_json_file(os.path.join(self.assets_dir, "data"), "pokemon_movesets.json")
        if path and os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.movesets = data
                    if not names:
                        names = {k: v["name"] for k, v in data.items()}
            except Exception:
                pass

        return names


