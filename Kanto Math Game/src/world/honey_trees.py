"""Sinnoh's Honey Trees (Pokemon Platinum; 12-13, Jordan's quick version): slather Honey on one of the 21 trees and a
Pokemon comes for it at once (Platinum makes you wait 6 hours). Maps list them: "honey_trees": [[x, y, index], ...], the
tree's top-left tile of its 2 x 2 (Platinum's own "treeeff" model 26) and its index in Platinum's list (0 Route 205 south
.. 20 Floaroma Meadow), placed by kanto_handoff/sinnoh_map_tools/s_g1_honey.py.
Platinum's rules (Bulbapedia's Honey Tree page): four of the trees can bring Munchlax, picked from the Trainer ID; a normal
tree draws group A 70%, B 20%, nothing 10%; a Munchlax tree A 20%, B 70%, C (Munchlax) 1%, nothing 9%. Levels 5-15."""
import random

GROUP_A = {"415": 40, "265": 20, "412": 20, "420": 10, "190": 10}          # Combee, Wurmple, Burmy, Cherubi, Aipom (5 + 5)
GROUP_B = {"412": 40, "420": 20, "415": 20, "190": 15, "214": 5}          # Burmy, Cherubi, Combee, Aipom (10 + 5), Heracross
GROUP_C = {"446": 100}                                                    # Munchlax
LEVELS = (5, 15)
TREES = 21


def munchlax_trees(trainer_id):
    """The four trees (indices) that can bring Munchlax: Platinum's rule from the Trainer ID and Secret ID's bytes (ours has
    one five-digit ID: its low half stands in for the Secret ID)."""
    tid, sid = int(trainer_id) % 65536, (int(trainer_id) // 65536 + int(trainer_id) * 7) % 65536
    a, b, c, d = sid % 256 % TREES, sid // 256 % TREES, tid % 256 % TREES, tid // 256 % TREES
    bump = lambda v: (v + 1) % TREES
    if a == b:
        b = bump(b)
    if c in (a, b):
        c = bump(c)
        if c in (a, b):
            c = bump(c)
    for _ in range(3):
        if d in (a, b, c):
            d = bump(d)
    return [a, b, c, d]


def pick(trainer_id, index, rng=random):
    """The pool a slathered tree draws from (a {species: weight} table), or None: nothing came."""
    munch = int(index) in munchlax_trees(trainer_id)
    r = rng.random() * 100
    if munch:
        return GROUP_A if r < 20 else GROUP_B if r < 90 else GROUP_C if r < 91 else None
    return GROUP_A if r < 70 else GROUP_B if r < 90 else None


def ahead(state):
    """The honey tree you're facing (or beside): [x, y, index], else None."""
    if hasattr(state, "_here_art"):   # (a route or cave walk)
        trees, (px, py) = (state._here_art() or {}).get("honey_trees"), state.run.player
    else:   # (a town: Route 205's north tree stands on Eterna's map)
        tm = getattr(state, "town_map", None) if not getattr(state, "room", None) else None
        trees, (px, py) = (tm or {}).get("honey_trees"), state.player
    if not trees:
        return None
    order = [tuple(state.facing)] + [d for d in ((0, -1), (0, 1), (-1, 0), (1, 0)) if d != tuple(state.facing)]
    for dx, dy in order:
        x, y = px + dx, py + dy
        for t in trees:
            if t[0] <= x <= t[0] + 1 and t[1] <= y <= t[1] + 1:
                return t
    return None


def _say(state, lines):
    (state.say if hasattr(state, "say") else state.show_message)(lines)


def slather(state, tree):
    """Pressed A at a honey tree: Honey on it brings a Pokemon at once (or nothing, a tenth of the time)."""
    story = state.game.story_manager
    if not story.inventory.get("HONEY"):
        _say(state, ["It's a sweet-smelling tree.", "Pokemon might come if you slathered some Honey on it."])
        return
    story.story_flags["honey_tree_used"] = True   # (the Journal's page: J14 12-15)
    story.inventory["HONEY"] -= 1
    if story.inventory["HONEY"] <= 0:
        story.inventory.pop("HONEY", None)
    pool = pick(story.trainer_id, tree[2])
    if pool is None:
        _say(state, ["You slathered Honey on the tree...", "...but nothing came. The Honey dripped away."])
        return
    if hasattr(state, "_here_art"):   # (a route walk: its own tree battle, on the map if that style is on)
        state.action_headbutt(pool=pool, levels=LEVELS, line=["You slathered Honey on the tree..."])
        return
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.utils import Utils
    raw = state.game.loader.fetch_specific(int(Utils.weighted_random_choice(pool)))
    mon = Pokemon(raw, state.game.assets, size_mult=3.125)
    mon.level = random.randint(*LEVELS)
    mon.current_hp = mon.get_max_hp()
    state._remember()

    def go():
        battle = WildBattleState(state.game, mon, state.area_key)
        battle.back_to_town = True
        state.game.change_state(battle)
    state.show_message(["You slathered Honey on the tree...", f"A wild {mon.display_name.upper()} came for the Honey!"], callback=go)
