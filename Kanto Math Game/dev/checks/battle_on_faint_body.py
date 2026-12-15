# ---- A foe's on_faint hook (12-14, Systems 2 for Hisui's Nobles, any region; src/states/battle.py _foe_on_faint): a foe
#      carrying on_faint(battle) that returns True (or lines) is knocked out but stays standing - HP back, no faint, no XP,
#      no catch window; Hisui's Noble stun builds on it. A foe with none faints as before.
#   bash dev/checks/run.sh battle_on_faint

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.states.battle import WildBattleState

story.current_area_key = "ROUTE_1"
me = mk(6); me.level = 100; me.current_hp = me.get_max_hp()
story.player_team = [me]; story.balls_left = 10


def fight(hook=None):
    foe = mk(19); foe.level = 5; foe.current_hp = foe.get_max_hp()
    if hook is not None:
        foe.on_faint = hook
    b = WildBattleState(g, foe, "ROUTE_1", is_boss_battle=True)
    b._obey_level = lambda: 200
    g.change_state(b)
    drive(b, 600)
    return b, b.opponent_pokemon


print("1) Knocked out by a move: the hook keeps it standing")
calls = []


def stun(battle):
    calls.append(battle)
    battle.opponent_pokemon.stunned = True
    return ["The Noble is stunned!"]


b, foe = fight(stun)
xp = me.exp if hasattr(me, "exp") else None
foe.current_hp = b.opponent_hp = 1
b.chosen_move = "FLAMETHROWER"
b.player_attack()
said = drive(b, 800)
check(calls and calls[0] is b, "the hook is called with the battle")
check(b.opponent_hp == foe.get_max_hp() == foe.current_hp and getattr(foe, "stunned", False), f"HP back to full, the stun mark set ({b.opponent_hp})")
check(b.fainting_side != "opponent" and not b.__dict__.get("_xp_owed") and (xp is None or me.exp == xp), "no faint, no XP, no catch window")
check(any("stunned" in s for s in said), f"its lines shown ({[s for s in said if 'stunned' in s][:1]})")

print("2) Knocked out by anything else (poison, recoil): the same")
calls.clear()
foe.current_hp = b.opponent_hp = 0
check(b._start_pending_faint() and calls and b.opponent_hp > 0, "the pending faint is turned into the hook's result")
drive(b, 200)

print("3) The hook keeps its own HP; False lets it faint")
b, foe = fight(lambda battle: setattr(battle.opponent_pokemon, "current_hp", 7) or True)
foe.current_hp = b.opponent_hp = 0
check(b._start_pending_faint() and b.opponent_hp == 7, f"True with HP set: that HP kept ({b.opponent_hp})")
drive(b, 200)
b, foe = fight(lambda battle: False)
foe.current_hp = b.opponent_hp = 0
check(not b._foe_on_faint([]) and b.opponent_hp == 0, "False: it faints as usual")

print("4) No hook: nothing changes")
b, foe = fight()
foe.current_hp = b.opponent_hp = 0
check(not b._foe_on_faint([]) and "on_faint" not in foe.__dict__, "a foe with no on_faint is never touched")
check(b._start_pending_faint() and b.fainting_side == "opponent" or b.catch_offer_ready(), "it faints (or the catch window opens) as before")
print(f"##### {len(fails)} failures")
