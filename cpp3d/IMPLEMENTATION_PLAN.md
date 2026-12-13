# C++ 3D animation implementation plan — Fourth Wing

## Decision

Use the C++ 3D Styles repository as a source of production techniques and style recipes, not as a runtime dependency. Keep the existing StoryVerse/Fourth Wing application intact and add an isolated C++ proof-of-concept under `cpp3d/`.

Chosen look: **stylized 3D fantasy** — sculpted proportions, readable silhouettes, textured-looking materials, cinematic lighting and dimensional environments. Avoid flat vector/hinged cut-out characters.

Chosen first test: **12-second staircase sequence**, 24 fps, vertical 9:16, with Violet climbing a short flight of Basgiath stairs. No subtitles or on-screen text. Narration is not part of this visual proof; it can be added after the picture passes.

## Repository findings

The upstream C++ 3D Styles guide describes C++20, FFmpeg/ffprobe and a `clang++`-based Bash workflow. Its Parkour sample was tested on Apple Silicon/macOS; its Hong Kong film documents only selected Linux shots. The upstream documentation does **not** claim native Windows support.

To avoid inheriting those platform-specific scripts, this project will use a small, isolated CMake + raylib proof renderer. raylib supports Windows and uses the computer's graphics driver; the proof uses primitive 3D geometry and does not require downloaded character models, AI APIs, CUDA or a discrete GPU.

## Windows compatibility assessment

Target environment: Windows 11, Intel integrated graphics, 16 GB RAM.

- C++20 compiler: Visual Studio 2022 Build Tools (MSVC) or a compatible clang-cl.
- CMake 3.24+.
- raylib 5.5, fetched by CMake at configure time.
- FFmpeg with `ffmpeg.exe` and `ffprobe.exe` on PATH for MP4 encoding and validation.
- No CUDA requirement. The first test uses low-resolution preview rendering to keep integrated-GPU load modest.

**Important:** Windows compatibility is a design target, not yet a verified build on the user's machine. This repository change cannot prove local driver/compiler compatibility. The first local build must record compiler, CMake, raylib and FFmpeg versions and run the smoke test before the 12-second render.

## Implementation stages

### Stage 0 — isolated project and environment check
- Add `cpp3d/` without modifying existing backend, frontend, database, migrations or StoryVerse pipeline.
- Provide CMake configuration, Windows dependency checker and build/run instructions.
- Keep generated frames and MP4s out of Git.

### Stage 1 — staircase proof scene
- Build a dimensional stone staircase, fortress wall, tall windows and directional light.
- Construct a stylized 3D Violet from volumetric primitives: torso, pelvis, head, upper/lower limbs, boots, hands, rucksack and long braid.
- Animate a repeatable step cycle with foot planting, knee lift, pelvis/torso counter-motion, arm swing, backpack lag and braid sway.
- Move the character uphill while the camera tracks her.
- Render 12 seconds at 24 fps with no subtitles, captions, logos or title cards.
- Encode PNG frames into MP4 using FFmpeg.

### Stage 2 — review gate
Review the actual MP4 at normal speed and inspect representative frames. Check:
- continuous motion (not still-image pans);
- planted feet and no stair clipping;
- stable limb lengths and no joint popping;
- visible backpack and braid response;
- camera tracking and readable silhouette;
- consistent lighting and no flicker;
- no text/subtitles.

Do not expand to the full chapter until this test passes.

### Stage 3 — reusable film engine
Only after approval: extract reusable camera, geometry, material, animation, lighting, render and audio modules. Then add Mira/Lilith interaction and the remaining Chapter 1 shots.

## Deliverables for the proof

- Editable C++ source and CMake project.
- Windows PowerShell helper scripts.
- 12-second vertical MP4 (generated locally; not committed to Git).
- Build/environment report and review checklist.

## Scope and safeguards

- No changes to `main`.
- No edits to existing StoryVerse/FastAPI pipeline.
- No external image assets or book artwork required for the proof.
- Use original visual designs and paraphrased narration; do not reproduce the novel's text or cover art.
- Preserve the upstream C++ 3D Styles repository untouched.
