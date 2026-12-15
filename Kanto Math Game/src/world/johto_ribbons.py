"""Johto's Ribbons, as HeartGold / SoulSilver give them (Johto gaps 12-14; the names are src/pokemon/contest.py SPECIAL_RIBBONS,
shown on a Pokemon's Summary like every region's):
- The Week siblings: once you have met all seven (each one's gift taken), the one out that day puts their day's Ribbon on your
  lead Pokemon - Monday Monica's Alert, Tuesday Tuscany's Shock, Wednesday Wesley's Downcast, Thursday Arthur's Careless,
  Friday Frieda's Relax, Saturday Santos's Snooze, Sunday Sunny's Smile (SoulSilver's scripts: MonHasRibbon / GiveRibbon,
  VAR_NUM_MET_WEEKDAY_SIBLINGS 7, one a day). Their maps' people run {"stages": [the gift], "then": this}.
- The woman in Blackthorn's east house: a lead Pokemon at the full 510 effort points gets the Effort Ribbon; at 506-509 she
  says how close it is.
- Red on Mt. Silver: every Pokemon on the team that beats him gets the Legend Ribbon (his battle's "RIBBON_LEGEND" reward,
  src/states/battle.py).
Events {"world": "johto_ribbons", "sibling": RIBBON, "who": name, "lines": [their usual words]} | {"effort": true}."""
import datetime

# (each sibling's gift flag, the maps' own: met all seven = all seven taken)
SIBLING_FLAGS = ["got_sharp_beak_johto_route_40", "got_twisted_spoon_johto_route_29", "got_black_belt_lake_of_rage",
                 "got_hard_stone_johto_route_36", "got_poison_barb_johto_route_32", "got_soft_sand_blackthorn_city",
                 "got_magnet_johto_route_37"]
EFFORT_NEAR = {506: "It's working a little harder, I see. But it will need some more effort!",
               507: "It's working hard, I see. But it will need just a little more effort!",
               508: "It's working quite hard, I see. But it will need a tiny bit more effort!",
               509: "It's working so hard, I see. It's almost there. Just the smallest bit of effort, and it'll be there!"}


def _lead(story):
    """The first Pokemon on the team that can still fight (GetPartyLeadAlive), else the first one."""
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    return next((p for p in team if int(getattr(p, "current_hp", 1) or 0) > 0), team[0] if team else None)


def _label(rib):
    from src.pokemon.contest import ribbon_label
    return ribbon_label(rib)


def met_all(story):
    return all(story.story_flags.get(f) for f in SIBLING_FLAGS)


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    flags = story.story_flags
    lead = _lead(story)
    if ev.get("sibling"):
        rib, who = str(ev["sibling"]), ev.get("who") or "..."
        usual = list(lines or ["..."])
        if lead is None or not met_all(story):
            show(usual)
            return
        name = lead.display_name
        if rib in (getattr(lead, "ribbons", None) or []):
            show([f"{who}: That {_label(rib)} looks great on your Pokemon..."])
            return
        day = f"johto_ribbon_day_{rib}"
        today = datetime.date.today().isoformat()
        if flags.get(day) == today:
            show(usual + ["You can only get one Ribbon a week... If you want another, come find me again next week!"])
            return
        flags[day] = today
        lead.ribbons.append(rib)
        show([f"{who}: Hey, you! The one who found all of my brothers and sisters! We're pretty good friends now, don't you agree?",
              f"{who}: Since we're such good friends, I'll give you this {_label(rib)}!", f"{name} put on the {_label(rib)}!"])
        return
    if ev.get("effort"):
        if lead is None:
            show(lines or ["..."])
            return
        name = lead.display_name
        if "EFFORT" in (getattr(lead, "ribbons", None) or []):
            show([f"Oh! That Effort Ribbon looks good on your {name}!"])
            return
        evs = sum(int(v or 0) for v in (getattr(lead, "evs", None) or {}).values())
        if evs >= 510:
            lead.ribbons.append("EFFORT")
            show([f"Oh? Your {name}...", "It has worked stupendously hard, hasn't it? As its reward, please give it the Effort Ribbon.",
                  f"{getattr(state_.game, 'player_name', 'You')} received the Effort Ribbon.",
                  f"{getattr(state_.game, 'player_name', 'You')} put the Effort Ribbon on {name}."])
            return
        show([f"Oh? Your {name}...", EFFORT_NEAR.get(evs, "It needs to work a little harder. If it does, I'll give your Pokemon "
                                                          "something nice.")])
        return
    show(lines or ["..."])
