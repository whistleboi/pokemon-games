"""Timed boosts, game-wide (12-14, Jordan's list S9 via the hub): one place every "for the next few minutes, more X"
lives - Unova's Pass Powers (src/world/funfest.py) today; Kalos's O-Powers and Alola's Roto Loto hook in here.

Kinds, and how a value works (mult: x value; add: + value; now: done at once):
  exp, prize, capture, hatching, bargain, encounter, stealth     mult   (stealth: fewer wild Pokemon, value < 1)
  befriending, exploring, grotto, lucky                           add
  hp_restore, pp_restore                                          now    (the lead Pokemon's HP / each move's PP, + value)
Levels 1-3: LEVELS gives each kind's usual three values (a caller may pass its own); a duration in minutes.

A source is who gave it: each keeps its own slots under story_flags, so one source's boost never pushes out another's
(an O-Power and a Pass Power at once). A source is "one at a time" (a new boost replaces its last, any kind - the C-Gear's
Pass Powers) or keeps one per kind. Several sources on the same kind: mult kinds multiply, add kinds add.

  start(story, kind, level=1, minutes=3, value=None, label=None, source="boost")  -> the lines to show
  value(story, kind) -> the combined value now, or None;  mult(story, kind, default=1.0);  add(story, kind)
  encounter_mult(story) -> encounter x stealth;  active(story) -> [(source, kind, value, seconds left, label)]
Callers read these; nothing else changes until a boost is started.
"""
import time

MULT = ("exp", "prize", "capture", "hatching", "bargain", "encounter", "stealth")
ADD = ("befriending", "exploring", "grotto", "lucky")
NOW = ("hp_restore", "pp_restore")
KINDS = MULT + ADD + NOW
LEVELS = {"exp": (1.2, 1.5, 2.0), "prize": (1.5, 2.0, 3.0), "capture": (1.1, 1.2, 1.3), "hatching": (1.25, 1.5, 2.0),
          "bargain": (0.9, 0.75, 0.5), "encounter": (1.5, 2.0, 3.0), "stealth": (0.66, 0.5, 0.33),
          "befriending": (1, 2, 3), "exploring": (0.10, 0.15, 0.20), "grotto": (0.10, 0.20, 0.30), "lucky": (1, 2, 3),
          "hp_restore": (20, 50, 200), "pp_restore": (5, 10, 999)}
# (the older names a source may store: the C-Gear's Pass Powers' own)
ALIAS = {"encounter_up": "encounter", "encounter_down": "stealth", "exp_up": "exp", "exp_down": "exp",
         "hp": "hp_restore", "pp": "pp_restore"}
# {source: (story flag, one at a time)} - the C-Gear keeps the flag it always had
SOURCES = {"pass_power": ("pp_on", True), "boost": ("boosts", False),
           "roto_loto": ("boosts_roto_loto", False)}   # (Alola's Roto Loto: listed here so a loaded save counts it at once, 12-14)


def register(source, flag=None, one_at_a_time=False):
    """A new source of boosts (an O-Power, a Roto Loto prize): its own slots under story_flags[flag]."""
    SOURCES[source] = (flag or f"boosts_{source}", bool(one_at_a_time))


def kind_of(kind):
    return ALIAS.get(kind, kind)


def _now():
    return time.time()


def _entries(story, source):
    """[(slot key or None, entry)] of a source, worn-off ones dropped (and their slots cleared)."""
    flag, single = SOURCES[source]
    f = story.story_flags
    data = f.get(flag)
    out = []
    if single:
        if isinstance(data, dict) and data.get("kind"):
            if _now() >= float(data.get("until", 0)):
                f.pop(flag, None)
            else:
                out.append((None, data))
        return out
    if isinstance(data, dict):
        for k in list(data):
            e = data[k]
            if not isinstance(e, dict) or _now() >= float(e.get("until", 0)):
                data.pop(k, None)
            else:
                out.append((k, e))
        if not data:
            f.pop(flag, None)
    return out


def level_value(kind, level):
    vals = LEVELS.get(kind_of(kind))
    return vals[max(1, min(len(vals), int(level))) - 1] if vals else None


def start(story, kind, level=1, minutes=3, value=None, label=None, source="boost", stored_kind=None):
    """Start a boost (or, for hp_restore / pp_restore, do it now). The lines to show."""
    k = kind_of(kind)
    val = level_value(k, level) if value is None else value
    label = label or f"{k.replace('_', ' ').title()} Lv. {int(level)}"
    if k in NOW:
        return restore(story, k, val, label)
    flag, single = SOURCES.setdefault(source, (f"boosts_{source}", False))
    entry = {"kind": stored_kind or kind, "val": val, "until": _now() + float(minutes) * 60, "label": label}
    if single:
        story.story_flags[flag] = entry
    else:
        story.story_flags.setdefault(flag, {})[k] = entry
    return [f"{label} is working! It lasts {int(minutes) if float(minutes) == int(minutes) else minutes} minutes."]


def stop(story, kind=None, source=None):
    """End boosts now: of a kind, of a source, or all."""
    for s, (flag, single) in SOURCES.items():
        if source and s != source:
            continue
        for slot, e in _entries(story, s):
            if kind is None or kind_of(e.get("kind")) == kind_of(kind):
                if single:
                    story.story_flags.pop(flag, None)
                else:
                    story.story_flags.get(flag, {}).pop(slot, None)


def _vals(story, kind, stored=None):
    k = kind_of(kind)
    out = []
    for s in list(SOURCES):
        for _slot, e in _entries(story, s):
            if kind_of(e.get("kind")) == k and (stored is None or e.get("kind") == stored):
                out.append(e["val"])
    return out


def value(story, kind, stored=None):
    """The combined value of this kind working now (mult kinds multiplied, add kinds added), or None."""
    vals = _vals(story, kind, stored)
    if not vals:
        return None
    if kind_of(kind) in ADD:
        return sum(vals)
    v = 1.0
    for x in vals:
        v *= x
    return v


def mult(story, kind, default=1.0):
    v = value(story, kind)
    return default if v is None else v


def add(story, kind):
    return value(story, kind) or 0


def encounter_mult(story):
    return mult(story, "encounter") * mult(story, "stealth")


def active(story):
    out = []
    for s in list(SOURCES):
        for _slot, e in _entries(story, s):
            out.append((s, kind_of(e.get("kind")), e["val"], max(0, int(float(e["until"]) - _now())), e.get("label")))
    return out


def restore(story, kind, val, label):
    """hp_restore / pp_restore: the lead Pokemon at once."""
    lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    if kind == "hp_restore":
        if lead is not None:
            lead.current_hp = min(lead.get_max_hp(), lead.current_hp + int(val))
        return [f"{label}! Your lead Pokemon's HP was restored."]
    if lead is not None:
        for mv in getattr(lead, "moves", []) or []:
            if isinstance(mv, dict) and "pp" in mv and "max_pp" in mv:
                mv["pp"] = min(mv["max_pp"], mv["pp"] + int(val))
            elif hasattr(mv, "pp") and hasattr(mv, "max_pp"):
                mv.pp = min(mv.max_pp, mv.pp + int(val))
        pp = getattr(lead, "pp", None)
        if isinstance(pp, dict):
            full = getattr(lead, "max_pp", None) or {}
            for k in list(pp):
                pp[k] = min(int(full.get(k, pp[k] + val)) if isinstance(full, dict) else pp[k] + val, pp[k] + int(val))
    return [f"{label}! Your lead Pokemon's PP was restored."]


# ---- battle stat boosts in waiting (12-14, Kalos's O-Powers, G5) ----------------------------------------------------
# X / Y: an Attack / Defense / Sp. Atk / Sp. Def / Speed / Accuracy / Critical Power is used before a battle; in the next
# battle it fires on your lead, one a turn on consecutive turns from turn 1, and any not fired when the battle ends are
# lost. queue_stage() files one; the battle takes the whole queue as it opens (take_stages: the story's queue is empty
# from then on, however the battle ends), fires one at once (fire_stage) and one at each turn's end.
STAGE_KEY = "boost_stages"
STAGE_ALIAS = {"ATK": "ATTACK", "DEF": "DEFENSE", "SPA": "SPATK", "SPD": "SPDEF", "SPE": "SPEED", "ACC": "ACCURACY",
               "EVA": "EVASION", "CRITICAL": "CRIT"}


def queue_stage(story, stat, n=1, label=None, source="boost"):
    """File a stat stage (a change_stages name, "CRIT" for the critical-hit ratio, or "ACCURACY") for the next battle."""
    stat = STAGE_ALIAS.get(str(stat).upper(), str(stat).upper())
    q = story.story_flags.setdefault(STAGE_KEY, [])
    q.append({"stat": stat, "n": int(n), "label": label, "source": source})
    return q


def pending_stages(story):
    return list((getattr(story, "story_flags", None) or {}).get(STAGE_KEY) or [])


def take_stages(story):
    """The whole queue, out of the story (a battle opening takes it)."""
    flags = getattr(story, "story_flags", None)
    return list(flags.pop(STAGE_KEY, None) or []) if isinstance(flags, dict) else []


def fire_stage(battle):
    """The battle's next stat boost on its lead Pokemon out: its lines ([] when none are left or nobody can take it)."""
    q = battle.__dict__.get("_stage_q")
    mon = getattr(battle, "player_pokemon", None)
    if not q or mon is None or getattr(mon, "current_hp", 0) <= 0:
        return []
    e = q.pop(0)
    stat, n = e["stat"], int(e["n"])
    lines = [e["label"] + "!"] if e.get("label") else []
    if stat == "CRIT":
        v = battle.vol(mon)
        v["focus"] = min(3, v.get("focus", 0) + n)
        return lines + [f"{battle._label(mon)} is getting pumped!"]
    return lines + battle.change_stages(mon, [[stat, n]])
