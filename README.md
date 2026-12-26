# rubik’s cube mosaic

Ten solvers and a robot arm turn any photo into a 441-cube mural.

**[See it on OpenToken](https://opentoken2.vercel.app/p/cube)**

This is the concept film, its pictures and the code that made it. There’s no page here yet, so the first pull request that adds an `index.html` decides what people open on OpenToken. Fork it, change something and open a pull request. If it works in the browser, it merges by itself and is live a couple of minutes later. More in [AGENTS.md](AGENTS.md).

It’s a design by Graham Goodhart. Nothing here has been built or tested on a real machine.

## Where things are

| | |
|---|---|
| `cube.mp4` | the nine-second film of the arm finishing the mural |
| `cube-table.png`, `cube-lift.png`, `cube-mural.png` | pictures of the table, the lift and the finished mural |
| `tools/cubefilm/robot.py` | the machine, the cubes and how they move |
| `tools/cubefilm/sunset.py` | the picture the cubes make |
| `tools/cubefilm/score.py` | the music and machine sounds |
| `tools/cubefilm/render.py` | the lights and camera, in Blender |

To render it yourself, follow [the film’s README](tools/cubefilm/README.md). The lighting and wood texture come from [Poly Haven](https://polyhaven.com/license), CC0, and get downloaded separately.
