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
- Trainer prize money uses the engine's class rate. The file's own rates (8-23) are kept in paldea_content.json; using them needs an engine change. **Done 12-12 (F11):** see F11 below.
- Trainer sight: none, as in Scarlet, where you talk to a trainer to battle. The file's popup line at 4.5 m isn't shown.
- Stand-in art:
  - Trainer walking sheets: kx_youngster, kx_schoolgirl, kx_school_girl_t, kx_worker_1, kx_hiker, hg_delivery.
  - Battle sprites: the Students' (exdy_schoolgirl, preschooler_f ...). The other classes are Showdown's Gen 9 ones since 12-12 (F7).
  - The League Rep uses kx_clerk.
- Team Star grunt battle portraits: done 12-12 (F7), Showdown's, Scarlet's or Violet's look.
- Stand-in walking sheets (Jordan 12-07: keep): grunts kx_punk_f/m, Jacq kx_scientist_m.
- Oinkologne: the female form isn't separate in our game, so both forms' weights are on 916.
- Poco Path lighthouse music: Scarlet plays none there (SOUTH_NO_BGM), but ours falls back to the path's track. Done F14 12-12: silent, as in Scarlet.
- The Academy's lively track resolves to the same stems as Mesagoza's c01.
- Area One's east field: not cut (a later batch). SOUTH_PROVINCE_AREA_1, the menu-era key, is left alone. **Done (Batch 2):** cut as AREA_ONE_EAST.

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
- Katy stands on her court and only talks. Her battle and the Gym test wait for the olive-course engine card. **Done:** Katy's Gym Test and battle (cacda4c2a, below).
- Olive course, pushed one tile at a time (region-paldea's crates). Scarlet rolls the olive with physics, so these are guesses to check:
  - The boards and the goal ramp (up to 4.5 m) are pushed up like flat tiles.
  - The hurdles (1 m) are read as walls, but the olive may roll over them in Scarlet.
  - Diagonal and long rolls become straight one-tile steps.
  - 131 course tiles are shut in AREA_TWO's walk grid now (hurdles, board edges). They need opening when the puzzle is wired (paldea2/batch2/olive_course_spots_area_two.json).
- League Reps for Areas Two and Three: none placed. Which trainers count, and the TM, are unknown.
- Trainer sprites for the Batch 2 classes (worker, chef, businessman, musician, artist, model, karate and the student types) are the nearest existing ones, as in Batch 1.
- Mario (area15_trainer_businessman_1) stands on AREA_THREE at the nearest open tile to his file spot (3267.6, 1995.5). That spot is in a_w15 (Stony Cliff), just outside AREA_THREE's own ground.
- Ball items "not in our game" are skipped: Tera Shards, mints, Bottle Cap, Cracked Pot, Gimmighoul Coins and Moon Stone. Check Moon Stone: it should exist. **12-10:** it does - the evolution stones are cases.STONES, which the ball reader missed; Moon, Sun, Dusk, Dawn, Shiny and Ice Stone balls are placed now (below).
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
- After Klawf, your ride doesn't learn Dash: the engine has no ride speed in Paldea yet. Arven's sandwich is only lines. **Done 12-12 (F11).**
- Nemona on Katy's court talks only; there's no battle. Her lines are ours, not the file's champ events.

## Batch 3 build (paldea-2, 12-07)
- Brassius's Gym lobby (a_t04_g01): in this copy of Scarlet the room is a single vertex-coloured placeholder model (plan_vc) with no textures and no collision file. Its walk grid comes from that model's own faces, so it's drawn plain beige. To check: find the lobby the game really draws (perhaps another room's scene), or use a stand-in.
- Artazon's music: SET_STATE_EAST_T04 doesn't resolve to a stream through PLAY_BGM_FIELD (svmusic). It plays the Los Platos town track (south_town) for now; the houses and the sandwich shop do too.
- The Segin base plays West Province Area One's field track (west_mountain). The file's area table gives the base no music of its own; the base's event music (Star Barrage, VS_AJITO) is region-paldea's. The Star Barrage's and the boss's own themes: F14 12-12.
- The Segin base: its outline runs through open ground (barricades only by the gates). Every seam tile more than 12 tiles from the file's two gate exits is shut on both sides, so the base is walled by an unseen line on its outline (410 tiles). Check this against Scarlet's own fence.
- The sandwich shop is a talk-only counter. Sandwich making is not built.
- The Artazon houses (a_t04_i01-03) are shut in Scarlet. Ours use the file's a_t04_i01 inside (a_com_house_a02) for all three, with our own people.
- The cafe, bakery, canned-food shop and restaurants' doors in Artazon: not opened (no rooms, no door menus yet). **Opened 12-07:** into the shared rooms (Shops, below).
- 12 of the 30 Sunflora and 6 of the 7 Sunflora pots sit on shut tiles (roofs, hedges, the pots' own models). batch3_spots_tiles.json gives each one's nearest open tile.
- West Province Area One's split line follows cliff bands (west_one_split.json: 5 walkable 4 m cells cross it, against 204 on a straight line at north 2200). The two halves meet on 26-29 seam tiles, all around x 614-698.
- Area Four's Center and West One's south-west Center sit on an outline: their shop counters fell in the next map. Each has one nurse, with the clerk standing on the other nurse spot.
- One Area Three ball (itemball_area15_19, old flag pd_area_three_129) is now in Artazon under a new flag. The other Area Three balls keep their flags: paldea_content now reuses a ball's flag.
- Items we don't have (Tera Shards, Mints, evolution stones, Cracked Pot): skipped balls in paldea_content.json "skipped".
- Hidden spots with no draw table in the file: Area Five mountain / ocean; Area Three prairie / riverside (area 8 has a rocky_area table only); West One rocky_area / beach / ruins / ocean (area 9 has mountain and riverside only). Listed in paldea_content.json "skipped".
- New trainer classes' stand-in art: researcher (exdy_scientist_m, kx_scientist_m), dragon tamer (dragon_tamer, kx_ace_m), taxi driver (sd_cabbie, kx_man_2), school children (school_kid_m/f, kx_school_boy_t / kx_school_girl_t), senior student f (exdy_schoolgirl, kx_schoolgirl).
- Wild pools: Scarlet's area tables 5, 7 and 9 (version S), at the levels' median (16, 18, 16). As in Batch 2, the file's biomes and time of day are not used.
- The Open Sky den: fought outdoors at the file's spot, as Klawf was. The file's a_w09_nushi room is not built.

## Batch 3 story (region-paldea, 12-07)
- The Sunflora hunt uses 10 of the file's 30 Sunflora spots (every third), so the test is ten to find, as Scarlet's. Which ten Scarlet places on a visit isn't read from the file.
- The Sunflora go home when you report to the Gym staff by the door; in Scarlet you hand them over in the Gym. Their lines are ours.
- Brassius: Petilil 16, Smoliv 16, Sudowoodo 17 (Tera Grass), from the menu-era Gym data; prize 5 Poke Balls and TM020. Moves are level-up moves, not the file's.
- Star Barrage: the file's first-visit numbers (30 Pokemon, Lv10-15, from the Dark crew's species weighted by their slots, drawn once in a fixed order). The ten minutes is Scarlet's; the file's lpCoefficient (League Points) isn't used. The grunts' rush at the gate and the boss's stage scene are lines only.
- Giacomo: Pawniard Lv21, then the Starmobile as Revavroom Lv20 (Tera Dark, its normal sprite: there's no Starmobile form). TM062 Foul Play as his prize is from memory, not from the file; check it.
- Giacomo and the grunts use the kx_punk_m walking sheet (no Giacomo overworld sprite yet). Cassiopeia's call after is one line, then talking to Giacomo again gives her 5,000 (Mela 6,000, Atticus 7,000) as money: our game has no League Points. The TM machine's upgrade isn't built.
- Bombirdier: two battles at the file's nushi_hiko spots (Lv20, then Lv20 with a +1 Sp. Atk/Speed aura); its aura stats and moves aren't checked against the file. The rock drops on the climb aren't built.
- After Bombirdier, your ride doesn't learn to swim: the engine has no ride swimming in Paldea yet. Arven's sandwich is only lines. **Swimming added 12-08 (Batch 8, paldea-2):** hms.RIDE_FLAGS PALDEA HM_SURF = pd_bombirdier, so every Paldea map's water opens after Bombirdier (Casseroya's islands need it). Check the earlier maps' seas and lakes for places swimming now reaches early.

## Batch 4 build (paldea-2, 12-07)
- Levincia's Gym lobby (a_c03_g01) uses Artazon's lobby model (a_t04_g01): the same untextured placeholder with no collision file. Its grid comes from the model's own faces.
- Levincia's music: SET_STATE_EAST_C03 doesn't resolve to a stream through PLAY_BGM_FIELD (svmusic). It plays Zapapico's town track (east_town) for now.
- The Schedar base plays East Province's field track (east_normal), as the file's area table gives it. The base's event music is region-paldea's. (F14 12-12, as Segin's.)
- The Schedar base: as with the Segin base, every seam tile more than 12 tiles from its two gates (both onto East One) is shut on both sides, and its edges with Artazon and Area Three are shut whole: 250 tiles. 53 seam tiles stay at the gates. Check this against Scarlet's own fence.
- Levincia's two inner districts (town_c03_02 / _03 streaming scenes) and Zapapico's small props are missing from the field pack the placement index reads. svscene.EXTRA_SCENES reads them from their copies in the resident_gym_koori_course packs. Mesagoza's town_c01_01 and parts of Cortondo's are missing too and are left out, so the built towns don't change. To check whether the built towns lack people or doors because of it.
- Levincia's shops, restaurants and stands: not opened. They wait on Jordan's shop rule (paldea2/batch4/SHOP_LIST.md). Cosmetic shops (hair salon, boutiques, eyewear, phone shops, picnic goods) stay shut under that rule. **Opened 12-07:** under that rule (Shops, below).
- The towns' own sandwich rooms (a_c01_sandwich01-06, a_t03/t04/t07_sandwich01, a_c03_sandwich01/02) and Levincia's hair salon (a_c03_hairsalon01) have no model or collision in this copy of Scarlet.
- Hidden spots with no draw table in the file: in East Province Areas One to Three (rocky_area, town, ocean and others; listed in paldea_content.json "skipped").
- New trainer class: waiter (exdy_waiter, hg_waiter).
- Wild pools: Scarlet's area tables 15, 16 and 14 (version S) for East Province Areas One, Two and Three, at levels 20, 23 and 26 (the middle of each area's trainer levels). As before, the file's biomes and time of day are not used.
- The Orthworm den: fought outdoors at the file's spots. The file's a_w14_nushi room has no model in this copy.
- East Province Area One is the biggest map so far (828 x 674). Its in-game entry is measured in the build notes (paldea2/batch4/BATCH4_BUILD.md).
- Levincia walks on the city's own collision (svcity, like Mesagoza). Land with no city model on it is walked on the terrain, over the bay's 18.9 m sheet. Check in game: the north-west hills behind the city (under trees and hedges, left shut), the west beach patch (not joined to the streets), and the court's walk height (43.9 m against the event spot's 45.2). Looked 12-08 (play camera, paldea2/looks_12-08/lv_walk.png): the streets, court and bridge look right; the north edge (52,5) shows sand and hill pieces with white past them (the edge of the cut, sent to paldea-2); no west-beach tile is open.
- Zapapico's terrace walls and cliffs and the Schedar base's ledges stand 3-7 m over the walk floor (1,279 and 678 tiles). Flagged to region-paldea, not changed. Verify in game whether any are terraces to walk on top of. Looked 12-08 (region-paldea, rendered in game from 4 sides, notes paldea2/looks_12-08): Zapapico's are the quarry yard's walls and earth mounds, none a walk-on top. Schedar's (sc_under.png) are cliff overhangs and the stage's scaffolding, none a walk-on top.

## Shops (paldea-2, 12-07: Jordan's rule via region-paldea)
- Opened: 64 doors and 13 outdoor counters across Mesagoza, Cortondo, Artazon, Levincia and Zapapico (dev/builders/town_maps/paldea_shops.json). Each door leads into its kind's one shared room from the file:
  - sandwich shops, cafes and bakeries: a_com_sandwich01 (Artazon's sandwich room);
  - restaurants: a_t06_g10 (Medali's Treasure Eatery, which is also Larry's Gym later);
  - Sure Cans, Aquiesta Supermarket, Chansey Supply and Delibird Presents: a_sch_shop01 (the Academy store).
  - Verify that one room per kind reads right in every town, and the clerk spots behind each counter.
- Names are from Serebii's Paldea pages, so the '?' marks are cleared: Chansey Supply, Delibird Presents, Sure Cans, Aquiesta Supermarket, Artisan Bakery, Every Wich Way, Seabreeze Cafe, Go-For-Broke Grill, Seafood Fresco, Sushi High Roller, Jade Palace Garden, Gastronome En Famille, Barato's, Smoochurro, Kanto Crepes, Sugar-N-Ice. Two file kinds are still ours: deli = Deli Cioso, patisserie = 'Patisserie'; both are only building fronts, so shut.
- Menus are not in yet: meal clerks say 'not ready' (region-paldea's meal engine reads each clerk's "meal"). **Menus in 12-07** (src/world/meals.py; check paldea_meals). The store clerks use the plain SHOP stock with a "shop" tag (ingredients, medicine, items); their own Serebii stock is to verify.
- Shop doors have no building letter (23 letters can't cover Mesagoza's fronts): a D in the picture's own wall.
- Shut, cosmetic: hair salons (2), bag/hat/shoe/sock boutiques (8), eyewear (2), ride gear (1), phone carriers (3), phone cases (5), Picnic Knacks (2).
- Shut, building fronts the file gives no door: banks (2), post offices (2), bookshops (2), variety stores (5), and food or item fronts with no door: in Mesagoza 1 Chansey Supply, 1 Sure Cans, 1 bakery, 1 cafe, 1 deli, 1 Spanish bar, 1 family restaurant, 1 seafood and 1 sandwich shop; in Artazon 1 bakery, 1 cafe and 1 deli; in Cortondo a deli and a patisserie; in Levincia 1 deli, 1 seafood and 1 sushi.
- Three Mesagoza doors lie outside every built Mesagoza map (east end, about 2536-2562, 1748-1778): Barato's, Go-For-Broke Grill and Every Wich Way. Not opened.
- Chic Kebab (on Serebii) has no stand placed in the file's five towns: not built.

## Batch 4 story (region-paldea, 12-07)
- (Redone in F10, 12-13: see its section at the end.) Iono's Gym Test: you walk up to Mr. Walksabout and talk to him in each round's crowd. In Scarlet you point a cursor at a camera feed. There's no Give Up and no wrong-pick count. The stream window's chat lines and hints are ours (the file's pop-up texts are empty in this copy).
- Mr. Walksabout uses the kx_gentleman walking sheet (no sprite for Clavell's disguise). **F13 12-12:** now on Clavell's own sheet (Jordan OK'd 12-09). In round 3 he stands on the quay below the bridge, because the file's boat isn't built.
- The crowd Pokemon have no species in the file: ours are Pichu, Mareep, Shinx, Wattrel, Tadbulb and Pawmi. Crowd looks are mapped from the file's townsfolk kinds to our sheets.
- The file has four fan trainers, but the test has two fan battles. We use gym_denki_02 (Tynamo, Flaaffy) after round 1 and gym_denki_04 (Magnemite, Dedenne) after round 2. Luxio's and Pincurchin's fans aren't used.
- Iono: Wattrel, Bellibolt and Luxio 23, Mismagius 24 (Tera Electric), with 5 Poke Balls and TM048 Volt Switch. Moves are level-up moves. Her mid-battle chat and the three-way intro choice are lines only.
- Mela: Torkoal Lv27, then the Starmobile as Revavroom Lv27 (Tera Fire). Her levels and TM038 Flame Charge are from memory, not the file; check them. She and the grunts use the kx_punk_f walking sheet.
- The Schedar Star Barrage: the file's first-visit numbers (30 Pokemon, Lv15-20, weighted by the Fire crew's slots, drawn once in a fixed order), with ten minutes as before.
- Orthworm: two battles at the file's nushi_hagane spots (Lv29, then Lv29 with a +1 Defense/Sp. Def aura). The level and aura aren't checked against the file. The chase as it tunnels and the den's wall aren't built.
- Shops (Jordan 12-07): every food and shop door opens into a shared room of its kind (a_com_sandwich01, a_t06_g10, a_sch_shop01), being built by paldea-2. Meals give a short Meal Power (src/world/meals.py, 12-07): Encounter (a type), Catching or Exp., for 500 steps. The dishes, prices, step count and x1.5 strengths are ours, not Scarlet's; its Sparkling, Humungo, Item and Raid powers and its levels 1-3 are not built. Fronts with no door in the file stay shut.
- Item stores (12-07): Delibird Presents and Chansey Supply sell Bulbapedia's stock at its prices and badge tiers. Levincia has Levincia's battle items; Mesagoza has Mesagoza's (Cascarrafa's come with that city). "Postgame" items unlock once Paldea's League is beaten. Every item on both shelves is now in the game (12-07, Jordan: "Yes, add them"; check paldea_shop_items). Stand-ins to check at the end: our game has no natures, so a Mint gives the nature it names (that stat x1.1, the other x0.9; the Serious Mint clears it); a Bottle Cap raises the weakest IV to 31 (the games let you pick the stat); Throat Spray works after damaging sound moves only (not Growl or Sing); Heavy-Duty Boots also stop Toxic Spikes and Sticky Web from working, and a booted Poison type doesn't soak up Toxic Spikes; Ability Shield stops the Ability-changing moves but not Mold Breaker; an Eject Pack works only for drops during a move (not Intimidate). The Rotom Phone cases are cosmetic, so they stay off too.
- Sure Cans and Aquiesta Supermarket sell only sandwich ingredients. With no sandwich making, their clerks only talk.

## Batch 5 build (paldea-2, 12-07)
- Maps: Cascarrafa, Porto Marinada, the Navi base, the Asado Desert, West Province Area Two and Tagtree Thicket, all whole (paldea2/batch5/BATCH5_BLOCKOUT.md). West One North is re-cut at Cascarrafa's outline (the city's south Center now in Cascarrafa), East Three at the Navi base's, and Dalizapa Passage (subarea_d0811, Batch 6) is taken out of East Three, Zapapico and Tagtree (Jordan 12-07, after the whole-region check paldea2/PLACES.md). No ball changed its flag.
- Porto Marinada takes West Two's ground round the town (x 376-660, north 2912-3175): the road up to its own Center on the terrace and the lighthouse's foot, which the file's outline leaves out. Check the seam with West Two on the terrace.
- The Navi base: as with Schedar, every seam tile more than 12 tiles from its one gate (event_pos_ajito_doku_010_exit, onto Tagtree) is shut, and its edge with East Three is shut whole. Check against Scarlet's own fence.
- Kofu's Gym lobby (a_c02_g01) uses Artazon's lobby model (a_t04_g01), as Levincia's does: an untextured placeholder with no collision file. Its door (objects_un_gym_door01_003) comes from town_c02_field_streaming_m, which the field pack lacks (svscene.EXTRA_SCENES reads its copy in the gym_koori_course packs). The scene also adds Cascarrafa's townsfolk and shop doors.
- Cascarrafa's music: SET_STATE_WEST_C02 doesn't resolve to a stream through PLAY_BGM_FIELD (svmusic), and there is no PLAY_BGM_C02. It plays Porto Marinada's town track (west_t05) for now. The Navi base and Tagtree play East Province's forest track (east_forest), as the file's area table gives it; the desert west_desert, West Two west_mountain.
- Cascarrafa walks on the terrain collision (no svcity config): the deck probe found its streets drawn on the walk floor. Check in game that no street is walked under a terrace, and the waterfall's top. Looked 12-08: the walk-under spots are the foot of terrace walls and trees; no street under a terrace. The waterfall's top was not clearly seen from walk tiles (ca_fall.png shows terraces and rock); look again at the final pass.
- Walk-under, not changed: West Two's ruins by the desert edge (plan_ruin01 arch and walls, about 5,070 tiles under a surface 2-25 m up) and Tagtree's quarry scaffolding (t07scaffolding01/03). Check in game whether either has a top to walk on. Looked 12-08 (in game, 4 sides): West Two's walk-under spots are cliff overhangs, none with a top to walk on. Tagtree has rock masses up to 34 m over about 2,000 walk tiles (camera inside the rock): they are cliff models with a walk floor on top (svgrid had skipped every ground_ model); paldea-2 lifts the ground onto them in Batch 6's Tagtree re-export. Maps cut before that fix (West Two and older) were built the same way: walk each at the final pass.
- Shops: Cascarrafa's 11 doors open (Sure Cans, two Delibird Presents, Chansey Supply, a Spanish bar, a French restaurant, two Chinese restaurants, a bakery, a cafe, a sandwich shop). Shut: its deli and variety store (fronts with no door), and its cosmetic shops (two phone-case shops, picnic goods, eyewear, hats, bags, shoes, socks, ride gear, the hair salon). Porto Marinada has no shop doors (an outdoor market). Cascarrafa's Delibird Presents sells Mesagoza's battle items until region-paldea adds Cascarrafa's shelf.
- Mesagoza: the shop block now looks in the ACADEMY map too, so three doors in the Academy's part of the city open (Seabreeze Cafe 2417,1767; Barato's 2316,1771; Artisan Bakery 2306,1771). The three east-end doors stay shut.
- Wild pools: Scarlet's area tables 10, 11 and 13 (version S) for the desert, West Two and Tagtree, at levels 21, 24 and 28. Every built area now also takes the file's biome-wide rows (no area list; Jordan 12-07 "Yes, region-wide"): all 12 pools, Area One to Tagtree. An area's biomes are the file's hiddenItemBiomeTable for its area plus the biomes our hidden spots record on its maps; a row joins when its level range overlaps the area's wild band (level -2 to +1). The desert's Batch 5 rows were redone this way, so its out-of-band rows dropped (22 -> 13 species). To verify: the biome numbers' names (1 prairie, 2 forest, 4 desert, 5 mountain, 7 swamp, 8 riverside, 12 rocky, 14 beach, 15 flower field, 19 mine) are matched from the species, not read from the file. Later batches add theirs as they are built. Per-area lists: paldea2/region/biome_wide_pools.json in the notes.
- Hidden spots skipped: 36 with no draw table in the file (desert rocky/ruins, West Two ocean/town/rocky, Tagtree riverside/lake), and 84 on West Two whose table (1022, area 11 prairie) holds no item we have. Listed in paldea_content.json "skipped".
- Great Tusk's den: the file's nushi_jimen spots are all outdoors in the Asado Desert (the a_w10_nushi room isn't used), as with Orthworm. Story is region-paldea's.

## Batch 5 story (region-paldea, 12-07)
- (Redone in F10, 12-13: see its section at the end.) Kofu's Gym Test: the lobby gives you his wallet as a flag, not a Bag item. At the market he battles you through his Gym Trainer Hugo (Floatzel, Clauncher Lv28), then the auction. In Scarlet you bid with the menu; ours is a three-round sum (beat each bid, stay within his $50,000), and you keep the change. The bidders' numbers and lines are ours.
- Not built: gym_mizu_020_other (761, 3111), the file's second spot for Kofu on West Two's road; the crowd round Kofu's court (gym_mizu_040). Kofu leaves Porto Marinada once you've talked to him after the auction, and waits on the court.
- Kofu: Veluza and Wugtrio Lv29, Crabominable Lv30 (Tera Water), 5 Poke Balls and TM022 Chilling Water, from Bulbapedia's page. Moves are level-up moves.
- The Navi base: Youssef (Gulpin 30, Shroodle 31) battles you at the gate once Cassiopeia's called; a grunt by the crew's start spot starts the Star Barrage (the file's first visit: 30 Pokemon, Lv20-30, from the Poison crew's slots, drawn once in a fixed order; ten minutes). Atticus: Skuntank and Muk 32, Revavroom 33, then the Starmobile (Revavroom Lv32, Tera Poison), TM102 Gunk Shot. TM102 is from memory; check it. Clive's healing and the ten drink machines aren't built. After Atticus, talking to him again plays Youssef's thanks and Cassiopeia's call (7,000 as money) and Penny's visit in lines; Penny's materials and the TM machine upgrade aren't built. Youssef uses the kx_schoolboy sheet, Atticus kx_punk_m. The file's barrage Wooper is Paldean Wooper (form 1); the pool takes national numbers only, so it comes as plain Wooper.
- The Quaking Earth Titan: Great Tusk in Scarlet, Iron Treads in Violet (by the side picked), Lv45 at the battle spot, then Lv45 again at the den with a +1 Attack/Defense aura. The level and aura aren't checked against the file. The rock wall it breaks (Jimen_wall) and the chase aren't built; the second fight starts when you reach the den spot.
- Cascarrafa's Delibird Presents shelf (Bulbapedia). Six items added: Absorb Bulb, Luminous Moss and Snowball (hit by Water / Water / Ice: Sp. Atk / Sp. Def / Attack +1, used up), Utility Umbrella (rain and sun leave its holder's moves and the moves at it as they are; it does not stop Hydration-type abilities or Solar Beam's charge), Mirror Herb (copies a foe's rises once; the copy counts any rise asked for, even one at +6 already), and the Psychic Seed's words. The Cell Battery is now holdable too.

## Batch 6 build (paldea-2, 12-08)
- Maps: Medali, Montenevera, Dalizapa Passage, West Province Area Three and Glaseado Mountain, all whole (paldea2/batch6/BATCH6_BLOCKOUT.md, Jordan 12-08). Tagtree re-exported with its box to north 3624 (the 797-cell gap Batch 5 left); no ball changed its flag.
- Glaseado is a_w17 plus a_w19's ground east of x 2440 and south of north 4170, cut on straight lines, not yet moved onto a ridge or cliff top. The Batch 8 Gym (door 2842,3746) is inside it and shut until Batch 8. **Opened in Batch 8** (GLASEADO_GYM).
- Dalizapa Passage is a new kind of map, a tunnel under Glaseado's ground (the cave-floor mode: svgrid.cave_floor, svexport3d cave=, paldea_import CAVES). Its walked floor is the cave models' floors more than 2 m under the height map, carried on over ground at the height map's own height only in a pit 30 m or more under the ground within 16 m: the Center's cavern, and the two mouths' ends. Over the tunnel, its 3D view drops the terrain, every face more than 8 m over the walked floor, and every downward face (the ceilings). To check in game: the walls are tall enough, nothing hangs over the view, the Center's cavern looks right, and the cavern is a cave in Scarlet and not open to the sky. Looked 12-08 (dz_tunnel.png): the tunnel shows white sky through gaps and missing rock faces; sent to paldea-2. Glaseado keeps the surface over the tunnel, except the cavern.
- Dalizapa joins other maps only from its two mouths, and only where the two grounds are within 3 m (paldea.py CAVE_MAPS). Check both mouths in game.
- Music: Medali's town state (SET_STATE_WEST_T06) and the cave's (SET_STATE_CAVE_M_IN) don't resolve to a stream (svmusic). Medali plays Porto Marinada's town track (west_t05) and Dalizapa Glaseado's (north_normal) for now. Montenevera plays north_town, Glaseado north_normal, West Three west_mountain. Montenevera's Gym lobby plays gym_front_in_north and Medali's gym_front_in_west.
- Larry's and Ryme's Gym lobbies (a_t06_g01, a_t08_g01) use Artazon's lobby model (a_t04_g01), as Levincia's and Cascarrafa's do. Medali's small scene (town_t06_field_streaming_s: shop doors, carts, props) is missing from the field pack. svscene.EXTRA_SCENES reads its copy in the gym_koori_course packs.
- Shops: Medali's 15 doors open by kind, plus the Treasure Eatery's door into the shared eatery room (named "Treasure Eatery", for the Gym test). Montenevera's 3 open (Chansey Supply, Sushi High Roller, Every Wich Way). Medali's ice cream and crepe carts and its churros stand are counters, as in Batch 4: they are placed in the small scene. Shut and listed: the Chic Kebab carts (Medali 1977.9,3168.2; Montenevera 2711.9,4063.5), Deli Cioso (Medali and Montenevera, fronts with no door), Medali's post office and real-estate office (fronts).
- Wild pools: Scarlet's area tables plus the biome-wide rows, at levels from area_levels.json. West Three is area 12 at Lv 27 (forest, prairie, riverside). Glaseado is areas 17 and 19 at Lv 37 (cave, mountain, rocky, snowfield). Dalizapa is the cave-biome rows of areas 12, 17 and 19 plus the biome-wide cave rows, at Lv 37: the file has no table of its own for the passage. Check the species against Scarlet.
- Wild pools, 12-08 (the Encyclopedia's Batch 7 findings): South Six's swimmers (Magikarp, Basculin, Gyarados, Golduck, Whiscash) moved to its own Surf table, PALDEA_SOUTH_SIX_SURF_PERCENTAGES. Golduck and Whiscash walk on land too in Scarlet, so check that split. The "0.0%" rows in Area Four, West Two/Three, Glaseado and South Six are Scarlet's own weight-1 rare spawns (0.03-0.05%), so they're kept. Check them against the file.
- Izan in Alfornada keeps Scarlet's own trainer id (pd_tr_area06_trainer_deliverer_1): Alfornada sits inside the file's Area Six.
- Route menus: South Six's and the Cavern's old route_menu now list their real map exits.
- Looks 12-08: Dalizapa and Alfornada Cavern get a dark cave fog (CAVE_FOG in paldea.py), so the scene's missing rock past the tunnel walls shows dark, not white sky. Dalizapa's open-air mouths now have a dark sky too. Check it against Scarlet's caves.
- Looks 12-08: Levincia's terrain is now removed only under the city's own floors (paldea_import, LAND_OVER cities), so its north hills draw. Check the edge where the terrain meets the city's models.
- Hidden spots: Glaseado's snowfield spots draw from area 19's snowfield table (1037, Jordan 12-08). The others with no table are skipped and listed in paldea_content.json "skipped".
- Cliff shells (12-08, region-paldea's Tagtree look): svgrid skipped every "ground_" model as flat decor, so the walk floor ran on the height map inside Scarlet's cliff and rock models (each has its own _col.trcol). Now, where the height map is inside a ground_ shell, the ground is the shell's top, and steep walls shut. TAGTREE, WEST_THREE, GLASEADO, DALIZAPA and MONTENEVERA were re-imported with it (open tiles 5-11% fewer; Grusha's court stands on its cliff top). Verify: cliff tops that join nothing are walkable islands; built maps before Batch 6 (West Two etc.) still use the old rule and are not re-cut.
## Batch 6 story (region-paldea, 12-08)
- (Redone in F10, 12-13: see its section at the end.) Larry's Gym Test: the receptionist signs you up; the four clues are ours in short words (the Sugar-N-Ice cart's board, the Squawkabilly, the scratching behind the grate by the amphitheater - the file has no grate object, so it's an unseen spot at the plaza - and a regular at the eatery's counter). The three students (Santiago, Gisela, Adara) battle you for hints at the file's hint-people spots; the taxi driver and cleaner hint people aren't built. The waiter's four questions and their choices are the game's; every question is asked and only a full right order passes (Scarlet's own wrong-answer flow not checked). Larry sits at a table in the shared restaurant room (the file's spot, room-local -1.2, 22.4, isn't mapped to our room).
- Larry, Nemona and Geeta: Nemona's battle after the fifth Gym is outside the eatery (Scarlet's scene place not checked), Geeta stands beside her and gives TM171 Tera Blast win or lose (one: our TMs unlock the move for good; Scarlet gives five). Nemona's battle at the third Gym is in Levincia's Gym lobby (Floragato/Crocalor/Quaxwell line, Lv21-22), before Iono's sign-up (12-08). Her seventh-Gym battle isn't built (her battles here don't follow the order you take the Gyms).
- Jacq's Lucky Egg: Jacq stands in Montenevera's Gym lobby (in Scarlet it's given before the sixth Gym, wherever that is). Stand-in sheet kx_scientist_m as before.
- (Redone in F10, 12-13: see its section at the end.) Ryme's Gym Test: MC Sledge runs the three Double Battles, one talk each (healed between; Scarlet runs them back to back). Gym Trainer sheets are stand-ins (b2_musician, b2_guitarist, rocker portraits; kx_punk_m walking). Ryme's battle is a Double Battle with the crowd (12-08, battle_options crowd): three right answers in a row and the crowd cheers you (+1 to the better attack stat of each Pokemon of yours out), two wrong in a row and it cheers Ryme's side. Scarlet's crowd works on its own clock, not on answers.
- Story trainers can Terastallize by your starter ("tera_choice", common._story_team): Nemona's own starter.
- Montenevera's other lobby and stage people, and the Ryme concert scene, aren't built.
## Batch 7 build (paldea-2, 12-08)
- Maps: Alfornada (with Tulip's Gym lobby), the Ruchbah and Caph bases, Alfornada Cavern, South Province Area Six, North Province Area Three, North Province Area Two (a_w22's land only) and GLASEADO_NORTH, the rest of a_w19, all whole (one map per file area, Jordan 12-08, paldea2/batch7/BATCH7_BLOCKOUT.md). GLASEADO_NORTH is built now because North Three is only reached on foot through it. Its outdoor Pokémon Center counters are built, as on every Batch 7 map. Batch 8's story things inside it (the slope test, the Gym) aren't built yet.
- Alfornada Cavern is a cave map (paldea_import CAVES, paldea.py CAVE_MAPS), one map. The DLC caves and Groudon's spot stay shut (Jordan 12-08). Its floor runs from 12 to 321 m (median 222). Check in game that it is the cave's floor and not a lower or upper level. Its tunnel mask covers every tile, so its four mouths (the file's cave_entrance_trigger) are joined by hand (paldea.py _mouth): outside, the tile at the trigger; inside, the first cave floor at the same height, 40-50 m in. The entrance passages in between have no floor in the walk grid. Check each mouth in game: Alfornada's west side, South Six's two west-cliff mouths, and the north end onto West One South. It shows the same white gaps past its walls that region-paldea found in Dalizapa (seen at the north mouth, 12-08): fixed with Dalizapa's looks.  Its 3D scene had 258 walked tiles with no floor under them, so it drew as the flat picture; those tiles are shut (paldea.py _shut_holes).
- The bases: each joins its area only near its one gate (_gates_only): Ruchbah's at (2287.4, 4608.6) onto North Three, Caph's at (4171.6, 3750.4) onto North Two. Check that the fences hold everywhere else.
- Music: Alfornada south_t09, its Gym lobby gym_front_in_south, Ruchbah north_normal, Caph north_w22, the Cavern south_d0401, South Six south_normal, North Three and Glaseado North north_normal, North Two north_w22 (each map's SET_STATE from the file).
- Alfornada's observatory (Tulip's court) and its two pottery kilns are template objects. The object index (svscene cache/placements.json) was made before templates were read, so their models were added to it by hand for Alfornada (12-08). Other built towns' template-only objects may be missing the same way: check them.
- Shops: Alfornada's four doors open (Every Wich Way, the Artisan Bakery, the Seabreeze Cafe, Gastronome En Famille as the eatery). Alfornada's Gym lobby a_t09_g01 uses Artazon's lobby model, as the other lobbies do.
- Wild pools: Scarlet's area tables plus the biome-wide rows whose levels overlap the area's band. Levels: South Six and the Cavern 40, North Three 46, North Two 52, Glaseado North 42. North Three gets only beach-biome rows (10 species). Check the species against Scarlet.
- Hidden spots: 127 on Batch 7's maps have no draw table for their area and biome (ocean, riverside, town, flower, lake, mountain, rocky, ruins), and 14 more on North Two draw only items we don't have. All are skipped and listed in paldea_content.json "skipped". Tera Shards and the evolution stones listed as "not in our game" (Shiny, Oval, Ice, Leaf) are skipped too.
- Trainers: the Office Worker class ("ol") was new. It uses Alola's office worker portrait (sm_officeworkerf) and the kx_woman_1 sheet. The Area Six trainer Izan (IGN) wasn't found in the file. Check that he's in Scarlet.
- Cliff shells: maps built before Batch 6 still use the old floor rule and aren't re-cut (paldea2/batch6/shell_recut_scan.txt: West One, Areas Four, Five and Three have 35-50% of their tiles inside shells).
## Batch 7 story (paldea-2, 12-08)
- Nemona's seventh-Gym battle stands 2 tiles south of Alfornada's Gym door once you have Ryme's badge. The lobby sends you to her first. Her team: Lycanroc, Sliggoo, Pawmot and her starter's line, Lv42/42/42/43, Tera by your starter (team_choice, tera_choice). She gives 3 Max Potions. In Scarlet she comes before whichever Gym is your seventh, not always Tulip's.
- (Redone in F10, 12-13: see its section at the end.) Tulip's Emotional Spectrum Practice is a pick-list quiz: Dendra's first half (Joy, Anger, Surprise, Excitement), then Emily (Psychic trainer), then the second half (Excitement, Surprise, Joy, Anger, Joy), then Rafael. A wrong pose says "not quite" and you try again. In Scarlet you copy Dendra's poses live with buttons, against a timer. The Gym Trainers use stand-in sheets (kx_psychic), and Dendra uses kx_ace_f.
- Tulip at the observatory: Farigiraf, Gardevoir, Espathra, Florges (Tera Psychic), Lv44/44/44/45. She gives the Psychic Badge and TM120 Psychic.
- The Ruchbah and Caph bases: the grunt at the gate starts the file's Star Barrage (Fairy: 30 Pokemon, Lv30-40; Fighting: 30, Lv40-50; paldea_star_barrage_fairy/_fighting.json). Then the boss battles you, then their Starmobile (Revavroom Lv50, Tera Fairy / Lv56, Tera Fighting). Ortega gives TM079 Dazzling Gleam and Eri TM167 Close Combat. Cassiopeia's LP comes after each, as region-paldea's cleanup did for the first three bases: 8,000 and 9,000, our numbers on the same steps (check against Scarlet). Not built: the bosses' flashback scenes, the finale gathering at the Ruchbah base, Rika and Poppy.
- Ortega's team: Azumarill, Wigglytuff, Dachsbun (Lv50/50/51). Eri's: Toxicroak, Passimian, Lucario, Annihilape (Lv55/55/55/56). Both from Bulbapedia's pages. Moves are level-up moves.

## Batch 8 build (paldea-2, 12-08)
- Maps: Casseroya Lake (the rest of a_w18: the lake, its islands and shores), Socarrat Trail (subarea_area18forest) and North Province Area One (a_w21), all whole, one map per file area as Batch 7 (paldea2/batch8/BATCH8_TIP.md). Casseroya is the biggest map yet (868 x 696 tiles, 2.3M triangles, 16 MB scene); check that it loads and draws fast enough on the phone.
- Casseroya Lake's water: Scarlet's height map holds the lake as a flat plane at 31.98 m and draws the water from models we don't read, so the importer takes that plane as water (paldea_rom_tools svgrid.LAKES, drawn as a flat water sheet in 8 m squares). The islands are reached by Surf, not joined by land. Check the shoreline against the game, and whether any shallow walkable margins became water.
- Grusha's Gym lobby a_w17_g01 (door objects_un_gym_door01_006 on Glaseado) uses the same lobby model as the other Gyms.
- Music: Casseroya and Socarrat Trail north_lake (SET_STATE_NORTH_LAKE, new from the file), North One north_normal, Grusha's lobby gym_front_in_north.
- Wild pools: Scarlet's area tables plus the biome-wide rows whose levels overlap the area's band. Levels: Casseroya 55, Socarrat Trail 56, North One 50. Casseroya has a Surf table of its own (the lake-biome rows, Dondozo and Tatsugiri in the water); Socarrat Trail gets forest-biome rows only. Check the species against Scarlet.
- Hidden spots: 136 on Batch 8's maps (Casseroya 51, North One 85) have no draw table for their area and biome (ocean, rocky, riverside, snowfield, flower, ruins, lake, bamboo): skipped by the usual rule and listed in paldea_content.json "skipped". Casseroya's 592 shore spots draw from an all-Feather table, given as our Gen 5 Wings (paldea_content: only for a table with nothing else we have, so earlier maps are unchanged); 469 of them stand on open ground in the built map.
- A map this big (Casseroya 868 x 696, North One 628 x 690) can't draw its flat picture: one open tile with no floor in its 3D scene makes the game fall back to flat, and that crashed (North One's one lake-edge tile, now shut by _shut_holes). Any later scene hole on these maps would crash the same way; check on the phone.
- No new trainer classes: every Batch 8 trainer is a class Black 2's sprites already cover (_B2_CLASS) or a Student.

## Batch 8 story (paldea-2, 12-08)
- (Redone in F10, 12-13: see its section at the end.) Grusha's Snow Slope Run: the Gym staff west of Glaseado's Pokemon Center starts a 90-second clock; stepping into the goal at the foot of the course (the file's gym_koori_goal) stops it (src/world/paldea_story.py "slope"). Not built: the course's flag gates and their five-second penalties, the course preview, the ride's sliding, and the post-Gym Blizzard and Sheer Cold courses (their prizes). The clock is real time, so a long menu stop counts; a reload loses it (start again from the top).
- The goal's staff gives the Never-Melt Ice once (Scarlet's first-clear prize for the Powder Snow Course).
- Grusha battles on his court above the Gym (the file's gym_koori_040 spot, walked to from the door): Frosmoth, Beartic, Cetitan, Altaria (Tera Ice), Lv47/47/47/48. He gives the Ice Badge and TM124 Ice Spinner. Scarlet takes you up to the court in a scene from the lobby.
- Nemona's eighth-Gym battle: Scarlet has none (she battles before the third, fifth and seventh Gyms), so she only watches in the lobby. After the Ice Badge she and Geeta, in the lobby, send you to the League's Champion Assessment.
- The False Dragon Titan needs the fourth Titan beaten (pd_tusk). The Tatsugiri calling "Taitaaan!" stands at the file's 010_sushi_dra spot on the east island; Dondozo's den is the file's nushi_dragon_020 spot on the west island, with Arven at its friend point. Rounds: Dondozo Lv56; Dondozo Lv56 with a Titan's aura and Arven beside you; the Tatsugiri Lv57 with Arven (one over IGN's recommended 55, as every Titan before). The Tatsugiri round draws the round-two glow; in Scarlet it's a plain Multi Battle. Not built: Arven's phone call at the lake, Dondozo's chase between the islands, the herb's pillar of light.
- The Spicy Herba Mystica sets pd_ride_climb (hms.RIDE_FLAGS PALDEA): the ride climbs steep faces from then on. Check which built maps have climbable faces that open new ground.

## Batch 9 build (paldea-2, 12-08)
- Maps (Jordan 12-08, paldea2/batch9): the League's hill, a_w03 whole (180 x 182, its Pokemon Center and Mart as outdoor counters, like every Paldea Center); the League's door on its south-east porch -> Rika's interview room a_pl02 -> the Elite Test hall a_pl11 (the lobby's back walkway leads in; the file pairs the two rooms by a scene, not a door) -> the hall's north landing -> the roof. The hill meets only South Province Area Two (its seams), so the way in is from Area Two; Scarlet's own route from Mesagoza's north-west stairs through the tunnel isn't checked against the game.
- The roof is a map of its own (Jordan 12-08): the League model's up-facing surfaces at 253.6 m, 2 m tiles (paldea_rom_tools svgrid.roof_grid; its scene keeps only what is over 247.6 m: no ground under it). 636 walkable tiles; check the court's shape and edges against the game, and that the parapets read as walls. Its way down is one tile at the court's south-west tip, back to the hall's north stairs; after the Champion battle Geeta takes you to the League's front door (Scarlet: she walks you down).
- Three tiles of the interview room's back walkway have no floor in its scene and are shut (_shut_holes).
- Wild Pokemon on the hill: none (a town). Check whether Scarlet has any on a_w03.
- Content: the hill's 2 trainers, 1 item ball and 1 hidden item from the file. No new trainer classes.
- Music: the hill plays SET_STATE_SOUTH_NO_BGM, as the file's area says; the rooms have none. Check Scarlet's League themes (lobby, the Elite Four, Geeta's battle). Done F14 12-12: the hill and the roof silent, the hall and the Elite Four's rooms with their own tracks, the battles with theirs.

## Batch 9 story (paldea-2, 12-08)
- Rika's interview is a five-question pick-list (Jordan 12-08); one wrong answer and you start again. Scarlet's has ten questions, some about you with no wrong answer. Ours are facts from the journey, in our own words.
- The Elite Four stand in the hall's court, each waiting for the one before; healed between battles. Teams as Bulbapedia's League page, each ace's Tera type. Their movesets (the menu-era League has them) aren't carried over: event battles take level-up moves. Larry's Oricorio is the Baile form, not Scarlet's Pom-Pom (Electric).
- Geeta on the roof (Champion, Tera Rock Glimmora). Talking to her afterwards sets pd_champion and takes you down to the front (not the menu-era beat_paldea_champion: that is the game's region-finished flag - Mom's call, then a new region - so it waits for Batch 10's ending; the old menu gates on it, Area Zero and Kitakami, stay shut till then); Scarlet does this straight after the battle in a scene. Then Nemona at the front asks for a battle, and fights in Mesagoza's central plaza by the Center (Lv65, her starter Lv66 by yours). Not built: the dorm-room return afterwards.
- Arven at the lighthouse (path_of_legends_complete): Greedent, Toedscruel, Garganacl, Scovillain, Cloyster, Mabosstiff (Tera Dark), IGN's levels. Not built: the lab scene with the old message, his sandwich gift (he only says it).
- Starfall Street (needs all five squads): Clive at the Academy's doors pulls off his disguise as Clavell and battles (Oranguru, Abomasnow, Gyarados, Polteageist, Amoonguss Lv60 and the starter strong against yours Lv61). Scarlet's Clavell team changes more with your starter; check against Bulbapedia. Penny in the schoolyard (Umbreon, Vaporeon, Jolteon, Flareon, Leafeon Lv62, Sylveon Lv63 Tera Fairy; the levels by the pattern, check), the Director's office talk, then Penny on the school stairs gives TM169 Draco Meteor and sets starfall_street_complete. Not built: night time in the schoolyard, the flashbacks, the squad bosses in the office.

## Batch 10 - The Way Home (paldea-2, 12-08)
- Area Zero's levels follow Bulbapedia's names, not the block-out picture Jordan OK'd: Station 2 is in the Lower Field (the picture had it in the Upper), and what the picture showed as a lake in the Lower Field is the cloud layer (see-through pieces at about -350 m). Area Zero has no water tiles, and the cloud layer isn't drawn.
- Drop and climb spots are placed by rule (an open ledge edge with the level below open under it, at least 3 m down, 14 tiles apart), not where Scarlet's own paths run. Small pockets (under 40 tiles) and pockets no drop or climb reaches are shut; check that nothing worth walking is lost.
- The Research Stations' buildings are walls in the grid (their roofs were read as floor). Each station room has a lock terminal and a bed placed by the room's own spots, not Scarlet's exact ones.
- Single battles stand in for Scarlet's multi battles beside Nemona, Arven and Penny (no partner battle against wild Pokemon). The lab door's swarm is one three-Pokemon battle. (Done in F8, 12-12: tag battles, the door's three in a row.)
- Not built: the Booster Energy; the Scarlet Book as an item (Arven only mentions it); Poke Balls locked for the Koraidon battle, and your Koraidon taking the field; the credits; the lab rooms' other story states (a_w23_i21_2, i22, i22_2); Station 4's cave approach as a scene; Area Zero's per-level wild tables (one pool, PALDEA_AREA_ZERO_FIELD_PERCENTAGES: Area Zero's own list less the DLC Paradox legends); Nemona's and the others' lines on the way down.
- Area Zero's levels and West Three are routes (walked as DungeonState, rooms as floors): the landing's way up leads to West Three, arriving at the lift room's way out (its route-menu exit "Area Zero"). West Three and Area Zero (Upper) also carry travel options for the town-style walker the checks use. Not yet seen in the game: arriving in the lift room, and the drop and climb spots as the route walker draws them.
- The route walker shows one sign per way out, at the middle tile of all its tiles. With drop and climb spots scattered round a level, the "Area Zero (Lower Field)" and "(Depths)" signs sit wherever that middle falls (p45 shot). The way up is signed with West Three's name, not "Zero Gate". Look at it in the game.
- Menu-era AREA_ZERO (postgame Paradox bosses, its own pool) is left as it was, for region-paldea to fold into the walked levels.
- 12-09 (the encyclopedia's Batches 8-10 list): each side now has its own Area Zero, from Bulbapedia's Area Zero and Zero Lab pages.
  - Scarlet: Scream Tail and Great Tusk at the stations; Great Tusk, Brute Bonnet and Flutter Mane at the lab door; AI Sada (Slither Wing, Scream Tail, Brute Bonnet, Flutter Mane, Sandy Shocks Lv66, Roaring Moon Lv67); Koraidon Lv72.
  - Violet: Iron Bundle and Iron Treads; Iron Treads, Iron Hands and Iron Jugulis; AI Turo (Iron Moth, Iron Bundle, Iron Hands, Iron Jugulis, Iron Thorns Lv66, Iron Valiant Lv67); Miraidon Lv72; the Violet Book.
  - Stand-in: AI Turo's battle picture is Black 2's male Scientist (b2_scientist_m). (12-12, F7: now Showdown's turo-ai; Sada's is sada-ai.) His walking sheet is pd_turo.
  - Both sides' Station 1 is Glimmora (Lv62, from IGN).
- The level cap: Paldea's REGION_START "ace_steps" lifts the story ace to 67 at pd_zero_gate, so the cap is 69 (levels.story_ace). The legend at Lv72 is above it, as Scarlet's is.
- ~~Nemona's Champion battle over Geeta's cap of 64~~ FIXED 12-09 (5df222712): ace_steps pd_champion 66 lifts the cap to 68 after Geeta.

## The Encyclopedia's findings (12-08, main f78940dd8; notes encyclopedia-paldea-oddities.md)
- Fixed 12-08 (region-paldea):
  - The wild pools from Area Two on sat inside STORY_PROGRESSION, so those areas had no wild Pokemon; they are moved to the top level, and paldea_story_8 checks it.
  - Medali's hint students had their own flags renamed to pd_larry_hint_1-3; they shared pd_medali_1-3 with item balls.
  - The side Journal entries now follow pd_arven_met / pd_star_done, which the walked story sets.
  - The barrage grunts now say "your team", Nemona's Tera Orb line says once per battle, Los Platos's "(Batch 1.)" is gone, and the new-game intro uses {academy}.
- Repeated TM balls (TM066, TM046, TM105, TM016, TM132, TM052, TM072 and others; TM001 three times) are Scarlet's own: different balls in its file. Kept, as the game has them; a second copy unlocks nothing new. Jordan 12-08 (hub card): keep as Scarlet.
- Sent to paldea-2: Gen 9 species read as Scarlet's internal numbers on trainers (Silvia's Koraidon, Ting-Lu, Iron Valiant, Gholdengo); duplicate TM balls across overlapping maps; raw [VAR] codes in two trainer lines.
- Kept as Scarlet has it: the Titans open in any order once the Treasure Hunt starts; the Quaking Earth Titan is Lv45, as in Scarlet.
- Not built, to verify at the end:
  - The Titan dens give Poke Balls, not Herba Mystica (the Journal names Herba Mystica as the reward).
  - Battles show the map person's name: Iono's fans as "Passerby", Hugo as "Kofu", the Starmobiles as their boss, the dens as "Arven".
  - The Treasure Eatery's meal falls back to the family restaurant's.
  - pd_legend isn't read for riding: only pd_ride_climb is.
  - Towns keep area level 7, the town default: Artazon, the Segin base, Medali and Montenevera.
  - Empty rooms: the Academy's School Store and Schoolyard, and Nemona's house. Sign-up lines point at a front desk with no one at it.
  - Old menu-era exits remain in STORY_PROGRESSION route menus: West Three, Glaseado and Dalizapa list Asado Desert and Porto Marinada, and Los Platos's TRAVEL row points at SOUTH_PROVINCE_AREA_3.
  - Route 1's old on_enter Arven battle needs met_nemona, which nothing sets: menu-era, unused on the walked map.

## The Encyclopedia's post-game and Teal Mask findings (12-09, paldea-2; notes encyclopedia-paldea-oddities.md, items 1-14)
- Fixed 12-09 (region/paldea-ahead):
  - 1. side_03 (The Ruin Legendaries) already opens on beat_paldea_champion on region/paldea-ahead; the cleared_area_zero condition is only on region/paldea and main from before 19c0234cc's merge. No change needed.
  - 3. The Bloodmoon Ursaluna is back the next day if beaten and not caught: the legend event's "rematch" key (kalos_story._legend) sets legend_rematch_pd_kt_ursaluna, since 901 isn't in balance.LEGENDARY_IDS. paldea_story_27 checks it.
  - 4. The Milotic and Ariados battles are on Milotic and Ariados themselves now, beside Carmine and Perrin (who keep a line each).
  - 5. The villager's Fezandipiti hint says Oni Mountain's west-side cave (Chilling Waterhead's only way in), not Fellhorn Gorge.
  - 6. Paradise Barrens and the Timeless Woods descriptions now say north-west and west, matching the hints and exits.
  - 7. The Loyal Three's win lines: Carmine picks up each dropped mask and keeps it at the house; Grandpa hands the three over after Ogerpon's catch.
  - 8. Mesagoza's menu-era "Kitakami (School Trip)" and "Exchange to Blueberry Academy" travel options are removed (the walked story starts the trip; the Indigo Disk is D3).
  - 9. Area Zero's pools are rebuilt from Bulbapedia's saved page with each row's own weight (dev/builders/paldea_area_zero_pools.py). There are no 0 rows now, and the after-ending Paradox Pokemon are only in the after-ending pools.
  - 10. Dendra's Paldean Tauros (Blaze 2056, Aqua 2055) and Tyme's Midnight Lycanroc (7044) keep their forms (paldea_postgame.FORM_IDS).
  - 12. East Sea 2 and North Sea 1 meet only corner to corner, so a surf way is added at the nearest two water tiles and the coastal ring is closed.
  - 13. Every Paldea shop room is titled by its shop's name ("Treasure Eatery", not "Shop 16"): 98 rooms.
- Kept, with reasons:
  - 2. levels.postgame_trainers is False on purpose (Jordan 10-29: trainers keep the games' levels before and after the title; 11-21: rematches never rise to your level). The Batch 11 note saying otherwise is corrected.
  - 8. The four menu-era seas (NORTH/EAST/WEST/SOUTH_PALDEAN_SEA) stay. Their _PERCENTAGES pools are what the twelve walked sea maps use, and the old menu web still links them. To verify at the end: remove them once the pools are renamed.
  - 11. Chi-Yu's stakes are light-blue in Bulbapedia (Firescourge Shrine), so the text keeps "light-blue". The check's "blue" is the picture's colour key.
  - 14. "Maushold Family Of Four", "Kommo O" and "Basculegion Male" come from how the shared species names are title-cased. Kitakami's route trainers are listed twice because each has a before-ending and an after-ending team. Both are for the encyclopedia's reader, not the data.
  - Loyal Three Titan auras (Systems, 12-09, from Bulbapedia): Okidogi +2 Defense, Munkidori +2 Sp. Def (was +1 Sp. Atk). Fezandipiti's stays +1 Speed: to verify against Bulbapedia at the end.
  - Ogre Oustin' (Systems' game, 12-09): Kieran's festival round is the real game (Easy, the Exp. Charm after); a stall beside the apple stall at Kitakami Hall plays it again, Normal and Hard as you clear them. The stall keeper uses the old man's look (b2_c79).
  - The other forms in Scarlet's post-game table (Ryme's Low Key Toxtricity, Larry's female Oinkologne, Miriam's Sawsbuck season, Nemona's Three-Segment Dudunsparce) have no form ids here; they keep the species.

## Batch 11 (paldea-2, 12-09): the post-game
- The seas (Jordan's coastal ring, 300 m out from the coast and the islands, in twelve 30-degree pieces):
  - Three specks of sea beyond the band are left off.
  - (Done 12-15, the sea-level tip: the harbour mouth is swum.) Porto Marinada's 9 tiles of harbour mouth stay shut. West Sea 1 meets the port on land and over West Two's water beside it.
  - (Done 12-15: 27 m, the file's own.) Sea levels come from each sea's biggest coastal neighbour. The file's own sea levels were not read.
  - The seas have no trainers or hidden items yet, and none of the DLC people (Kitakami and the Terarium share coordinates).
- Gym Inspections and the Academy Ace Tournament (as in Scarlet):
  - Scarlet's trainer table has no moves or Tera types. Every team uses level-up moves.
  - The ace's Tera type is from Bulbapedia for the Leaders, Nemona, Clavell, Geeta, Hassel, Arven and Penny. The teachers' aces use their own first type.
  - (Corrected 12-09: post-game trainers keep Scarlet's own levels - the inspections Lv 65-66, the Ace Tournament Lv 65-80 - as every region's do. levels.postgame_trainers is False on purpose: Jordan 10-29, every trainer keeps the games' levels before and after the title; 11-21, rematches never rise to your level.)
  - The first win's Sporty Cap and Paldea Champion Ribbon: built 12-12 (F11). Not built: Tera Shards as a prize; prize money per battle; Geeta's own words on each inspection.
  - The front desk's receptionist uses the Gym clerk's look.
- The Ruin stakes and shrines (Jordan's cave rooms):
  - Each shrine's inside is a small cave room drawn by hand (theme cave, no 3D scene). Scarlet's shrine is a cliff alcove in the open world (ground_un_slshrine_cliff01 and objects_un_slshrine01), with no room behind the door. **Done 12-15 (sign-off 10).** Now 3D rooms.
  - Each shrine's door is put in the cliff tile nearest Scarlet's shrine object, on whichever map has it. Check each in game.
  - In live 3D the shrine door is a plain cliff tile with no marker (12-09 shot, Grasswither from Area Five). Check whether Scarlet's shrine door model shows in the scene. Grasswither's door landed on Area Five (Bulbapedia: South Province Area One), the map that holds the cliff. **Done 12-15 (sign-off 10).**
  - Each stake is on the open tile nearest the file's stake, on whichever map is nearest. Bulbapedia's per-area list was compared by eye only.
  - The stakes are hand-drawn pictures (assets/tiles/paldea/stake_*.png), not Scarlet's stake model.
  - No stake counter (Scarlet's "N stakes left") and no shrine lighting up; only the cry when the last stake comes out.
  - Stakes can be pulled before the League, as in Scarlet; only the side quest waits for the Champion.
  - The legends' moves and Tera types are not set (level-up moves, no Tera).
- Area Zero folded into the walk (Jordan's pick):
  - The menu-only Area Zero, Zero Lab, Great Crater and Ruinous Shrines (and their four shrines) are gone from the area data, map points, levels and route recipes. Their old wild pools are left in the file, unused.
  - The DLC's Area Zero Underdepths entry stays for build_dlc.py, but nothing leads to it now (its way back points at the walked Zero Lab). Terapagos waits in the lab's machine room behind the old Blueberry gates. The Underdepths' own wild Pokemon are not walked. **12-10: D4 builds the Underdepths and Terapagos (Jordan's Indigo Disk picks).**
  - Each level's wild Pokemon come from Bulbapedia's Area Zero tables. The Small Cave, Station No. 3 Cave, Waterfall Cave and Grassy Cave tables count as the Lower Field. Bulbapedia's bold after-the-ending level ranges are not used: levels follow our usual rule.
  - Your own Koraidon / Miraidon after the ending: Lv72, in the Zero Lab's machine room. Serebii lists it as caught in Area Zero; the exact spot and level are unverified (Bulbapedia refused the fetch).
  - Walking Wake (Scarlet) and Iron Leaves (Violet) after the ending, Lv75, by the lab's door. In Scarlet they came from events and The Indigo Disk; the old menu offered them after the Champion, so they stay. The Blueberry four, also Lv75, keep the old menu's bb_league_champion gate. Each version gets its own, as in the DLC.
  - version_pools.pool_name (shared file): a version's swap now also applies to an early pool. Galar's Slumbering Weald is unchanged (its early pool has no version swap).
- Tera Raids (Jordan's pick: reuse Galar's dens):
  - Crystal spots: Scarlet's file has the raid tables but not where crystals stand (the game sets them down at run time). So 2-4 crystals are spread over each of 25 wild areas, by map size, and none are in towns, bases, caves, the seas or Area Zero.
  - Each crystal shows its raid Pokemon standing big, like a Galar den. There is no crystal picture, no black crystals and no daily reset: a crystal raises a new raid after each fight.
  - The raids open once you have the Tera Orb (pd_tera_orb). The star odds are Scarlet's own five rows, but the story points I tied them to are unverified: start, 3 badges, 7 badges, the Champion, and the Ace Tournament (with 10% 6-star added there).
  - Forms: Paldean Tauros as 2055 Combat / 2056 Blaze / 2057 Aqua (assumed order) and Paldean Wooper as 2058. Other forms (Lycanroc, Indeedee, Oinkologne, Toxtricity, Tatsugiri, Shellos/Gastrodon, Maushold) use their base species.
  - Not made: the raid's shields, the cheers, the time limit, Tera Shards and reward items, and the boss's set moves. A raid boss has double HP like a Max Raid. It is not Dynamaxed (forms.is_dynamax skips raid_kind 'tera'), but it still gets the Max Raid's three computer teammates.
- walk_paldea.py was rewritten for the walked maps (Checks' ask). All 16 of Kitakami's walked maps are in it (D1-A and D1-B), reached by the bus. The Terarium is left out until it is built; check it at the end.
- D1 part A (The Teal Mask's arrival; Jordan's 12-map cut, paldea2/d1/D1A_BLOCKOUT.md):
  - (Done in D1-B: Infernal Pass with Crystal Pool, Oni Mountain, Wistful Fields, Mossfell Confluence, Fellhorn Gorge, Paradise Barrens, and Kitakami Wilds with Timeless Woods are walked.)
  - (Done: the menu Ogerpon and Okidogi bosses are now D1-D's walked story; Loyalty Plaza is on Apple Hills; Perrin (Mossui) and O'Nare (Apple Hills) are D2's.)
  - (Done in D2: the Ogre Clan spots (sp_trainer_01..07) hold the Ogre Clan; see D2's note for the two placed by hand.)
  - (Checked 12-09: Paldea's rides here are only its climb and surf abilities, set by flags, and Kitakami has no water - so there is no ride to take away during the arrival.)
  - (D1-B: Reveler's Road has its own pool, and every area's pool is per version. 12-09: the after-ending levels are in; see D1-B's levels note.)
  - (D1-B: balls and hidden items placed.)
  - The story text (Briar, Carmine, Kieran, the signpost) is in my own words, not Scarlet's lines. The sick classmate is told in a line, not shown.
  - Carmine, Kieran and Briar walk on stand-in sheets (b2_c15 / b2_c13 / b2_c17); listed in standin_sprites/paldea.md.
  - The bus back stands on Kitakami Road after Carmine's second battle, and Briar offers the trip again in the Entrance Hall. Scarlet uses its own map's fly points; check that this matches.
- D2 (Kitakami after the story):
  - The Ogre Clan's seven spots come from the game file's sp_trainer markers. Five fall on our maps: Masamune in Mossfell Confluence, Hasebe in Fellhorn Gorge, and three on Oni Mountain. Which of the three Oni Mountain members (Kunitsuna, Munechika, Kotetsu) stands on which marker is a guess. Kanemitsu (Paradise Barrens) and Raikiri (Apple Hills) are placed by hand: sp_trainer_05 is outside every map, and sp_trainer_07 lands in Infernal Pass, which no page names.
  - Ogre Clan and Muramasa sprites are stand-ins (b2_c372 roughneck, b2_c46 black belt); there are no masked sheets yet. Their battles pay Poke Balls (6, Muramasa 8), not Scarlet's money. (Muramasa gives no item in Scarlet - only his prize money - so nothing is missing there.)
  - Perrin: (12-09) as in Scarlet, she waits for 150 Kitakami Pokedex entries (REGION_START.PALDEA.kitakami_dex, src/world/paldea_dex.py), and the story's end (pd_kt_done). Seen counts as well as caught, as the Pokedex counts; check Scarlet's rule. The 15-species photo hunt is one talk ("ten Pokemon snapped"). The Bloodmoon Beast stands on the map in its own Bloodmoon sheet (Jordan's followers/901_bloodmoon.png, 12-09), but the battle and the catch are our regular Ursaluna (no Bloodmoon form in the battle data yet) at Lv 70, without Scarlet's 5x HP. The catch is a legend catch that can fail and come back the next day; in Scarlet it is guaranteed. Perrin uses a stand-in sheet (b2_c20). Her and Ursaluna's spots in the Timeless Woods, and her spot in Mossui, are picked by hand.
  - The Loyal Three come back at their Titan spots; Fezandipiti is on Oni Mountain at a hand-picked spot (Bulbapedia only says Oni Mountain). Once caught, they don't come back hourly.
  - Glitterati (12-09, from Bulbapedia's Glitterati page): all seven meetings, in order from your arrival in Kitakami - battles on Kitakami Road, Apple Hills and the Great Crater's edge (Arboliva Lv 65, Persian Lv 69, then 25 Big Nuggets); 15 Big Pearls (Fury Falls), 15 Nuggets (north-west of Grasswither Shrine), 10 Pearl Strings (Casseroya Lake), 10 Big Nuggets (northern Glaseado). Billy never battles; he stands beside O'Nare. Every spot is picked by hand from the page's words (Casseroya's is not on the island). Their sheets are stand-ins (O'Nare b2_c20, Billy b2_c46, as Scarlet's Model and Black Belt). The Glitterati Case and the Oh No! emote aren't in our game.
- D1 part D (The Teal Mask to its end):
  - (12-09) The Loyal Three and the Crystal Pool's Milotic are tag battles now, Carmine beside you with her last battle's team (Lv 33-35 / 70-74 after The Way Home), as in Scarlet. Still single Titans, not Tera-Titans; IGN's opening boost: Okidogi Defence, Munkidori Sp. Atk, Fezandipiti Speed. Her team in each fight is the same - check Scarlet's.
  - Fezandipiti's level is set to Okidogi's and Munkidori's (35, 85 after The Way Home); Fellhorn Gorge's page has no table for it. In Scarlet you first see it in Fellhorn Gorge and follow it into Chilling Waterhead. (Both done in G13, 12-15: sighted off the high ledge, fought outside the cave's low mouth.)
  - Ogerpon's four phases are four talks (Hearthflame, Wellspring and Cornerstone as Terastallized boss battles, then the Teal Mask catch). In Scarlet it's one continuous fight with 170% HP. Its masks come from Grandpa after the catch (Bulbapedia's Dreaded Den items table); in IGN, each Loyal Three battle drops one. (12-09: on the map it wears each mask's own sheet - Jordan's 1017_fire/water/rock_mask; in battle it is plain Ogerpon, Terastallized.) (F8, 12-12: one 170% HP fight now; this line is stale.)
  - (12-09: the Milotic is a tag battle with Carmine now - see the Loyal Three note.)
  - Story places picked by hand: Okidogi at the north middle of Paradise Barrens, Munkidori at Wistful Fields' south-east corner (Wisteria Pond), the caretaker north-west of the Kitakami Hall signpost, Carmine's last battle beside the Loyalty Plaza signpost, and the three villagers (by the Pokemon Center, the west side, behind the Community Center).
  - The Kitakami Matcha Set (the ending's gift) is not in our game. The caretaker and the villagers use stand-in Black 2 sheets.
  - The Loyal Three's shrine isn't drawn breaking; it's told in Kieran's battle lines.
- D1 part C (The Teal Mask to Grandpa's story; the third signpost, the Loyal Three and Ogerpon are D1-D):
  - Carmine's second battle moved from the Community Center morning (where D1-A put it) to the shack before the festival, as in Scarlet (Bulbapedia's Mossui Town page). The morning Carmine now only gives the assignment.
  - Kieran and Carmine's house has no room in the file (Mossui's only inside area is the Community Center). Its scenes (the festival clothes; Grandpa) are at the door of the building north-west of the Community Center, (27,23). The shack is a spot beside it, (31,24). Check the house's place against Scarlet.
  - The Teal Style Card, the festival clothes and the masks are told in lines only; there are no outfits or mask items yet.
  - Ogre Oustin' (the festival minigame) is told, not played; its prize, the EXP Charm, is not in our game.
  - The masked child is drawn with Ogerpon's own look ("mon:1017"), not a person sheet; the follow-it-twice chase is told in lines. The Teal Mask isn't an item yet (D1-D: Ogerpon).
  - Grandpa's two talks are one; Grandma isn't drawn. Jacq's picnic is told in lines. His Egg is Turtwig, Chimchar or Piplup at random, which needs room in the party.
  - Kitakami Hall's festival stalls, lanterns and crowd are not drawn; the festival is a scene on entering. **Done 12-15 (sign-off 10).**
  - Story placements chosen by hand (the file has no story anchors): Jacq 6 tiles into Reveler's Road from Mossui; Kieran 3 tiles east of the Dreaded Den's mouth; the festival's Kieran and the masked child north-east of the signpost.
- D1 part B (all of Kitakami walked: Jordan's 12 maps + the four caves):
  - Kitakami's mountain is models standing on the ground, with its caves inside them. svgrid.cave_floor (Kitakami only) now takes a cave's floor from its own cave models (ground_un_dlc1_areaNN_cave*, common_cave*, *_inside*), wherever it lies against the height map. Check the four caves in game: Dreaded Den has only 19 walkable tiles, and Chilling Waterhead's pools are floor, not water.
  - Oni's Maw: 621 of its floor tiles were also Oni Mountain's open-air maw. They stay on Oni Mountain; the cave keeps the rest and its pockets no mouth reaches are shut. Check its 6 mouths and the walk between the maw and the cave.
  - Oni Mountain's cave: CLOSED 12-12, now three levels (see F10's leftovers). Floor scraps under 10 tiles were shut along with their mouths (Oni's Maw had 1-3-tile scraps). Check against Scarlet.
  - Cave mouths were found from the geometry (a cave tile and an outdoor tile at most 4 m apart and within 2 m of height), not from the file's cave-entrance triggers. Check each against Scarlet.
  - Water: the export found no water on any Kitakami map (water 0), so rivers, lakes and the Crystal Pool are walked as ground. No surfing and no water Pokemon split. Check against Scarlet.
  - Kitakami Wilds: 20,861 tiles had no ground in the 3D scene (the Timeless Woods' canopy?). They are shut by _shut_holes. Check the woods in game.
  - Wild Pokemon: from the saved Bulbapedia pages, all biomes summed per species and version. Forms use their base species (Oricorio Sensu, Lycanroc Midnight). The Timeless Woods page has no wild table, so Kitakami Wilds uses its own page. Oni Mountain's cave uses the Oni Mountain page's Cave rows.
  - Levels: one level per area, the before-ending band's (Kitakami Wilds 34) until The Way Home (beat_paldea_champion), then Scarlet's bolded after-ending band, kept the same distance into it (an area's "early" level, 12-09): Kitakami Road 55, Apple Hills 56, Reveler's Road 59, Infernal Pass 68, Oni Mountain and its cave and the Dreaded Den 57, Wistful Fields 65, Chilling Waterhead 67, Oni's Maw 60. Estimated (their pages have no bolded levels): Mossfell Confluence 62, Fellhorn Gorge 70 and Paradise Barrens 60 (each +40, the other areas' rise); Kitakami Wilds 51 from its page's "50-53" rows. Check the four against Scarlet.
  - The 25 small caves are not walk-in hollows of their own; their Pokemon are in their area's pool (as Area Zero's caves were). Check that this is what Jordan meant by "walk-in hollows".
  - Items: 631 of the file's 661 balls are placed. Skipped: evolution stones, Tera Shards and the teacups (not in our game, as in Paldea's batches), plus a few balls no walked map holds. 1,863 hidden items are placed; some spots' (area, biome) has no table. The su1 hidden table pairing was read off the file by hand (cache/hidden_biome_su1.json, shifted by one row: first row area 1 prairie).
  - (Done in D1-C, D1-D and D2: the menu story taken off these areas - Carmine on Oni Mountain, Kieran at the Dreaded Den and Paradise Barrens, the Munkidori and Fezandipiti bosses, the Ogre Clan - is all walked story now. The old entries stay saved in paldea2/d1/menu_entries_before_d1b.)

## The Dreaded Den's camera (paldea-2, 12-09)
- The den's rim tiles fell through to the grass 80 m under its floor model, so you arrived standing on the grass. Fixed: kitakami_import FLOOR_MIN shuts every tile under 300 (svgrid units); 17 floor tiles left, the 1 m lip read as a climb wall opened (paldea.py), and a mouth joins it to Oni Mountain's stone bridge (363,273) at the same height (paldea.py: caves no 4 m mouth reached join within 12 m).
- Skipped: the den is still drawn as a cave (the cut 8 m over its floor), so the cliffs round it and Ogerpon's oak 30 m up do not show; the sky around is dark. Tried: drawn as a place (the grass under it came back over the floor) and a taller cave cut (no change). To verify at the end: what the den should look like from the game's camera.

## The Paldea, Kitakami and Blueberry Pokedexes (region-paldea, 12-09 / 12-10; dev/builders/paldea_dex.py)
- REGION_START.PALDEA.dex_list is Serebii's Paldea Pokedex (400, its own order), then the 99 Kitakami species it lacks (Kitakami order), then the 165 Blueberry species the other two lack (Blueberry order): 664. kitakami_dex is the Kitakami Pokedex's 200, blueberry_dex the Blueberry Pokedex's 243 (Serebii's page, 12-10).
- Audit 12-10 (every wild pool, raid den, event and gift, then evolutions and breeding): all 499 of Paldea and Kitakami have a way in, except Basculegion (below). The story legends (the four Treasures of Ruin, Koraidon / Miraidon, the Loyal Three, Ogerpon, the Bloodmoon Ursaluna) are events. Blueberry's 156 others come with D3-D5.
- Evolution stones: the Moon, Sun, Dusk, Dawn, Shiny and Ice Stone item balls had been skipped as "not in our game" (the reader missed cases.STONES), so Clefable, Wigglytuff, Sunflora, Mismagius, Honchkrow, Chandelure, Gallade, Froslass, Florges, Cetitan and the rest had no stone. Fixed 12-10 (paldea_content._known): the balls are placed. Fire, Water, Thunder and Leaf are also at Delibird Presents.
- Basculegion: Scarlet's Kitakami has White-Striped Basculin on its rivers and lakes (pokedata_su1 biomes 8/9), and it evolves after 294 recoil damage. Ours had none. Fixed 12-10: White-Striped Basculin (2059, the Hisuian form) is on Kitakami's Surf table, and regional forms evolve in Paldea (evolution.regional_step_allowed: regional_forms.FORMS_IN_THE_WILD). Check a Basculin evolving in game.
- Ursaluna (plain) is Peat Block + full moon from Ursaring, which needs Legends: Arceus in Scarlet; the Kitakami dex's entry is the Bloodmoon form (Perrin's event). Not added.
- Trade evolutions (Politoed, Dusknoir, Milotic, Scizor and others) use our game's held-item rules: not checked here.
- Syrupy Apple and Metal Alloy (12-10): neither item existed, so Dipplin (from Applin) and Archaludon (from Duraludon) had no way in except the wild. Both added (items.MORE_ITEMS; used from the Bag). Mossfell Confluence's apple stall sells the apple at $500, as in Scarlet. The stall's spot is not read from the file: it stands on open ground near the Ogre Clan's spot (45,70); verify where Scarlet's stall is. The School Store sells Metal Alloy at 300 BP (paldea-2).

## Kitakami's water (region-paldea, 12-10)
- Kitakami's rivers, lakes and ponds were walked as land (their water is see-through models, not the height map). Now water, "o", from Scarlet's own water models (kanto_handoff/paldea_rom_tools/kitakami_water.py; svgrid.WATER_TOP, set by kitakami_import): a tile whose water top is over 0.3 m above its floor. About 29,000 tiles across 13 maps; Apple Hills, Kitakami Hall, Paradise Barrens and the Dreaded Den have none. Only the walk rows changed (paldea_geo.json); the 3D scenes were not re-exported.
- Kitakami can come before the ride swims (pd_bombirdier), so every person, item and story spot stays reachable on foot: the path to them crosses the water as a ford (svgrid.join, swim off). In Scarlet the ride swims there from the start of the DLC. Check the fords in game. **12-12 (F11):** the ride swims in Kitakami from the start now; the fords stay.
- Shallow water (0.3 m or less) stays walkable land. Waterfalls and rapids are water like the rest.
- Caves read only their own pool models (the river over Oni Mountain's cave is not its water). Oni Mountain's cave was kept dry until 12-12: our floor there was the pool's bed. It is a lake you swim now.
- Walkable patches of 4 tiles or fewer with only water and walls around them (rocks in a pool) are water too (kitakami_import._islands_to_water).
- Surf tables (dev/builders/kitakami_surf.py): KITAKAMI_SURF (Scarlet's river and lake swimmers) on nine places, KITAKAMI_CAVE_SURF (the cave water's: Feebas, Tynamo, Barboach...) on Chilling Waterhead and Oni Mountain's cave (Oni's Maw has no pool). No version swap on Surf tables, so Cramorant (Scarlet only) is in both. Levels are each place's.

## The Terarium, D3-B (paldea-2, 12-10; block-out paldea2/d3/D3A_BLOCKOUT.md)
- Blueberry Academy's way into the Terarium: the file gives Central Plaza no door, so the Entrance Hall's escalators (its south end) come down to a door placed beside the plaza's Pokemon Center counter. To verify: where the Academy meets the plaza in Scarlet. The hall's front doors (north end) stay shut till the flight scene.
- Central Plaza's SE corner (x116-152, y79-126 on the plaza map) is a terrace 82-89 m high, walled from the plaza's floor (about 75 m): it leads only into the Savanna. So the plaza's floor walks straight into Coastal, Canyon and Polar, and the Savanna is reached through Coastal or Canyon. To verify: whether a ramp joins them in Scarlet (the block-out said all four on foot).
- (12-10, D3-C: the menu-era plaza battle with Carmine and the academy's with Lacey are removed from dlc_area_data.json; the walked story has both.)
- Which model is which: a_sch_2_class1/2 named Classroom 1-4 and 3-2, dorm01-03 yours, Carmine's and Kieran's (Kieran's is post-Mochi Mayhem in Scarlet; it is on the lift from the start here).
- The Club Room: only the first look (clubroom01) built; looks 02-08 are decor - shut (cosmetic, Jordan's pick). Its computer sells the four biome upgrades at 3,000 BP each (Scarlet's price, 12-10) and invites the special coaches (200 BP each, D3-E).
- The School Store: the Dragon Scale, Upgrade, Protector, Electirizer, Magmarizer and Dubious Disc (250 BP each) and Metal Alloy (300 BP) are sold as in Scarlet (12-10); nothing left off its BP list but the evolution items' own art to verify. The Cafeteria's meals (their battle boosts) not built: a cook who talks.
- League Club members: one team each (the Terarium is after The Way Home); their battle pictures are Paldea students' / Black 2 Ace Trainers' stand-ins; they walk on Blueberry's own student sheets.
- Item balls: Tera Shards, Sweets and any item not in our game skipped (terarium_content.json's skipped list; the evolution items were re-checked 12-10 - see the Surf/Store note below). Hidden items: (area, biome) pairs with no table skipped (cache/hidden_biome_su2.json, read off hiddenItemBiomeTable_su2).
- Terarium Surf (12-10, dev/builders/terarium_surf.py): Scarlet's water rows (pokedata_su2 biomes 8/9/10/18, cave 23), swimmers only, each kept to the map whose land pool has it; the water starters stay upgrade-only (not by Surf). The Central Plaza's water gets all four biomes' swimmers together (our pick: the file has no plaza rows). Torchlit Labyrinth's 92 water tiles have no cave-water rows: it takes the Canyon's Surf table (the biome over it). Hisuian Qwilfish kept as 211, as the Polar land pool has it.
- Wild Pokemon: where each lives from IGN's Blueberry Pokedex (the file's biome numbers aren't the maps); weights from the file's pokedata_su2. One pool per map (no per-biome, time-of-day or water pools); the 30 small caves take their biome's pool. Chargestone's upgrade comes with Polar's. Torchlit Labyrinth has no upgrade: IGN's Blueberry Pokedex lists no upgrade-only Pokemon there (F3b).

## The Indigo Disk's arrival, D3-C (paldea-2, 12-10; IGN's walkthrough pages)
- The flight (src/states/blueberry_flight.py): Scarlet's own sky (the live-3D sky picture) scrolls behind; the sea, the plane, Blueberry Academy and Paldea's coast are drawn in code - stand-ins till Jordan has art. Words ours. The exchange desks (one in each Entrance Hall, after the first flight) are ours: in Scarlet you fly from the academies' fronts.
- Stand-in walking sheets: Director Cyrano on b2_c52 (Black 2's), Lacey on a Blueberry student girl's (g5_student_blueberry_f3), Drayton on a boy's (m4); the Coastal class's instructor on b2_c52 too. Crispin and Amarys only speak (the Cafeteria's vote), not standing anywhere yet. Their own sheets: final pass.
- Lacey's welcome battle and Carmine's plaza battle: the file's teams (fairy4_02_01, sister_02_01 in paldea_rom_tools/blueberry_teams.py -> dev/builders/town_maps/blueberry_teams.json), as doubles; moves from Bulbapedia where it lists them (Lacey's), else learned. Carmine's Sinistcha Terastallizes (Grass).
- Lacey's class: any Alolan form in your party passes (Scarlet: one from the Coastal Biome, shown to the teacher). The classroom (Classroom 1-4) isn't used: the class meets at the Coastal Plaza (the file's subarea_su2bigfourfairy middle).
- The Terarium's first look is a few lines, not Cyrano's walked tour. The Indigo Style Card and uniform: a line, no item (cosmetic).
- Drayton's coupon: 50 BP straight (Scarlet: 200 BP, 150 sent to the Baseball Club for you - the club's cosmetic). The Catching Charm as in Scarlet.
- Carmine's dorm visit happens in your room as you're sent there from the Club Room (Scarlet: you walk there). Kieran's Cafeteria vote and the front-desk sign-up are spoken scenes (no walk-ins).
- League Club members on the Terarium's maps now battle in doubles (two Pokemon or more), as every Blueberry battle.

## Blueberry Quests and the Club Room, D3-D/E (paldea-2, 12-10; Jordan's cards via the hub)
- Blueberry Quests (src/world/blueberry_club.py): our own quests and pay, not Scarlet's list - catch N Pokemon (of a type too), win N trainer battles, walk N steps, evolve N Pokemon; 200-700 BP each, three at a time, finished ones paid at a board (the Entrance Hall's Quest Desk, the Club Room's board) rather than at once on the phone. Group quests and the quest-rank bonuses not built. About 40-60 quests buy the four upgrades, the coaches and the TMs. To verify: whether the pay feels right in play.
- Special coaches: the 23 Paldea people with a su2_bukatu_* team in Scarlet's file (Clavell's and Nemona's go by your starter); Scarlet's list has 30 - the other seven (no team of theirs found in the file yet) to find. Each battles once (doubles); Scarlet lets you battle them again (**12-12, F11:** once a day). Moves learned, no held items (the file's coach teams weren't read for them). Miriam walks on the nurse sheet (no sheet of hers). **F13 12-12:** Raifort, Saguaro, Salvatore and Tyme on their own sheets (pd_*), Clavell on his own; paldea_canon checks no other coach wears the nurse. The coaches, the club computer, the quest board and the TM seller stood in a ring of the room's grid outside its model (drawn black): now in the carpeted room itself, the ring shut and the lift's landing opening into the room. Their spots round the carpet are ours. Director Cyrano comes after ten, as in Scarlet.
- The TM seller: The Indigo Disk's TMs (Draco Meteor, Steel Beam, Blast Burn, Hydro Cannon, Frenzy Plant, TM172-229) for 70 / 60 BP (the School Store's top TM prices); in Scarlet they're made at the TM Machine with League Points.

## The BB League, D3-F (paldea-2, 12-10; IGN's four Elite Four pages and the Champion's)
- The trials' places: each desk and Elite Four member stands by the middle of their plaza (the file's subarea outlines), not where Scarlet's desk is; the trial areas aren't fenced off (Scarlet's: you can't open your party during Crispin's).
- Crispin's sandwich: the trades as Scarlet's chain (potato salad -> onion, cucumber, prosciutto; Roux's jalapeno, or 50 BP in Scarlet - here the battle only; cucumber -> chili sauce; Carmela's mayonnaise; the riddle -> eggs, oil, vinegar; chorizo, the second jalapeno, mustard). The ingredients are flags, not Bag items; the sandwich is made in a line (no sandwich-making scene).
- Amarys's course: our own 2D flying course (src/states/blueberry_rings.py) - drawn canyon walls, rings and rider, stand-ins; 30 s, rings +3 s, about 32 s long so a ring or two is needed.
- (Redone in F10, 12-13: see its section at the end.) Lacey's quiz: asked in words (Scarlet points at Pikachu, spins Sinistea's cups and shuffles Minior - here the cups are described and the Minior shuffle is told as swaps). A wrong answer: that question's student (fairychallenge_01-05) battles you, then the question again. Satoru's hint about Granbull: his own lines not added.
- (Redone in F10, 12-13: see its section at the end.) Drayton's trial: every Pokemon in your party must have been caught in the Terarium (caught_area); Scarlet picks your six from them for you. Pokemon caught before 12-02 have no catch place and don't count.
- Trial students' battle picture: exdy_schoolboy for all (girls too) - stand-in. Crispin and Amarys walk on Blueberry student sheets (their own: final pass).
- The Elite Four's TMs (207 Temper Flare, 225 Hard Press, 227 Alluring Voice, 226 Dragon Cheer) and Kieran's Master Ball are battle rewards. Kieran's registration and battle happen at the front desk (Scarlet: at the front gate, then the battle court).
- The menu-era BB League (Blueberry Academy's gym, the biomes' "BB Elite Four" buttons) removed from dlc_area_data.json; build_dlc.py would put them back if it is ever re-run.

## The Underdepths, D4-B (paldea-2, 12-10; block-out paldea2/d4/D4A_BLOCKOUT.md, Jordan's cards 12-10)
- The cut: two maps by height (UNDERDEPTHS_UPPER above -22 m, UNDERDEPTHS_LOWER -64 to -22 m with the pool) and the crystal chamber; the lakebed under the pool (-76 m) left out. Walk-grid rules of our own (kanto_handoff/paldea_rom_tools/underdepths_import.py): per 2 m tile the biggest step network's floor, faces only between floors over 1.8 m apart, a tile shut where a face above +2 m covers it. About 290 trail tiles on UPPER and 215 on LOWER are shut by bumps and crystal faces; 22 UPPER tiles unreached; pockets under 40 tiles shut. The file's dummy pieces (invisible walls) are left out.
- Ledges Scarlet reaches only on the ride: a climb spot each, joined to the nearest reached tile (pick a) - our own places, not the file's. The levels join by drop and climb spots (as Area Zero's). The ten pits drop to their landings as in the file.
- The five crystal clusters (gem01 A-E) bar their tiles (their collision plus 4 tiles round them at their height) till pd_ud_gem_a-e; the chamber's passage waits on A-D (E is by the treasure room). Which Stellar Pokemon is which cluster is a guess past A (Glimmora, by the lift), D (Garganacl, the pool) and E (Garchomp): B and C to check (Noivern / Sandy Shocks, Violet: Iron Thorns). The clusters' battles come in D4-C.
- The Zero Lab's second lift: a tile beside the hall's lift (Scarlet: the same lift goes on down), sealed till pd_ud_open (D4-C sets it).
- Item balls: 20 of the file's 52 - the 32 Tera Shards aren't items here. The treasure room's TMs as the file has them (IGN names Tera Blast and Meteor Beam: check the TM numbers).
- Wild Pokemon: the file's 25 fixed Pokemon as one pool (Glimmora 40, Carbink 28, Glimmet 24, Gible 8), level 70; where each stands in Scarlet isn't used. No Surf table of the pool's own (the land pool). No wild Pokemon in the chamber.
- The menu-era AREA_ZERO_UNDERDEPTHS (paldea_area_data.json: the Terapagos menu boss) and Blueberry's "Briar's Expedition" menu event still stand; D4-C/D replace them.

## The expedition, D4-C (paldea-2, 12-10; IGN's "The Hidden Treasure of Area Zero", Bulbapedia's Area Zero Underdepths)
- Briar's briefing in Classroom 1-4: our own lines, with everyone standing where they appear (no cutscene camera). The Indigo Disk is a flag (pd_ud_brief), not a Key Item in the Bag. The meeting place is the Entrance Hall's lobby (Scarlet: the end of the entrance tunnel, up at the surface); the trip is one line of text and lands you by the Zero Lab's door (Scarlet: you walk down from Research Station No. 4).
- The lab's console is an unseen spot beside the door; the door is shut from the trip till the disk goes in. The lab hall's lift scene and the Professor's notes are lines, not cutscenes (the notes are one scene by the lift, not the file's two talk spots).
- Briar, Carmine and Kieran stand by the lift for the whole expedition; Scarlet has them walk with you and wait by each cluster.
- The Stellar Pokemon: Bulbapedia's species, levels and moves. Abilities aren't set (Toxic Debris, Frisk, Protosynthesis, Quark Drive, Sand Veil, Purifying Salt: our own picks apply). Each stands at the open tile nearest its cluster that you can reach once the clusters before it are gone. You can battle them in any order you reach them.
- Stellar Tera for the five: their types kept, with Terapagos's boost on every move (2x on their own types, 1.2x on others, every time). Scarlet gives that boost only once per type. src/states/battle_gimmicks.py: any Pokemon whose Tera Type is STELLAR. (F8, 12-12: once a type, except Terapagos.)
- The menu-era "briar_expedition" flag stays unset: setting it would wake the old menu Terapagos in the lab's deep room, which D4-D replaces.

## Terapagos, D4-D (paldea-2, 12-10; IGN's "The Hidden Treasure of Area Zero", Bulbapedia's Area Zero Underdepths)
- The chamber's scenes are lines, with everyone standing where they appear: Kieran pulling the crystal, his Master Ball catch, Terapagos growing into its Stellar Form. Terapagos now takes its Terastal Form as it comes out (Tera Shift) and its Stellar Form when it terastallizes, with their stats and pictures (F6, 12-12); the walking look stays its base form. The crystal and Kieran stand at our own spots at the chamber's north end.
- Kieran's battle: Terapagos Lv 85 at twice its HP, with Bulbapedia's three moves. Its Tera Shift and Tera Shell abilities aren't ours, and there's no big HP bar.
- The Stellar Form battle: a double with Carmine (Sinistcha Lv 75, Bulbapedia's moves) against one Terapagos at four times its HP, Stellar, with Tera Starstorm. Scarlet's three phases aren't ours: (F8, 12-12: the three phases are built; see F8 below.)
  - no shields;
  - no Normal, Psychic and Water type changes;
  - no forced faint for Sinistcha;
  - Kieran doesn't join for phase 3;
  - the Tera Orb has no charge-up.
  Losing is a plain loss: you talk to Terapagos again for the Stellar battle (Scarlet takes you back to before Kieran's battle). Moves have normal PP.
- The catch is a guaranteed gift (Lv 85, never Shiny) with "Gotcha!" lines, as with Eternatus. There is no ball throw, and it isn't set to always male.
- The trip home is one line. You wake in your dorm and Briar is in Classroom 1-4.
  - Briar's book is a line, not an item.
  - The Tera Orb not needing a recharge is not ours: ours never needs one.
  - The Stellar Tera Pokemon now in the Terarium are only Briar's line, not added yet. **Done 12-15 (sign-off 6): 12 crystals.**
  - The man at the front gate is the epilogue's hook (D5).
- Gone: the menu-era Terapagos in the Zero Lab's deep room, and Blueberry Academy's "Briar's Expedition" menu button. The menu-era AREA_ZERO_UNDERDEPTHS entry in paldea_area_data.json still stands but nothing leads to it.
- The Journal: three SIDE missions for The Indigo Disk - indigo_m0 Blueberry Academy (Cyrano's invitation to Kieran as Champion), indigo_m1 The Hidden Treasure, indigo_m2 Terapagos.

## Mochi Mayhem, D5-A (paldea-2, 12-10; IGN's "Pokemon Scarlet and Violet Epilogue"; Jordan's 12-10 cards)
- The Mythical Pecha Berry is a parcel from a Delivery Worker in the Academy's Entrance Hall. It comes once the Indigo Disk story is done (pd_ud_done) and the Ace Tournament is won (pd_ace_won). This is ours: Scarlet's is a Mystery Gift, and our delivery is the stand-in Jordan asked for. Its item text is ours.
- Peachy's stand is a person, Peachy (the b2_c66 stall sheet), beside the Community Center. There's no stall art and no shop; the shell ornament is a line.
- Arven's calls are lines. The trip home to Cabo Poco is walked or flown as usual. The get-together is one scene in the home room: everyone appears where they stand, and Mum hands over the letter. There's no garden or dinner scene, and the Mesagoza meeting is a person event at the south gate.
- The ride to Kitakami is the bus line and the landing at Kitakami Road's bus stop. Arven, Penny and Nemona aren't seen walking in Kitakami until D5-B.
- Nemona vs Kieran happens off-screen, as in Scarlet. Carmine's chicken dance is a line.
- The night is the flag pd_mochi_night, set in the Community Center that night. The tint itself comes from region/systems' hook, not built here. D5-C clears it in the morning.
- The remote is in the plant at the far right of the Community Center's room, at our spot. The friends' "sections of the room" are where they stand.

## Mochi Mayhem, D5-B (paldea-2, 12-10; IGN's epilogue walkthrough; teams from Scarlet's trdata s2_side_*, pepper_02_01, botan_02_01)
- The three doubles are tag battles: you and Kieran (his epilogue team s2_side_brother, Lv 85-87) against two trainers each:
  - Aya and Shige, the orchard workers;
  - Hideko and Yukito, the grandparents;
  - Arven and Penny.
- Teams and held items come from the file. Moves are our level-up sets, because Bulbapedia's moves for these teams aren't saved.
- Kieran's partner moves are also our level-up sets, not Scarlet's.
- Portraits and walking sheets are stand-ins:
  - Aya: exdy_gardener and b2_c23;
  - Shige: b2_worker and b2_c69;
  - Grandma: sd_madame-gen8 and b2_c29;
  - Grandpa: oldman and b2_c25.
- The spots are ours: the workers south-west of Kieran's spot by the Community Center; the grandparents in front of Kitakami Hall; Arven and Penny by Peachy's.
- Heals:
  - after the workers: Kieran, a person with a heal (Scarlet has a heal spot to the left);
  - after Arven and Penny: Peachy, beside her stand.
- Pecharunt's appearance and its mochi shower are lines, with Pecharunt standing over the stand. It isn't seen flying off.
- Ours, per Jordan 12-10, all optional: possessed villagers out around Mossui from the night until the morning. Each is beaten once, and their positions are ours:
  - Farmer Masao: Vileplume and Dipplin, Lv 77;
  - Villager Chiyo: Arbok, Mightyena and Ninetales, Lv 76-77;
  - Villager Genta: Swalot and Poliwrath, Lv 78;
  - Villager Hana: Bellossom, Leavanny and Ariados, Lv 76-77;
  - Villager Tetsu: Weezing and Toedscruel, Lv 79-80.

## Mochi Mayhem, D5-C (paldea-2, 12-10; IGN's "Fighting and Catching Pecharunt"; Jordan 12-10: a real catch battle)
- Loyalty Plaza's possessed crowd is eight villagers standing round the signpost: they block the way and only say "mochi". Their spots and stand-in sheets are ours. Scarlet's crowd is far bigger and closes in on you.
- Nemona, possessed: a single battle with her rival_02_01* team picked by your starter (the file's), with moves from our level-up sets. Scarlet's Tera on her last Pokemon (its second type) isn't ours.
- Pecharunt is a wild legend battle at Lv 88 (our level; Bulbapedia has the true one).
  - Any ball works.
  - If it's knocked out uncaught, it's back the next day (legend_back), the same as our other legends.
  - Not ours: Scarlet's boss HP bar, being forced out of its shell, Poison Puppeteer, and its lines to Ogerpon and the Loyal Three.
- The morning is one scene on the plaza: everyone is themselves again, pd_mochi_night is cleared (the tint goes off) and the team is healed. The walk home isn't shown.
- The League Club: Nemona, Arven and Penny can be invited only after pd_mochi_done (blueberry_club.AFTER_MOCHI), as Scarlet does.
- The old menu Loyalty Plaza (paldea_area_data KITAKAMI_LOYALTY_PLAZA) has lost its Pecharunt boss. The area itself is unreachable and still listed.

## Final pass, batch 1 (paldea-2, 12-10; triage bucket A items 1-9, 15, 18)
Fixed:
- The content reader knows Tera Shards (zpower's <TYPE>_TERA_SHARD) and the item evolutions pokemon_levels.json adds. The four content sets were re-read; no saved ball flag moved. Newly placed: Paldea +43, Kitakami +19, Terarium +145, Underdepths +31.
- The Gold Bottle Cap (every IV to 31) is a real item; its Terarium ball is placed and the Ace Tournament gives it.
- Paldean Tauros: the forms data is 2055 Aqua / 2056 Blaze / 2057 Combat. The raid tables and the walked fields used 2055 for Combat; both now use 2057. Dendra's team was already right.
- Larry's Oricorio is Pom-Pom (7041). Kitakami's Oricorio is Sensu (7043), its Lycanroc Midday and Midnight (7044). The Navi base's Star Barrage Wooper is Paldean (2058).
- Kitakami's Jacq wears g5_jacq.
- Town music: svmusic skipped Scarlet's silent variants wrongly. Cascarrafa (west_c02) and Levincia (east_c03) now have their own tracks; Artazon plays the East towns' track, as the file says.
- League Reps: 18 more, beside each area's Pokemon Center (Casseroya: by its trainers). Rewards are from IGN's list. Check paldea_final_1.
Still to verify:
- Kitakami's Midnight Lycanroc is in the pool all day at Midday's weight; Scarlet has it at night only.
- How many Tera Shards the Ace Tournament gives (we give 5 of a random type). The Gym rematch inspections still give no shards, and raid rewards are bucket B1.
- Where each League Rep stands is ours (beside the Center the file puts nearest that area's trainers; Asado's at Cascarrafa North, West Three's at Medali East as IGN says). Which trainers count is the file's areaNN; Dalizapa vs Glaseado are split by our maps.
- Music: Medali's WEST_T06 plays Porto Marinada's track and Dalizapa plays North Province's (the file's). Cortondo still has no town zone. Poco Path's lighthouse and the League themes are unchecked. Lighthouse and League: done F14 12-12.
- Still not placed: the Masterpiece Teacup and the Berry / Love / Clover / Flower Sweets (no evolution for them in our data), the Stellar Tera Shard (no Stellar Tera Type), and the Gimmighoul Coins, Murkrow Bauble and Meditite Sweat (bucket C).
- Iono's fans already battle as "Iono Fan". The "Passerby" seen was the map person's name.

## Final pass, batch 2: old saves and the menu era (paldea-2, 12-10; triage A10, A12-A14, plus Jordan's GLASEADO_MOUNTAIN save)
Fixed:
- The 46 menu-era Paldea areas are gone from paldea_area_data, with their menus, exits and 29 unused wild pools. The four seas' pools were renamed to PALDEA_<DIR>_SEA_PERCENTAGES first, because the walked seas read them.
- AREA_MOVED (paldea_area_data) maps each old key to the walked map that replaced it. game.load_game_data moves a save standing in one onto that map, at the map's usual arrival (the old spot is dropped). Each visited_<old> flag also sets visited_<new>. Any region can list its own AREA_MOVED.
- Check paldea_old_saves (Checklist row 17): Jordan's frozen slot-3 save (dev/checks/old_saves/paldea) wakes on the walked Glaseado Mountain with its team and badges. The Academy, Cortondo, a sea and Area One land on their maps too.
- Callers moved onto the walked keys:
  - levels.GYM_ORDER: Cortondo's Gym is PALDEA_AREA_TWO;
  - map_points and build_map_points;
  - area_levels: 18 walked maps keep the old towns' levels, and Los Platos keeps Area One's (A12);
  - dungeon_routes: the four menu dungeons are dropped;
  - gym_tms: reads the Leaders' story events;
  - moves_all: Levincia's Orbs are on its Delibird shelf;
  - dungeon_johto: no Paldea entries.
- build_dlc.py now stops after Galar, so it can't write the menu-era Paldea DLC back. build_black_fog.py drops Paldea's menu Dalizapa haunt.
- The Journal's Path of Legends reward reads "Poke Balls from each Titan's den", and the herbs go to Arven (A10).
- The Treasure Eatery has its own menu in meals.py: Grilled Rice Balls, Treasure Paella, Golden Croquettes and Lemon Fritters (A13).
- The Academy's School Store has a clerk with Bulbapedia's shelf. Nemona's house has a housekeeper (A14).
Still to verify:
- Paldea's Black Fog has no haunt now. The walked Dalizapa, or another spot, is Jordan's pick.
- Blueberry Academy and the Terarium (dlc_area_data) are still menu areas. The Terarium menu holds Snacksworth's legends, and the Central Plaza's travel option leads there. They move with F9/F11. Old saves there still load as menus. (Done in F11b, 12-12.)
- The Treasure Eatery's dishes and Nemona's housekeeper are ours, and so is the painting line. Scarlet's house has no one inside to talk to.
- The Paldea League and its roof have no area level (default 7). Their battles set their own levels.
- The menu-era Loyalty Plaza is gone (it moves to Apple Hills). Part 38's "no menu Pecharunt" check now passes trivially.

## Final pass, batch 3: facts (paldea-2, 12-10; triage A23-A35)
Sources: the saved pages in sources/paldea, Serebii (titanpokemon, starfallstreet, teraraidbattles, the PokeEarth area pages), and the file. Bulbapedia refuses fetches (403).
Fixed:
- A24: the six Titans fight with Serebii's moves in both rounds: Klawf, Bombirdier, Orthworm, Great Tusk / Iron Treads, Tatsugiri. Their levels already matched.
- A26: Clavell has Serebii's three teams. Gyarados goes with Skeledirge, Houndoom with Quaquaval, and both with Meowscarada.
- A27: Cassiopeia pays 10,000 and 20,000 LP for the fourth and fifth base (IGN: 5k/6k/7k/10k/20k by bases beaten). It was 8,000 and 9,000.
- A29: the other Koraidon / Miraidon waits at the bottom of Area Zero (the Depths, off the lab's door) after The Way Home (pd_zero_koraidon). Before, it was in the lab's machine room from the League title. Lv 72 matches.
- A30: Perrin counts Kitakami catches, not sightings (Bulbapedia: "after obtaining 150").
- A31: 4-star raids start at 6 badges (Serebii), not 7.
- A34:
  - Inlet Grotto is Bulbapedia's Diglett 20 / Houndour 60 / Yungoos 60. It was Houndour and Pawmi.
  - Dalizapa is Bulbapedia's fifteen cave Pokemon with their weights. Bagon was added. Sneasel, Arctibax, Lycanroc and Weavile are gone, and Glimmet is rare (it was 72).
  - Gulpin: Violet-only, in Area Three and East One, through new version_pools.
  - Golduck is on land and water in Area Six and Casseroya (weight 20). Whiscash is water-only in Area Six (10).
Signed off against a source:
- A23: Katy's Gym Trainers, Esmeralda (Kricketune 13) and Antonio (Venonat 13), are Bulbapedia's.
- A28: the Underdepths balls hold TM171 Tera Blast and TM220 Meteor Beam (from the file). The Stellar guardians and levels are Serebii's: Glimmora 78, Noivern 78, Sandy Shocks / Iron Thorns 79, Garganacl 80.
- A32: Izan the Courier (Revavroom Lv 39) is in Area Six on Bulbapedia's page and in the file.
- A33: the Delibird and Chansey shelves are from the saved Bulbapedia pages. The Syrupy Apple stall's $500 matches Mossfell's page.
- A35: AREA_TWO 10, AREA_THREE 12 and AREA_ONE_EAST 7 sit inside Serebii's ranges (5-27, 12-35, 3-8). Kitakami's before-ending levels match Serebii's fixed spawns: Mossfell 22, Fellhorn 30, Barrens 20, Wilds 34.
Still to verify:
- A24/A25: no source gives the Titans' second-round aura or Fezandipiti's boost. Serebii's summary says Fezandipiti gets "a Speed boost", amount unstated. Ours: Klawf Def/Atk +1, Bombirdier SpA/Spe +1, Orthworm Def/SpD +1, Great Tusk / Iron Treads / Dondozo Atk/Def +1, Fezandipiti Spe +1. Dondozo's moves are not on Serebii's page.
- A29: the plateau's exact spot is ours (16 tiles out from the lab's door).
- A31: the file's last row (3-6 stars 30/35/25/10) is kept. Serebii shows 30/40/30 plus one 6-star a day.
- A34: Paldea's mainland pools have no Scarlet / Violet split, apart from Gulpin's two areas. Bulbapedia's pages mark each species' version. A full pass over every area's version, the biome-number names, the 0.0% rows and Poco Path's biome mix is still open.
- A35: Kitakami's after-ending levels (Mossfell 62, Fellhorn 70, Barrens 60, Wilds 51) are still estimates. Serebii and the saved pages give no after-ending band for these four.

## Final pass, batch 3b: the Encyclopedia's DLC oddities (paldea-2, 12-10)
Fixed:
- Trainer forms. The content readers dropped every trainer's form. kanto_handoff/paldea_rom_tools/form_ids.py is now the one table, used by paldea_content, kitakami_content, terarium_content, blueberry_teams and dev/builders/paldea_postgame.py. It covers regional forms, Paldean Tauros and Wooper, Rotom, Oricorio, Lycanroc, Basculin and Flabebe's colours. 47 teams changed, for example:
  - Leo: Alolan Diglett, Grimer and Exeggutor.
  - Cia: Alolan Dugtrio, Exeggutor and Sandslash.
  - Lacey, Felicia and Jacq: Galarian Slowbro.
  - Dendra: Blaze and Aqua Tauros.
  - Crispin: Heat Rotom.
  - Grusha (Club Room): Alolan Ninetales.
  - Tyme (Club Room): Dusk Lycanroc.
- dlc_id (the menu-era "The Indigo Disk" mission, closed by a flag nothing sets) is gone; the walked indigo_m0-m3 tell the story.
- The four biomes' menu trainer_pools (12 "League Club" copies each, at other levels) are empty, as Paldea's mainland pools are. Their trainers stand on the maps.
Signed off:
- Chespin in the upgraded Polar and Canyon Biomes and Chargestone Cavern: IGN's Blueberry Pokedex.
- Yun Hee, Sophie and Harry on the plaza map: they stand on its outer ring, which Jordan's cut joins to the biomes. Sophie's raised patch is entered from the Savanna through the ring's exit tiles.
- "Pokémon Center" in the plaza text is good UTF-8; the odd character came from the reader's codec.
- Briar's "man in a coat at the front gate" is canon (IGN). He is Snacksworth, planned as F11b.
Still to verify:
- Cosmetic forms keep one look, because our game draws only one for each: Minior's colours, Alcremie, Deerling / Sawsbuck seasons (seasons.py turns the looks), Squawkabilly, female Meowstic, Florges's flowers. (F6 12-12: East Sea Shellos / Gastrodon, female Indeedee / Oinkologne, Three-Segment Dudunsparce, Low Key Toxtricity, Family of Three Maushold and Tatsugiri's looks now have their own forms: see F6 below.)
- Leftovers for F9/F11: the plaza's and Blueberry Academy's travel menus to the menu Terarium ("Return to Mesagoza"), Drayton's trial area list, the menu-only AREA_ZERO_UNDERDEPTHS, and the Pecharunt / Paradox battles running through "kalos_story" code (the name only). (Done in F11b, 12-12.)

## Final pass, batch 4: engine (paldea-2, 12-10; triage A19-A22)
Done:
- A21 (Journal marker on big maps): walk_town._guide_walk keeps its last path on maps over 300 tiles a side (outdoors, no room, no going-to). While you stay on that path, with nobody standing on it ahead, each step reuses it (under 30 ms instead of ~720 ms on Area Two); stepping off it, a person in the way, or a story flag change searches again. The 6-tile / 5 s throttle only applies off the path. Check paldea_final_4 (6).
- A22 (Olive course leftovers): signed off - the builder opens every course tile the course isn't shut by, and paldea_story_3 (solve_olive) solves and plays the course end to end.
Still to verify:
- A19 (missing streaming scenes): found - Mesagoza's town_c01_01 (_m and _s), c01_02's _s and Cortondo's t03_s are in the resident gym_koori_course packs (svscene.LATER_SCENES in paldea_rom_tools). They hold no people, and every door with a building already has a door in paldea_shops.json, except shut fronts: 6 cosmetic dress-up shops (rule: shut), picnic, phone and carrier shops, and 5 restaurant-type doors on the open street with no building on our map (Mesagoza East 54,137 sandwich / 42,128 family restaurant / 43,122 Spanish bar; plaza 58,42; West 45,174) - likely the scene's second doors of buildings we built. NOT added yet: reading them grows Mesagoza's three live-3D scenes 40-90% (plaza 2803 -> 4021 parts, ~10 MB), probably the streaming buildings drawn over the city model's own. Look in the game before adding (scenes were exported and put back).
- A19 also: the plaza's two fountains (tiles 17,75 and 41,74 of PALDEA_MESAGOZA) come from that scene, so our map walks through where they stand. Shut their tiles when the scene goes in.
- A19 is for F13 (Paldea 12-10, Jordan's "maps as in the game"): add the scenes after a look in the game, shut the fountains, check the 5 doors.

## Final pass, batch 4b: the Gym lobbies (paldea-2, 12-10; Jordan: "Build the real lobbies for each actual lobby")
Done:
- Every Gym lobby's main scene in Scarlet (room/<id>/<id>_0.trscn) loads Cortondo's a_t03_g01_obj and camera over its own a_t04_g01, which is a block-out (plan_vc: vertex colours, no textures). The lobbies' event scenes match too (reception at the origin, staff 11.8 m north; only the staff's gender differs). So the finished lobby in play is Cortondo's in all eight Gyms. Nothing was built from pictures.
- The seven others (Artazon, Levincia, Cascarrafa, Medali, Montenevera, Alfornada, Glaseado) now use Cortondo's grid (18 x 18) and its scene P_CORTONDO_GYM (paldea_import.SHARED_LOBBY; the seven old block-out scenes removed). Each keeps its own room id (music), door, people and Gym test; the people stand where Katy's lobby has them (paldea.py LOBBY_DESK / LOBBY_GUEST / LOBBY_GUEST_2). Check paldea_final_4 part 4.
Still to verify:
- The lobby staff as Scarlet's: a man (tr0920_staffm: Cortondo, Levincia, Medali, Glaseado) on the outdoor Gym Staff's look (kx_gym_guide -> b2_c187, Sprites 12-10), a woman (tr0930_stafff: Artazon, Cascarrafa, Montenevera, Alfornada) on pt_bfsw1.png - Platinum's Battle Frontier woman, a stand-in Jordan OK'd 12-10 (Sprites; kanto_handoff/standin_sprites/paldea.md) until a Gen 5 sheet comes.

## Final pass, batch 5: the cliff-shell re-cut (paldea-2, 12-10; triage A17, Jordan OK'd plan 1)
Done:
- West One North, West One South, Areas Three, Four and Five, and West Two re-imported with the cliff-shell rule (svgrid.shell_top).
- Every sea tile stays sea (Paldea 12-10, "maps as in the game"): svgrid drops the shell wherever the height map is under the sea line (SHELL_SEA, 0.35 m). A first cut let shells over the sea stand and read Area Four's south-west bay as a 105 m table, breaking the sea ring (paldea_story_19). A test of the rule on South Seas 1-2 shut about 90% of their water, so the sea maps were not re-cut.
- Mesagoza's east gate: Area Three's re-cut shut the first 2-5 tiles past the archway (cliff14_06's foot), so paldea._gate_gap now opens the shut tiles on both maps' sides (reach 10 at the east gate). Area Three <-> Mesagoza East links 0 -> 38 / 28.
- Every map is still reached from Mesagoza (58 -> 58). The six maps' walkable tiles fell 5-20% (the shut cliff tops).
- Grasswither Shrine's door moved from Area Five to Area One East (291,136), the cliff face now nearest Scarlet's shrine object. That is South Province (Area One), as in Scarlet; entered from the west.
- The Titans' nests stand on cliff tops the re-cut shut: Klawf's (Area Three) and Bombirdier's (West One North). Their trigger zones keep open tiles at the cliff's foot. paldea_story_3 walks to Klawf's (455,50) instead of (455,52); Bombirdier's two saved stands (paldea_batch3_spots.json) moved to the nearest open tile (154,405 -> 154,406; the cave entrance 152,400 -> 157,402). No other story spot on the six maps is shut.
Kept as rock in the water (the file's cliff stands there; list for the look pass):
- 338 tiles the old cut had as water are shut, all thin fringes at a sea cliff's foot where Scarlet's cliff stands 2-43 m over the water: West One North 74 (35 groups, the largest 6 tiles at 82-87,304-309), West One South 128 (84 groups, the largest 14 tiles at 58,45-58), Area Four 136 (79 groups, the largest 11 tiles at 390-400,378-388). The sea ring and every coast's sea links still join.
Moved more than 3 tiles (builder's nearest open tile; to look at in the game):
- Tera Raid Crystals: West One North 138 (752,404 -> 782,296), 12 and 9; West One South 6; Area Three 27 and 9; Area Five 12 and 6.
- People: Aurora and Virginia (West Two), 5 tiles each.
- 37 item balls, 4-13 tiles each.
Still to verify:
- Links fewer on some land seams (shut cliff edges): Area Four -> Area One Road, Area Five -> Area One Road, Area Three -> East One. The maps are still reached by other seams; check each in the look pass (plan 2) for a canon path that is now shut.
- The far-moved crystals above (West One North's 138 above all): place by hand if the new spot is off.
- The Titans' nest fights start at the cliff's foot: look in the game that each starts where Arven stands.

## Final pass, plan 2 group 1 fixes (12-11)
- TM128 (itemball_rare_area02_6, Scarlet 2397,2014) lies 16 m north of every map's grid, on Mesagoza's north edge. It now stands on the Academy's nearest open tile (paldea_content BALL_ON). Check in the game that it reads as the same spot, or grow a map over the edge.
- Grown strips (paldea_import GROW): Cabo Poco's beaches, Poco Path, Area Two's and Area Three's crater rim, Area Four's west strip, West One North, East One's rim. Walk each in the look pass and check it is ground Scarlet lets you walk, not a cliff top.
- Gate heights spread in from the street (prebake_map): Mesagoza West/East, the Plaza doors, the Academy, Levincia. Look again when F13 adds the streaming scenes.
- Cabo Poco's two bars (Nemona, her mum): their lines are ours, not Scarlet's text. Check them against the game's own lines.

## Final pass, plan 2 group 2 fixes (12-11)
- The bases' barricades (363 panels of Scarlet's barricade04 along the open edges, base_fences.py) are our placement: the file stands barricades only at the gates. Look at each base from outside, and check that no panel floats over or sinks into a slope.
- Not re-exported with the barricades: Glaseado (1 panel by Navi) and Dalizapa (6 panels by Navi; a cave scene drawn from below). From those maps, those panels don't show. **Done 12-15 (sign-off 10).**
- Navi's second way in from Glaseado (27-36, 1-10) is kept: open ground in Scarlet's terrain with nothing placed there, but the file's only exit event for the base is the Tagtree gate. Check it in Scarlet.

## Final pass, plan 2 group 3 fixes: the caves (paldea-2, 12-11)
- Oni's Maw's crater stays Oni Mountain's map (Dreaded Den mouth, Kieran's battle, 5 balls). The Maw's pockets join it by mouths: walked as one with the crater, but on two maps. 6 Maw tiles (scraps) stay unreached.
- Alfornada Cavern: South Six's low passage under the upper floor is a pair of link pads (38,160) <-> (104,162), not walked. Scarlet walks it under the 228-290 m floor. Scraps of 9 tiles or less stay apart. The mouth onto Alfornada keeps the height map's flat rock colour on its outside ground (it was in the shots before, not from the leak).
- The DLC leak is fixed in the tools (svblockout.paldea_own), but only Alfornada Cavern was re-cut and re-exported. These Paldea maps still draw Terarium/Kitakami pieces until re-exported, mostly 100-270 m up or 130 m underground: Area Four 23, Alfornada 4, South Six 49, South Sea 1 69, South Sea 2 15. Their walk grids may change slightly on a re-cut (decks/walls from those pieces).
- Kitakami's outdoor maps draw their rivers, lakes and falls in the export's beige: the shader water has no picture. Seen at Infernal Pass from Oni Mountain's cave. The export now draws them as water, but only the four caves were re-exported. The outdoor maps need a scenes-only re-export.
- Dalizapa's dark fog holds only over its tunnel's tiles. Stepping out of the passage onto its slopes switches straight to the outdoor sky; there's no fade.
- Cave covermesh caps are left out of cave scenes. From outside, the game may draw them over a cave mouth; ours shows the mouth open.

## Final pass, plan 2 group 4: water and rides (paldea-2, 12-11)
- South Six re-cut: student Alan (68,96) and 2 balls on the beaches under the west cliffs are reached only by swimming now. The old map walked to them over leaked Terarium ground. Scarlet's own ground there is beach at sea level ringed by sea and cliff, but how Scarlet reaches it (a path down, or the swim) is not checked.
- South Six's raid crystal spot at (65,263) is on a small swim-only patch; crystal spots are spread automatically over open ground.
- South Six's two leftover Terarium battle-court points (resident_btpos, 157 m) stay in its geo points; nothing uses them.
- South Sea 2: one beach tile at the waterline, (445,124), has no ground in the re-exported scene (a hole).
- Kitakami's orange ground along its rivers (Wistful Fields, Mossfell Confluence, Fellhorn Gorge, Timeless Woods): the terrain's own colour layer, there before the re-export. Check against Scarlet (autumn leaves or flowers, or a wrong colour).
- The low cavern mouth on South Six's ledge shows the same flat grey panels as Alfornada's mouth.
- The group 3 items above on the DLC leak (5 Paldea scenes) and Kitakami's beige water are done in group 4.

## Final pass, plan 2 group 5: the look list (paldea-2, 12-11)
- Cascarrafa's waterfalls are particle effects in Scarlet and don't draw: dry walls and channels.
- Shop names and towns against Bulbapedia (fixed in the G5 fixes, see below): Mesagoza's shops were all there, spread over its three maps (9 Seabreeze Cafes, as Bulbapedia says); the first check read only the plaza map.
- Area Zero's landing: the Depths and West Three signs overlap.
- The lift room shows West Three's name, and its lift up is signed "Stairs".
- Kitakami Wilds: bare orange ground, no forest seen; its 20,861 shut no-ground tiles not seen from walked tiles.
- The shrine doors show no door model, and the shrine rooms are flat 2D rooms. **Done 12-15 (sign-off 10).**

## Final pass, plan 2 group 5 fixes (paldea-2, 12-11)
- Cascarrafa's falls: a STAND-IN, not Scarlet's particles. 21 see-through water sheets, their picture sliding down (live3d's new per-part "f" flow), one per area10_waterfall emitter with 1.5 m or more of drop under it (41 emitters; the rest are splash spots at a pool). Built by kanto_handoff/paldea_rom_tools/cascarrafa_falls.py, which paldea_import runs on every CASCARRAFA export. To verify: how they look beside the game's falls, sheet widths, and the two 4.5 m falls (02_00, 02_01).
- Shops: "Gastronomie en Famille" spelled as in the game. Artazon's sandwich shop is the file's own Every Wich Way room (named so now). Mesagoza East's three street doors (Barato's, Go-For-Broke, Every Wich Way) wait for F13's growing of the East map; their street is still uncut. Porto Marinada has no shop doors in the file, only the outdoor market, so it has none. To verify: these three left to F13.
- Area Zero's landing: one sign per way out, never on top of another; a way out spread over a wide area (the Depths, the lower level) is signed at its nearest tile and only when it's within 30 tiles. The lift room is "Zero Gate" on the banner, and its way back up reads "Lift". To verify: the signs from other spots in Area Zero.
- Trees: the scene and grid tools read only each terrain tile's first instance list (X0Z0) and missed the rest. That is why Kitakami (Wilds, Apple Hills, Wistful Fields, Paradise Barrens and others) had few trees. All 12 Kitakami maps were re-exported with them. Paldea's West One South, Alfornada (and its cavern), South Six, two seas (West 2, South 1 and 2) and the Terarium's Coastal Biome got their missing trees too, and their grids shut under the trunks (Kitakami 7,700+ tiles, Paldea 194, Coastal 294). To verify: walking routes through Kitakami's forests, and the shut sea tiles (trees on islets) on the surf routes.
- Shrines: the 4 Treasures-of-Ruin shrine door models (objects_un_slshrine01) now draw. svscene skipped a template's own model when it had children. Scarlet has no shrine interior room: the sealed chamber is part of the outdoor shrine model. So the 2D cave rooms behind the doors stay as Jordan chose on 12-09. To verify: whether the rooms should be redone from the outdoor model's inside.

## Final pass, plan 2 group 6: performance (paldea-2, 12-11)
- No live 3D (a phone, a PC without OpenGL 3.3 or Mesa): every Paldea map over 300 tiles a side crashes walk_town's flat view, because it builds the whole picture. paldea_flat_draw tests only the route walker. Not fixed: waits for Paldea's word.
- Scene holes on 10 seas and Torchlit Labyrinth make those maps draw flat: East Sea 1 crashed, and South Sea 2 used 2 GB. Not fixed.
- The Journal guide's search takes about 2 s on Casseroya (5 fps while off its path) and 0.35 s on Area Two. Not fixed; it is the Journal lane's distance field.
- live3d keeps every scene loaded (0.25-1 GB each): 5.2 GB after eight Paldea maps. Not fixed; shared engine.
- The slow-PC (Mesa CPU) frame rate is 14 fps on the big maps. To verify on a real slow PC.
- G6 fixes (12-11): the four above are fixed (windowed flat view, no scene holes, the guide stopgap, the last 3 areas' scenes). Still to verify:
  - a real phone (moderngl or not, memory);
  - Area Two's 0.28 s guide search every 6 tiles (under the 600 line), until the Journal lane's distance field;
  - the sea patches' look: flat sheet-coloured squares at the sheet's height, South Seas 1-2 mostly patch;
  - reloads after the last 3 areas: Casseroya takes 4-6 s again.
  - Drop-in co-op (the hub, 12-11): live3d._keep groups scenes by story.current_area_key. With the two players in different areas they share that one key, so each one's scenes could keep unloading and reloading the other's. Untested; verify when co-op lands.

## F6, the form sprites (paldea-2, 12-12)
- Bloodmoon Ursaluna is its own form, id 9001 (FORM_MAP in paldea_area_data). It has Scarlet's types, stats (PokeAPI), Mind's Eye and level-up moves up to Blood Moon at 70, and is male only. The Timeless Woods' Bloodmoon Beast is now 9001, and a catch is a Bloodmoon Ursaluna. Its walking sheet is the existing 901_bloodmoon.
  - Mind's Eye does Scrappy's work and blocks accuracy drops; it doesn't yet ignore the target's evasion.
  - The Timeless Woods' battle: five times its HP (the legend's "hp_mult", taken off on a catch: battle.py) and a sure catch (a boss battle with a victory flag already was one). paldea_story_27 checks both.
- Terapagos's battle forms (items.TERAPAGOS_FORMS, mega/1024_*): Terastal as it comes out, Stellar when it terastallizes, its HP share kept each time and put back after the battle.
  - Tera Shell and Teraform Zero are names only, with no effect yet; F8's three phases cover them.
- The sprites: Showdown's gen5 back, shiny and shiny back for all three, plus the Stellar front; Jordan's own fronts were kept. To verify: the artists' names, since the Smogon Sprite Project's Gen 9 sheet doesn't list these three yet (CREDITS credits the project).
- To verify in the game: a caught Bloodmoon in the party, the Pokedex and boxes; the Underdepths battles' form lines.
- Born forms (src/pokemon/variants.py, ids 9002-9010 in FORM_MAP, Showdown's four views each, CREDITS): chosen when a Pokemon is met in the wild (WildBattleState), evolves or hatches (EvolutionState), never on a save's load.
  - By gender: Female Oinkologne (9002, its own stats and Abilities; Oinkologne is half female again - it was set to male only) and Female Indeedee (9003), in every region as in the games.
  - By chance: Low Key Toxtricity (9004) 12 in 25, since our Pokemon have no natures; Three-Segment Dudunsparce (9005) and Maushold's Family of Three (9006) 1 in 100; Tatsugiri Curly / Droopy (9007) / Stretchy (9008) a third each. Scarlet makes Dudunsparce's and Maushold's on evolving; here a wild one can be too.
  - By place: East Sea Shellos / Gastrodon (9009 / 9010) on Paldea's east maps ("_EAST_" in the area key: East Province Area One has Shellos). The West Sea form is the species' own; an East Shellos evolves East anywhere. Sinnoh's east side isn't given the form; that's a Sinnoh question.
  - Story trainers keep the ids in their teams (no one's team names a form yet). Each form walks on its own sheet (12-12: the Legends Apotheosis pack's, dev/builders/import_paldea_form_followers.py; the East Sea pair's are Sinnoh's). Female Indeedee's (876_female) has no shiny: the pack's is drawn differently, so a shiny one walks in normal colours.
  - Not done: the Starmobile. Showdown has no Starmobile sprite (revavroom-segin etc. 404) and PokeAPI has no form, so Revavroom stands in. It needs art: a render of Scarlet's model or a Gemini stand-in from Jordan.
  - To verify: where the East Sea form lives in Scarlet; whether Kitakami's or the Terarium's Shellos are East.
  - Not ours (a Sprites-lane question): Gen 8-9 species (858-1025, and #9) have no shiny fronts. Our Gen 9 fronts are a different set from Showdown's (different poses: Koraidon, Gimmighoul), so Showdown's shinies would look like other Pokemon. Paldea species are also named as PokeAPI's default forms ("OINKOLOGNE-MALE", "TATSUGIRI-CURLY", "DUDUNSPARCE-TWO-SEGMENT"), as are Giratina-Altered and Meowstic-Male elsewhere. Evolution finds Pokemon by those names, so renaming them is its own change.
## F7, the trainers' battle pictures (paldea-2, 12-12)
- Showdown's Gen 9 sprites for 23 classes (dev/builders/town_maps/paldea_looks.py), Team Star's grunts (their battles had no picture at all: star_grunt_f/m.png never existed, so the stand-in rival showed), the AI Professors, Perrin, O'Nare, the Ogre Clan, Kieran as Blueberry's Champion and in the Underdepths, Hideko and Yukito. Arven, Nemona and the grunts wear Violet's look in a Violet save (paldea_version.VIOLET_LOOKS). The other named people's pictures were already Showdown's.
- No Showdown Gen 9 sprite, so a stand-in stays:
  - Academy Students, all ages (107 trainers: exdy_schoolboy / schoolgirl, b2_school_kid, school_kid, the preschoolers). Showdown only has Florian and Juliana in uniform, the player characters.
  - Blueberry's League Club (the 60 in the Terarium) and the trial students (exdy_schoolboy / schoolgirl, b2_ace_trainer). Showdown only has Florian and Juliana in Blueberry's uniform.
  - Kitakami's Festival Boy and Girl (b2_school_kid_m, b2_lass).
  - The Gyms' own trainers: Esmeralda, Antonio, Hugo, Lani, Tas, MC Sledge, Emily, Rafael, Santiago, Gisela, Adara; Iono's fans; Youssef at the Navi base.
  - Kitakami's villagers in Mochi Mayhem: Aya, Shige and the possessed five (Masao, Chiyo, Genta, Hana, Tetsu).
  - The Starmobile (see F6). Clavell has only Scarlet's look, so a Violet save shows it too.
- To verify:
  - The Delinquent: Showdown has two Gen 9 women, delinquentf-gen9 (blue and white track top) and delinquentf2-gen9 (black and yellow, beside the Ruffian's colours). Ours is the second; check Kitakami's.
  - Where Kieran's hair is tied back: ours is the Champion's battle and the Underdepths; Mochi Mayhem has it down.
  - kieran-festival and carmine-festival exist, but no battle of theirs is known to be in festival clothes, so they aren't used.
  - Kieran, Nemona, Arven and Penny as partners show their front picture: no back sprites (PARTNER_BACK_SPRITES.md).
## F14, the region checklist's close-out (paldea-2, 12-12)
- Music (dev/builders/paldea_music.py, from Scarlet's own BGM tables): every walked map has its track now - Kitakami, Mossui Town, the Crystal Pool's, the Terarium's plaza and four biomes, Blueberry's halls and dorms, Area Zero, the Underdepths, the seas (their province's), the League. Scarlet's silent places are silent.
- Battle themes: the wild theme by province (Kitakami's and the Terarium's too); each Trainer's by their class in Scarlet's trtype (Nemona, Arven, Penny, Clavell, Team Star and its bosses, the Elite Four, Geeta, Carmine, Kieran's four, the BB Elite Four, Blueberry's students, the possessed); the Titans, raids, the Treasures of Ruin, the AI Professor, the ride Pokemon, the Loyal Three, Ogerpon, the Bloodmoon, Terapagos twice, Pecharunt, the Houndoom; the Star Barrage; the wins. A Leader's theme moves on with their next and their last Pokemon.
- To verify by ear:
  - The Leader's last piece is picked by a state with no name in the table (0x1f1a6cff), read as "the last Pokemon, Terastallized".
  - Terapagos: its first piece for Kieran's battle and its second for the Stellar Form; which phase each belongs to is read from the order in the table.
  - Nemona, Arven, Penny = MAIN_A, B, C from the trainer table (sure); the Loyal Three and Ogerpon by event names.
  - The Crystal Pool is a spot in Infernal Pass, not its own map: its track is exported (crystal_pool) but not played yet. The same for the Festival of Masks (mask_festival), which needs the festival (F12).
  - Cortondo still plays Area Two's field track: no town zone inside a map.
  - Snacksworth's legends' themes (DO_TYPE_01-15) wait for his battles (F11b). (Done in F11b, 12-12.)
- Battle backgrounds (dev/builders/paldea_battle_bg.py): a shot of each walked place, as Hisui's (Scarlet battles where you stand), with the Leaders' own courts, the water, and the rooms battles happen in. They are day pictures only, as Hisui's. One picture a map: a big area's corners all show its one view.
- Found by the new suites: Scarlet's Pokemon Center by Mesagoza's south gate (South Province Area One) wasn't on our map; added, nurse and shop.
- To verify in the game: the round platforms on the new pictures.
- Found by paldea_leaders: in a Double Battle the foe's Pokemon never Terastallized (Ryme's Houndstone, and the Blueberry doubles with a Tera); it does now, once a side.
- Found by paldea_canon: 148 hidden items had been lost (items off the walked ground piled on one tile). Each has its own spot now; one more than 20 tiles off goes on the map beside it when that map has the ground.
- The schoolyard's trees and Cabo Poco's house plants drew as black squares, and a light flare stood over the court as a black panel: the three rooms exported again (svexport3d: plants always cut out, additive materials skipped). To verify: outdoor flowers whose material says Opaque (geranium, lavender, bougainvillea), which the outdoor export still draws solid.
- Found by canon_species_paldea, to be done with F9 (materials and raids): Gimmighoul and its coins; the Auspicious and Malicious Armor trade; the other version's own Pokemon in one playthrough (Jordan, roadmap 7); Clavell's two other starters. The suite comes with F9 too.
## F9, the region's systems (paldea-2, 12-12)
- League Points and the TM Machine (src/world/paldea_lp.py; Scarlet's own table: 229 recipes, prices, materials and what drops them): a machine in every Pokemon Center. Stand-ins:
  - A recipe opens by its price and how many Team Star bosses you've beaten (800 / 3,000 / 5,000 / 8,000 / 12,000 / 15,000 LP); Kitakami's and Blueberry's on arrival. Scarlet opens them one by one, by bosses and by TMs found. A TM is made once (ours are kept for good). The Feats' TMs are never on the list.
  - 1-3 materials a Pokemon (guessed; Let's Go isn't here). Materials trade for LP at the machine itself, not at each Center's separate counter.
  - Shops still take only money: LP as shop money isn't built.
- Hidden items are new every day: the spot's own item first, then a draw from the same map's hidden items (Scarlet re-rolls its glowing items from area tables).
- Mass outbreaks: four a day in Paldea, two each in Kitakami and the Terarium, from the place's own wild Pokemon; 36 Pokemon to clear one, Shiny odds up at 10 and 20 (a third of Scarlet's about 100, 30 and 60). The League's Outbreak News person beside four Centers stands in for the map's marks. No Poke Portal event outbreaks.
- Tera Raids (src/world/paldea_raids.py; Scarlet's own rows: moves, HP, shield, boss actions, rewards, weights by version and land). Stand-ins:
  - Time is 24 turns, a knockout costs 3. HP is a third of Scarlet's multiplier. The shield is 30% of the boss's HP.
  - The boss's "steal a Tera Orb charge" action isn't used: our Terastallizing has no charge inside a battle.
  - How many drawn items a star gives (4-9) is ours. Left out: Figy, Wiki, Mago, Aguav and Iapapa Berries and Herba Mystica (we don't have them; Herba Mystica waits for sandwiches).
  - Kitakami's and the Terarium's crystals stand on spots we picked, as Paldea's do. Their dens open with the Tera Orb.
  - No 7-star raids (event only).
- The Paldea dex in one playthrough, either version (Jordan's rule; src/world/paldea_others.py). Ours, not Scarlet's:
  - A Strange Tera Crystal in Area Zero for each Paradox Pokemon of the other version, and its Koraidon or Miraidon, after The Way Home (the DLC ones after Blueberry's Championship). Scarlet had some of these as event raids.
  - Zapapico's armor collector swaps both armors in either version. His sheet is a stand-in.
  - Clavell gives the other two starters after the League title and the eight Gym inspections.
  - Gimmighoul: 16 chests on the old watchtowers, 65 coins each (Scarlet: 50, and the loose Roaming Form's). Gholdengo takes 999 coins and spends them, as in Scarlet; it used to ask for money. The chest draws as a small Gimmighoul.
- Parked: sandwiches (with Herba Mystica).
- Moved to F11b, where Snacksworth's battles replace the old menu: the menu-only Terarium and Blueberry travel menus, Drayton's trial area list, AREA_ZERO_UNDERDEPTHS. (Done in F11b, 12-12.)
- To verify in the game: a raid's length for a child's pace, and that the shield isn't a wall without Terastallizing.
- The Hall of Fame: your team goes in as Geeta puts your name on the League's register (Scarlet shows no Hall of Fame screen; ours is every region's). No call from Mum there, since The Way Home is still ahead. Old saves with the title get the team they have in Paldea now.
- Perrin walks on her fan sheet (sources/paldea/carmine-perrin.png; the maker's name isn't on it - to credit if found). Director Cyrano still wears Black 2's Clerk: no fan sheet found, so he's on the Gemini stand-in list.
## F8, the battles and bosses (paldea-2, 12-12; src/world/paldea_bosses.py)
- Terapagos's Stellar Form: three shields (27% of the bar each), its type change, Carmine then you alone then Kieran, the Tera Orb emptied. Losing goes back to before Kieran's battle. Ours, not Scarlet's:
  - A shield lets half of an ordinary hit through, all of a Terastallized Pokemon's, 120% of its own Tera Type. The file gives no number.
  - It is fought on the usual battle screen with the bar on top, turn by turn; Scarlet's phase cutscenes are lines.
  - To verify in the game: how long it takes at a child's pace (31 right answers alone with level 100 starters, no Terastallizing, in the check).
- The rogue Koraidon / Miraidon: your own ride fights it (Lv 68 against 72), your Poke Balls and the Bag locked. The Orb fills in 3 turns and your ride can't fall before then: both ours. Your ride doesn't join your team after the credits as in Scarlet; a second one is in Area Zero's depths.
- Area Zero's tag battles: the friends' teams and moves are Bulbapedia's. They pick their own moves; only your first Pokemon fights beside them.
- The Titans run off to their dens by a short scene after round one (a figure crossing the map). Bombirdier's rolling rocks are a scene too: two falls on the way up, seen once. Scarlet's keep rolling and knock you back. The Titan doesn't wait to be struck by your ride.
- Nemona comes by the number of your Badges, in any Gym's lobby; after the fifth she's also outside Medali's Treasure Eatery. Alfornada's and Glaseado's Gyms no longer ask for six and seven Badges. The Journal still leads the Gyms in level order.
- Pecharunt has double HP and its own bar. You can still run from it or miss the catch, and it's back the next day; Scarlet makes you catch it.
- The Titans', the Loyal Three's, Milotic's, Ogerpon's and Pecharunt's moves are Scarlet's own table now, round by round.

## F10, the Gym tests and trials (paldea-2, 12-13)
- Iono: her camera over each round's crowd, a cursor, Give Up and a count of misses (src/world/iono_hunt.py). You can still walk up to Mr. Walksabout instead. Ours: the crowd stands still, misses cost nothing, the chat lines.
- Kofu's auction: Scarlet's own table (from $10,000 by $5,000 or $10,000; two bidders stop at $25,000 and $40,000; yours at $50,000). You can't lose it. The bidders' names and lines are ours, and the wallet is still a flag, not a Bag item.
- Larry: the receptionist's own hint first, and each student repeats theirs. The wrong order at the counter just lets you try again (Scarlet's reply to a wrong order not read).
- Ryme: the three Double Battles run back to back, your team healed between. A knockout gets a cheer for the side that scored it, with the +1; the three-right-answers cheer stays (ours).
- Tulip: Dendra's poses against a timer, 6 seconds each in the first half and 4 in the second (ours: the file's timing not found). A wrong or late pose comes round again. The poses are drawn by moving the figures; there are no new pose pictures.
- Grusha's slope: Scarlet's three courses from the file (gate places, time limits, +5 seconds a missed gate, Glalie on Sheer Cold), each one opening the next after the badge, with their prizes; the clock is kept in the save. Ours: the gates are drawn by us; you walk or run it, with no sliding and no ride sheet for Koraidon / Miraidon; the two hard courses start a little way down, where our map of the mountain begins; Glalie stop you for a moment.
- Lacey's quiz: Pikachu and Granbull shown, the Sinistea and the Minior shuffled before you. You answer with buttons; Scarlet has you point at the Pokemon itself.
- Drayton: Pokemon with no catch place noted count if their kind lives in the Terarium. The students offer to swap in Terarium Pokemon from your PC. Scarlet makes you pick your own.
- Amarys's ring course: as it was (our own 2D course).
- The mini-map: a map too wide for its box is scaled down to fit. A map that fits looks exactly as before.
- Crowds (Levincia's passersby and Pokemon, Clavell by version, the Professor) are drawn by each person's own look; before, everyone of one name wore one face.
- Tunnel mouths: Scarlet's see-through fades (drawn as beige walls on 44 maps) are left out (assets/3d/paldea/_skip.json, paldea_rom_tools/fade_sheets.py). The fourteen caves' battle pictures were retaken 12-12, fading to the cave's own dark; small dark gaps in the walls still show in some (Chilling Waterhead, Chargestone Cavern, Torchlit Labyrinth). **F13 12-12:** those three re-exported with the cave's whole rock shell kept (only low ceilings and the land over the cave left out: paldea_rom_tools svexport3d CAVE_SHELL / CAVE_DEEP, cave_patch.json), so their walls are solid; their battle pictures retaken again. A few small gaps high up remain where a ceiling under 14 m was left out. To check in the game.
- Oni Mountain's cave (F10's leftovers, closed 12-12): rebuilt as Scarlet has it, three levels one above another (ONI_MOUNTAIN_CAVE, _MIDDLE, _TOP; paldea_rom_tools/oni_cave_import.py - don't rerun kitakami_import.py on it). Its lake is back, and the mouth by the Crystal Pool opens on the top level. To verify:
  - You go up its two shafts once your ride can climb (Dondozo's ability). The way down is always open. Scarlet's shafts are climbed freely; ours are a step that moves you between levels.
  - The low ceilings of its narrow passages are left out, so the camera can see you.
  - The file's 12 items sit on the levels their heights give. Every level uses the same wild Pokemon.
  - The green and blue seen from Oni Mountain's south tunnel (283,300) are real: the gorge's grass bank, and the stream with its fall. Nothing was hidden there.

## F11, the ride's abilities, prize money, rematches (paldea-2, 12-12)
- Your ride's abilities, each from its own Titan (src/world/paldea_rides.py): Klawf Dash, Bombirdier Swim, Orthworm High Jump, Great Tusk / Iron Treads Glide, Dondozo Climb; flying from Amarys in Classroom 3-2 after The Indigo Disk. Ours, not Scarlet's:
  - You ride by running (Shift) out in the wild; Dash makes that half as fast again. In Scarlet you get on with a button. In towns the ride shows only while jumping or gliding; never in the Great Crater.
  - High Jump takes you up a steep face of two tiles or less (about 4 m), Glide down any face; both over the faces the map already marks as steep, by walking into them. No free jumping or gliding from anywhere else.
  - Glide won't take you into a pocket you couldn't walk, jump or glide back out of ("!" in assets/data/paldea_rides.json). Scarlet lets you.
  - Flying: Space (or the FLY button) at something that bars your way carries you straight over it, up to 40 tiles, on routes only. It is not free flight, and it doesn't cross a map's edge.
  - Two extra ways open early because of this: Kitakami Hall to Fellhorn Gorge (glide) and Alfornada Cavern to South Province Area Six (jump). Both have other ways in.
  - The riding picture is a stand-in: the follower sheets of Koraidon / Miraidon at half size with you seated on them (no running, gliding or swimming build). Jordan makes the rider bases.
  - The Journal's marker knows the jumps and glides inside a map; its stored table of ways between maps doesn't (it stays on the long way round).
- Kitakami: the ride swims there as soon as you have it. No gate there depends on water.
- Prize money in Paldea: the game file's own rate for each trainer x highest level x 4 (assets/data/paldea_prizes.json). Titans, Starmobiles and other lone Pokemon pay nothing. Names not in the file use their kind's usual rate. The other regions keep the shared rates.
- The League Club's coaches battle again once a day after the first win. Once a day is ours: no limit was found for Scarlet's.
- The Paldea Champion Ribbon goes to each Pokemon with you when Geeta signs the register and on any Academy Ace Tournament win. The Sporty Cap is a key item in the Bag (not worn: outfits are F12). Wins from before this give the cap when the save loads, not the ribbon.

## F11b (12-12): Snacksworth and the legends his treats call
- He stands inside Blueberry's front doors once the Indigo Disk's story is told (the file's spot, s2_sub_012). A treat for every ten Blueberry Quests since the Indigo Disk, as Scarlet's solo quests give. Each legend waits at the file's own spot, with its level, Tera Type, moves and battle music; never Shiny (src/world/paldea_snacks.py). Ours, not Scarlet's:
  - Your version's 13 treats come first, then the other version's and the three that only group quests give (Rayquaza, Kyurem, Necrozma). Scarlet needs a second player for those.
  - Quests done before you met him count, and every treat you're owed is handed over at once.
  - A legend you beat without catching it is back the next day, as our other legends are.
  - He can tell you again where each uncaught one turns up.
  - Zapdos stands three tiles east of the file's spot, on open ground; Rayquaza two tiles west, off the cliff's lip.
  - His picture is a stand-in (Hoenn's gentleman: hat and coat).
- A legend caught in the old menu's battles counts as caught: no second treat.
- The menu-era Terarium and Blueberry Academy are gone. A save standing in either wakes in the Central Plaza. The way home is the Exchange Desk in the Entrance Hall.
- The Journal doesn't list the 25 legends yet (Journal lane's).
- To verify in the game: all 25 reached on foot or ride from a real save.

## F13 (12-12): caves, the Club Room, the stations
- Area Zero's four Research Stations: a few tiles past their walls had no floor in the room's scene (47 down Stations 2 and 3's west edge), so all four rooms drew as the flat picture. Those tiles are shut; the rooms draw in 3D. To check: nothing needed stood on them.
- The Gym lobbies were already Cortondo's room for all eight (F4b), so F13 had nothing to rebuild there.
- Chargestone Cavern (161 tiles), Torchlit Labyrinth (101) and Chilling Waterhead (94): walked tiles, mostly at the floor's edges, with nothing of Scarlet's drawn at their height. They keep the rock or land over them (paldea_rom_tools/cave_patch.json), so the scene doesn't fall back to the flat picture; on them the camera looks into rock (Torchlit 74,79). Shutting them cuts off people and a mouth in Torchlit and one person in Chilling Waterhead. To find what Scarlet draws there. paldea_live3d now takes a cave's middle from tiles with their floor drawn. A lone climb tile sealed in Torchlit's rock (57,82) is shut, with any like it in the caves.

## F13 tip 2 (12-13): Mesagoza's streaming scenes, the seas' content, Dalizapa's picture
- A19 done: Mesagoza's town_c01_01 (_m, _s), c01_02's _s and Cortondo's t03_s are read (svscene EXTRA_SCENES takes LATER_SCENES). Re-exported: the Plaza, Mesagoza West and East, the Academy (scenes 42-79% bigger; looked at in the game beside the old: the new pieces are the shop fronts' awnings, signs and street trees, no building drawn twice).
- The plaza's two fountains (objects_un_c01fountain01, placed as bare templates like the Ruinous shrines' doors: svscene TEMPLATE_ONLY) now stand, 12.4 m across; their basins are shut (a 3-tile ring round each centre). Their water spray (an effect) isn't drawn.
- The five restaurant-type doors on the street (East 54,137 / 42,128 / 43,122; Plaza 58,42; West 45,174) stay shut: all five tiles are outside our walked ground, with no front of ours there. To check against Scarlet's street.
- The seas (Batch 11) now take Scarlet's trainers and item balls from the file: 4 trainers (East Sea 1, North Sea 1, West Sea 1, South Sea 3) and 47 balls. No other map's balls renumbered. Hidden items: none, as in the file - its biome table has no ocean rows for sea areas 24-27, so those 150-odd spots draw nothing.
- Dalizapa Passage's battle picture is taken inside the tunnel (it showed the grass outside a mouth).
- (12-13, Journal's find) Coastal Biome (138,413) no longer crosses to Torchlit Labyrinth (102,79). That crossing ran from Coastal's cliff top (125 m) onto the same land on top of the labyrinth in Torchlit's map, a ledge 30-50 m over the cave floor that leads nowhere inside. F13 tip 1's cave work shut that rooftop, so the crossing went with it. The cave's other two crossings from Coastal are unchanged: (114,411) -> (78,77) and (134,485) -> (98,149). To check against Scarlet.
- Mesagoza East's three shop doors (54,137 / 42,128 / 43,122) sit deep in shut ground, with no street of ours in front of them. Growing the map needs the city walk grid redrawn there; left for the region's final pass.
- Kotetsu (Ogre Clan) moved from Oni Mountain's open slope (391,148) to the foot of the pit by the Crystal Pool: our Oni Mountain high cave opens on the pool's south-east side ((1031,971) m against the pool's (970,1054)), and its shaft drops to the middle hall at (43,26). He stands at (45,28) there. Scarlet's rock mound and stone arch bridge before the entrance aren't separate pieces of ours. To check against Scarlet.
- Kitakami's 25 small caves (a_su01d05xx/d06xx): already walk-in hollows at ground level on their area's maps, drawn and walked, as Jordan asked 12-09 (looked at in the game, 4 of them). Tried walking them on their own cave floors (svgrid cave mode, as the big caves are): it shut more than it opened (Wistful Fields 488 -> 273 of 533 tiles), so it was reverted. 

## F13 tip 3 (12-13, paldea-2)
- Mesagoza East's three restaurants are open now (Barato's 42,128, Go-For-Broke Grill 43,122, Every Wich Way 54,137), plus Seabreeze Cafe's door on the Academy's east terrace (59,115). This replaces the tip 2 line above and the F13 "east-end doors stay shut" notes. How: the city's walk (svcity) is one grid over the whole city. Each map used to keep only the part joined inside its own box, which shut the north-east terraces: their only way in is the Academy's 142.5 m terrace east of the great stairs, then the Plaza's north-east strip. paldea_import CITY_KEEP keeps the city walk's own tiles in Mesagoza East and the Plaza, and in the Academy only inside that terrace's box. Only the city's main walk is kept; cut-off scraps (shut ledges, land round the city) are not. The three maps are marked "parts" for the reach check. To verify: walk the plaza → great stairs → east terrace → the three doors in the game, and compare the terraces with Scarlet.

## F13 tip 4 (12-13, paldea-2)
- The Titans' dens: Open Sky (Bombirdier) and Lurking Steel (Orthworm) now have their den room. Every a_wNN_nushi room in Scarlet is the same shared cave, a_com_nushi01 (27 x 32 m), with its picnic set (a_com_nushi01_picnic01) drawn in place. Its mouth is the file's ground_un_nushi_entrance01: on the cliff by Bombirdier's nest (WEST_ONE_NORTH door 157,402) and at Orthworm's second fight (EAST_THREE door 498,200). One scene, P_TITAN_DEN. The door is barred until the Titan is beaten. The first time in, Arven makes the Herba Mystica sandwich for Mabosstiff (flags pd_bombirdier_den / pd_orthworm_den); after that Arven and Mabosstiff stay at the picnic. Outside, Arven points you in after the win. Ours, not Scarlet's: Scarlet cuts to the picnic as a scene (no walking in), and its lines are paraphrased. To verify: Klawf, Great Tusk / Iron Treads and Dondozo still have no den room (their a_w08 / a_w10 / a_w18_nushi rooms are the same cave; Dondozo's mouth model is at Casseroya 1371.6,-4055.4) - add them the same way if wanted. The den mouths draw as the file's rock pieces; there is no dark opening to see.
- Area Zero's cloud layer is drawn now. In Scarlet it is a particle effect (effect/field/enviroment/area23/area23_cloud_00.ptcl), not a model. Ours: the effect's own cloud picture laid as a see-through sheet over the cloud layer's flat face at -350 m (ground01_28's collision), in the Lower Field's scene only, in 4 m squares. It is left out wherever the Lower Field's ground runs at about the cloud's height (-364 to -340 m), because the lowest paths dip under -350 m and the sheet drew over you. To verify: the stepped edges where it is cut; how it looks from the Depths (not drawn there).
- The Underdepths' pool is clear water now: its bed at -76 m shows through (live3d's glass level on the water picture; still the water you surf on). Before this it drew as a flat beige sheet. The bed is still not walked (no diving in Scarlet).

## F12 part 1 (12-13, paldea-2): flashbacks, Rika and Poppy, the credits
- The five Team Star flashbacks are in our own words, after Scarlet's. They play when you talk to the boss after their base, not by themselves straight after the Starmobile. The bully is the Kalos schoolboy sheet. Verify the wording and the timing against Scarlet at the final pass.
- The Way Home credits are our own short roll: a card per story, the people of each, you, your friends and your team walking along the bottom. They are not Scarlet's staff roll. Jordan chose this 12-13.
- Rika and Poppy meet you near Alfornada Gym's door. In our game Tulip's badge is given at her court outside, so the scene waits until you come back by the door.
- (Part 2 below takes some of these.)

## F12 part 2 (12-14, paldea-2): Arven's and Grandpa's memories, the festival, Ryme's crowd, the style cards
- Rika and Poppy now walk you a few steps out from Alfornada Gym's door and stand on the path in front of it, in view while they speak.
- Arven's memory plays at the lighthouse before his battle. It is in our own words: the lab, Maschiff, a screen with the Professor's message. Maschiff is drawn from its following sheet (followers/942.png; 12-14: Sprites checked it is Maschiff - my note that it was another Pokemon was wrong).
- Grandpa's true tale is a flashback now: Ogerpon, the man of the mountain and the Loyal Three, in our own words. The man is the Kalos hiker sheet.
- The Mask Festival: three stall keepers (candy apples, masks, noodles) and eight wandering villagers at Kitakami Hall, from the festival's start till you go home to sleep. Black 2 townsfolk sheets; their places are ours. The lanterns and the festival's music (mask_festival) are still not in.
- Ryme's concert: eight fans before her stage, bouncing, from her test's end till her battle is over, and the lights-down lines as you walk up. The fans' places and sheets are ours. Scarlet's concert is a staged show with lights.
- The Teal Style Card (from Grandma, with the festival clothes) and the Indigo Style Card (from Cyrano, with the uniform) are key items now. Wearing outfits is not in our game.
- Mabosstiff in the Titan dens is 943 now (it was 942, Maschiff).
- Still to do in F12 (part 3 below takes the Starfall ending): the Ruchbah gathering and Clive's machines (what Scarlet shows there is to be checked), the dorm return, the schoolyard night (the night tint is outdoors only and the schoolyard is a room: needs region/systems), the Scarlet Book (where Scarlet gives it is to be checked), the Booster Energy (needs Protosynthesis and Quark Drive in battle first), Station 4, Grandma's house (no room in the file), the shrine breaking, the Journal markers.

## F12 part 3 (12-14, paldea-2): fixes, and Starfall Street's ending as in Scarlet
- Rika and Poppy walk on together now (the scene's "concurrent"), on their own tiles either side of the path. Before, Poppy only came on after Rika's lines.
- Flashbacks: the map behind is darker (veil 150 -> 215), so its own people and name tags no longer read as part of the memory.
- The Journal card after Tulip says Glaseado Gym, which is right (the eighth Gym); checked from part 11's and part 15's saves.
- Starfall Street's ending follows Bulbapedia's Penny and Clavell pages; the words are our own:
  - Clive at the Academy's doors (Clive's own sheet) only sends you to the schoolyard after dark. Before, he unmasked there and battled you, saying he was Cassiopeia, which Scarlet never does.
  - Penny asks Clive to record her battle for the bosses.
  - After her battle: her memory of the last call before she left for Galar (a flashback), then Clive unmasks as Director Clavell, then the five squad bosses walk out to her ("Hasta la vistar, Cassiopeia! And hello, Penny!"), and Clavell makes them run the Star Training Centers.
  - Clavell's battle (Serebii's three teams, unchanged) is in his office now, then Penny owns up to hacking the LP. Scarlet's first Clavell battle is at the Academy, after Penny's.
  - The bosses' and Clive's places in the schoolyard are ours. (The schoolyard at night: closed in batch 6, below.)
  - Penny's later call and the school stairs: played since the F12 fixes below.
- "The Ruchbah gathering" in the F plan was most likely this gathering of the bosses (no Ruchbah-only scene is listed on Bulbapedia). "Clive's machines" (the base's drink machines) were built in batch 8.

## F12 fixes (12-14, paldea-2, from 12. Paldea's look at part 3's pictures)
- Clive at the doors: walking up to them (rows 61-66 under him) you are stopped two tiles below him, a free tile between, and he speaks from there. Before, you talked to him from the tile under him and covered all but his hair. Talking to him from the side still works.
- The reveal: the picture already drew Clavell's own sheet (white hair) at "pulls off his wig and glasses"; the brown-haired one with glasses is Clive's. Unchanged; new pictures attached to the tip.
- Name tags (and the Journal marker) are not drawn on the map behind a flashback (walk_town no_tags, set by story_scene while it draws the backdrop). Darkness and weather still are.
- Penny's call and the school stairs, as in Scarlet (Bulbapedia's Penny page; the words our own): after the office, the next time you're on the Academy's grounds outside she calls to meet at the bottom of the school stairs. Walking down to her (rows 102-110) you stop two tiles under her; she tells how "Hasta la vistar" began, says it, and runs up the stairs. TM169 is still ours: she leaves it on the step (Scarlet gives nothing there).
  - The call plays when you arrive on the Academy's grounds (an "enter" scene), not only by the front door: coming back by flying there plays it too.
  - She no longer stands at the stairs after Starfall Street ("See you around" is gone: she runs off, as in Scarlet).

## F12 batch 4 (12-14, paldea-2): the rest of F12's list, as in Scarlet
- Closed, already done in part 3:
  - "The Ruchbah gathering": the five bosses walking out to Penny in the schoolyard. Bulbapedia lists no Ruchbah-only scene.
  - "Clive's machines": the base's drink machines, built in batch 8.
- Closed, nothing to build: Grandma's house. Bulbapedia's Mossui Town page says Kieran and Carmine's house "cannot be explored" in Scarlet. Its scenes stay at the door (the festival clothes, Grandpa's tale).
- The dorm returns (IGN's Victory Road and Starfall Street ends):
  - After Nemona's battle in Mesagoza's plaza you walk back to the Academy together and land in your dorm room (paldea_nemona_dorm). Nemona's last line now says "back to the Academy".
  - After the bosses' gathering you're back in your dorm room, and the Director's call sends you to his office (paldea_star_dorm).
  - Both are told in a line and land you by the bed; the walk back isn't shown.
- The Scarlet Book (Violet Book) is a key item (Bulbapedia's Scarlet Book page):
  - Arven gives it at Station No. 2's lock.
  - It goes into the time machine at the pedestal (taken from the Bag).
  - (Built in batch 5: the second copy from the Professor, and the Entrance Hall shelf.)
- Station No. 4 (IGN: through the underground, and wrecked, so nothing guards it):
  - Coming up to its door in the Depths, the four of you see it wrecked (a scene: pd_zero_st4_seen). The Journal has a step for it.
  - The station looks like the others: no wrecked model. **Done 12-15 (sign-off 10).** Scarlet's wrecked exterior (objects_un_a_w23base02) and room were already in; nothing to build.
  - (Built in batch 5: the warp panels and journals.)
- The Loyal Three Monument breaking (Bulbapedia's Loyalty Plaza page; the words our own):
  - After Kieran's battle, he strikes the fencepost (a purple mist) and hands back the mask before running home.
  - The monument rumbles, the screen shakes, a pillar of purple light, and the Loyal Three stand on its stones.
  - Carmine runs up, and they race off east towards Kitakami Hall.
  - (Batch 5: the monument placed from the file, its rubble drawn, and its repair built.)
- Still on the list:
  - (Booster Energy: closed in batch 6.)
  - (Closed in batch 6, below.) The schoolyard at night, as it was: night_tint draws outdoors only (tint_for returns None in a room) and game_clock.py has no part-of-day rules in this base yet. Asked of region/systems: a rule that can name rooms.

## F12 batch 5 (12-14, paldea-2): the rest of F12, as in Scarlet
- The Loyal Three Monument (12. Paldea's look at batch 4's pictures: the camera faced a bare cliff):
  - Placed from Scarlet's file now: the monument is the plaza's own model (objects_un_dlc1_slplaza01, at 938.4, -593.5 m), and Kieran and Carmine stand where the file puts them. The old spot came from the orienteering signpost, 40 tiles west.
  - The monument is drawn whole, as rubble after the Loyal Three wake, and whole again once rebuilt. These are three bars with the model's parts: assets/3d/unova/prop_sv_loyal_monument.npz (parts 0-5) and prop_sv_loyal_rubble.npz (parts 6-10), made by monument_props.py in the scratchpad from the file's model.
  - Broken in the scene itself, when the ground shakes (a cast "set_flag": pd_kt_monument_broken; a small addition to src/dungeon/npc.py).
  - The repair (Bulbapedia's Caretaker and Loyalty Plaza pages): once Ogerpon is caught, the caretaker at Kitakami Hall runs the "We Love Loyalty Plaza" drive. You give $10,000 or $100,000 at a time, with a Pretty Feather per $10,000. At $1,000,000 it is rebuilt, and the caretaker waits at the plaza to show you (src/world/kitakami_drive.py).
  - To verify: Scarlet's Hurray! emote and the Flashy Festival Jinbei aren't given (no emotes or clothes here); the caretaker just says "Hurray!". The pillar of light is told in a line.
  - To verify: Mochi Mayhem's scenes at the plaza still use the old signpost spot (M_PLAZA = K_SIGN_1), 40 tiles west of the monument.
- Nemona in the dorm (12. Paldea's look): after Victory Road she's in your room at the door for her lines ("rivals for real"), then leaves; you flop onto the bed.
- Area Zero's research stations (Bulbapedia's Area Zero and "Area Zero journals" pages; the journals' words our own, shortened):
  - Each station's warp panel (the hex pad in the middle of the floor): to the Zero Gate, or to any station whose lock you've opened. You land on the pad's south side. travel_choices' "land_floor" may now name a room (common.py and dungeon.py: a room becomes a floor of a route map).
  - Two journals on each station's desk, either side of the terminal: the Professor's diary. Stations 3 and 4 differ by version (Koraidon or Miraidon; "that man" or "that woman").
  - To verify: the Zero Lab's own note (the Poke Ball lock system) isn't placed. Station No. 4 still has no wrecked model.
- The second book copies (Bulbapedia's Scarlet Book page):
  - Briar's book is a key item now (BRIARS_BOOK), given in Classroom 1-4.
  - The AI Professor waits by the big pool in the lower Underdepths, trades you the second Scarlet Book (Violet Book) for Briar's book, and stays to read it.
  - With it in your Bag, Arven in the Cafeteria has a short talk about it. Bulbapedia says only "at Naranja Academy"; the Cafeteria is our pick, where he first meets you.
  - The Entrance Hall's copy is on the shelf just right of the front doors: its pages are Bulbapedia's chapters, shortened and in our own words.
  - To verify: the Professor's spot (open floor on the big pool's east shore, near the way to the crystal chamber) is ours. Scarlet's Crystal Pool is a cave lake; check its picture.
- F12 is then complete, apart from the two Systems waits below (both still on the list: Booster Energy, and the schoolyard at night).

## F12 batch 6 (12-14, paldea-2): the Zero Gate's warp, Booster Energy, picture polish
- The Zero Gate has its own warp panel (just north of where the stations' panels set you down): to any station you've unlocked, as in Scarlet. walk:paldea passes (the Depths and the Lower Field had no way back to West Province).
- Booster Energy: closed. Systems 2 made the item and Protosynthesis / Quark Drive in battle (main cc73e0230). Now one lies on the Zero Lab hall's floor as an item ball (the hall's east side is our pick), and a wild Paradox Pokemon holds it 5% of the time (src/pokemon/wild_items.py PARADOX: 984-995, 1005, 1006, 1009, 1010, 1020-1023; those species had no list of their own).
- The Loyal Three Monument's statues: Scarlet's model has them - three small stone figures (about 0.6 m) set within its red-framed shrine, whose dark stone face fills the front. From our camera they don't show (we checked: without the shrine's curtain the picture is the same). The props now use the full-detail model, without its untextured shadow parts. To verify against Scarlet: whether the statues should be seen from the plaza. (12-15: they do show from the west, its front; the scenes are played there now.)
- The Loyal Three stand spread across the rubble, side to side (they were in a north-south line, one behind another from the camera), facing you.
- The stations' terminal, bed, journals and warp panels, and the Zero Gate's panel, draw nothing now ("none": a route map's room). A stand-in person was standing on each. The yellow tag over the station's pad is the Journal's route guide: the current mission's way to West Province now goes by the warp.
- The schoolyard at night: closed. Clive's "after dark" sets pd_star_night; the Academy, Mesagoza and the schoolyard (a room, main 8018a28c7's room tint) draw at night till the gathering ends and you wake in your dorm (assets/data/night_tint.json). Other Academy rooms stay lit. Part 17 checks both ends.

## Hyper Training (12-14, paldea-2; Jordan's rule via the hub: Bottle Caps only through a Hyper Training vendor)
- Montenevera's Hyper Trainer: Bulbapedia's "next to the Pokemon Center, a man with an Abomasnow" (Exp. Candy M x2 on the snow heap near him). Placed on the file's own pair, tr0860_hunkm (39,23) and the Pokemon at his side (39,22), north-east of the Center's counters. {"world": "hyper_training", "region": "PALDEA"}, Lv. 50. Ours: the Hiker sheet for him and Abomasnow's line. Part 9 checks the Bag does nothing and a Lv. 50 trades a cap for a 31.

## Gaps G1 (12-14, paldea-2): the mainland species with no wild source
- Why they were missing: the pools took Scarlet's biome-wide rows only on the biome numbers we had named, inside a -2..+1 level band. Squawkabilly, Igglybuff, Klefki (biome 3), Drowzee, Tinkatink (21) and Cetitan (6) are on unnamed biomes; Rellor and Larvesta sat above the desert's band.
- Fixed from Bulbapedia's saved area pages, at each page's weight (dev/builders/paldea_missing_wild.py): Igglybuff and Drowzee in South One/Two (Drowzee also Three); Tinkatink in South Two-Five, West One, East Two; Squawkabilly in South Three and East One-Three; Rellor and Larvesta in the desert; Klefki at Glaseado and South Six; Cetitan at Casseroya, North One and North Three.
- Ours: Squawkabilly's four plumages are one species (no plumage forms in our game; their weights added, 50). Spiritomb has no wild row in Scarlet, only fixed Lv 49 spawns; here it's a weight-1 row in Glaseado, Casseroya, North One and Socarrat Trail. Igglybuff's Pokemon League rows aren't used (no wild pool there).

## Gaps G2 (12-14, paldea-2): the dex rewards (Bulbapedia's Jacq, Diploma and Glimmering Charm pages)
- Jacq in the Homeroom checks your Paldea Pokedex (its 400): 30 caught - TM057 (False Swipe), 100 - 20 Ultra Balls, 200 - 20 Quick Balls, 400 - the Shiny Charm and the Paldea diploma. src/world/paldea_dex.py.
- Jacq on Reveler's Road, the whole Kitakami Pokedex (200): its diploma and the Glimmering Charm. Cyrano by Blueberry's front doors, the Blueberry Pokedex but Walking Wake, Iron Leaves and Pecharunt: its diploma. (The gap list had the Glimmering Charm with Blueberry; Bulbapedia gives it for Kitakami.)
- The Glimmering Charm: a beaten raid's extra Tera Shards of its type, 3-6 stars: 2 / 5 / 10 / 12 (src/world/paldea_raids.py GLIMMER).
- The Pokedex screen: Kitakami's and Blueberry's dexes are tabs of their own after Paldea's, once you've been (src/states/systems/pokedex.py SUB_DEXES, shared). The Paldea tab still lists all three in a row (Jordan's 8a, as Kalos).
- Ours: Scarlet gives 3 TM057s; ours is one (TMs are reusable here). Scarlet's Clavell gives the Paldea diploma in the Biology Lab, which we don't have, so Jacq gives it for him. The diplomas are key items (Scarlet shows them in the Pokedex).

## Gaps G3 (12-14, paldea-2): the quick fixes
- Ruin stakes: each stake says how many of its colour are left (src/world/paldea_stakes.py); the last one's scene adds "Its seal is glowing now". Ours: a line, not Scarlet's glowing seal model.
- Flight: Scarlet's Flying Taxi from your first day at the Academy (pd_homeroom, in Mesagoza), story.py sync_badges; the legend still learns to fly at the 4th badge. (Shared file: story.py.)
- Roaming Gimmighoul: 1-3 coins each, once a day by the real clock, one by each mainland town's Center (12 towns; no Center machine in Cabo Poco / Los Platos / Mesagoza Plaza). Ours: Scarlet's wander every town and sight (the Ten Sights get two each); ours stand still and come back the next day. The chests still hold 65 (not Scarlet's 50), to keep the evolution in reach.
- Tera Orb: empties when used, charged by any heal (a Center, a whiteout) or touching a Tera crystal. Terapagos's fight keeps its own charge. Tera Shards: 50 to change a Tera Type, only at the chef in Medali's Treasure Eatery (src/world/paldea_tera_chef.py); Marts no longer sell them, and the Bag just says where the chef is. Ours: the chef uses the clerk's sprite. (Shared files: zpower.py, battle_gimmicks.py, area_transition.py heal_team, bag.py.)
- Wild Tera: 1 in 50 wild Pokemon in Paldea come out Terastallized, with any of the 18 types, kept if caught (zpower.wild_tera, called from variants.for_new). Ours: the rate; Scarlet's fixed Tera spawns are not placed. (Shared file: variants.py.)
- Chic Kebab: the seven carts Scarlet's file places (objects_un_skewers_cart01): Mesagoza, two in Levincia, Zapapico, Montenevera, Cascarrafa and Medali. Bulbapedia's two dishes and prices (Pinchitos 1,200, Grilled Rice Balls 950), each with its first Meal Power in our simple system. Not placed: Artazon's (south-east of the pool) and Mesagoza's second, which the file read doesn't place.
- Lighthouses: checked against the file. Porto Marinada's top holds a Moon Stone and TM163, Levincia's TM034, all already on our maps as item balls; the north coast's (by Glaseado) holds nothing. Poco Path's is the one with a door, and ours can be entered; Scarlet's other three are climbed outside.

## Gaps G4 (12-14, paldea-2): Perrin's Terarium tip and the post-game rematches (Bulbapedia's character pages)
- Perrin in the Terarium's Central Plaza after the Blueberry League. At 200 in the Blueberry Pokedex she shows photos of the version's two Indigo Disk Paradox Pokemon (Gouging Fire + Raging Bolt / Iron Boulder + Iron Crown); their spots by the Zero Lab (and the other version's Strange Tera Crystals) open on pd_bb_perrin, not the BB title as before. Show her both: a Sport Ball. Ours: Perrin's spot (Scarlet doesn't pin her to one), and her photos are lines, not pictures.
- BB Elite Four (Lacey, Drayton, Crispin, Amarys): once a day in the League Club Room after Terapagos (pd_ud_done), their Elite Four teams, as Bulbapedia says. Carmine and Kieran there after Mochi Mayhem, once a day: Kieran's team is the Champion's at Lv 85-87; Carmine's six (Lv 82-83) are from Bulbapedia's page (not in the file's table we read). Scarlet has them drop in "sometimes"; ours are always there. Kieran at the front desk now steps away after Mochi Mayhem.
- Team Star's bosses: once a day at their own bases after Penny, Bulbapedia's rematch teams (five at Lv 65, the ace at 66, no Starmobile or Tera).
- Nemona, Arven and Penny: already once-a-day special coaches in the Club Room (their su2_bukatu teams), so nothing new.

## Gaps G5 (12-14, paldea-2): Porto Marinada's auctions, the Blueberry Cafeteria, Blueberry Quest difficulties (Bulbapedia)
- Auctions (src/world/paldea_auction.py): after Kofu's Gym Test, three auctioneers each sell one lot a day, as Bulbapedia's "Porto Marinada Market" describes: its tables, bundle discounts, opening bids, bidding, and the eight regulars' budgets. Ours, to verify:
  - Left out of the lots: items we don't have yet (sandwich fillings; Cracked / Chipped Pot) and Bottle Caps (they come only from Hyper Training's vendors).
  - Venue 4 (legend items) and Atticus's clothing emporium aren't built.
  - The "expensive" line (base price $10,000 or more) is our own guess; Bulbapedia doesn't give it.
  - The auctioneers' spots are ours: venue 1 where the story's stall was, venues 2 and 3 either side.
  - You can only bid what you have (Scarlet's auctioneer holds the lot until you can pay).
- Blueberry Cafeteria: Bulbapedia's four dishes at their BP prices. Each gives the first of its Meal Powers that we have; Pizza's and Shake's powers aren't ours, so Pizza gives Encounter Power: Normal and Shake gives Catching Power. Naranja's cafeteria still doesn't sell food, as in Scarlet.
- Blueberry Quests:
  - Three difficulties: Cyrano calls at 15 quests done (Scarlet's number) and at 40 (our number; Bulbapedia only says "later").
  - A kind's bigger goals are its harder quests.
  - Every 10 done queues a bonus quest (3 at most). Bonus quests are ours: hatch an Egg, win a Tera Raid, catch 15, beat 8 trainers, paying 1,300-1,500 BP.
  - Swaps cost 100 BP, or 500 for the bonus quest: Scarlet's 10 and 50, times ten because our quests pay about ten times more.
  - Team quests are co-op only (Union Circle) and aren't built.
- The gap's "Bronze to Black ranks" aren't in Scarlet (Bulbapedia lists none), so we built Scarlet's difficulties instead.

## Gaps G13 (12-15, paldea-2): the Fezandipiti sighting
- From Scarlet's file (sdc01_3gods_c_before, sdc01_3gods_c): where you stand, where it hangs (327 m up), its 3.75 times size, its call, and the fight outside the cave's low mouth.
- Ours: the camera, the way it flies (straight to the cave's high mouth), the line telling you to follow, and Carmine's words.
- Chilling Waterhead's high and low mouths are joined by hand: our cut has no floor for 3-6 tiles in each.
- The fight stands at (486, 158); the file's (491, 158) is across the seam, in Fellhorn Gorge.
- Okidogi and Munkidori stand at the file's 3 and 4.5 times size too; their spots are still ours, not the file's.

## Gaps G12 (12-15, paldea-2): told-in-lines scenes played on the 3D maps (2D sprites walking)
- Now played (the people's words kept; the staging is ours):
  - Kitakami's bus stop: Briar counts heads and a carsick classmate sits down (a Naranja student sheet).
  - The masked child's chase at Kitakami Hall: it runs, stops and runs again, leaves the mask behind, and Carmine comes over.
  - Cyrano meets you at the Terarium's escalators and walks you into the Central Plaza.
  - The League Club's vote in the Cafeteria: the Elite Four round the table, Kieran walks in, Carmine.
  - Station 4: your three friends come up behind you.
  - The Great Crater: Briar, Carmine and Kieran come down behind you to the Zero Lab's door.
  - The Area Zero landing: Arven, Nemona and Penny come off the lift.
  - Each station's terminal: a friend walks over before you press it.
- The Professor still speaks only as a voice (over the radio), as in Scarlet; no picture of the Professor before the Zero Lab.
- The Fezandipiti sighting is played since G13. Pecharunt's finale was already a cast scene.
- The spots the people come from and stand at are ours.

## Gaps G11 (12-15, paldea-2): Synchro Machine, camera, League Card, group quests
- Synchro Machine (src/world/paldea_synchro.py): Synclaire in the Central Plaza gives it after Terapagos (Bulbapedia: after her trial test, post-Indigo Disk). Used from the Bag in the Terarium, you walk as your lead Pokemon (its follower sheet) with nobody behind you; leaving the Terarium ends it. Ours, to verify:
  - Synclaire's sheet is a Blueberry student stand-in, and her spot is ours.
  - Not built: synced Auto Battles, flight/gliding, swimming, the ball, sprinting. Synced, you battle as ever. **Done 12-15 (sign-off 8), but for the ball to push.**
  - Engine hooks (shared files): dungeon.py `_player_img` and `follower`, walk_town.py `follower`, bag.py.
- Rotom Phone (src/world/paldea_phone.py): a Key Item from your first day at the Academy, given with the Flying Taxi (story.py).
  - Camera: you and a Pokemon over the map where you stand, using the Photo Club's composer with the live view as the backdrop. Scarlet's free camera, stickers and filters aren't built.
  - League Card: pick a background colour, frame, title and photo (your last photo or your trainer). The save screen's Trainer Card wears it in Paldea (trainer_card.py).
  - Titles are ours, from story milestones; Scarlet's come from Title Power meals, which we don't have. The colour and frame lists are ours.
- (Done, G14 12-15: Perrin's photo survey - see the G14 section.)
- Union Circle: Tera Raids won with co-op friends count as group quests (feats "group_quests"), and every 3 bring one of Snacksworth's group-only treats sooner (Rayquaza, Kyurem, Necrozma). Unverified: whether co-op guests can join a Paldea Tera Raid at all (coop/raid.py is Galar's Max Raids). If they can't, nothing counts yet; solo players still get these treats once the rest are out, as before. Group BBQ quests themselves aren't built.

## Gaps G10 (12-15, paldea-2): Item Printer, 7-star raids
- Item Printer (src/world/paldea_printer.py): Reese in the League Club Room. You give 200 BP to install it; each job costs BP (5/4/3/3 by tier) plus TM Materials worth 100%. Materials are picked automatically, never Gimmighoul Coins. Jobs run 1, 5 or 10 at a time. Upgrades: Great 200 BP + 25 jobs (2x Item Bonus), Ultra 500 BP + 75 jobs (Poke Ball Lotto), Master 1000 BP + 175 jobs + Terapagos (Stellar Tera Shards). Each job has a 2% chance to start a 10-job bonus. Scarlet's own table and material rates (Bulbapedia); the Great and Ultra rates are the Poke Ball rate x1.2 and x1.5, which matches Bulbapedia's columns. Ours, to verify:
  - Reese's sheet and spot are a stand-in; there's no printer model on the map.
  - The tier names (Poke Ball and so on) are text only.
  - No Bottle Caps: vendors only.
  - The Master tier's "several of one item per job" isn't built.
  - The printing animation is a text line.
- 7-star raids (src/world/paldea_seven.py): one "Black Tera Crystal" beside Mesagoza West's Pokemon Center after you become Champion, one raid a day. It brings this week's boss, a new one each Monday, cycling the 43 distinct Unrivaled bosses from Bulbapedia's Poke Portal News 2022-25 (repeats dropped). Lv 100, with Bulbapedia's own Tera Type, moves, part-way acts, nature, ability and HP multiplier (over 100 here, so x25-60 becomes x8-20). Each species and Tera Type can be caught once per save; caught, it is Lv 100 and wears the Mightiest Mark ("the Unrivaled"). Rewards: Bulbapedia's fixed Everyone + Host ones, plus the first-time TM and Ability Patch. Ours, to verify:
  - The crystal's spot, the weekly cycle and the daily limit.
  - 6 more turns than other raids.
  - The shield values are a 6-star's.
  - The stat-vitamin rewards for some bosses (Bulbapedia lists them; the rest default to Protein).
  - No random drops.
  - The Mightiest Mark is kept as a ribbon key (MIGHTIEST_MARK) so Galar's 44-mark list stays the same; index 101 isn't used.
  - The Mewtwo event's Mew and its other special rewards aren't built.
  - Shared engine edits: route_encounters.py (roll_raid, action_max_raid), battle.py (the catch), dungeon.py (the crystal's preview form), contest.py and galar_marks.py (the mark's name and title).
  - A caught Hisuian 7-star boss keeps its Scarlet ability (Hisuian Typhlosion's Frisk) only until a reload: our species data gives Hisuian forms their base species' abilities, and ability_override isn't saved. Fixing that means species data for Hisuian forms (found 12-15, not a Paldea change).

## Gaps G6 (12-15, paldea-2): the Academy's classes (Serebii's Academy Classes page, the teachers' Quotes pages on Bulbapedia)
- Classes (src/world/paldea_classes.py): sign up at the Entrance Hall's front desk (from your first day; the Ace Tournament is on the same desk once you're Champion). You go to your seat in the Homeroom, the teacher walks to the front, and the lesson or exam runs. There are 7 subjects with 6 lessons each, a 5-question midterm after lesson 3 and a final after lesson 6. 3 right passes a midterm, 4 a final. Rewards: 5 Exp. Candy S per midterm, 5 Exp. Candy M per final, 5 Exp. Candy L once all are cleared.
  - Every class is held in the one Homeroom (Scarlet uses other classrooms: a_sch_class1d / class2g); no classmates are shown.
  - The lesson talk is ours: one line per lesson, retelling its topic. Each lesson's question follows Scarlet's where Bulbapedia has it (Tyme, Saguaro, Salvatore's first lesson); the rest are built from the exam topics.
  - Ms. Tyme's Math adds a worked sum of our own to each lesson (the maths game's part).
  - The questions that need the Switch are reworded: Biology's "which button lets your Pokemon out" and Languages' two "listen to Pikachu's cry" questions.
  - Which badge count opens which lesson is ours (lessons 1-2 at once; 3 at 1 badge; then 3, 4 and 5).
  - A failed exam can be taken again straight away; Scarlet's own retry rule isn't checked.
  - No class attendance count, and no Pokemon in the classroom.
  - The teachers' own stories (Befriending Teachers) are G7.
- Shared engine edits: none. Map: paldea.py's front desk (now the classes' desk, with the Ace Tournament on it) and 7 Homeroom class scenes; Jacq is hidden while a class is on.

## Gaps G7 (12-15, paldea-2): the teachers' own stories and four new Academy rooms (Bulbapedia's teachers' Quotes pages; Serebii's Befriending Teachers)
- Rooms from Scarlet's file, reached by the Academy's map: the Infirmary (a_sch_office03), the Art Room (a_sch_room02), the Home Ec Room (a_sch_room01) and the Biology Lab (a_sch_room03).
  - The gap note asked for a Library; Scarlet's file has no library room, so it's left out.
  - The Staff Room is still the Director's Office's lower half (office01). a_sch_office02 isn't used.
- Stories (src/world/paldea_teachers.py): Tyme, Raifort, Salvatore, Hassel, Saguaro and Dendra each have 4-5 steps. Each step is in the room and after the class count Bulbapedia gives, and each story ends in Serebii's reward: 50 Rock Tera Shards, TM140 once all four treasures of ruin are caught, Galarian Meowth, 50 Dragon Tera Shards, a Slowpoke Cup for a Herba Mystica, and 10 Protein. Miriam's 4 steps go by Gym badges (0/3/5/7, ours) and end in 10 Max Revives; she heals your team whenever you talk to her.
  - The words are ours and short; most choices in the conversations are left out, keeping one question each for Tyme, Raifort and Salvatore.
  - Tyme's shy student is told in a line, not shown walking on.
  - Hassel's Dragon Tamer relative is told in a line, not shown.
  - Saguaro asks for any Herba Mystica: we have one kind, not Scarlet's Sweet one.
  - The Slowpoke Cup is a new item that does nothing yet (picnics are G8).
  - Dendra's first-step snack is 2 Potions (ours).
  - The Galarian Meowth's level is the area's wild level.
  - No battles: the teachers don't battle in these stories in Scarlet (the gap note's "one battle" isn't canon); they battle in the Ace Tournament.
  - (Closed, G14 12-15: Scarlet has no teachers' get-together; Jordan chose Director Clavell's own four talks instead.)
- Shared files: items.py (the Slowpoke Cup's text); kanto_handoff paldea_import.py (the four rooms). Checks: paldea_story_2 now counts 11 rooms.

## Gaps G8 (12-15, paldea-2): picnics and Eggs
- Picnic (src/world/paldea_picnic.py): a PICNIC button on 66 field maps (a_w / a_r / Kitakami a_su zones), not in towns, Team Star bases or the League. Scarlet's own table (pi_tabel01 + cloth), two chairs and basket (kanto_handoff paldea_rom_tools/picnic_props.py) stand two tiles ahead of you on the 3D map, with your team's walking sprites around them. The team is healed as it comes out. Menu: PLAY (ball game: friendship +1, affection +2, once per picnic), WASH (one Pokemon: friendship +1, affection +3, once each), BASKET, PACK UP.
  - No tent: its model isn't under any name found in the file.
  - The props are drawn at 1 m per tile, about twice true size, to match our people (1.5 tiles = 3 m tall).
  - Your team stands still; they don't wander or play in 3D.
  - The ball game and the wash are lines, not minigames.
  - No sandwiches yet: G9.
- Eggs: two Pokemon in your team that could breed (breeding.py's rules, Ditto too) leave Eggs in the basket. One roll every 30 s while you picnic, 50% chance (75% with the Oval Charm), 10 at most. Taking them fills your team, then the PC. Scarlet's real rate depends on Egg Power and isn't matched.
  - Eggs left in the basket when you pack up are lost.
- Eggs hatch as you walk in Paldea: 40 steps count as one of breeding.py's trips (30 trips to hatch, Flame Body doubles), on top of the trips between areas. This is our rate, not Scarlet's step counts.
- Shared engine edits: walk_town.py (the PICNIC button, the props and team sprites, the walking-hatch hook); no other region is affected (the button needs a map marked "picnic"; hatching by steps is Paldea only).

## Gaps G9 (12-15, paldea-2): sandwiches, Meal Powers, Herba Mystica
- Sandwich making (src/world/paldea_sandwich.py, data assets/data/paldea_sandwich.json): SANDWICH on the picnic menu. Choose fillings (up to 6), then condiments (up to 4, Herba Mystica included). The game shows the three powers, then MAKE IT. Scarlet's own sandwich model then sits on the picnic table. The powers last 500 steps, like a meal.
  - Ingredient values (flavour, power, type) and prices are Bulbapedia's.
  - The rules are Bulbapedia's: top-two flavour bonus, top three powers and types paired A-A / B-C / C-B, levels at 100/180 and 2,000/500, Sparkling only with 2 Herba Mystica.
  - OURS: the pieces each filling lays down (most 3; Hamburger, Rice, Noodles, Potato Salad, Fried Fillet, Potato Tortilla 1; Tofu, Basil 4). Scarlet's creative-mode counts aren't checked.
  - OURS: a single flavour's bonus (its first table row).
  - OURS: two Herba Mystica make all three powers Lv. 3.
  - It's menus, not Scarlet's 3D building minigame. No recipe list. No sandwich bread choice or failing pieces.
- Meal Powers (src/world/meals.py): each power has a level and a type. A shop dish is still one power for every type.
  - Encounter: in Paldea's tall grass too (it only worked on dungeon maps before). 50/75/100% chance to redraw for its type.
  - Catching: x1.1/1.25/2. Exp.: x1.1/1.3/1.5, for the beaten Pokemon's type.
  - Egg: picnic basket rolls 2x/3x/4x as often; walking hatch x1.25/1.5/2.
  - Item Drop: 25/50/100% chance of one more material.
  - Raid: 1-3 more lottery draws when the boss is that type.
  - Humungo/Teensy: Scarlet's size ranges for a catch of that type.
  - Sparkling: 1-3 more shiny rolls at the base odds when a wild battle starts.
  - Title: 1-3 more mark rolls, so wild Pokemon in Paldea can carry Galar's marks (only with Title Power going).
- Herba Mystica: five flavours as items.
  - Arven shares each Titan's herb once as you walk after the Titan: Klawf Sweet, Bombirdier Bitter, Orthworm Salty, Great Tusk/Iron Treads Sour, Dondozo Spicy. In Scarlet he keeps them all (Jordan's pick).
  - 5-7 star raids: 15% a draw, 1-2 draws (ours).
  - Ogre Oustin' Hard: 25% a prize session for one (ours). The Blueberry coaches give 3 each on the first win: Katy Sweet, Tyme Bitter, Larry Salty, Saguaro Sour, Kofu Spicy (Bulbapedia).
  - Saguaro's cup takes any flavour (the old HERBA_MYSTICA item still counts).
- Shops: Sure Cans (11) and Aquiesta (35) sell their Bulbapedia shelves. Every Artisan Bakery room now also has an ingredient counter and a Deli Cioso counter (Deli Cioso's own doors aren't in the file's shop list; Scarlet puts one beside the bakery in most towns).
  - Peachy's in Mossui doesn't sell (her stand is story-only). Her goods are all sold elsewhere.
  - The badge gates on the shelves aren't known (Bulbapedia: incomplete), so everything is on sale from the start.
- Picnic Items case in the Bag holds every ingredient.
- NOT DONE: the ingredients' Bag icons. Bulbapedia has Scarlet's own 58 ("Bag X SV Sprite.png"), but they can only be fetched through the browser, a costly copy, so they're left for a later batch. The Bag shows them without an icon.
- NOT DONE: Scarlet's premade dishes at our restaurants still give our old single powers (not Scarlet's sets of three).
- Shared engine edits: meals.py (powers with levels/types; the old one-power dishes unchanged), catching.py and battle.py and wild_walkup.py (the target's/foe's type passed), battle.py WildBattleState (Sparkling rolls), galar_marks.py (Title rolls outside Galar), route_catch.py (size), walk_town.py (grass Encounter Power, the herb line), items.py and cases.py (Picnic Items), paldea_lp.py, paldea_raids.py.

## Sign-off pass (12-15, region-paldea)
Every line above was sorted against main 0b53e902d; the sorted list and Jordan's questions are in the hub's notes, PALDEA_SIGNOFF_12-15.md. Nothing is signed off as skipped until Jordan answers.
- Built in this pass, so closed above:
  - Restaurants: Scarlet's menus, prices and three powers a dish in thirteen kinds of shop, and the Blueberry Cafeteria's. The powers are read out first, then EAT or BACK TO THE MENU. Bakery, deli and patisserie dishes are still ours, with one power.
  - Mochi Mayhem's plaza scenes, at the Loyal Three Monument.
  - The Masterpiece Teacup, the Terarium's Sweets, Vinegar, the five pinch Berries (hidden items and raids).
  - The three balls of materials (src/world/paldea_others.py "material").
  - Auctions: pots and five sandwich fillings. Their place in the tables and the fillings' prices: check against Scarlet.
  - Lycanroc by day and night in five areas (dev/builders/paldea_lycanroc_night.py).
  - Music for Cortondo, the Crystal Pool and the Festival of Masks (music.json "zones"; the rectangles are ours).
  - Mind's Eye against raised evasion.
  - The Zero Lab's Ball lock note. The words and the desk are ours.
- (Done, G14 12-15: Perrin's photo survey, Clavell's talks in place of a get-together, the last three dens.)
- Built 12-15: walked towns, routes and caves show the meal going, its steps left and each power under the small map (meals.draw_corner; checked in paldea_meals).

## Gap G14 (12-15, paldea-2): Perrin's photo survey, three Titan dens, Director Clavell's talks
- Salandit: Scarlet puts three families in caves under the Timeless Woods, which our map has no floor for. One stands on the ground right above its cave; the other two (npc_kuma_fieldwork_poke_002a, 002c) are left out.
- The shy Pokemon run at 3 tiles (6 m), a clear photo needs 8-13 tiles by the Pokemon's size, and Duskull show 5 seconds in 8: our numbers, Scarlet's are in its scripts.
- Photos are taken with a PHOTO button, aimed for you at the nearest Pokemon you face; Scarlet's free camera isn't built. Ending the survey early keeps your photos (Scarlet's rule not checked).
- Two Pokemon in one photo (Scarlet has a line for Volbeat with Illumise) count one at a time.
- Perrin's search for the Beast is one walk north from her camp: you go alone and she catches up at its spot; in Scarlet you walk there together after another wait in the tent.
- The den doors stand in front of the file's mouths; the Asado Desert and Casseroya ones face north, away from the usual camera, so each den has a name tag.
- The sandwich in each den is told in lines, as in the first two dens: Arven's cooking isn't animated.
- Clavell's second and third talks start after two and four of Team Star's bosses (Gamer Journalist's guide: every couple of bosses); Scarlet's own triggers not read from the file.
- Skwovet's photo is half hidden by a branch at Scarlet's own spot; the other 14 kinds frame well.

## Sign-off 10 (12-15): place details
- The exporter skipped models placed as bare templates. kanto_handoff/paldea_rom_tools/overlay.py adds them to the maps' scenes without re-exporting the maps (later hand fixes stay), and shuts the open tiles they stand on.
- New on the maps: Kitakami Hall's lanterns, stalls and arches; Porto Marinada's market hall; Montenevera's stage; Medali's Treasure Eatery; Mossui's shop and pond; West Province (Area One)'s windmills and waterwheels; fountains, town boards and torches; the Terarium's TM machines; the barricades by Navi.
- The market hall's deck (1.5 m up) and the stage (1.25 m up) have their own floor heights: people stand on them.
- The four shrine rooms: Scarlet has no room behind the doors. Ours is the Titans' den cave shell with the shrine's own vault, its sealed door rolled aside.
- To verify: the windmills and waterwheels stand still (Scarlet's turn).
- To verify: Artazon's windmill blades and the Terarium's TM machines are only models there (the TM machines that work are the Centers').
- Not drawn: the drinking fountain and town boards that only showed from over the border of South Province Areas Two and Four.
- The festival's own music (mask_festival) still isn't in.

## Sign-off 9 (12-15): live picnics
- Your team strolls, looks about, naps, chases and kicks the ball; you walk round the table (up to 8 tiles). Face a Pokemon or tap it to pet or wash it. No wild Pokemon come while the picnic is out.
- The ball game (hit the ball as the ring closes, ten hits) and the washing game (rub suds on, rinse them off) are ours, after Scarlet's: Scarlet's ball is thrown for one Pokemon, with no score. The ball, the shower head and the suds are Scarlet's own.
- Friendship from the ball game counts once a picnic; washing once each a picnic.
- To verify: the throw's pace (1.4 s down to 0.85 s) and the hit window (0.3 s either side) for a child.
- Not built: the other picnickers you can meet, your own set-up's tablecloth and cup, choosing a ball.
## Jordan's sign-off answers (region-paldea, 12-15)
- League Points at Marts and item shops: Paldea's only; machines' sellers and selling stay money. Peachy's refuses them till the day after three offers.
- The fourth auction leaves out the Prison Bottle: there is no Hoopa Unbound form in the game. Our own price band (500-4,000 a bid step's start) is a guess.
- Atticus: Scarlet sells his suits one at a time; ours sells both at $100,000 each, on Sprites' two sheets for every character (players_ninja).
- The seven "missing" coaches: Bulbapedia has 23 special coaches, the same 23 we have. The file's other seven (Cyrano, Kieran, Carmine, Drayton, Lacey, Amarys, Crispin) are battled in our Club Room.
- The Club Room's trades, first gifts and unlocks (built 12-15: src/world/paldea_coaches.py, from Scarlet's tables by kanto_handoff coach_trades.py). Ours, to look at:
  - A visit is a day: Scarlet's coaches come two at a time for three hours or more; ours stay for good, so a day's win counts as a visit.
  - Sixteen first gifts can't be given, as nothing here wears or shows them: phone cases (Brassius, Iono, Arven, Kieran), clothes (Ryme, Clavell, Jacq, Geeta, Lacey, Drayton, Carmine), emotes (Hassel, Miriam, Amarys) and sandwich picks (Penny, Crispin). Their first win pays one of Scarlet's random rewards.
  - The random rewards are even: the file gives no odds. Traded Pokemon get our two perfect IVs at least, as every Pokemon here does.
  - Director Cyrano now waits for ten trades, as in Scarlet, not ten coaches.
- Wild Tera Pokemon: the 110 spots of Scarlet's file and the 12 Stellar crystals, back every midnight (Scarlet: half the days). The jewel breaks at 20% of its HP and no Ball can be thrown before. Scarlet also shows them glowing and puts a crystal on their head: ours show the file's Tera Type icon over the head.
- Tera Raids: one black 6-star crystal a day in each land (Paldea, Kitakami, the Terarium) after ten 4- or 5-star wins past the Ace Tournament; Jacq's phone call in our words. 7-star raids came over the internet in Scarlet: ours stay the weekly crystal.
- The mainland by version: who is whose and the weights are the file's; the places are the file's twins' and Bulbapedia's pages. Drifloon and Misdreavus come out at night only, as in Scarlet (paldea_night_only.py); by day they're met in 2-star Tera Raids and outbreaks. No other Pokemon's time of day is used. One outbreak a day is of the other version's own land Pokemon; its sea ones (Skrelp, Clauncher) come in raids.

### Found taking the sign-off pictures (12-15)
- Fixed: Mesagoza West's and East's streets and the Academy's east ground weren't drawn (white where you walk). svblockout.placed_in picks models by where they're placed, and the city's street, steps and terraces are whole-city models placed in its middle. kanto_handoff big_models.placed adds the models that reach into a map; paldea_import uses it for Mesagoza only.
- NOT done: the same gap leaves out cliffs at other maps' edges (big_models.py <NAME> lists them: Levincia 5, Cascarrafa 3). Their floors are drawn; only cliffs near the border can be missing. A re-export of the other scenes would add them.
- Fixed: a solid model in the way ("prop:") wasn't drawn on routes, only in towns: the Loyal Three Monument and Alola Route 15's sea rocks.
- Fixed before it went out: a Pokemon standing on water made its whole map work out its heights again (Casseroya: minutes). A map's "wet" list keeps the tile water.
- To look at: no falling water seen at Cascarrafa from the channel (77,69); white gaps where the sea meets South Province (Area Six); the Dreaded Den's black surroundings and flat ground; Area Zero's hard white cloud edge. Jordan has the pictures (PALDEA_LOOKS_12-15.md in the hub's notes).
### The looks tip (12-15): what is ours, to check
- The sea: Scarlet's own water pictures, moving; how deep it looks goes by the distance to the shore, not the file's depth. (The mainland's rivers and the sea's height: done in the sea-level tip below.)
- Cascarrafa's canals: you wade through them (0.45 tiles deep at most) instead of swimming: real water tiles would cut the town in five.
- Area Zero: the hard cloud sheet is now 24 see-through haze layers filling the bowl (our number), and Scarlet's far crater walls stand behind it. Faint bands can still be seen at (183,294) in the lower field.
- Leaves, grass and rails between the camera and you thin out around you (live3d.py leaf_on; Paldea, Kitakami and the Terarium only). Branches and trunks still cross the view, with you showing through.
- Tera Raid crystals draw from both versions' rows at Scarlet's own weights (you'd join the other version's raids online in Scarlet). It's how the other side's sea and Kitakami Pokemon are met; outbreaks still skip the seas.
- The haze under the horizon in Paldea's sky picture is ours (it was plain white).
- Area Zero's walked tiles with no drawn ground under them are shut (297 upper, 105 lower, 97 depths); ones that are the only way through stay.
- The Dreaded Den: only its real floor is walked now (14 tiles; the rest was the rim outside it). Its scene is the den's own model alone, drawn as a cutaway: its walls show from inside only, so the camera looks in from the south. Scarlet closes it with a black cap: ours wears the den's own rock, with a ring and floor of the same rock 16 tiles out.
- The Loyal Three Monument's scenes (it breaks, it is rebuilt) are played from its west side now, where its statues show; the spots are ours. Mochi Mayhem still gathers south of it.
- The Navi base's second way in (a bare cliff to Glaseado Mountain) is gone: the file has one gate, onto Tagtree.
- The edge cliffs: big_models' list is drawn (edge_models.py, parts 700-799) on every outdoor map; water sheets, plants, Pokemon Center machines and people's models on that list are still left out.
- Plants' cut-out leaves: put back by comparing each picture with the game's; one savanna tree at (151,150) shows leaves and no trunk.

## Gap G14 (12-15, paldea-2): Perrin's photo survey, three Titan dens, Director Clavell's talks
- Salandit: Scarlet puts three families in caves under the Timeless Woods, which our map has no floor for. One stands on the ground right above its cave; the other two (npc_kuma_fieldwork_poke_002a, 002c) are left out.
- The shy Pokemon run at 3 tiles (6 m), a clear photo needs 8-13 tiles by the Pokemon's size, and Duskull show 5 seconds in 8: our numbers, Scarlet's are in its scripts.
- Photos are taken with a PHOTO button, aimed for you at the nearest Pokemon you face; Scarlet's free camera isn't built. Ending the survey early keeps your photos (Scarlet's rule not checked).
- Two Pokemon in one photo (Scarlet has a line for Volbeat with Illumise) count one at a time.
- Perrin's search for the Beast is one walk north from her camp: you go alone and she catches up at its spot; in Scarlet you walk there together after another wait in the tent.
- The den doors stand in front of the file's mouths; the Asado Desert and Casseroya ones face north, away from the usual camera, so each den has a name tag.
- The sandwich in each den is told in lines, as in the first two dens: Arven's cooking isn't animated.
- Clavell's second and third talks start after two and four of Team Star's bosses (Gamer Journalist's guide: every couple of bosses); Scarlet's own triggers not read from the file.
- Skwovet's photo is half hidden by a branch at Scarlet's own spot; the other 14 kinds frame well.

## Sign-off 6 and 8 (12-15): Stellar, the Synchro Machine
- Stellar: Medali's chef cooks 50 Stellar Tera Shards (the crystals give 10 each; the Item Printer's Master Ball tier prints them). Ogerpon and Terapagos keep their own Tera Types. Tera Blast is 100 power then and lowers the user's Attack and Sp. Atk. The 19 Tera Shards and the Synchro Machine have Scarlet's own Bag icons.
- Synced, you do what your lead can: run (as fast as the ride's Dash), swim (a Water type, or one that knows Surf), hop low steep faces, glide (a Flying type or one that Levitates: off any steep face, and over what bars the way, 15 tiles at most). No climbing. The rule for who swims and flies, and the 15, are ours.
- Gliding and the ride's Fly never land on water with no shore or way out (the sea past the Terarium's wall; a few scraps of water on the mainland). paldea_synchro tries every glide in the Terarium: none skips a gate, none strands you.
- Synced jumps and glides off steep faces work in the four biomes and two caves since 12-15 (their lines were missing from paldea_rides.json); a face your ride climbed is in the way again while synced. After the sea-level tip's rebuild, paldea_rides.py must run again, as for every Paldea map.
- Synced battles: LET'S GO sends you at the nearest wild Pokemon you can beat, one round, then back where you stood. Touching a wild one is still a normal battle (to verify: Scarlet's synced Pokemon only auto battles).
- To verify: the Coastal Biome's far north-west corner draws sand on water tiles and sea on land tiles.

## The sea-level tip (12-15): Scarlet's own water heights on the mainland
- The sea stands at 27 m, Casseroya Lake at 49.2 m, and the rivers, lakes and falls where their own models have them (kanto_handoff/paldea_rom_tools/sea_level.py). Our coasts had been Scarlet's sea floor walked dry. Kitakami's and the Terarium's water was right already.
- Everything stays reachable with the rides. On foot, before the swimming ride, every mainland map, town door, Gym, Titan and Star base is still reached, except Casseroya's island den (the False Dragon Titan, as before). 178 optional things now need a ride: items and raid crystals on islands, stakes SW 2, SE 4, NE 4 and NW 7, Ho-Oh, Latias and Raikou, four wild Tera Pokemon, and four trainers.
- Moved off the file's own spot because it's under water or on no ground of ours (nearest dry tile): an Area Two ball, 112 m up under a pool (269,169 to 275,169); a Tagtree ball (4 tiles); Arven at the False Dragon (6 tiles); a chest on Casseroya (14 tiles); four treasure spots off Casseroya's and Glaseado's coasts; a few beach balls by 1 to 5. Lugia, Kyogre, Latias, one South Six ball and six wild Tera Pokemon float at the file's own spots.
- Ours: the river ford west of Levincia is waded (its bed is up to 1.6 m under; the only way on foot to East Two's table land). Casseroya's hanging log bridges are walked as one line of tiles. Paths up six islets that hold items.
- Cascarrafa and West Province (Area Two) meet only at a stream under the city's wall, 2.5 m deep: swum now, walked before.
- Surf tables: the file's swimmers for each area, sea or fresh by how much of each the map holds (dev/builders/paldea_surf.py). One map has one Surf table, so a map with both mixes them. By version like the seas (12-15): Skrelp and Dragalge Scarlet's, Clauncher and Clawitzer Violet's, the only split swimmers in the file; the other version's come in Tera Raids and the Version Trade.
- East Sea 2 and North Sea 1 no longer join: our hop between them (12-09) crossed the mountain border. Each is swum to from its own coast.
- A save on ground that is water now wakes on the nearest land.
- Done 12-16: the far-off cliffs with cut-off edges. The whole mainland now stands behind every outdoor map at the file's far detail, out to a hazy horizon, from any camera angle or distance (src/dungeon/far_land.py, assets/3d/paldea/far; kanto_handoff/paldea_rom_tools/far_land.py). Trees aren't in the far copy: past a map's own scene the hills are bare. Kitakami, the Terarium and the crater keep their own edges.
- Battle pictures re-shot, 14 maps with a new water one.
- Area Zero's Station No. 3 (found 12-17, done 12-17): not a cave after all - the Lower Field's whole floor (grass, and the caves off it) had been taken for the cloud layer and left out. It is all there now, in both Area Zeros, and the station stands on it, its door at (307, 218). To verify: the clouds under it are at -435 m, our pick between the floor and the Depths; the places to drop down from the Upper Field are ours.
- Our own Zero Lab's machine room (found 12-17, done 12-17): the AI Professor and Koraidon / Miraidon stand out on the open floor at (50, 30), in front of the machine; Arven comes to the same spot after.
