# AI Chatbot

Production-ready AI chatbot built with **Python 3.12**, **FastAPI**, **LangChain**, **LangGraph**, **ChromaDB**, **PostgreSQL**, and a **Streamlit** frontend.

## Features

- **Chat API** with sync JSON and SSE streaming responses
- **Conversation memory** persisted in PostgreSQL
- **RAG** – upload PDFs, chunk, embed, and retrieve from ChromaDB
- **Tool calling** – calculator and web search (DuckDuckGo)
- **Swappable LLM provider** via abstract provider interface (OpenAI default)
- **Structured logging** with structlog (JSON in production, console in dev)
- **Clean architecture** with dependency injection
- **Docker Compose** for full stack deployment
- **Unit tests** with pytest

## Architecture

```
┌─────────────┐     HTTP/SSE      ┌──────────────┐
│  Streamlit  │ ───────────────►  │   FastAPI    │
│  Frontend   │                   │   (api/)     │
└─────────────┘                   └──────┬───────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
             ┌────────────┐      ┌────────────┐      ┌────────────┐
             │  services/ │      │  agents/   │      │   rag/     │
             │ chat_service│────►│ LangGraph  │      │  ChromaDB  │
             └─────┬──────┘      └─────┬──────┘      └────────────┘
                   │                   │
                   ▼                   ▼
             ┌────────────┐      ┌────────────┐
             │  memory/   │      │  tools/    │
             │ PostgreSQL │      │ calc/search│
             └────────────┘      └────────────┘
```

### Module layout

| Module | Purpose |
|--------|---------|
| `app/` | Config, logging, FastAPI factory, DI wiring |
| `api/` | HTTP routes and Pydantic request/response schemas |
| `services/` | Business orchestration (chat, documents, LLM factory) |
| `agents/` | LangGraph ReAct agent with tool-calling loop |
| `memory/` | Conversation history load/save |
| `rag/` | PDF loading, chunking, ChromaDB retrieval |
| `tools/` | Calculator and web search LangChain tools |
| `prompts/` | System and RAG context templates |
| `models/` | Domain Pydantic models |
| `database/` | SQLAlchemy ORM, connection manager, repository |
| `tests/` | pytest unit tests |
| `frontend/` | Streamlit UI |

## Quick start (Docker)

1. **Clone and configure**

   ```bash
   cp .env.example .env
   # Edit .env and set OPENAI_API_KEY
   ```

2. **Start the stack**

   ```bash
   docker compose up --build
   ```

3. **Open the app**

   - Streamlit UI: http://localhost:8501
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

## Local development

### Prerequisites

- Python 3.12+
- PostgreSQL 16 (or use Docker for postgres only)

### Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Set OPENAI_API_KEY and DATABASE_URL in .env
```

### Run PostgreSQL (optional via Docker)

```bash
docker compose up postgres -d
```

### Run API

```bash
uvicorn run:app --reload --host 0.0.0.0 --port 8000
```

### Run Streamlit frontend

```bash
STREAMLIT_API_URL=http://localhost:8000 streamlit run frontend/streamlit_app.py
```

### Run tests

```bash
pytest -v
```

## API usage

### Chat (non-streaming)

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 25 * 4?", "use_rag": true}'
```

### Chat (streaming SSE)

```bash
curl -N -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "stream": true}'
```

### Upload PDF for RAG

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@document.pdf"
```

### List conversations

```bash
curl http://localhost:8000/api/v1/chat/conversations?user_id=default
```

## Configuration

All settings are loaded from `.env` (see `.env.example`):

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_MODEL` | Chat model (default: `gpt-4o-mini`) |
| `LLM_PROVIDER` | Provider name (`openai`) |
| `DATABASE_URL` | PostgreSQL async connection string |
| `CHROMA_PERSIST_DIR` | ChromaDB storage path |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | RAG chunking parameters |
| `RAG_TOP_K` | Number of chunks retrieved per query |

## Swapping the LLM provider

1. Implement `LLMProvider` in `services/llm/base.py`
2. Add your provider class under `services/llm/`
3. Register it in `services/llm/factory.py`
4. Set `LLM_PROVIDER` in `.env`

## License

MIT
