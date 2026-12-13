# Fourth Wing — static 3D visual asset prototype

This folder contains a code-generated visual prototype for the stylized 3D direction. The current task is **visual assets only**: one Basgiath environment image and one isolated Violet character image. No animation, video, narration, subtitles or sound are produced by this milestone.

## Visual renderer

- `src/visual_assets.cpp` — procedural 3D scene construction and still-image export.
- `src/staircase_proof.cpp` — earlier staircase motion experiment; it is not part of this visual-only milestone.
- `CMakeLists.txt` — C++20 build using raylib 5.5.
- `.github/workflows/cpp3d-windows.yml` — builds on GitHub Actions Linux and renders with Mesa software OpenGL under Xvfb.

## Outputs

Running the renderer creates:

- `visuals/basgiath_environment.png` — wide fortress staircase, towers, bridges, stone balustrades, banners, torches and gorge/waterfall backdrop.
- `visuals/violet_character.png` — isolated full-body Violet reference on a neutral dark studio background.

The two outputs are rendered separately so the character can later be composited into the environment and used as a consistent reference during asset development.

## Build and render locally

Requirements: CMake 3.24+, a C++20 compiler, Git, and an OpenGL-capable graphics driver.

```powershell
cmake -S cpp3d -B cpp3d/build
cmake --build cpp3d/build --config Release
New-Item -ItemType Directory -Force cpp3d/visuals | Out-Null
cpp3d/build/Release/visual_assets.exe "$((Resolve-Path cpp3d/visuals).Path)"
```

On Linux, run the renderer with a display or with Xvfb and Mesa software rendering.

## Important quality note

These images are **procedural 3D blockouts**, not final production-quality sculpts or scanned assets. The code establishes composition, scale, silhouette, architecture and palette. The current Violet model uses geometric forms and will need a dedicated detailed character model, refined face, correct braid, clothing folds and material work before it can meet the approved cinematic reference. The environment likewise needs detailed stone materials, real arched geometry, atmospheric fog, water and physically motivated lighting. Do not treat this prototype as the finished visual match.

No existing backend, frontend, database or `main` branch files are changed by this feature work.
