# Rubik’s Cube Mosaic

The nine-second concept film shows a gantry completing a 21-by-21 cube mosaic. Each visible sticker is modeled separately. The last cube turns, moves into place and completes a 63-by-63 sunset. The engineering has not been tested on a physical machine.

The scene uses the project's existing design as reference. Poly Haven supplies [Art Studio](https://polyhaven.com/a/art_studio) and [Natural Walnut Veneer](https://polyhaven.com/a/natural_walnut_veneer) under [CC0](https://polyhaven.com/license). Claude contributed the procedural sunset and the original synthesized score and mechanical sounds.

Run the following commands from the root of this repo with Blender 5.3, NumPy, SciPy and FFmpeg. `sets.py` downloads the environment map and the wood texture.

```sh
mkdir -p .local/cubefilm
python3 tools/cubefilm/sets.py
(cd .local/cubefilm && python3 ../../tools/cubefilm/score.py)
blender=/Applications/Blender.app/Contents/MacOS/Blender
OUT=master END=150 W=1056 SPP=4 "$blender" -b --python-exit-code 1 -P tools/cubefilm/render.py
CPU=1 OUT=cpu START=150 W=960 SPP=3 "$blender" -b --python-exit-code 1 -P tools/cubefilm/render.py
sh tools/cubefilm/encode.sh .local/cubefilm/master .local/cubefilm/cpu
```

The encoder assembles all 216 frames at 24 fps and verifies the result before publishing the movie and poster to the root of this repo.
