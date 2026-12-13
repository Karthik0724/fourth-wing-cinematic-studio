# Fourth Wing — C++ 3D staircase proof

This folder is an isolated proof-of-concept for the **stylized 3D** production direction. It does not modify or replace the existing StoryVerse backend/frontend pipeline.

## What is here

- `src/staircase_proof.cpp` — procedural 3D fortress staircase and articulated stylized Violet.
- `CMakeLists.txt` — C++20 build using raylib 5.5.
- `scripts/check-and-build.ps1` — checks Windows tools, configures and compiles.
- `scripts/render.ps1` — renders 288 PNG frames and encodes a vertical 12-second MP4.
- `IMPLEMENTATION_PLAN.md` — architecture, compatibility assessment and approval gates.

The character and environment are constructed from 3D geometry at runtime. There are no imported stills, no image slideshow, no subtitles and no on-screen text.

## Windows 11 prerequisites

1. Visual Studio 2022 Build Tools with **Desktop development with C++** (MSVC x64).
2. CMake 3.24 or newer.
3. Git (CMake FetchContent uses it to obtain raylib 5.5).
4. FFmpeg and ffprobe on PATH, with the `libx264` encoder enabled.
5. A current Intel graphics driver with OpenGL support.

No CUDA, NVIDIA GPU, Python package, AI API key or character-model download is required. CMake downloads the raylib source on the first configure, so the first build needs internet access.

## Build from a Visual Studio Developer PowerShell

```powershell
cd cpp3d
.\scripts\check-and-build.ps1
```

If the script cannot find `cl.exe`, open **Developer PowerShell for VS 2022** and rerun it.

## Render the proof

```powershell
.\scripts\render.ps1
```

Expected output:

- `frames/frame_0000.png` … `frames/frame_0287.png`
- `out/staircase-proof.mp4`
- 540 × 960, 24 fps, 12 seconds, H.264

The first run compiles the program and renders 288 frames. Rendering time depends on the Intel graphics driver and machine.

## What the proof is intended to demonstrate

- Violet moves uphill across real 3D stair geometry.
- Alternating legs and counter-swinging arms animate over time.
- Her rucksack has a delayed response to the gait.
- Her long braid sways.
- A perspective camera tracks her through a fortress corridor.
- The final MP4 contains no subtitle or title overlays.

## Known limitations — this is a first motion proof, not a final film asset

The current model is a procedural blockout. It is intentionally not a final character sculpt. It needs visual review and iteration for facial detail, more convincing foot planting, hair/clothing simulation, lighting and shadows, and environmental detail. The proof should be judged as a test of the 3D pipeline and continuous movement, not as the final Violet design.

## Validation status

- Repository-level source and build scripts added.
- Windows build path designed around MSVC + CMake + raylib.
- **Not yet compiled or rendered on the user's Windows PC.** The local compiler, graphics driver, FFmpeg and output must be verified before claiming Windows compatibility.
