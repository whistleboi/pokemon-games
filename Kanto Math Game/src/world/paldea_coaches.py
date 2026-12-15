"""The League Club Room's visitors: what they give and trade (Paldea sign-off (c), 12-15; Scarlet's own tables, by
kanto_handoff/paldea_rom_tools/coach_trades.py -> assets/data/paldea_coaches.json; Bulbapedia's "League Club Room").

The special coaches, the BB Elite Four, Carmine, Kieran and Cyrano:
- the first win against each brings their gift (Katy's three Sweet Herba Mystica...), every later one a random reward
- after three visits they offer a trade: their own Pokemon for any of yours you caught yourself that isn't shiny or a
  Legendary; Cyrano after one battle. It comes as Scarlet has it (level, nature, ability, moves, IVs, Tera Type) with a
  Partner Ribbon: "Rika's WOOPER" in battle.
- trades made open the next coaches: three for Clavell, Jacq and the teachers (who also want their own story done, G7),
  five for Rika and Poppy, eight for Geeta, ten for Cyrano
A visit: in Scarlet a coach stays three hours or more and battles you once a visit; ours stay for good and battle once a
day, so a day's win is a visit. Sixteen of them give something nothing in our game wears, waves or shows (phone cases, clothes,
emotes, sandwich picks): their first win brings the random reward.

A battle that carries {"visitor": key} comes here: prepare (its reward) and after (the visit). The trade is the person's
event {"world": "paldea_coaches", "who": key}, shown by "world:paldea_coaches:trade:<key>".
story_flags["pd_coaches"] = {key: {"n": visits, "day": the last one, "traded": 1, "no": the day you said not now}}."""
import datetime
import json
import os
import random

KEY = "pd_coaches"
VISITS = 3
SCHOOL = ("clavell", "jacq", "raifort", "tyme", "salvatore", "dendra", "hassel", "saguaro", "miriam")
TRADES = dict({k: 3 for k in SCHOOL}, rika=5, poppy=5, geeta=8, cyrano=10)   # (trades made before they come)
BOND = ("raifort", "tyme", "salvatore", "dendra", "hassel", "saguaro", "miriam")   # (and their own story done)
BEATEN = {"lacey": "pd_bb_re_lacey", "drayton": "pd_bb_re_drayton", "crispin": "pd_bb_re_crispin", "amarys": "pd_bb_re_amarys",
          "carmine": "pd_bb_re_carmine", "kieran": "pd_bb_re_kieran", "cyrano": "pd_bb_cyrano"}   # (else pd_bb_cbeat_<key>)
_data = None


def data():
    global _data
    if _data is None:
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "data", "paldea_coaches.json")
        with open(p, encoding="utf-8") as fh:
            _data = json.load(fh)
    return _data


def today():
    return datetime.date.today().isoformat()


def record(story, who):
    return ((story.story_flags.get(KEY) or {}).get(who)) or {}


def _keep(story, who):
    return story.story_flags.setdefault(KEY, {}).setdefault(who, {})


def visits(story, who):
    """Their visits so far (a save from before 12-15 that has beaten them: one)."""
    f = BEATEN.get(who) or "pd_bb_cbeat_" + who
    was = any(k == f or k.startswith(f + "@") for k in story.story_flags)
    return max(int(record(story, who).get("n", 0)), 1 if was else 0)


def traded(story, who):
    return bool(record(story, who).get("traded"))


def trades(story):
    return sum(1 for r in (story.story_flags.get(KEY) or {}).values() if r.get("traded"))


def offers(story, who):
    return not traded(story, who) and visits(story, who) >= (1 if who == "cyrano" else VISITS)


def why_not(story, who, name=None):
    """Why this coach can't be invited yet ("" if they can)."""
    name = name or who.title()
    need, have = TRADES.get(who, 0), trades(story)
    if have < need:
        return "%s will come once you've made %d trades in the Club Room. You've made %d." % (name, need, have)
    if who in BOND:
        from src.world import paldea_teachers as pt
        if int(pt.done(story).get(who, 0) or 0) < len(pt.STORIES[who]):
            return "%s would like to know you better first. Visit them at the Academy." % name
    return ""


def condition(story, arg):
    """"trade:<key>": they have a trade to offer (until you say not now, that day); "trades:<n>": so many made."""
    kind, _, rest = str(arg).partition(":")
    if kind == "trade":
        return offers(story, rest) and record(story, rest).get("no") != today()
    if kind == "trades":
        return trades(story) >= int(rest)
    return False


# ------------------------------------------------------------------ battles
def prepare(game, info):
    """The battle's reward: their gift the first time, then one of Scarlet's random ones."""
    who, d, story = info["visitor"], data(), game.story_manager
    n = visits(story, who)
    if n and not record(story, who):   # (beaten before 12-15: that was the first visit)
        _keep(story, who)["n"] = n
    gift = None if n else d["gifts"].get(who)
    if not gift:
        item, n = random.choice(d["random"])
        gift = {item: n}
    return dict(info, rewards=dict(info.get("rewards") or {"balls": 3}, **gift))


def after(who):
    def done(battle, won):
        if won:
            beaten(battle.game.story_manager, who)
    return done


def beaten(story, who):
    r = _keep(story, who)
    if r.get("day") != today():
        r["n"], r["day"] = int(r.get("n", 0)) + 1, today()


# ------------------------------------------------------------------ the trade
def yours(game):
    """[(where, index, Pokemon)] you may trade: caught yourself, not shiny, not Legendary (kalos_pss's rules for the rest)."""
    from src.world import kalos_pss
    return [(w, i, p) for w, i, p in kalos_pss.yours(game) if not getattr(p, "is_shiny", False) and not getattr(p, "traded", False)]


def make(game, who):
    """Their Pokemon, as Scarlet has it."""
    from src.pokemon.data import Pokemon, roll_size
    from src.pokemon import natures
    t = data()["trades"][who]
    new = Pokemon(game.loader.fetch_specific(int(t["id"]), is_shiny=bool(t.get("shiny"))), game.assets, size_mult=2.5)
    story = game.story_manager
    new.level = int(t["level"])
    new.ivs = dict(new.ivs, **t["ivs"])
    new.floor_ivs()   # (our own rule for every Pokemon: two perfect IVs at least, as it would have once loaded)
    if t.get("evs"):
        new.evs = dict(t["evs"])
    natures.set_nature(new, t["nature"])
    new.ability_slot, new.tera_type, new.gender = t["slot"], t["tera"], t["gender"]
    new.moves = list(t["moves"])
    new.move_pool = list(t["moves"])
    new.current_hp = new.max_hp = new.get_max_hp()
    new.caught_region, new.caught_area, new.size = story.get_current_region(), story.current_area_key, roll_size()
    new.traded = True
    rib = "PARTNER_" + who.upper()
    new.ribbons = [rib]
    new.title = rib
    return new


def swap(game, who, where, i):
    """Yours at (where, i) for theirs. Returns (old, new), or None if it may not go."""
    story = game.story_manager
    if not offers(story, who) or not any(w == where and k == i for w, k, _p in yours(game)):
        return None
    box = story.player_team if where == "party" else story.pc_pokemon
    old, new = box[i], make(game, who)
    box[i] = new
    _keep(story, who)["traded"] = 1
    game.data.mark_seen(new.id)
    game.data.add_pokemon(new)
    return old, new


def event(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.world import kalos_pss as pss
    game, who = state.game, ev["who"]
    story, name = game.story_manager, ev.get("name") or ev["who"].title()
    t = data()["trades"][who]
    theirs = pss.species_name(game, t["species"])

    def no():
        _keep(story, who)["no"] = today()
        show(["%s: That's all right. The offer stands - ask me again tomorrow!" % name])

    def picked(v):
        game.change_state(state)
        if v is None:
            return no()
        got = swap(game, who, *v)
        if not got:
            return no()
        old, new = got
        show(["%s was traded for %s's %s!" % (pss.mon_name(old), name, pss.mon_name(new)),
              "%s: Take good care of it. It's a partner of mine, you know!" % name])

    def asked(v):
        game.change_state(state)
        if v != "yes":
            return no()
        mine = yours(game)
        if not mine:
            return show(["%s: You've nothing to trade just now. It has to be one you caught yourself, and not a shiny or a Legendary one." % name])
        game.change_state(PickListState(game, state, "TRADE FOR %s" % theirs.upper(), [(pss.label(w, i, p), (w, i)) for w, i, p in mine], picked))

    def ask():
        game.change_state(PickListState(game, state, "%s'S LV. %d %s FOR ONE OF YOURS?" % (name.upper(), t["level"], theirs.upper()),
                                        [("Let's trade", "yes")], asked))
    from src.states.overworld.common import _say_then
    _say_then(state, ["%s: You've become a real friend! Let's trade Pokemon to remember it by." % name,
                      "%s: I'll give you my %s. I'll take any Pokemon you caught yourself." % (name, theirs)], ask)
