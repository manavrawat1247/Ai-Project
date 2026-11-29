# Backbenchers Café

> *"Coffee for people who were never interested in sitting in the front row."*

A motion-driven, art-directed café web experience paired with a Python backend and a lightweight 1-billion-parameter local AI Order Assistant powered by **Ollama** (`gemma3:1b`, with optional HuggingFace `cerebras/Cerebras-GPT-1B` support).

---

## Contributors

- **Anubhav Jain** – Presentation and project documentation (Project Lead & Architecture)
- **Yugank Sharma** – UI/UX and brand visual design (Front-end Engineer)
- **Manav Rawat** – Website development and deployment (DevOps & Deployment)
- **Shriman Nautiyal** – AI integration log and AI documentation (AI Integration & Documentation)
- **Shivam Rawat** – Performance tester (QA & Testing)
- **Tushar Singh Bisht** – Backend development (Back-end Engineer)
- **Manav Rawat** – Backend development (Back-end Engineer)

---

## Features

- **Editorial Motion Frontend** (`frontend/index.html`): Cinematic intro, parallax hero with steam, marquee, interactive coffee-break cup, photo-led filterable menu, pinned *From Bean to Backbench* scroll sequence, story timeline, horizontal photo gallery, seat picker, cart drawer, and floating chatbot.
- **Python Backend** (`backend/server.py`): Serves the frontend and provides REST APIs with JSONL persistence (`backend/data/`):
  - `GET /health` — Server & LLM status
  - `GET /api/menu` — Full café menu JSON
  - `POST /orders` & `GET /api/orders` — Place & inspect orders (with generated order ID)
  - `POST /feedback` & `GET /api/feedback` — Submit & inspect contact form messages
  - `POST /llm` — AI Barista chat endpoint with conversation history
  - `GET /docs` — Endpoint directory
- **Local AI Order Assistant** (`backend/llm/model.py`): Connects to local **Ollama** (`gemma3:1b`, ~815 MB, lightweight enough for any device) and is strictly scoped to Backbenchers Café orders, menu items, seats, and hours (rejecting off-topic queries like math/homework), with an automatic café fallback if the local model server is offline.

---

## Setup & Installation

### Prerequisites

| Platform | Required Tools |
|----------|----------------|
| **macOS** | • **Python 3.9+** (`brew install python` or Xcode Command Line Tools)<br>• **Ollama** (`brew install ollama` or download from [ollama.com](https://ollama.com))<br>• **Git** |
| **Windows** | • **Python 3.9+** (download from [python.org](https://www.python.org) — check *"Add Python to PATH"*)<br>• **Ollama** (download Windows installer from [ollama.com](https://ollama.com))<br>• **Git** (from [git-scm.com](https://git-scm.com)) |

---

### 1. Install the Local LLM (macOS & Windows)

1. Start Ollama (on macOS/Windows it runs automatically in the background after installation, or run `ollama serve` in a terminal).
2. Pull the lightweight 1-billion-parameter local model (`gemma3:1b`, ~815 MB):
   ```bash
   ollama pull gemma3:1b
   ```
3. Verify the model is installed:
   ```bash
   ollama list
   ```

*(Optional)* To use a different Ollama model, set `LLM_MODEL` before starting the server. To use HuggingFace `cerebras/Cerebras-GPT-1B` instead, uncomment the optional packages in `backend/requirements.txt` and set `LLM_BACKEND=transformers`.

---

### 2. Backend Setup

#### macOS / Linux
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 server.py
```

#### Windows (PowerShell / Command Prompt)
```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

The server will start on **http://localhost:8000** and serve both the website and all backend APIs.

---

## Testing

Run backend tests from the `backend` directory:

```bash
pytest -q
```

Quick manual API check:
```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/llm -H "Content-Type: application/json" -d '{"prompt":"What coffee should I order?"}'
```

---

## License

Specify the license here.
