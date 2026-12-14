"""The man in Mauville's Pokemon Center (Emerald; Hoenn G13c, 12-14): one of five people stands at Emerald's spot each
day - the Bard (sings his song; you can write him new words), the Hipster (teaches you a word that's in), the Trader
(swaps Secret Base decorations: none here), the Storyteller (tells tales of Trainers' records, yours among them) and
the Giddy (chatters at you with a question). Who's there turns over each day. Their words are our own.

Condition "world:mauville_man:<who>" (who is here today). Event {"world": "mauville_man", "who": ...} plus the menu
steps' own keys."""
import datetime
import random

WHO = ["bard", "hipster", "trader", "storyteller", "giddy"]
SONG_FLAG, DRAFT_FLAG, WORDS_FLAG, TALE_FLAG = "mauville_bard_song", "mauville_bard_draft", "mauville_hipster_words", "mauville_story_best"
DEFAULT_SONG = ["SUNNY", "SKY", "HAPPY", "POKEMON", "BATTLE", "FUN"]
WORD_POOL = ["SUNNY", "SKY", "HAPPY", "POKEMON", "BATTLE", "FUN", "OCEAN", "CYCLING", "MAUVILLE", "SPARK", "FRIEND",
             "TOMORROW", "DANCE", "COOL", "CUTE", "TOUGH", "BERRY", "SECRET", "GO", "LOVE", "WIN", "SMILE", "BIKE", "RAIN"]
HIP_WORDS = ["AWESOME", "NIFTY", "GROOVY", "RAD", "SHARP", "SNAZZY", "WICKED", "SWEET", "SLICK", "TOPS", "PEACHY", "FAB"]


def today(story=None):
    return WHO[datetime.date.today().toordinal() % len(WHO)]


def condition(story, arg):
    return arg == today(story)


def _flags(state_):
    return state_.game.story_manager.story_flags


def _menu(state_, ask, opts, show):
    say = getattr(state_, "show_message", None)
    if say is None or not hasattr(state_, "_create_hover_menu"):
        show(ask)
        return
    say(ask, callback=lambda: state_._create_hover_menu(opts, None))


def _opt(text, **ev):
    return {"text": text, "action": "EVENT", "event": dict({"world": "mauville_man"}, **ev)}


def song_lines(words):
    w = [x.title() for x in words]
    return [f"Bard: ♪ {w[0]} {w[1]}, {w[2]} {w[3]}... ♪", f"Bard: ♪ ...{w[4]} {w[5]}, oh {w[4]} {w[5]}! ♪"]


def _draft_choices(day, i):
    rng = random.Random(day * 10 + i)
    return rng.sample(WORD_POOL, 6)


def event(state_, ev, lines, show):
    flags = _flags(state_)
    who = ev.get("who") or today()
    if "bard_word" in ev:   # (writing the Bard new words: the next of six)
        draft = list(flags.get(DRAFT_FLAG) or []) + [ev["bard_word"]]
        flags[DRAFT_FLAG] = draft
        if len(draft) < 6:
            return _bard_pick(state_, show, len(draft))
        flags[SONG_FLAG] = draft
        flags.pop(DRAFT_FLAG, None)
        return show(["Bard: Splendid words! Let me sing them for you."] + song_lines(draft) + ["Bard: I'll sing this one from now on!"])
    if ev.get("bard_write"):
        flags[DRAFT_FLAG] = []
        return _bard_pick(state_, show, 0)
    if "giddy_answer" in ev:
        return show(["Giddy: " + ("Right? I knew you'd say that!" if ev["giddy_answer"] else "Huh? Really? Well, I still think so!"),
                     "Giddy: Talking with you is fun! Come chat again sometime!"])
    if who == "bard":
        song = flags.get(SONG_FLAG) or DEFAULT_SONG
        ask = ["Bard: Hi, I'm the Bard! Will you listen to my song?"] + song_lines(song) + ["Bard: Would you write me new words?"]
        return _menu(state_, ask, [_opt("Write new words", bard_write=True), _opt("Not now", who="bye_bard")], show)
    if who == "bye_bard":
        return show(["Bard: Then I'll keep singing the old one."])
    if who == "hipster":
        day = datetime.date.today().toordinal()
        word = HIP_WORDS[day % len(HIP_WORDS)]
        known = list(flags.get(WORDS_FLAG) or [])
        if word in known:
            return show([f"Hipster: You already know \"{word}\". You're with it!",
                         f"Hipster: Words you've picked up from me: {', '.join(known)}."])
        known.append(word)
        flags[WORDS_FLAG] = known
        return show(["Hipster: Hey, yo! They call me the Hipster. I know what's in.",
                     f"Hipster: Today's word is \"{word}\". Say it and you're in style!", f"You learned the word \"{word}\"!"])
    if who == "trader":
        return show(["Trader: I'm the Trader. I swap decorations for Secret Bases.",
                     "Trader: You don't have any decorations to trade? Then there's nothing I can do for you today."])
    if who == "storyteller":
        return show(_tale(state_))
    if who == "giddy":
        rng = random.Random(datetime.date.today().toordinal())
        a, b = rng.sample(WORD_POOL, 2)
        ask = ["Giddy: Hi! I'm the Giddy! I love chatting!", f"Giddy: I think {a.title()} goes great with {b.title()}. Don't you agree?"]
        return _menu(state_, ask, [_opt("Yes", giddy_answer=True), _opt("No", giddy_answer=False)], show)
    show(lines or ["..."])


def _bard_pick(state_, show, i):
    day = datetime.date.today().toordinal()
    opts = [_opt(w.title(), bard_word=w) for w in _draft_choices(day, i)]
    _menu(state_, [f"Bard: Word {i + 1} of 6?"], opts, show)


def _records(story):
    """Your records the Storyteller can tell of: (what, number)."""
    out = []
    dex = getattr(story, "pokedex", None) or {}
    caught = sum(1 for v in (dex.values() if isinstance(dex, dict) else []) if (v.get("caught") if isinstance(v, dict) else v))
    out.append(("Pokémon caught", caught))
    out.append(("Badges won", sum(len(v) for v in (getattr(story, "badges", None) or {}).values())))
    out.append(("Battle Frontier best streak", max([int(v or 0) for k, v in story.story_flags.items()
                                                    if str(k).startswith("frontier_") and str(k).endswith("_best")] or [0])))
    from src.states import game_corner as _gc
    out.append(("Game Corner Coins held", _gc.coins(story)))
    return out


TALES = {"Pokémon caught": "the Trainer who caught {n} kinds of Pokémon",
         "Badges won": "the Trainer who won {n} Gym Badges",
         "Battle Frontier best streak": "the Trainer who won {n} battles in a row at the Battle Frontier",
         "Game Corner Coins held": "the Trainer who held {n} Coins at the Game Corner"}


def _tale(state_):
    story = state_.game.story_manager
    best = dict(story.story_flags.get(TALE_FLAG) or {})
    lines = ["Storyteller: I'm the Storyteller. I tell the tales of legendary Trainers."]
    told = None
    for what, n in _records(story):
        if n > int(best.get(what, 0) or 0) and n > 0:
            best[what] = n
            told = (what, n)
            break
    story.story_flags[TALE_FLAG] = best
    if told:
        lines += [f"Storyteller: Why, you're a match for {TALES[told[0]].format(n=told[1])}!",
                  "Storyteller: That's a tale worth telling. I'll pass it on to everyone who comes by!"]
    else:
        what = max(best, key=lambda k: best[k]) if best else None
        lines += [f"Storyteller: Let me tell you of {TALES[what].format(n=best[what])}..." if what
                  else "Storyteller: Alas, I have no tales yet. Make a record worth telling!",
                  "Storyteller: Come back when you've done something legendary!"]
    return lines
