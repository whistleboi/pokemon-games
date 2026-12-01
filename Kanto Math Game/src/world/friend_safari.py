"""The Friend Safari (Kiloude City, after the League; Kalos Batch 15, Jordan 12-01: "A few zones a day"). In X each friend's
Safari is one type with three Pokemon - one from each of that type's three slots - all Lv. 30, with two perfect IVs and a
chance of the hidden ability. We have no online friends, so three friends' Safaris open each day by the real clock,
changing daily, as if three friends were online. Bulbapedia's Friend Safari page (12-01): each type's slots and rates.

    today(day=None)        -> [{"type", "label", "mons": [id, id, id]}, ...]   (three, the same all day)
    choose(game, i)        the receptionist's pick: today's Safari i is the one you walk into (story flag xy_safari)
    apply(game, area)      the field's wild table for the picked Safari (the area's "wild_tables")
    dress(p)               a Safari Pokemon's extras: two IVs at 31, now and then its hidden ability"""
import datetime
import random

FLAG = "xy_safari"
LEVEL = 30
PER_DAY = 3
HIDDEN_CHANCE = 0.25   # (X: "a chance" once a friend's third slot opens - not given; one in four here)

# type: [slot 1, slot 2, slot 3], each [(species, rate %)]
SAFARI = {
    "NORMAL": [[(216, 25), (190, 25), (206, 25), (506, 25)], [(294, 25), (352, 25), (531, 25), (572, 25)],
               [(113, 25), (132, 25), (133, 25), (235, 25)]],
    "FIRE": [[(58, 25), (77, 25), (126, 25), (513, 25)], [(5, 25), (218, 25), (636, 25), (668, 25)],
             [(38, 25), (654, 50), (662, 25)]],
    "FIGHTING": [[(56, 25), (67, 25), (307, 25), (619, 25)], [(538, 25), (539, 25), (674, 50)],
                 [(236, 25), (286, 25), (297, 25), (447, 25)]],
    "WATER": [[(98, 25), (224, 25), (400, 25), (515, 25)], [(8, 25), (130, 25), (195, 25), (419, 25)],
              [(61, 25), (184, 25), (657, 50)]],
    "FLYING": [[(16, 25), (21, 25), (83, 25), (84, 25)], [(163, 25), (520, 25), (527, 25), (581, 25)],
               [(357, 25), (627, 25), (662, 25), (701, 25)]],
    "GRASS": [[(43, 25), (114, 25), (191, 25), (511, 25)], [(2, 25), (541, 25), (548, 25), (586, 25)],
              [(556, 25), (651, 50), (673, 25)]],
    "POISON": [[(14, 25), (44, 25), (268, 25), (336, 25)], [(49, 25), (168, 25), (317, 25), (569, 25)],
               [(89, 25), (452, 25), (454, 25), (544, 25)]],
    "ELECTRIC": [[(101, 25), (417, 25), (587, 25), (702, 25)], [(25, 25), (125, 25), (618, 25), (694, 25)],
                 [(310, 25), (404, 25), (523, 25), (596, 25)]],
    "GROUND": [[(27, 25), (194, 25), (231, 25), (328, 25)], [(51, 25), (105, 25), (290, 25), (323, 25)],
               [(423, 25), (536, 25), (660, 50)]],
    "PSYCHIC": [[(63, 25), (96, 25), (326, 25), (517, 25)], [(202, 25), (561, 25), (677, 50)],
                [(178, 25), (203, 25), (575, 25), (578, 25)]],
    "ROCK": [[(299, 25), (525, 25), (557, 50)], [(95, 25), (219, 25), (222, 25), (247, 25)],
             [(112, 25), (213, 25), (689, 50)]],
    "ICE": [[(225, 25), (361, 25), (363, 25), (459, 25)], [(215, 25), (614, 25), (712, 50)],
            [(87, 25), (91, 25), (131, 25), (221, 25)]],
    "BUG": [[(12, 25), (46, 25), (165, 25), (415, 25)], [(267, 25), (284, 25), (313, 25), (314, 25)],
            [(49, 25), (127, 25), (214, 25), (666, 25)]],
    "DRAGON": [[(444, 50), (611, 50)], [(148, 25), (372, 25), (714, 50)], [(621, 50), (705, 50)]],
    "GHOST": [[(353, 50), (608, 50)], [(708, 50), (710, 50)], [(356, 25), (426, 25), (442, 25), (623, 25)]],
    "DARK": [[(262, 25), (274, 25), (624, 25), (629, 25)], [(215, 25), (332, 25), (342, 25), (551, 25)],
             [(302, 25), (359, 25), (510, 25), (686, 25)]],
    "STEEL": [[(82, 25), (303, 25), (597, 50)], [(205, 25), (227, 25), (375, 25), (600, 25)],
              [(437, 25), (530, 25), (707, 50)]],
    "FAIRY": [[(175, 25), (209, 25), (281, 25), (702, 25)], [(39, 25), (303, 25), (682, 25), (684, 25)],
              [(35, 25), (669, 75)]],
}


def _pick(slot, rng):
    roll = rng.uniform(0, sum(r for _p, r in slot))
    for pid, r in slot:
        roll -= r
        if roll <= 0:
            return pid
    return slot[-1][0]


def today(day=None):
    """Today's three friends' Safaris (seeded by the date: the same all day, new tomorrow)."""
    day = day or datetime.date.today()
    rng = random.Random("friend-safari:%s" % day.isoformat())
    types = rng.sample(sorted(SAFARI), PER_DAY)
    return [{"type": t, "label": "%s-TYPE SAFARI" % t, "mons": [_pick(s, rng) for s in SAFARI[t]]} for t in types]


def choose(game, i):
    sf = today()
    game.story_manager.story_flags[FLAG] = {"day": datetime.date.today().isoformat(), "safari": sf[int(i)]}
    return sf[int(i)]


def current(game):
    """The Safari you picked today, or today's first (a save reloaded inside, or one from another day)."""
    got = (game.story_manager.story_flags or {}).get(FLAG)
    if isinstance(got, dict) and got.get("day") == datetime.date.today().isoformat():
        return got.get("safari")
    return today()[0]


def apply(game, area):
    """The field's grass: the picked Safari's three, all Lv. 30, alike in chance (X)."""
    sf = current(game)
    area["wild_tables"] = {"ALL": {"grass": [[pid, 0, 34, LEVEL, LEVEL] for pid in sf["mons"]]}}
    return area


def dress(p, rng=None):
    """X's Friend Safari Pokemon: two IVs at 31; now and then the hidden ability."""
    rng = rng or random
    ivs = getattr(p, "ivs", None)
    if isinstance(ivs, dict) and ivs:
        for k in rng.sample(sorted(ivs), min(2, len(ivs))):
            ivs[k] = 31
    if rng.random() < HIDDEN_CHANCE:
        from src.pokemon import abilities
        p.ability_slot = abilities.HIDDEN_SLOT
    return p
