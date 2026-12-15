"""Your Rotom Phone's camera and League Card (Paldea gap G11, 12-15). The phone is a Key Item from your first day at the
Academy (story.sync_badges, with the Flying Taxi). Used from the Bag in Paldea:

    Camera       a photo of you and a Pokemon over the map where you stand (the live 3D view behind you): pick the
                 Pokemon and a pose; it's shown, then saved in the photos folder (src/states/photo_club.py's compose).
                 Scarlet's free camera, stickers and filters are ours to keep simple (final-pass list).
    League Card  Scarlet's card: pick its background colour, frame, title and photo (your last one, or your trainer's
                 picture). The save screen's Trainer Card wears it in Paldea (src/ui/trainer_card.py: facts "league").
                 Titles: the ones you've earned in the story (ours - Scarlet's come from Title Power meals, which we
                 don't have; final-pass list).

story_flags: "pd_league_card" {"bg", "frame", "title", "photo"}, "pd_last_photo" (a path), "pd_photos" (how many)."""
import os

CARD = "pd_league_card"
BACKGROUNDS = [("Naranja Orange", (214, 110, 40)), ("Uva Violet", (124, 66, 160)), ("Sky Blue", (60, 140, 210)),
               ("Grass Green", (64, 150, 80)), ("Sunset Red", (196, 58, 62)), ("Night Black", (40, 40, 52)),
               ("Terarium Teal", (36, 150, 150)), ("Sand Gold", (196, 160, 60))]
FRAMES = [("Plain", None), ("Gold", (230, 190, 70)), ("Silver", (210, 214, 224)), ("Crystal", (170, 230, 255))]
# (title, flag it's earned by; None: always)
TITLES = [("Trainer", None), ("Academy Student", "pd_homeroom"), ("Champion", "beat_paldea_champion"),
          ("Titan Hunter", "path_of_legends_complete"), ("Team Star Buster", "starfall_street_complete"), ("Area Zero Explorer", "pd_zero_lock4"),
          ("Kitakami Hero", "pd_kt_festival"), ("BB League Champion", "bb_league_champion"),
          ("Terapagos Tamer", "pd_ud_done"), ("Paldea Pokedex Complete", "pd_dex_400")]


def card(story):
    c = story.story_flags.get(CARD)
    return dict(c) if isinstance(c, dict) else {"bg": BACKGROUNDS[0][0], "frame": "Plain", "title": "Trainer", "photo": ""}


def titles(story):
    return [t for t, f in TITLES if f is None or story.story_flags.get(f)]


def facts(story):
    """The Trainer Card's "league" facts: its colours, title and photo."""
    c = card(story)
    bg = dict(BACKGROUNDS).get(c.get("bg"), BACKGROUNDS[0][1])
    frame = dict(FRAMES).get(c.get("frame"))
    photo = c.get("photo") or ""
    return {"bg": bg, "frame": frame, "title": c.get("title") or "Trainer",
            "photo": photo if photo and os.path.exists(photo) else ""}


def use(bag):
    """The Bag's Use: Camera or League Card."""
    from src.states.systems.pick_list import PickListState
    game = bag.game
    story = game.story_manager
    if str(story.get_current_region()).upper() != "PALDEA":
        return bag._back_to_bag(["(No signal out here. The Rotom Phone's camera and League Card are for Paldea.)"])

    def chose(v):
        if v == "camera":
            return camera(bag)
        if v == "card":
            return edit_card(bag)
        bag._back_to_bag([])
    game.change_state(PickListState(game, bag, "ROTOM PHONE", [("Camera", "camera"), ("League Card", "card")], chose))


def camera(bag):
    import pygame
    from src.states import photo_club
    from src.states.systems.pick_list import PickListState
    game = bag.game
    story = game.story_manager
    behind = getattr(bag, "previous_state", None)
    view = pygame.Surface(game.screen.get_size())
    try:
        behind.draw(view)   # (the map where you stand)
    except Exception:
        view = None
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    if not team:
        return bag._back_to_bag(["(There's no Pokemon to take a photo with.)"])

    def pose(i):
        if i is None:
            return bag._back_to_bag([])
        p = team[i]
        game.change_state(PickListState(game, bag, "POSE", [(n, k) for k, n in photo_club.POSES], lambda ps: snap(p, ps)))

    def snap(p, ps):
        if ps is None:
            return bag._back_to_bag([])
        pic = photo_club.compose(game, p, view if view is not None else "kusa1", ps, club="Paldea")
        path = photo_club.save(game, pic, prefix="paldea")
        story.story_flags["pd_photos"] = int(story.story_flags.get("pd_photos", 0) or 0) + 1
        if path:
            story.story_flags["pd_last_photo"] = path
        said = ["(Click! A photo with %s.)" % p.display_name] + (["(Saved: %s)" % path] if path else [])
        game.change_state(photo_club.PhotoState(game, bag, pic, lambda: bag._back_to_bag(said)))
    game.change_state(PickListState(game, bag, "WHO'S IN THE PHOTO?", [(f"{p.display_name} Lv {p.level}", i) for i, p in enumerate(team)], pose))


def edit_card(bag):
    from src.states.systems.pick_list import PickListState
    game = bag.game
    story = game.story_manager
    c = card(story)

    def step(head, rows, key, then):
        def picked(v):
            if v is None:
                return bag._back_to_bag(["(Your League Card is as it was.)"])
            c[key] = v
            then()
        game.change_state(PickListState(game, bag, head, rows, picked))

    def done():
        story.story_flags[CARD] = c
        show_card(bag)
    photos = [("Your trainer's picture", "")] + ([("Your last photo", story.story_flags["pd_last_photo"])]
                                                  if story.story_flags.get("pd_last_photo") else [])
    step("CARD BACKGROUND", [(n, n) for n, _c in BACKGROUNDS], "bg",
         lambda: step("CARD FRAME", [(n, n) for n, _c in FRAMES], "frame",
                      lambda: step("CARD TITLE", [(t, t) for t in titles(story)], "title",
                                   lambda: step("CARD PHOTO", photos, "photo", done))))


def show_card(bag):
    import pygame
    from src.states import photo_club
    from src.ui.trainer_card import TrainerCard, facts_live
    game = bag.game
    pic = pygame.Surface((764, 448), pygame.SRCALPHA)
    TrainerCard(game, facts_live(game)).draw(pic, pygame.Rect(0, 0, 764, 448))
    game.change_state(photo_club.PhotoState(game, bag, pic, lambda: bag._back_to_bag(["(Your League Card is saved.)"])))
