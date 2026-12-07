# Paldea: skipped or stood in, to verify at the end of the region

Jordan (12-07): "Note anything skipped for the end of the region to verify. Nothing is fully signed off as skipped until the final pass."
Each line says what was skipped, where, and why. paldea-2 adds lines with every report.

## Batch 1 content (31e19f30f)
- Bottle Cap item ball, Mesagoza Plaza 50,33: there is no Bottle Cap item in our game.
- Gimmighoul Coin x15 item ball, Mesagoza East 94,184: there are no Gimmighoul Coins in our game.
- Hidden spots with no Area One draw table (riverside, town, lake):
  - Area One North 31,0; 58,3; 87,0; 145,6; 86,8.
  - Area One Road 2,61; 83,87; 108,87.
- Hidden spot at Cabo Poco 184,27 (area 24 ocean): it has no draw table. The pilot's maps got no hidden items in 31e19f30f; this is checked again in step A3.
- Hidden items are found once. In Scarlet each spot re-rolls every day.
- Trainer prize money uses the engine's class rate. The file's own rates (8-23) are kept in paldea_content.json; using them needs an engine change.
- Trainer sight: none, as in Scarlet, where you talk to a trainer to battle. The file's popup line at 4.5 m isn't shown.
- Stand-in art:
  - Trainer walking sheets: kx_youngster, kx_schoolgirl, kx_school_girl_t, kx_worker_1, kx_hiker, hg_delivery.
  - Battle sprites: exdy_youngster, exdy_schoolgirl, preschooler_f, janitor, hiker, exdy_worker. There is no courier sprite.
  - The League Rep uses kx_clerk.
- Team Star grunt battle portraits (star_grunt_f/m.png): none. Scarlet has no 2D portraits. Getting them needs a source OK (Showdown Gen 9 download, or a render of the 3D model).
- Stand-in walking sheets (Jordan 12-07: keep): grunts kx_punk_f/m, Jacq kx_scientist_m.
- Oinkologne: the female form isn't separate in our game, so both forms' weights are on 916.
- Poco Path lighthouse music: Scarlet plays none there (SOUTH_NO_BGM), but ours falls back to the path's track.
- The Academy's lively track resolves to the same stems as Mesagoza's c01.
- Area One's east field: not cut (a later batch). SOUTH_PROVINCE_AREA_1, the menu-era key, is left alone.

## Pilot close-out (A)
- Nemona's house: four floor tiles by the side walls (1,2 / 2,2 / 3,2 / 28,2) are shut. The scene has no floor under them, and that made the whole house draw flat.
- Lighthouse ladder middle: still the stand-in, which repeats the lighthouse model's own textured ladder run. The template now reads. Its model (objects_un_temporary_ladder_500_01) is an untextured white 5 m piece, placed only at the foot and the top. Scarlet's file has nothing between them, because the climb is a camera scene there.
- Inlet Grotto wild: the file has no spawn area of its own for the grotto (it's part of Area One). Its pool is the area-1 species of biomes 12/13 (Houndour 60, Pawmi 5). Reading 12/13 as the cave's biomes is my guess: the file's biome numbers have no names.
- Poco Path wild: the whole Area One table. Scarlet spawns by the biome under you, and Poco Path's own biome mix isn't read.
- The menu-era pools PALDEA_ROUTE_1_PERCENTAGES and INLET_GROTTO_PERCENTAGES are left in the file, unused by the walked maps.
- Cabo Poco's pilot balls stand on Scarlet's event_hidden_item spots. In Scarlet those 32 spots (Cabo Poco 19, Poco Path 11, Inlet Grotto 2) are respawning draws. Only the pilot's 4 story balls are placed on them.

## Batch 2 block-out (B, proposal only)
- Cuts redrawn 12-07 (Jordan: every walkable tile assigned; one map per file area). Area Three's south-east corner is now in AREA_THREE, and Area One's east field is AREA_ONE_EAST (Batch 2). Notes: paldea2/batch2/BATCH2_CUTS_V2.md and coverage_south.png. To check at the end:
  - 18 stray 4 m cells at outline seams have no map (about 290 m²).
  - a_d02, a small unnamed area in a_w05, is given to Batch 3 unless it turns out to be a den.
  - The coverage's "walkable" is terrain only (land, slope at most 0.9). Models (buildings, rocks) aren't counted.
  - The built maps grow by their own outline leftovers (a_w01 / a_w02 strips) when Batch 2 exports. Until then those strips are unowned in the game.
- Whole-area map sizes, measured off-game only (scene load, frames, covers and walk_heights): AREA_TWO enters in about 6.8 s against Mesagoza Plaza's 2.0 s. Still to measure:
  - the real walk in the game, after the OK;
  - the game's 512x512 grid setup;
  - a slow PC (Mesa).
- The olive-roll course: Jordan 12-07 chose a walkable push puzzle (engine card by region-paldea). The course is in tiles in the notes (paldea2/batch2/OLIVE_COURSE.md). Guesses to check:
  - The block walls open when their trainer is beaten.
  - The north basket is decoration.
  - The two extra olive spots (28,44 / 57,48) have no known use.
  - Whether the lone Smoliv and Tarountula stand or wander.
  - The outer low net (net01) is left out; the invisible walls stand in for it.
- Cortondo insides (Jordan 12-07): Katy's Gym lobby, plus the four houses on one shared inside, each with its own people. The sandwich shop is an outdoor counter, because there are no picnics.
- a_w23_i01 (inside of the Mesagoza gates): not planned. Still to check whether the story needs it.
- Hidden items, areas 4 and 8 (read 12-07): tables exist only for area 4 prairie (1006) and riverside (1007), and area 8 rocky_area (1017). Only 77 of the 167 spots in the cuts get a draw. These have no table and are skipped:
  - area 4 olive groves (45) and town (23);
  - area 4 rocky_area;
  - area 8 prairie;
  - edge spots from areas 1, 7 and 15.
  - Area 1 flower_field (1002) has a table but it is empty.
- Wild: the old "version 12/20" read was a layout offset, not a version. The real flags say Pikachu and Growlithe are in both games. Gulpin in area 8 is Violet-only, so it is left out of a Scarlet-based pool.
- Mario (area15 Businessman, Lv 23-24): placed where the file stands him, Stony Cliff tile 133,32, facing south.

## Batch 2 build (paldea-2, 12-07)
- Coverage not grown into (each would move a built map's origin, and with it story spots, checks and Journal markers):
  - The a_w01 west strip (2148-2332 / 1068-1484) has no map. It is proposed for Batch 3's Area Four.
  - Mesagoza's north edge (2332-2452 / 1996-2024) is kept off on purpose, as in Batch 1 (the cliff behind the Academy).
  - The a_w01 sliver west of Cabo Poco's box is still unowned.
- Mesagoza's west and east gates: the city collision shut the last 3-6 tiles of each archway. The builder opens them where the scene has ground (paldea.py _gate_gap: 57 tiles west, 156 east). Walk both gates in the game to check them.
- Area One East touches Cabo Poco (24 seam tiles), as the file's ground does. There's no story gate there, the same as Cabo Poco to Poco Path. Check this doesn't open a way round the opening story.
- Pockets: some seam tiles open onto ground reached only from the other map, as in Scarlet (for example, an Area One Road ball reached from Area Three). These maps are marked "split" for the reach check: Cabo Poco, Poco Path, Area One Road, Area One North, Mesagoza East, Area Three and Area One East.
- Cortondo has no town music of its own inside AREA_TWO: the whole map plays the South Province field theme. Scarlet switches to the town theme (south_town) in town. The houses play south_town and the Gym lobby gym_front_in_south.
- Cortondo's four house doors are made up. The file has no doors, because the houses are shut in Scarlet; the door spots come from each house model's door part. The houses' people are ours too (one each, our own words).
- Katy stands on her court and only talks. Her battle and the Gym test wait for the olive-course engine card.
- Olive course, pushed one tile at a time (region-paldea's crates). Scarlet rolls the olive with physics, so these are guesses to check:
  - The boards and the goal ramp (up to 4.5 m) are pushed up like flat tiles.
  - The hurdles (1 m) are read as walls, but the olive may roll over them in Scarlet.
  - Diagonal and long rolls become straight one-tile steps.
  - 131 course tiles are shut in AREA_TWO's walk grid now (hurdles, board edges). They need opening when the puzzle is wired (paldea2/batch2/olive_course_spots_area_two.json).
- League Reps for Areas Two and Three: none placed. Which trainers count, and the TM, are unknown.
- Trainer sprites for the Batch 2 classes (worker, chef, businessman, musician, artist, model, karate and the student types) are the nearest existing ones, as in Batch 1.
- Mario (area15_trainer_businessman_1) stands on AREA_THREE at the nearest open tile to his file spot (3267.6, 1995.5). That spot is in a_w15 (Stony Cliff), just outside AREA_THREE's own ground.
- Ball items "not in our game" are skipped: Tera Shards, mints, Bottle Cap, Cracked Pot, Gimmighoul Coins and Moon Stone. Check Moon Stone: it should exist.
- Wild levels: AREA_TWO 10, AREA_THREE 12 (the file's median minimum is 10 for both, and trainers go up to Lv 17), AREA_ONE_EAST 7. Check these against canon levels.
- The whole-area maps have no flat preview in dev/builders/out/maps. They are over 300 tiles a side, and live 3D draws them.
- Load and frame times, measured in the game (headless, real GPU, 12-07), first entry / later entry / frames:
  - AREA_TWO: 3.2 s / 0.6 s, 65-73 fps.
  - AREA_THREE: 4.8 s / 0.9 s, 58-69 fps.
  - AREA_ONE_EAST: 0.85 s, about 170 fps.
  - Mesagoza: 1.6 s, about 150 fps.
  - Still to measure: the real window, and a slow PC (Mesa).
- The Journal guide in AREA_THREE: while the tracked mission points off the map, finding its way searches about 75,000 tiles and takes about 350 ms. On maps over 300 tiles a side it now runs every 6 tiles or 5 s instead of every step and second. That still leaves a short hitch every 6 tiles. A proper fix belongs to the Journal lane: a distance field worked out once from the goals.
- Olive course for the crate engine: the olive picture is assets/tiles/paldea/olive.png (Scarlet's model at the live camera's 24 degree pitch). Its spots in AREA_TWO tiles are in paldea2/batch2/olive_course_spots_area_two.json: start 110,270, the goal basket's 24 tiles, staff 113,276, the trainers and the walkable outline.

## Katy's Gym Test (region-paldea, cacda4c2a)
- The olive moves one tile per push, like the other regions' crates. In Scarlet it rolls freely and gathers speed. Solved in 27 pushes from the start.
- Scarlet's invisible walls around the course are a shut ring of tiles. You get on and off by two Gym Staff pads (lift warps), not by walking in.
- The trainers' block walls stay shut, and the Smoliv pens behind them can't be reached. The Smoliv and Tarountula on the course don't move or block the olive.
- Gym Trainers Esmeralda (Kricketune Lv13) and Antonio (Venonat Lv13): names and teams from earlier reading, not yet checked against the file. Sprites are stand-ins: acetrainer_f/m, sheets kx_ace_f/m. They are optional; Katy only needs the olive in.
- The Gym lobby has a receptionist at (8,8) (stand-in sheet kx_clerk) for the sign-up. The staff's sheet is kx_gym_guide.
- Katy fights on her court with Nymble 14, Tarountula 14 and Teddiursa 15 (Tera Bug), taken from the menu-era Gym data. Prize: 5 Poke Balls and TM021. Her lines are our own.
- The second basket full of olives is shut scenery.

## Batch 2 story (region-paldea)
- Klawf: two battles at Scarlet's nushi_iwa spots (Lv16, then Lv16 with a +1 Attack/Defense aura after the Herba Mystica). Its moves are its level-up moves, not checked against the file's Titan set.
- After Klawf, your ride doesn't learn Dash: the engine has no ride speed in Paldea yet. Arven's sandwich is only lines.
- Nemona on Katy's court talks only; there's no battle. Her lines are ours, not the file's champ events.
