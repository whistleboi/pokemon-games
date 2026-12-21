"""Live 3D (11-20, Jordan: Castelia's camera, "Live 3D camera"): a place's own Black 2 models drawn every frame from a
moving camera on the graphics card, as the DS does: the view tilts and swings as you walk (the avenue's rail cameras,
the streets' camera strips). PC only: it needs moderngl (an OpenGL 3.3 card); without it, or headless, the baked
picture stays (available() says which).

Scenes: assets/3d/unova/<zone>.npz (kanto_handoff/unova_map_tools/export3d.py): per texture its picture, its triangles'
corners (x, y up, z, in tiles from the zone's top-left, the walk grid's units) and its kind (0 ground, 1 building,
2 shadow sheet, 4 backdrop past a side street's edges: seen from inside only, never walked on, 5 scenery: the
world-map blocks round an outdoor place, drawn but never walked on). People are drawn into the same scene as upright sprites (billboards), so buildings hide them.

What the export leaves out, put back on loading (11-21): an atlas's unused space is a key colour (230, 57, 255), drawn
see-through; a light sheet (a lamp's glow, the piers' clouds: one pale colour on a see-through picture) is translucent on
the DS and its glow is a quarter circle mirrored into a whole one (its UVs run 0..2), so it is drawn mirrored, faint, after
everything solid (kind 3).
"""
import json
import math
import os
import time

import pygame

try:   # (numpy and moderngl are only on a PC set up for the live camera: without them, the baked pictures)
    import numpy as np
except ImportError:
    np = None

_CTX = {}
_SCENES = {}
_GROUPS = {}   # (G6 12-11: area key -> the scene keys used there, most recently used area last: _keep)
CHUNK = 1 << 20   # (12-18, streamed scenes: bytes onto the card a step at most)
KEEP_AREAS = 3   # (the scenes of this many areas stay loaded - the one you're in, rooms and all, and the two before it)


def _keep(game, key):
    """Note scene `key` as used in the current area, then let go of every scene only used by areas past the last
    KEEP_AREAS (G6 12-11: _SCENES kept every scene for the whole session, 0.25-1 GB each of Paldea's big maps: 5 GB after
    eight). A room's scene shares its map's area key, so going in and out of a door keeps both."""
    st = getattr(game, "story_manager", None)
    area = getattr(st, "current_area_key", None) if st is not None else None
    keys = _GROUPS.pop(area, None) or set()
    keys.add(key)
    _GROUPS[area] = keys   # (now the newest)
    while len(_GROUPS) > KEEP_AREAS:
        old = next(iter(_GROUPS))
        gone = _GROUPS.pop(old)
        still = set().union(*_GROUPS.values())
        for k in gone - still:
            sc = _SCENES.pop(k, None)
            if sc is not None:
                sc.release()
KEY = (230, 57, 255)   # (an atlas's unused space)
LIGHT_ALPHA = 0.42     # (a light sheet: the lamps' glow, the clouds)
PLAY_CAM = (58.0, 28.0, 30.0)   # (12-01: Hisui's camera B, facing north from high up - replaced 12-06, see THIRD)
CAM_CLEAR = 1.0   # (tiles the camera keeps above the ground under it)
INDOOR = {"pitch": 50.0, "dist": 7.0}   # (12-06, Galar's rooms: indoors the camera stands higher and looks down more -
#   the low outdoor camera saw past a room's walls into the black; no sky, play_cam(indoor=True))
THIRD = {"pitch": 24.0, "dist": 8.5, "lift": 1.3, "fov": 55.0, "ahead": 2.0, "far": 60.0}   # (12-06, Jordan, after playing Kalos and Hisui:
#   "the camera does not stay behind the player's back in a 3rd person ... if the camera needs to come down at a better angle and
#   move further back, that is ok" - with Legends Z-A's and Legends: Arceus's over-the-shoulder views as the picture. Every live
#   3D place: low behind your back, turned with you (src/world/third_cam.py), looking a little ahead of you; pulled in where a
#   wall or a hill stands between it and you (Scene.clip_eye). play_cam() below.)
YOU_ALPHA = 0.45       # (you, where something in front hides you: Scene.render's `you`, 11-22)
GAP = (26, 30, 38)     # (behind a SoulSilver scene outdoors: see Scene.render)
FEET_LEAD = 0.5        # (a figure's feet drawn this many tiles nearer than they stand, in SoulSilver's scenes: over the chair it sits on, 11-23)
GLASS = (118, 146, 176, 190)   # (a tower's window pane: Black 2 leaves it open, an inner model behind; 11-21)
ALLOW_HOLES = False    # (the checks: draw a scene with holes anyway, to try its camera)


SEE_THROUGH = set()   # (sprite pictures (cached ones) drawn see-through, after the solid ones: Hulbury Gym's water, Galar 12-09)


def see_through(surf):
    """Mark a sprite picture as see-through (its own alpha blended, not cut at half); returns it."""
    if surf is not None:
        SEE_THROUGH.add(surf)
    return surf

def _uset(prog, name, value):
    """A shader uniform, if the compiled program kept it."""
    try:
        prog[name].value = value
    except KeyError:
        pass


CLOUD_SHADOW = (24.0, (0.45, 0.25), 0.85)   # (tiles one picture covers, its drift in tiles a second (x, z), how dark - 12-07)
SKY_LOW = -15.0   # (degrees: the sky picture's bottom row - alola_rom_tools/smsky.py LOW)
_SKY_IDX = {}


_LIFTS = {}


def _lifted_index(path):
    """A scene folder's _lifted.json {scene: [[[x, y], height], ...]}, read once."""
    if path not in _LIFTS:
        try:
            import json
            with open(path, encoding="utf-8") as f:
                _LIFTS[path] = json.load(f)
        except (OSError, ValueError):
            _LIFTS[path] = {}
    return _LIFTS[path]


def _skip_index(path):
    """A folder's _skip.json, {scene file stem: {"part": [its triangles, [first, last], ...], "hide": [part or [part, row], ...]}}: triangles a
    scene holds that its game never shows, left out, and parts not drawn, or not from a row south (Paldea's tunnel-mouth fades, 12-13;
    kanto_handoff/paldea_rom_tools/fade_sheets.py). None there: nothing skipped."""
    key = ("skip", path)
    if key not in _SKY_IDX:
        import json
        try:
            with open(path, encoding="utf-8") as f:
                _SKY_IDX[key] = json.load(f)
        except (OSError, ValueError):
            _SKY_IDX[key] = {}
    return _SKY_IDX[key]


def _sky_index(path):
    """A scene folder's _sky.json (scene file stem -> sky picture), read once."""
    if path not in _SKY_IDX:
        import json
        _SKY_IDX[path] = json.load(open(path, encoding="utf-8"))
    return _SKY_IDX[path]


VERT = """
#version 330
uniform mat4 mvp;
uniform vec2 uvflow;   // (12-11, Paldea: a part's picture sliding along - Cascarrafa's falls; 0 for every other part)
uniform vec3 uvr0 = vec3(1.0, 0.0, 0.0);   // (12-14, Johto: a picture slid, turned or stretched by its own frame of the game's
uniform vec3 uvr1 = vec3(0.0, 1.0, 0.0);   //  animation - waterfalls, whirlpools, flags; the plain picture for every other part)
uniform mat3 jr = mat3(1.0);   // (12-14, Johto: a part its joints move - windmills, the yacht, the S.S. Aqua's engine - turned
uniform vec3 jt = vec3(0.0);   //  and moved by its own frame of the game's animation; still for every other part)
uniform vec4 far_eye = vec4(0.0);   // (12-16: the far land a little further from the eye (xyz) than it is (w, tiles): the scene's own wins)
uniform float w_lift;   // (12-15, Paldea: the sea drawn this much over 0, so it covers the ragged edge the beaches end in; 0 for the rest)
in vec3 pos;
in vec2 uv;
in vec3 dark;   // (a corner's own shading, as darkening: 0 where a scene has none - Kalos's 3d/kalos has it, 11-29)
out vec2 v_uv;
out vec3 v_dark;
out float v_y;
out vec2 v_wp;   // (where on the ground, tiles: a terrain part's layers repeat by it)
out float v_dist;   // (how far from the camera, tiles: the fog, 12-06)
void main() { vec3 p = jr * pos + jt; if (abs(p.y) < 0.02) p.y += w_lift; vec3 p0 = p; if (far_eye.w > 0.0) p += normalize(p - far_eye.xyz) * far_eye.w; gl_Position = mvp * vec4(p, 1.0); v_uv = vec2(dot(uvr0, vec3(uv, 1.0)), dot(uvr1, vec3(uv, 1.0))) + uvflow; v_y = p.y; v_dark = dark; v_wp = p0.xz; v_dist = gl_Position.w; }
"""
FRAG = """
#version 330
uniform sampler2D tex;
uniform int kind;
uniform vec3 tint;
uniform float alpha;
uniform int glass;
uniform int glowcol;   // (12-06, Kalos: a scene whose glows take their corners' colour - X tints its additive light pictures)
uniform int terrain;   // (12-01, Hisui: the ground painted from the game's own layers - see Scene._terrain_part)
uniform sampler2D splat_a;
uniform sampler2D splat_b;
uniform sampler2DArray layers;
uniform int nlayers;
uniform float reps[8];
uniform vec3 wofs;
in vec2 v_uv;
in vec3 v_dark;
in float v_y;
in vec2 v_wp;
in float v_dist;
uniform int fog_on;      // (12-06, Galar's Slumbering Weald: a map's fog - "fog3d" {"color", "near", "far"}; 2: far_land.py's haze;
uniform float fog_k;     //  3: a story's mist, cam["haze"], up to fog_k of it - night_tint.py, 12-17)
uniform vec3 fog_col;
uniform vec2 fog_range;
uniform int cut_on;      // (12-06, a building's near side cut away: Poco Path's lighthouse ladder - src/world/ladder_climb.py)
uniform vec4 cut_cn;     // (the middle x, z; the way to the camera x, z)
uniform vec2 cut_rl;     // (how far round the middle, tiles; the lowest height cut)
uniform int cshade_on;   // (12-07, Kalos: the cloud shadows drifting over the ground outdoors - the game's own picture, _cloud_shadow.png)
uniform sampler2D cshade;
uniform vec3 cshade_m;   // (its drift x, z (pictures) and how many tiles one picture covers)
uniform float cshade_k;  // (how dark: 1 = the picture's own grey)
uniform int leaf_on;     // (12-15, Paldea: leaves between the camera and you thin out around you - Scene's _leaf parts)
uniform vec3 leaf_eye;
uniform vec3 leaf_at;    // (you)
uniform int far_on;      // (12-16, Paldea: the land past the map - src/dungeon/far_land.py: 1 ground, 2 models (v_dark = shade, picture's number), 3 water)
uniform vec4 far_box;    // (the tiles splat_a spans then: white where the scene draws its own; w 0: nowhere)
uniform int water;       // (12-15, Paldea: the sea, lakes and rivers as Scarlet's water shader draws them - Scene._load_water)
uniform sampler2D w_rip;   // (its two ripple maps: rg, ba)
uniform sampler2D w_foam;  // (the shore's foam, the crests: 1 = none)
uniform sampler2D w_dep;   // (metres of water x 16)
uniform vec4 w_box;        // (the tiles the depth picture spans: x, z, w, d)
uniform vec3 w_deep;
uniform vec3 w_shal;
uniform vec3 w_eye;
uniform float w_t;         // (seconds)
uniform float w_clear;     // (12-17: how much of the bed shows through, straight down - the Crystal Pool; 0: none)
uniform int nb_on;         // (12-18, the seamless trial: a next map's scene drawn beside this one's - Scene.draw_beside)
uniform sampler2D nb_me;   // (where it covers: its far file's "own" tiles, over nb_me_box; w 0: everywhere)
uniform sampler2D nb_cur;  // (where the map you're on covers: not drawn there)
uniform vec4 nb_me_box;
uniform vec4 nb_cur_box;
out vec4 frag_out;
vec4 color;
void sea() {
    if (w_clear > 1.0) { color = vec4(0.0); return; }   // (its depth alone: only the nearest of two sheets shows)
    vec3 p = vec3(v_wp.x, v_y, v_wp.y);
    float fall = smoothstep(0.35, 0.8, 1.0 - abs(normalize(cross(dFdx(p), dFdy(p))).y));   // (a waterfall's face: the ripples run down it)
    vec2 m = v_wp * 2.0 + vec2(0.0, v_y * 2.0 + fall * w_t * 2.2);   // (metres)
    vec2 q = (v_wp - w_box.xy) / w_box.zw;
    float d = q == clamp(q, 0.0, 1.0) && !(far_on == 3 && v_uv.x > 0.5) ? texture(w_dep, q).r * 15.94 : 15.94;   // (past its depth picture, or a far river: deep)
    vec2 a = texture(w_rip, m / 11.0 + vec2(0.012, 0.021) * w_t).rg - 0.498;
    vec2 b = texture(w_rip, vec2(m.y, -m.x) / 6.3 + vec2(0.026, -0.015) * w_t).ba - 0.502;
    vec2 c = texture(w_rip, m / 47.0 + vec2(-0.004, 0.005) * w_t).rg - 0.498;
    float near = 1.0 / (1.0 + v_dist * 0.035);
    vec2 s = (a * 3.0 + b * 2.0) * near + c * 3.0;
    vec3 N = normalize(vec3(s.x, 1.0, s.y));
    vec3 V = normalize(w_eye - p);
    vec3 L = normalize(vec3(-0.35, 0.85, 0.4));
    vec3 body = mix(w_shal, w_deep, 1.0 - exp(-d / 2.2));
    body *= clamp(1.0 + (dot(N, L) - L.y) * 1.5, 0.6, 1.45);
    float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0);
    vec3 col = mix(body, vec3(0.80, 0.90, 0.97), fres * 0.6);
    col += vec3(1.0, 0.98, 0.90) * pow(max(dot(reflect(-V, N), L), 0.0), 70.0) * 0.45;
    float crest = 1.0 - texture(w_foam, m / 21.0 + vec2(0.006, 0.010) * w_t + s * 0.05).g;
    col = mix(col, vec3(1.0), crest * 0.35 * near);
    float lap = 0.28 + 0.16 * sin(w_t * 0.9 + (m.x + m.y) * 0.13 + c.x * 20.0);   // (the wave running up the shore, in metres of depth)
    float lace = 1.0 - 0.5 * (texture(w_foam, m / 9.0 + vec2(0.0, 0.012) * w_t + s * 0.06).r + texture(w_foam, vec2(m.x * 0.8 + m.y * 0.6, m.y * 0.8 - m.x * 0.6) / 14.3 + vec2(0.009, 0.0) * w_t + s * 0.06).r);   // (12-17: two sizes, turned: one alone repeats in rows)
    float off = smoothstep(8.0, 60.0, v_dist);
    lace = mix(lace, 1.0 - textureLod(w_foam, m / 9.0, 20.0).r, off);   // (12-17: far off its repeats line up in stripes: one even, thinner wash there)
    float edge = 1.0 - smoothstep(lap * 0.35, lap, d);
    float wash = 1.0 - smoothstep(lap, lap + 1.1, d);
    col = mix(col, vec3(0.97, 0.99, 1.0), clamp((edge * (0.18 + lace) * (1.0 - 0.65 * off) + wash * lace * (1.3 - 0.9 * off)) * (1.0 - fall), 0.0, 0.9));
    float streak = 1.0 - texture(w_foam, vec2((v_wp.x + v_wp.y) * 0.9, v_y * 0.16 + w_t * 0.5)).r;
    col = mix(col, vec3(0.95, 0.98, 1.0), fall * clamp(0.30 + streak * 1.4, 0.0, 0.92));
    color = vec4(col * tint, 1.0 - w_clear * (1.0 - fres) * (1.0 - clamp(edge + fall, 0.0, 1.0)));
}
void haze() {   // (one thin layer of a cloud bank: v_uv.x its height in the bank, -1 to 1 - Scene._load_mist)
    float thick = texture(w_dep, (v_wp - w_box.xy) / w_box.zw).r;
    vec2 m = v_wp * 2.0;
    float n = texture(w_rip, m / 97.0 + vec2(0.004, 0.002) * w_t).r * 0.6 + texture(w_rip, vec2(m.y, -m.x) / 41.0 + vec2(-0.006, 0.003) * w_t).r * 0.4;
    float top = thick * (0.15 + 1.5 * n) - 0.5 * (v_uv.x + 1.0);   // (billows: the bank stands higher where the puffs are)
    float a = clamp(top * 1.6, 0.0, 1.0) * 0.30 * smoothstep(1.0, 9.0, v_dist);
    a *= smoothstep(0.5, 6.0, abs(w_eye.y - v_y));   // (a layer seen edge-on showed as a line)
    if (a < 0.004) discard;
    vec3 col = mix(vec3(0.66, 0.74, 0.86), vec3(0.97, 0.98, 1.0), clamp(0.5 * (v_uv.x + 1.0) + 0.35 * n, 0.0, 1.0));
    color = vec4(col * tint, a);
}
void base() {
    if (water == 1) { sea(); return; }
    if (water == 2) { haze(); return; }
    if (terrain == 1) {   // (each layer's weight from the splat pictures, its picture repeating every reps[i] metres)
        vec4 a = texture(splat_a, v_uv);
        vec4 b = texture(splat_b, v_uv);
        float w[8] = float[8](a.r, a.g, a.b, a.a, b.r, b.g, b.b, b.a);
        vec2 m = v_wp * wofs.z + wofs.xy;
        vec3 col = vec3(0.0);
        float tw = 0.0;
        for (int i = 0; i < 8; i++) {
            if (i >= nlayers) break;
            col += w[i] * texture(layers, vec3(m / reps[i], float(i))).rgb;
            tw += w[i];
        }
        color = vec4(col / max(tw, 0.001) * (1.0 - v_dark) * tint, alpha);
        return;
    }
    if (far_on == 2) { color = vec4(texture(layers, vec3(v_uv, floor(v_dark.y + 0.5))).rgb * (1.0 - v_dark.x) * tint, 1.0); return; }
    vec4 c = texture(tex, v_uv);
    if (glass == 1) {   // (a tower's window panes, after everything solid: tinted, what's inside still showing)
        if (c.a < 0.05 || c.a > 0.95) discard;
        color = vec4(c.rgb * tint, c.a);
        return;
    }
    if (kind == 3 && c.a < 0.999) {   // (a glow with its own see-through level: SoulSilver's stage spotlights, 11-22)
        if (c.a < 0.02) discard;
        color = vec4(c.rgb * (glowcol == 1 ? 1.0 - v_dark : vec3(1.0)) * tint, c.a);
        return;
    }
    if (c.a < (kind < 2 ? 0.95 : 0.5)) discard;
    if (kind == 2) { color = vec4(0.0, 0.0, 0.0, 0.38); return; }   // (a shadow sheet: darkens what's under it)
    color = vec4(c.rgb * (1.0 - v_dark) * tint, alpha);
}
void main() {
    if (nb_on == 1) {
        if (nb_me_box.z > 0.0) {
            vec2 q = (v_wp - nb_me_box.xy) / nb_me_box.zw;
            if (q != clamp(q, 0.0, 1.0) || texture(nb_me, q).r < 0.5) discard;
        }
        if (nb_cur_box.z > 0.0) {
            vec2 q = (v_wp - nb_cur_box.xy) / nb_cur_box.zw;
            if (q == clamp(q, 0.0, 1.0) && texture(nb_cur, q).r > 0.5) discard;
        }
    }
    if (far_on > 0 && far_box.z > 0.0) {
        vec2 q = (v_wp - far_box.xy) / far_box.zw;
        if (q == clamp(q, 0.0, 1.0) && texture(splat_a, q).r > 0.5) discard;
    }
    if (leaf_on == 1) {
        vec3 to = leaf_at - leaf_eye, q = vec3(v_wp.x, v_y, v_wp.y) - leaf_eye;
        float far = length(to), along = dot(q, to) / max(far * far, 0.001);   // (0 the camera, 1 you)
        float off = length(q - along * to) / max(along * far, 0.3);             // (how far from the middle of the view)
        float keep = max(smoothstep(0.80, 0.95, along), smoothstep(0.30, 0.50, off));
        keep = min(keep, smoothstep(0.8, 2.6, length(q)));                      // (and leaves right in the camera's face)
        float dots = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(0.06711056, 0.00583715))));
        if (keep < 0.99 && keep <= dots) discard;
    }
    if (cut_on == 1) {
        vec2 d = v_wp - cut_cn.xy;
        if (length(d) < cut_rl.x && dot(d, cut_cn.zw) > 0.25 && v_y > cut_rl.y) discard;
    }
    base();
    if (cshade_on == 1 && kind != 2 && kind != 3) {   // (white = sunlit; X's picture is 240 grey at its brightest)
        float s = clamp(texture(cshade, v_wp / cshade_m.z + cshade_m.xy).r / 0.94, 0.0, 1.0);
        color = vec4(color.rgb * mix(1.0, s, cshade_k), color.a);
    }
    if (kind == 3) color.a *= smoothstep(2.0, 7.0, v_dist);   // (a lamp's glow right by the camera fades: 12-06, Seafolk)
    if (fog_on > 0) {
        float f = smoothstep(fog_range.x, fog_range.y, v_dist);
        if (fog_on == 3) f *= fog_k;
        if (fog_on == 2 && water == 0) f = 0.4 * (1.0 - exp(-f / 0.4));   // (12-17, the long view's haze: land keeps its shape against the sky, only the sea melts into it)
        color = vec4(mix(color.rgb, fog_col, f), color.a);
    }
    frag_out = color;
}
"""


def available(game=None):
    """True when the live camera can draw here (a real window and a card that does OpenGL 3.3)."""
    if np is None:
        return False
    if os.environ.get("SDL_VIDEODRIVER") == "dummy" and not getattr(game, "live3d_headless", False):
        return False
    return _context() is not None


MESA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "mesa")


def _mesa(moderngl):
    """Mesa's OpenGL from the game's own "mesa" folder (the portable copy, dev/tools/make_portable.py; Jordan 11-24): for a
    Windows PC whose driver can't do OpenGL 3.3. It draws on the graphics card through DirectX 12 where it can, else on
    the CPU (llvmpipe; GALLIUM_DRIVER=llvmpipe forces that). None when there is no such folder."""
    dll = os.path.join(MESA_DIR, "opengl32.dll")
    if os.name != "nt" or not os.path.exists(dll):
        return None
    os.environ["PATH"] = MESA_DIR + os.pathsep + os.environ.get("PATH", "")   # (its opengl32 loads libgallium_wgl beside it)
    return moderngl.create_standalone_context(libgl=dll)


def _context():
    if "ctx" not in _CTX:
        try:
            import moderngl
            ctx = None
            if os.environ.get("POKEMATH_MESA"):   # (test the portable copy's Mesa on a PC whose own driver works)
                ctx = _mesa(moderngl)
            if ctx is None:
                try:
                    ctx = moderngl.create_standalone_context()
                except Exception:   # (no X display: Linux's EGL)
                    try:
                        ctx = moderngl.create_standalone_context(backend="egl")
                    except Exception:   # (Windows with no OpenGL 3.3 driver: the bundled Mesa, if there)
                        ctx = _mesa(moderngl)
                        if ctx is None:
                            raise
            prog = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
            prog["splat_a"].value, prog["splat_b"].value, prog["layers"].value = 1, 2, 3   # (a terrain part's own units)
            prog["terrain"].value = 0
            _uset(prog, "cshade", 4)   # (the cloud shadows' own unit)
            _CTX["ctx"], _CTX["prog"], _CTX["mgl"] = ctx, prog, moderngl
        except Exception:
            _CTX["ctx"] = None
    return _CTX["ctx"]


# Where each game's scenes are (12-09, Jordan: one assets/3d/ folder, a folder per region): the scene "kind" (the
# picture prefix, "b2_ground/...") -> assets/3d/<region>/. Unova two years ago (Pokemon White) is unova_past.
REGION_3D = {"b2": "unova", "w1": "unova_past", "ss": "johto", "pt": "sinnoh", "xy": "kalos", "sm": "alola",
             "la": "hisui", "sw": "galar", "sv": "paldea", "or": "hoenn", "dc": "decolore"}   # (dc: the Decolore Islands, our own land from Ultra Moon's and X's pieces, 12-20)


def scene_dir(root, kind):
    """The folder of one game's 3D scenes: <assets>/3d/<region> (REGION_3D)."""
    return os.path.join(root or "assets", "3d", REGION_3D[kind])


_FLOORS = {}   # folder -> its _floors.npz, unpacked


def _floors(path):
    """(rail heights, walk grid heights) for a scene file: arrays [y, x] in tiles, nan = none; (None, None) where its region has
    no such file (only Unova's two do)."""
    d, name = os.path.split(path or "")
    if d not in _FLOORS:
        p = os.path.join(d, "_floors.npz")
        try:
            _FLOORS[d] = dict(np.load(p)) if os.path.isfile(p) else {}
        except Exception:
            _FLOORS[d] = {}
    z = name.split(".")[0].split("_")[0]
    return _FLOORS[d].get("r" + z), _FLOORS[d].get("f" + z)


def has_scene(game, zone, kind="b2"):
    """kind: "b2" Black 2's scenes (assets/3d/unova), "w1" Pokemon White's - Unova two years ago, the Memory Link (assets/3d/unova_past, 11-25)."""
    return os.path.exists(os.path.join(scene_dir(game.assets.assets_dir, kind), "%d.npz" % int(zone)))


def _water(rgba, verts, flat=True):
    """A ground piece that is the sea: every triangle flat, with a blue texture (11-21: Liberty Garden's sea sheet runs
    on under the whole island, 1.5 tiles below its grass, and the lowest-first height spread stood people on it, under
    the dock)."""
    ys = verts[:, 1].reshape(-1, 3)
    if len(ys) == 0 or flat and float((ys.max(1) - ys.min(1)).max()) > 0.05:   # (flat=False: a river running downhill too)
        return False
    px = rgba.reshape(-1, rgba.shape[-1])
    px = px[px[:, 3] > 0] if px.shape[1] > 3 else px
    if not len(px):
        return False
    r, g, b = (float(px[:, k].mean()) for k in range(3))
    return b > r + 40 and b > g + 10


def _flat(verts):
    """Every triangle level (_water's flat test)."""
    ys = verts[:, 1].reshape(-1, 3)
    return len(ys) > 0 and float((ys.max(1) - ys.min(1)).max()) <= 0.05


def is_water_sheet(rgba):
    """A part drawn in the Paldea export's water blue (64, 120, 160), plain or with its drawn ripples (svexport3d): shader
    water in Scarlet, so it takes the water pass where its scene folder has one (Scene._load_water, 12-15)."""
    if rgba.shape[0] > 64 or rgba.shape[1] > 64 or (rgba[..., 3] < 255).any():
        return False
    r, g, b = (float(rgba[..., k].mean()) for k in range(3))
    return abs(r - 66) < 10 and abs(g - 124) < 11 and abs(b - 165) < 12


MIST = 24     # (a cloud bank's layers)
WADE = 0.45   # (tiles: how deep you stand in a canal you can walk through - Cascarrafa's)
_WATER_PIC = {}   # (a scene folder's water pictures on the card, shared by its scenes)


class Scene:
    """One zone's models on the card."""

    def __init__(self, path, origin=None, stream=False):
        """stream (12-18, the seamless Paldea trial - src/world/seamless.py): built a little at a time by step(), so a
        neighbour's scene comes onto the card between frames; else all at once, as before."""
        self._stream = bool(stream)
        self._gen = self._build(path, origin)
        if not stream:
            for _ in self._gen:
                pass
            self._gen = None

    @property
    def ready(self):
        return self._gen is None

    def step(self, budget=0.006):
        """Build on for about budget seconds (a part at a time); True once the scene is whole."""
        if self._gen is None:
            return True
        end = time.perf_counter() + budget
        for v in self._gen:
            left = end - time.perf_counter()
            if left <= 0:
                return False
            if v is not None and not _pace_wait(v, left):   # (waiting on its worker: asleep till it's done, for what's left of the
                return False                          #  budget - spinning here held up the very work it waited on, and
                #                                        stopping at each wait made a scene's 700 small jobs 700 frames; 12-18)
        self._gen = None
        return True

    def _build(self, path, origin):
        ctx, prog, mgl = _context(), _CTX["prog"], _CTX["mgl"]
        _rd = {}   # (12-19: its parts worked out ahead and saved - ready_file(); {} when there's none, or it's out of date)
        _rp = ready_file(path)
        _tg = self.__dict__.get("_tag")
        if os.path.exists(_rp):   # (built at once too: arriving by Fly, a door)
            _two = _work(lambda: prefetch(path, light=True), True, _tg) if self._stream else None   # (its other files
            _ev = next(_two, None) if _two is not None else None                                    #  side by side with it)
            yield from _work(lambda: _rd.update(read_ready(path, origin, _rp)), self._stream, _tg)
            if _ev is not None:
                yield _ev
                yield from _two
        if self._stream and not _rd:   # (its files read and its pictures unpacked off the main thread - its parts' too, not ready)
            with _NPZ_LOCK:
                _NPZ.pop(path, None)   # (read without its parts just now, for a ready file that turned out out of date)
            yield from _work(lambda: prefetch(path), True, _tg)
        data = _npz(path)
        self.path = path
        self.zshift = None
        if origin == "grid":   # (a Johto room whose walk grid was moved to fit its baked picture: the export says how to put it
            origin = [float(v) for v in data["grid_at"]]   # back (jexport3d.room_shift): wz(), tile_of(); KeyError: not exported so)
            self.zshift = np.asarray(data["zshift"], "f4")
        ox, oz = (float(origin[0]), float(origin[1])) if origin else (0.0, 0.0)   # (a map that is a crop of its zone: Johto's, 11-21)
        if self.zshift is None and "at_fix" in data.files:   # (its maps' crop is rows off the game's own floor: jexport3d.at_fix,
            ox, oz = ox + float(data["at_fix"][0]), oz + float(data["at_fix"][1])   # Olivine Lighthouse 2F and 5F, 11-22)
        self.origin = (ox, oz)
        self.bdhc = data["bdhc"] if "bdhc" in data.files else None   # (SoulSilver's own floor heights per zone tile: surfaces())
        self.gap = self.bdhc is not None and os.path.basename(os.path.dirname(os.path.abspath(path))) in ("johto", "sinnoh")   # (the dark
        #  behind the DS's world-map blocks, not sky blue - SoulSilver's and Platinum's only: X, Moon, Legends and Galar carry
        #  heights too, but their outdoors shows the sky; 12-06, Galar's dark horizon)
        _sp = os.path.join(os.path.dirname(os.path.abspath(path)), "_sky.png")
        _sj = os.path.join(os.path.dirname(os.path.abspath(path)), "_sky.json")   # (a folder whose scenes have different skies:
        if os.path.exists(_sj):   # {scene file stem: picture} - Hisui's 3d/hisui, a sky per Legends: Arceus area, 12-07)
            _pick = _sky_index(_sj).get(os.path.splitext(os.path.basename(path))[0])
            _sp = os.path.join(os.path.dirname(_sj), _pick) if _pick else _sp
        self.sky_pic = _sp if os.path.exists(_sp) else None
        _gp = os.path.splitext(os.path.abspath(path))[0] + "_gap.png"
        self.gap_pic = _gp if os.path.exists(_gp) else None   # (12-07, sky batch: <ZONE>_gap.png beside a scene - the game's
        #  own flat backdrop for that one place, fixed to the screen as on the DS, drawn behind it in place of the plain
        #  clear (the dark gap, or a room's black): Platinum's Spear Pillar, its event's red-ring sky (sinnoh_map_tools/psky.py).
        #  None: as before. render(backdrop=False) and fog keep the plain clear)
        _cs = os.path.join(os.path.dirname(os.path.abspath(path)), "_cloud_shadow.png")
        self.shade_pic = _cs if os.path.exists(_cs) else None   # (12-07, Jordan: the cloud shadows the game drifts over the ground
        #  outdoors - Kalos's 3d/kalos: X's own "cloud" picture, kalos_map_tools/xsky.py; CLOUD_SHADOW says how)   # (12-07, Jordan: the game's own sky and clouds behind an outdoor
        #  scene - a panorama baked from the game's sky dome, wrapped round the camera: Alola's 3d/alola (alola_rom_tools/smsky.py))
        self.parts = []
        _skips = _skip_index(os.path.join(os.path.dirname(os.path.abspath(path)), "_skip.json")).get(os.path.splitext(os.path.basename(path))[0]) or {}
        _wp = os.path.join(os.path.dirname(os.path.abspath(path)), "water", os.path.basename(path))
        _wd = _npz(_wp) if os.path.exists(_wp) else None   # (12-15, Paldea: its water - _load_water)
        _mp = _wp[:-4] + ".mist.npz"
        _md = _npz(_mp) if os.path.exists(_mp) else None   # (Area Zero's cloud layer as haze: _load_mist, for its flat sheet)
        solid, cam_solid = [], []
        _leaves = os.path.basename(os.path.dirname(os.path.abspath(path))) in ("unova", "unova_past")
        _room_ = "indoor" in data.files and int(data["indoor"]) and os.path.basename(os.path.dirname(os.path.abspath(path))) == "hisui"
        lo, hi = np.full(3, 1e9, np.float32), np.full(3, -1e9, np.float32)
        made = []   # (each part worked out: (i, kind, rgba, verts, corner, wet, leaf, glass) - 12-18, on a worker thread when streamed)

        def prep():
            nonlocal lo, hi
            if _rd:
                made.extend(_rd["made"])
                lo, hi = _rd["lo"], _rd["hi"]
                for a_, v_ in _rd["lists"].items():
                    self.__dict__[a_] = v_
                return
            for i in sorted({k[1:] for k in data.files if k[:1] in ("v", "q") and k[1:].isdigit()}):
                verts, corner, rgba0 = _part(data, i)
                _cut = _skips.get(i)
                if _cut and _cut[0] * 3 == len(verts):   # (a count that doesn't fit: the scene was exported again since)
                    _keep_ = np.ones(_cut[0], bool)
                    for _a, _b in _cut[1:]:
                        _keep_[_a:_b + 1] = False
                    if not _keep_.any():
                        continue
                    _keep_ = _repeat(_keep_, 3)
                    corner = corner[_keep_] if corner is not None and len(corner) == len(verts) else corner
                    verts = verts[_keep_]
                pass   # (its ground layers: made on the card below)
                if ox or oz:
                    verts[:, 0] -= ox
                    verts[:, 2] -= oz
                lo, hi = np.minimum(lo, verts[:, :3].min(0)), np.maximum(hi, verts[:, :3].max(0))
                kind, rgba, verts = _fix(int(data["k" + i]), rgba0, verts, glaze=not _room_)
                if kind in (0, 1):
                    solid.append(verts[:, :3].reshape(-1, 3, 3))
                if kind in (0, 1, 5):   # (what the camera behind you keeps out of and stays above: ground, buildings, scenery -
                    cam_solid.append(verts[:, :3].reshape(-1, 3, 3))   # Galar's hills are scenery, 12-06)
                _wa = kind in (0, 5) and _water(rgba, verts, False)   # (blue: worked out once, 12-19 - flat or not below)
                if _wa:   # (12-17: any blue sheet, sloping or not - what you surf on: walk_heights)
                    self.__dict__.setdefault("_swim", []).append(verts[:, :3].reshape(-1, 3, 3))
                if _wa and _flat(verts):   # (the sea, a flat blue sheet: stood on only where there's nothing above it,
                    self.__dict__.setdefault("_water", []).append(verts[:, :3].reshape(-1, 3, 3))   # Liberty Garden's runs under the island)
                    # (kind 5 too, 12-02: Hisui's seas and lakes - a water mesh whose origin is off the map's crop was exported as
                    #  scenery, yet it lies under the map: you surf on its top, not on the bed under it)
                elif kind == 0 and not (_leaves and (rgba[..., 3] > 100).mean() < 0.05):   # (12-17: nearly all air, no floor: White
                    self.__dict__.setdefault("_kind0", []).append(verts[:, :3].reshape(-1, 3, 3))   # Forest's leaves in the light, 17 over its path)
                elif kind == 1:   # (stairs, pier ramps: walked on where there's no ground of the block's own)
                    self.__dict__.setdefault("_kind1", []).append(verts[:, :3].reshape(-1, 3, 3))
                _hide = next((h for h in _skips.get("hide") or () if i == (h[0] if isinstance(h, list) else h)), None)
                if _hide is not None:
                    _keep_ = _repeat(verts[:, 2].reshape(-1, 3).max(1) < (_hide[1] if isinstance(_hide, list) else -1e9), 3)
                    if not _keep_.any():
                        continue
                    corner = corner[_keep_] if corner is not None and len(corner) == len(verts) else corner
                    verts = np.ascontiguousarray(verts[_keep_])
                if _wd is not None and "drop" + i in _wd.files:   # (beige plates where the water's own model is drawn)
                    _keep_ = np.ones(len(verts) // 3, bool)
                    if _cut and _cut[0] != len(_keep_):   # (numbered before _skip.json took its faces out)
                        _all = np.zeros(_cut[0], bool)
                        _all[_wd["drop" + i]] = True
                        _left = np.ones(_cut[0], bool)
                        for _a, _b in _cut[1:]:
                            _left[_a:_b + 1] = False
                        _keep_ = ~_all[_left]
                    else:
                        _keep_[_wd["drop" + i]] = False
                    if not _keep_.any():
                        continue
                    _keep_ = _repeat(_keep_, 3)
                    corner = corner[_keep_] if corner is not None and len(corner) == len(verts) else corner
                    verts = np.ascontiguousarray(verts[_keep_])
                corner = (1.0 - np.clip(corner, 0, 1)).astype("f4") if corner is not None and len(corner) == len(verts) else None   # (as darkening)
                made.append((i, kind, rgba, verts, corner, kind in (0, 1, 5) and is_water_sheet(rgba),
                             kind in (1, 5) and os.path.basename(os.path.dirname(os.path.abspath(path))) == "paldea" and (rgba[..., 3] < 100).mean() > 0.05,
                             kind in (0, 1, 5) and (rgba[..., 3] == GLASS[3]).any()))
        yield from _work(prep, self._stream, self.__dict__.get("_tag"))
        _keep = list(made) if not _rd and bakes(path) else None   # (saved once built: write_ready)
        for i, kind, rgba, verts, corner, wet_, leaf_, glass_ in made:
            yield   # (stream: a part a step)
            terr = None
            if "tsa" + i in data.files:   # (streamed: a layer onto the card a step - 12-18, Hisui's ground took 0.1 s at once)
                box = {}
                for _ in self._terrain_steps(data, i, ox, oz, box):
                    if self._stream:
                        yield
                terr = box["out"]
            if self._stream and rgba.nbytes > CHUNK:   # (a big picture onto the card in bands, a band a step: no hitch)
                tex = ctx.texture((rgba.shape[1], rgba.shape[0]), 4)
                rows = max(1, CHUNK // (rgba.shape[1] * 4))
                for r0 in range(0, rgba.shape[0], rows):
                    yield
                    band = np.ascontiguousarray(rgba[r0:r0 + rows])
                    tex.write(band.tobytes(), viewport=(0, r0, rgba.shape[1], band.shape[0]))
            else:
                tex = ctx.texture((rgba.shape[1], rgba.shape[0]), 4, np.ascontiguousarray(rgba).tobytes())
            tex.filter = (mgl.NEAREST, mgl.NEAREST)
            tex.repeat_x = tex.repeat_y = True
            _b = []
            yield from _buffer(ctx, verts, self._stream, _b)   # (so too a big mesh)
            bufs = [(_b[0], "3f 2f", "pos", "uv")]
            if corner is not None:   # (a corner's colour: Kalos's 3d/kalos, X's vertex colours, 11-29)
                yield from _buffer(ctx, corner, self._stream, _b)
                bufs.append((_b[1], "3f", "dark"))
            if self._stream:
                yield
            vao = ctx.vertex_array(prog, bufs)
            self.__dict__.setdefault("_gl", []).extend([vao, tex] + [b_[0] for b_ in bufs])   # (release(): the card's copies freed)
            if terr is not None:
                self.__dict__.setdefault("_terr", {})[id(vao)] = terr
            self.parts.append((kind, tex, vao))
            if wet_:
                self.__dict__.setdefault("_wet", set()).add(id(vao))
            if leaf_:
                self.__dict__.setdefault("_leaf", set()).add(id(vao))   # (cut-out pictures: leaves, grass, rails)
            if "f" + i in data.files:   # (12-11: a part whose picture slides, pictures a second - a waterfall's sheet)
                self.__dict__.setdefault("_flow", {})[id(vao)] = tuple(float(v) for v in data["f" + i])
            if "ta" + i in data.files or "tp" + i in data.files or "tm" + i in data.files:   # (12-14, Johto: a prop moving by itself, frame by frame at the
                self._anim_part(ctx, mgl, data, i, vao)          #  game's 30 a second - jexport3d / j_anims)
            if glass_:
                self.__dict__.setdefault("_glass", []).append((tex, vao))
        made = None

        def solids():
            if _rd:
                self._flat, self._solid3, self._solid_box = _rd["flat"], _rd["solid3"], _rd["box"]
                if _rd["grid"] is not None:
                    self._solid_grid = _rd["grid"]
                return
            self._flat = np.concatenate(solid)[:, :, [0, 2]] if solid else np.zeros((0, 3, 2), "f4")
            self._solid3 = np.concatenate(cam_solid).astype("f8") if cam_solid else np.zeros((0, 3, 3))   # (clip_eye: the camera kept out of walls)
            self._solid_box = (self._solid3.min(1), self._solid3.max(1))   # (seen from above: for covers())
            if self._stream and len(self._solid3):   # (the camera's wall grid too, off the main thread)
                self._make_solid_grid()
        yield from _work(solids, self._stream, self.__dict__.get("_tag"))
        if _keep is not None:   # (worked out from the scene file: saved for next time - at the end, its far land's plan too)
            _lists = {a_: self.__dict__[a_] for a_ in READY_LISTS if a_ in self.__dict__}
            _keep = (path, origin, _rp, _keep, lo, hi, _lists, self._flat, self._solid3, self._solid_box,
                     self.__dict__.get("_solid_grid"))
        yield
        self._load_water(ctx, mgl, prog, ox, oz, _wd)
        if _md is not None:
            self._load_mist(ctx, mgl, prog, ox, oz, _md)
        self.parts.sort(key=lambda p: (p[0] == 2) + 2 * (p[0] == 3))   # (shadow sheets after the solid, light sheets last)
        self._covers = {}
        self._pre = {k: data[k] for k in ("pre_hit", "pre_wh", "pre_low") if k in data.files}   # (12-07, Paldea: the arrival
        #  work stored at export - svexport3d.prebake; holes() and walk_heights() use it when asked exactly what was stored)
        self.lo, self.hi = lo, hi
        self.cam = np.array(data["cam"], "f4") if "cam" in data.files else None   # (export3d.camera: Black 2's camera here)
        self.cam_areas = ()
        _gc = game_cams().get(os.path.basename(os.path.dirname(os.path.abspath(path))))
        if _gc and self.cam is not None:   # (12-17: the game's own camera read from the game file - assets/data/game_cameras.json:
            self.cam = np.array(_gc["cam"], "f4")   #  Pokemon X's base view, and this map's own camera areas over it)
            self.cam_areas = tuple(tuple(a) for a in (_gc.get("areas") or {}).get(os.path.splitext(os.path.basename(path))[0], ()))
        self.raised = data["raise"] if "raise" in data.files else None   # (jexport3d.raise_grid)
        self.far_walls = "far_from" in data.files   # (scenery far past the map: Area Zero's crater, paldea_rom_tools/crater_far.py)
        self.clip = [float(v) for v in data["clip"]] if "clip" in data.files else None   # (the game's own near and far cut, tiles)
        self.indoor = bool(int(data["indoor"])) if "indoor" in data.files else False   # (a room: black round it, 11-21)
        self.third = THIRD_SS if self.gap and not self.indoor and os.path.basename(os.path.dirname(os.path.abspath(path))) == "johto" else None
        #  (outdoors in Johto: the camera's (pitch, distance) instead of THIRD's, and it drops lower when something's behind
        #  you, as in Kalos and Alola - 12-07)
        self.glow_col = int(data["glow_col"]) if "glow_col" in data.files else 0   # (12-06: its glows tinted by their corners - Kalos)
        self.fbo = None
        self._sprites = {}
        self.far = None
        if not self.indoor:   # (12-16: the rest of the land behind this map, where the folder has it - Paldea's mainland)
            from src.dungeon import far_land
            yield
            _L = far_land.land_for(self, ctx, mgl, prog)
            if _L is not None:   # (worked out off the main thread when streamed; onto the card here)
                _fp = {"p": _rd.get("far")} if _rd.get("far") is not None else {}
                if not _fp:
                    yield from _work(lambda: _fp.update(p=far_land.plan(self, _L, ox, oz)), self._stream, self.__dict__.get("_tag"))
                yield
                far_land.upload(self, ctx, mgl, prog, ox, oz, _fp["p"])
                if _keep is not None:
                    _keep = _keep + (_fp["p"],)
        if _keep is not None:   # (on a scene worker: write_ready)
            _submit(lambda a=_keep: write_ready(*a), None)

    def _load_water(self, ctx, mgl, prog, ox, oz, data):
        """(12-15, Paldea's looks) The scene's water drawn as Scarlet's shader draws it: its ripple and foam pictures sliding
        by, coloured by the depth under it, foam where it meets the shore - from <folder>/water/ (kanto_handoff
        paldea_rom_tools/water_dress.py). Its "quads" carry the sheet on under the shore and out to the horizon: drawn only,
        never walked on or looked up. A folder with none keeps its plain water."""
        folder = os.path.join(os.path.dirname(os.path.abspath(self.path)), "water")
        if data is None:
            self._wet = None
            return
        import io

        def picture(src, n, linear=True, repeat=True, mip=True):
            im = pygame.image.load(src, "x.png")
            raw = pygame.image.tobytes(im, "RGBA")
            raw = raw if n == 4 else np.frombuffer(raw, np.uint8)[::4].tobytes()
            t = ctx.texture(im.get_size(), n, raw, alignment=1)
            if mip:
                t.build_mipmaps()
            t.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR) if mip else (mgl.LINEAR, mgl.LINEAR)
            t.repeat_x = t.repeat_y = repeat
            return t
        if folder not in _WATER_PIC:
            _WATER_PIC[folder] = tuple(picture(open(os.path.join(folder, f), "rb"), 4) for f in ("_ripple.png", "_foam.png"))
        dep = picture(io.BytesIO(data["depth"].tobytes()), 1, repeat=False, mip=False)
        box = [float(v) for v in data["box"]]
        self._sea = {"dep": dep, "pics": _WATER_PIC[folder], "box": (box[0] - ox, box[1] - oz, box[2], box[3]),
                     "lift": float(data["lift"]) if "lift" in data.files else 0.0, "clear": float(data["clear"]) if "clear" in data.files else 0.0, "deep": tuple(float(v) / 255 for v in data["deep"]), "shal": tuple(float(v) / 255 for v in data["shallow"])}
        self.__dict__.setdefault("_gl", []).append(dep)
        self._wet_h = {(int(x), int(y)): float(h) for x, y, h in data["wet"]} if "wet" in data.files else {}   # (a river's top, tiles)
        q, own = data["quads"], data["tris"] if "tris" in data.files else np.zeros((0, 3, 3), "f4")
        if len(q) or len(own):   # (tris: Kitakami's and the Terarium's rivers and falls, models of their own)
            xa, za, xb, zb, y = (q[:, k] for k in range(5))
            xa, xb, za, zb = xa - ox, xb - ox, za - oz, zb - oz
            o = np.zeros_like(y)
            v = np.stack([np.stack(c, -1) for c in ((xa, y, za, o, o), (xa, y, zb, o, o), (xb, y, za, o, o),
                                                    (xb, y, za, o, o), (xa, y, zb, o, o), (xb, y, zb, o, o))], 1).reshape(-1, 5)
            v = np.concatenate([v, np.concatenate([own.reshape(-1, 3) - (ox, 0, oz), np.zeros((len(own) * 3, 2))], 1)])
            vbo = ctx.buffer(np.ascontiguousarray(v, "f4").tobytes())
            vao = ctx.vertex_array(prog, [(vbo, "3f 2f", "pos", "uv")])
            tex = ctx.texture((1, 1), 4, bytes((64, 120, 160, 255)))
            self._gl.extend([vao, tex, vbo])
            self.parts.append((0, tex, vao))
            self.__dict__.setdefault("_wet", set()).add(id(vao))

    def _load_mist(self, ctx, mgl, prog, ox, oz, data):
        """(12-15, Area Zero) A cloud bank drawn as MIST thin layers of Scarlet's cloud puff, so a cliff fades into it and you
        never see a hard white sheet: paldea_rom_tools/zero_mist.py. The scene's light parts (the flat sheet) are left out."""
        import io
        self.parts = [p for p in self.parts if p[0] != 3]
        pics = []
        for k in ("mist", "puff"):
            im = pygame.image.load(io.BytesIO(data[k].tobytes()), "x.png")
            t = ctx.texture(im.get_size(), 1, np.frombuffer(pygame.image.tobytes(im, "RGBA"), np.uint8)[::4].tobytes(), alignment=1)
            if k == "puff":
                t.build_mipmaps()
                t.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
            t.repeat_x = t.repeat_y = k == "puff"
            pics.append(t)
        x, z, w, d = (float(v) for v in data["box"])
        x, z, y, half = x - ox, z - oz, float(data["y"]), float(data["half"])
        hs = np.linspace(-1.0, 1.0, MIST)

        def vao(order):
            v = [c for h in order for c in ((x, y + h * half, z, h, 0), (x, y + h * half, z + d, h, 0), (x + w, y + h * half, z, h, 0),
                                            (x + w, y + h * half, z, h, 0), (x, y + h * half, z + d, h, 0), (x + w, y + h * half, z + d, h, 0))]
            b = ctx.buffer(np.array(v, "f4").tobytes())
            self.__dict__.setdefault("_gl", []).append(b)
            return ctx.vertex_array(prog, [(b, "3f 2f", "pos", "uv")])
        self._mist = {"pics": pics, "box": (x, z, w, d), "y": y, "up": vao(hs), "down": vao(hs[::-1])}
        self._gl.extend(pics + [self._mist["up"], self._mist["down"]])

    def _draw_mist(self, ctx, prog, cam, night):
        m = self._mist
        m["pics"][0].use(7)
        m["pics"][1].use(5)
        _uset(prog, "w_dep", 7)
        _uset(prog, "w_rip", 5)
        _uset(prog, "w_box", m["box"])
        _uset(prog, "w_eye", tuple(float(v) for v in cam["eye"]))
        _uset(prog, "w_t", (float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0) % 3600.0)
        prog["tint"].value = tuple(float(k) for k in night) if night else (1.0, 1.0, 1.0)
        prog["kind"].value = 1
        _uset(prog, "water", 2)
        ctx.depth_mask = False
        m["up" if float(cam["eye"][1]) >= m["y"] else "down"].render()   # (the furthest layer first)
        ctx.depth_mask = True
        _uset(prog, "water", 0)

    def _water_on(self, prog, cam):
        s = self._sea
        for unit, t in ((5, s["pics"][0]), (6, s["pics"][1]), (7, s["dep"])):
            t.use(unit)
        _uset(prog, "w_rip", 5)
        _uset(prog, "w_foam", 6)
        _uset(prog, "w_dep", 7)
        _uset(prog, "w_box", s["box"])
        _uset(prog, "w_deep", s["deep"])
        _uset(prog, "w_shal", s["shal"])
        _uset(prog, "w_eye", tuple(float(v) for v in cam["eye"]))
        _uset(prog, "w_t", (float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0) % 3600.0)

    CELL = 4.0

    def ground_under(self, x, z, below=None):
        """The highest upward-facing surface of the ground, buildings or scenery under (x, z) (tiles), or None; with below,
        the highest at or under that height (12-06, Galar's Slumbering Weald: not the treetops over a forest path)."""
        T = self.__dict__.get("_solid3")
        if T is None or not len(T):
            return None
        near = self._solid_near(np.array((x, 0.0, z)), np.array((x, 0.0, z)))
        if not len(near):
            return None
        b0, b1 = self._solid_box   # (only the triangles whose box holds the point: a Galar cell has tens of thousands -
        e = 1e-3
        near = near[(b0[near, 0] <= x + e) & (b1[near, 0] >= x - e) & (b0[near, 2] <= z + e) & (b1[near, 2] >= z - e)]   # 12-18 "cut pauses")
        if not len(near):
            return None
        P = T[near]
        a, b, c = P[:, 0], P[:, 1], P[:, 2]
        n = np.cross(b - a, c - a)
        up = np.abs(n[:, 1]) > 0.35 * np.maximum(1e-9, np.linalg.norm(n, axis=1))
        d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
        ok = up & (np.abs(d) > 1e-9)
        d = np.where(ok, d, 1.0)
        u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / d
        v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / d
        w = 1 - u - v
        hit = ok & (u >= -1e-4) & (v >= -1e-4) & (w >= -1e-4)
        ys = (u * a[:, 1] + v * b[:, 1] + w * c[:, 1])
        if below is not None:
            hit &= ys <= below
        if not hit.any():
            return None
        return float(ys[hit].max())

    def _solid_near(self, lo, hi):
        """Indices of the solid triangles whose box meets the cells of the box (lo, hi) (x, z only)."""
        grid = self.__dict__.get("_solid_grid")
        if grid is None:
            grid = self._make_solid_grid()
        out = [grid[(cx, cz)] for cx in range(int(np.floor(lo[0] / self.CELL)), int(np.floor(hi[0] / self.CELL)) + 1)
               for cz in range(int(np.floor(lo[2] / self.CELL)), int(np.floor(hi[2] / self.CELL)) + 1) if (cx, cz) in grid]
        if len(out) == 1:   # (one cell, its own list has no twice-listed triangle: no sort - 12-18, Galar's cells hold
            return out[0]   #  tens of thousands; ground_under asks a point, 50 ms each the camera looked)
        return np.unique(np.concatenate(out)) if out else np.zeros(0, int)

    def _make_solid_grid(self):
        """_solid_near's grid, built once (12-18: on the worker thread when the scene is streamed in)."""
        if True:
            grid = {}
            b0, b1 = self._solid_box
            c0 = np.floor(b0[:, [0, 2]] / self.CELL).astype(int)
            c1 = np.floor(b1[:, [0, 2]] / self.CELL).astype(int)
            one = np.all(c0 == c1, 1)   # (12-07: most triangles sit in one cell - grouped at once; Paldea's whole areas hold
            ids = np.nonzero(one)[0]    #  two million, seconds tile by tile)
            if len(ids):
                order = np.lexsort((c0[ids, 1], c0[ids, 0]))
                ks, ids = c0[ids][order], ids[order]
                cut = np.nonzero(np.any(np.diff(ks, axis=0) != 0, axis=1))[0] + 1
                for k, part in zip(ks[np.r_[0, cut]], np.split(ids, cut)):
                    grid[(int(k[0]), int(k[1]))] = part
            sp = np.nonzero(~one)[0]   # (the spanning ones: every cell each covers, all at once - 12-19, one by one in
            if len(sp):                #  Python it was most of a second on Galar's and Paldea's big scenes)
                nx = c1[sp, 0] - c0[sp, 0] + 1
                nz = c1[sp, 1] - c0[sp, 1] + 1
                cnt = nx * nz
                tri = _repeat(sp, cnt)
                j = np.arange(int(cnt.sum())) - _repeat(np.cumsum(cnt) - cnt, cnt)   # (each cell's number within its triangle)
                nzr = _repeat(nz, cnt)
                cx = _repeat(c0[sp, 0], cnt) + j // nzr
                cz = _repeat(c0[sp, 1], cnt) + j % nzr
                order = np.lexsort((tri, cz, cx))
                cx, cz, tri = cx[order], cz[order], tri[order]
                cut = np.nonzero((np.diff(cx) != 0) | (np.diff(cz) != 0))[0] + 1
                starts = np.r_[0, cut]
                for x_, z_, v in zip(cx[starts].tolist(), cz[starts].tolist(), np.split(tri, cut)):
                    k = (x_, z_)
                    grid[k] = np.concatenate([grid[k], v]) if k in grid else v
            grid = {k: np.asarray(v, int) for k, v in grid.items()}
            self._solid_grid = grid
        return grid

    def clip_eye(self, target, eye, margin=0.35):
        """eye, brought in toward target where the scene's walls, hills or buildings stand between them: the camera
        never sees you through a wall (12-06, the camera behind you). target, eye: (x, y, z) tiles."""
        T = self.__dict__.get("_solid3")
        if T is None or not len(T):
            return eye
        o = np.array(target, "f8"); d = np.array(eye, "f8") - o
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return eye
        lo, hi = np.minimum(o, o + d) - 0.5, np.maximum(o, o + d) + 0.5
        near = self._solid_near(lo, hi)   # (only the triangles near the line: a grid of 4-tile cells, built once)
        if not len(near):
            return eye
        box = self.__dict__.get("_solid_box")
        near = near[np.all(box[1][near] >= lo, 1) & np.all(box[0][near] <= hi, 1)]
        if not len(near):
            return eye
        P = T[near]
        P0, E1, E2 = P[:, 0], P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
        p = np.cross(d, E2)
        det = (E1 * p).sum(1)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        sv = o - P0
        u = (sv * p).sum(1) * inv
        q = np.cross(sv, E1)
        v = (q * d).sum(1) * inv
        tt = (q * E2).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 0.05) & (tt < 1.0)
        if not hit.any():
            return eye
        k = max(0.12, float(tt[hit].min()) - margin / L)
        return tuple(float(x) for x in o + d * k)

    def _uncovered(self, cam, size=(160, 120)):
        """Where the camera cam sees past the scene - its edge, or a hole in it - in a small test picture: (dx, dy) of the
        offending pixels from the middle (screen right, screen down), [] when the view is whole."""
        img = self.render(size, cam, backdrop=False)   # (the flat sky colour: past the scene shows as that, not the clouds)
        a = pygame.surfarray.pixels3d(img)
        sky = (0, 0, 0) if self.indoor else GAP if self.gap else (150, 190, 235)
        bad = np.argwhere((a[:, :, 0] == sky[0]) & (a[:, :, 1] == sky[1]) & (a[:, :, 2] == sky[2]))
        del a
        if not len(bad):   # (12-02: even a pixel - Solaceon's north-west corner showed one sliver)
            return []
        return [(float(x) - size[0] / 2, float(y) - size[1] / 2) for x, y in bad[:: max(1, len(bad) // 200)]]

    def edge_shift(self, px, py, pz):
        """(dx, dz): how far to move the camera's aim off (px, pz) so its view of an outdoor place never shows past the
        scene - its edge, or a hole in it - as sky or the dark (12-01, the hub: Johto's Silver League showed the dark
        through a gap in its north cliff under Hisui's higher camera). Found by test pictures (_uncovered), per tile
        (cached), blended between tiles."""
        if self.indoor:
            return 0.0, 0.0
        cache = self.__dict__.setdefault("_eshift", {})

        def at(tx, tz):
            key = (tx, tz, round(py))
            if key not in cache:
                cx, cz = tx + 0.5, tz + 0.5
                best, sx, sz = None, 0.0, 0.0
                for _ in range(16):   # (half a tile at a time, away from what shows past it, up to 8 tiles; the camera faces
                    bad = self._uncovered(play_cam(cx + sx, py, cz + sz))   # north: screen right is east, screen down south)
                    if best is None or len(bad) < best[0]:
                        best = (len(bad), sx, sz)
                    if not bad:
                        break
                    mx = sum(b[0] for b in bad) / len(bad)
                    mz = sum(b[1] for b in bad) / len(bad)
                    n = math.hypot(mx, mz) or 1.0
                    sx, sz = sx - 0.5 * mx / n, sz - 0.5 * mz / n
                cache[key] = (best[1], best[2])
            return cache[key]
        x0, z0 = int(math.floor(px - 0.5)), int(math.floor(pz - 0.5))
        ax, az = px - 0.5 - x0, pz - 0.5 - z0
        c = [[at(x0 + i, z0 + j) for i in (0, 1)] for j in (0, 1)]
        dx = (c[0][0][0] * (1 - ax) + c[0][1][0] * ax) * (1 - az) + (c[1][0][0] * (1 - ax) + c[1][1][0] * ax) * az
        dz = (c[0][0][1] * (1 - ax) + c[0][1][1] * ax) * (1 - az) + (c[1][0][1] * (1 - ax) + c[1][1][1] * ax) * az
        return dx, dz

    def _terrain_part(self, data, i, ox, oz):
        box = {}
        for _ in self._terrain_steps(data, i, ox, oz, box):
            pass
        return box["out"]

    def _terrain_steps(self, data, i, ox, oz, box):
        """_terrain_part a piece at a time (a generator; its answer in box["out"])."""
        """A terrain part (12-01, Hisui's ground): its splat weights (tsa / tsb: PNG, 8 layers' weights in RGBA + RGBA over
        the part's own UV square), its layers' pictures (tl<i>_<k>: JPEG, one a layer, made a mip-mapped array) and how
        often each repeats (tr<i>, metres), and where the part's tiles sit in the world (to<i>: x, z metres of tile 0,
        metres a tile). Drawn by the shader's terrain branch, so the ground keeps the game's own detail up close."""
        ctx, mgl = _context(), _CTX["mgl"]
        out = {}
        for key, unit in (("tsa", 1), ("tsb", 2)):
            sp = _picture(data[key + i])
            t = ctx.texture((sp.shape[1], sp.shape[0]), 4, np.ascontiguousarray(sp).tobytes())
            t.filter = (mgl.LINEAR, mgl.LINEAR)
            t.repeat_x = t.repeat_y = False
            out[unit] = t
            yield
        n = 0
        pics = []
        while ("tl%s_%d" % (i, n)) in data.files and n < 8:
            pics.append(_picture(data["tl%s_%d" % (i, n)])[..., :3])
            n += 1
        w, h = pics[0].shape[1], pics[0].shape[0]
        arr = ctx.texture_array((w, h, n), 3)
        for k, p in enumerate(pics):
            yield
            arr.write(np.ascontiguousarray(p[:h, :w]).tobytes(), viewport=(0, 0, k, w, h, 1))
        yield
        arr.build_mipmaps()
        arr.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
        arr.repeat_x = arr.repeat_y = True
        out[3] = arr
        reps = np.ones(8, "f4")
        reps[:n] = np.asarray(data["tr" + i], "f4")[:n]
        to = np.asarray(data["to" + i], "f4")
        out["reps"], out["n"] = reps.tobytes(), n
        out["wofs"] = (float(to[0] + ox * to[2]), float(to[1] + oz * to[2]), float(to[2]))
        box["out"] = out

    def wz(self, fx, fy):
        """Where grid position (fx, fy) stands in the scene, north-south (tiles): fy itself, but in a room whose walk grid
        was moved for its baked picture (zshift: a raised back floor drawn rows higher) the real spot, blended mid-step."""
        Z = self.zshift
        if Z is None:
            return fy
        H, W = Z.shape
        x0, y0 = int(math.floor(fx)), int(math.floor(fy))
        ax, ay = fx - x0, fy - y0
        g = lambda i, j: float(Z[min(H - 1, max(0, j)), min(W - 1, max(0, i))])
        return fy + (g(x0, y0) * (1 - ax) + g(x0 + 1, y0) * ax) * (1 - ay) + (g(x0, y0 + 1) * (1 - ax) + g(x0 + 1, y0 + 1) * ax) * ay

    def tile_of(self, wx, wz, near=None):
        """The grid tile shown at scene spot (wx, wz): wz()'s way back (of two levels there, the one on `near`'s level)."""
        x, y = int(wx // 1), int(wz // 1)
        Z = self.zshift
        if Z is None or not (0 <= x < Z.shape[1]):
            return x, y
        fits = [j for j in range(Z.shape[0]) if int(round(j + float(Z[j, x]))) == y]
        if not fits:
            return x, y
        lv = float(Z[min(Z.shape[0] - 1, max(0, near[1])), min(Z.shape[1] - 1, max(0, near[0]))]) if near else 0.0
        return x, min(fits, key=lambda j: abs(float(Z[j, x]) - lv))

    def stacked(self, x, y):
        """True where the game has two floors on tile (x, y), a level or more apart: a walkway over an arch, a path behind a
        waterfall. Our walk grid has one tile for both, so such a tile is where levels cross, never a drop's edge."""
        if self.bdhc is None:
            return False
        zx, zy = int(x + self.origin[0]), int(round(self.wz(x, y) + self.origin[1]))
        if not (0 <= zy < self.bdhc.shape[0] and 0 <= zx < self.bdhc.shape[1]):
            return False
        vs = [float(v) for v in self.bdhc[zy, zx] if v == v]
        return len(vs) > 1 and max(vs) - min(vs) >= 1.0

    def ground_at(self, x, y, near=None):
        """The scene's ground (kind 0) under tile (x, y)'s middle, in tiles, or None (cached per tile): of the surfaces
        there, the one nearest `near` (the place's own height map: the street, not an awning or a planter over it, 11-21),
        else the highest; with no ground, a building model's lowest surface (stairs, a ramp)."""
        cache = self.__dict__.setdefault("_ground", {})
        key = (x, y, None if near is None else round(near, 1))
        if key not in cache:
            pick = max if near is None else (lambda ys: ys[np.argmin(np.abs(ys - near))])
            cache[key] = self._top(x, y, "_kind0", pick)
            if cache[key] is None:   # (the open sea)
                cache[key] = self._top(x, y, "_water", pick)
            if cache[key] is None:
                cache[key] = self._top(x, y, "_kind1", min)
        return cache[key]

    def _top(self, x, y, which, pick):
        T = self.__dict__.get(which + "_tris")
        if T is None:
            T = np.concatenate(getattr(self, which)) if getattr(self, which, None) else np.zeros((0, 3, 3), "f4")
            if len(T):   # (only what you could stand on: a cliff's or a kerb's face, seen from above a thin sliver, caught a
                n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])   # tile's middle and stood Route 20's terrace feet
                T = T[np.abs(n[:, 1]) > 0.35 * np.maximum(1e-9, np.linalg.norm(n, axis=1))]   # halfway up the cliff, 11-21)
            self.__dict__[which + "_tris"] = T
        if True:
            p = np.array([x + 0.5, y + 0.5], "f4")
            a, b, c = T[:, 0, [0, 2]], T[:, 1, [0, 2]], T[:, 2, [0, 2]]
            v0, v1, v2 = c - a, b - a, p - a
            d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
            d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
            den = d00 * d11 - d01 * d01
            ok = np.abs(den) > 1e-9
            den = np.where(ok, den, 1.0)
            u, v = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            hit = ok & (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1 + 1e-3)
            if hit.any():
                ys = T[:, 0, 1] * (1 - u - v) + T[:, 2, 1] * u + T[:, 1, 1] * v
                return float(pick(ys[hit]))
            return None

    def surfaces(self, x, y):
        """Every walkable height under tile (x, y)'s middle, tiles: the ground's (kind 0) not counting the sea under the
        piers, else a building model's lowest (stairs, a ramp); [] with none."""
        if self.bdhc is not None:   # (the game's own floor heights: SoulSilver stands you on these, not on its models, 11-21)
            zx, zy = int(x + self.origin[0]), int(round(self.wz(x, y) + self.origin[1]))
            if 0 <= zy < self.bdhc.shape[0] and 0 <= zx < self.bdhc.shape[1]:
                own = sorted({round(float(v), 3) for v in self.bdhc[zy, zx] if v == v})
                if own:
                    # (a tile OUR map lets you walk where the game has only its filler floor, well under the ground you see
                    # (which has more ground under it): the Safari Zone's corner, Route 35's north-east strip, sunk to
                    # the cap, 11-22. Then the ground's own top, when it is one low step above the game's floor.)
                    if self.raised is not None and float(self.raised[zy, zx]) > 0:   # (only where the export marks it:
                        return [round(float(self.raised[zy, zx]), 3)]                # jexport3d.RAISE, the zones the reviews named)
                    return own
            if self.__dict__.setdefault("_bdhc_any", bool((self.bdhc == self.bdhc).any())):
                return []   # (no floor of the game's here, in a place that has floors: as the tile beside it, not a model's
                # top: Route 47's cliff tiles stood between two levels, 11-22)
        out = []
        self._top(x, y, "_kind0", lambda ys: out.extend(float(v) for v in ys) or 0.0)
        if not out:   # (the open sea: its own sheet only where no ground stands over it, 11-21)
            self._top(x, y, "_water", lambda ys: out.extend(float(v) for v in ys) or 0.0)
        if out:   # (a building piece's flat tops count too: Aspertia's Outlook, its stairs and deck a building over the ground, 11-21)
            self._top(x, y, "_kind1", lambda ys: out.extend(float(v) for v in ys if v > min(out) + 0.2) or 0.0)
        cap = 1e9   # (no height limit, 11-21: Aspertia's Outlook deck is 9 up; the roof over Narrow Street's hole it was for is a filled patch now)
        land = sorted({round(v, 3) for v in out if -1.0 < v < cap}) or sorted({round(v, 3) for v in out if v < cap})   # (not the sea, nor a roof over a hole)
        if not land:
            low = self._top(x, y, "_kind1", min)
            land = [low] if low is not None else []
        return land

    def walk_heights(self, tiles, hint=None, high=(), low=()):
        """The ground you walk on over a place's open tiles {(x, y): height}. Where the game's floor lies under the hill you
        see, nothing drawn at its own level (a fifth of Galar Route 3's tiles), the hill's: you stood buried in it (12-16).
        Those tiles are in the scene folder's _lifted.json, worked out by dev/tools/lift_feet.py."""
        H = self._walk_heights(tiles, hint, high, low)
        for t, h in _lifted_index(os.path.join(os.path.dirname(os.path.abspath(self.path)), "_lifted.json")).get(
                os.path.splitext(os.path.basename(self.path))[0], ()):
            if tuple(t) in H:
                H[tuple(t)] = h
        return H

    def _walk_heights(self, tiles, hint=None, high=(), low=()):
        """The ground you walk on over a place's open tiles {(x, y): height}, worked out once (11-21): tiles with a single
        surface (or a road and its kerb) first, then outward a tile at a time from the lowest, each taking the surface nearest the neighbour it was reached from,
        so the street runs on under an awning, a planter or a ledge over it, and stairs climb step by step; hint(x, y)
        (the place's own height map) picks between a road and its kerb. Tiles cut off from the rest take their lowest."""
        import heapq
        tiles = set(tiles)
        pre = self._pre_heights(tiles, hint, high, low)
        if pre is not None:
            return pre
        S = {t: self.surfaces(*t) for t in tiles}
        levels = {hint(*t) for t in tiles} if hint else set()
        if len(levels) == 1 and None not in levels:   # (one height for the whole floor: a level of a stacked room, the Gym's)
            lv = levels.pop()
            return self._game_heights({t: min(ys, key=lambda v: abs(v - lv)) for t, ys in S.items() if ys}, S, (), False)
        H, todo, rim = {}, [], {}
        up = 1
        # (11-22, SoulSilver's floors: where two share a tile, our walk grid's own letter says which it means: `high`, a
        # bridge's tiles, take the deck; `low`, water, the water under it. Routes 26, 47, 48: lowest-first alone put you
        # under every bridge, highest-first alone lifted the water beside them onto the deck.)
        high, low = set(high), set(low)
        for t, ys in S.items():
            if ys and (t in high or t in low):
                H[t] = ys[-1] if t in high else ys[0]
                if t in low:   # (12-02, Hisui: a lake or sea with its bed under it - its floor heights give the bed; the water's
                    w = (self.__dict__.get("_wet_h") or {}).get(t) or self._top(t[0], t[1], "_water", max)   # own sheet, where it lies over the bed: you surf on top, and
                    if w is not None and w > H[t]:              # the Pokemon carrying you shows)
                        H[t] = w
                    over = []   # (12-17: a river's sheet slopes, so it isn't "the sea": Obsidian Falls, Bolderoll Slope, Gapejaw
                    self._top(t[0], int(round(self.wz(*t))), "_swim", lambda v: over.extend(float(q) for q in v if H[t] < q < H[t] + 20) or 0.0)   # Bog had you ride on the bed)
                    if over:
                        near = [q for q in over if q < H[t] + 3]   # (deep water: the first sheet over the bed, Obsidian Falls' sea 11 up)
                        H[t] = max(near) if near else min(over)
                heapq.heappush(todo, (H[t], t))
            elif t in low and not ys:   # (12-17: water where the game gives no floor - Galar's rivers, out past the bank: its own sheet;
                over = []               #  as the tile beside it, you swam on the river bed)
                self._top(t[0], int(round(self.wz(*t))), "_swim", lambda v: over.extend(float(q) for q in v) or 0.0)
                if over and max(over) - min(over) < 3:
                    rim[t] = max(over)
            elif ys and self.bdhc is not None and ys[-1] - ys[0] >= 1.0:
                # (two floors on a plain tile: the one the ground you SEE there lies on. The Safari Zone's raised grass has
                # a second floor under it, and lowest-first sank you to your cap, 11-22)
                top = self._top(t[0], int(round(self.wz(*t))), "_kind0", max)
                if top is not None:
                    H[t] = min(ys, key=lambda v: abs(v - top))
                    heapq.heappush(todo, (H[t], t))
            elif ys and ys[-1] - ys[0] < 1.0:   # (one surface, or a road and its kerb: settled, the one the place's heights say)
                h = hint(*t) if hint else None
                H[t] = min(ys, key=lambda v: abs(v - h)) if h is not None else ys[-1]
                heapq.heappush(todo, (up * H[t], t))
        seeds = list(todo)
        if hint:   # (Black 2's heights are followed only where they line up with the model: on tiles with one surface they
            # agree, give or take a fixed offset, at least 80% of the time; Pokestar's theater's and some rooms' don't, 11-21)
            pairs = [(ys[0], hint(*t)) for t, ys in S.items() if len(ys) == 1 and hint(*t) is not None]
            if len(pairs) >= 8:
                off = sorted(a - b for a, b in pairs)[len(pairs) // 2]
                if sum(1 for a, b in pairs if abs(a - b - off) <= 0.6) < 0.8 * len(pairs):
                    hint = None
        for gentle in (True, False):   # (first only along Black 2's gentle steps, then whatever is left, 11-21)
            if not gentle:
                todo = [(up * H[t], t) for t in H]
                heapq.heapify(todo)
            while todo:   # (lowest ground first: the street claims what it reaches before an awning or a planter can)
                _h, (x, y) = heapq.heappop(todo)
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in S or q in H:
                        continue
                    goal = H[(x, y)]
                    hp, hq = (hint(x, y), hint(*q)) if hint else (None, None)
                    known = hp is not None and hq is not None
                    if known and abs(hq - hp) <= 1.5:   # (Black 2's own heights step gently here: follow them, up a staircase
                        goal += hq - hp   # and not under it: the Sewers' stairs to the Empty Lot, 11-21)
                        if S[q] and not getattr(self, "indoor", False) and min(abs(v - goal) for v in S[q]) > 1.0:   # (outdoors:
                            # a room's Black 2 heights often don't line up with its walk rows)
                            H[q] = goal   # (no surface of the model's near it: a walkway under a structure, the Complex's)
                            heapq.heappush(todo, (up * H[q], q))
                            continue
                    elif known and gentle:
                        continue   # (a big jump in Black 2's heights: an awning's top marked over the street; reached later
                        # from a gentler side if there is one, else the nearest surface)
                    H[q] = min(S[q], key=lambda v: abs(v - goal)) if S[q] else H[(x, y)]   # (no ground: a hole, as its neighbour)
                    heapq.heappush(todo, (up * H[q], q))
        del seeds
        for t, ys in S.items():
            if t not in H and ys:   # (cut off, as a seller boxed in by her stall: the lowest ground, not the awning)
                H[t] = max(v for v in ys if v - ys[0] < 1.0)
        go = [t for t, y in rim.items() if t not in H or abs(H[t] - y) <= 3]   # (a river's own sheet, where it lies near the water beside
        done = set(go)                                                      #  it, and on upstream: not the blue ice of a cliff over the sea,
        while go:                                                           #  Crown Tundra)
            t = go.pop()
            H[t] = rim[t]
            for q in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)):
                if q in rim and q not in done and abs(rim[q] - rim[t]) <= 1:
                    done.add(q)
                    go.append(q)
        return self._game_heights(H, S, low)

    def _game_heights(self, H, S, low=(), grid=True):
        """The heights Black 2 and White stand you at (12-17, <folder>/_floors.npz: kanto_handoff/unova_map_tools/floors.py),
        where `H`, worked out from the model, is wrong. "r<zone>", a place walked along curves (the Elite Four's bridges,
        Skyarrow, Victory Road): the floor nearest the game's height, or that height where the model has none. "f<zone>",
        the walk grid's own: only where a floor lies just over your head, or none is near your feet, or you would stand well under
        a floor drawn at the game's own height (Chargestone Cave's trenches, Marvelous Bridge's edge, Virbank's pier)."""
        rail, flat = _floors(self.path)
        if self.bdhc is not None and (not self.indoor or os.path.basename(self.path or "").split(".")[0] in ("D32", "D11R0101")):   # (both open air, marked as rooms for the black round them)
            return self._seen_floor(H, S, low)
        ox, oy = int(self.origin[0]), int(self.origin[1])
        at = lambda A, x, y: float(A[y + oy, x + ox]) if A is not None and 0 <= y + oy < A.shape[0] and 0 <= x + ox < A.shape[1] else float("nan")
        if rail is None and flat is None:
            return H
        flat = flat if grid else None   # (one level of a stacked room: the grid is the bottom one's)
        snow = os.path.basename(self.path) == "113_winter.npz"
        for t, ys in S.items():
            blue = []   # (a blue floor passes for the sea, which surfaces() leaves out: Marvelous Bridge's, the PWT gate's carpet)
            self._top(t[0], t[1], "_swim", lambda v: blue.extend(float(q) for q in v) or 0.0)
            ys, h = ys + blue, H.get(t)
            g = at(rail, *t)
            if g == g:
                if h is None or abs(h - g) > 1.3 or not ys or min(abs(v - h) for v in ys) > 0.3:
                    near = min(ys, key=lambda v: abs(v - g)) if ys else g
                    H[t] = near if abs(near - g) <= 1.3 else g
                continue
            if not ys:
                continue
            if h is not None and t in low:   # (the water you ride on, not the bed or the fall's foot under it: Routes 14, 20)
                g = at(flat, *t)   # (or a deeper pool's top, where the grid says so)
                H[t] = max([v for v in ys if h < v <= h + 1.3] or [v for v in ys if v > h and abs(v - g) <= 0.3] or [h])
                continue
            g = at(flat, *t)
            if g == g and (h is None or (abs(g) > 0.3 and h < g or h < g - 1.2) and min(abs(v - g) for v in ys) <= (0.1 if h >= g - 1.2 else 0.35) or any(0.3 < v - h <= 1.7 for v in ys) or min(abs(v - h) for v in ys) > 0.45):
                near = min(ys, key=lambda v: abs(v - g))
                if abs(near - g) <= 0.6 and (h is None or abs(near - g) < abs(h - g) - 0.3):   # (else the street, not the ledge over it)
                    H[t] = h = near
            near = min(ys, key=lambda v: abs(v - h)) if h is not None else None
            if h is not None and abs(near - h) > 1.3 and not abs(g - h) <= 1.3:
                H[t] = near   # (neither the model nor the game has a floor there: White Forest, up among the treetops)
            elif snow and h is not None and any(0.45 < v - h <= 1.2 for v in ys):
                H[t] = max(v for v in ys if v - h <= 1.2)   # (deep snow: you walk on top, Icirrus City)
        return H

    def _seen_floor(self, H, S, low):
        """Outdoors, where a game's own floor height lies nowhere near the ground you see (12-17: it gives a filler height under
        ledges and corners it never lets you onto and our map does - Routes 35, 216, 221, 224, 230, the Frontier's lawns - so you
        sank into them or stood in the air): the seen ground nearest it. Over 0.45 under it or 0.9 off; water keeps its own."""
        def seen(t, *which):
            ys = []
            for w in which:
                self._top(t[0], int(round(self.wz(*t))), w, lambda v: ys.extend(float(q) for q in v) or 0.0)
            return ys
        drops = {}
        for t in S:
            if t in low:
                continue
            h, ys = H.get(t), seen(t, "_kind0")
            if not ys:
                continue
            near = min(ys) if h is None else min(ys, key=lambda v: abs(v - h))   # (None: a corner with no floor of the game's at all)
            if h is not None:
                off = lambda v: v - h > 0.45 or h - v > 0.9
                if not off(near) or not all(off(v) for v in seen(t, "_kind1", "_water")):
                    continue   # (a stair or a deck, a model over the ground; Sunyshore's blue walkways, which pass for water)
                if near < h - 3:
                    drops[t] = h
            H[t] = round(near, 3)
        for t, h in drops.items():   # (but a hole in the drawn ground, with the game's own level ground on three sides of it, is no
            #  ledge: Ultra Desert's sand has gaps down to a plate 43 below, Iki Town's and Route 12's edges too)
            def level(dx, dy):
                for k in range(1, 5):
                    q = (t[0] + dx * k, t[1] + dy * k)
                    if q not in drops:
                        return q in H and H[q] is not None and abs(H[q] - h) <= 1.3
                return False
            if sum(level(*d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 3:
                H[t] = h
        return H

    def _pre_heights(self, tiles, hint, high, low):
        """walk_heights() as stored at export (svexport3d.prebake: over the map's own open tiles), when asked with no bridge
        tiles, the same water tiles and no height hints. None: work it out."""
        wh = self._pre.get("pre_wh")
        if wh is None or high or self.zshift is not None or self.origin != (0.0, 0.0):
            return None
        H, W = wh.shape
        if not all(0 <= x < W and 0 <= y < H for x, y in tiles):
            return None
        pl = self._pre["pre_low"]
        low, wet = set(low), self.__dict__.get("_wet_h") or {}   # (wet: a canal's bed, 12-15: you wade through it, or swim on top)
        if any(bool(pl[y, x]) != ((x, y) in low) and (x, y) not in wet for x, y in tiles):
            return None
        if hint and any(hint(x, y) is not None for x, y in tiles):
            return None
        return {(x, y): wet[(x, y)] - (0 if (x, y) in low else WADE) if (x, y) in wet else float(wh[y, x]) for x, y in tiles if wh[y, x] == wh[y, x]}

    def covers(self, tiles):
        """True when every tile (x, y) given has the scene's ground (or a building's floor) under its middle: a scene
        exported with holes where you walk would show the sky there and drop you through it (11-21)."""
        if ALLOW_HOLES:
            return True
        for S in self.__dict__.get("_covered") or ():   # (a set found whole: only the tiles past it asked, nothing sorted -
            e = [t for t in tiles if t not in S]        #  12-18, Galar's Wild Area sorted 80,000 tiles on the step in)
            if len(e) <= 64:
                return all(self._own_floor(*t) for t in self.holes(e)) if e else True
        key = hash(tuple(sorted(tiles)))
        if key not in self._covers:
            baked = self.__dict__.get("_covers_baked")
            if baked is None:   # (12-18, Jordan "cut pauses": the answers worked out ahead - dev/tools/seamless_ground_bake.py -
                baked = self._covers_baked = _baked_covers(self)   # Galar's routes took over a second on the step in)
            whole = self.__dict__.setdefault("_covered", [])
            if key in baked:
                self._covers[key] = baked[key]
                if baked[key]:
                    whole.append(frozenset(tiles))
                    del whole[:-4]
            else:   # (tile sets found whole: a floor a few tiles off one of
                extra = None                                        #  them - a gate opened since - asks only those tiles)
                for S in whole:
                    e = [t for t in tiles if t not in S]
                    if len(e) <= 64:
                        extra = e
                        break
                ok = all(self._own_floor(*t) for t in self.holes(tiles if extra is None else extra)) if extra != [] else True
                self._covers[key] = ok
                if ok and extra is None:
                    whole.append(frozenset(tiles))
                    del whole[:-4]
        return self._covers[key]

    def _own_floor(self, x, y):
        """Hisui and Galar: the game's own floor lies under tile (x, y), though the model drawn there was exported as scenery
        (Galaxy Hall's floors, ten caves' edges, Galar Mine No. 2): no hole - they were drawn flat for it till 12-16."""
        if self.bdhc is None or os.path.basename(os.path.dirname(os.path.abspath(self.path))) not in ("hisui", "galar"):
            return False
        zx, zy = int(x + self.origin[0]), int(round(y + self.origin[1]))
        return 0 <= zy < self.bdhc.shape[0] and 0 <= zx < self.bdhc.shape[1] and bool((self.bdhc[zy, zx] == self.bdhc[zy, zx]).any())

    def release(self):
        """Free this scene's textures and buffers on the card (G6 12-11: let go of by _keep)."""
        objs = list(self.__dict__.get("_gl") or [])
        for t in (self.__dict__.get("_terr") or {}).values():
            objs += [v for v in (t.values() if isinstance(t, dict) else [])]
        objs += [v[1] for v in (self.__dict__.get("_sprites") or {}).values() if isinstance(v, tuple) and len(v) > 1]
        for o in objs:
            try:
                if hasattr(o, "release"):
                    o.release()
            except Exception:
                pass
        self.parts = []
        self.__dict__["_gl"] = []
        self.__dict__["_terr"] = {}
        self.__dict__["_sprites"] = {}

    def __del__(self):
        """A scene let go of without release() frees its card memory here (12-14, Checks: 0.6-1 GB a Paldea scene kept on the
        card after a check dropped it). Twice is fine (release() empties its lists), and so is no context or the interpreter
        shutting down (errors swallowed)."""
        try:
            d = self.__dict__
            if d.get("_gl") or d.get("_terr") or d.get("_sprites"):
                self.release()
        except Exception:
            pass

    def holes(self, tiles):
        """The tiles given with nothing of the scene under their middles. (12-06: every triangle's tiles tested at once -
        the tile-by-tile test over every triangle took seconds on Alola's big towns, enough for a frame to freeze past
        the hang watch on a slower machine. The old test agreed on every map's tiles.)"""
        tiles = list(tiles)
        hit = self._pre.get("pre_hit") if self.zshift is None and self.origin == (0.0, 0.0) else None
        if hit is not None and all(0 <= x < hit.shape[1] and 0 <= y < hit.shape[0] for x, y in tiles):
            return [(x, y) for x, y in tiles if not hit[y, x]]
        tris = self._flat
        if not tiles:
            return []
        if len(tris) == 0:
            return tiles
        xs = np.array([t[0] for t in tiles], "i8")
        ys = np.array([t[1] for t in tiles], "i8")
        x0, y0 = int(xs.min()), int(ys.min())
        W, H = int(xs.max()) - x0 + 1, int(ys.max()) - y0 + 1
        hit = np.zeros(H * W, bool)
        pre = self.__dict__.get("_holes_pre")
        if pre is None or pre[0] is not tris:   # (the triangles' corners and boxes made once a scene: 12-18, a few tiles asked
            a, b, c = tris[:, 0].astype("f4"), tris[:, 1].astype("f4"), tris[:, 2].astype("f4")   #  took 5-15 ms each time)
            lo = np.floor(tris.min(1) - 0.5 - 1e-3).astype("i8")   # (32-bit, as the old test: its rounding counts a sliver
            hi = np.ceil(tris.max(1) - 0.5 + 1e-3).astype("i8")    #  of floor along a seam as ground, and the maps were checked with that)
            e1, e2 = b - a, c - a
            cross = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
            edge = np.maximum((e1 * e1).sum(1), (e2 * e2).sum(1))
            pre = self.__dict__["_holes_pre"] = [tris, a, b, c, lo, hi, (cross < 1e-3) | (cross < 1e-2 * edge), None]
        _t, a, b, c, lo, hi, flat, cells = pre
        if len(tiles) <= FEW_HOLES:
            if cells is None:
                cells = pre[7] = _tri_cells(lo, hi)   # (a few tiles: only the triangles in their cells, and every sliver - the same answer)
            near = [cells[0]] + [cells[1].get((x // HOLE_CELL, y // HOLE_CELL), _NONE) for x, y in tiles] + [np.flatnonzero(flat)]
            sel = _unique_index(np.concatenate(near), len(a))
            a, b, c, lo, hi, flat = a[sel], b[sel], c[sel], lo[sel], hi[sel], flat[sel]
        gx0, gy0 = np.maximum(lo[:, 0], x0), np.maximum(lo[:, 1], y0)
        gx1, gy1 = np.minimum(hi[:, 0], x0 + W - 1), np.minimum(hi[:, 1], y0 + H - 1)
        nx, ny = gx1 - gx0 + 1, gy1 - gy0 + 1
        keep = (nx > 0) & (ny > 0)
        idx = np.nonzero(keep)[0]
        n = (nx * ny)[idx]
        CHUNK = 2000000   # (candidate tiles a pass: the memory stays small even for a whole sea's triangles)
        start = 0
        while start < len(idx):
            stop, tot = start, 0
            while stop < len(idx) and (tot + n[stop] <= CHUNK or stop == start):
                tot += int(n[stop])
                stop += 1
            ii, nn = idx[start:stop], n[start:stop]
            t = _repeat(ii, nn)
            k = np.arange(int(nn.sum())) - _repeat(np.cumsum(nn) - nn, nn)
            px = gx0[t] + k % nx[t]
            py = gy0[t] + k // nx[t]
            v0, v1 = c[t] - a[t], b[t] - a[t]
            w0, w1 = (px + 0.5).astype("f4") - a[t, 0], (py + 0.5).astype("f4") - a[t, 1]
            d00 = (v0 * v0).sum(1)
            d01 = (v0 * v1).sum(1)
            d11 = (v1 * v1).sum(1)
            d20 = w0 * v0[:, 0] + w1 * v0[:, 1]
            d21 = w0 * v1[:, 0] + w1 * v1[:, 1]
            den = d00 * d11 - d01 * d01
            ok = np.abs(den) > 1e-9
            den = np.where(ok, den, 1.0)
            u, v = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            ins = ok & (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1 + 1e-3)
            hit[(py[ins] - y0) * W + (px[ins] - x0)] = True
            start = stop
        # (flat slivers along seams - zero area, a triangle in name only: the old test's 32-bit rounding counted them as
        #  ground under tiles far from them too, and every map was checked that way. Kept: those few against every tile.
        #  flat: no area, or long and thin - rounding's playground; worked out with the corners above)
        left = ~hit[(ys - y0) * W + (xs - x0)]
        if flat.any() and left.any():
            P = np.stack([xs[left] + 0.5, ys[left] + 0.5], 1).astype("f4")
            got_flat = np.zeros(len(P), bool)
            fa, fb, fc = a[flat], b[flat], c[flat]
            v0, v1 = fc - fa, fb - fa
            d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
            den = d00 * d11 - d01 * d01
            ok = np.abs(den) > 1e-9
            fa, v0, v1, d00, d01, d11, den = fa[ok], v0[ok], v1[ok], d00[ok], d01[ok], d11[ok], den[ok]
            step = max(1, 4000000 // max(1, len(P)))
            for s0 in range(0, len(fa), step):
                sl = slice(s0, s0 + step)
                w0 = P[None, :, 0] - fa[sl, None, 0]
                w1 = P[None, :, 1] - fa[sl, None, 1]
                d20 = w0 * v0[sl, None, 0] + w1 * v0[sl, None, 1]
                d21 = w0 * v1[sl, None, 0] + w1 * v1[sl, None, 1]
                u = (d11[sl, None] * d20 - d01[sl, None] * d21) / den[sl, None]
                v = (d00[sl, None] * d21 - d01[sl, None] * d20) / den[sl, None]
                got_flat |= ((u >= -1e-3) & (v >= -1e-3) & (u + v <= 1 + 1e-3)).any(0)
            hit[(ys[left][got_flat] - y0) * W + (xs[left][got_flat] - x0)] = True
        got = hit[(ys - y0) * W + (xs - x0)]
        return [t for t, k in zip(tiles, got) if not k]

    def _target(self, size):
        ctx = _context()
        if self.fbo is None or self.fbo.size != size:   # (one a size, kept: the edge stop's small test pictures, 12-01)
            fbos = self.__dict__.setdefault("_fbos", {})
            if tuple(size) not in fbos:
                fbos[tuple(size)] = ctx.framebuffer(color_attachments=[ctx.texture(size, 4)], depth_attachment=ctx.depth_renderbuffer(size))
            self.fbo = fbos[tuple(size)]
        return self.fbo

    def _draw_sky(self, ctx, prog, cam, mvp):
        """The sky picture on a dome round the eye, behind everything (no depth): its u once round, its v from the crown
        (top) down to SKY_LOW degrees below the horizon (smsky.py's LOW), the bottom row below that."""
        key = ("sky", self.sky_pic)
        if key not in _CTX:
            mgl = _CTX["mgl"]
            img = pygame.image.load(self.sky_pic).convert() if pygame.display.get_surface() else pygame.image.load(self.sky_pic)
            tex = ctx.texture(img.get_size(), 4, pygame.image.tobytes(img, "RGBA", False))
            tex.filter = (mgl.LINEAR, mgl.LINEAR)
            tex.repeat_x, tex.repeat_y = True, False
            rows = []
            es = [-90.0, SKY_LOW] + [float(e) for e in range(int(SKY_LOW) + 5, 91, 5)]
            n = 64
            for a, b in zip(es, es[1:]):
                for j in range(n):
                    q = []
                    for e, k in ((a, j), (a, j + 1), (b, j + 1), (b, j)):
                        y = math.radians(e)
                        t = 2 * math.pi * k / n
                        v = min(1.0, max(0.0, (90.0 - e) / (90.0 - SKY_LOW)))
                        q.append([math.cos(y) * math.cos(t), math.sin(y), math.cos(y) * math.sin(t), k / n, v])
                    rows += [q[0], q[1], q[2], q[0], q[2], q[3]]
            buf = ctx.buffer(np.array(rows, "f4").tobytes())
            _CTX[key] = (tex, buf, ctx.vertex_array(prog, [(buf, "3f 2f", "pos", "uv")]))
        tex, _buf, vao = _CTX[key]
        near, far = cam.get("clip") or (0.3, 400.0)
        r = max(near * 4, far * 0.6)
        T = np.diag([r, r, r, 1.0])
        T[:3, 3] = np.array(cam["eye"], "f8")
        prog["mvp"].write((mvp @ T).T.astype("f4").tobytes())
        prog["kind"].value = 1
        ctx.disable(_CTX["mgl"].DEPTH_TEST)
        ctx.depth_mask = False
        tex.use(0)
        vao.render()
        ctx.depth_mask = True
        ctx.enable(_CTX["mgl"].DEPTH_TEST)

    def _draw_gap_pic(self, ctx, prog, size):
        """The scene's gap picture (gap_pic) over the whole frame, behind everything (no depth): scaled to cover it and
        centred, fixed to the screen as the DS draws its backdrop."""
        key = ("gap", self.gap_pic, tuple(size))
        if key not in _CTX:
            mgl = _CTX["mgl"]
            tk = ("gaptex", self.gap_pic)
            if tk not in _CTX:
                img = pygame.image.load(self.gap_pic)
                tex = ctx.texture(img.get_size(), 4, pygame.image.tobytes(img, "RGBA", False))
                tex.filter = (mgl.LINEAR, mgl.LINEAR)
                _CTX[tk] = (tex, img.get_size())
            tex, (w, h) = _CTX[tk]
            k = max(size[0] / w, size[1] / h)
            du, dv = size[0] / (w * k) / 2, size[1] / (h * k) / 2   # (half the picture's part that shows, each way)
            u0, u1, v0, v1 = 0.5 - du, 0.5 + du, 0.5 - dv, 0.5 + dv   # (v 0: the picture's top row, the frame's top)
            q = [[-1, 1, 0, u0, v0], [1, 1, 0, u1, v0], [1, -1, 0, u1, v1], [-1, -1, 0, u0, v1]]
            buf = ctx.buffer(np.array([q[0], q[1], q[2], q[0], q[2], q[3]], "f4").tobytes())
            _CTX[key] = (tex, buf, ctx.vertex_array(prog, [(buf, "3f 2f", "pos", "uv")]))
        tex, _buf, vao = _CTX[key]
        prog["mvp"].write(np.eye(4, dtype="f4").tobytes())
        prog["kind"].value = 1
        ctx.disable(_CTX["mgl"].DEPTH_TEST)
        ctx.depth_mask = False
        tex.use(0)
        vao.render()
        ctx.depth_mask = True
        ctx.enable(_CTX["mgl"].DEPTH_TEST)

    def _cloud_shade(self, ctx, prog, cam, sky):
        """The cloud shadows drifting over everything outdoors (a scene folder's _cloud_shadow.png, CLOUD_SHADOW), else off."""
        on = bool(self.shade_pic) and not (self.indoor or cam.get("indoor")) and not self.gap and sky == (150, 190, 235)
        _uset(prog, "cshade_on", 1 if on else 0)
        if not on:
            return
        key = ("cshade", self.shade_pic)
        if key not in _CTX:
            mgl = _CTX["mgl"]
            img = pygame.image.load(self.shade_pic)
            tex = ctx.texture(img.get_size(), 4, pygame.image.tobytes(img, "RGBA", False))
            tex.filter = (mgl.LINEAR, mgl.LINEAR)
            tex.repeat_x = tex.repeat_y = True
            _CTX[key] = tex
        tiles, (wx, wz), k = CLOUD_SHADOW
        t = float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0
        _CTX[key].use(4)
        _uset(prog, "cshade_m", ((-wx * t / tiles) % 1.0, (-wz * t / tiles) % 1.0, float(tiles)))
        _uset(prog, "cshade_k", float(k))

    def _anim_part(self, ctx, mgl, data, i, vao):
        """A moving prop's frames, kept by its part: its slide each frame, and the pictures it swaps between."""
        a = {"ta": np.asarray(data["ta" + i], "f4") if "ta" + i in data.files else None, "tex": None, "tp": None,
             "tm": np.asarray(data["tm" + i], "f4") if "tm" + i in data.files else None}
        if "tp" + i in data.files:
            a["tp"] = np.asarray(data["tp" + i]).astype(int)
            a["tex"] = []
            for pic in data["tq" + i]:
                t = ctx.texture((pic.shape[1], pic.shape[0]), 4, np.ascontiguousarray(pic).tobytes())
                t.filter = (mgl.NEAREST, mgl.NEAREST)
                t.repeat_x = t.repeat_y = True
                a["tex"].append(t)
                self.__dict__.setdefault("_gl", []).append(t)
        self.__dict__.setdefault("_anim", {})[id(vao)] = a

    @staticmethod
    def _anim_use(prog, a, f):
        """Set a moving prop's frame f (a None: back to the plain picture's way)."""
        if a is None:
            _uset(prog, "uvr0", (1.0, 0.0, 0.0))
            _uset(prog, "uvr1", (0.0, 1.0, 0.0))
            _uset(prog, "jr", (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0))
            _uset(prog, "jt", (0.0, 0.0, 0.0))
            return
        if a.get("tm") is not None:   # (its joints' frame: rows-times-matrix, so written as is it is the matrix turned over)
            m = a["tm"][f % len(a["tm"])]
            _uset(prog, "jr", tuple(float(v) for v in m[:9]))
            _uset(prog, "jt", (float(m[9]), float(m[10]), float(m[11])))
        if a["ta"] is not None:
            r = a["ta"][f % len(a["ta"])]
            _uset(prog, "uvr0", (float(r[0]), float(r[1]), float(r[2])))
            _uset(prog, "uvr1", (float(r[3]), float(r[4]), float(r[5])))
        if a["tex"]:
            a["tex"][int(a["tp"][f % len(a["tp"])])].use(0)

    def _sprite(self, surf):
        """A pygame Surface as a texture (cached by the surface itself: the same frame, the same texture)."""
        key = id(surf)
        shared = _CTX.setdefault("sprite_tex", {})   # (one card, one set for every scene: 12-18, Jordan "cut pauses" - each
        got = shared.get(key)                        #  scene sent everyone's pictures to the card again on the step in)
        if got is not None and got[0] is surf:
            return got[1]
        ctx, mgl = _context(), _CTX["mgl"]
        raw = pygame.image.tobytes(surf, "RGBA", False)
        tex = ctx.texture(surf.get_size(), 4, raw)
        tex.filter = (mgl.NEAREST, mgl.NEAREST)
        if len(shared) > 1200:
            for _k, (_s, t) in list(shared.items())[:400]:
                t.release()
                shared.pop(_k, None)
        if got is not None:   # (the same id, another surface: the old one's gone)
            got[1].release()
        shared[key] = (surf, tex)
        return tex

    def render(self, size, cam, sprites=(), sky=(150, 190, 235), shadows=(), you=None, backdrop=True):
        """The scene from cam (eye, target, fov degrees, up) at size (w, h): a pygame Surface. sprites: [(surface,
        (x, y, z) of its feet in tiles, height in tiles)] stood upright facing the camera; shadows: [(x, y, z)] the oval
        under someone's feet, lying on the ground. you: the player's own surface (one of sprites): where a building or
        tree stands between it and the camera it still shows, faint (11-22: the Battle Frontier's Tower and Arcade hid you
        whole, as on the DS; the game's camera, so kept, but you can always see where you are). backdrop: the scene's sky
        picture (sky_pic) behind it outdoors; False keeps the flat sky colour (the edge tests look for it)."""
        ctx, prog = _context(), _CTX["prog"]
        fbo = self._target(size)
        fbo.use()
        ctx.enable(_CTX["mgl"].DEPTH_TEST | _CTX["mgl"].BLEND)
        ctx.blend_func = _CTX["mgl"].SRC_ALPHA, _CTX["mgl"].ONE_MINUS_SRC_ALPHA
        if self.indoor or cam.get("indoor"):
            sky = (0, 0, 0)
        elif cam.get("sky"):   # (12-06: the camera behind you sees the horizon - the sky past the scene, every region)
            sky = (150, 190, 235)
        night = cam.get("night")   # (12-10, src/world/night_tint.py: a story night - everything but lamps and lit windows
        fog = cam.get("fog")       #  multiplied by its blue, the sky and any fog too)
        if night and fog:
            fog = (tuple(c * k for c, k in zip(fog[0], night)),) + tuple(fog[1:])
        if fog:   # (a map's fog: everything past its far fades into it, the sky too)
            sky = tuple(int(c) for c in fog[0])
        elif self.gap and not (self.indoor or cam.get("indoor")):   # (SoulSilver's places, 11-22: where two world-map blocks meet at different heights
            sky = GAP                 # the game has no cliff face between them; a dark gap reads as shadow, sky-blue as a hole)
        nk = tuple(float(k) for k in night) if night and not fog else (1.0, 1.0, 1.0)   # (fog already took the night)
        hz = cam.get("haze") if not fog else None   # (12-17, night_tint.py: a story's mist or air - (colour, near, far, how much over land, over the sky))
        if hz:
            hz = (tuple(c * k for c, k in zip(hz[0], night or (1, 1, 1))),) + tuple(hz[1:])
        fbo.clear(sky[0] * nk[0] / 255, sky[1] * nk[1] / 255, sky[2] * nk[2] / 255, 1.0, depth=1.0)
        if self.clip and self.cam is not None and "clip" not in cam:   # (the game's own near and far cut, kept in step with a
            k = float(np.linalg.norm(np.array(cam["eye"], "f8") - np.array(cam["target"], "f8"))) / max(1e-6, float(self.cam[1]))   # zoom)
            cam = dict(cam, clip=(max(0.3, self.clip[0] * k), max(self.clip[1] * k, self.clip[1])))
        mvp = _mvp(size, cam)
        prog["tint"].value = tuple(float(k) for k in night) if night else (1.0, 1.0, 1.0)
        prog["alpha"].value = 1.0
        prog["glass"].value = 0
        prog["glowcol"].value = 0
        if backdrop and self.sky_pic and (sky == (150, 190, 235) or (self.gap and sky == GAP)):   # (outdoors, no fog. A DS
            # gap scene too when its folder has a sky picture (12-07, Johto: jsky.py bakes SoulSilver's sky above the horizon
            # and the gap colour below it, so past the blocks' edge and their seams still read as the dark gap)
            prog["fog_on"].value = 0
            if hz and hz[4] > 0:   # (the mist over the sky too)
                prog["fog_on"].value, prog["fog_k"].value = 3, float(hz[4])
                prog["fog_col"].value, prog["fog_range"].value = tuple(c / 255 for c in hz[0]), (-2.0, -1.0)
            _uset(prog, "cut_on", 0)
            self._draw_sky(ctx, prog, cam, mvp)
        elif backdrop and self.gap_pic and not fog:   # (12-07: the place's own flat backdrop, in place of the plain clear)
            prog["fog_on"].value = 0
            _uset(prog, "cut_on", 0)
            self._draw_gap_pic(ctx, prog, size)
        prog["mvp"].write(mvp.T.astype("f4").tobytes())
        self._cloud_shade(ctx, prog, cam, sky)
        prog["fog_on"].value = 1 if fog else 0
        if fog:
            prog["fog_col"].value = tuple(c / 255 for c in fog[0])
            prog["fog_range"].value = (float(fog[1]), float(fog[2]))
        far_ = self.far is not None and backdrop and not fog and not cam.get("indoor")
        if far_:   # (12-16: a long view fades into the sky's colour at the horizon)
            from src.dungeon import far_land
            prog["fog_on"].value = 2
            prog["fog_col"].value, prog["fog_range"].value = far_land.haze(self, night)
        if hz:
            prog["fog_on"].value, prog["fog_k"].value = 3, float(hz[3])
            prog["fog_col"].value, prog["fog_range"].value = tuple(c / 255 for c in hz[0]), (float(hz[1]), float(hz[2]))
        cut = cam.get("cut")
        _uset(prog, "cut_on", 1 if cut else 0)
        if cut:
            _uset(prog, "cut_cn", (float(cut["c"][0]), float(cut["c"][1]), float(cut["n"][0]), float(cut["n"][1])))
            _uset(prog, "cut_rl", (float(cut["r"]), float(cut["lo"])))
        light = self._draw_parts(ctx, prog, cam)
        _an = self.__dict__.get("_anim")
        _af = int((float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0) * 30) if _an else 0
        for nb, ndx, ndz in getattr(self, "neighbours", ()) or ():   # (12-18, the seamless trial: the next maps' own scenes
            nb.draw_beside(self, ndx, ndz, ctx, prog, size, cam)        #  past this one's, where it draws nothing - src/world/seamless.py)
        if getattr(self, "neighbours", None):
            prog["mvp"].write(mvp.T.astype("f4").tobytes())
        if far_:
            far_land.draw(self, ctx, prog, cam, _uset)
        _uset(prog, "cut_on", 0)   # (the cut is the scene's own: not props, sprites or glows)
        prop_light = []   # (a prop's own glow parts, with where it stands: drawn with the scene's glows when the scene says
        _pglow = bool(getattr(self, "prop_glows", False))   #  prop_glows - Hoenn's Delta ride, ORAS's aura and fire, 12-14)
        for item in getattr(self, "props", ()) or ():   # (models stood at run time: Join Avenue's storefronts on their lots,
            prop, (px_, py_, pz_), flip = item[:3]      #  11-21; a 4th (yaw, tilt, scale) in degrees turns, tips and sizes
            T = np.eye(4, dtype="f4")                   #  one - Hyperspace's out-of-place pieces, 12-01)
            T[0, 0] = -1.0 if flip else 1.0
            if len(item) > 3:
                yaw, tilt, k = (math.radians(item[3][0]), math.radians(item[3][1]), float(item[3][2]))
                cy, sy, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt)
                R = np.array([[cy, 0, sy, 0], [0, 1, 0, 0], [-sy, 0, cy, 0], [0, 0, 0, 1]], "f4") @                     np.array([[1, 0, 0, 0], [0, ct, -st, 0], [0, st, ct, 0], [0, 0, 0, 1]], "f4")
                T = (R @ np.diag([k, k, k, 1.0]).astype("f4") @ T).astype("f4")
            T[0, 3], T[1, 3], T[2, 3] = px_, py_, pz_
            prog["mvp"].write((mvp @ T).T.astype("f4").tobytes())
            if flip:
                ctx.front_face = "cw"
            for kind, tex, vao in prop.parts:
                if kind in (2, 3):
                    if kind == 3 and _pglow:
                        prop_light.append((tex, vao, (mvp @ T).T.astype("f4").tobytes(), getattr(prop, "glow_col", 0)))
                    continue
                tex.use(0)
                prog["kind"].value = 1
                vao.render()
            ctx.front_face = "ccw"
            prog["mvp"].write(mvp.T.astype("f4").tobytes())
        if shadows:
            self._draw_shadows(ctx, prog, shadows)
        see = [t for t in sprites if t[0] is not None and t[0] in SEE_THROUGH]   # (see-through pictures: drawn last)
        if sprites:
            self._draw_sprites(ctx, prog, cam, [t for t in sprites if not (t[0] is not None and t[0] in SEE_THROUGH)])
        if getattr(self, "_glass", None):   # (window panes after the solid and the people: they tint what's behind)
            ctx.depth_mask = False
            prog["glass"].value = 1
            prog["tint"].value = tuple(float(k) for k in night) if night else (1.0, 1.0, 1.0)   # (12-14 DN: panes are glass,
            #  not lamps - at night they darken with the rest; lit windows are light sheets and stay lit. Kept lit, the
            #  glazed gaps of tall trees (_panes glazes any tall part: Galar's leaves) shone white all night)
            for tex, vao in self._glass:
                tex.use(0)
                vao.render()
            prog["glass"].value = 0
            ctx.depth_mask = True
        mine = [s for s in sprites if you is not None and s[0] is you]
        if mine:   # (you, behind something: only where hidden, drawn faint over it)
            ctx.depth_mask = False
            ctx.depth_func = ">"
            prog["alpha"].value = YOU_ALPHA
            self._draw_sprites(ctx, prog, cam, mine)
            ctx.depth_func = "<"
            prog["alpha"].value = 1.0
            ctx.depth_mask = True
        if see:   # (12-09, Galar: water pouring from Hulbury Gym's pipes - its picture's own see-through level, blended over
            ctx.depth_mask = False   #  everything solid and everyone, as the window panes are; mark one with see_through(surface))
            prog["alpha"].value = 1.0
            self._draw_sprites(ctx, prog, cam, see, kind=3)
            ctx.depth_mask = True
        if self.__dict__.get("_mist"):
            self._draw_mist(ctx, prog, cam, night)
        if light or prop_light:   # (after people too: a lamp's glow over whoever stands by it)
            ctx.depth_mask = False
            prog["kind"].value, prog["alpha"].value = 3, LIGHT_ALPHA
            prog["tint"].value = (1.0, 1.0, 1.0)   # (a lamp's glow is never darkened by the night)
            prog["glowcol"].value = self.glow_col
            _fl = self.__dict__.get("_flow") or {}
            _t = float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0
            for tex, vao in light:
                tex.use(0)
                if _an and id(vao) in _an:
                    self._anim_use(prog, _an[id(vao)], _af)
                if id(vao) in _fl:
                    _uset(prog, "uvflow", ((_fl[id(vao)][0] * _t) % 1.0, (_fl[id(vao)][1] * _t) % 1.0))
                vao.render()
                if id(vao) in _fl:
                    _uset(prog, "uvflow", (0.0, 0.0))
                if _an and id(vao) in _an:
                    self._anim_use(prog, None, 0)
            for tex, vao, m_, gc_ in prop_light:
                prog["mvp"].write(m_)
                prog["glowcol"].value = gc_
                tex.use(0)
                vao.render()
            if prop_light:
                prog["mvp"].write(mvp.T.astype("f4").tobytes())
            ctx.depth_mask = True
            prog["alpha"].value = 1.0
        raw = fbo.read(components=3)
        if self.gap and not (self.indoor or cam.get("indoor")):   # (12-02: a hairline seam between two of the game's blocks, seen by the
            raw = _close_seams(raw, size, sky)                #  higher camera - Solaceon's: filled from the pixels beside it)
        return pygame.transform.flip(pygame.image.frombuffer(raw, size, "RGB"), False, True)

    def draw_beside(self, here, dx, dz, ctx, prog, size, cam):
        """(12-18, the seamless Paldea trial) This scene drawn into here's picture, its (0, 0) at (dx, dz) in here's tiles:
        its own parts and glows where it covers and here doesn't (each one's far file "own" tiles), seen from the same camera
        moved into its tiles - so its water, leaves and haze work as on its own map. Not yet whole (streaming): nothing."""
        if not self.ready:
            return
        sh = lambda p: (float(p[0]) - dx, float(p[1]), float(p[2]) - dz)
        c2 = dict(cam, eye=sh(cam["eye"]), target=sh(cam["target"]))
        prog["mvp"].write(_mvp(size, c2).T.astype("f4").tobytes())
        _uset(prog, "cut_on", 0)
        _uset(prog, "nb_on", 1)
        _uset(prog, "nb_me", 8)
        _uset(prog, "nb_cur", 9)
        mine, theirs = (s.far["masks"][0] if s.far else _white(ctx) if getattr(s, "seam_box", None) else None for s in (self, here))
        if mine is not None:   # (no far file - Hisui, Galar: its map's box, src/world/seamless._box)
            mine.use(8)
        if theirs is not None:
            theirs.use(9)
        box = lambda s: s.far["box"] if s.far else s.seam_box
        _uset(prog, "nb_me_box", box(self) if mine is not None else (0.0, 0.0, 0.0, 0.0))
        b = box(here) if theirs is not None else (0.0, 0.0, 0.0, 0.0)
        _uset(prog, "nb_cur_box", (b[0] - dx, b[1] - dz, b[2], b[3]))
        light = self._draw_parts(ctx, prog, c2)
        if light:   # (its lamps' glow, at night)
            ctx.depth_mask = False
            prog["kind"].value, prog["alpha"].value = 3, LIGHT_ALPHA
            for tex, vao in light:
                tex.use(0)
                vao.render()
            prog["alpha"].value = 1.0
            ctx.depth_mask = True
        _uset(prog, "nb_on", 0)

    def _draw_parts(self, ctx, prog, cam):
        """The scene's own parts (not its light sheets: returned, drawn after the people). mvp written already."""
        light = []
        self._anim_use(prog, None, 0)   # (every part's picture as it is, unless a moving prop's frame says otherwise)
        _an = self.__dict__.get("_anim")
        _af = int((float(cam["t"]) if "t" in cam else pygame.time.get_ticks() / 1000.0) * 30) if _an else 0
        _leaf = self.__dict__.get("_leaf") or ()
        if _leaf:
            _uset(prog, "leaf_eye", tuple(float(v) for v in cam["eye"]))
            _uset(prog, "leaf_at", tuple(float(v) for v in cam["target"]))
        _wet = self.__dict__.get("_wet") or ()
        if _wet:
            self._water_on(prog, cam)
        _clear = self._sea.get("clear", 0.0) if _wet else 0.0
        for kind, tex, vao in (sorted(self.parts, key=lambda p: id(p[2]) in _wet) if _clear else self.parts):   # (clear water last: what's under it is there to see)
            if kind == 3:
                light.append((tex, vao))
                continue
            if kind == 2:
                ctx.depth_mask = False
            tex.use(0)
            if _an and id(vao) in _an:
                self._anim_use(prog, _an[id(vao)], _af)
            prog["kind"].value = 1 if kind in (4, 5, 6) else kind   # (backdrop, scenery and small decor: drawn as a building's pieces;
            #  6, 12-17: Kalos's tall grass, X's own tufts - never floor, wall or a camera stop: kalos_map_tools/xgrass.py)
            if kind == 4:   # (the backdrop past a street's edges: one-sided, seen only from inside, 11-21)
                ctx.enable(_CTX["mgl"].CULL_FACE)
            terr = self.__dict__.get("_terr", {}).get(id(vao))
            if terr is not None:   # (the ground from the game's own layers: Scene._terrain_part)
                for unit in (1, 2, 3):
                    terr[unit].use(unit)
                prog["terrain"].value, prog["nlayers"].value = 1, terr["n"]
                prog["reps"].write(terr["reps"])
                prog["wofs"].value = terr["wofs"]
            if id(vao) in _wet:
                _uset(prog, "water", 1)
                _uset(prog, "w_lift", self._sea["lift"])
                if _clear and _clear < 1:   # (12-17: all the water's depth first, then each sheet where it is the nearest)
                    _uset(prog, "w_clear", 9.0)
                    for _p in self.parts:
                        if id(_p[2]) in _wet:
                            _p[2].render()
                    ctx.depth_func, _clear = "<=", _clear + 2
                _uset(prog, "w_clear", _clear - 2 if _clear else 0.0)
            if id(vao) in _leaf:
                _uset(prog, "leaf_on", 1)
            vao.render()
            if id(vao) in _leaf:
                _uset(prog, "leaf_on", 0)
            if id(vao) in _wet:
                _uset(prog, "water", 0)
                _uset(prog, "w_lift", 0.0)
                _uset(prog, "w_clear", 0.0)
            if _an and id(vao) in _an:
                self._anim_use(prog, None, 0)
            if terr is not None:
                prog["terrain"].value = 0
            if kind == 4:
                ctx.disable(_CTX["mgl"].CULL_FACE)
            ctx.depth_mask = True
        if _clear > 1:
            ctx.depth_func = "<"
        return light

    def _draw_sprites(self, ctx, prog, cam, sprites, kind=1):
        eye, target = np.array(cam["eye"], "f4"), np.array(cam["target"], "f4")
        fwd = target - eye
        right = np.cross(fwd, np.array([0, 1, 0], "f4"))
        right /= max(1e-6, np.linalg.norm(right))
        prog["kind"].value = kind
        tilt = np.cross(right, fwd)
        tilt /= max(1e-6, np.linalg.norm(tilt))
        # (12-12, Johto's find: Black 2's and White's scenes carry no heights, so their figures stood upright and the rooms'
        #  camera, 50 degrees down since 12-06, squashed them to 0.64. Where the camera looks down so far that an upright
        #  figure would show less than the others' 0.77, it faces the camera as theirs do; a lower view, as outdoors: upright.)
        faces = self.bdhc is not None or abs(float(tilt[1])) < 0.77
        rows = []
        for surf, (x, y, z), h in sprites:
            if surf is None:
                continue
            w = h * surf.get_width() / max(1, surf.get_height())
            base = np.array([x, y, z], "f4")
            r = right * (w / 2)
            up = np.array([0, h, 0], "f4")
            if faces:   # (SoulSilver's scenes, 11-22: a figure FACES the camera, as on the DS, so it looks the
                # same height from any of the game's cameras. Upright, it shrank as the camera looked down: a little
                # everywhere outdoors, to half height in the Battle Frontier's lobbies (59 degrees down). 0.77: what an
                # upright figure shows from Black 2's usual 40 degrees, so both regions' people look alike.)
                up = tilt * (h * 0.77) * (1 if tilt[1] >= 0 else -1)
            a, b, c, d = base - r, base + r, base + r + up, base - r + up
            if faces:   # (11-23, Johto J4: leaning back to face the camera, a figure's top half reached into
                # the tile behind it, so a counter, shelf or bed there was drawn over it and you showed only faint. Its top
                # corners slide along their own lines from the eye to the depth they'd have standing upright: on screen
                # exactly where they were, but as near as an upright figure's - furniture behind you stays behind,
                # whatever stands in front still covers you, as on the DS.)
                fn = fwd / max(1e-6, float(np.linalg.norm(fwd)))
                hi = np.array([0, h, 0], "f4")
                for_depth = {"c": base + r + hi, "d": base - r + hi}
                c, d = [eye + (v - eye) * (float(np.dot(u - eye, fn)) / max(1e-3, float(np.dot(v - eye, fn))))
                        if float(np.dot(v - eye, fn)) > 1e-3 and float(np.dot(u - eye, fn)) > 1e-3 else v
                        for v, u in ((c, for_depth["c"]), (d, for_depth["d"]))]
                # (11-23, Johto J4, Jordan: "Npcs are sitting through the chair": someone seated stands on the chair's own
                # tile, and the seat's front edge, nearer the camera than their feet, covered their legs. The DS draws a
                # seated person whole, over the chair. The feet corners slide the same way, FEET_LEAD tiles nearer along
                # their own lines from the eye: on screen where they were, in front of the furniture on their own tile;
                # anything a tile or more in front still covers them.)
                a, b = [eye + (v - eye) * max(0.0, 1.0 - FEET_LEAD / max(1e-3, float(np.dot(v - eye, fn))))
                        if float(np.dot(v - eye, fn)) > FEET_LEAD + 1e-3 else v for v in (a, b)]
            quad = np.array([[*a, 0, 1], [*b, 1, 1], [*c, 1, 0], [*a, 0, 1], [*c, 1, 0], [*d, 0, 0]], "f4")
            rows.append((surf, quad))
        rows.sort(key=lambda t: -float(np.linalg.norm(t[1][0, :3] - eye)))   # (far first)
        buf = ctx.buffer(reserve=6 * 5 * 4)
        vao = ctx.vertex_array(prog, [(buf, "3f 2f", "pos", "uv")])
        for surf, quad in rows:
            self._sprite(surf).use(0)
            buf.write(quad.tobytes())
            vao.render()
        vao.release(); buf.release()

    def _draw_shadows(self, ctx, prog, spots):
        """Each an oval on the ground (B2W2's: about two thirds of a tile across), darkening it as the shadow sheets do."""
        if "shadow" not in _CTX:
            img = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.ellipse(img, (0, 0, 0, 255), img.get_rect())
            _CTX["shadow"] = img
        quads = []
        for x, y, z in spots:
            a, b = 0.31, 0.2
            y += 0.03
            quads.append([[x - a, y, z - b, 0, 0], [x + a, y, z - b, 1, 0], [x + a, y, z + b, 1, 1],
                          [x - a, y, z - b, 0, 0], [x + a, y, z + b, 1, 1], [x - a, y, z + b, 0, 1]])
        buf = ctx.buffer(np.array(quads, "f4").tobytes())
        vao = ctx.vertex_array(prog, [(buf, "3f 2f", "pos", "uv")])
        self._sprite(_CTX["shadow"]).use(0)
        prog["kind"].value = 2
        ctx.depth_mask = False
        vao.render()
        ctx.depth_mask = True
        vao.release(); buf.release()

    def pick(self, size, cam, sx, sy, plane_y):
        """The point (tiles) on the level plane y = plane_y under screen point (sx, sy): (x, y, z), or None."""
        inv = np.linalg.inv(_mvp(size, cam))
        nx, ny = 2 * sx / size[0] - 1, 1 - 2 * sy / size[1]
        a = inv @ np.array([nx, ny, -1.0, 1.0]); b = inv @ np.array([nx, ny, 1.0, 1.0])
        a, b = a[:3] / a[3], b[:3] / b[3]
        if abs(b[1] - a[1]) < 1e-9:
            return None
        t = (plane_y - a[1]) / (b[1] - a[1])
        return tuple(a + (b - a) * t) if t >= 0 else None

    def project(self, size, cam, point):
        """Where a point (tiles) lands on the picture, (x, y) px, or None behind the camera."""
        p = _mvp(size, cam) @ np.array([point[0], point[1], point[2], 1.0])
        if p[3] <= 1e-6:
            return None
        return ((p[0] / p[3] + 1) * size[0] / 2, (1 - p[1] / p[3]) * size[1] / 2)


def _picture(raw):
    """A part's picture stored as PNG / JPEG bytes (the compact scenes) -> (h, w, 4) uint8."""
    import io
    if getattr(raw, "ndim", 1) == 3:   # (unpacked already: prefetch())
        return raw
    surf = pygame.image.load(io.BytesIO(np.asarray(raw, np.uint8).tobytes()))
    w, h = surf.get_size()
    return np.frombuffer(pygame.image.tobytes(surf, "RGBA"), np.uint8).reshape(h, w, 4).copy()


_WHITE = {}


def _white(ctx):
    """A one-texel all-covering mask (Scene.draw_beside, a scene with no far file)."""
    t = _WHITE.get(id(ctx))
    if t is None:
        t = _WHITE[id(ctx)] = ctx.texture((1, 1), 4, b"\xff\xff\xff\xff")
    return t


def _buffer(ctx, arr, stream, out):
    """A generator: arr onto the card as a buffer, appended to out - a band a step when streamed and big."""
    raw = np.ascontiguousarray(arr).tobytes()
    if not stream or len(raw) <= CHUNK:
        out.append(ctx.buffer(raw))
        return
    b = ctx.buffer(reserve=len(raw))
    for b0 in range(0, len(raw), CHUNK):
        yield
        b.write(raw[b0:b0 + CHUNK], offset=b0)
    out.append(b)


def ground_file(sc):
    """The scene's baked walk heights and covers: assets/3d/<region>/_ground/<scene>.npz - one for all of Unova's seasons (a
    season's file is the same ground in its own colours: 1234_winter.npz -> 1234.npz)."""
    name = os.path.basename(sc.path)
    stem, ext = os.path.splitext(name)
    for s in ("_summer", "_autumn", "_winter"):
        if stem.endswith(s) and stem[:-len(s)].isdigit():
            name = stem[:-len(s)] + ext
    return os.path.join(os.path.dirname(os.path.abspath(sc.path)), "_ground", name)


def _baked_covers(sc):
    """Scene.covers' answers kept with the scene's baked walk heights (assets/3d/<region>/_ground/<scene>.npz "covers": rows
    of (the tiles' hash, 0/1)); {} if none."""
    p = ground_file(sc)
    if not os.path.exists(p):
        return {}
    try:
        d = np.load(p, allow_pickle=False)
        return {int(h): bool(v) for h, v in d["covers"].tolist()} if "covers" in d.files else {}
    except Exception:
        return {}


HOLE_CELL = 8     # (tiles a side of holes()'s triangle index)
FEW_HOLES = 256   # (tiles asked at most for holes() to use it)
_NONE = np.zeros(0, "i8")


def _tri_cells(lo, hi):
    """(triangles spanning many cells, {cell: its triangles}) for holes(): a triangle in every HOLE_CELL square its box
    touches (12-18, Jordan "cut pauses": a few tiles asked swept every triangle of a route, 5-20 ms on the step in)."""
    c0, c1 = lo // HOLE_CELL, hi // HOLE_CELL
    span = (c1[:, 0] - c0[:, 0] + 1) * (c1[:, 1] - c0[:, 1] + 1)
    big = np.flatnonzero(span > 16)
    ii = np.flatnonzero(span <= 16)   # (each triangle once for each cell it touches, all at once)
    nn = span[ii]
    nx = (c1[ii, 0] - c0[ii, 0] + 1)
    t = _repeat(np.arange(len(ii)), nn)
    k = np.arange(int(nn.sum())) - _repeat(np.cumsum(nn) - nn, nn)
    cx, cy = c0[ii, 0][t] + k % nx[t], c0[ii, 1][t] + k // nx[t]
    ids = ii[t]
    cells = {}
    if len(ids):
        order = np.lexsort((cy, cx))
        cx, cy, ids = cx[order], cy[order], ids[order]
        cut = np.flatnonzero((np.diff(cx) != 0) | (np.diff(cy) != 0)) + 1
        starts = np.r_[0, cut]
        for s, part in zip(starts, np.split(ids, cut)):
            cells[(int(cx[s]), int(cy[s]))] = part.astype("i8")
    return big.astype("i8"), cells


REPEAT_STEP = 1 << 18   # (elements a piece: _repeat)


def _repeat(a, n):
    """np.repeat(a, n) for a 1-D a, in pieces: numpy's repeat keeps Python's lock all along - 30 ms on 8M, every other
    thread waiting, the game loop's frame too (12-20: the seamless workers' holes(), Mesagoza's 100-200 ms frames)."""
    a = np.asarray(a)
    if np.ndim(n) == 0:
        k = int(n)
        if len(a) * k <= REPEAT_STEP:
            return np.repeat(a, k)
        out = np.empty(len(a) * k, a.dtype)
        step = max(1, REPEAT_STEP // max(k, 1))
        for i in range(0, len(a), step):
            out[i * k:(i + step) * k] = np.repeat(a[i:i + step], k)
        return out
    n = np.asarray(n)
    ends = np.cumsum(n)
    tot = int(ends[-1]) if len(ends) else 0
    if tot <= REPEAT_STEP:
        return np.repeat(a, n)
    out = np.empty(tot, a.dtype)
    i = o = 0
    while i < len(n):
        j = max(i + 1, int(np.searchsorted(ends, o + REPEAT_STEP, "right")))
        e = int(ends[j - 1])
        out[o:e] = np.repeat(a[i:j], n[i:j])
        i, o = j, e
    return out


def _unique_index(idx, size):
    """np.unique(idx) for indices below size, as a mask: no sort keeping Python's lock (12-20)."""
    m = np.zeros(size, bool)
    m[idx] = True
    return np.flatnonzero(m)


def _colours_over(px, n):
    """More than n different colours among px's rows (np.unique(axis=0) sorted them all, Python's lock kept, 12-20)."""
    rest = (px[:, 0].astype("u4") << 16) | (px[:, 1].astype("u4") << 8) | px[:, 2].astype("u4")
    for _ in range(n + 1):
        if not len(rest):
            return False
        rest = rest[rest != rest[0]]
    return True


def _pace_wait(ev, left):
    from src.core import pace
    return pace.wait(ev, left)


POOL = 4   # (scene workers, started once: 12-19 - a thread started for each piece made the main thread wait till the
#              system first ran it, 50-80 ms on a busy machine: the rare slow step over a seam)
_POOL = {"q": None, "idle": 0, "n": 0}
_POOL_LOCK = __import__("threading").Condition()


def _held(tag):
    from src.core import pace
    return pace._RUSH[0] and tag is not None and tag in pace._RUSH[1]


def _pool_worker():
    from src.core import pace
    pace.polite()   # (in the game loop's spare time: src/core/pace.py)
    q = _POOL["q"]
    while True:
        with _POOL_LOCK:
            _POOL["idle"] += 1
            while not q:
                _POOL_LOCK.wait()
            i = next((k for k, (t, _r) in enumerate(q) if _held(t)), 0)   # (a held step's work first)
            job = q.pop(i)[1]
            _POOL["idle"] -= 1
        try:
            job()
        except BaseException:
            pass


def _grow(n=1):
    import threading
    for _ in range(n):
        _POOL["n"] += 1
        threading.Thread(target=_pool_worker, daemon=True, name="scene-worker").start()


def warm_pool():
    """The scene workers started (once, before any step over a seam needs them)."""
    with _POOL_LOCK:
        if _POOL["q"] is None:
            _POOL["q"] = []
            _grow(POOL)


def _submit(run, tag):
    """run() on a scene worker; a step held for tag's area goes first, and gets a worker of its own if all are busy (the
    others' work stands aside meanwhile: pace.rush)."""
    warm_pool()
    with _POOL_LOCK:
        _POOL["q"].append((tag, run))
        _POOL_LOCK.notify()
    kick()


def kick():
    """A held step's work waiting with every scene worker busy (the others' work standing aside: pace.rush): one more."""
    with _POOL_LOCK:
        if _POOL["q"] and _POOL["idle"] == 0 and any(_held(t) for t, _r in _POOL["q"]):
            _grow()
            _POOL_LOCK.notify()


def _work(fn, stream, tag=None):
    """A generator: fn() run - on a worker thread when streamed, yielding till it's done (its error raised here); else
    at once. Only numpy and file work goes there: nothing that touches the card. tag: what it's for (pace.tag - the
    seamless world's area: another area's work stands aside while a step is held for one, 12-19)."""
    if not stream:
        fn()
        return
    import threading
    box = {}

    def run():
        from src.core import pace
        pace.tag(tag)
        try:
            fn()
        except BaseException as e:   # (handed back to the main thread)
            box["err"] = e
        pace.tag(None)
        box["ev"].set()
    ev = box["ev"] = threading.Event()
    _submit(run, tag)
    while not ev.is_set():
        yield ev
    if "err" in box:
        raise box["err"]


class _Read(dict):
    """A scene file read whole ahead of time (np.load's arrays, its pictures already decoded): .files as np.load's."""
    @property
    def files(self):
        return list(self.keys())


_NPZ = {}   # (path -> _Read, read by prefetch() on a worker thread; taken once by the scene that needs it)
_NPZ_LOCK = __import__("threading").Lock()


READY_DIR = "_ready"   # (12-19: assets/3d/<folder>/_ready/<scene>.npz - a scene's parts worked out ahead; not kept in git,
#                         made by dev/tools/scene_ready.py or by the game itself the first time it builds the scene)
READY_FOLDERS = ("galar", "paldea", "hisui")   # (the open worlds whose scenes took 1-2 s to work out on a held step)
READY_VERSION = 1   # (raise when what prep() or solids() work out changes: every ready file is then out of date)
READY_LISTS = ("_swim", "_water", "_kind0", "_kind1")   # (the scene's lists of triangles prep() fills)


def ready_file(path):
    return os.path.join(os.path.dirname(os.path.abspath(path)), READY_DIR, os.path.basename(path))


def bakes(path):
    """A scene the game saves ready (its folder's one of READY_FOLDERS; not a single model)."""
    return (os.path.basename(os.path.dirname(os.path.abspath(path))) in READY_FOLDERS
            and not os.path.basename(path).startswith("prop_"))


def _part_key(k):
    """A key of the scene file only prep() reads (a part's corners, colours or picture)."""
    return len(k) > 1 and k[0] in "vctjpqsuxyg" and k[1:].isdigit()


def _zip_mark(path):
    """An .npz's size and the checksum of its own index, which lists every array's checksum: any change inside shows,
    and only the file's end is read. None: no such file."""
    import zlib
    try:
        with open(path, "rb") as fh:
            size = fh.seek(0, 2)
            fh.seek(max(0, size - 22))
            end = fh.read(22)   # (the zip's closing record, no comment: numpy writes none)
            n, at = int.from_bytes(end[12:16], "little"), int.from_bytes(end[16:20], "little")
            fh.seek(at)
            return [size, zlib.crc32(fh.read(n))]
    except FileNotFoundError:
        return None


def ready_sig(path, origin):
    """What a ready file was worked out from: the scene file, its water and its far land (_zip_mark), its _skip.json entry,
    the map's origin, READY_VERSION. A scene exported again, or its skips changed, doesn't match: worked out afresh."""
    d = os.path.dirname(os.path.abspath(path))
    wp = os.path.join(d, "water", os.path.basename(path))
    skips = _skip_index(os.path.join(d, "_skip.json")).get(os.path.splitext(os.path.basename(path))[0]) or {}
    fp, lp = os.path.join(d, "far", os.path.basename(path)), os.path.join(d, "far", "_land.npz")   # (the far land's: its plan)
    return json.dumps([READY_VERSION, _zip_mark(path), _zip_mark(wp), skips, [_zip_mark(q) for q in (fp, lp)],
                       origin if isinstance(origin, str) else list(origin or (0, 0))], sort_keys=True)   # (none is
    #  (0, 0), as _build takes it: a scene built with none wrote over a good file, its mark another - the hub's find, 12-20)


def _save_arrays(fn, arrays):
    """arrays {name: ndarray} to one file: a JSON head (name -> dtype, shape, where), then each array's bytes, 64-aligned
    - read back whole in one read and used in place, no copy (_load_arrays)."""
    head, at = {}, 0
    for k, v in arrays.items():
        v = np.ascontiguousarray(v)
        arrays[k] = v
        head[k] = [v.dtype.str, list(v.shape), at]
        at += -(-v.nbytes // 64) * 64
    hb = json.dumps(head).encode("utf-8")
    pad = -(-(16 + len(hb)) // 64) * 64
    with open(fn, "wb") as fh:
        fh.write(b"PMREADY1" + len(hb).to_bytes(8, "little") + hb + b"\0" * (pad - 16 - len(hb)))
        for k, v in arrays.items():
            fh.write(v.tobytes())
            fh.write(b"\0" * (-(-v.nbytes // 64) * 64 - v.nbytes))


READ_STEP = 1 << 20   # (bytes a read: read_file)


def read_file(fn):
    """A big file's bytes as a uint8 array, read a little at a time through one small buffer. (12-20, the hub's find: read
    in one go into new memory, the first time after starting the PC, Windows held the game's memory still till the disk was
    done - another thread wanting memory meanwhile, Python's lock in hand, stopped the picture 150-740 ms.)"""
    with open(fn, "rb", buffering=0) as fh:
        size = os.fstat(fh.fileno()).st_size
        buf = np.empty(size, np.uint8)   # (not a bytearray: clearing 200 MB first holds Python's lock, the picture stops)
        tmp = np.empty(min(READ_STEP, max(size, 1)), np.uint8)
        view, at = memoryview(tmp), 0
        while at < size:
            n = fh.readinto(view)
            if not n:
                raise ValueError("cut short")
            n = min(n, size - at)
            np.copyto(buf[at:at + n], tmp[:n])
            at += n
    return buf


class _Bytes:
    """read_file()'s array as an open file for np.load: nothing copied but what is read (io.BytesIO copies it all first)."""

    def __init__(self, buf):
        self.buf, self.at = buf, 0

    def read(self, n=-1):
        end = len(self.buf) if n is None or n < 0 else min(len(self.buf), self.at + n)
        got = self.buf[self.at:end].tobytes()
        self.at = max(self.at, end)
        return got

    def seek(self, to, whence=0):
        self.at = max(0, to + (0, self.at, len(self.buf))[whence])
        return self.at

    def tell(self):
        return self.at

    def seekable(self):
        return True

    def close(self):
        pass


def _load_arrays(fn):
    buf = read_file(fn)
    if buf[:8].tobytes() != b"PMREADY1":
        raise ValueError("not a ready file")
    n = int.from_bytes(buf[8:16].tobytes(), "little")
    head = json.loads(buf[16:16 + n].tobytes().decode("utf-8"))
    base = -(-(16 + n) // 64) * 64
    out = {}
    for k, (dt, shape, at) in head.items():
        dt = np.dtype(dt)
        cnt = int(np.prod(shape)) if shape else 1
        out[k] = np.frombuffer(buf, dt, cnt, base + at).reshape(shape)
    return out


FAR_KEYS = ("ground", "models", "wv", "deep", "own", "near")   # (far_land.plan's arrays; the rest of it are numbers)


def write_ready(path, origin, rp, made, lo, hi, lists, flat, solid3, box, grid, far=None):
    """Save what prep() and solids() worked out, as _save_arrays: what is f8 only for the arithmetic later (the camera's
    walls and their boxes, worked out from f4 corners) kept as f4 and widened back on reading - the same numbers."""
    d = {"sig": np.frombuffer(ready_sig(path, origin).encode("utf-8"), np.uint8),
         "ids": np.frombuffer("\n".join(m[0] for m in made).encode("utf-8"), np.uint8),
         "meta": np.array([[m[1], m[5], m[6], m[7]] for m in made], "i4").reshape(-1, 4), "lo": lo, "hi": hi,
         "flat": flat, "solid3": solid3.astype("f4"), "box0": box[0].astype("f4"), "box1": box[1].astype("f4")}
    for k, m in enumerate(made):
        d["r%d" % k], d["v%d" % k] = m[2], m[3]
        if m[4] is not None:
            d["c%d" % k] = m[4]
    for a, v in lists.items():
        d["L" + a] = np.concatenate(v) if v else np.zeros((0, 3, 3), "f4")
        d["N" + a] = np.array([len(x) for x in v], np.int64)
    if grid is None and len(solid3):   # (built at once, its wall grid wasn't made: made here, off the main thread)
        sh = type("_Walls", (), {"CELL": Scene.CELL, "_solid_box": box})()
        grid = Scene._make_solid_grid(sh)
    if grid is not None:
        ks = sorted(grid)
        d["gk"] = np.array(ks, np.int64).reshape(-1, 2)
        d["gn"] = np.array([len(grid[k]) for k in ks], np.int64)
        d["gi"] = (np.concatenate([grid[k] for k in ks]) if ks else np.zeros(0, np.int64)).astype(np.int32)
    if far is not None:
        for k in FAR_KEYS:
            d["F" + k] = far[k]
        d["Fnum"] = np.array([far["W"], far["H"], far["pad"], far["x0"], far["n1"]], "f8")
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    tmp = "%s.%d.part" % (rp, os.getpid())   # (two games open at once don't write over each other)
    try:
        _save_arrays(tmp, d)
        for left in range(40, -1, -1):   # (12-20: Windows won't replace a file while another thread is reading it - a moment later)
            try:
                os.replace(tmp, rp)
                return
            except PermissionError:
                if not left:
                    raise
                time.sleep(0.05)
    finally:
        if os.path.exists(tmp):   # (never left lying about: these are up to 470 MB)
            os.remove(tmp)


def read_ready(path, origin, rp):
    """A ready file read back, as prep() and solids() would have left it; {} if it's out of date or unreadable."""
    try:
        z = _load_arrays(rp)
        if z["sig"].tobytes().decode("utf-8") != ready_sig(path, origin):
            return {}
        ids = z["ids"].tobytes().decode("utf-8").split("\n") if len(z["ids"]) else []
        meta = z["meta"]
        made = [(i, int(meta[k, 0]), z["r%d" % k], z["v%d" % k], z.get("c%d" % k),
                 bool(meta[k, 1]), bool(meta[k, 2]), bool(meta[k, 3])) for k, i in enumerate(ids)]
        lists = {}
        for a in READY_LISTS:
            if "L" + a in z:
                # (copied: the scene keeps these, and a view would keep the whole file in memory with them)
                lists[a] = list(np.split(z["L" + a].copy(), np.cumsum(z["N" + a])[:-1])) if len(z["N" + a]) else []
        grid = None
        if "gk" in z:
            gk = z["gk"]
            gi = z["gi"].astype(np.int64)
            parts = np.split(gi, np.cumsum(z["gn"])[:-1]) if len(gk) else []
            grid = {(int(a), int(b)): v for (a, b), v in zip(gk.tolist(), parts)}
        far = None
        if "Fnum" in z:
            W, H, pad, x0, n1 = z["Fnum"].tolist()
            far = {k: z["F" + k] for k in FAR_KEYS}
            far.update(W=int(W), H=int(H), pad=int(pad), x0=x0, n1=n1)
        return {"made": made, "lo": z["lo"].copy(), "hi": z["hi"].copy(), "lists": lists, "flat": z["flat"].copy(),
                "solid3": z["solid3"].astype("f8"), "box": (z["box0"].astype("f8"), z["box1"].astype("f8")), "grid": grid,
                "far": far}
    except Exception:
        return {}


def prefetch(path, light=False):
    """Read a scene's files from disk and unpack its pictures (12-18, the seamless trial: on a worker thread, so a
    neighbour's scene only has its card work left for the main thread). Its water, mist and far files too."""
    base = os.path.dirname(os.path.abspath(path))
    name = os.path.basename(path)
    paths = [path, os.path.join(base, "water", name), os.path.join(base, "water", name)[:-4] + ".mist.npz", os.path.join(base, "far", name)]
    for p in paths:
        with _NPZ_LOCK:
            if p in _NPZ:
                continue
        if not os.path.exists(p):
            continue
        d = np.load(_Bytes(read_file(p)))   # (the whole file first, 12-19: np.load's many small reads each waited its turn for
        #                                      Python's lock behind the other threads - 3 s on a held step, not 0.3)
        r = _Read({k: d[k] for k in d.files if not (light and p == path and _part_key(k))})   # (light: its parts are ready)
        if p == path:
            for k in [k for k in r if k[:1] in ("j", "p") and k[1:].isdigit()]:
                r["t" + k[1:]] = _picture(r.pop(k))
            for k in [k for k in r if k[:3] in ("tsa", "tsb") or (k[:2] == "tl" and "_" in k)]:   # (a terrain part's pictures)
                r[k] = _picture(r[k])
        with _NPZ_LOCK:
            _NPZ[p] = r


def _npz(path):
    with _NPZ_LOCK:
        got = _NPZ.pop(path, None)
    return got if got is not None else np.load(path)


def _part(data, i):
    """Part i of a scene file: (its triangles' corners (n, 5) f4: x, y, z, u, v; each corner's colour (n, 3) 0..1 or
    None; its picture (h, w, 4)). Two layouts (12-01, Hisui: the hub asked for smaller scenes before the big areas):
      the first - v<i> every corner in full (f4), c<i> its colour, t<i> the picture;
      compact  - q<i> the part's distinct corners as int16 over s<i> (offset x y z, step x y z), u<i> their UVs (f2 or
                 f4), x<i> each triangle corner's index into them (or y<i>: those indexes as differences from the one before), g<i> their colour (uint8, 255 = 1), the picture
                 as t<i> or as image bytes j<i> (JPEG: an opaque picture, the baked ground) / p<i> (PNG)."""
    f = data.files
    if "v" + i in f:
        verts = data["v" + i].astype("f4")
        corner = data["c" + i] if "c" + i in f else None
    else:
        idx = data["x" + i].astype(np.int64) if "x" + i in f else np.cumsum(data["y" + i].astype(np.int64))
        st = data["s" + i].astype("f8")
        pos = data["q" + i].astype("f8") * st[3:6] + st[0:3]
        verts = np.concatenate([pos.astype("f4"), data["u" + i].astype("f4")], 1)[idx]
        corner = (data["g" + i][idx].astype("f4") / 255.0) if "g" + i in f else None
    if "t" + i in f:
        rgba = data["t" + i]
    else:
        rgba = _picture(data[("j" if "j" + i in f else "p") + i])
    return verts, corner, rgba


def _panes(rgba, reach=12):
    """A tall building's picture with its open window panes glazed (11-21): Black 2 cuts them out and sets an inner model
    behind, made for its fixed camera; ours swings round and looked through them to the street. A pane is a see-through
    texel (not the atlas's key colour) with the picture's own frame within `reach` texels on all four sides, so a
    railing's gaps, a tree's edge and unused space stay open."""
    a = rgba[..., 3] > 0
    hole = ~a & ~_is_key(rgba)
    if not hole.any():
        return rgba
    h, w = a.shape
    near = []
    P = np.pad(a, reach)   # (frame looked for within reach; past the picture's edge counts as none, 11-21: a 7-wide picture)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        hit = np.zeros_like(a)
        for k in range(1, reach + 1):
            hit |= P[reach + dy * k:reach + dy * k + h, reach + dx * k:reach + dx * k + w]
        near.append(hit)
    pane = hole & near[0] & near[1] & near[2] & near[3]
    if not pane.any():
        return rgba
    rgba = rgba.copy()
    rgba[pane] = GLASS
    return rgba


def _is_key(rgba):
    """Where an RGBA picture shows the atlas's key colour (KEY), any alpha - one compare of whole texels (12-19: channel
    by channel took a third of a second over a Galar town's pictures)."""
    if rgba.ndim == 3 and rgba.shape[-1] == 4 and rgba.dtype == np.uint8 and rgba.flags.c_contiguous:
        k = np.array([KEY[0], KEY[1], KEY[2], 0], np.uint8).view(np.uint32)[0]
        m = np.array([255, 255, 255, 0], np.uint8).view(np.uint32)[0]
        return (rgba.view(np.uint32)[..., 0] & m) == k
    return np.all(rgba[..., :3] == KEY, axis=-1)


def _fix(kind, rgba, verts, glaze=True):
    """(kind, picture, corners) with what the export left out put back (see the top)."""
    rgba = np.array(rgba, dtype=np.uint8)
    rgba[_is_key(rgba), 3] = 0
    if kind == 2:
        return kind, rgba, verts
    a = rgba[..., 3]
    vis = a > 0
    if not vis.any() or vis.all() or int(np.where(vis, rgba[..., :3].min(-1), 255).min()) < 190 or \
            _colours_over(rgba[vis][:, :3], 2):   # (in that order, 12-19: the cheap tests first - a second a big scene)
        if glaze and kind in (0, 1, 5) and len(verts) and float(verts[:, 1].max()) > 6.0:   # (not Galaxy Hall, all of it 10 up: the crest on its carpet; a light sheet is tested first: the piers'
            rgba = _panes(rgba)   # cloud layer, 8 tiles up, had its gaps glazed into one solid white sheet, 11-21)
        return kind, rgba, verts
    verts = verts.copy()
    for axis, col in ((1, 3), (0, 4)):   # (u: across the picture's width; v: down its height)
        lo_, hi_ = verts[:, col].min(), verts[:, col].max()
        if lo_ > -0.05 and 1.5 < hi_ < 2.1:   # (a quarter circle, mirrored into a whole one)
            rgba = np.concatenate([rgba, np.flip(rgba, axis=axis)], axis=axis)
            verts[:, col] /= 2
    return 3, np.ascontiguousarray(rgba), verts


def prop(game, name):
    """A single model's little scene (kanto_handoff/unova_map_tools/props3d.py: assets/3d/unova/prop_<zone>_<model>.npz), or None."""
    key = "prop:" + name
    if key not in _SCENES:
        path = os.path.join(scene_dir(game.assets.assets_dir, "b2"), "prop_%s.npz" % name)
        _SCENES[key] = Scene(path) if os.path.exists(path) else None
    _keep(game, key)
    return _SCENES[key]


def season_file(game, zone, season=None, kind="b2"):
    """Black 2's season colours (11-25, Unova's roadmap): an outdoor zone's own texture set for the season
    (kanto_handoff/unova_map_tools/export3d.py --season: <zone>_summer / _autumn / _winter.npz; spring is the plain file).
    The path for today's season (seasons.current_season), else None (no seasonal set: the plain scene)."""
    from src.world import seasons
    s = str(season or seasons.current_season()).lower()
    if s == "spring":
        return None
    path = os.path.join(scene_dir(game.assets.assets_dir, kind), "%d_%s.npz" % (int(zone), s))
    return path if os.path.exists(path) else None


def scene(game, zone, season=None, kind="b2"):
    key = int(zone)
    own = season_file(game, key, season, kind)
    ck = (key, own) if own else key
    if kind != "b2":   # (White's zone numbers are Black 2's own: kept apart)
        ck = (kind, ck)
    if ck not in _SCENES:
        _SCENES[ck] = Scene(own) if own else (Scene(os.path.join(scene_dir(game.assets.assets_dir, kind), "%d.npz" % key))
                                              if has_scene(game, key, kind) else None)
    _keep(game, ck)
    return _SCENES[ck]


def scene_of(game, pic, at=None, screen=False):
    """The live scene behind a map's baked picture (its roofs "_picture": "f", "at"; "_screen": its grid was moved), or None: Black 2's
    "b2_ground/<zone number>.png" -> assets/3d/unova, SoulSilver's "ss_ground/<ZONE>.png" -> assets/3d/johto (11-21:
    kanto_handoff/johto_map_tools/jexport3d.py), Platinum's "pt_ground/<ZONE>.png" -> assets/3d/sinnoh (11-23:
    kanto_handoff/sinnoh_map_tools/pexport3d.py, the same format), Pokemon X's "xy_ground/<ZONE>.png" -> assets/3d/kalos (11-29:
    kanto_handoff/kalos_map_tools/xexport3d.py, the same format plus each corner's colour), Ultra Moon's "sm_ground/<NAME>.png" -> assets/3d/alola
    (11-30: kanto_handoff/alola_rom_tools/smexport3d.py, xexport3d's format), Legends: Arceus's "la_ground/<NAME>.png" -> assets/3d/hisui
    (12-01: kanto_handoff/hisui_rom_tools/plaexport3d.py, the same format), Pokemon Shield's "sw_ground/<NAME>.png" -> assets/3d/galar (12-06:
    kanto_handoff/galar_rom_tools/swexport3d.py, the same format), Pokemon Scarlet's "sv_ground/<NAME>.png" -> assets/3d/paldea (12-06:
    kanto_handoff/paldea_rom_tools/svexport3d.py, the same format), moved by the map's crop of its zone ("at")."""
    pic = str(pic or "")
    name = os.path.splitext(os.path.basename(pic))[0]
    if pic.startswith(("b2_ground/", "w1_ground/")) and name.isdigit():   # (w1: Pokemon White's, Unova two years ago; 11-25)
        kind = pic[:2]
        return scene(game, int(name), kind=kind) if has_scene(game, int(name), kind) else None
    if pic.startswith(("ss_ground/", "pt_ground/", "xy_ground/", "sm_ground/", "la_ground/", "sw_ground/", "sv_ground/", "em_ground/", "fr_ground/", "dc_ground/")) and name:
        at = "grid" if screen else (int(at[0]), int(at[1])) if at else (0, 0)   # (screen: a room whose grid was moved, Scene.wz)
        kind = pic[:2]   # ("ss" SoulSilver, "pt" Platinum: the same DS format; "xy" Pokemon X's, Kalos 11-29; "sm" Ultra Moon's, Alola 11-30; "la" Legends: Arceus's, Hisui 12-01)
        if kind == "em":   # (12-06 Hoenn pilot: an Emerald place with an Omega Ruby scene beside it, assets/3d/hoenn - kanto_handoff/oras_map_tools; the rest keep the picture)
            kind = "or"
        elif kind == "fr":   # (12-07 Hoenn pilot step 6: Faraway / Birth Island and Navel Rock, FireRed's pictures, in Omega Ruby's look:
            kind, name = "or", "fr_" + name   #  assets/3d/hoenn/fr_<picture>.npz; every other FireRed place has none and stays flat)
        key = (kind, name, at)
        if key not in _SCENES:
            path = os.path.join(scene_dir(game.assets.assets_dir, kind), name + ".npz")
            try:
                _SCENES[key] = Scene(path, at) if os.path.exists(path) else None
            except KeyError:   # (exported before its room's grid was known)
                _SCENES[key] = None
        _keep(game, key)
        return _SCENES[key]
    return None


def _mvp(size, cam):
    w, h = size
    fov = math.radians(cam.get("fov", 30.0))
    f = 1 / math.tan(fov / 2)
    near, far = cam.get("clip") or (0.3, 400.0)
    proj = np.array([[f * h / w, 0, 0, 0], [0, f, 0, 0], [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)], [0, 0, -1, 0]], "f8")
    eye, target = np.array(cam["eye"], "f8"), np.array(cam["target"], "f8")
    up = np.array(cam.get("up", (0, 1, 0)), "f8")
    zax = eye - target; zax /= np.linalg.norm(zax)
    xax = np.cross(up, zax); xax /= max(1e-9, np.linalg.norm(xax))
    yax = np.cross(zax, xax)
    view = np.array([[*xax, -xax @ eye], [*yax, -yax @ eye], [*zax, -zax @ eye], [0, 0, 0, 1]], "f8")
    return proj @ view


def _close_seams(raw, size, col=GAP, width=3):
    """The picture (RGB bytes, size) with every run of the gap's colour (GAP) at most width pixels across, across or
    down, filled with the pixel before it: a thin crack between two blocks of the game's map, never a wide gap past an
    edge (that one the edge stop keeps out of view)."""
    a = np.frombuffer(raw, np.uint8).reshape(size[1], size[0], 3)
    gap = (a[:, :, 0] == col[0]) & (a[:, :, 1] == col[1]) & (a[:, :, 2] == col[2])
    if not gap.any():
        return raw
    a = a.copy()
    for axis in (1, 0):
        full_m = gap if axis == 1 else gap.T
        full_img = a if axis == 1 else a.transpose(1, 0, 2)
        rows = np.nonzero(full_m.any(1))[0]   # (only the lines the gap's colour is on)
        if not len(rows):
            continue
        m, img = full_m[rows], full_img[rows]
        n = m.shape[1]
        for k in range(1, width + 1):   # (a run of exactly k gap pixels, with picture on both sides of it)
            L = n - k - 1
            if L <= 0:
                break
            run = np.ones((m.shape[0], L), bool)
            for jj in range(k):
                run &= m[:, 1 + jj:1 + jj + L]
            hit = run & ~m[:, 0:L] & ~m[:, 1 + k:1 + k + L]
            ys, xs = np.nonzero(hit)
            for jj in range(k):
                img[ys, xs + 1 + jj] = img[ys, xs]
                m[ys, xs + 1 + jj] = False
        full_img[rows] = img
        full_m[rows] = m
    return a.tobytes()


CAM_KEEP = 0.6    # (12-06, Jordan: "opt for the angle to shift lower as little as possible instead of snapping to top-down":
CAM_RISE = 44.0   #  the lowest angle that keeps CAM_KEEP of the camera's distance, never above CAM_RISE outdoors - past
CAM_NEAR = 4.0    #  that it comes in closer, low behind you, CAM_NEAR tiles at least - rising further only where it must, so
                  #  you stay in sight; eased - see play_cam)
CAM_EASE = 0.18
CAM_CREST = 14.0  # (a crest behind you hiding your feet: up by this much at most, and only if that shows them; never against your own tilt)
CREST_AT = (0.6, 1.0, 1.5, 2.2, 3.2)   # (where the ground behind you is looked at, tiles)
CAM_LOW = ((18.0, 9.5), (12.0, 10.5), (7.0, 11.5))   # (blocked: lower and further back first - (pitch, distance), 12-06)
THIRD_SS = (18.0, 6.5)   # (12-07, Jordan: Johto's camera "more like Kalos and Alola" - SoulSilver's buildings are DS-sized, so
#  at THIRD's 24 degrees and 8.5 tiles Johto looked far off and top-down; picked "B": 18 degrees down, 6.5 tiles back,
#  Galar's town angle. Outdoors in SoulSilver scenes only (Scene.third); rooms keep INDOOR)


def zone_cam(cam, x, z):
    """A map's own camera where you stand (12-06, Jordan: Galar takes Shield's angles - kanto_handoff/galar_rom_tools/
    swcams.py): cam = the map's "cam" {"zones": [{"pri", "pitch": [one, or two to blend], "tris": [[[x, z, w] x3]]}],
    "pitch": the map's own fallback, "dist": tiles back (none: as now); a zone's own "dist" wins where you stand in it -
    Stow-on-Side Gym's cup courses, 12-09}. (x, z) in map tiles. Of the zones you stand in,
    the highest priority; a blend zone's pitch goes from its first to its second by w across the triangle. Returns
    (pitch, dist) - either may be None - or None without a cam."""
    if not cam:
        return None
    best = None
    for zn in cam.get("zones") or ():
        if best is not None and zn.get("pri", 0) < best[0]:
            continue
        for (ax, az, aw), (bx, bz, bw), (cx, cz, cw) in zn.get("tris") or ():
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9:
                continue
            u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d
            v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            if u < -1e-6 or v < -1e-6 or u + v > 1 + 1e-6:
                continue
            ps = zn.get("pitch") or []
            w = u * aw + v * bw + (1 - u - v) * cw
            p = ps[0] + (ps[-1] - ps[0]) * max(0.0, min(1.0, w)) if ps else None
            best = (zn.get("pri", 0), p, zn.get("dist"))
            break
    return ((best[1] if best else None) or cam.get("pitch"), (best[2] if best else None) or cam.get("dist"))


def _over_crest(sc, px, py, pz, a, pitch, eye):
    """(12-17, Paldea's hills: past a crest the slope behind you hid your legs.) The angle, up to CAM_CREST more than pitch,
    from which the ground behind you leaves your feet in sight; pitch itself where it does already, or where no angle that
    near would. a: the camera's turn (radians); eye(pitch) -> its height over your feet and its distance back (tiles)."""
    need = 0.0   # (the steepest line from your feet over the ground between you and the eye: rise over run)
    for r in CREST_AT:
        try:
            g = sc.ground_under(px + math.sin(a) * r, pz + math.cos(a) * r, below=py + 1.3)
        except Exception:
            g = None
        if g is not None:
            need = max(need, (g - py - 0.15) / r)
    p = pitch
    while need > 0 and p <= pitch + CAM_CREST + 0.01:
        h, back = eye(p)
        if back > 0.5 and h / back >= need:
            return p
        p += 2.0
    return pitch


def play_cam(px, py, pz, sc=None, yaw=0.0, fog=None, indoor=False, state=None, zone=None, room=None):
    """The one camera you play with in a live 3D place (THIRD): low behind you at (px, py, pz), turned by yaw (degrees, 0:
    looking north, as you face it - third_cam.yaw), looking a little ahead of you; with the place's scene sc, pulled in
    where something stands between it and you. Outdoors the sky shows past the scene ("sky"); indoors (a room, or a scene
    exported as one) none, and the camera higher, looking down more (INDOOR). Something behind you in the way: the
    lowest angle that keeps most of its distance (CAM_KEEP), rising only to CAM_RISE; past that it stays low and comes in
    closer (12-06, Jordan: not snapping to top-down, "to allow the player visibility and control for fluid movement").
    state (the walking state): the angle and distance eased from frame to frame - in at once, out and up gently.
    room: a room's own camera (its map's "cam3d" {"pitch", "dist", "lift"}, tiles; its "yaw" the callers add - 12-06,
    Paldea's rooms from Scarlet's field_interior_camera tables): looking at you, not ahead of you.
    zone: (pitch, dist) from the map's own camera where you stand (zone_cam), either None to keep THIRD's / INDOOR's."""
    t = THIRD
    indoor = bool(indoor or getattr(sc, "indoor", False))
    rc = room if indoor and room else None
    if state is not None and sc is not None and getattr(sc, "cam", None) is not None and not rc:
        from src.world import third_cam as _tc
        if _tc.game_cam(getattr(state, "game", None)):   # (12-17, Jordan: the real game cameras - game_view)
            return game_view(px, py, pz, sc, yaw, fog, indoor, state)
    base, dist = ((float(rc.get("pitch", INDOOR["pitch"])), float(rc.get("dist", INDOOR["dist"]))) if rc else
                  (INDOOR["pitch"], INDOOR["dist"]) if indoor else (t["pitch"], t["dist"]))
    lift, ahead = (float(rc.get("lift", t["lift"])), 0.0) if rc else (t["lift"], t["ahead"])
    if not indoor and getattr(sc, "third", None):   # (Johto's own: Scene.third, THIRD_SS)
        base, dist = sc.third
    if zone and not rc:
        base, dist = zone[0] or base, zone[1] or dist
    if state is not None:   # (tipped by the middle-mouse drag: third_cam.mouse, 12-10)
        from src.world import third_cam as _tc
        tip = _tc.tilt(state)
        if tip:
            base = max(4.0, min(80.0, base + tip))
        far = _tc.distance(state, indoor)   # (drawn back or in with the mouse wheel: 12-16)
        dist *= far
        ahead *= min(1.0, far)
    else:
        far = 1.0
    top = 70.0 if indoor else CAM_RISE
    a = math.radians(yaw)
    me = (px, py + lift, pz)

    def _try(pitch, d):
        k = min(1.0, d / dist)   # (closer in: looking at you more than ahead of you, so you stay in the picture)
        tx, ty, tz = px - math.sin(a) * ahead * k, py + lift, pz - math.cos(a) * ahead * k
        c = follow(tx, ty, tz, pitch, d, yaw, t["fov"])
        if sc is None:
            return c, d
        full = math.dist(c["eye"], me)
        e = sc.clip_eye(me, c["eye"])
        c["eye"] = e
        got = math.dist(e, me)
        return c, d * (got / full if full > 1e-6 else 1.0)

    pitch, keep = base, dist
    if sc is not None:
        tries = []
        c, got = _try(base, dist)
        tries.append((base, dist, got))
        if got < dist * CAM_KEEP and not indoor and (not getattr(sc, "gap", False) or getattr(sc, "third", None)):   # (12-06, Jordan: "the camera can drop further back as it drops down, to
            for p, d in ((p, d * far) for p, d in CAM_LOW):   #  keep line of sight" - lower and further back first, under what's over you; not in SoulSilver's /
                                                   #  Platinum's block worlds, where a low look sees past the edge - but in Johto's,
                                                   #  12-07: its sky shows there now, Scene.third)
                c, g2 = _try(p, d)
                tries.append((p, d, g2))
                if g2 >= dist * CAM_KEEP:
                    break
        if tries[-1][2] < dist * CAM_KEEP:
            p = base + 4.0
            while p <= 72.01:
                c, g2 = _try(p, dist)
                tries.append((p, dist, g2))
                if g2 >= dist * CAM_KEEP and p <= top + 0.01:
                    break
                p += 4.0
        ok = [q for q in tries if q[2] >= dist * CAM_KEEP and q[0] <= top + 0.01]
        near = [q for q in tries if q[2] >= min(CAM_NEAR, dist * CAM_KEEP)]
        if ok:
            pitch, keep = ok[0][0], ok[0][2]
        elif near:   # (nothing clear enough below CAM_RISE: the lowest angle that still keeps CAM_NEAR tiles, coming in closer)
            q = min(near, key=lambda q: (q[0] > base, abs(q[0] - base)))
            pitch, keep = q[0], q[2]
        else:
            q = max(tries, key=lambda q: (q[2], -q[0]))
            pitch, keep = q[0], q[2]
    if sc is not None and not indoor and not getattr(sc, "gap", False) and (state is None or not tip):   # (a tip of yours wins: no rise)
        up = _over_crest(sc, px, py, pz, a, pitch, lambda p: (lift + dist * math.sin(math.radians(p)), dist * math.cos(math.radians(p)) - ahead))
        if up > pitch:
            c, got = _try(up, dist)
            if got >= dist * CAM_KEEP:
                pitch, keep = up, got
    if state is not None:   # (eased: up and out a little at a time, in at once so it never sees through a wall)
        was = getattr(state, "_cam_pd", None)
        if was and abs((was[2] - yaw + 540) % 360 - 180) < 90 and was[3] == indoor:
            pitch = was[0] + (pitch - was[0]) * CAM_EASE
            keep = keep if keep < was[1] else was[1] + (keep - was[1]) * CAM_EASE
        state._cam_pd = (pitch, keep, yaw, indoor)
    cam, _got = _try(pitch, keep)
    if sc is not None:   # (12-06, Galar's Route 1: on rising ground behind you the eye sat in the hillside - not in the
        ex, ey, ez = cam["eye"]   # line to you, so clip_eye let it be: kept a tile above the ground under it)
        try:
            g = sc.ground_under(ex, ez, below=py + lift)   # (the ground under the eye, not a canopy over it: 12-06, the Weald)
        except Exception:
            g = None
        if g is not None and ey < g + CAM_CLEAR:
            cam["eye"] = (ex, g + CAM_CLEAR, ez)
    cam["sky"] = not indoor
    if indoor:
        cam["indoor"] = True
    cam["clip"] = (0.25, max(THIRD["far"], sc.clip[1] if getattr(sc, "far_walls", False) and sc.clip else 0.0))   # (12-15: Area Zero's crater walls)
    if fog:   # (a map's "fog3d" {"color": [r, g, b], "near", "far"}: nothing drawn past its far - 12-06, Galar's Weald)
        try:
            col = tuple(int(c) for c in fog.get("color", (200, 200, 205)))[:3]
            near, far = float(fog.get("near", 6)), float(fog.get("far", 22))
            cam["fog"] = (col, near, max(near + 0.5, far))
            cam["clip"] = (0.25, min(THIRD["far"], far + 1.0))
        except (TypeError, ValueError, AttributeError):
            pass   # (nothing drawn past the horizon's haze: a low camera sees a long way, 12-06)
    return cam


_GAME_CAMS = None


def game_cams():
    """assets/data/game_cameras.json: {scene folder: {"cam": [pitch, distance, fov, look x, y, z], "areas": {scene:
    [[x0, y0, x1, y1, pitch, distance, fov, look height, turn, ease frames], ...]}}} - read from the games' own files
    (kanto_handoff/kalos_map_tools/xcamera.py: Pokemon X)."""
    global _GAME_CAMS
    if _GAME_CAMS is None:
        p = os.path.join("assets", "data", "game_cameras.json")
        try:
            with open(p, encoding="utf-8") as fh:
                _GAME_CAMS = json.load(fh)
        except (OSError, ValueError):
            _GAME_CAMS = {}
    return _GAME_CAMS


def _area_cam(sc, state, c):
    """The camera (pitch, distance, fov, look height, turn) where you stand: the map's own camera area you're in, else its
    base camera; eased toward it over the area's own frames, as the game does (Scene.cam_areas, 12-17)."""
    goal, ease = (c[0], c[1], c[2], c[4] if len(c) > 4 else 0.0, 0.0), 15
    if sc.cam_areas and state is not None:
        feet = getattr(state, "_dl_feet", None) or getattr(state, "_live_feet", None)
        try:
            fx, fy = feet() if callable(feet) else (None, None)
        except Exception:
            fx = fy = None
        if fx is not None:
            tx, ty = int(round(fx)), int(round(fy))
            for a in sc.cam_areas:
                if a[0] <= tx <= a[2] and a[1] <= ty <= a[3]:
                    goal, ease = (a[4], a[5], a[6], a[7], a[8]), a[9]
                    break
    if state is None:
        return goal
    cur = state.__dict__.get("_game_cam")
    g = getattr(state, "game", None)
    if cur is None and g is not None and g.__dict__.pop("_game_cam_carry", False):   # (over a seamless edge: on from the camera
        cur = g.__dict__.get("_game_cam_last")   # of the area you left, easing into this one's - 12-18, Kalos: Vaniville's edge
        if cur is not None:                       # turned 32.5, Route 1's way in 10, and the view snapped between them)
            state.__dict__["_game_cam_sc"] = sc
    if cur is None or state.__dict__.get("_game_cam_sc") is not sc:
        cur = goal
    else:
        k = 1.0 if ease <= 0 else min(1.0, 2.0 / ease)
        cur = tuple(a + (b - a) * k if abs(b - a) > 1e-3 else b for a, b in zip(cur, goal))
    state.__dict__["_game_cam"], state.__dict__["_game_cam_sc"] = cur, sc
    if g is not None:
        g.__dict__["_game_cam_last"] = cur
    return cur


def game_view(px, py, pz, sc, yaw=0.0, fog=None, indoor=False, state=None):
    """The scene's own game camera on you at (px, py, pz) (12-17, Jordan: "use the real game cameras for Johto, sinnoh,
    unova, kalos, alola ... the only modification is scroll wheel distance and angle control. don't do auto moving"):
    Scene.cam's pitch, distance, field of view and look offset, as the export took them from the game; turned by yaw (yours
    only: third_cam.swung), tipped by your drag and drawn back by your wheel. Never pulled in, raised or swung by what
    stands between it and you - you show through that, faint (YOU_ALPHA). Its near and far cut: the scene's own (render)."""
    c = [float(v) for v in sc.cam]
    pitch, dist, fov, _lift, _turn = _area_cam(sc, state, c)   # (a camera area of the map's own where you stand - Kalos)
    if _turn:   # (an area turned to frame its spot: the view's yaw - arrows by the screen, everyone faced to it)
        yaw += _turn
        if state is not None:
            setattr(state, "_dl_yaw" if hasattr(state, "run") else "_live_yaw", yaw)
    off = (c[3] if len(c) > 3 else 0.0, _lift, c[5] if len(c) > 5 else 0.0)
    if state is not None:
        from src.world import third_cam as _tc
        pitch = max(4.0, min(85.0, pitch + _tc.tilt(state)))
        dist *= _tc.distance(state, indoor)
    a = math.radians(yaw)
    ox, oz = off[0] * math.cos(a) + off[2] * math.sin(a), -off[0] * math.sin(a) + off[2] * math.cos(a)
    cam = follow(px + ox, py + off[1], pz + oz, pitch, dist, yaw, fov)
    cam["sky"] = not indoor
    if indoor:
        cam["indoor"] = True
    if fog:
        try:
            col = tuple(int(v) for v in fog.get("color", (200, 200, 205)))[:3]
            near, far = float(fog.get("near", 6)), float(fog.get("far", 22))
            cam["fog"] = (col, near, max(near + 0.5, far))
        except (TypeError, ValueError, AttributeError):
            pass
    return cam


def follow(px, py, pz, pitch_deg, dist, yaw_deg=0.0, fov=30.0):
    """A camera behind and above a point (tiles): looking down at pitch, from dist away, turned by yaw (0: from the
    south, looking north as the DS camera does)."""
    p, yw = math.radians(pitch_deg), math.radians(yaw_deg)
    back = (math.sin(yw) * math.cos(p), math.sin(p), math.cos(yw) * math.cos(p))
    eye = (px + back[0] * dist, py + back[1] * dist, pz + back[2] * dist)
    return {"eye": eye, "target": (px, py, pz), "fov": fov}
