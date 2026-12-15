"""Hyper Training, every region (12-14, Jordan via the hub): Bottle Caps work only by trading them to a Hyper Training
master, never from the Bag. A Bottle Cap takes one stat of a high-level Pokemon to the top (its IV to 31), a Gold Bottle
Cap every stat.

A map person reaches it through the region hook: {"world": "hyper_training", "region": "KANTO"} (the region's rule below:
who trains, their words, the level needed - Lv. 100 in Sun / Moon to Brilliant Diamond, Lv. 50 in Scarlet / Violet).
Alola's Mr. Hyper (src/world/alola_gaps.py "hyper") runs through it too.

Where they stand (Bulbapedia, "Hyper Training"): Mr. Hyper - Let's Go's Route 5 Day Care (Kanto), Hau'oli's mall (Alola);
a Veteran at Brilliant Diamond's Battle Park (Sinnoh); the Battle Tower desk in Wyndon (Galar); Montenevera (Paldea); the
Justice Dojo (Legends: Z-A). The regions whose games had none (Johto, Unova, the Orange Islands, Orre) have one in their
post-game battle lobby, as do Kanto's (Sevii's Trainer Tower) and Sinnoh's (the Battle Frontier): dev/builders/place_hyper_trainers.py.
"""
STATS = (("HP", "HP"), ("ATTACK", "Attack"), ("DEFENSE", "Defense"), ("SPATK", "Sp. Atk"), ("SPDEF", "Sp. Def"),
         ("SPEED", "Speed"))
CAPS = ("BOTTLE_CAP", "GOLD_BOTTLE_CAP")

_MR_HYPER = {"who": "Mr. Hyper", "level": 100,
             "hello": "{who}: I am Mr. Hyper! Give me a Bottle Cap and I'll HYPER train a Lv. {level} Pokemon!",
             "cheer": "{who}: HYPER TRAINING! Hup! Hup! HUUUP!", "done": "{who}: Hyper Training complete!"}
_PLAIN = {"who": "Hyper Trainer", "level": 100,
          "hello": "{who}: Bring me a Bottle Cap and a Lv. {level} Pokemon, and I'll train one of its stats to the very top!",
          "cheer": "{who}: All right! Let's push it as far as it'll go!", "done": "{who}: There! Training complete!"}
RULES = {
    "KANTO": dict(_MR_HYPER),
    "ALOLA": dict(_MR_HYPER),
    "SINNOH": dict(_PLAIN, who="Veteran"),
    "JOHTO": dict(_PLAIN),
    "UNOVA": dict(_PLAIN),
    "ORANGE": dict(_PLAIN),
    "ORRE": dict(_PLAIN),
    "GALAR": dict(_PLAIN, who="League Staff"),
    "KALOS": dict(_PLAIN, who="Dojo Attendee"),
    "PALDEA": dict(_PLAIN, level=50),
}


def rule(region):
    return dict(RULES.get(str(region or "").upper()) or _PLAIN)


def ivs(p):
    return p.__dict__.get("ivs") or {k: 15 for k, _l in STATS}


def can_train(p, level):
    return int(getattr(p, "level", 0) or 0) >= int(level) and not all(v >= 31 for v in ivs(p).values())


def train(story, p, stat):
    """Use a cap on p: one stat (a Bottle Cap) or "ALL" (a Gold Bottle Cap). The line said."""
    inv = story.inventory
    iv = dict(ivs(p))
    before = p.get_max_hp()
    if stat == "ALL":
        inv["GOLD_BOTTLE_CAP"] = inv.get("GOLD_BOTTLE_CAP", 0) - 1
        iv = {k: 31 for k in iv}
        said = f"{p.display_name}'s every stat is as strong as it can be!"
    else:
        inv["BOTTLE_CAP"] = inv.get("BOTTLE_CAP", 0) - 1
        iv[stat] = 31
        said = f"{p.display_name}'s {dict(STATS)[stat]} is as strong as it can be!"
    for k in CAPS:
        if inv.get(k, 0) <= 0:
            inv.pop(k, None)
    p.ivs = iv
    p.current_hp = min(p.get_max_hp(), p.current_hp + max(0, p.get_max_hp() - before))
    return said


def _pick(state, title, rows, chose, lines):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, list(lines), lambda: game.change_state(PickListState(game, state, title, rows, chose)))


def run(state, region, lines, show, who=None):
    """The trainer's whole talk: which Pokemon, which stat, the cap traded. who: this one's own name, where a region has two
    (Kalos: the Justice Dojo's attendee in Z-A, a Hyper Trainer in X's Battle Maison lobby)."""
    story = state.game.story_manager
    r = rule(region)
    if who:
        r["who"] = who
    who, level = r["who"], int(r["level"])
    fmt = lambda s: s.format(who=who, level=level)
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    rows = [(f"{p.display_name} Lv {p.level}", i) for i, p in enumerate(team)]

    def chose(i):
        if i is None:
            return show([f"{who}: Come back when you're ready for some training!" if who != "Mr. Hyper"
                         else f"{who}: Come back when you're ready for some HYPER training!"])
        p = team[i]
        if int(p.level) < level:
            return show([f"{who}: {p.display_name} isn't Lv. {level} yet! Hyper Training is only for Pokemon at the top!"])
        iv = ivs(p)
        if all(v >= 31 for v in iv.values()):
            return show([f"{who}: {p.display_name} is already as strong as it can be! Nothing left to train!"])
        bc, gc = story.inventory.get("BOTTLE_CAP", 0), story.inventory.get("GOLD_BOTTLE_CAP", 0)
        if bc <= 0 and gc <= 0:
            return show([f"{who}: No Bottle Caps? No HYPER training! Bring me a Bottle Cap!" if who == "Mr. Hyper"
                         else f"{who}: No Bottle Cap? I can't train without one. Bring me a Bottle Cap!"])
        opts = [(f"{label} - Bottle Cap", k) for k, label in STATS if iv.get(k, 0) < 31] if bc > 0 else []
        if gc > 0:
            opts.append(("Every stat - Gold Bottle Cap", "ALL"))
        _pick(state, "WHICH STAT?", opts,
              lambda s: show([f"{who}: Changed your mind?"]) if s is None else show([fmt(r["cheer"]), train(story, p, s), fmt(r["done"])]),
              [f"{who}: Which stat shall we take to the top?"])

    _pick(state, "WHICH POKEMON?", rows, chose, list(lines or [fmt(r["hello"])]))


def event(state, ev, lines, show):
    """The region hook: {"world": "hyper_training", "region": ...} (the story's region if none)."""
    region = ev.get("region") or getattr(state.game.story_manager, "current_region", None) \
        or getattr(state.game.story_manager, "starting_region", None)
    return run(state, region, lines, show, who=ev.get("who"))


def condition(story, arg):
    return False
