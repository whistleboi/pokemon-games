"""Kalos's boutiques and Coiffure Clips (12-15 canon gap G8, ROADMAP_KALOS: "4-6 whole-outfit recolours of the hero
sheets sold in the boutiques (stock by town), hair colours at Coiffure Clips; Z-A's Team MZ outfit rides on them. No
layered wardrobe."; Z-A has no Team MZ outfit - the heroes wear their own clothes, the Sprites lane found). X's own sheets are the Sprites lane's recolours of the heroes (characters/kalos/<hero>_o<n>.png, a hair
colour <hero>_h<n>.png, both <hero>_o<n>_h<m>.png); whatever isn't there isn't stocked, so the shops fill as the sheets come.

- What you wear: story flag "player_look" {character: sheet} (dungeon.player_sheet: the walking sheet everywhere, the
  co-op view too). Owned outfits: OWNED; worn: WORN {character: [outfit, hair]}.
- A boutique's clerk: {"world": "kalos_outfits", "boutique": "<town key>"} - buy what this town stocks (X's boutiques
  stock by town; Lumiose's Boutique Couture is the dear one, behind its doorman's style test), change into anything
  you own, or back into your own clothes. Each purchase is style (kalos_story.add_style), as X's shopping.
- The salon: {"world": "kalos_outfits", "salon": true} - a hair colour for a fee, or your own back."""
import os

OWNED = "xy_outfits"
WORN = "xy_worn"
HEROES = ("calem", "serena")
BASE = {"calem": "kx_calem", "serena": "kx_serena"}

OUTFITS = {   # key: (name, price, the sheet suffix) - the Sprites lane's colours, ddc8ca6ad
    "o1": ("Midnight Black", 48000, "o1"),
    "o2": ("Snow White", 18000, "o2"),
    "o3": ("Navy Blazer", 15000, "o3"),
    "o4": ("Classic Red", 12000, "o4"),
    "o5": ("Forest Green", 15000, "o5"),
}
HAIR_NAMES = {"calem": {"h1": "Blonde", "h2": "Dark Brown", "h3": "Auburn", "h4": "Ash"},
              "serena": {"h1": "Dark Brown", "h2": "Black", "h3": "Ash", "h4": "Auburn"}}
HAIR_PRICE = 3000
STOCK = {   # (X's boutiques by town: the fancier ones further along; Couture's doorman lets in only the stylish)
    "SANTALUNE_CITY": ["o4"], "CYLLAGE_CITY": ["o4", "o3"], "LAVERRE_CITY": ["o3", "o5"], "ANISTAR_CITY": ["o5", "o2"],
    "SNOWBELLE_CITY": ["o2"], "COUTURE": ["o1", "o2", "o3", "o4", "o5"],
}


def _flags(story):
    return story.story_flags


def _exists(game, name):
    from src.core.sprite_paths import char_sheet
    return os.path.exists(char_sheet(game, name))


def hero(game):
    c = str(getattr(game, "player_character", "") or "").lower()
    return c if c in HEROES else None


def sheet_name(char, outfit=None, hair=None):
    parts = [BASE[char]] + ([OUTFITS[outfit][2]] if outfit else []) + ([hair] if hair else [])
    return "_".join(parts) + ".png"


def has_sheet(game, char, outfit=None, hair=None):
    return _exists(game, sheet_name(char, outfit, hair))


def worn(story, char):
    w = ((_flags(story).get(WORN) or {}).get(char) or [None, None])
    return w[0], w[1]


def owned(story):
    return list(_flags(story).get(OWNED) or [])


def wear(game, outfit, hair):
    """Put on an outfit and a hair colour (None: your own) - the sheet for both, else the nearest there is."""
    story = game.story_manager
    char = hero(game)
    if not char:
        return
    _flags(story).setdefault(WORN, {})[char] = [outfit, hair]
    for o, h in ((outfit, hair), (outfit, None), (None, hair)):
        if (o or h) and has_sheet(game, char, o, h):
            _flags(story).setdefault("player_look", {})[char] = sheet_name(char, o, h)
            return
    (_flags(story).get("player_look") or {}).pop(char, None)


def stocked(game, town):
    char = hero(game)
    return [k for k in STOCK.get(town, []) if char and has_sheet(game, char, k)]


def condition(story, arg):
    if arg.startswith("owns:"):
        return arg[5:] in owned(story)
    return False


def event(state, ev, lines, show):
    if ev.get("boutique"):
        return _boutique(state, ev["boutique"], list(lines or []), show)
    if ev.get("salon"):
        return _salon(state, list(lines or []), show)
    show(lines or ["..."])
    return True


def _pick(state, title, rows, done, lines):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, lines or ["..."], lambda: game.change_state(PickListState(game, state, title, rows, done)))


def _boutique(state, town, lines, show):
    game = state.game
    story = game.story_manager
    char = hero(game)
    if not char:
        show(lines + ["(Nothing here is cut for you, sadly.)"])
        return True
    mine = owned(story)
    on, hair = worn(story, char)
    rows = []
    for k in stocked(game, town):
        if k not in mine:
            rows.append(("BUY %s  $%s" % (OUTFITS[k][0].upper(), format(OUTFITS[k][1], ",")), ("buy", k)))
    for k in mine:
        if k != on and has_sheet(game, char, k):
            rows.append(("WEAR %s" % OUTFITS[k][0].upper(), ("wear", k)))
    if on:
        rows.append(("YOUR OWN CLOTHES", ("wear", None)))
    if not rows:
        show(lines + ["Clerk: Nothing new in your size today - do come back!"])
        return True

    def done(v):
        if not v:
            return
        what, k = v
        if what == "buy":
            price = OUTFITS[k][1]
            if getattr(story, "money", 0) < price:
                state.show_message(["Clerk: Oh dear - that's $%s, I'm afraid." % format(price, ",")])
                return
            story.money -= price
            _flags(story)[OWNED] = owned(story) + [k]
            from src.world import kalos_story
            kalos_story.add_style(story, max(1, price // 3000))
            wear(game, k, hair)
            state.show_message(["Clerk: The %s - it's so you! Wear it out?" % OUTFITS[k][0], "(You changed into it.)"])
        else:
            wear(game, k, hair)
            state.show_message(["(You changed into %s.)" % ("the " + OUTFITS[k][0] if k else "your own clothes")])
    _pick(state, "THE BOUTIQUE", rows, done, lines)
    return True


def _salon(state, lines, show):
    game = state.game
    story = game.story_manager
    char = hero(game)
    if not char:
        show(lines + ["Stylist: Hmm, your hair is perfect as it is!"])
        return True
    on, hair = worn(story, char)
    rows = [("%s  $%s" % (n.upper(), format(HAIR_PRICE, ",")), k) for k, n in (HAIR_NAMES.get(char) or {}).items()
            if k != hair and (has_sheet(game, char, None, k) or has_sheet(game, char, on, k))]
    if hair:
        rows.append(("YOUR OWN COLOUR  $1,000", "own"))
    if not rows:
        show(lines + ["Stylist: We're fully booked today, I'm afraid - do come back!"])
        return True

    def done(k):
        if not k:
            return
        price = 1000 if k == "own" else HAIR_PRICE
        if getattr(story, "money", 0) < price:
            state.show_message(["Stylist: That's $%s, I'm afraid." % format(price, ",")])
            return
        story.money -= price
        wear(game, on, None if k == "own" else k)
        from src.world import kalos_story
        kalos_story.add_style(story, 1)
        state.show_message(["Stylist: Voila! %s" % ("Back to your own colour - lovely." if k == "own" else
                                                    "%s suits you beautifully." % HAIR_NAMES[char][k])])
    _pick(state, "COIFFURE CLIPS", rows, done, lines)
    return True
