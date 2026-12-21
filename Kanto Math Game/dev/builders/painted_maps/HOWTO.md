# Painting a region's Town Map in Hisui's style

How-to for any helper, another AI included (written 12-17 for Gemini). Johto is done and in the game. Do every other
region the same way, one region at a time.

## What Jordan wants

- Every region's Town Map looks like Legends: Arceus's map (`assets/graphics/region_maps/hisui/hisui.jpg`): a parchment
  painting with a teal sea and ink wave strokes, sandy shores inside a brown ink coast, soft olive land with darker woods,
  and a few big, soft mountains. It has sketched villages and landmarks, and cream clouds with a faint yellow-brown wash
  along their lower edges.
- Jordan's own words:
  - "take the true game map shape, then the art style of hisui". The shape comes from the region's own game art, never
    from the stylized world map picture in Downloads.
  - "the buildings on the maps should look more hand drawn like an artist sketch"
  - "the sketch should resemble the actual building". A landmark must look like the real one.
  - "Your work overrides the new kanto map". Kanto's FireRed pixel map is replaced too.
- Johto is the example. Look at `assets/graphics/region_maps/johto_painted.jpg`, then at its data:
  `dev/builders/painted_maps/johto.py`.

## The files

| File | What it is |
|---|---|
| `dev/builders/painted_map.py` | The painter, shared by every region. Change it only to add a landmark drawing (see step 6). |
| `dev/builders/painted_maps/<region>.py` | One region's data: places, routes, landmarks, and the colour rules that read its artwork. |
| `assets/data/map_points.json` → `region_maps` → `<REGION>` | The game's Town Map entry. `--wire` writes it. |
| `dev/checks/johto_painted_map_body.py` | Johto's in-game check. Copy it for each region. |

Regions still to do (the `region_maps` keys): KANTO, HOENN, SINNOH, UNOVA, KALOS, ALOLA, GALAR, SEVII, ORANGE, ORRE,
DECOLORE. Leave HISUI alone: it is the original. Paldea has no `region_maps` entry yet (it uses the world map), so it needs a
new entry and a `views` check. Ask the hub before doing Paldea.

## Steps for one region (Kanto as the example)

Work on your own branch. Run every command from the `Kanto Math Game` folder.

1. **Get the artwork.** Open the region's page on Bulbapedia (for example `https://bulbapedia.bulbagarden.net/wiki/Kanto`).
   - Click the region's artwork in the infobox, open the full-size file, and save it from the browser. Scripts are
     blocked there.
   - Prefer the newest main-series game's art of the region (Johto used HeartGold/SoulSilver's).
   - Keep the file outside the repo (`pokemon-games/sources/maps/`). It is a tracing source and is never shipped.
   - Shrink it to 1024 wide:
     `python -c "from PIL import Image as I; i=I.open('kanto_art.png').convert('RGB'); i.resize((1024, round(i.height*1024/i.width)), I.LANCZOS).save('kanto_1024.png')"`
   - Crop off any blank border first.
2. **Make the region's file.** Copy `painted_maps/johto.py` to `painted_maps/kanto.py`, then set:
   - `KEY = "KANTO"`
   - `FILE = "graphics/region_maps/kanto_painted.jpg"`
   - `ART = (1024, <height>)`
   - `ROUTE_PREFIX = "KANTO_ROUTE_"`
3. **Fit the colour rules.** `rules()` decides from the artwork's colours what is sea, what is highland (where mountains
   go) and what is snow. Each region's art uses different colours, so change the numbers. Look at the result with:
   `python dev/builders/painted_map.py kanto kanto_1024.png --masks masks.png`
   Blue is sea, green is land, brown is mountains and white is snow. Fix stray bits with simple boxes, as
   Johto's file does (`sea |= (yy > 560) & (xx < 300)`).
   - **Specks:** artwork with Pokémon drawn on it (Let's Go's Kanto) reads as dozens of little lakes and islands. Set
     `MIN_BLOB = 400`: lakes and islands smaller than that (in artwork pixels) disappear. Real small ones stay if you list
     a point inside each in `KEEP = [(x, y), ...]` (Seafoam Islands, Cinnabar, the Whirl Islands).
   - **Mountains the art doesn't show:** if the art is all green, `rules()` finds no highland. Place the ranges by hand:
     `HILLS = [(x, y, width, height), ...]`, ovals in artwork pixels (Kanto: Mt. Moon, Rock Tunnel, Victory Road and the
     Indigo Plateau's range, the range along the Johto border). `SNOWS` works the same way for snowy ground.
   - **A neighbour's land:** where two regions join by land, show the neighbour's edge as real land running off the map, not
     a label in the sea. Give it a margin (Kanto: `ML = 220`, no `COAST_LEFT`), draw it with
     `LANDS = [[(x, y), (x, y), ...], ...]`, polygons in artwork pixels that may go negative into the margin, and give it
     its own features from the neighbour's map: for Johto east of Kanto, the Mt. Silver range (`HILLS` + `SNOWS`), Route 27's
     coast and Tohjo Falls. Name it with `EXTRA_LABELS`. `SEAS` polygons do the opposite and turn land into sea.
   - **Woods:** `FORESTS = [(x, y, width, height), ...]` makes thick, dark woods with crowded pines (Viridian Forest).
   - `ML, MT, MR, MB` add sea around the art.
   - `COAST_LEFT`, `COAST_TOP`, `COAST_RIGHT` and `COAST_BOTTOM` close the land on that side. Otherwise the land runs on
     off the map, as Johto's north does under fog.
   - Where the real game shows a neighbouring region, run the land off that edge and name it with `EXTRA_LABELS`.
     Johto shows "Kanto" this way.
4. **Read coordinates off a grid.** Everything below is in the 1024-wide artwork's pixels. Make a gridded copy to read
   them from:
   `python -c "from PIL import Image as I, ImageDraw as D; i=I.open('kanto_1024.png').convert('RGB'); d=D.Draw(i); [d.line((x,0,x,i.height),fill=(255,0,0) if x%100==0 else (255,255,255)) for x in range(0,i.width,20)]; [d.line((0,y,i.width,y),fill=(255,0,0) if y%100==0 else (255,255,255)) for y in range(0,i.height,20)]; i.save('kanto_grid.png')"`
   Zoom in on parts of it to read positions.
5. **Fill in the data.**
   - `PLACES`: every town, as `(name, x, y, "city" or "town")`. The name is painted on the map.
   - `POINTS`: every key the region's Town Map has now. List them with:
     `python -c "import json; print(list(json.load(open('assets/data/map_points.json',encoding='utf-8'))['region_maps']['KANTO']['points']))"`
     `--wire` refuses to run if one is missing. Kanto's FireRed map has 56 points, including routes and caves, so place
     each on its own spot: a route somewhere along its trail, a cave where its entrance is drawn.
     Set the routes' points last, from the finished `ROUTES`: each at the middle of its own drawn trail, and the same in
     `ROUTE_AT`. No two places may share a point, or only one of them can be pointed at. Copy Kanto's check
     (`kanto_painted_map`), which tests this, and never drop a test because the new map fails it.
   - `SPOTS`: small names such as caves, forests and lakes.
   - `ROUTES` / `SEA_ROUTES`: **don't draw them by eye.** Once `POINTS` has the towns, generate them from the game's own
     Town Map grid, which knows every route's true path:
     `python dev/builders/painted_routes.py kanto kanto_1024.png --sea 19,20,21`
     (`--sea` lists the water routes; land routes are pulled onto the painted land, so finish `LANDS`/`SEAS`/`MIN_BLOB` first.) Paste its output over `ROUTES` and `SEA_ROUTES`. The painter's route report then
     prints any problem left: a trail over water, a loose end, or two trails on top of each other. Regions without a grid
     (all but Kanto today) still draw routes by hand: follow the roads in the artwork, end each route exactly on a town's
     point or another route's point, and never let two routes share a stretch.
   - Land trails are lists of points. `SEA_ROUTES`: dashed lanes over water. `RIVERS`.
   - `LANDMARKS`: `(kind, x, y)`, with (x, y) the bottom middle of the drawing.
   - `TOWN_STYLE`: `"trad"` (thatched, as in Ecruteak), `"block"` (city blocks, as in Goldenrod), or the default
     houses. Every town gets a red-roofed Pokémon Center and a blue-roofed Mart.
   - **Names** (12-20, Jordan: "Use Fondamento"): the game writes them itself, in Fondamento, over a picture with none on it
     (`src/states/map_names.py`), and finds each its own room by its town. `--wire` saves them from `PLACES`, `SPOTS` and
     `EXTRA_LABELS`; only the preview has them painted on, so names touching there are fine. Leave `SHIFT = {}`. A 4th value
     in `SPOTS`, an area key, keeps a secret place's name back until you've been there (Kanto's Cerulean Cave).
   - `CLOUDS`: `(x, y, width)` in map pixels. A negative y counts from the bottom. Put them over the places not yet
     reached and in the sea's corners, as Hisui's map does.
   - `BIG_PEAKS` and `CAP_NEAR`: one great snowy mountain, and snowy tops on the peaks near it. Use them only where the
     region has one (Johto's Mt. Silver; Kanto has none, so leave both empty).
   - `ROUTE_AT`: where each route sits, for the roaming Pokémon. Only regions in `src/world/roamers.py` `MAP_AT` need
     it (Kanto, Sinnoh, Hoenn, Kalos). Leave it empty for the others.
6. **Landmarks.** Every cave and tunnel gets `("cave", x, y)`: a rocky hill with its dark mouth. `painted_routes.py` prints a
   `CAVES` list from the game's grid (Kanto); add those to `LANDMARKS`, moving any that land in a town. The kinds already
   drawn in `painted_map.py` `landmark()` are:
   - `tin`, a nine-tier pagoda; `burned`, a charred hall; `sprout`, a pagoda in a pond;
   - `lighthouse`, a tower block with its lamp; `radio`, a stepped spire with an antenna;
   - `park`, a round lawn; `ruins`, stone chambers; `rocks`, sea rocks with a whirlpool.

   For a new building, such as Kanto's Silph Co., Celadon Department Store, the Pokémon Tower, the Power Plant or the
   S.S. Anne, add an `elif kind == "...":` branch. Copy the nearest existing one and use `box3`, `eave_roof` and
   `sketch` so it looks hand-drawn. First look at the real building in the region's artwork or the game, then match its
   shape and colours. Do not draw a generic tower.
7. **Preview and compare.** Run:
   `python dev/builders/painted_map.py kanto kanto_1024.png kanto_painted.png`
   Look at it beside `hisui.jpg` and beside the region's artwork. Check that:
   - the coast matches the game;
   - every town is on its spot;
   - no label covers another;
   - the landmarks look like the real ones;
   - the clouds don't hide a town.

   Send Jordan the side-by-side before you wire anything.
8. **Wire it in** (after Jordan says yes): `python dev/builders/painted_map.py kanto kanto_1024.png --wire`
   - This writes the picture and the `map_points.json` entry.
   - The old picture and points are kept as `pixel_file` and `pixel_points`, for code drawn on them: Hoenn's soaring and
     the Sinnoh Poketch already read those.
   - If it prints `roamers.MAP_AT`, copy those numbers into `src/world/roamers.py` for the region (Kanto's are `KANTO_AT`,
     so give them the same `KANTO_ROUTE_*` keys).
   - **Kanto only:** its FireRed map was drawn by `src/states/frlg_map.py` (squares, heads, wings). With `"look": "painted"`
     that code no longer runs and the general marker drawing takes over. Section 1 of `dev/checks/town_maps_body.py`
     checks the FireRed map; rewrite it for the painted map, as Johto's check does.
9. **Check it.**
   - Copy `dev/checks/johto_painted_map_body.py` to `kanto_painted_map_body.py`. Change the region, the town keys, the
     playthrough save (`kanto_playthrough`, an early-ish save) and the places it points at and flies to.
   - Add its line to `dev/checks/suites.txt` and its count to `dev/checks/baseline.tsv`.
   - Run `bash dev/checks/run.sh kanto_painted_map`, plus the suites that read the region's map:
     - all regions: `town_maps`;
     - roaming Pokémon: `kanto_events`, `johto_events`, `sinnoh_gaps`, `hoenn_side`, `kalos_g3`;
     - Hoenn: `hoenn_soaring3d`.
   - Each must end `##### 0 failures`.
10. **Credit it.** Add a `CREDITS.md` line like Johto's ("Johto's Town Map"). Name the artwork the shape was traced from.
11. **Commit** on your branch, then send the hub the commit, the checks and the shared files touched. The hub merges.

## Tips

- A painting takes about 8 seconds. `--masks` is instant, so get `rules()` right first.
- Names: at most about 30 a map, or they crowd at the size the game shows.
- Woods come from noise (`forest_field`) plus the region's `FORESTS`. Keep the painter shared: put region things in the
  region's file.
- Keep the land off the frame where the game has sea: set `COAST_RIGHT`/`COAST_BOTTOM` (and the margins `MR`/`MB`) so a
  shoreline shows. Let land run off an edge only toward a neighbouring region, and name it with `EXTRA_LABELS`.
- Keep each region's file self-contained. Every region should look like the same artist drew it.

## Lessons from Sevii (12-20): check these on every region

- **Trace real land, not route blocks.** A Town Map that draws routes as coloured bars draws water routes the same way: traced,
  they become land that isn't there. Use artwork where land and water differ, and compare each island or coast with the game.
- **Water routes** go in `SEA_ROUTES` (pale dashes), land ones in `ROUTES`. Don't invent ferry lines, least of all to secret places.
- **The region's famous mountain or building must stand out.** Mt. Ember is a volcano, not a cave mark. Add a landmark kind to
  `landmark()` if none fits (there: `volcano`, `crags`, `villa`, `pillar`, `trainer_tower`). Nothing may hang off the shore.
- **Check each name against the area links** in `assets/data/*_area_data.json`: a name on the next island along is easy to miss.
- **Small islands:** draw them bigger where they are (`GROUPS` in `sevii.py`), or the names crowd over empty sea.
- **`POINTS` needs every area of the region**, not just its towns. Secret places: a 4th value in `SPOTS` (the name) and the key in
  `HIDDEN` in `src/states/frlg_map.py` (the marker).
- **A map that is part of another region** (Sevii, Decolore: `sub_views` in `map_points.json`): `--wire` adds every place in `POINTS`
  and `VIEW_KEYS` to it, so the Town Map and the Pokedex open there on this map. Check it from an area that isn't a town.
- Copy `dev/checks/sevii_painted_map_body.py` for islands, `kanto_painted_map_body.py` for a region of land.

## Lessons from Orange (12-20)

- **Look for the source game's own Town Map first.** Our picture may be from another game (Orange's was). A FireRed hack keeps
  FireRed's place grid at 0x3f2490, so every place and route has its square; the picture may have moved: follow FireRed's pointers.
  `T()` in `orange.py` turns a square into a spot on the picture, so nothing is placed by eye.
- **Test placement before showing Jordan:** `python dev/builders/painted_look.py <folder> <art.png> <named.png> <region>`. Every list it
  prints must be empty (a place that truly has no land, such as a floating town or a dive spot, is the only exception: name it).
- **Marks and drawings aren't land.** Leave out town squares, trees and hills drawn on the source (`OFF`) and give each town its own
  ground (`ROOM`), or they become bumps on the coast. Islets closer than about a third of a square run together: part them.
- New in the painter, off unless a region sets them: `TREES = "palm"`, `LANES_AT_SEA = True` (dashes stop at the shore), `SANDS`
  (deserts), and the marks `snow_peak`, `great_tree`, `whirl`, `stadium`.
- **After changing the shared painter, repaint every finished map** and compare it with the file in the game: they must be identical.
- A name that lands nearer the next island than its own, or over a landmark: move it with `SHIFT`.

## Lessons from Orre (12-20)

- **A 3D game may hold a 3D world map.** XD's is a model on the disc: seen from above it gives the coast, the ground and every place's
  spot (`kanto_handoff/orre_rom_tools/orre_world_map.py`). Look for one before tracing a picture.
- **A region where every place has its own landmark** draws them in its own file: `MARKS = {kind: function}` (see `orre.py`, `@mark`), so
  the shared painter stays as it is. Sketch each from the game's own model or picture.
- `ground(r, g, b)` in the region's file gives desert, forest and bare rock from the tracing colours. With it, woods stand only in the
  forest, mountains are bare rock, and no pines grow in the sand.
- **On a sketch's tile, a see-through pen cuts a hole** and the ground shows through: use solid colours, paler for a lighter line.
- A place too far out to fit (Citadark Isle) can come closer, but say so in the file.

## Lessons from Sinnoh (12-20)

- **The DS games hold a place grid** (Platinum: `data/tmap_block.dat`, 30 x 30): `g(x, y)` in `sinnoh.py` turns a square into a spot on the
  picture. Look for the same table in Black 2 before placing anything by eye.
- **A map cut off at its frame** needs its edges closed: round them into capes with `SEAS`, never leave straight cuts.
- **A crowded region:** set `NAME_SIZE` (Sinnoh .84), give up printed names for small spots that have a building, and move a town's name
  with `SHIFT` (towns only; a spot's name moves by its own place in `SPOTS`). Look at the real screen: a name can pass the test and still
  stand under the next town.
- `SNOWFIELD = True`: snow on flat land, with snowy pines. `PEAK_BEHIND = True`: a great peak is drawn before the towns at its foot.
- **Who else uses the old map's spots?** The Poketch keeps the pixel map, so its roaming Pokemon need the old spots (`POKETCH_AT` in
  `src/world/roamers.py`). Search for `roamers.markers` and `pixel_points` before wiring a region.

## Lessons from Unova (12-21)

- **No Town Map in the file?** Trace the land from the games' own artwork as polygons in the region's file (`LANDS`, `SEAS`), and compare
  the towns with the game's world grid. Say in the file's first lines what it was traced from.
- **Every area needs a spot.** A cave's floors go in `SAME` (floor -> its cave: the map shows you there); places of another time go in
  `ERAS` (Unova two years ago), shown only while you're there. `region_map.all_points` gives every area's spot.
- `TOWN_STYLE "none"`: a city drawn wholly as a landmark (Castelia). `BARE`: ground with no pines (the desert).
- Two places on one spot (Black City / White Forest): `unova_city.standing` says which one shows.

## Lessons from Kalos (12-21)

- **`CLEAR = True`** in the region's file: `--wire` saves each landmark's box (`pictures`), and the game keeps its names off them. Use it for every new region.
- The game lays the names out itself, at its own size: look at `look.png`, not only at the picture with names on.
- `AUTUMN`: ovals of gold ground with round orange trees. `SNOWFIELD`: a whole district under snow.
- A city of many parts (Lumiose's streets, gates, Wild Zones): every part in `SAME`, so the map shows you at the city.
- A place in `frlg_map.HIDDEN` still shows while the story sends you there.

## Lessons from Alola (12-21)

- **The important landmarks are enough** (Jordan): not every place needs a picture or a name.
- **A place that isn't on the region's map gets no spot** (Festival Plaza, Ultra Space: nobody flies there). The map still opens on the region from there. This goes before "every area needs a spot".
- Islands: lay the game's own island pictures out larger and closer, so the sea isn't empty; `lane()` in `alola.py` bends ferry lanes round the land.

## Lessons from Galar (12-21)

- **A Switch game's Town Map screen** has its painting and a layout with a named spot for every zone: read both (`galar_rom_tools/swtownmap.py`), then nothing is placed by eye.
- A tall region: stretch each axis on its own (`S()` in `galar.py`), and say so in the file.
- Land the screen leaves out (expansions): draw the game's 3D ground from above (`swtop.py`) and trace that.
- Trace onto flat colours (sea, land, snow): buildings and clouds drawn on the source never become lakes or islands.

## Lessons from Paldea (12-21)

- **No coast on the game's map means no island** (Kitakami is a valley inland): run the land off the edge or paint woods round it, never a shore along the walkable edge.
- New land reshuffles the scattered hills over the whole picture: look at all of it again, and set the module's `SEED` if one falls on a landmark.
- **An open-world game** has its map as tiles: stitch them, find the metres a tile covers, and every place's spot comes from the game's own coordinates (`P()`, `K()`, `B()` in `paldea.py`: one function for each land).
- The game's map screen may keep a photo of each place (`ymap_pic_mission`): sketch landmarks from those.
- Many floors under one place (Area Zero): one spot, the rest in `SAME`.
- A landmark as wide as a town's name (the crater) goes in `OPEN`, so names may stand on it.
- A region with no map of its own yet: `--wire` makes its `region_maps` entry; check Fly picks and lands.

## Lessons from Hoenn (12-21)
- Artwork whose land touches its frame leaves thin strips running off the map: cover each such edge with a `SEAS` box.
- A landmark city (Sootopolis, Fortree) takes `TOWN_STYLE` "none": the drawing is the town, no houses round it.
- Draw from the game's own map of the place, never from its name; keep it no wider than the island it stands on.
- Drawings go in the region's own file (`@mark`), never in the shared painter. `ASH` ovals paint volcanic ash.

## The world map (12-21)

`dev/builders/painted_world.py` lays every region's painted map on one sheet (AT: scale, a point of its map, where it goes). After a region's map changes shape, delete its `<sources>/maps/world/<region>.npy` and run `--wire`: the game's World page (`src/states/world_map.py`) reads each region's boxes and parts from map_points.json's "world", and puts you there only while that region's map file is the one the world was painted from.
