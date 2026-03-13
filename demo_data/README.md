# Demo Data

## peter_rabbit/

Pre-processed demo book: *The Tale of Peter Rabbit* (1902, Beatrix Potter — public domain).

### To regenerate

1. Download illustrations from [archive.org/details/talepeterrabbit00pottgoog](https://archive.org/details/talepeterrabbit00pottgoog)
2. Select 10 illustrations matching the text sequence in `page_texts.json`
3. Crop each to 640×480 landscape:
   ```bash
   ffmpeg -i input.jpg -vf "scale=640:480:force_original_aspect_ratio=increase,crop=640:480" page_01_original.jpg
   ```
4. Save as `page_01_original.jpg` through `page_10_original.jpg` in this directory
5. Run the pipeline (locally or via Colab):
   ```bash
   python scripts/run_pipeline.py --book_dir demo_data/peter_rabbit
   ```

### Expected files after pipeline run

| File | Description |
|---|---|
| `page_texts.json` | Text for all 10 pages (already present) |
| `page_01_original.jpg` … `page_10_original.jpg` | Source illustrations (you provide) |
| `page_01_narration.mp3` … `page_10_narration.mp3` | Generated narration audio |
| `page_01.mp4` … `page_10.mp4` | Final assembled videos with baked-in narration |
| `manifest.json` | BookManifest consumed by the React viewer |

### Ambient sounds

Download CC0 files from freesound.org into `frontend/src/assets/sounds/`:

| File | Search term |
|---|---|
| `forest.mp3` | "forest birds ambience loop" |
| `indoor.mp3` | "cozy fireplace crackling loop" |
| `night.mp3` | "crickets night ambience loop" |
| `magic.mp3` | "magical chimes sparkle loop" |
| `page_turn.mp3` | "book page turn sound effect" |

Normalize all to -20 LUFS:
```bash
ffmpeg -i input.mp3 -filter:a "loudnorm=I=-20:TP=-2:LRA=11" output.mp3
```
