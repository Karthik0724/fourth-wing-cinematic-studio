# 🌟 StoryVerse

> **Turn any children's storybook into an animated film — in minutes.**

Upload a PDF or TXT. StoryVerse generates illustrations, animates every page, records narration, and plays it back as a fullscreen interactive storybook — all powered by open-source AI, free APIs, and no GPU required on your machine.

---

## ✨ What it does

```
📄 PDF / TXT
    ↓  Gemini 2.5 Flash  →  Character Bible (consistent look per character)
    ↓  FLUX.1-schnell    →  Watercolor illustrations, page by page
    ↓  Wan 2.2 / SVD     →  Each illustration animated as a short video
    ↓  Edge TTS          →  Warm child-friendly narration
    ↓  moviepy           →  Everything assembled into final MP4s
    ↓
🎬 Fullscreen animated storybook in your browser
```

---

## 🖼️ Screens

| Upload | Progress | Viewer |
|--------|----------|--------|
| Drag-and-drop your PDF or TXT | Live step-by-step progress bar | Fullscreen flip-book with narration + ambient audio |

**Demo story included:** `demo_data/luna_the_brave_firefly.txt` — 7-page tale about a firefly who discovers her light.

---

## 🏗️ Architecture

```
storyverse/
├── backend/                    FastAPI · Python 3.11
│   ├── pipeline/
│   │   ├── text_extractor.py     PDF/TXT → page scenes (sentence-aware split)
│   │   ├── character_bible.py    Gemini → consistent character descriptions
│   │   ├── gemini_client.py      Scene analysis + T2I prompt generation
│   │   ├── text_to_image.py      FLUX.1-schnell + flux-IP-Adapter illustrations
│   │   ├── video_gen.py          Wan 2.2 I2V via HF Spaces
│   │   ├── tts.py                Edge TTS narration
│   │   ├── assembler.py          moviepy video + audio assembly
│   │   └── runner.py             Async pipeline orchestrator
│   ├── main.py                   REST API: upload / generate / status / serve
│   └── tests/                    38 tests · all passing
├── frontend/                   React · Vite · Framer Motion
│   └── src/
│       ├── components/           StoryViewer · UploadScreen · ProgressScreen …
│       └── hooks/                useBook · usePipelineStatus · useAmbientAudio
├── scripts/
│   ├── run_pipeline.py           CLI batch runner (overnight mode)
│   └── colab_pipeline.ipynb      ⭐ Full GPU pipeline on Google Colab T4
└── demo_data/                    Sample stories + pre-generated assets
```

---

## 🚀 Quick start

### Prerequisites
- Python 3.11 · Node 18+ · ffmpeg
- [Gemini API key](https://aistudio.google.com/app/apikey) — free, no billing required

### 1. Clone & configure
```bash
git clone https://github.com/BrutalCaeser/storyverse.git
cd storyverse
cp .env.example .env
# Open .env and add your GEMINI_API_KEY
```

### 2. Backend
```bash
# On macOS with an external ExFAT drive: venv must live on APFS
python3 -m venv ~/.venvs/storyverse
source ~/.venvs/storyverse/bin/activate
pip install -r requirements.txt

# Configure PostgreSQL in .env (see DATABASE_URL in .env.example)
alembic upgrade head

PYTHONPATH=backend uvicorn backend.main:app --port 8000 --reload --reload-dir backend
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

Open **http://localhost:5173**, drag in your story, hit **✨ Generate Story**.

---

## ⚡ GPU generation via Google Colab

HuggingFace ZeroGPU gives 100 free GPU-seconds/day — enough for 1–2 pages. For a full book, run the included Colab notebook instead. It loads models directly onto the Colab T4 GPU with no quota limits.

**Upload `scripts/colab_pipeline.ipynb` to [Google Colab](https://colab.research.google.com)**

| Step | Model | Runs on |
|------|-------|---------|
| Illustration | FLUX.1-schnell (sequential CPU offload) | Colab T4 |
| Animation | Stable Video Diffusion XT | Colab T4 |
| Narration | edge-tts | CPU |
| Assembly | moviepy | CPU |

When the notebook finishes, download the zip → unzip into `backend/outputs/` → book appears in the library instantly. No backend restart needed.

---

## 🤖 Models

| Task | Model | Cost |
|------|-------|------|
| Character design + scene analysis | Gemini 2.5 Flash | Free tier |
| Text-to-image | FLUX.1-schnell | Free (ZeroGPU / Colab) |
| Character consistency | InstantX/flux-IP-Adapter | Free (ZeroGPU) |
| Image-to-video | Wan 2.2 I2V A14B | Free (ZeroGPU) |
| Image-to-video (Colab) | Stable Video Diffusion XT | Free (Colab GPU) |
| Narration | Edge TTS `en-US-AriaNeural` | Free, no key |

---

## 🧪 Tests

```bash
PYTHONPATH=backend pytest backend/tests/ -v
# 38 passed in ~3s
```

---

## 📋 API

| Method | Endpoint | What it does |
|--------|----------|--------------|
| `POST` | `/api/upload` | Upload PDF/TXT + title → `{book_id, total_pages}` |
| `POST` | `/api/books/{id}/generate` | Start AI pipeline as background task |
| `GET`  | `/api/books/{id}/status` | Poll live progress |
| `GET`  | `/api/book/{id}` | Fetch book manifest (JSON) |
| `GET`  | `/api/books` | List all books in library |
| `POST` | `/api/projects` | Create a production project |
| `GET` | `/api/projects` | List projects |
| `GET` | `/api/projects/{id}` | Fetch a project |
| `PATCH` | `/api/projects/{id}` | Update a project |
| `DELETE` | `/api/projects/{id}` | Delete a project |
| `GET`  | `/outputs/{id}/page_NN.mp4` | Serve generated video files |

---

## 🗺️ Roadmap

- [ ] EPUB support
- [ ] Character image upload for stronger visual consistency (InstantID)
- [ ] Multi-language narration
- [ ] Shareable link / embeddable player
- [ ] Colab → backend live sync over ngrok

---

## 📄 License

MIT — build something magical.
