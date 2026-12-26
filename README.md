# AI Work Memory Engine

A prototype for turning exported team knowledge into searchable work context. The project combines a FastAPI service, PostgreSQL-backed keyword search, and ChromaDB semantic retrieval.

> **Project status:** Hackathon / portfolio prototype. The repository currently contains local JSON-export adapters, not authenticated live Slack, Microsoft Teams, or GitHub API integrations. It does not currently implement a knowledge graph or autonomous memory agents.

## What it does

- Stores imported knowledge records in PostgreSQL.
- Searches stored records with case-insensitive keyword matching.
- Retrieves semantically similar text from a persistent ChromaDB collection.
- Exposes the retrieval functions through FastAPI and its generated OpenAPI docs.
- Uses the `all-MiniLM-L6-v2` Sentence Transformers model to encode search queries and seed documents.

## Architecture

```mermaid
flowchart TD
    A[Local JSON exports] --> B[Connector adapters]
    B --> C[ingest.py]
    C --> D[(PostgreSQL)]
    D --> E[Keyword search API]
    F[Seed text documents] --> G[vector_store.py]
    G --> H[(ChromaDB)]
    I[Search query] --> J[Sentence Transformer]
    J --> H
    H --> K[Semantic search API]
    E --> L[FastAPI]
    K --> L
```

## Repository layout

```text
.
├── connectors/             # Local JSON-export readers (not live API clients)
├── tests/                  # Unit tests
├── database.py             # SQLAlchemy engine and session configuration
├── ingest.py               # Loads optional exported records into PostgreSQL
├── main.py                 # FastAPI application and search endpoints
├── models.py               # SQLAlchemy Knowledge model
├── search.py               # PostgreSQL keyword-search query
├── semantic_search.py      # Standalone semantic-search example
├── vector_store.py         # Seeds the ChromaDB collection
├── requirements.txt
└── .env.example
```

## Requirements

- Python 3.11 or 3.12
- PostgreSQL 14+ recommended for a shared relational database; SQLite is supported for a quick local run
- Internet access on first semantic-search use to download the embedding model

ChromaDB persists its local index under `./chroma_db`. The directory is generated locally and is intentionally not committed.

## Quick start

### 1. Create an environment

```bash
git clone https://github.com/Mohnaa/Microsoft-Build-AI.git
cd Microsoft-Build-AI
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure PostgreSQL

Create a database named `work_memory_engine`, then copy the example environment file:

```bash
cp .env.example .env
```

For a shared relational database, set `DATABASE_URL` in `.env` to your PostgreSQL connection string. Example:

```dotenv
DATABASE_URL=postgresql+psycopg2://postgres:your_password@localhost:5432/work_memory_engine
CHROMA_PATH=./chroma_db
```

If `DATABASE_URL` is not set, the application uses a local SQLite file (`work_memory.db`). The ingestion script uses the same configured database.

### 4. Initialise the vector collection

```bash
python vector_store.py
```

This inserts a small set of example knowledge snippets into ChromaDB. It is a demo dataset, not real company data.

### 5. Start the API

```bash
uvicorn main:app --reload
```

Open:
- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

## API

### `GET /health`

Returns a lightweight process health response.

### `GET /search?query=...`

Runs a case-insensitive substring search over the PostgreSQL `knowledge` table.

Example:

```bash
curl "http://127.0.0.1:8000/search?query=deployment"
```

### `GET /semantic-search?query=...`

Encodes the query with `all-MiniLM-L6-v2` and retrieves up to three nearest documents from ChromaDB.

Example:

```bash
curl "http://127.0.0.1:8000/semantic-search?query=How was the data pipeline designed?"
```

The semantic endpoint returns the matched document text, metadata (when present), and vector distance. It does not generate an LLM answer.

## Importing exported team data

The connector modules read JSON files from paths supplied through environment variables:

- `SLACK_EXPORT_PATH`
- `TEAMS_EXPORT_PATH`
- `GITHUB_EXPORT_PATH`

Each file should contain a JSON array of objects with these fields:

```json
[
  {
    "source": "slack",
    "author": "Example Author",
    "channel": "engineering",
    "content": "Deployment checklist was updated.",
    "timestamp": "2026-01-15T10:30:00Z"
  }
]
```

Set the relevant paths in `.env`, then run:

```bash
python ingest.py
```

These adapters load previously exported JSON. They do **not** authenticate with or fetch data directly from Slack, Teams, or GitHub. Only import data you are authorised to use, and do not commit private exports or credentials.

## Tests

Run the unit tests with:

```bash
pytest -q
```

The current tests cover the keyword-search query against an isolated in-memory SQLite database. They do not constitute an end-to-end test of a configured PostgreSQL or ChromaDB deployment.

## Evaluation notes

The retrieval experiment described in the accompanying project work used a six-query synthetic evaluation set. Treat those results as a small offline experiment, not as a general production benchmark. Re-run and expand the evaluation set before making broader retrieval-quality claims.

## Current limitations

- Connector modules consume local JSON exports; live OAuth/API integrations are not implemented.
- Keyword search is substring matching, not full-text search.
- Semantic retrieval depends on a populated ChromaDB collection.
- There is no LLM answer-generation layer, knowledge graph, multi-user authorisation, or production deployment configuration.
- The ingestion script appends imported rows; it does not yet deduplicate repeated imports.

## Roadmap

1. Add repeatable ingestion with stable source IDs and deduplication.
2. Add pagination, filters, and structured response models to search endpoints.
3. Add retrieval evaluation with a larger, versioned benchmark dataset.
4. Implement authenticated source integrations with least-privilege scopes.
5. Add observability, deployment automation, and integration tests.

## Author

**Mohnaa Ghosh** — [GitHub](https://github.com/Mohnaa)
