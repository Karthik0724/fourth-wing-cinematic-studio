# StoryVerse — Image-to-Video Storybook Player

Transforms any illustrated children's storybook (up to 10 pages) into a fully animated, narrated, immersive video experience.

## Quick Start

```bash
# Backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env: set GEMINI_API_KEY

# Frontend
cd frontend && npm install && cd ..

# Verify dependencies
python scripts/check_deps.py
```

## Demo Day

```bash
# Terminal 1
source venv/bin/activate && uvicorn main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload

# Terminal 2
cd frontend && npm run dev

# Open: http://localhost:5173
```

## Generate Demo Book (run overnight)

```bash
# Option A — Local
python scripts/run_pipeline.py --book_dir demo_data/peter_rabbit

# Option B — Google Colab Pro (recommended)
# Upload project to Google Drive, open colab/storyverse_pipeline.ipynb
```

## Run Tests

```bash
cd backend && pytest tests/ -v --tb=short
```

## Tech Stack

- **Gemini 2.0 Flash** — scene analysis & video prompt generation
- **Wan2.1-I2V-14B** — image-to-video (HuggingFace Spaces)
- **edge-tts** — narration (no API key required)
- **FFmpeg + moviepy** — video assembly
- **FastAPI** — backend API
- **React 18 + Vite + Tailwind** — frontend viewer

Zero cost. All components free. No credit card required.
