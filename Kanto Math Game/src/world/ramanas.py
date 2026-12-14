"""Ramanas Park (Brilliant Diamond / Shining Pearl, in place of Pal Park beside Route 221; Sinnoh G11, 12-14).
Sources: Bulbapedia's Ramanas Park and slate pages (rooms, slates, prices, which slates are listed when, Lv 70 legends,
room rewards).

- Open once you have the National Pokedex and have entered Sinnoh's Hall of Fame. The park is Platinum's own Pal Park
  map (BDSP's has the same shape), through the Pal Park gate on Route 221; its eleven rooms are reached from the park.
- The gate's slate clerk trades each slate for 3 Mysterious Shards S or 1 Mysterious Shard L, as in BDSP, once that
  slate is listed. Both versions' rooms are here (Kanto and Johto; Rainbow and Squall).
- Setting a slate on its room's pedestal calls one of that room's legends you haven't caught (Lv 70). Giratina comes in
  its Origin Forme at Lv 100 and can't be caught: beating it is enough. The slate is used up either way, so lose or run
  and you need another. A caught legend stands in its room as a statue. Once all of a room's legends are caught, the
  slate stays stuck in the pedestal and the room's BDSP rewards are yours.
- Not BDSP's: each legend has its usual moves for its level (BDSP gives them special sets), and the room itself stands in
  for BDSP's special space. Shards come from Sinnoh's caves until the Underground exists (src/world/shard_finds.py; the
  hub's call 12-14, for Jordan to confirm).
Events {"world": "ramanas", ...}: "clerk", "pedestal": room. Conditions "world:ramanas:<arg>": "open", "closed",
"statue:<species>". State: story_flags "ramanas_rewards" (rooms whose rewards were given), "ramanas_giratina_beaten"."""

LEVEL = 70
GIANTS, BEASTS, BIRDS = (377, 378, 379), (243, 244, 245), (144, 145, 146)
# room: (title, slate, legends, when it's listed, rewards)
ROOMS = {
    "DISCOVERY": ("Discovery Room", "DISCOVERY_SLATE", [377, 378, 379], None, []),
    "KANTO": ("Kanto Room", "KANTO_SLATE", [144, 145, 146], "giants", []),
    "JOHTO": ("Johto Room", "JOHTO_SLATE", [243, 244, 245], "giants", []),
    "SOUL": ("Soul Room", "SOUL_SLATE", [380, 381], "giants", ["SOUL_DEW", "PETAYA_BERRY", "APICOT_BERRY"]),
    "RAINBOW": ("Rainbow Room", "RAINBOW_SLATE", [250], "beasts", []),
    "SQUALL": ("Squall Room", "SQUALL_SLATE", [249], "birds", []),
    "OCEANIC": ("Oceanic Room", "OCEANIC_SLATE", [382], "beasts_or_birds", ["CUSTAP_BERRY", "ENIGMA_BERRY", "MICLE_BERRY"]),
    "TECTONIC": ("Tectonic Room", "TECTONIC_SLATE", [383], "beasts_or_birds", ["GANLON_BERRY", "LIECHI_BERRY", "SALAC_BERRY"]),
    "STRATOSPHERIC": ("Stratospheric Room", "STRATOSPHERIC_SLATE", [384], "beasts_or_birds", ["JABOCA_BERRY", "ROWAP_BERRY", "ROSELI_BERRY"]),
    "GENOME": ("Genome Room", "GENOME_SLATE", [150], "beasts_or_birds", []),
    "DISTORTION": ("Distortion Room", "DISTORTION_SLATE", [487], "giants_giratina", ["GRISEOUS_ORB"]),
}
SHARD_S, SHARD_L = "MYSTERIOUS_SHARD_S", "MYSTERIOUS_SHARD_L"
NAMES = {144: "Articuno", 145: "Zapdos", 146: "Moltres", 150: "Mewtwo", 243: "Raikou", 244: "Entei", 245: "Suicune",
         249: "Lugia", 250: "Ho-Oh", 377: "Regirock", 378: "Regice", 379: "Registeel", 380: "Latias", 381: "Latios",
         382: "Kyogre", 383: "Groudon", 384: "Rayquaza", 487: "Giratina"}
_GAME = {}


def caught(game):
    from src.world.regional_forms import caught_ids
    try:
        return caught_ids(game)
    except Exception:
        return set()


def is_open(game):
    from src.world import battleground
    story = game.story_manager
    return bool(story.story_flags.get("unlocked_national_dex")) and battleground.hof_entries(story) >= 1


def done(game, pid):
    """Caught (Giratina: beaten here - catching it elsewhere is what lists its slate)."""
    if pid == 487:
        return bool(game.story_manager.story_flags.get("ramanas_giratina_beaten"))
    return pid in caught(game)


def listed(game, room):
    rule = ROOMS[room][3]
    have = caught(game)
    if rule is None:
        return True
    return {"giants": set(GIANTS) <= have, "beasts": set(BEASTS) <= have, "birds": set(BIRDS) <= have,
            "beasts_or_birds": set(BEASTS) <= have or set(BIRDS) <= have,
            "giants_giratina": set(GIANTS) <= have and 487 in have}.get(rule, False)


def complete(game, room):
    return all(done(game, p) for p in ROOMS[room][2])


def condition(story, arg):
    game = getattr(story, "game", None) or _GAME.get("g")
    if game is None:
        return False
    if arg == "open":
        return is_open(game)
    if arg == "closed":
        return not is_open(game)
    if arg.startswith("statue:"):
        return done(game, int(arg[7:]))
    return False


def label(k):
    return k.replace("_", " ").title()


def slate_rows(game):
    return [(label(v[1]).upper(), k) for k, v in ROOMS.items() if listed(game, k) and not complete(game, k)]


def buy(story, room, pay):
    """Lines; the room's slate is yours if you can pay ("S": 3 small shards, "L": 1 large)."""
    slate = ROOMS[room][1]
    need, item = (3, SHARD_S) if pay == "S" else (1, SHARD_L)
    if story.inventory.get(item, 0) < need:
        return [f"Clerk: You'll need {need} of the {label(item)}{'s' if need > 1 else ''} for that one."]
    story.inventory[item] -= need
    if story.inventory[item] <= 0:
        del story.inventory[item]
    story.inventory[slate] = story.inventory.get(slate, 0) + 1
    return [f"You handed over the shard{'s' if need > 1 else ''} and got a {label(slate).upper()}!",
            "Clerk: Set it on the pedestal in its room. Good luck!"]


def event(state_, ev, lines, show):
    game = state_.game
    _GAME["g"] = game
    story = game.story_manager
    if ev.get("clerk"):
        _clerk(state_, game, story, show)
        return
    room = ev.get("pedestal")
    if room not in ROOMS:
        return
    _title, slate, legends, _rule, rewards = ROOMS[room]
    if complete(game, room):
        paid = set(story.story_flags.get("ramanas_rewards") or [])
        out = ["A slate is set fast in the pedestal. It won't come out."]
        if rewards and room not in paid:
            for it in rewards:
                story.inventory[it] = story.inventory.get(it, 0) + 1
                out.append(f"Something lay at the foot of the pedestal... You found a {label(it).upper()}!")
            story.story_flags["ramanas_rewards"] = sorted(paid | {room})
        show(out)
        return
    if story.inventory.get(slate, 0) <= 0:
        show(["A stone pedestal, with a hollow in the top the shape of a slate.",
              f"(A {label(slate)} would fit. The clerk at the park gate trades them for Mysterious Shards.)"])
        return
    import random
    pid = random.choice([p for p in legends if not done(game, p)])
    story.inventory[slate] -= 1
    if story.inventory[slate] <= 0:
        del story.inventory[slate]
    boss = {"id": pid, "level": 100 if pid == 487 else LEVEL, "name": NAMES[pid],
            "lines": [f"You set the {label(slate)} on the pedestal...", "A strange light fills the room!", f"{NAMES[pid]} appeared!"]}
    if pid == 487:
        boss.update(form="origin", no_catch=True, victory_flag="ramanas_giratina_beaten")
    state_._get_route_callback({"text": NAMES[pid], "action": "BOSS", "boss": boss})()


def _clerk(state_, game, story, show):
    if not is_open(game):
        show(["Clerk: This is the way to Ramanas Park. It's only open to Champions with a National Pokedex, sorry!"])
        return
    s, l = story.inventory.get(SHARD_S, 0), story.inventory.get(SHARD_L, 0)
    head = ["Clerk: Welcome! I trade slates for Mysterious Shards: 3 small ones, or 1 large one, for each.",
            f"(You have {s} small and {l} large.)"]
    rows = slate_rows(game)
    if not rows:
        show(head + ["Clerk: I've no slates for you right now. Catch more legends, and I'll have more!"])
        return
    if s < 3 and l < 1:
        show(head + ["Clerk: Shards turn up in Sinnoh's caves, where things were hidden before. Watch for a glint!"])
        return
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState

    def picked(room):
        if not room:
            return
        pays = ([(f"3 SMALL ({s})", "S")] if s >= 3 else []) + ([(f"1 LARGE ({l})", "L")] if l >= 1 else [])
        if len(pays) == 1:
            show(buy(story, room, pays[0][1]))
            return
        game.change_state(PickListState(game, state_, "PAY WITH?", pays, lambda p: p and show(buy(story, room, p))))

    _say_then(state_, head, lambda: game.change_state(PickListState(game, state_, "WHICH SLATE?", rows, picked)))
