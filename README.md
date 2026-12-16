<p align="center">
  <img src="assets/ui/woodland_title.jpg" alt="Forest Friends title artwork" width="820">
</p>

<h1 align="center">Forest Friends · Лесные друзья</h1>

<p align="center">
  <b>A peaceful 3D woodland outing for children aged three and up.</b> Pick a wolf, fox, hare, bear, squirrel
  or hedgehog. Follow the golden markers, explore the trail and light a lantern for the fireflies.
</p>

<p align="center">
  <a href="https://maxims.top/forest/"><b>▶ Play in the browser</b></a> ·
  <a href="https://github.com/msveshnikov/forest/releases/latest/download/ForestFriends.exe">Windows .exe</a> ·
  <a href="https://github.com/msveshnikov/forest/releases/latest/download/ForestFriends.apk">Android .apk</a> ·
  <a href="https://github.com/msveshnikov/forest/releases/latest">All releases</a>
</p>

<p align="center">
  <a href="https://github.com/msveshnikov/forest/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/msveshnikov/forest?label=release&color=6aa640"></a>
  <img alt="Godot 4.7" src="https://img.shields.io/badge/Godot-4.7-478cbf?logo=godotengine&logoColor=white">
  <img alt="Blender 5.2" src="https://img.shields.io/badge/Blender-5.2-e87d0d?logo=blender&logoColor=white">
  <img alt="platforms" src="https://img.shields.io/badge/Windows%20%C2%B7%20Android%20%C2%B7%20Web-play-d8402b">
</p>

| | |
|---|---|
| ![The stream and the bridge](docs/images/bridge.jpg) | ![The squirrel's oak with its hollow](docs/images/squirrel_oak.jpg) |
| ![The bear's cave](docs/images/bear_cave.jpg) | ![The hare meadow](docs/images/hare_meadow.jpg) |

<p align="center"><img src="docs/images/animals.jpg" alt="The six animals" width="900"></p>

### Features
- **Six animal friends.** Each has its own home, favorite snacks and way of moving. The forest animals
  wander, look for snacks and go home to rest.
- **A living 100×100 m forest** built from a painted map: the bear's cave on a hill, a stream with a little bridge,
  the wolf's den among mossy rocks, the fox's burrow under tree roots, the squirrel's oak with a hollow and a ladder,
  the hare meadow and the hedgehog's nest by the pond.
- **Sun and moon.** Watch the forest change through the day and enjoy an optional snack or nap.
- **Woodland Trail quests.** Walk up to three bundles of kindling, discover the bridge, old oak and hare meadow,
  then approach the clearing lantern to welcome the fireflies. Golden markers show where to go.
- **Artwork and models.** The title art and the animal sheet were painted with ChatGPT. The six animals are textured
  3D models that Tripo AI built from that sheet; Python scripts in Blender animate them and generate the forest and map.
- **PC, phone and browser.** Keyboard and mouse or touch controls, with adaptive quality for weak GPUs.

The interface is available in English and Russian. Change the language, graphics quality, camera sensitivity
and desktop fullscreen from Settings on the title or pause screen. Settings persist between sessions.
Quest progress belongs to the current outing.

![The forest from above](docs/images/overview.jpg)

## Controls
| Key | Action |
|---|---|
| WASD / arrows | walk |
| Shift | run |
| Space | jump |
| Mouse / wheel | camera / zoom |
| E | have a snack / sleep at home / wake up |
| Esc | pause / resume |

**Touch controls** turn on by themselves on phones (the APK and mobile browsers), and on other devices after the
first touch. Left finger: a floating stick (drag past the outer ring to run). Right finger: camera. Two fingers: zoom.
Buttons: "Action" (the label changes to the nearby action), "Jump", and "II" for pause.
To try touch controls on a PC, run with `-- --touch`.

## Building and deploying
The `Web`, `Android` and `Windows Desktop` presets are in `export_presets.cfg` (the exe is a single file with the
game embedded). Web and Android use the Compatibility renderer and S3TC+ETC2 textures; the APK is signed with a
debug key, arm64, landscape.
```
godot --headless --path . --export-release "Web" build/web/index.html
godot --headless --path . --export-debug "Android" build/android/ForestFriends.apk
godot --headless --path . --export-release "Windows Desktop" build/windows/ForestFriends.exe
scp build/web/* build/android/ForestFriends.apk ubuntu@severance.lol:/var/www/maxims/forest/
```

## How it works
- 6 textured animals made with Tripo AI from the concept-art sheet, with animations for idling, walking, running,
  jumping, eating and sleeping. About 13k triangles and one 1024² texture per animal, with automatic LODs; at
  real-world scale: the hedgehog is ≈ 0.23 m tall, the bear ≈ 1.1 m.
- A 100×100 m forest laid out from the concept-art map:
  - the bear's cave on a hill (NW), with a stream flowing from it under a little bridge;
  - the wolf's den among mossy rocks (W);
  - the fox's burrow under tree roots (SW);
  - the squirrel's hollow in an old oak with a ladder (NE);
  - the hare meadow with burrows (E);
  - the hedgehog's leaf nest by the pond (SE).
- Food that grows back: berries, mushrooms, acorns, clover, beetles in logs, fish in the stream and the pond.
- State-machine AI for wandering, finding snacks, eating and resting.
  Navigation uses NavigationRegion3D and NavigationAgent3D; the navmesh is baked at startup.
  Nocturnal animals (the wolf and the hedgehog) sleep at home during the day.
- Day and night (a day lasts 10 minutes). Sleeping at home speeds up time.
- The Mobile renderer (Compatibility on the web and Android) and an adaptive 3D render scale to hold 60 FPS on weak
  GPUs. The forest is coloured with vertex colours, so each model has one or two materials and few draw calls.

## Project layout
```
assets/models/      .glb files from Blender (animals, trees, rocks, homes, terrain, water…)
assets/data/        AnimalStats resources (*_stats.tres), layout.json (the forest layout)
assets/icons/       Shared Forest Friends icon and Android launcher icons (432×432 adaptive layers and the 192×192 main icon)
scenes/animals/     animal_base.tscn + 6 inherited scenes, player_controller.tscn, ai_controller.tscn
scenes/environment/ model wrappers, food sources (food_*.tscn), homes (home_*.tscn)
scenes/world/       forest.tscn (the main location), camera_rig.tscn
scenes/ui/          main_menu.tscn, animal_select.tscn, hud.tscn, preview_stage.tscn
scenes/main.tscn    entry point
scripts/            GDScript
tools/blender/      model generators: environment, map, the animal animations (headless Blender, see below)
tools/tripo/        the animals: concept-art crops sent to Tripo AI, its rigged models (raw/) and the build script
tools/*.py          generators for the species scenes and forest.tscn from layout.json
docs/images/        images for this README
concept/            reference art from ChatGPT (day, night, animal sheet, homes, map, title screen); the prompts and
                    style block are in "Forest Friends — concept art and tasks.md". Godot doesn't import it (.gdignore)
```

## Rebuilding the assets
Everything is done by scripts in headless Blender (Blender 5.2: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`;
Godot 4.7.2: `%USERPROFILE%\OneDrive\Рабочий стол\Godot_v4.7.2-stable_win64.exe`):
```
blender -b --factory-startup -P tools/tripo/build_animals.py -- fox wolf bear hare squirrel hedgehog [--render DIR]
blender -b --factory-startup -P tools/blender/environment.py -- [names…] [--render DIR]
blender -b --factory-startup -P tools/blender/terrain.py
python tools/gen_species.py && python tools/gen_forest.py && python tools/set_import_script.py
godot --headless --path . --import
```
- **Animals** (`tools/tripo`): `crop_concept.py` cuts each animal out of `concept/characters/animals_sheet.png`
  (side and front views). Tripo AI (Smart Mesh, about 12k faces, 2K texture) turned them into textured models: front
  and side views for the bear, wolf, fox and hedgehog, the side view alone for the hare and the squirrel, whose front
  views show another pose. Tripo then rigged them (quadruped) and exported GLBs with skin weights to
  `tools/tripo/raw/`. `build_animals.py` turns each one to face +Y, scales it to the size of the previous model,
  renames the Tripo bones to the bone names of `animals.py` (the `MAPS` table, read from the bone positions that
  `inspect_rig.py` prints, because Tripo's own bone names are not reliable) and bakes the procedural animations of
  `animals.py` plus a lie-down sleep pose. Textures are exported as JPEG; `--render DIR` saves previews.
- **Animals, first version** (`tools/blender/animals.py`, now used only for its animations): the body is sculpted from metaballs (smoothly blended ellipsoids) using each species'
  parameters, then decimated to 5–8k triangles. The fur pattern (belly, "socks", tail tip, ears, the wolf's saddle)
  is computed from the body parts and written into vertex colours. Eyes, nose, the squirrel's ear tufts and the
  hedgehog's spines are placed on the surface with ray casts. The skeleton has 20–23 bones (spine, neck, ears, a
  3-bone tail, 3 bones per leg); the skin weights are smooth and also come from the body parts. The animations keep
  the same names: idle, walk, run, eat, sleep, jump. `--render DIR` saves previews (side, 3/4, front, walk,
  run, sleep, eat).
- **Environment** (`environment.py` + `paint.py`): tree crowns and bushes are metaballs too. The painting pass
  (`paint.py`) turns material colours into vertex colours with soft shading (darker low down, lighter tops, noise and
  moss patches) and merges all of a model's materials into one or two, which means fewer draw calls.
- **Map** (`terrain.py`): the layout (`assets/data/layout.json`) comes first, then the terrain. The ground is
  painted by position: patches of grass, shade under trees, sandy paths with soft edges, the stream bed, moss on
  slopes, the bright hare meadow. The water mesh stores depth in its vertex colour (0 at the banks, 1 in the middle),
  which is read by the shader `assets/materials/water.gdshader`.
- Vertex colours are switched on in Godot by the import script `scripts/import/vertex_color_import.gd`.
  `tools/set_import_script.py` adds it to every `.glb.import`; run it after adding new models.

## Debugging
If `debug_shots.json` is in the project root, the `DebugShots` autoload saves screenshots to `screenshots/`, and can
press actions, speed up time, set the hour, pick a species and call scene methods.
Example: `{"times":[5], "quit":6, "hour":22, "species":"wolf", "press":{"move_forward":[1,5]}}`.
Eating and sleeping test: `{"quit":16, "call":["debug_test_needs"]}` when running `forest.tscn`.
Touch controls test: `{"quit":8, "call":["debug_test_touch"]}` when running `forest.tscn`.
More options: `"views": [[t, x, y, z, lx, ly, lz], …]` puts a free camera at (x, y, z) looking at (lx, ly, lz)
from second t, `"hide": ["Foliage", "Trees", "HUD", …]` hides scene nodes, `"novsync": true` turns off vsync for
honest FPS measurements. The log shows FPS, primitives, draw calls and process/physics time.
The file is in .gitignore.
