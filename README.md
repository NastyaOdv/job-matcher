# Job Matcher

Upload a resume, sync real remote jobs, and let the pipeline find your best fit — Job Matcher is a FastAPI backend that ingests CVs (PDF/DOCX), fetches live listings from Remotive, and orchestrates asynchronous matching through Kafka and PostgreSQL with pgvector embeddings.

## Features

- **Resume Upload API**: Accept PDF and DOCX files, persist metadata, and spawn processing tasks automatically
- **Task Status API**: Poll any task by ID — track `pending`, `processing`, `completed`, or `failed` with JSONB results
- **Vector-Ready Storage**: PostgreSQL + pgvector (`384`-dim embeddings) for semantic CV representation
- **Live Job Ingestion**: Pull remote jobs from the Remotive public API with HTML-cleaned descriptions
- **Event-Driven Pipeline**: Publish CV tasks and job listings to Kafka topics for decoupled downstream workers
- **Environment-Based Config**: Database, Remotive URL, and upload directory loaded from `.env` via Pydantic Settings
- **REST API**: FastAPI with Swagger UI, pagination, CORS, ORJSON responses, and request correlation IDs
- **Async-First Stack**: SQLAlchemy 2.0 async sessions, non-blocking HTTP via aiohttp, thread-offloaded Kafka I/O

## Tech Stack

- **Backend**: FastAPI, Uvicorn, ORJSON
- **Database**: PostgreSQL 16 + pgvector (async SQLAlchemy 2.0, Alembic migrations)
- **Messaging**: Kafka (kafka-python producer)
- **Job Source**: Remotive Remote Jobs API
- **File Handling**: aiofiles, python-multipart (PDF/DOCX upload)
- **Config**: pydantic-settings, python-dotenv
- **Tooling**: uv, pytest, pre-commit
- **Deployment**: Docker Compose (PostgreSQL, Kafka, Zookeeper)

## Philosophy & Motivation

Most job-matching demos use static CSV files or hard-coded listings. Job Matcher pulls **live data** from Remotive — a real API with rich HTML descriptions, categories, and company metadata — then normalizes that content before publishing to Kafka. CV processing is intentionally **decoupled**: the API only stores the file, creates a task, and emits an event; heavy work (parsing, embedding, matching) happens asynchronously. Clients poll `GET /api/tasks/{id}` to follow progress without blocking the upload flow. pgvector embeddings make the data model ready for semantic similarity without bolting on a separate search engine on day one.

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Docker Desktop installed and running

### Installation

1. Start infrastructure (PostgreSQL, Kafka, Zookeeper):

```bash
docker compose up -d
```

2. Create a `.env` file in the project root:

```env
DB_USERNAME=postgres
DB_PASSWORD=0805
DB_DATABASE=job-match
DB_HOST=localhost
DB_PORT=5433

REMOTIVE_URL=https://remotive.com/api/remote-jobs?limit=100
UPLOAD_DIR=C:\Users\nastya\cvs
```

Settings classes in `src/conf/config.py` use env prefixes: `DB_*`, `REMOTIVE_*`, `UPLOAD_*`.

3. Install dependencies and run migrations:

```bash
uv sync
uv run alembic upgrade head
```

4. Start the API:

```bash
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

5. Access the API:

- **Swagger UI**: http://localhost:8000/api/docs
- **Health check**: http://localhost:8000/health

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/cv` | Upload resume (PDF/DOCX), create CV + task, publish to Kafka (`cv_tasks`) |
| `GET` | `/api/tasks/{task_id}` | Get task by ID (status, result, best match) |
| `GET` | `/api/jobs/remotive` | Fetch jobs from Remotive, clean descriptions, publish to Kafka (`job`) |

## API Examples

### Testing via Swagger UI

#### Upload a resume

1. Open http://localhost:8000/api/docs
2. Find **POST /api/cv**
3. Click **Try it out**
4. Under `file`, choose a `.pdf` or `.docx` resume
5. Click **Execute**
6. Confirm `201 Created` — note the `id` in the response (this is your `task_id`)
7. A `cv_tasks` event is published to Kafka for downstream processing

#### Get task by ID

1. Find **GET /api/tasks/{task_id}**
2. Click **Try it out**
3. Enter the `task_id` from the upload response (e.g. `1`)
4. Click **Execute**
5. Review `status`, `result`, and `best_choice_id` — poll again while status is `pending` or `processing`

#### Sync jobs from Remotive

1. Find **GET /api/jobs/remotive**
2. Click **Try it out** → **Execute**
3. Wait for the response — a list of cleaned `RemotiveJob` objects
4. Each job is published to the Kafka `job` topic as it is processed


## Environment Variables

| Variable | Prefix | Description |
|----------|--------|-------------|
| `DB_USERNAME` | `DB_` | PostgreSQL user |
| `DB_PASSWORD` | `DB_` | PostgreSQL password |
| `DB_DATABASE` | `DB_` | Database name |
| `DB_HOST` | `DB_` | Database host |
| `DB_PORT` | `DB_` | Database port |
| `REMOTIVE_URL` | `REMOTIVE_` | Remotive API endpoint |
| `UPLOAD_DIR` | `UPLOAD_` | Local directory for uploaded CV files |

## Kafka Topics

| Topic | Producer | Payload | Purpose |
|-------|----------|---------|---------|
| `cv_tasks` | `POST /api/cv` | `task_id`, `cv_id`, `file_path` | Trigger CV parsing, embedding, and matching |
| `job` | `GET /api/jobs/remotive` | Job object | Feed job catalog into the matching pipeline |

Bootstrap server defaults to `localhost:9092` (see `src/services/kafka_producer.py`).

## Task Lifecycle

| Status | Meaning |
|--------|---------|
| **pending** | CV uploaded, task created, event queued |
| **processing** | Worker is parsing / embedding / matching |
| **completed** | Match finished — `result` (JSONB) and optional `best_choice_id` set |
| **failed** | Processing error recorded |

## Docker Services

The local stack runs as a multi-container setup:

| Service | Image | Port | Role |
|---------|-------|------|------|
| **postgres** | `pgvector/pgvector:pg16` | `5433` | Primary database with vector extension |
| **kafka** | `confluentinc/cp-kafka:7.4.0` | `9092` | Message broker |
| **zookeeper** | `confluentinc/cp-zookeeper:7.4.0` | `2181` | Kafka coordination |

### Basic Commands

```bash
# Start all services
docker compose up -d

# Stop all services
docker compose down

# View logs
docker compose logs -f postgres
docker compose logs -f kafka
```

## Project Structure

```
job-matcher/
├── alembic/              # database migrations
├── src/
│   ├── app.py            # FastAPI app, middleware, lifespan
│   ├── main.py           # ASGI entry point
│   ├── conf/             # DB, Remotive, Upload settings
│   ├── routes/           # /api/cv, /api/jobs, /api/tasks
│   ├── services/         # Kafka, Remotive, file processing
│   ├── repositories/     # async DB access
│   └── models/           # SQLAlchemy + Pydantic schemas
├── docker-compose.yml
├── pyproject.toml
└── uv.lock
```

## Built With

- FastAPI for the REST API and OpenAPI documentation
- SQLAlchemy 2.0 (async) + Alembic for schema management
- PostgreSQL 16 + pgvector for relational and vector storage
- Kafka for event-driven CV and job processing
- Remotive API for live remote job listings
- pydantic-settings for typed environment configuration
- aiohttp, aiofiles, and BeautifulSoup for HTTP and text cleanup
- uv for fast, reproducible dependency management
- Docker Compose for local infrastructure

## Author

Anastasiia Odyntsova
