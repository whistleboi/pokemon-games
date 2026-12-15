# ---- Timed boosts, game-wide (12-14, Jordan's list S9): src/world/boosts.py - Exp, Prize Money, Capture, Hatching,
#      Befriending, Bargain, Encounter, Stealth, HP / PP Restore..., levels 1-3, a duration; sources side by side.
#      Unova's Pass Powers are one source (src/world/funfest.py); Kalos's O-Powers and Alola's Roto Loto hook in.
#   bash dev/checks/run.sh boosts
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import inspect
from src.world import boosts, funfest as ff
F = story.story_flags
for k in [k for k in F if k.startswith("boosts") or k == "pp_on"]:
    F.pop(k)

print("1) Nothing on: every reader as before")
check(all(boosts.mult(story, k) == 1.0 for k in boosts.MULT) and all(boosts.add(story, k) == 0 for k in boosts.ADD), "x1 and +0")
check(boosts.encounter_mult(story) == 1.0 and boosts.active(story) == [], "no encounter change, nothing active")

print("2) Levels 1-3 and a duration")
lines = boosts.start(story, "exp", level=2, minutes=5, label="Exp. Point Power Lv. 2")
check(boosts.mult(story, "exp") == 1.5 and "5 minutes" in lines[0], f"Exp Lv. 2: x1.5, five minutes ({lines})")
boosts.start(story, "exp", level=3)
check(boosts.mult(story, "exp") == 2.0, "the same source and kind: the newer replaces it (Lv. 3: x2)")
check(all(len(boosts.LEVELS[k]) == 3 for k in boosts.KINDS), "three levels for every kind")
boosts.start(story, "capture", value=1.7)
check(boosts.mult(story, "capture") == 1.7 and boosts.mult(story, "exp") == 2.0, "a caller's own value; kinds side by side")
F["boosts"]["exp"]["until"] = 0
check(boosts.mult(story, "exp") == 1.0 and "exp" not in F.get("boosts", {}), "worn off after its time, and gone")
boosts.stop(story)
check(boosts.active(story) == [], "stop: all ended")

print("3) Sources side by side: mult kinds multiply, add kinds add")
boosts.register("o_power")
boosts.register("roto", one_at_a_time=True)
boosts.start(story, "prize", value=2.0, source="o_power")
boosts.start(story, "prize", value=1.5, source="roto")
check(boosts.mult(story, "prize") == 3.0, "x2 and x1.5: x3")
boosts.start(story, "befriending", value=2, source="o_power")
boosts.start(story, "befriending", value=1)
check(boosts.add(story, "befriending") == 3, "+2 and +1: +3")
boosts.start(story, "capture", value=1.2, source="roto")
check(boosts.mult(story, "prize") == 2.0 and boosts.mult(story, "capture") == 1.2, "a one-at-a-time source: its new boost replaces its last, another source's stays")
boosts.start(story, "encounter", level=1, source="o_power")
boosts.start(story, "stealth", level=2)
check(abs(boosts.encounter_mult(story) - 0.75) < 1e-9, f"Encounter x1.5 and Stealth x0.5: x0.75 ({boosts.encounter_mult(story)})")
check({s for s, *_ in boosts.active(story)} == {"o_power", "roto", "boost"}, "active() lists each")
boosts.stop(story)

print("4) HP and PP Restore: at once, on the lead")
lead = mk(25)
lead.current_hp = 1
story.player_team = [lead]
lines = boosts.start(story, "hp_restore", level=1)
check(lead.current_hp == min(lead.get_max_hp(), 21) and "HP was restored" in lines[0], "HP +20")
check(boosts.active(story) == [], "nothing left running")

print("5) Unova's Pass Powers go through it, as before")
F["pp_held"] = ["prize:++", "encounter_up:+", "exp_down:---"]
_l = ff.use(story, "prize:++")
check(ff.mult(story, "prize") == 2.0 and "3 minutes" in _l[0] and ff.power(story, "prize") == 2.0, f"Prize Lv. 2: x2 ({_l})")
check(boosts.mult(story, "prize") == 2.0 and F["pp_on"]["kind"] == "prize", "the shared module sees it; its old slot kept (saves, checks)")
ff.use(story, "encounter_up:+")
check(ff.mult(story, "prize") == 1.0 and ff.encounter_mult(story) == 1.5, "one Pass Power at a time: the newer takes over")
boosts.start(story, "encounter", value=2.0, source="o_power")
check(ff.encounter_mult(story) == 3.0 and ff.power(story, "encounter_up") == 1.5, "beside another source's: x3; the C-Gear's own still 1.5")
boosts.stop(story, source="o_power")
ff.use(story, "exp_down:---")
check(ff.exp_mult(story) == 0.5 and ff.power(story, "exp_up") is None and ff.power(story, "exp_down") == 0.5, "Exp down: x0.5, the up kind not on")
F["pp_on"]["until"] = 0
check(ff.encounter_mult(story) == 1.0 and "pp_on" not in F, "worn off")
F["pp_on"] = {"kind": "bargain", "val": 0.5, "until": ff._now() + 60, "label": "x"}
check(boosts.mult(story, "bargain") == 0.5, "an old save's slot still read")
F.pop("pp_on", None)

print("6) The readers ask the shared module")
from src.pokemon import catching, breeding, items as _it
from src.states import battle as _bt
from src.states.systems import mart as _mt
from src.world import wild_tables as _wt, grottoes as _gr, phenomena as _ph
from src.states.overworld import walk_town as _wtn, dungeon as _dg
for mod, kind in ((catching, '"capture"'), (breeding, '"hatching"'), (_it, '"befriending"'), (_bt, '"exp"'), (_bt, '"prize"'),
                  (_mt, '"bargain"'), (_wt, '"lucky"'), (_gr, '"grotto"'), (_ph, '"exploring"'), (_wtn, "encounter_mult"), (_dg, "encounter_mult")):
    src_ = inspect.getsource(mod)
    check("boosts" in src_ and kind in src_, f"{mod.__name__.split('.')[-1]}: {kind} from src/world/boosts.py")
print(f"##### {fails} failures")
