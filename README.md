# 🎨 PromptCanvas

**AI-First Natural Language Image Editing Platform with Semantic Vector Search**

Upload photos, describe edits in plain English, track an immutable version tree with thumbnails, and search your entire library using natural language (e.g. *"photos with a beach"*, *"dark moody portraits"*, *"sunset at the mountains"*).

**Status: Week 3 Complete** — Fast FAISS vector database integration, hybrid semantic + lexical search engine, batch embedding re-indexing, structured version tracking with lineage paths, and multi-provider AI gateway.

---

## 🌟 Key Features

### 1. Natural Language Image Search & Vector DB
* **FAISS Vector Store (`src/vector_store.py`)**: Sub-millisecond dense vector indexing using `IndexFlatIP` with L2 normalization (exact cosine similarity), with automatic JSON/NumPy fallback.
* **Hybrid Search Modes**:
  * **Hybrid (FAISS + Keyword)**: Combines dense vector similarity ($60\%$) with stemmed keyword matching ($40\%$).
  * **Semantic Only**: Pure vector embedding retrieval for conceptual and mood queries.
  * **Keyword Only**: Exact lexical matching across captions, AI-generated tags, and filenames.
* **Tag Filtering**: Dynamic tag multi-select pills derived from AI-generated image tags.
* **Batch Re-indexing**: One-click in-app or CLI tool to generate missing vector embeddings across the entire library.

### 2. Conversational Editing & Two-Stage Prompt Engine
* **Two-Stage Edit Pipeline**:
  * **Stage 1 (Vision Planner LLM)**: Grounded in visual anchors, isolates the target subject, and generates an invariant preservation whitelist.
  * **Stage 2 (Prompt Compiler)**: Injects lighting continuity, perspective, grain matching, and negative safety constraints.
* **10 Instant One-Click Presets**: *Remove background*, *Studio backdrop*, *Remove clutter*, *Remove people*, *Auto enhance*, *Vivid colours*, *Black & white*, *Golden hour*, *Blur background*, and *Cartoon style*.
* **Custom Natural Language Edits**: Free-form natural language instructions (*"add a vintage car parked on the gravel road"*).

### 3. Non-Destructive Version Tree & Audit Trail
* **Immutable Branching**: Edits never overwrite past iterations. Restoring an earlier version leaves history intact and branches forward.
* **Lineage Breadcrumbs**: Visual breadcrumbs showing the exact ancestry: `Original → v1 (Remove Background) → v2 (Golden Hour)`.
* **Before / After Diff**: Interactive comparison tab to verify subject fidelity and detect generative drift.
* **Telemetry**: Displays pixel dimensions ($W \times H$), file size (KB/MB), and generative model latency ($s$).

### 4. Multi-Provider AI Architecture
* **OpenRouter Gateway**: Seamlessly route both Google Gemini (`google/gemini-2.5-flash`) and OpenAI (`openai/gpt-4o-mini`) using a single OpenRouter key.
* **Google Gemini**: Direct integration via `google-genai` (Nano Banana image models).
* **OpenAI**: Direct integration via `openai` SDK (`gpt-4o-mini`, `gpt-image-1`).
* **Offline Demo Mode**: Zero-credit fallback running local PIL filters for local test environments.

---

## 🚀 Quickstart & Local Setup

### 1. Set up the project

Windows PowerShell:
```bash
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS / Linux:
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Configure an AI provider

Create a local `.env` file in the project root and add the key for the provider you want to use:
```bash
OPENROUTER_API_KEY=
# Or use a direct provider key:
# GEMINI_API_KEY=
# OPENAI_API_KEY=
```

Keep `.env` private; it is ignored by Git. Never put a real key in source files, `.env.example`, screenshots, or deployment configuration. If using `.env.example` as a starting point, verify that its values are blank placeholders first. When deploying, use the host's encrypted secrets manager instead of uploading `.env`.

With no key configured, the platform starts in offline **Demo Mode**.

### 3. Launch the Web Application

```bash
python -m streamlit run app.py
```

Open your browser to `http://localhost:8501`.

---

## 🧪 Testing & Developer Tooling

### Run Automated Unit Tests

PromptCanvas includes 33 unit tests covering vector storage, SQLite branching, OpenRouter routing, search ranking, and prompt planning:

```bash
pytest -v
```

### Data and deployment limits

The app stores originals, generated versions, the SQLite library, and search indexes under `data/` by default. Set `DATA_DIR` to another writable directory to change that location. The current architecture is local-file/SQLite based and has no user authentication or remote object storage. Treat hosted deployments as private, single-user workspaces; do not expose them as a public multi-user service or store sensitive images without adding appropriate access control and durable storage.

## ☁️ Deployment

### Streamlit Community Cloud (private demo)

Streamlit Community Cloud is the lowest-friction option for a demo. Its local filesystem is ephemeral, so uploads and edit history may be lost when the app restarts or redeploys. Do not use it as the only copy of important images or as a durable production library.

1. Push the project to your destination GitHub repository, ensuring `.env` and `.streamlit/secrets.toml` are not staged.
2. In Streamlit Community Cloud, create an app from that repository and select `app.py` as the main file.
3. Add the required provider key under the app's **Settings → Secrets**. For OpenRouter:
   ```toml
   OPENROUTER_API_KEY = "your-key"
   ```
   Alternatively, configure `GEMINI_API_KEY` or `OPENAI_API_KEY` for a direct provider.
4. Deploy. The app installs dependencies from `requirements.txt` and starts through Streamlit's standard entry point.
5. Use **Manage app → Reboot** after changing secrets. Keep the app private and test with disposable images.

For a durable private deployment, use a host that provides a persistent disk mounted to the app and set `DATA_DIR` to that mount. Keep the service behind access control and TLS. The current app is not multi-tenant and does not implement authentication, cloud object storage, or database backups, so those capabilities must be added before offering a public production service.

### Deployment configuration

The repository includes `.streamlit/config.toml` for a headless server on port `8501`. On platforms that provide a `PORT` environment variable, use:

```bash
python -m streamlit run app.py --server.address 0.0.0.0 --server.port "$PORT"
```

For local development, `python -m streamlit run app.py` uses the configured port. Do not commit provider credentials or a populated `.streamlit/secrets.toml`.

### Troubleshooting

* **Provider unavailable:** check the selected provider and its key in `.env` (local) or the host's secrets settings (deployed), then restart the app.
* **FAISS installation fails:** install using a supported Python version and platform wheel; the vector store has a NumPy/JSON fallback when FAISS is unavailable.
* **Uploads disappear after restart:** this is expected on ephemeral filesystems. Use a persistent disk and set `DATA_DIR` to its mount path.
* **Port or bind errors:** use the platform-provided `PORT` and bind to `0.0.0.0`.
* **Unexpected AI output or provider errors:** retry in Demo Mode to verify local UI behavior; Demo Mode does not call an image-generation model.

### Prompt Engineering Playground CLI

Inspect the prompt transformation pipeline without calling paid image generation models:

```bash
python scripts/prompt_playground.py "remove the background and light with golden hour"
```

### Batch Embedding Re-indexer CLI

Generate vector embeddings for all uploaded images in batch:

```bash
python scripts/reindex_embeddings.py
```

To force-refresh existing embeddings:

```bash
python scripts/reindex_embeddings.py --force
```

---

## 🏗️ Architecture & Project Layout

```
promptcanvas/
├── app.py                      # Streamlit UI (Library, Search, Detail/Edit, History)
├── requirements.txt            # Core dependencies (streamlit, faiss, pillow, openai, etc.)
├── .env.example                # Template configuration
├── src/
│   ├── exceptions.py           # Structured typed exceptions (Validation, Storage, NotFound)
│   ├── vector_store.py         # FAISS vector store with JSON/NumPy fallback
│   ├── storage.py              # SQLite (library.db) + atomic file storage + version tree
│   ├── search.py               # Hybrid semantic + lexical ranking engine
│   ├── services.py             # Business logic (ingest, edit, reindex, version restore)
│   ├── prompts.py              # Prompt templates, presets, and loose JSON parser
│   └── ai/
│       ├── base.py             # Abstract AIProvider interface (vision_text, edit_image, embed)
│       ├── factory.py          # Provider factory (OpenRouter, Gemini, OpenAI, Demo)
│       ├── openrouter_provider.py # OpenRouter unified API gateway
│       ├── gemini_provider.py  # Google Gemini SDK provider
│       ├── openai_provider.py  # OpenAI SDK provider
│       └── mock_provider.py    # Offline filter-based demo provider
├── scripts/
│   ├── prompt_playground.py    # Zero-cost CLI prompt inspection
│   └── reindex_embeddings.py   # Batch vector embedding generator
├── tests/
│   ├── test_core.py            # Core engine, storage, and prompt tests
│   ├── test_openrouter.py      # OpenRouter API client integration tests
│   └── test_vector_store.py    # FAISS vector store & version lineage tests
└── docs/
    ├── ARCHITECTURE.md         # Detailed system design, data flow & Mermaid diagrams
    ├── API_AND_PROMPTS.md      # API selection rationale & prompt engineering guide
    └── PRESENTATION_DECK.md    # 12-slide executive presentation outline
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full architectural diagrams and data flow details.

---

## 🗺️ Roadmap

- [x] **Week 1**: Foundational storage, SQLite schema, image normalization, basic Streamlit UI.
- [x] **Week 2**: AI photo editing pipeline, Two-Stage Vision Planner, 10 presets, immutable version history.
- [x] **Week 3**: FAISS vector database, hybrid natural language search, batch re-indexing CLI, lineage tracking, and error handling.
- [ ] **Week 4**: Cloud storage migration (AWS S3 / Cloudflare R2), multi-tenant user authentication, and Streamlit Cloud production deployment.
