# UI polish batch 9 (Jordan 12-20, region/ui-polish): the battle screens in the Royal RPG look - the HP boxes, the command
# bar, the move cards and their details, the question and its answers, the catch window, a trainer's opening, doubles,
# triples and hordes, raids, a Paldea boss's bar, a Noble's gauge, the Safari battle and battles on the map. Every page
# drawn as the game draws it, by day; pictures in out/ui_battle.
#   bash dev/checks/run.sh ui_battle
import os as _os
import types
from src.states.battle import TrainerBattleState, TrainerIntroState, WildBattleState
from src.states.battle_double import DoubleBattleState
from src.states.battle_triple import TripleBattleState
from src.states.battle_horde import HordeBattleState
from src.utils import Utils

fails = []
OUT = _os.path.join(S, "ui_battle")
_os.makedirs(OUT, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def snap(name):
    g.current_state.draw()
    pygame.image.save(g.screen, _os.path.join(OUT, name + ".png"))


def click(pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        ev = pygame.event.Event(kind, button=1, pos=pos)
        if g.ui_manager.unconsumed([ev]):
            g.current_state.handle_events([ev])


def run(b, frames=3000, until=None):
    for _ in range(frames):
        st = g.current_state
        box = getattr(st, "dialogue_box", None)
        if box is not None and box.visible and not box.is_finished:
            click(box.rect.center)
        st.update()
        if until and until():
            return True
        if st is b and b.phase == "MENU" and not b.dialogue_box.visible:
            return True
        if st is not b and not isinstance(st, TrainerIntroState):
            return False
    return False


def mon(pid, level, moves, hp=1.0, status=None):
    p = mk(pid)
    p.level, p.moves = level, list(moves)
    p.current_hp = max(1, int(p.get_max_hp() * hp))
    p.status = status
    return p


def settle(b, n=60):
    for _ in range(n):
        b.renderer.tick()


def inside(b):
    """The bar's buttons all inside it, none over another."""
    box = Utils.get_full_dialogue_rect(g)
    rs = [x.rect for x in b]
    return all(box.contains(r) for r in rs) and all(not a.colliderect(c) for i, a in enumerate(rs) for c in rs[i + 1:])


story.level_cap_mode = "NONE"
story.battle_style = "CLASSIC"
A = "HOENN_ROUTE_101"
story.current_area_key = A
blast = mon(9, 60, ["SURF", "ICE-BEAM", "SKULL-BASH", "RAPID-SPIN"])
pika = mon(25, 58, ["THUNDERBOLT", "QUICK-ATTACK", "IRON-TAIL", "THUNDER-WAVE"])
veno = mon(3, 55, ["GIGA-DRAIN", "SLUDGE-BOMB", "SLEEP-POWDER", "RAZOR-LEAF"])
story.player_team = [blast, pika, veno]
story.inventory.update({"POKE_BALL": 9, "GREAT_BALL": 4})

print("1) a wild battle: the commands, the moves, the question, the answer, a message, the catch window")
b = WildBattleState(g, mon(143, 95, ["GROWL"], status="burn"), A)
g.change_state(b); run(b); settle(b)
snap("wild_menu")
check(inside(b.action_menu.buttons), "FIGHT, BAG, POKEMON and RUN inside the bar, none over another")
click(b.action_menu.buttons[0].rect.center); snap("wild_moves")
check(len(b.move_buttons) == 5 and inside(b.move_buttons + [b._move_info]), "four moves, the details and BACK inside the bar")
click(b.move_buttons[0].rect.center); snap("wild_question")
b.math_ui.on_click(b.options.index(b.correct_ans))
for _ in range(4):
    b.update()
snap("wild_right")
run(b); settle(b)
if b.phase == "MENU":
    click(b.action_menu.buttons[0].rect.center); click(b.move_buttons[1].rect.center)
    b.math_ui.on_click(next(i for i, o in enumerate(b.options) if o != b.correct_ans))
    for _ in range(3):
        b.update()
    snap("wild_wrong")
b = WildBattleState(g, mon(6, 40, ["GROWL"], 0.15, "sleep"), A)
g.change_state(b); run(b); settle(b)
b.player_pokemon.status = "poison"; b.player_hp = b.player_pokemon.current_hp = int(b.player_max_hp * .4); settle(b)
b.show_message(["Charizard used FLAMETHROWER!", "It's super effective!"])
for _ in range(60):
    b.dialogue_box.update()
settle(b); snap("wild_message")
b.opponent_hp = b.opponent_pokemon.current_hp = 0
b.renderer.draw_foe_box(g.screen, b.opponent_pokemon, 0, b.opp_max_hp); settle(b)
b.try_trigger_wild_catch_prompt()
for _ in range(60):
    b.dialogue_box.update()
snap("wild_catch")
check(b.phase == "CATCH_PROMPT" and not b.btn_yes.rect.colliderect(b.btn_no.rect) and not b.btn_ball.rect.colliderect(b.btn_yes.rect), "the catch window's YES, NO and Ball apart")
blast.status = None; blast.current_hp = blast.get_max_hp()

print("2) a trainer: the opening, the one-a-battle buttons")
team = [mon(19, 20, ["TACKLE"]), mon(41, 21, ["TACKLE"]), mon(74, 22, ["TACKLE"])]
nb = TrainerBattleState(g, team, trainer_class="YOUNGSTER", trainer_name="Joey", area_name=A)
it = TrainerIntroState(g, g.assets.get_trainer_image("youngster.png"), ["Shorts are comfy!"], nb)
g.change_state(it)
for _ in range(400):
    it.update()
    if it.phase == "CHALLENGE" and it.t > it.BAR_IN + 20:
        break
snap("trainer_opening")
from src.states.battle import BattleActionMenu
from src.ui import theme
g.change_state(nb); nb.phase = "MENU"; nb.dialogue_box.set_visibility(False); nb.math_ui.set_visibility(False)
_old = nb.action_menu
nop = lambda: None
for n, extra in (("one", None), ("three", [("Z-MOVE", nop, (214, 160, 30)), ("TERA", nop, (60, 170, 190))])):
    if nb.action_menu in g.ui_manager.elements:
        g.ui_manager.elements.remove(nb.action_menu)
    nb.action_menu = BattleActionMenu(g, "Blastoise", nop, nop, nop, nop, on_mega=nop, extra=extra)
    g.ui_manager.add_element(nb.action_menu); snap("trainer_special_" + n)
    rs = [x.rect for x in nb.action_menu.buttons]
    check(all(not a.colliderect(c) for i, a in enumerate(rs) for c in rs[i + 1:]), f"the special buttons ({n}) beside the commands, none over another")

print("3) two, three and five at once")
d = TrainerBattleState(g, [mon(105, 46, ["GROWL"]), mon(65, 46, ["GROWL"], 0.5, "paralysis")], trainer_class="TWINS", trainer_name="Amy & Liv", area_name=A, options={"double": True})
g.change_state(d); run(d); settle(d); snap("double_menu")
check(isinstance(d, DoubleBattleState), "two a side")
click(d.action_menu.buttons[0].rect.center); click(next(x for x in d.move_buttons[:-1] if x.text == "ICE BEAM").rect.center)
snap("double_target")
check(d.phase == "TARGET_SELECT" and inside(d._target_buttons), "the targets inside the bar")
t = TrainerBattleState(g, [mon(19, 40, ["GROWL"]), mon(41, 40, ["GROWL"]), mon(74, 40, ["GROWL"])], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=A, options={"triple": True})
g.change_state(t); run(t); settle(t); snap("triple_menu")
check(isinstance(t, TripleBattleState), "three a side")
h = HordeBattleState(g, [mon(16, 12, ["GROWL"], 1 - k * .2) for k in range(5)], A)
g.change_state(h); run(h); settle(h); snap("horde_menu")

print("4) a raid's team, a boss's bar, a Noble's gauge, who acts next")
r = WildBattleState(g, mon(143, 60, ["GROWL"]), A)
g.change_state(r); run(r); settle(r)
r.raid_allies = [("Hop", None, mon(812, 60, ["GROWL"])), ("Sonia", None, mon(133, 60, ["GROWL"], .5)), ("Bea", None, mon(68, 60, ["GROWL"]))]
snap("raid_team")
r.raid_allies = []
from src.world import paldea_bosses as pb
pb.set_bar(r, "The Quaking Earth Titan"); snap("boss_bar")
r.boss_rules = {"kind": "terapagos", "phase": 0, "charge": 3}; snap("boss_shield")
r.boss_rules = None; r.renderer.boss = None
r.noble = {"max": 6, "gauge": 4, "stunned": 2}; snap("noble_gauge"); r.noble = None
r.battle_options["styles"] = {"order": True, "styles": True}; r._style_clock = {id(r.player_pokemon): 0, id(r.opponent_pokemon): 1}
snap("styles_order"); r.battle_options.pop("styles")
check(pygame.image.tobytes(g.screen, "RGB") != b"" and len(__import__("src.ui.rpg", fromlist=["x"])._CACHE) < 900, "the kept pictures stay few")

print("5) the Safari battle")
from src.states.battle_safari import SafariState
sv = SafariState(g, g.current_state, mk(84), {"balls": 5}, lambda *a: None)
g.change_state(sv); sv.mode = "MENU"; snap("safari_menu")
sv.pick(0); snap("safari_question")

print("6) on the map")
from src.states.overworld import PlayState
from src.states.overworld.overworld_battle import OverworldView
story.battle_style = "OVERWORLD"; g.dungeon_routes = True
story.current_area_key, story.last_area_key = "KANTO_ROUTE_1", "PALLET_TOWN"
g.walk_town_pos = g.walk_town_room = None
dst = PlayState(g); g.states["play"] = dst; g.change_state(dst)
for _ in range(5):
    dst.update()
f, (sx, sy) = dst.run.floor, dst.run.player
px, py = min(((x, y) for y in range(2, f.h - 4) for x in range(7, f.w - 3)
              if all(f.walkable(x - i, y + j) and not f.occupied(x - i, y + j) for i in range(7) for j in range(3))),
             key=lambda q: abs(q[0] - sx) + abs(q[1] - sy))
dst.run.player = (px, py)
mv = types.SimpleNamespace(kind="trainer", x=px - 5, y=py, facing=(1, 0), payload=(0, {}))
o = TrainerBattleState(g, [mon(19, 45, ["TACKLE"], .6, "burn")], trainer_class="YOUNGSTER", trainer_name="Joey", area_name="KANTO_ROUTE_1")
o.overworld = OverworldView(dst, mv)
g.change_state(o); run(o); settle(o); snap("map_menu")
click(o.action_menu.buttons[0].rect.center); snap("map_moves")
click(o.move_buttons[0].rect.center); snap("map_question")
check(o.phase == "BATTLE", "the same clicks on the map: FIGHT, a move, the question")
o.show_message(["Blastoise used SURF!"])
for _ in range(60):
    o.dialogue_box.update()
snap("map_message")
story.battle_style = "CLASSIC"
print(f"##### {len(fails)} failures")
