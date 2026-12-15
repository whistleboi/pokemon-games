# Galar roadmap

Status (12-03): **PLAN ONLY** - nothing built. Galar goes from menu style to **walkable from Jordan's own Pokemon Shield
file**, the way Hisui was (ROADMAP_HISUI.md: step 0 tools, a pilot, batches in story order, close-out). No pilot build
until Jordan answers `questions/GALAR.md` 1-10.
Branch: `region/galar` (from main be81f284f). Main session: this roadmap, questions, the pilot's game side, merges.
Helper (when Jordan says go, questions 10): galar-2 on `region/galar-ahead` - step 0 first, then one batch ahead.
Copy of this file + the questions committed on region/galar in `dev/galar/` (this folder is the live copy).
Source: `C:\Users\Dad\Desktop\pokemon switch rom\Pokemon Shield [01008DB008C2C000][v0][US].nsp` (v1.0.0, 10.2 GB),
unpacked with the keys in Ryujinx's system folder (Jordan's own Switch, as Hisui). **Probed 12-03:** hisui_rom_tools'
`plafs.py` opens it unchanged (base NCA + ticket, 41,702 RomFS files). The two DLC NSPs on the Desktop are 150 KB each:
licences only. Isle of Armor / Crown Tundra maps ship in the game's **update** (v1.2.0 / v1.3.x), not on disk
(questions 2). No Sword file: Sword's differences come from pkNX tables / walkthroughs (questions 3).
Look (carried from Hisui): **live 3D from Shield's own ground and models, 2D fan sprites on it**, camera B
(58 / 28 / 30, already the only live camera everywhere), follower 2 tiles back, sprites scale but never stretch, areas cut
by the game's own named places. Story: Sword/Shield to Leon, post-game, Battle Tower (+ DLC if questions 2). Levels:
SwSh (fixed, canon_levels). Dex: questions 9. Start: own region at a new game (Postwick) - REGION_START.GALAR exists from
the menu era (questions 4).

## Agreed (Jordan 12-03 by cards, questions/GALAR.md 1-11)
- 1 Ryujinx's keys (his own Switch) unpack Shield. 2 Main game first; Jordan dumps the Shield update later -> DLC =
  batches 10-11. 3 ~~Shield is the base, with Sword's exclusives added~~ -> **12-06 Jordan: a Sword / Shield pick at the start** (like
  Kalos / Alola). **Built 12-06:** src/world/galar_version.py (flag galar_version; old saves = Shield) + the pick screen
  src/states/galar.py; Sword: Bea (Stow) and Gordie (Circhester) in their own halls from Shield's file (rooms
  "become" theirs; gym_swaps "flag_is"), their Gym Trainers, teams, badges (FIGHTING / ROCK), TMs; Bea in the finals;
  the Rusted Sword, Zacian in the mist; Stow's Fossilized Birds and Hatenna trade, Circhester's Throh trade and TM Icy
  Wind, Ballonlea's TM Hex; wild pools by side (dev/builders/galar_version_pools.py: exclusive pairs swapped, 18
  pools, the Wild Area's parts). Check: galar_version. Batch 9: Zacian + Sordward (Sword) / Zamazenta + Shielbert.
  Left: Gym uniforms, Bea / Gordie sheets (stand-ins), Sword's own Wild Area tables from encount_k (swap for now),
  the Route 6 hidden Fossilized Dino (hidden items can't vary yet).
- 4 Galar has its own start at Postwick, its own team and storage; the menu-era Galar is retired once the walked one
  replaces it. 5 Everything: story, post-game, Champion Tournament, Battle Tower.
- 6 Built: **Dynamax / Gigantamax**, **Max Raid dens on the Wild Area** + **Wild Area weather changes the wild
  Pokemon**, **Rotom Bike**. Not for now: Camp / curry, Watts. The Digging Duo dig at Bridge Field for $1000 (12-08, galar_dig.py, Galar 2: Sword's second Drake fossil) until Watts are built.
- 7 Tiles are **2 m outdoors, 1 m in rooms and Gyms**; the measurement picture (Postwick at 2 m) is shown before the pilot.
  8 The Wild Area is cut by its named zones. 9 The Galar dex (400).
- 10 Helper galar-2 on step 0 (brief: side-session-notes/galar2_step0_brief.md). 11 Jordan gathers sheets; exact names
  come from the file first (0h); stand-ins only until close.
- Status: step 0 + pilot plan GO (12-03).
- 12-06 step 0 tools done (galar-2, region/galar-ahead 550a0e1da, merged into region/galar): 0a-0h in
  kanto_handoff/galar_rom_tools (README lists each, with what the file holds); suites galar_tools 10 + galar_live3d 4.
  Cuts: Postwick 38x29, Route 1 15x31, Wedgehurst 34x38 tiles of 2 m. Gaps: item-ball contents are in the scripts, not
  the placement; some trees draw grey impostor cards; doors / gates / signs not exported yet.
- 12-06 (Jordan by card, via the hub): **2 m tiles OK'd** from the measurement picture, and the **pilot cuts OK'd**:
  Postwick, Route 1, Wedgehurst. galar-2 exports the pilot; this session merges its tip, then builds pilot step 3.
- 12-06 Pilot export merged (galar-2 e4c5fb868): assets/sw_3d G_POSTWICK 38x29, G_ROUTE_1 15x29, G_WEDGEHURST 34x38
  (21 MB compact) + dev/builders/town_maps/galar_geo.json (Hisui's shape). Engine: e42738953 "sw_ground/" scene kind
  (shared, quick set green; sent to the hub for main). Next: galar-2 rooms at 1 m + warp arrivals + doors / signs; this
  session town_maps/galar.py + galar_story.py (pilot step 3).
- 12-06 **Pilot walked** (10297ea51; engine 2d5ba57b1 SET_ADULT gl_ 54 px, sent to the hub for main): a new Galar game
  wakes at home in Postwick -> Mum -> Hop outside -> Route 1 -> Wedgehurst, Leon's arrival -> Hop's garden, Leon's three
  (Lv 5) -> Hop's battle (counter-pick) -> Leon's word. Nine rooms with doors, the file's townsfolk at their own spots,
  Route 1's wild table from the file. Route 2 / Wild Area open after Hop's battle (menu till batch 1); the Weald gate shut.
  Story lives in town_maps/galar.py scenes + story_events galar_* (no galar_story.py needed yet). Suite galar_pilot 26/0.
  Stand-ins (kx_ townsfolk, Mum = kx_woman, Hop's mum = kx_woman_1) until sheets come; gl_ sheets: galar_people.py (12;
  Bea cut by hand at batch 6). Left for later: PT_MARKERS stretch (when Checks adds the shared base), Journal lane card,
  Galar dex 400 into REGION_START, item-ball contents (scripts), the player's own Galar walking sheet.
  Checks (12-06): OK as is; when galar_playthrough exists, trim the pilot to what it can't show (scenes, the starter
  pick, the shut gates). Tell Checks when galar_pilot reaches main - it sets the baseline.
- 12-06 (Jordan, via the hub): **Galar is built for the behind-you camera** (Systems' THIRD: pitch 24, dist 8.5, lift
  1.3, fov 55, ahead 2, far 60; play_cam(px,py,pz,sc,yaw) turns with you, src/world/third_cam.py, clip_eye at walls), not
  Hisui's north-facing PLAY_CAM (58,28,30). Galar already draws through play_cam, so it comes with Systems' merge into main.
  (1) galar_live3d lines 30/34 move to play_cam/THIRD as johto/sinnoh/unova_live3d did: sample the lower view, turn
  the player into the place, allow a tenth sky slivers - after Systems reaches main. (2) Exports keep everything a low
  camera sees to ~60 tiles in every direction (hills, tree lines, far sides of buildings), with no edge holes in any direction
  (told galar-2, with batch 1's go). (3) Every area is checked in-game with this camera, a screenshot facing each of the 4
  ways, before it's done.
  Revised 12-06 (Jordan, main 88de14f92): towns, cities and rooms keep the camera south of you looking north
  (third_cam.fixed, area_type town/city or indoor); only routes and dungeons turn behind you. So a town or room needs
  only the north view; routes, caves and the Weald still need all 4 (galar_live3d _TOWNS, 22bd4e53c). You face 8 ways.
- 12-06 **Batch 1 export merged** (galar-2 ccb5ebd60, fast-forward): ROUTE_2 (z_r0201+z_r0202), ROUTE_2_LAKESIDE,
  SLUMBERING_WEALD (all of a_d0101, trails opened, both doors, 5 people), MAGNOLIA_HOUSE + _2; every scene keeps a 60-tile
  ring, the pilot re-exported the same way; grey tree cards gone (billboard shader skipped). galar_live3d 24/0, every map
  shot from its middle facing 4 ways (looked at: ground + horizon all round). Scenes 12-15 MB outdoors.
  Open for the game side: the Weald's east trail end (104,85) has nothing past it in the file (Shield fogs it) -> give the
  Weald fog when it's walked; 2 of its 7 items lie off the path; a hidden item at area tile 137,185 falls in Wedgehurst's
  box (place it by hand); Route 1's east edge facing north puts camera B inside the hill (camera collision with terrain:
  Systems' clip_eye, not the export). Next: batch 1's game side (town_maps/galar.py: Route 2, Magnolia, the Weald + Zacian
  scene; gates opened from the pilot's bars).
- 12-06 **Batch 1 walked** (0ee1d3af1): crash -> Slumbering Weald (Hop, 3 wild at Shield's spots, the mist battle:
  src/world/galar_story.py MistBattle, Zamazenta as ?????, untouchable, 3 turns) -> Leon takes you home -> Wedgehurst lab
  (Leon + Sonia: Pokedex; Route 2 opens) -> Route 2 (Leon's 20 balls, Jake / Lauren / Benjamin, items + hidden, grass wild
  from Bulbapedia's Shield tables) -> Magnolia's (Hop battle 2, endorsement, Wishing Stars, Dynamax Band) -> station (Hop's
  TM032 Swift, Mum, the train to WILD_AREA's menu). Fixed from the walkthrough: Hop takes the starter WEAK to yours and
  leads with Wooloo; walked Route 1 had no grass encounters. galar_pilot -> galar_story 49/0 (Checks told).
  Lesson: on a walked route, a scene after a battle needs a zone trigger ("enter" doesn't replay - the route resumes).
  Open: Weald canopy + rooms under the low camera (Systems), room far walls (galar-2), Weald fog3d (Systems), player
  Dynamax in battle (galar_engine; the band is a key item for now), Mum's Camping Gear left out (camp = no, Q6).

## Pilot plan (after step 0's 0a-0e and the measurement picture)
1. galar-2: Postwick / Route 1 / Wedgehurst cut out of their field area(s) by place name; a block-out picture of each +
   the 2 m measurement picture -> Jordan OK (hub card).
2. galar-2: export the three maps + rooms (your house, Hop's house, Wedgehurst Center, station, lab path; 1 m) with
   doors from the file's warps, tall grass, walls; galar_tools / galar_live3d green.
3. This session: engine card to main first (scene_of "sw_3d/", REGION_START.GALAR -> walked Postwick, hidden until the
   pilot plays), then `town_maps/galar.py` + `src/world/galar_story.py`: Mum, Leon's arrival, the starter pick, Hop
   battle 1, Route 1's trainers + wild (file tables), Wedgehurst to the Route 2 gate (shut). People from 0h's names;
   stand-ins logged.
4. Checks: suite `galar_pilot`, PT_MARKERS for the pilot's missions, a playthrough stretch from a save. Then the Journal
   lane card, Region Checklist cells, and a tip to the hub.

## Menu-era Galar (kept until the walked region replaces it)
- REGION_START.GALAR, own starters + opening (10-18); dex audit 96/96; Max Raid dens (`MAX_RAID` table + per-area
  `max_raid_den`, 5% Gigantamax slot); unpicked starters at 6% pre-League (10-23); title -> Postwick check (11-17).
- Data: `assets/galar_area_data.json`. One area tagged `subregion: "HISUI"` - goes with the rewrite.
- Old open items folded into the batches: Team Yell / Rail Staff stand-ins (People), Hop at Galar Mine No. 2 (batch 4).

## Lessons carried over (ROADMAP_HISUI, memory notes)
- Block-out pictures (top view + the game's named places + our cuts) shown to Jordan before each area is built.
- Live 3D: models made for one camera break under ours - holes, missing back faces, sky past edges; draw the neighbour
  as scenery at every edge, check every place from many angles and walk it (UNOVA_BATCH_CHECKLIST 6b).
- Textures can decode flipped (Trinity's V ran up): check a known texture (signs, stairs) first.
- Only compact scenes are committed (Hisui's 101 MB history had to be squashed). Pictures 256 px, ground painted from the
  game's own layers (Jordan's pick 12-01).
- Check a place in the walker the game hands out (`PlayState(g)`), not opened as a town; door arrivals land at the room's
  way out; `unova_figures.py <region>` after people change.
- Lean checks (feedback_lean_checks): the batch's suite + galar_tools / galar_live3d + `run_par.sh quick` when shared
  code changed. Playthrough **stretches from saves** with the shared `playthrough_saves_lib` (stops at once if a save is
  missing); a quick `PT_MARKERS` marker check per mission; no long runs unless asked (feedback_full_playthrough).
- Merge into main only through `kanto_handoff/merge_main.sh`; each green tip to the hub. Issues to the hub.
- **Checks stay lean with the Checks branch (Jordan 12-06):** before adding a suite or a batch of checks, tell
  region-checks what it covers; no suite for a one-off (fold it into galar_pilot / the batch suite or a shared helper),
  no check that repeats one a shared suite already runs (doors, live3d table, playthrough markers). Suites agreed
  with Checks (12-06), about 8, never per-batch suites (Hisui ended with 19): galar_tools (file cache, skips without it,
  seconds), galar_live3d (map tables via the shared dev/checks/maps3d_lib.py), **galar_maps** (map data + walking, one
  table row per batch), **galar_story** (one section per batch, only what the playthrough can't show: puzzles, scenes;
  galar_pilot folds into it once batch 1 lands), galar_canon, canon_species_galar (canon_species_lib.py), galar_engine,
  galar_playthrough (generated from kanto_playthrough_body.py: playthrough_saves_lib, saves at the stop mission,
  `run.sh patch:galar:<AREA>`; gates are proved here + galar_maps, no galar_gates). Each new suite's one-line purpose
  goes to Checks first; a suites.txt line each; Checks sets baselines.
- Close only when: every place walkable, Region Checklist column all yes / n/a, Journal complete, encyclopedia
  walkthrough complete (feedback_close_criteria).

## What Shield's file holds (probe 12-03; step 0 confirms)
- Field: **12 big outdoor areas** `a_0101 .. a_1201` (+ `a_0802`, `a_1106`) - towns and routes share an area, so our
  maps are cut from them by named place; **the Wild Area** `a_wr0101` (+ `_s0101`); battle stages `a_btl01..41`, each
  naming its home (`a_btl02_r0101` = Route 1, `a_btl25_wr01` = Wild Area) - our battle backgrounds.
- Rooms: `a_<place>_<kind><nn>`: places c = city, t = town, r = route, d = dungeon (d01-d06), pl (pl0101/0102/0110),
  tr / bt (Battle Tower?); kinds g = Gym (g01xx front, g02xx, gx10 pitch), i = house / room, pc = Pokemon Center,
  s = shop, h = hotel, b = ? (names from the text in 0a).
- Per area: `bin/archive/field/area/{other,shader,texture}/a_*.gfpak` (GFLXPACK: gfpak.py) + loose
  `bin/field/model/a_*/*.gfbmdl` / `.gfbmdli` (instanced; `coord_encountweed` = tall grass).
- Resident: `placement.gfpak` (pkNX's SwSh placement zones: objects, NPCs, items, warps, wild spawns), `terrain.gfpak`,
  `instance_obj.gfpak` (13 MB), skybox, lightpreset, data_table; `bin/field/param/symbol_encount*` (overworld wild
  Pokemon), `bin/appli/townmap`, `bin/trainer/*` (315 trainers), `bin/script/amx`, `bin/message/English`.
- Models are **GFBMDL** (Gen 8's older format, before PLA's Trinity): a new reader, the one big new tool.
- **12-06 (galar-2, side-session-notes/galar2_step0_findings.md):** units are cm; V runs up (as PLA). Shield ships **real
  collision**: `a_XXXX_00_floor.gfbcol` = the mesh you can stand on, tagged by surface (dirt, cobbles, grass, lawn, rock,
  pond, river...), + `_wall.gfbcol` sheets (plain, surf edge / entry). The walk grid = floor (not water) under the tile
  and no wall across it; no geometry guessing. **The pilot is one field area, a_0101** (Postwick, Route 1, Wedgehurst +
  station, Route 2, Slumbering Weald); zones named by FNV-1a-64 of "z_t0101" etc. Paths are 4-8 m = 2-4 tiles at 2 m.

## Step 0. Tools (helper's first job; folder `kanto_handoff/galar_rom_tools/`)
Carried from `hisui_rom_tools` (imported, not copied): plafs (NSP / NCA / RomFS - add Shield's paths, and the update's
BKTR patch when it exists), gfpak + ooz (Oodle), bntx (BC1-7), pltext (Gen 8 text), fbs / fbpeek (pkNX schemas - SwSh's
are in pkNX too), plview (live3d offscreen), plblockout's picture style. No new downloads expected.
- 0a `swfs.py`: Shield's RomFS listing / extract to a cache outside git; place names so every area code has its name.
- 0b `gfbmdl.py`: GFBMDL models + materials + `.gfbmdli` instances (pkNX / Switch-Toolbox layouts as reference only).
  Check a sign's texture first (flip).
- 0c Ground: how SwSh stores the ground (terrain.gfpak tiles vs one model per area) and where you can stand (collision /
  navmesh) - **the biggest unknown**. Fallback: the walk grid from model geometry, as plagrid did.
- 0d `swplace.py`: placement zones -> people (with story flags), items, hidden items, warps / doors, wild symbol
  spawners, Max Raid dens, Gym puzzle objects.
- 0e `swexport3d.py` -> `assets/sw_3d/<name>.npz` (compact format, camera B); `swgrid.py` walk grid; `galar_import.py`
  PLACES -> `dev/builders/town_maps/galar_geo.json`.
- 0f `swcontent.py`: trainers + teams, items, per-area wild tables (Wild Area by weather), dens.
- 0g `swmusic.py`: area BGM (Wwise, as plamusic) - Postwick / Route 1 / Wedgehurst first.
- 0h `swpeople.py`: every area's people (label, model) -> `galar_check/PEOPLE_LOOKS.md` (feeds People).
- Suites `galar_tools`, `galar_live3d` (lean; lines in suites.txt).

## Engine / main cards (shared; on main first)
- `scene_of` "sw_3d/" + loader; REGION_START.GALAR rewired to the walked Postwick; menu-era Galar retired after the
  pilot (as Hisui's item 5). Already there: compact live3d, camera B, follower gap, overworld wild + MATH catch, swarm-on-
  the-map battles, walkable Gyms, BP facility, Hall of Fame.
- New only if picked (questions 6): **Dynamax / Gigantamax** (3 turns, Max Moves) in Gym / League / raid battles; **Max
  Raid dens on the Wild Area map** (menu-era MAX_RAID moves onto real dens); **Rotom Bike** on the shared rides (water
  later); **Wild Area weather** per zone; Camp / curry, Watts, Digging Duo.

## The batches (Sword/Shield story order; each closes its "not done yet" list before the next)
Each batch: places walked (block-out OK'd first), story, trainers / items / hidden items / wild spawners there, its Gym
walkable with its mission (feedback walkable Gyms), music, Journal chapter (Journal lane card), checks, encyclopedia notes.
- **Pilot - Postwick + Route 1 + Wedgehurst:** your house (Mum), Hop's house, Leon's arrival + the starter pick
  (Grookey / Scorbunny / Sobble), the first Hop battle, Route 1's wild + trainers, Wedgehurst (Center with its Mart
  counter, the station, the way to Route 2), the Slumbering Weald gate (shut). Block-out first, then build. Suite
  `galar_pilot` + a PT_MARKERS stretch.
- **Batch 1 - Route 2, Professor Magnolia, Slumbering Weald, the train:** Magnolia's house + Sonia, the Weald's mist
  battle, Hop battle 2, Wedgehurst station.
- **Batch 2 - Wild Area south + Motostoke:** Rolling Fields, Dappled Grove, Watchtower Ruins, East / West Lake Axewell,
  Axew's Eye, South Lake Miloch, Giant's Seat, Motostoke Riverbank; Motostoke (Budew Drop Inn, the opening ceremony,
  Rose), Marnie + Team Yell, dens (if picked).
  **Built 12-06:** the Wild Area south as ONE walked map (306 x 259, its 11 parts each with Shield's own grass and
  fishing table per weather - wild_parts, dungeon._part_tables), the Wild Area Station (shop, Poke Dolls), Sonia + Hop's
  Box Link, 8 item balls + 114 hidden items, Breeder Chloe; Motostoke (86 x 118) + 15 rooms: Sonia at the gate, the
  Center, Leon's present (the starter's type item), sign-up, Bede, Team Yell x3 at the Budew Drop Inn (Hop's tag battle,
  Marnie), the night's rest, the opening ceremony (Rose, Leon), Hop's battle by Route 3; 5 balls + 8 hidden items.
  Left out for now (with why): the Dappled Grove ball (no spot on our map yet), the roaming Pokemon you see in the grass
  (next: walking spawners), the Rotom Bike lakes (bike comes later in the story), the badge level cap (Lv 20 catch
  limit - the game has no catch caps yet), TR13 / the trade NPC / Max Raid dens (dens not picked), Kabu's Gym (batch 5),
  Route 3 (batch 3).
- **Batch 3 - Route 3, Galar Mine, Route 4, Turffield (Milo, Grass):** the Wooloo-herding pitch, Bede, the geoglyph.
  **Built 12-06:** Route 3 (98 x 33; 6 trainers where Shield stands them; Sonia's heal + Escape Rope; the camper's
  Cheri Berry; 4 balls + 4 hidden; its west end reached only through the mine, as in Shield), the Galar Mine (4 workers,
  Rose's secretary, Bede at the far end; 3 balls + 7 hidden; each door back out by its own), Route 4 (6 trainers, Milo
  after his Wooloo; 5 balls + 10 hidden), Turffield (61 x 46) + Center, stadium, the mission field and the pitch: sign-up,
  Gym Trainers Samuel / Mark / Leah on the field, Milo (Grass Badge, TM Magical Leaf); Hop by the stadium, Ball Guy's
  Friend Ball, the stones riddle (Expert Belt), Sonia at the geoglyph after the badge (2 Revives); 3 balls + 4 hidden.
  Motostoke's way to Route 3 opens after Hop's battle. Jaime's team as Shield's (Galarian Meowth, Seedot, Butterfree).
  Left out for now (with why): the Wooloo herding itself (the trainers stand on the field; herding needs pushable
  Wooloo - a mechanic to build), Heavy-Duty Boots in the mine and the Grass Uniform (not in the game's items yet),
  TM11 Solar Beam (left out with batch 4: see there), the menu-only Hiker Alastair / Worker Russell / Dancer
  Mathis (not in Shield's file), Milo's League Card (no League Cards yet).
- **Batch 4 - Route 5, Hulbury (Nessa, Water), Galar Mine No. 2:** the water-switch puzzle, Hop at Mine No. 2.
  **Built 12-06:** Route 5 (143 x 60, opens from Turffield with the Grass Badge; the Nursery: Toxel Lv 1 + 5 Exp. Candy
  XS; 6 trainers where Shield stands them; Team Yell's two grunts and the doctor's bike - the Rotom Bike as the Bicycle;
  Hop on the viaduct; 4 balls + 11 hidden), Hulbury (70 x 56) + Center (Minccino-Cottonee trade), station, the Captain's
  Table, 7 houses, stadium, the Gym mission and the pitch: Rose in disguise with Bede and Hop on arrival, Nessa at the
  lighthouse opens the stadium, Gym Trainers Julia / Heather / Lynn, Nessa (Water Badge, TM Whirlpool), Ball Guy's Lure
  Ball, dinner after the badge (Sonia: TM79 Retaliate), the market; 4 balls + 4 hidden; Team Yell guard the mine till
  the badge. Galar Mine No. 2 (3 trainers, Bede, Team Yell side by side with Hop, Kabu at the far end; 3 balls + 2
  hidden). Leon's oversized sprite on Motostoke's pitch fixed (gl_ in SQUARE_CELL_SETS).
  Left out for now (with why): the coloured pipe switches (the middle channel is shut by water, so the way runs round
  past the trainers - a switch mechanic to build, like Turffield's herding), the Absorb Bulb (not in the game's items),
  TM53 Mud Shot (over the water: the bike's upgrade), Turffield's TM11 (a nook the walk grid can't reach), League Cards
  (none yet), the Water Uniform. Mine No. 2's west exit: joined in batch 5.
- **Batch 5 - Motostoke Gym (Kabu, Fire), Motostoke Outskirts, Wild Area north:** Bridge Field, Stony Wilderness, Dusty
  Bowl, Giant's Mirror, Hammerlocke Hills, Giant's Cap, North Lake Miloch, Lake of Outrage; Hammerlocke first visit.
  **Built 12-06:** the Motostoke Outskirts (58 x 26, Shield's a_0201 east end: Madame Caroline, Police Officer Raymond;
  Hop by the mine; Amulet Coin + 3 Great Balls, PP Up + 3 feathers hidden; Mine No. 2's far door joined; Motostoke's
  east road shut till Kabu's seen Team Yell off). Motostoke again: Marnie at the Budew Drop Inn (Croagunk, Scraggy,
  Morpeko; 2 Burn Heals - the menu's arrival battle dropped), Kabu's Gym (front room at 31,78, sign-up after Marnie; the
  mission field with Gym Trainers Darren / Chaka / Elle; Kabu on the pitch - Fire Badge, TM Will-O-Wisp). The Wild Area
  north (292 x 276, one map joined to the south half; the bridge opens with the Fire Badge): the Bridge Field Nursery,
  the Digging Duo (talk only), Breeder Chloe again (Raboot, Drizzile, Thwackey 30), Bede at the Hammerlocke Hills
  stairs; 4 balls (Water, Moon, Sun, Dawn Stones) + 93 hidden (the file's own; Large Leek given as a Leek). Hammerlocke
  (148 x 54) + 3 Centers, stadium, station, boutique, salon, store, 5 houses, the Vault's hall (two doors: street and
  courtyard) and the Vault: Bede, Oleana and Rose on arrival; Rose's stadium tour; Leon lost on his way west; Raihan
  in the hall; Sonia in the Vault (2 Revives); Ball Guy's Level Ball; Black Belt Brian (Focus Sash), the Soothe Bell
  girl, the Heat Rock gentleman, the Togepi-for-Toxel trade; 5 balls (TM Charm atop the Vault) + 5 hidden. Shared
  engine: a map's own "labels" for a door kind (every Galar stadium was tagged "Pummelo Stadium").
  Left out for now (with why): cut off by water till the bike's water mode - the Lake of Outrage's shore (8 evolution
  stones, Assault Vest, Focus Sash, 21 hidden), the TMs on Bridge Field's island and across Dusty Bowl's pond; the
  Gym mission's catch-or-KO scoring (its Gym Trainers battled instead, like Hulbury's); Bede vs Hop in the Wild Area
  (Bede tells it); Milo / Nessa / Kabu's send-off; the Strawberry Sweet (no Alcremie sweets yet), Paula's Old Letter
  (its delivery comes later), the Applin lend (Shield's Sweet Apple), Watts / the Digging Duo, League Cards, the Fire
  Uniform; Raihan's Gym rooms (built by galar-2, wired in batch 8); Route 6 / Route 7 gates (Team Yell / League staff
  stand there till batches 6-7).
- **Batch 6 - Route 6, Stow-on-Side (Allister, Ghost - Shield), Glimwood Tangle, Ballonlea (Opal, Fairy):** the masks
  maze / Opal's quiz, the mural (Bede), the Tangle's light mushrooms.
  **Built 12-06:** Route 6 (48 x 62, out of Hammerlocke's west gate once Sonia's shown you the Vault; two parts met from
  Stow-on-Side's corner): two Team Yell grunts one at a time (Stunky + G. Linoone, Liepard), Hop going past, Opal's
  introduction; Backpacker Ruth, Beauty Anita; 3 Ultra Balls. Stow-on-Side (62 x 88, with Route 6's west end: Cara Liss
  revives fossils, Artist Duncan, Model Nicola, Backpacker Diane, Medical Team Iwan and Evelyn; TM Dig, Light Clay,
  TM Steel Wing) + Center, 2 houses (the Cabbie's TM Fly), the market, the Fossilized Drake man, the Impidimp-for-Maractus
  trade; Hop at the foot of the stadium stairs (Cramorant, Toxel, Silicobra, his starter's middle form; the menu's
  arrival battles dropped), Opal with Allister's card; Allister's Gym (Shield: front room, the long dark hall with Gym
  Trainers Clive / Lynne / Roy, the pitch - G. Yamask, Mimikyu, Cursola, Gengar; the Ghost Badge, TM Hex); after the badge
  Bede at the mural (Duosion, Gothorita, G. Ponyta, Hattrem), Rose disqualifies him, the statues, Sonia's 2 Revives (the
  Tangle's gate opens). 6 balls + 7 hidden. Glimwood Tangle (28 x 52): Cook Derek, Madame Judy, the Daring Couple; 5
  balls + 2 hidden. Ballonlea (26 x 54) + Center, stadium, 2 houses (Breeder Elena's Eviolite, the old lady's TM
  Revenge): Marnie in the stadium, Ball Guy's Love Ball, the G. Yamask-for-Yamask trade; Opal's Gym in three rooms (Gym
  Trainers Annette / Teresa / Theodora) and the pitch (G. Weezing - the menu had Kanto's -, Mawile, Togekiss, Alcremie;
  the Fairy Badge, TM Draining Kiss); Opal flies you to Hammerlocke to take Bede on, with Sonia, the stadium blast, Leon,
  Hop. Stow's Gym is Allister's (the menu's Bea mix gone; GHOST badge, Galar's Amulet Coin moved to it).
  Left out for now (with why): the Gym puzzles (Allister's cup ride, Opal's quiz - as the other Gyms'), Sonia's crash
  outside the stadium, the Cracked Pot (no Sinistea pots yet), Bea's rooms (Sword), the Tangle's Team Yell pair and
  Impidimp / Morgrem wanderers, Frank's Choice Scarf (after Paula's Old Letter), the Fire tracksuit man's TM Acrobatics,
  League Cards and uniforms, Route 7's gate (League staff till batch 7).
- **Batch 7 - Routes 7-8 (+ Steamdrift Way), Circhester (Melony, Ice - Shield), Route 9, Spikemuth (Piers, Dark):** the
  pit-fall Gym, the alley run with Team Yell, Route 9 Tunnel, Circhester's Hero's Bath.
  **Built 12-06:** Route 7 (82 x 32, out of Hammerlocke's east gate once Opal's brought you back): Hop on the bridge
  (Trevenant, Heatmor, Snorlax, Boltund, his starter's final form; he promises Circhester), two Team Yell grunts holding
  the east half (the tunnel) till the Dark Badge; Cabbie Bruce, Model Mila, Gentleman Caden (east half); 3 balls + 3
  hidden. Route 8 (36 x 58, the ruins): Doctor Joanna, Backpacker Barbara, Musician Charles, Colleagues Jordan and
  Alison (together, as the double); 8 balls + 5 hidden. Steamdrift Way (84 x 51, two parts: Route 8's road up to
  Circhester's west gate; Route 9 from Circhester's south bridge): Officer Bobby, Fisher Harriet, Dancer Zoe; the Team
  Yell pair holding up the bike doctor (G. Linoone, Pangoro) - then the Rotom Bike's water mode (flag gl_bike_water:
  hms.RIDE_FLAGS GALAR HM_SURF, own commit). Circhester (48 x 51) + Center, Bob's Your Uncle, boutique, salon, six houses
  (TM Rock Tomb), both Hotel Ionia buildings (lobby lift - hall - four rooms each: the Catching Charm, TM Fake Tears, TM
  Screech, Howses's Wide Lens), the Sawk-for-Vanillish trade, TM Icicle Spear + 5 hidden; Melony's Gym (Shield: front
  hall with Hop - who lost - and Ball Guy's Moon Ball; the mission hall with Gym Trainers Lewis / Liana / Alexander /
  Micah; the pitch - Frosmoth, G. Darmanitan, Eiscue, Lapras; the Ice Badge, TM Icy Wind; Galar's Super Rod moved to the
  Ice Badge, own commit); after it Sonia and Hop at the restaurant, the Hero's Bath, Hop's battle (Dubwool, Corviknight,
  Pincurchin, Snorlax, his starter) - Route 9 opens. Circhester Bay (84 x 58, Route 9's walked map: in by the bike over
  Steamdrift Way's south water): Black Belts Carter and Reece, Fisher Marina, Swimmers Jacob / Logan / Scarlett /
  Layla, the swimmer's TM Dive; 5 balls + 13 hidden. Outer Spikemuth (54 x 28): the shutters down, Marnie's battle
  (Liepard, Toxicroak, Scrafty, Morpeko) then the back alley; the Music Crew; Leon after the Dark Badge (off into the
  tunnel). Spikemuth (114 x 22) + Center: Marnie with Piers's card; the street is the Gym (map key "gym_here": walk_town
  lets the Leader battle there as in a Gym room, own commit) - four Team Yell grunts and the grunt + Gym Trainer Joshua
  pair, a Mr. Mime bar after each; Piers on the stage (Scrafty, Malamar, Skuntank, Obstagoon; the Dark Badge, TM
  Snarl); Max Revive, Choice Specs. Route 9 Tunnel (28 x 7): both ends shut till the Dark Badge (Leon there: batch 8).
  The menu's arrival battles (Hop on Route 7 and at Circhester, Marnie on Route 9) dropped; Circhester's Gym is Melony's.
  Left out for now (with why): Melony's pitfalls (as the other Gyms' puzzles), the Falinks patrols, Spikemuth's
  Mr. Mime-for-Obstagoon trade and Team Yell's TM Snarl grunt (the Leader gives it), League Cards and uniforms;
  Spikemuth's walk grid is drawn by hand (street + stage) till galar-2's redone collision comes - the file's came out
  all open; swimmers stand on the nearest shore (no people on water yet).
- **Batch 8 - Hammerlocke Gym (Raihan, Dragon) to the Champion:** the double-battle pitch, Route 10, Wyndon (Rose Tower,
  stadium, hotel), semi-finals (Marnie, Hop, Bede), Rose Tower + Oleana, the Energy Plant + Eternatus, the final vs Leon,
  Hall of Fame + credits.
  **Built 12-06** (Bulbapedia parts 14-20): Route 7's east - Hop at the Route 9 Tunnel's mouth. Hammerlocke: Leon, Sonia
  and Magnolia at the stadium (the red lights); the desk sends you to Raihan's Gym - no mission, the Vault's three Double
  Battles (Gym Trainers Sebastian, Camilla, Aria: a weather-setter and a Dragon each), then Raihan on the pitch two at a
  time (Gigalith, Flygon, Sandaconda, Duraludon; the Dragon Badge, TM Breaking Swipe; the menu's fossil reward dropped);
  Magnolia's lab coat for Sonia; the station's train north. Route 10 (snow; White Hill Station + Mart; Shield's nine
  trainers incl. Gentleman Glenn and the Interviewers' double; Max Revive, Power Herb, TM Stomping Tantrum + 3 hidden;
  Hop runs ahead; the menu's Ace Trainer Ivy and Hop battle dropped). Wyndon (station, two Centers, the hotel, boutique,
  salon, cafe, nine row houses, the stadium: lobby, locker room, pitch): the semi-finals (Marnie; Hop - wins his semi
  off-screen), Leon; dinner; Piers and Oleana outside the hotel; Macro Cosmos's Eric three times (G.Meowth + Durant,
  Mawile + Excadrill, Ferroseed + Steelix); Piers sings in the station, the key; the monorail to Rose Tower's plaza
  (Marnie and Piers on guard; TM Eerie Impulse, Electric Seed, Cell Battery + hidden); the lobby (Elijah), the lift's
  three Multi Battles with Hop (partner battle_options), Oleana on the top floor, Rose and Leon. The finals (from the
  hotel next morning): Bede, Nessa, Allister (Shield), Raihan; Leon on the pitch, Rose's Darkest Day; Postwick (Mum,
  Sonia, 3 Max Revives); the Weald's shrine (door barred till Sonia; the two Pokemon in the fog; the altar: the Rusted
  Shield); Flying Taxi to Hammerlocke (Raihan, Oleana); the Energy Plant (Rose: Escavalier, Ferrothorn, Perrserker,
  Klinklang, Copperajah); the roof: Eternatus Lv 60, then Eternamax (galar_story's new "boss": a battle you can't run
  from or catch in, own commit), then the catch; three days on, Hop at the hotel; Leon on the pitch (by your starter;
  Charizard last) - beat_galar_champion: Hall of Fame. The Energy Plant and roof are Hammerlocke rooms and Rose Tower's
  floors Wyndon rooms (the file has no doors to them: the story's lifts take you; stairs back down beside each).
  Checks: galar_story_4 (part 4, from part 3's save).
  Left out for now (with why): Team Yell's cheers in Eric's battles (stat boosts mid-battle: no hook yet), the opening
  ceremony's walk-out, the Weald's second wild table (one table per map), Wyndon's Rotom Catalog (no Rotom forms change
  yet), the Frosmoth trade's nickname; Zacian and Zamazenta in the Eternamax battle are told, not fought beside you.
- **Batch 9 - post-game: DONE 12-06 (by version).** Magnolia's Master Ball, Leon's Charmander; the Weald's altar (Hop,
  Sonia, the brothers: Shielbert on Shield, Sordward on Sword); Sonia's lab and the Power Spot Detector; the stadiums'
  Dynamax Pokemon (Turffield, Hulbury, Motostoke, Stow-on-Side - Allister's Dusknoir / Bea's Conkeldurr, Ballonlea,
  Circhester - Melony's Froslass / Gordie's Gigalith, Hammerlocke); the lab's Multi Battle; the Energy Plant; the roof
  (Shield: Zacian maddened, Zamazenta crowned and caught; Sword the other way); Piers; Hop's last battle; the Battle
  Tower in Rose Tower's lobby (gtower / gtower2, Leon at the streak's end, Type: Null, BP shop swsh_tower); Hulbury's
  three deliveries; Marnie in Spikemuth. Flags by role: gl_pg_brother1/2, gl_pg_mad, gl_pg_crowned (galar_s1 ends on
  gl_pg_crowned). Check: galar_story_5 (79 checks, from part 4's save; Shield, then Sword).
  Left out for now: Champion Tournament rematches (Wyndon Stadium's repeatable cup), Ball Guy's gifts, Cara Liss.
- **Batches 10-11 (only if the update is dumped, questions 2): Isle of Armor** (Master Dojo, Mustard, Klara / Avery, Kubfu
  -> Urshifu, Diglett hunt, Max Soup), **Crown Tundra** (Freezington, Peony, Calyrex + steed, legend clues, Dynamax
  Adventures, the Galar Star Tournament). After the main story, as Hisui's Daybreak.

## Canon gaps (12-14 audit: GALAR_GAPS_12-14.md; Jordan's picks: GAP_DECISIONS_1213.md "Galar (12-14 audit)")
HELD: build nothing until the current regions finish and the hub sends "go" (memory rotation). Order: quick and one-batch
items first, multi-batch last. Each batch: its own suite `galar_g<N>` (tell Checks first).
How they run (Jordan 12-14 via the hub): shared engine pieces come from Systems first and Galar only hooks in (never
change battle.py for them). Small batches are bundled: one tip and one full check run per bundle. Checks come in two
levels: while building, only the new checks of the part in hand; the full Galar suites plus any shared suite whose code
was touched run once, just before the tip. The hub runs the cross-region guard at each merge.
Tips: A = G1 (all but the catch cap) + G2 + G3; B = G4 + G5 + G6; C = G7 + the badge catch cap (waits on Systems S11
catch hooks); D = G8 + G9 + G10; then G11, G12, G13, G14 and G15 each their own tip (each of these may take two batches).
Waits on Systems: C on S11 (catch hooks: marks on catch, the cap); G12's crystal raids and G14 on S10 (N-against-one,
4-on-1 raids on the Max Lair's partner engine); G2's Team Yell cheers use S9's timed boosts if they land first (else the
Opal quiz hook). S12 (Agile/Strong, Frostbite/Drowsy) is Hisui's, nothing of Galar's waits on it.
3D scenes (Jordan 12-14, standing rule, replaces "ask first"): "everything always 3d with 2d sprites. if in doubt,
ask." Every scene, ride, cutscene or event is an animated 3D stage from Shield's own models with 2D sprites for people
and Pokemon by default (G2's walk-out, Sonia's crash, Bede vs Hop, the send-off; G14's Eternamax raid; G15's camp...);
ask the hub only when it's unclear.
Game assets first (Jordan 12-14): "use the in-game assets. draw our own as a last resort, and ask. explain why the
original could or should not be used." Shield's own models, textures and UI come first, screens too (the Curry Dex,
the League Card editor, the Watt shop, marks' ribbons, Alcremie's forms); before drawing our own, ask the hub and say
why the original can't be used (kanto_handoff/galar_rom_tools reads the file).
Kept as is (Jordan 12-14): the Diglett hunt at 30 (canon 151), the Swords of Justice footprints at 20 (canon 50). Where
Jordan ticked both full and light (marks, Dynamax, Alcremie) the full one is built. Still out: online raids, trades and
Battle Stadium, Rotom Rally's board, the Boutique and the Hairdresser (shop rule).
- [x] G1. Quick fixes - DONE 12-14 (tip A, suite galar_g1): Heavy-Duty Boots in Galar Mine (20,19); the Absorb Bulb
      hidden on Route 5 (120,27) and at Shield's other bulb spots (HIDDEN_LEFT_OUT emptied); Stow-on-Side's Cracked Pot
      ball (32,52); the trial Slowpoke's +6 Speed (galar_isle.py boss "stages", applied in galar_story.py's BossBattle);
      "Linear" the Duraludon, Lv 50. Not gaps after all (Bulbapedia): Team Yell's TM Snarl is Piers's own reward; the
      Weald already has its two tables ("early" Lv 3 till beat_galar_champion, then Lv 47). Moved: TM Acrobatics comes
      from a man in Ballonlea when you wear the Fire uniform -> G9. The badge catch cap -> tip C (S11).
- [x] G2. Small scenes and people - DONE 12-14 (tip A): Team Yell's cheers in Eric's three battles (galar_story.py
      cheer_battle: +2 Speed / Defense + Sp. Def / Attack + Sp. Atk at the first turn's end, wrapping the battle's own
      turn-end hook - no battle.py change); the Champion Cup walk-out on Wyndon's pitch; Sonia's crash at Stow-on-Side
      (Bulbapedia: Stow, not Ballonlea); Bede vs Hop by the Wild Area's Motostoke steps; the Milo / Nessa / Kabu send-off;
      Route 8's Falinks troop (a head that wanders, five that trail); Circhester Bay's swimmers on the water; the themes by
      the soundtrack's lengths - vs21 Hop and vs23 Marnie (their semi-finals; Hop's last battle), ri vs26 Mustard's final
      trial, vs33 the Regis, vs34 the Galarian birds, vs36 the Max Lair (music.json "flags" / legends / classes). Left:
      vs18 (a 2-minute intro, which Eternatus battle unclear).
- [x] G3. Gifts and trades - DONE 12-14 (tip A): Isaac's Rotom Catalog (Bag key item, src/world/galar_rotom.py on
      forms.rotom_change; the light bulb back to Rotom); Paula's Old Letter by Hammerlocke's vault -> Frank in Ballonlea's
      house 1 -> Choice Scarf, then the Reaper Cloth where Paula stood; the Applin boy (Shield's Sweet Apple, Sword's Tart);
      Edmund's Mymo (Mr. Mime Lv 40 for an Obstagoon) at Spikemuth's stage; the twig weavers (Workout Sea islet: 8 Twigs
      -> Cuff; Roaring-Sea Caves: 15 -> Wreath; galar_story.py twig_trade); Hyde's Porygon (Lv 25, Analytic) after the
      final trial. Twigs are found once each (32 spots), not daily as in Shield.
- [x] G4. Post-game desks (tip B, 12-14): src/world/galar_tower.py - Single and Double Battles each with its own rank (1-10,
      MAX; five tiers; 2/2/2/3/3/3/4/4/4/6 wins), never lost; Flat Rules Lv 50 (level_cap); 2 BP a win, each rank's prizes
      (Rare Candies, Bottle Caps, Mints, Ability Capsule, Gold Bottle Cap) and the win milestones (PP Up 10 ... Lansat 100,
      every 100 from 200); Leon before each new tier and every tenth win at MAX (Charizard Gigantamaxes; his tier roster,
      Bulbapedia), his rare League Card, the Tower Master Ribbon; the other trainers still the Frontier's Gen IV sets by tier.
      Rental desk (29,7): Mr. Al Rent's five teams (Basic/Skill/Tough singles, Rain/Slow doubles). Counters: Mints at (11,10)
      (all 21, 50 BP; swsh_tower_mints), the item counter completed (26, Bulbapedia's list). Desks not moved (Systems'
      vendor at 31,9). Marnie: Spikemuth (101,9) once a day after the Champion, Lv 59-60, 72-74 after the Star Tournament.
      The Maximizers' credits: Wyndon pitch after Leon -> Hulbury harbour (two Toxtricity, Obstagoon, Rillaboom as 2D
      sprites on the live-3D harbour, credit lines) -> home in Postwick. Jordan 12-14: "scene" - not Shield's own credits
      movie (romfs bin/appli/credit/movie/staff.mp4, 4:19, 127 MB; it would need a video decoder).
      Hyper Training: NOT Galar's any more (12-14) - Systems built the lobby's vendor (e5cf154b8, 31,9). Galar keeps out of
      the tower lobby's vendor spot; the Cram-o-matic stays a Bottle Cap source as in Sword/Shield (G13).
- [x] G5. Crown Tundra extras (tip B): the Galarian birds' own SwSh learnsets (pokemon_levels.json 2027-2029: Freezing
      Glare / Thunderous Kick / Fiery Wrath at 45); the Reins of Unity untie and tie Calyrex (fusion.py: two pairs, a Rider
      caught fused gives a fresh steed at its level); full Star Tournament teams (three each, levels and moves by version -
      Bulbapedia; our Shield extract has no Crown Tundra trainers, so no TRID_*_ST); Peony's calls (three, on the tundra's
      maps once each Clue is done). Regi rematches: they already fight again till caught - the hub 12-14: that covers
      the gap card's "Regi rematches"; nothing more.
- [x] G6. Sword's own tables (tip B): the Shield file carries Sword's (encount_k / encount_symbol_k) -
      galar_rom_tools/swsword.py -> town_maps/galar_sword_wild.json; galar_wild.build(sword=True) gives the Wild Area's
      Sword parts as they are; routes/dungeons with a stretch in the file swap by what it holds (it agreed with the pairs
      everywhere; one Wild Area slot changed: Sword's Rolling Fields Metapod). Route 6's fossil spot by version (Sword
      Dino 44,74, Shield Fish 45,74 - hidden_when; both were there for everyone before).
- [x] G7. Marks and titles (12-14, src/world/galar_marks.py): Galar's wild Pokemon roll for a mark in Sword/Shield's
      order (Rare 1/1000, the 28 personality 1/100, Uncommon 1/50, the weather's 1/50, the hour's 1/50, Fishing 1/25 on a
      rod); never a set encounter. Marks sit with the ribbons ("MARK_..."), a marked catch wears it as its title. Titles:
      every mark + the ribbons Bulbapedia's "Title" lists ("Wild SKWOVET the Peckish appeared!", "Go! ... the Sodden!");
      the Summary's INFO card shows it, a click changes it. Our four weathers give Shield's nine by the day (a third of
      rainy days are thunderstorms, snowy ones snowstorms, a quarter of clear ones overcast, fog Misty). The Mark Charm:
      Bulbapedia has it from Armor Station's Doctor for the Isle of Armor Pokedex (210, Zarude aside), not Peonia - built
      there (3 extra goes). The Curry Mark waits for G15's camp. Check: galar_g7 (28).
- [x] G8. Alcremie (12-15, src/world/galar_sweets.py): the seven Sweets; one on Milcery from the Bag opens the spin
      (hold left / right, let go to pose) - Bulbapedia's rule by hour, direction and length (Rainbow Swirl: 19:00-19:59,
      over 10 s); its 63 looks = FORM_MAP 8101-8162 ("plain": named Alcremie), art from Everlasting X Devastating Y
      (dev/builders/galar_alcremie.py: front/back/shiny/icon/follower). Hammerlocke's Strawberry Sweet ball back (113,23).
      Battle Cafes in Shield's cafe rooms (Motostoke "restaurant", Hammerlocke "store" - its misplaced shop went, Wyndon
      "cafe"): Cafe Masters Dwight / Bernard / Richard, Bulbapedia's teams, once a day, a random prize from the list
      (Sweets, treats, Exp. Candies by cafe). Sachet, Whipped Dream, Pewter Crunchies given descriptions. Check: galar_g8.
- [x] G9. Gym uniforms on the player's sheet (Sprites lane makes them first) + a League Card editor (background, pose,
      text) beside today's rare-card collection. Also the Ballonlea man who gives TM Acrobatics to a Fire-uniform wearer (from G1).
      12-15: WAITS on Sprites - no uniform sheets exist yet (the card's pose needs them too); skipped to G10.
      DONE 12-15 (src/world/galar_card.py, builder town_maps/galar_card.py, art dev/builders/galar_lcard.py from
      galar_rom_tools/swlcard.py, check galar_g9): each Leader's type uniform once beaten + the Champion's (Bulbapedia:
      Leaders' rewards), changed at the five boutiques' fitting rooms, walked on Sprites' ea0d5f7d6 sheets (male/female
      looks; other looks keep their clothes on the map); Ballonlea's artist gives TM014 Acrobatics in Fire colours
      (canon: the Fire Tracksuit Jacket); the Rotomi's Card Maker with Shield's own trlicence art - 82 backgrounds
      (56 + the Isle's 22 + 4 Crown Tundra ones not on Bulbapedia), 26 effects, 28 frames, 9 coatings (foils' prices;
      same coating free), poses = walking-sheet frames + battle portrait, size / place, uniform number; unlocks by
      Bulbapedia (other games' saves, curry, salon, Battle Tower ranks: once Champion); "See your League Card" lists
      the rare cards held. Left out: the Stadium shops' other 8 type uniforms ($18,000; no sheets), 3D poses/expressions.
- [x] G10. Poke Jobs, offline (12-15, src/world/galar_jobs.py): a Rotomi at every Center's ATM spot (14 Centers; a Rotom
      as its stand-in look); Bulbapedia's 157 jobs (assets/data/galar_jobs.txt) with their badge / great-job unlocks and
      tiers I-VI leaving the board at Bulbapedia's badge counts; a daily board of up to 8 + the six seminars; send up to the
      tier's most from the PC for the seven lengths (real clock; they leave the PC, flag gl_jobs); back: completion / good
      / great (all the wanted type and the most sent: great), Exp. or the seminar's effort points, a reward from the tier's
      table; cancel: straight back, nothing, the job gone for today. Ours (no figures on Bulbapedia): the Exp. per tier and
      length, 4 effort points an hour. Bread / Sausages / Packaged Curry / Moomoo Cheese added as items (camp: G15).
      Check: galar_g10.
- [x] G11. Watts (may take two): a Watts wallet, dens and Wishing Pieces pay Watts, the Watt Traders' daily stock (TRs,
      items), the Digging Duo for Watts (src/world/galar_dig.py), the Rotom Bike upgrades. Before G13's Cram-o-matic.
      Batch 1 DONE 12-15 (src/world/galar_watts.py, builder town_maps/galar_watts.py, check galar_g11): the wallet (flag
      gl_watts); a Galar Max Raid den pays 300 W (2,000 after Eternatus) the day's first time per map (ours: dens are the
      map's MAX RAID, not single dens); a Wishing Piece from the Bag in a den area: its Watts again + a 4-5 star raid; nine
      Watt Traders (7 Wild Area beside the breeders, Fields of Honor, Snowslide Slope) with Bulbapedia's daily TR / ball
      rule (TRs = our TMs; the 6 TR moves without a TM left out), the Isle's fixed stock, the Tundra's ten TRs + daily
      highlight (its pattern ours); the Digging Duo at 500 W. Icons copied from Everlasting X: Wishing Piece, six Sweets,
      Pewter Crunchies. Sprites wanted: Bread, Sausages, Packaged Curry, Moomoo Cheese (no art in our sources).
      Batch 2 DONE 12-15 (src/world/galar_bike.py, check galar_g11b): the Rotom Bike where Shield lets you ride (Wild
      Area, Isle, Tundra, outdoors on land) - Shift = on the bike (running speed, drawn on the Bicycle), B = turbo (2 s,
      x1.5), recharge 8 / 6 / 4.5 / 3 s (ours: Bulbapedia has no figures); the Wild Area traders sell the three upgrades
      (1,000 / 3,000 / 5,000 W); the Bike Lady (Fields of Honor, file's SUB_012 worker) paints it Sparkling White /
      Glistening Black (fully tuned) once it has Water Mode. Not done: Brilliant Pokemon's Watts (no Brilliant Pokemon
      in our Wild Area yet), the Rotom Rally (online/leaderboard - left out).
- [x] G12. Dynamax in full (may take two): Dynamax Level 0-10 + Dynamax Candy, Max Soup's G-Max Factor (Isle), the
      Dynamax Crystals' raids, Isle / Tundra trainers who Dynamax (now narrated).
      Batch 1 DONE 12-15 (src/world/galar_dynamax.py, check galar_g12): Dynamax Level 0-10 on every Pokemon (saved
      "dlevel"; Dynamaxed +50% HP, +5% a level - Pokemon.get_max_hp), trainers' / raids' Pokemon at 10 (double, as
      before); Dynamax Candy (Bag, +1; won Max Raids give 1 / 1 / 2 / 2 / 3 by stars - ours, the Max Lair none); Max Soup
      moved from the Bag to Honey in the Master Dojo (after gl_ioa_soup) - gives or takes the Gigantamax Factor, Urshifu's
      takes a Max Honey (galar_max_lair's soup lines now use it).
      Batch 2 DONE 12-15 (same module + check): the twelve Dynamax Crystals (Shield's icon, item 1279) - the Rotomi's
      MYSTERY GIFT row hands one a day once you're Champion (ours: Shield's were online gifts); used from the Bag in the
      southern Wild Area (the Watchtower Lair) the area's next raid is that crystal's 5-star Pokemon until midnight or
      until caught (Appletun on Shield). Every third won Max Raid after Mustard's mushroom trial: a Max Mushroom into the
      Bag. The rival's trial 3 (Galarian Slowbro) and Mustard's last battle (Urshifu, Gigantamax) Dynamax on the Battle
      Court (a Power Spot); the Star Tournament's Leaders already did. The Summary's Dynamax Level bar (with the Band).
      Dynamax Candy icon: Shield's item 1129. Left out: the Raihan Dynamax in the Piers + Raihan final (Piers' name
      turns trainer Dynamax off for the pair), Peony's Gigantamax Copperajah (only as a Star Tournament entrant, not in
      our rosters).
- [x] G13. Isle of Armor extras (two batches): the Cram-o-matic (Watts; its Bottle Cap recipes kept, Jordan 12-14), Restricted Sparring (the Dojo's single-type
      tower), Armorite Ore + its tutor + the Diglett gifts, the daily Dojo rematches, Lady Clear / Regina.
      Batch 1 DONE 12-15 (src/world/galar_cram.py + galar_cram_data.py, galar_armorite.py; check galar_g13): the
      Cram-o-matic by Hyde in the Dojo (500 W once; Bulbapedia's 295 inputs, 18 type rows x 15 total columns, the
      special recipes incl. three Bottle Caps -> Gold, four Apricorns -> a ball by colour, 1% five; TRs as our TMs, the
      six TM-less TRs + Cracked Pot -> a Star Piece - ours). Armorite Ore (Shield's icon, item 1588): 1-3 from an Isle
      raid, Digging Ma 500 W a dig, Snowslide's highlight; the Dojo student tutor (5 ore a move's TM, 14 of the 19 - 5
      have no TM), Digging Pa (7 ore -> 1,000-3,000 W), the Workout Sea woman (10 ore: EVs reset). Places, Pa's Watts,
      Ma's haul: ours. (The Diglett gifts were already in, 12-07; Lady Clear is the Workout Sea EV woman.)
      Batch 2 DONE 12-15 (src/world/galar_dojo.py; check galar_g13 parts 4-6): Restricted Sparring on the Battle Court
      (after Mustard's last battle; a type, three of it - no specials, species or held items twice; Lv 50; two rests a
      challenge; 3 BP a win, 20 every fifth, +30 the first five in a type; all 18: the Casual Tee as a flag - no clothes
      but uniforms; the students' teams are the Battle Tower's trainers by streak - ours, the page has none). The rival's
      daily rematch (Bulbapedia's teams, the Star Tournament's stronger one once won; the Slowbro / Slowking Dynamaxes)
      and Honey's (once 1,000,000 W are donated; G-Max Blastoise if you took Bulbasaur, else Venusaur - ours). Honey takes
      Watt donations (Bulbapedia's tiers): the vending machine (drinks 30-50k, vitamins 200-400k at the page's prices, a
      student minds it - no machine prop), her battle at 1M; the stylist, Rotomi, card art and stroll only thanked for;
      the fridge (100k) waits for G15's curry. Regina: a Galar-native Pokemon for its other form at Lv 15, any number of
      times, by version; she moves Workout Sea -> Training Lowlands -> Soothing Wetlands after each trade (spots ours).
      G13 complete.
- [x] G14. Battle forms (two batches): a raid-style 2-v-1 / 4-v-1 form on the Max Lair's partner engine - Motostoke's
      wild-plus-trainer battles (galar.py's Motostoke mission), the post-game stadium battles as 4-player Max Raids, the
      Eternamax raid with Zacian and Zamazenta beside you.
      Batch 1 DONE 12-15 (src/states/battle_rival_wild.py on S10's S.O.S. battle; check galar_g14): Kabu's mission - each
      wild battle 2-on-1 with the patch's Gym Trainer competing (Bulbapedia's Darren / Chaka / Elle teams; their first
      Pokemon only - ours); only the wild one can be caught, no Exp. for the trainer's, no point if their Pokemon knocks
      the wild one out, you can run. Ours: the trainer's Pokemon stands on the wild one's side (in Shield it may hit
      either).
      Batch 2 DONE 12-15 (galar_story.raid_partners + Systems' give_raid_partners; galar_g14 part 4): the post-game
      Dynamax Pokemon at Turffield, Hulbury and Motostoke are Max Raids with Hop, Piers and the Leader (Bulbapedia's
      Pokemon and moves; Hop's by your starter); Stow-on-Side, Circhester and Hammerlocke stay one-on-one, as Shield has
      them ("with their party" while the others handle the rest). Eternamax Eternatus: a Max Raid with Hop and the
      crowned Zacian and Zamazenta (Lv 70, their learnsets - ours; "Ally" as their name). Four knockouts a raid. The
      raid panel shows a form with no party icon as its species (battle.py). G14 complete.
- [ ] G15. Camp and curry (two batches): a Camp button on walked Galar maps outside towns, the play scene, curry from
      berries and ingredients (151 curries, the Curry Dex), Exp. / friendship / healing, visitors' camps; replaces the
      menu-era src/states/camp.py for Galar.
      Batch 1 DONE 12-15 (src/world/galar_curry.py, src/states/galar_camp.py; check galar_g15): Galar's camp cooks
      Shield's curry - a key ingredient (24 + the Gigantamix, Shield's icons, all items now) and 1-10 Berries; the
      151 kinds numbered as Bulbapedia's Curry Dex (the ingredient names it, the Berries' strongest flavour its taste; a
      tie at the top is plain - ours); Bulbapedia's rarities: friendship = half the Berries' rarity, Exp. = 6 x the
      ingredient's + the Berries' (max 50; as fiftieths of a level x the rating - ours); the three stages (Fan the
      Flames! / Stirring / Put Your Heart into It!) as timed sums; Koffing..Charizard Class heal 1/4, 1/2, full + status,
      + PP; the CURRY DEX button (each kind's best rating, where, when, with whom).
      Batch 2 DONE 12-15 (galar_curry.py batch 2, galar_camp.py's 3D stage, builder galar_camp.py, swcampprop.py; check
      galar_g15 parts 4-6): CAMP in the MENU on every walked Galar map with a camp (Shield's X menu; no one stands as
      the camp there now); the camp is a 3D stage on the route's own live ground - Shield's tent, pot and firebase
      models (unit_obj_tent01, cooking/common_model), your team's walking sprites round the fire, you by the pot (flat
      camp when there's no 3D); Shield's 25 curry pictures on the result (the Gigantamax Curry has none in the file:
      the plain one); item gifts (Bulbapedia: 1-5 % at 80/130/180/220/255 friendship, each place's lists and weights;
      a Wild Area map holds several places' lists - ours); joiners on mainland routes (1/5/15/20/25 % by rating, a
      Poke/Great/Ultra Ball used, the Curry Mark; the route's own wild pool, not a hidden one - ours); the three
      Ingredients Sellers on the file's hiker spots (Rolling Fields, Hammerlocke Hills, Fields of Honor; daily stock by
      Bulbapedia's pools and prices, Bob's/Bach's by version); the Camping King (file spot, East Lake Axewell; muscled
      man stand-in) - all 151 -> golden tools (flag gl_curry_gold); the Dojo fridge (100,000 W: up to 5 a day of
      Sausages / Large Leek / Fruit Bunch / Moomoo Cheese); a Gigantamix from Wild Area raids (1 in 10 - ours).
- [x] G16 (12-15, Jordan's review: "an offline version of visitors' camps"). Correction: Shield does have offline camps,
      one on each of Routes 3-10 (Bulbapedia's "Pokemon Camp"; the file's z_r0N_Road_Tent_0 and pokecamp_npccamp), missed
      in G15. Built: those eight at the file's own spots and turns (Becca, Molly + Susan, Harrison, Cam + Jervis + Arvis,
      Renee + Isaac + Athena, Lisa + Kay + Sara, Stephan, Tristan), with their nicknamed Pokemon, key ingredient and Berries;
      five daily tents for Shield's online ones (Wild Area x 3, Fields of Honor, Crown Tundra): Leaders, Hop, Marnie, Sonia,
      Bede, Leon and the tournament's Gym Challengers with their tournament teams. In a camp: chat, meet, play and cook
      together (each once a day). src/world/galar_camps.py, CampVisitState in src/states/galar_camp.py,
      dev/builders/town_maps/galar_camps.py. Check: galar_g16.
      Ours (no numbers given): a tenth more Exp. per fellow cook, 10% gift from their Pokemon, play = 3 friendship + 5% of a
      level, the daily hosts and their lines. Route 8's Falinks troop moved three rows south to clear Lisa's tent.
      Left out: Shawn and Alana (in the file for Route 9 with no Pokemon; not on Bulbapedia).
      Seen on the page, not built: the toys and tent colours from the Camping King; the route camps as Flying Taxi stops.
- Sprites lane: Galar's stand-ins (PEOPLE_SHEETS_NEEDED.md: Peony, Peonia, the Mayor, Mustard, Rail Staff, Team Yell);
      the Gym uniforms on the player's sheet (before G9).

## Where Galar stands (12-07)
- Done 12-07: galar-2's f5df22fff + c25f9e789 merged (galar_story's 75 was galar-2's older base; the fresh import is
  committed - Jordan "Update for all": swfs reads the v1.3.2 update since 12-06 17:43, so 14 early maps changed; the DLC
  people sit in the geo only - the builder takes townsfolk). The walkthrough's oddities fixed: TM labels say our TM key,
  Milo's TM033, ten Shield-less pool trainers kept off the maps (when_flags gl_not_in_shield, indices kept), menu-era exits,
  plain quotes, Hulbury's incense stall, small text; batch 9's: the Battle Tower desk names Leon (frontier TOWERS), Type:
  Null without Memories, no signed book, the Lucky Egg "faster". Jordan's cards: **Opal's quiz built** (a question
  before each Gym Trainer: Speed +1 / -1; three before Opal: Sp. Atk + Sp. Def, or Speed -1 - battle option quiz_stages),
  **Circhester's pitfalls built** (Shield's own Hole_NN spots, 46 hidden pits a hall; fall and climb back to that field's
  start - pits by_row), **the Weald's first visit low** (Lv 3, Skwovet / Rookidee / Hoothoot / Blipbug / Grubbin till
  beat_galar_champion, then Lv 47 with Shield's post-game pool - an area's "early").
- Left as they are (on purpose or harmless): Wyndon's old Champion Cup gym list (Leon's beat_galar_champion lives there);
  the altar / lab battles filed under Sonia (her talk starts them); Nessa's and Kabu's stadium partners (one-on-one by
  design); town trainer_pools (Ballonlea's old Bede, Wyndon's old Leon) - towns don't place pool trainers; Basculin's two
  names; DYNAMAX_BAND unused; Stow's Leaders share one battle picture (no separate one on disk - Jordan's files?); the
  tower's trainers have no fixed levels (the facility's own). Journal step spots a few tiles off (m43 altar 5,11 vs 6,11;
  m44/m45 lab 12,12 vs 14,12; m45 Hammerlocke 7,19 vs Raihan mid-room) -> region-journal.
- **Batch 10 done 12-07 (the Isle of Armor, version-aware)**: 10a the Isle walkable (south + north joined, Armor Station,
  Master Dojo + Battle Court, both Towers of Two Fists, 5 floors); Wedgehurst station's Galarian Slowpoke (catch it, then
  the Armor Pass train; opens after the Motostoke sign-up - Jordan "Like Shield"; Isle Lv 16 till the title, 60 after).
  10b-c the story to Urshifu: Klara (Sword) / Avery (Shield), Mustard, trials 1-3 (Slowpoke, Max Mushrooms + Max Soup),
  Kubfu Lv 10, the four views, one tower only, Mustard's Kubfu on 5F, the scroll. 10d the post-game: Hop at the Dojo,
  Forest of Focus, Honeycalm's Dynamax Vespiquen, Max Honey, Mustard's last battle, the rival's League Card, the Diglett
  hunt condensed to 30 (Jordan) with gifts at scaled counts. Stand-in looks for Mustard / Honey / Avery / Hyde (Jordan).
  Engine: battle catch_flag (63e58b435). Check: galar_story_6 (55 checks, from part 1's save).
  Left out: trainer Dynamax + the Toxic Spikes / Psychic Terrain cheats (narrated), the trial Slowpoke's +6 Speed,
  G-Max Factor, daily rematches, Hyde's Porygon, Isle item balls, per-zone wild tables, outer sea maps, Galarica /
  Lady Clear / Regina. Journal: four Galar SIDE pages galar_ioa1-4 (main 3d4ac75dc; dlc_ioa retired).
- **Batch 11, the Crown Tundra: DONE 12-07** (d64284842, cfdc3acc4, 8824815c8; Jordan's cards in questions_GALAR.md).
  11a the maps: Shield's three tundra parts in 3D (north, south, east; joined on land and water, the Frigid Sea's outer
  edge walled), the station, Max Lair, Freezington's four houses, the Crown Shrine, the four ruins; the train from
  Wedgehurst after the Motostoke sign-up ("Like the Isle"), low till the title. 11b Peony, Peonia, the Mayor, the Freeze
  Inn, the Wooden Crown, Calyrex, the villagers, the book, Dynite Ore for Carrot Seeds, Iceroot / Shaderoot, the steed,
  the Reins, the Crown Shrine's rider catch. 11c the Regis (four door riddles, Shield's panel spots, Regieleki or
  Regidrago), Dyna Tree Hill's birds walking their patches (Articuno / Zapdos / Moltres - Jordan), Clues 2 and 3, Sonia's
  Swords of Justice (20 footprints each - Jordan), Keldeo, Spiritomb after 32 trainer wins (Jordan; engine
  trainer_wins, cfdc3acc4). 11d the Galarian Star Tournament at Wyndon Stadium (Hop or Marnie, three tag doubles, 10 BP,
  enter again). Check: galar_story_7 (79 checks, from part 1's save).
  Left out: the Max Lair run itself (galar-2's branch, hook {"world": "max_lair", "desk": True} - sets
  gl_ct_adventure1, Dynite Ore, Necrozma / Clue 4, Poipole, Peony's daily battle), the birds' own moves (default
  learnsets), Peony's calls, unfusing Calyrex, Dynamax Crystals, Regi rematches by Peony's ring, Spiritomb's 50-in-game
  lights, the Star Tournament's full rosters (two Pokemon each), stand-in looks for Peony / Peonia / Mayor.
  Cleanups waiting: build_dlc's old CROWN_TUNDRA menu step and DYNA_TREE_HILL (Journal's), dungeon_routes'
  SPLIT_DECISION_RUINS. Possible bug: a rider Calyrex's name shows "ICE_RIDER CALYREX - ICE RIDER" (form label).
- 12-08: (1) Max Lair merged, (2) Isle / Tundra cameras: nothing to read (7d3c70968), (3) the sheets placed from Jordan's
  numbers (f15d9f380) - all done. Then (main 3ad010f0f): the playthrough's marker gaps closed (a new game to Leon in one
  stretch, 0 stuck, 0 gaps), the rider Calyrex label, Shield's battle themes (galar-2). Done 12-08 (main f71660c93, galar-2's galar_update.py): the v1.3.2 people
  who don't walk yet (Klara / Avery at Wedgehurst Station, the Star Tournament Leaders in Wyndon Stadium, the lab's DLC
  stands, a Battle Tower regular; the tower's second counter left out - the file doesn't say what it sells). Open: battle themes still unplaced (Hop 2 / Marnie 2, Eternatus 3, Mustard 2, the DLC's
  Legend 1-3: keyed by number only); people sheets as Jordan's Gemini sheets come (PEOPLE_SHEETS_NEEDED.md).
  12-08 later: Jordan's first Gemini sheets in - Magnolia, Sordward, Shielbert, League Staff (galar_people.gemini() keys the
  backdrop out, 1024 -> 64 px frames); the Battle Tower's TM seller (z_bt0101_SHOP_WAZA_04) from Bulbapedia's page, ten TMs
  for money. Next Gemini sheets: Ball Guy, Hop's mum, Hop's grandparents, Honey, a League Staff woman.

- 12-09 loose ends: the Isle's seas walkable (3e6f24dfa), the Isle's 57 item balls (d2fb41e27, Feat swaps f58e8e5b8), the
  water-locked balls - Lake of Outrage, two islands, Mine No. 2 (2a735c5b0), galar_live3d_quick (e4088ace1). Then the Crown
  Tundra's 68 item balls at Shield's spots (contents + spots from Serebii's PokeEarth pages - Bulbapedia's leave them blank;
  TRs on the ItemRare balls), the Cracked / Chipped Pot added (Sinistea -> Polteageist), the Tunnel to the Top's lower half
  joined by one opened slope tile, Feat swaps Close Combat -> Superpower, Brave Bird -> Dual Wingbeat, Outrage -> Draco
  Meteor, Hydro Pump -> Surf. Left out: TR44 Cosmic Power by the Max Lair (no such TM), the Shrine's King's Rock (inside).
  Still open: Gym puzzles (narrated), missing items/mechanics (Rotom Catalog, Strawberry Sweet, Dynamax Crystals...),
  sprites, unplaced battle themes.

## People (fan 2D walking sheets; Jordan supplies or picks)
Already in `sources\galar` (Zender1752, "free use, credit appreciated" - check each page): player M (Victor) + F
(Gloria), Hop, Leon (a commission - check terms), Marnie (+ Izzyvicious' Gen 5 Marnie), Bea, Nessa, Sonia (+ v2,
professor coat), Klara, Chairman Rose, Oleana, a Lass; `galarian overworld sprites.png` (+ shiny) for followers / wild;
class sheets trCafemaster, trCameraman, trDancer_F, trDocotrF, trDoctorM, trFisherF, trGentleman, trMadame, trModel,
trPokemonbreederF / M, trPostman, trReporter (source to note). Battle portraits: Showdown's Gen 8 set (credited).

| Who | Role | Sheet? |
|---|---|---|
| Victor / Gloria | player (picked at start) | yes |
| Hop | rival | yes |
| Leon | Champion | yes (check terms) |
| Mum; Hop's mum + grandparents | Postwick | **need** |
| Professor Magnolia | Route 2 | yes (12-08, Gemini) |
| Sonia | assistant -> professor | yes (2 looks) |
| Marnie | rival | yes |
| Bede | rival -> Fairy Leader | yes (12-06) |
| Chairman Rose, Oleana | Macro Cosmos | yes |
| Milo, Nessa, Kabu, Allister (Sh) / Bea (Sw), Opal, Melony (Sh) / Gordie (Sw), Piers, Raihan | Gym Leaders | all yes (12-06: Jordan's sheets) |
| Team Yell grunts M / F | Marnie's fans | yes (12-06) |
| Macro Cosmos staff, League Staff, Gym Trainers, Rail Staff | story / Gyms | League Staff (man) yes 12-08 (Gemini); rest **need** |
| Sordward, Shielbert | post-game | yes (12-08, Gemini) |
| Ball Guy, Cara Liss, Digging Duo, Boutique / Hairdresser clerks, Battle Tower staff | services | **need** |
| Center nurse + Mart clerk (Galar uniforms) | Centers | **need** |
| Classes: Youngster, Lass (yes), Hiker, Backpacker, Worker, Pokemon Breeder (yes), Fisher F (yes), Gentleman (yes), Madame (yes), Model (yes), Cameraman (yes), Reporter (yes), Doctor (yes), Dancer F (yes), Cafe Master (yes), Postman (yes), Schoolkids, Musician, Police, Swimmers, office workers | trainers / townsfolk | partly |
| DLC (questions 2): Mustard, Honey, Avery, Hyde, Peony, Peonia (+ Klara yes) | IoA / CT | **need** |
Exact names and who stands where come from the file (0h) before Jordan is asked for sheets.

## Region Checklist (artifact 61uNN8boZjeTBwRSFLyDyB): how Galar meets each row
- **Battle backgrounds, the game's way:** Shield's own battle stages `a_btl01-41` live, else the field behind you. -> yes.
- **Trainer battle portraits:** Showdown's Gen 8 set (credited). -> yes.
- **Overworld sprites, no stand-ins:** People above; none left at close (Team Yell / Rail Staff today).
- **Own music:** Shield's area BGM (0g). -> yes (12-07, main d559d51ac: dev/builders/galar_music.py, 41 tracks, 32 maps + 101 rooms + Center/Lab/Gym lobby; battle themes: galar-2's, main 3ad010f0f - 31 themes + 3 fanfares by kind / name / legend / room, Dynamax crowd versions).
- **12-07 checklist audit, still open:** ~~Champion Cup rematches~~ (done 12-07, main 84636c2a6: src/world/galar_cup.py, galar_cup 27; 12-07 later: rare League Cards unlock the special Trainers, desk invitations, Hop Gigantamaxes his Corviknight (Shield marks it), the 15 Challengers' own pictures from their models - galar_cup 37), ~~old menu entries~~ (done 12-07, b7cd3f2bc), stand-ins (Peony, Mayor, Mustard: part), canon checker (?), canon_species_galar (part), turn-by-turn Leaders/Leon check (part).
- **Live 3D from the game's models:** 0b-0e. -> yes.
- **Centers / Marts, one builder, own people:** SwSh's Center holds the Mart counter: one builder from `a_*_pc0101`,
  each town's own people. -> yes.
- **Walkable Gyms:** 8 Gyms with their missions + stadium. -> yes.
- **Journal leads / Quest Book:** GALAR in guide.WALKED_REGIONS after the pilot (Journal lane); arcs per Gym + Darkest
  Day + post-game; SIDE quests; Feats.
- **Old menu buttons cleared:** menu-era Galar retired once replaced.
- **Story gates checked:** badges, endorsement, Wild Area dens' star levels by badges, `galar_gates`.
- **Canon content checker:** trainers / teams, items, hidden items, wild tables vs the file (`galar_canon`).
- **Scripted playthrough to Champion:** Postwick to Leon, stretches from saves, 0 stuck. -> DONE 12-08 (galar_playthrough, region/galar 82df42a80; notes galar_check/PLAYTHROUGH.md); GALAR to guide.WALKED_REGIONS via region-journal.
- **Post-title events played:** Sordward / Shielbert, the Weald legend, Hop.
- **League rematch / Gym Leader rematches:** the Champion Tournament (no level scaling). -> yes.
- **Battles turn by turn:** Hop, a Gym Leader, Eternatus, Leon, a raid (if picked).
- **Old saves loaded:** menu-era Galar saves load (`galar_engine`).
- **Hall of Fame record:** yes (Wyndon).
- **Swarms / outbreaks:** Wild Area weather + dens + brilliant Pokemon on our swarm system. -> yes.
- **Every species in one playthrough:** the dex picked (questions 9), `canon_species_galar`.
- **Game Corner:** n/a.
- **Battle facility with BP:** the Battle Tower + BP shop. -> yes.

## Open questions for Jordan
`questions/GALAR.md` 1-10, asked as cards by the hub.

## Risks (honest)
- Ground / collision: solved 12-06 (the file's own floor / wall collision). Still to watch: 2-4 tile wide paths at 2 m
  may feel narrow - the measurement picture shows it.
- GFBMDL is a second model reader (Trinity's doesn't carry over): 1-2 session-days for 0b.
- The Wild Area is one huge area: cut by its named zones; the scene size cap matters.
- DLC needs the update NSP dumped from Jordan's own Switch (questions 2); Sword-only Leaders need sheets with no file.
- Sprites: ~25 named people without sheets.

## Parked / out of scope
- Rotom Rally, online raids, trades and Battle Stadium. (Camp / curry, offline Pokemon Jobs and League Card customising
  were picked 12-14: "Canon gaps" G9, G10, G15.)
