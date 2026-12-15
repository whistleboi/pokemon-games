"""Route 222's size judge (Pokemon Platinum, Sinnoh G6 12-14; pret/pokeplatinum res/field/maps/route_222_east_house/scripts.s):
he dreamt of a huge Remoraid. Show him one bigger than his record and he gives you a Net Ball and keeps the new size.
Measured as Johto's Lake of Rage measures its Magikarp (Jordan 11-15: by its hidden strength, the sum of its six IVs, the
record starting at 130; shown as a length, never as IVs). Event {"world": "size_judge"}; record story_flags["remoraid_record"].
Our lines are our own."""
SPECIES = 223
START = 130


def inches(total):
    return round(20 + total / 6, 1)


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    mons = [p for p in story.player_team if p and not getattr(p, "is_egg", False) and int(getattr(p, "id", 0) or 0) == SPECIES]
    if not mons:
        show(list(lines or []) + ["Fisherman: I dreamt of a giant Remoraid last night!", "Fisherman: If you catch a big one, bring it to me!"])
        return
    iv = lambda p: sum((getattr(p, "ivs", {}) or {}).values())
    best = max(mons, key=iv)
    total = iv(best)
    flags = story.story_flags
    record = int(flags.get("remoraid_record", START))
    out = list(lines or []) + [f"Fisherman: Let me measure that Remoraid... {inches(total)} inches!"]
    if total > record:
        flags["remoraid_record"] = total
        story.add_item("NET_BALL", 1)
        out += [f"Fisherman: Bigger than the one in my dream! The old record was {inches(record)} inches.", "Fisherman: Take this!",
                "You received a NET BALL!", "Fisherman: Now I'll dream of an even bigger one..."]
    elif total == record:
        out.append(f"Fisherman: Exactly {inches(record)} inches, the same as my record! I'll remember it.")
    else:
        out.append(f"Fisherman: Hmm, my record is {inches(record)} inches. Not quite!")
    show(out)
