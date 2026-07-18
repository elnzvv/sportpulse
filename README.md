# 🏆 SportPulse — AI-Powered Sports News Assistant

SportPulse is an AI assistant that answers sports-related questions using **real, retrieved news** instead of relying on an LLM's memory. Built around a Retrieval-Augmented Generation (RAG) pipeline, it grounds every answer in actual news content and returns the original sources alongside the response — so users can verify the information themselves instead of just trusting the model.

> Ask "What happened in yesterday's match?" or "Any recent transfer news?" and get a concise, source-backed answer — not a hallucinated guess.

---

## ✨ Features

- **Semantic Search** — Questions are embedded and matched against a vector database of news articles based on meaning, not just keyword overlap.
- **RAG Pipeline** — Relevant news excerpts are retrieved first, then used to ground the LLM's answer, significantly reducing hallucination.
- **LLM Reasoning** — A Groq-hosted Llama-3.1 model, orchestrated with LangChain, synthesizes retrieved context into a clear, human-readable answer.
- **Multilingual Handling** — Automatically detects the language of the question and responds in the same language.
- **Source Transparency** — Every answer includes the original article links it was generated from.
- **Automated Data Ingestion (n8n)** — A multi-source workflow (BBC, football API, The Guardian) fetches, parses, and normalizes news automatically, then pushes it into the backend — no manual scraping required.
- **Context Optimization** — Retrieved excerpts are trimmed and structured before being sent to the LLM, keeping responses fast and token-efficient.

---

## 🧠 How It Works

```
User Question
     │
     ▼
Semantic Search (Vector DB) ──► Top-K relevant news excerpts
     │
     ▼
Context Formatting (trim + structure)
     │
     ▼
LangChain Prompt → Groq LLM (Llama-3.1)
     │
     ▼
Grounded Answer + Source Links
```

News ingestion runs independently via an **n8n** workflow:

```
Trigger
  ├─► HTTP Request (BBC RSS) → XML to JSON
  ├─► HTTP Request (Football API) → Parse
  └─► HTTP Request (The Guardian) → Loop → Parse
        │
        ▼
      Merge → Normalize → Loop → POST to Backend API
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI (async) |
| Orchestration | LangChain |
| LLM Inference | Groq API (Llama-3.1) |
| Retrieval | Vector database + semantic embeddings |
| Database | PostgreSQL |
| Automation / Data Ingestion | n8n |
| Deployment | Docker, server-hosted |

*(Update this table with the exact vector DB / embedding model you used, if not already accurate.)*

---

## 📂 Project Structure

```
app/
├── frontend/
│   └── index.html
├── models/
├── __init__.py
├── database.py
├── main.py
├── rag_chain.py
└── vectorstore.py
.github/
└── workflows/
    └── deploy.yml
docker-compose.yml
Dockerfile
requirements.txt
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- A Groq API key
- PostgreSQL instance (or use the provided Docker Compose setup)

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/sportpulse.git
cd sportpulse
```

### 2. Set up environment variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key
API_SECRET_KEY=your_api_secret_key
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run with Docker
```bash
docker-compose up --build
```

Or run locally:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/news` | Add a news article to the database |
| `POST` | `/ask` | Ask a question and get an AI-generated, source-backed answer |

*(Update endpoint list to match your actual `main.py` routes.)*

---

## 🔮 Roadmap

- [ ] Add more news sources to the n8n ingestion pipeline
- [ ] Add caching for frequent queries
- [ ] Improve retrieval ranking with hybrid search (keyword + semantic)
- [ ] Build a richer frontend UI

---

## 🙏 Acknowledgements

Special thanks to my mentor for the guidance and support throughout this project.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
