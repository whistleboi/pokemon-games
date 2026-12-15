# [REF-0076: Hoenn - Omega Ruby / Alpha Sapphire]
"""
Hoenn follows Omega Ruby or Alpha Sapphire, chosen the first time the player arrives
(story flag `hoenn_version`).

The Hoenn data is written once for both versions:
- text uses tokens such as {team}, {leader}, {legend} and {orb};
- villain trainers carry a `villain` role (grunt, admin_a, admin_b, leader).

`apply_version` fills those in from a pristine copy of the data, so the chosen team
(Magma or Aqua), its admins, Pokemon and sprites, and the box legendary (Groudon or
Kyogre) appear everywhere. Before a choice is made the text stays neutral.
"""
import copy

# (battle portraits: Emerald's own, assets/graphics/sprites/trainers/em_tp_<n>.png from hoenn_rom_tools/em_trainer_pics.py; Courtney is
#  ORAS's, not in Emerald, and keeps hers - 11-24)
VERSIONS = {
    "OMEGA_RUBY": {
        "key": "OMEGA_RUBY", "title": "OMEGA RUBY", "team": "Team Magma", "team_short": "Magma", "leader": "Maxie",
        "leader_sprite": "em_tp_76.png", "grunt_sprite": "em_tp_8.png", "grunt_class": "TEAM_MAGMA",
        "admin_a": ("Tabitha", "em_tp_69.png"), "admin_b": ("Courtney", "courtney.png"),
        "legend": "Groudon", "legend_id": 383, "orb": "Red Orb", "orb_item": "RED_ORB",
        "other_legend": "Kyogre", "other_legend_id": 382, "other_orb": "Blue Orb", "other_orb_item": "BLUE_ORB",
        "eon": "Latios", "eon_id": 381, "eon_stone": "LATIOSITE", "other_eon": "Latias", "other_eon_id": 380,
        "leader_mega": 323,
        "crisis_weather": "SUN", "goal": "expand the land", "color": (200, 40, 40),
        # Team Pokemon swap to the version's team (Numel/Camerupt for Magma).
        "swap": {318: 322, 319: 323},
    },
    "ALPHA_SAPPHIRE": {
        "key": "ALPHA_SAPPHIRE", "title": "ALPHA SAPPHIRE", "team": "Team Aqua", "team_short": "Aqua", "leader": "Archie",
        "leader_sprite": "em_tp_13.png", "grunt_sprite": "em_tp_1.png", "grunt_class": "TEAM_AQUA",
        "admin_a": ("Shelly", "em_tp_12.png"), "admin_b": ("Matt", "em_tp_10.png"),
        "legend": "Kyogre", "legend_id": 382, "orb": "Blue Orb", "orb_item": "BLUE_ORB",
        "other_legend": "Groudon", "other_legend_id": 383, "other_orb": "Red Orb", "other_orb_item": "RED_ORB",
        "eon": "Latias", "eon_id": 380, "eon_stone": "LATIASITE", "other_eon": "Latios", "other_eon_id": 381,
        "leader_mega": 319,
        "crisis_weather": "RAIN", "goal": "expand the sea", "color": (40, 90, 210),
        "swap": {322: 318, 323: 319},
    },
}
NEUTRAL = {"team": "Team Magma/Aqua", "team_short": "Magma/Aqua", "leader": "Maxie/Archie",
           "legend": "Groudon/Kyogre", "other_legend": "Kyogre/Groudon", "orb": "Red/Blue Orb",
           "other_orb": "Blue/Red Orb", "eon": "Latios/Latias", "goal": "change the world"}
TOKENS = ("team", "team_short", "leader", "legend", "other_legend", "orb", "other_orb", "eon", "goal")

# The Hoenn starter each Mega Stone belongs to (Steven's gift on Route 120).
STARTER_STONES = {252: "SCEPTILITE", 255: "BLAZIKENITE", 258: "SWAMPERTITE"}
STARTER_LINES = {252: (252, 253, 254), 255: (255, 256, 257), 258: (258, 259, 260)}
# Sold by the stone collector on Route 114 once the Primal crisis is over (before the League): only the stones
# found nowhere else in Hoenn (Jordan, 11-06: one place for each). The others lie where Omega Ruby / Alpha
# Sapphire put them (dev/builders/place_hoenn_mega_stones.py); your own starter's comes from Steven. (No Audinite: Looker
# gives it at the Battle Frontier, 11-24.)
HOENN_MEGA_STONES = ["SCEPTILITE", "BLAZIKENITE", "SWAMPERTITE", "GENGARITE", "GARCHOMPITE",
                     "LUCARIONITE", "DIANCITE"]
# (Hoenn keeps to Omega Ruby / Alpha Sapphire's stones: Legends: Z-A's are only in Lumiose, Jordan 11-06)


def event(state, ev, lines, show):
    """Hoenn's own story steps, as story events {"world": "hoenn", ...} (G11 bundle 3):
    "eon_gift": the Eon Pokemon of this story joins you on Southern Island (Lv 30, ORAS's), with its Mega Stone, and
    Steven's Mega Bracelet - as the menu's MEET STEVEN gave them."""
    game = state.game
    story = game.story_manager
    v = info(story) or VERSIONS["OMEGA_RUBY"]
    if ev.get("eon_gift"):
        from src.world import story_events as _se
        from src.pokemon.forms import item_label
        lines.append(_se.gift_pokemon(game, v["eon_id"], 30))
        for item in (v["eon_stone"], "MEGA_BRACELET"):
            story.inventory[item] = story.inventory.get(item, 0) + 1
            lines.append(f"{game.player_name} received the {item_label(item).upper()}!")
        lines += ["Steven: With the Mega Bracelet, a Pokemon can Mega Evolve when its Mega Stone is in your Bag!",
                  "Press MEGA in battle - once per battle."]
        story.story_flags["got_mega_bracelet"] = True
    show(lines or ["..."])


def shop_stones(game):
    """The collector's stones: all but your own starter's (Steven gives you that one)."""
    own = starter_stone(game)
    return [s for s in HOENN_MEGA_STONES if s != own]

_PRISTINE = {}


def version(story):
    return story.story_flags.get("hoenn_version")


def info(story):
    return VERSIONS.get(version(story))


def words(story):
    """The version's names for a scene's lines (Jordan, 11-12: the maps' ORAS scenes): {team}, {leader}, {admin}...,
    and the other team's: {other_team}, {other_team_short}, {other_leader}, {other_admin}."""
    v = info(story)
    if not v:
        return dict(NEUTRAL, admin="Tabitha/Shelly", admin_b="Courtney/Matt", other_team="Team Aqua/Magma", other_team_short="Aqua/Magma",
                    other_leader="Archie/Maxie", other_admin="Shelly/Tabitha")
    o = VERSIONS["ALPHA_SAPPHIRE" if v["key"] == "OMEGA_RUBY" else "OMEGA_RUBY"]
    return dict({t: v[t] for t in TOKENS}, admin=v["admin_a"][0], admin_b=v["admin_b"][0], other_team=o["team"], other_team_short=o["team_short"],
                other_leader=o["leader"], other_admin=o["admin_a"][0])


def is_hoenn_area(key, area):
    return str(area.get("region") or "").upper() == "HOENN" or key.startswith("HOENN_")


def _fill(value, words):
    if isinstance(value, str):
        for t in TOKENS:
            value = value.replace("{" + t + "}", words[t])
        return value
    if isinstance(value, list):
        return [_fill(v, words) for v in value]
    if isinstance(value, dict):
        return {k: _fill(v, words) for k, v in value.items()}
    return value


def _villain(trainer, v):
    """Dress a villain trainer in the chosen team's colours."""
    role = (trainer.get("villain_by_version") or {}).get((v or {}).get("key")) or trainer.get("villain")
    if not role or not v:   # ("villain_by_version": a different role per version: the Space Center's Tabitha / Matt, 11-18)
        return trainer
    if role.startswith("other_"):   # (the OTHER version's team: the Magma Hideout after the title, Jordan 11-24 - Aqua's in
        v = VERSIONS["ALPHA_SAPPHIRE" if v["key"] == "OMEGA_RUBY" else "OMEGA_RUBY"]   # Omega Ruby, Magma's in Alpha Sapphire)
        role = role[len("other_"):]
    trainer.setdefault("spot_name", trainer.get("name"))  # (its own spot on a walking map is under the name the data gives it)
    if role == "grunt":
        trainer["name"] = f"{v['team']} Grunt"
        trainer["sprite"] = v["grunt_sprite"]
        trainer["class"] = v["grunt_class"]
    elif role in ("admin_a", "admin_b"):
        name, sprite = v[role]
        trainer["name"] = f"{v['team_short']} Admin {name}"
        trainer["sprite"] = sprite
        trainer["class"] = v["grunt_class"]
    elif role == "leader":
        trainer["name"] = f"{v['team_short']} Leader {v['leader']}"
        trainer["sprite"] = v["leader_sprite"]
        trainer["class"] = "ROCKET_LEADER"
        if trainer.get("leader_mega", True):
            trainer["mega"] = v["leader_mega"]
    if isinstance(trainer.get("team"), list):
        trainer["team"] = [v["swap"].get(p, p) if isinstance(p, int) else p for p in trainer["team"]]
    # ORAS gives each version's villain its own team ("team_by_version", "levels_by_version"),
    # e.g. Tabitha's Koffing and Numel against Shelly's Grimer and Carvanha at Mt. Chimney.
    if (trainer.get("team_by_version") or {}).get(v.get("key")):
        trainer["team"] = list(trainer["team_by_version"][v["key"]])
    if (trainer.get("levels_by_version") or {}).get(v.get("key")):
        trainer["levels"] = list(trainer["levels_by_version"][v["key"]])
    return trainer


def _version_area(key, area, v):
    for t in area.get("trainer_pool", []):
        _villain(t, v)
    events = area.get("on_enter_event")
    for ev in (events if isinstance(events, list) else [events] if events else []):
        if ev.get("trainer"):
            _villain(ev["trainer"], v)
    boss = area.get("area_boss") or {}
    if v and boss.get("legend") == "main":
        boss["id"], boss["name"] = v["legend_id"], v["legend"]
    for item in area.get("route_menu", []):
        b = item.get("boss") or {}
        if v and b.get("legend") == "other":
            b["id"], b["name"] = v["other_legend_id"], v["other_legend"]
        if v and b.get("legend") == "other_eon":
            b["id"], b["name"] = v["other_eon_id"], v["other_eon"]
    if v and area.get("crisis_weather_area"):
        area["weather"] = v["crisis_weather"]
    return area


def apply_version(game):
    """Rewrite the in-memory Hoenn data for the chosen version (idempotent)."""
    data = game.loader.area_data
    story = game.story_manager
    chosen = version(story)
    if data.get("_hoenn_applied") == (chosen or "NEUTRAL"):
        return
    key = id(data)
    if key not in _PRISTINE:
        sp = data.get("STORY_PROGRESSION", {})
        _PRISTINE[key] = {
            "areas": {k: copy.deepcopy(a) for k, a in sp.items() if is_hoenn_area(k, a)},
            "missions": [(i, copy.deepcopy(m)) for i, m in enumerate(data.get("JOURNAL_MISSIONS", []))
                         if str(m.get("id", "")).startswith("hoenn")],
            "text": {k: copy.deepcopy(t) for k, t in data.get("GAME_TEXT", {}).items() if k.startswith("hoenn")},
        }
    pristine = _PRISTINE[key]
    v = VERSIONS.get(chosen)
    words = {t: (v[t] if v else NEUTRAL[t]) for t in TOKENS}
    sp = data["STORY_PROGRESSION"]
    for k, area in pristine["areas"].items():
        sp[k] = _fill(_version_area(k, copy.deepcopy(area), v), words)
    for i, m in pristine["missions"]:
        data["JOURNAL_MISSIONS"][i] = _fill(copy.deepcopy(m), words)
    for k, t in pristine["text"].items():
        data["GAME_TEXT"][k] = _fill(copy.deepcopy(t), words)
    texts = getattr(game.assets, "game_text", None)
    if isinstance(texts, dict):
        for k, t in pristine["text"].items():
            texts[k] = data["GAME_TEXT"][k]
    data["_hoenn_applied"] = chosen or "NEUTRAL"


def needs_choice(story):
    return story.get_current_region() == "HOENN" and not version(story)


def primal_crisis(story):
    """Between Seafloor Cavern and the Cave of Origin the box legend's weather covers Hoenn."""
    f = story.story_flags
    return bool(f.get("seafloor_cavern_cleared") and not f.get("cave_of_origin_cleared"))


def starter_stone(game):
    """The Mega Stone for the player's Hoenn starter line (Sceptile, Blaziken or Swampert)."""
    story = game.story_manager
    owned = {p.id for p in story.player_team if p} | {p.id for p in story.pc_pokemon if p}
    for base, line in STARTER_LINES.items():
        if owned & set(line):
            return STARTER_STONES[base]
    return STARTER_STONES[252]

