# paldea_rom_tools - Scarlet -> Paldea (ROADMAP_PALDEA step 0, from 12-06)

Everything runs `python -I` and reads only Jordan's own files in `Desktop\pokemon switch rom\`:
- `Pokemon Scarlet [0100A3D008C5C000][v0][US](axekin.fr).xci` - the base game, **v1.0.0** (7,120,816,640 bytes; the
  copy was finished: its secure partition ends exactly at the file's end).
- `Pokémon Scarlet [0100A3D008C5C800][v786432][US](axekin.com).nsp` - the update, **v4.0.0** (control.nacp). It holds
  **both DLCs' maps and data** (Kitakami = `su1`, Blueberry Academy + the Terarium = `su2`), as Shield's update did.
- `Pokmon Scarlet [DLC1][0100A3D008C5D001][v0](axekin.fr).nsp` - **a licence only**: one 112 KB PublicData NCA holding
  `keyfile.dat`. No maps in it (none needed: they are in the update).

Keys: Ryujinx's (`%APPDATA%\Ryujinx\system\prod.keys` / `title.keys`, Jordan's own Switch), as Hisui and Galar.
Built on `../hisui_rom_tools` and `../galar_rom_tools` (imported, never copied: plafs, gfpak + ooz, pltext, fb).
Caches outside git: `cache/` (romfs/ = the few loose RomFS files, files/ = decompressed archive files by hash,
one/ = single files pulled out, names.tsv, places.json). No downloads were needed.

| Tool | Does |
|---|---|
| `svfs.py` | 0a. **XCI** (new: HEAD at 0x100, root HFS0 -> update / logo / normal / **secure**; the game's NCAs in secure, standard crypto, no ticket) + the update NSP's BKTR patch over the base (plafs.PatchedRomFSStorage, as Galar's swfs). `info`, `list`, `extract`, `cat`. The RomFS is only 30 files: the game is inside `arc/data.trpfs`. |
| `svpak.py` | 0a. The Trinity archive: `arc/data.trpfd` (408,641 path hashes, 23,589 pack names, file -> pack, pack sizes) + `arc/data.trpfs` (8 GB, "ONEPACK", read in place from the patched RomFS) -> `.trpak` packs (FlatBuffer: hashes + files, Oodle via ooz). `read(path or hash)` caches to cache/files. `stats`, `packs <substr>`, `get <path>`. |
| `svnames.py` | 0a. Names back on the hashes (cache/names.tsv): pack names are the folder path with the slashes taken out + one file's name; split into known path words (from strings inside the files) and kept when the hash is in the archive. Relative references ("../a_c02_g01/...trscn", "ter_00_03_heightmap.bntx") resolved against the referring file's folder. |
| `svtext.py` | English text by name (`common/place_name` = PLACENAME_a_w01_01 "South Province (Area One)"); Gen 8's format, pltext's reader. |
| `svpeek.py` | Schema-less look at any `*_array.bin` row table. |
| `svlist.py` | -> `LISTING.md`: every area / sub-area / room / dungeon table (Paldea, Kitakami, Terarium) with English names, the terrain grids, the content tables' row counts, the pack families. `cache/places.json`. |
| `svterrain.py` | 0c. Ground: tile heights from `.trhf`; overview pictures `previews/<paldea|kitakami|terarium>_height.png`. |
| `svhavok.py` | 0c. Havok TAG0 tagfiles (`.trcol`): SDKV / DATA / TYPE (TST1, TNA1, FST1, TBDY) / INDX (ITEM, PTCH) -> Python values; hknpCompressedMeshShape -> triangles (packed u32 11/11/10-bit vertices + shared u64 21/21/22-bit ones). `types`, `dump`, `mesh`. A terrain tile's `.trcol` is only a height-field bounding volume: the heights ARE the ground collision. |
| `svarea.py` | 0c. The file's area outlines (`resident_area_collision`: `world_area_NN_col.trcol` flat at y -1000, `sub_area_X_col.trcol` prisms; `a_dXX` -> `sub_area_dXX`) -> triangles (cache/areas), `box`, `mask(name, crop, res)` (north -> south rows), `height_grid` (bilinear heights + class byte), `at x n`. Checked: sea outlines sit at 0.8 m mean height, land at 137 m. `previews/paldea_areas.png`. |
| `svgrid.py` | 0c. `room_grid(room)`: a room's 1 m grid from its own `<room>_col.trcol` (highest up-facing surface under 5 m = floor, collision walls in the body band shut). Outdoors: The walk grid, 2 m (plagrid's rules on Scarlet's data): ground = heights; solid = a placed model 0.3-2.0 m over the ground (4+ of 16 sub-samples); decks (12-06: up-facing model surfaces 0.1-3 m over the ground, not trees / roofs / fences / rocks, are walked at their height: steps, platforms, the Pokemon Center); steep > 2.0 m across a tile (1.6 cut Scarlet's hillsides into pockets); sea < 0.35 m = "o"; outline mask; seeds or "all". `join(rows, floor, need)`: one walkable area per map - every pocket of 60+ tiles and every door / person / story spot / item joined to the largest along the cheapest path (shut tiles cost 6 + 4 x the step), the rest shut. **Climb walls (Jordan 12-06: Koraidon climbs the steeper slopes later)**: steep runs between walkable ground -> "/" (plagrid's footholds, at most 180 a map); join keeps areas reached by one climb-only and never carves through one. Pilot 12-06: with climbing 1 area in each of the 8 maps (on foot the main area holds every door / person / spot / item; the rest are small climb-only ledges) (14 / 8 / 5 / 29 / 3 tiles opened outdoors), all four seams join, no tile open in two maps. |
| `svmodel.py` | 0b. Models through Hisui's `trinity.py` (Folder adapter), each part's albedo path; `texture(path, 256)` cached in cache/tex. **Flip check (12-06, `previews/flip_check_sv.png`): trinity.load's UVs (it already turns V to 1 - v, as for PLA) + the picture top row first = right; no further flip.** **Skeletons:** a model with a `.trskl` hangs each mesh on a node "<mesh>" (shape "<mesh>_shape"); `node_matrices` composes the node chain and `load` moves the parts (the lighthouse's floors sat 26.7 m / 12.6 m off without it). |
| `svscene.py` | 0d. `.trscn` scenes -> placed objects in world metres: SceneObject SRT (Euler radians, world translation), ModelComponent, ObjectTemplate (field 5 SRT, inlined children or the `.trsot` at `world/obj_template/..._0.trsot`); children already in world metres are not composed. Field scenes live in the pack named after `champ_0030_main_0.trsog`. `index` -> cache/placements.json (18,583 objects, kinds door / npc / trainer / item / raid / sign / model - loose), `near`, `area`, `file`. |
| `svblockout.py` | Pilot pictures: `pilot` (top view, outlines, the link box, people by story event), `measure` (2 m at your door), `room <a_*>` (1 m, cut above floor + 2.2 m), `view`. Models: scene + instancer `.trins` + the tiles' trees. |
| `svexport3d.py` | 0e. A crop -> live3d compact scene (swexport3d's format): ground from the heights in flat colours (grass / beach / cliff / sea plane), every placed model with its albedo (opaque materials ignore an empty alpha), ring 40 m, bdhc from svgrid, camera B. `export_room(name, room)`: a room at 1 m from its obj subscene's models + `<room>_event.trmdl` (the story's state: the lighthouse's ground floor), cut above the highest walked floor + 3 m, ceilings off, indoor. Tested 12-06 on an Area Seven crop: 65k triangles, 30 models, 965 KB; drawn by the game's own `live3d.Scene` (`previews/sv3d_test_w07.png`). The game side needs `sv_ground/` in `live3d.scene_of` + assets/sv_3d. |
| `paldea_import.py` | 0e. Pilot places -> geo entries (galar_geo's shape): cut = outline (+ box), overlap order Cabo Poco > Inlet Grotto > Los Platos > Poco Path > Area One Road; rows from svgrid; people stands with event numbers; story spots (`points`: battle spots, Koraidon's boulders, the cliff fence, placed Pokemon, the roar, Arven, Pokemon Center counters, the lighthouse ladder) and `items` (respawning item-ball spots); bgm = the area's SET_STATE_ event. Rooms (1 m) from svgrid.room_grid; doors pair each room's outdoor door with its entrance. **Exported 12-06 after Jordan's OK**: `POKEMATH_GAME=<game> python -I paldea_import.py --out=game --scenes` -> assets/sv_3d/P_<NAME>.npz (8 scenes, 20 MB) + dev/builders/town_maps/paldea_geo.json. Not yet: trainers, signs, edges between outdoor maps. |
| `svcontent.py` | 0f. DevID -> species (indexes common/monsname directly), trainers + teams (trdata: 0 id, 1 TRNAME, 2 class, 6 money, 8-13 team {0 DevId, 1 form, 3 item, 4 level}), wild tables (pokedata: biomes 1-4 + weights, area list "4,5,12,15", levels, version), hidden-item draws. FlatBuffer scalar widths from the vtable gaps. Checked: rival_01_hono = Nemona, Sprigatito 5; area 1 = 21 species. `raids()`: the Tera Raid tables `world/data/raid/raid_enemy_01..06` (1-6 stars: 58 / 57 / 77 / 93 / 99 / 70 bosses at Lv 12 / 20 / 35 / 45 / 75 / 90; version-only bosses marked; Tera gem 0/1 = own type, 2.. = a fixed type). The star-per-badge table is not found yet (raid_difficulty_lottery doesn't exist by that name). |
| `svmusic.py` | 0g. Area -> music: `audio/fb/bgm/bgm_event/bgm_event_array.bin` lists `A_T01_IN` -> PLAY_BGM_FIELD + SET_STATE_SOUTH_T01_OUTDOOR; PLAY_BGM_FIELD starts 15 music switches; the one whose decision tree (groups, u32 tree size, mode, 12-byte nodes) reads the state's first group walks to the area's playlist (out of battle = SET_STATE_VS_INIT, WARP_OFF). A node's parent is at byte 10 (PLA: 8). BGM.bnk + Stream.pck are loose RomFS files. Pilot (cache/music): Cabo Poco out 58 s / in 58 s, Poco Path + Inlet Grotto 127 s, Los Platos (SOUTH_TOWN) 93 s, Area One field (SOUTH_NORMAL) 93 s; the lighthouse plays none (SOUTH_NO_BGM). |
| `svpeople.py` | 0h. -> `../paldea_check/PEOPLE_LOOKS.md`: Violet-only looks (Turo + AI Turo models are in Scarlet's file; Miraidon pm1008 is not - Koraidon pm1007 forms 0, 11; no Uva uniform by name), character model code names with role guesses, trainer names / classes, scene people by role and event. |

## What the file holds (found 12-06)
- **Paths** are FNV-1a-64 of the full path (as Hisui / Galar). Known ones answer at once: `svpak.read("world/data/
  trainer/trdata/trdata_array.bin")`.
- **The field is one open world on a grid of 500 m terrain tiles**: `field_graphic/terrain/terrain_XX_YY/ter_XX_YY.*`.
  - Paldea = 00-09 x 00-09 (5 x 5 km, all 100 tiles), Kitakami = 10-13 x 00-03, the Terarium = 20-23 x 00-03 (2 x 2
    km each, all 16), plus test tiles 99_9x.
  - Orientation: tile `ter_i_j` = column i (west -> east), row j counted from the **south** edge; inside a tile the
    height rows run north -> south. Checked on the land (`previews/paldea_height.png`): Glaseado Mountain north,
    Casseroya Lake north-west, Mesagoza's round flat just south of the crater, Cabo Poco's cliff and lighthouse in the
    south-west. The Great Crater's floor is not in the Paldea tiles (Area Zero has its own rooms `a_w23_*`).
  - `.trhf` (the research note's unknown) is a plain FlatBuffer: fields 3, 4 = 513, 513; field 5 = 513 x 513 float32
    heights 0..1, times the `.trtrr`'s height scale (field 1: 500, 500, **1000 m**, 32, 1024) -> about 1 m a sample.
    Field 13 = one byte per cell (512 or 256 a side): a ground class (0 most; 1, 2, 16 also seen) - not read yet.
    Paldea's heights run 0-687 m.
  - Each tile also has `.trcol` (Havok TAG0, not read - Hisui's plagrid made the walk grid from geometry instead),
    `_heightmap` / `_normalmap` / `_splat_alpha` BNTX at three LODs (`_low`, `_mid`), `.trmtr` (splat layers from
    `terrain_splat_tex/global_color_layer_array`), and `.trins` instance lists per tree model (`..._X0Z0_d0.trins`).
    `.trtrr` names the tile's tree models and its grass / flower scatter sets (density, scale).
  - This is **Legends: Arceus's layout** (height map + splat + TRINS trees + Havok), so `plaexport3d.py` /
    `plagrid.py` are the models for the ground export and the walk grid, not Galar's floor collision.
- **Areas** (svlist, `LISTING.md`): 27 main areas `a_w01..a_w27` (provinces, Mesagoza, the League, Asado Desert,
  Tagtree Thicket, Glaseado Mountain x2, Casseroya Lake, the Great Crater, the four seas); 24 sub-areas (the towns
  `subarea_t01..t09` = Cabo Poco, Los Platos, Cortondo, Artazon, Porto Marinada, Medali, Zapapico, Montenevera,
  Alfornada; the cities c01-c03 = Mesagoza (+ the school), Cascarrafa, Levincia; Poco Path r01; the five Team Star
  bases; Socarrat Trail; Dalizapa Passage); 100 rooms (`a_sch_*` the Academy, `a_t01_i01/i02` your house + Nemona's,
  Gyms `a_tNN_g01`, Area Zero's Research Stations `a_w23_i11..14` and the Zero Lab `a_w23_i21..23`, the Titans' dens
  `a_wNN_nushi`); 53 dungeons (Inlet Grotto `a_d01`, Alfornada Cavern, Dalizapa Passage, ...). Kitakami: 11 areas, 19
  sub-areas (Mossui Town, Loyalty Plaza, Kitakami Hall, Timeless Woods, ...), 30 dungeons. Indigo Disk: 4 biomes, 21
  sub-areas (the plazas), 9 Blueberry Academy rooms, 32 dungeons (Chargestone Cavern, Torchlit Labyrinth, ...).
- **Area outlines exist in the file** (unlike Shield; read 12-06 by svarea): `world/scene/parts/field/resident_event/resident_area_collision_/
  resident_area_collision_0.trscn` (+ the DLC copies) - the shapes pkNX's map viewer draws.
- **World axes** (12-06): x east 0..5000 m, y up, z = minus north. The ground class byte (`.trhf` field 13) is not a plain
  grid (striped when read at 512 / 256 / 1024 / 128 wide) - parked; the walk grid doesn't need it.
- **Content tables** (rows): wild species `pokedata` 449 (Paldea) / 252 (Kitakami) / 254 (Terarium) - per species, its
  biomes, area list ("a_w23_field_1,a_w23_field_2"), levels; trainers `trdata` 756 (id, TRNAME label, class, team);
  fixed (static) encounters 1,117; hidden items 49 / 29 / 14 kinds. Species are DevIDs (internal), not dex numbers:
  0f maps them.
- **Scenes** (`world/scene/parts/...`, 157 packs, 14,105 files): rooms `field/room/a_*`, the field's
  `field/unity_output/...` streaming scenes, events `event/event_scenario/main_scenario/<chapter>`, the Gym courses
  (`resident_event/resident_gym_koori_course` = Glaseado's slope). People's looks are named in the scenes
  (`chara/savm_tr/tr0930_stafff/...ccdatam`).

## Step 0 status (paldea-2, 12-06)
0b-0h built (table above). Jordan OK'd the pilot cuts (12-06): the 5 places + 3 rooms are exported. Open: the ground's
splat colours (flat greens now), edges between the outdoor maps (Arven's lighthouse spot falls in INLET_GROTTO's cut,
the lighthouse door in POCO_PATH's), a stair / deck rule in svgrid outdoors, trainers / signs into geo, the class byte,
the star-per-badge raid table.
