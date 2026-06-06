# ScalpX - Advanced Intraday Scalping Intelligence Terminal

## 1. System Architecture

ScalpX is designed as a high-performance, modular, and event-driven intraday trading terminal. The system prioritizes low-latency market data processing, real-time analytics, and a responsive frontend interface.

### High-Level Architecture Flow

```
[Upstox Market Feed (WebSocket/REST)]
        |
        v
[Ingestion Layer (FastAPI / WebSockets)]
        |
        +---> [Redis Streams / Event Bus] <---+
        |                                     |
        v                                     v
[TimescaleDB (Raw/Agg Data)]         [Analytics Engine (Workers)]
                                              |
                                              | (RVOL, VWAP, Score, etc.)
                                              v
                                     [Signal/Alert Engine]
                                              |
                                              v
                                   [WebSocket Broadcast Layer]
                                              |
                                              v
                                [Next.js Client (Trading Terminal UI)]
```

### Components

*   **Frontend (Next.js App Router):** React-based trading terminal using Tailwind CSS, ShadCN UI, lightweight charts, and AG Grid for high-performance watchlists. Connects via WebSockets for sub-second updates.
*   **Backend API (FastAPI):** Handles HTTP requests for configuration, broker authentication, universe management, and historical data retrieval.
*   **Ingestion Layer:** Connects to Upstox WebSocket API, normalizes tick data, and pushes events to Redis Streams.
*   **Analytics Engine:** Consumes Redis Streams, calculates real-time metrics (Opportunity Score, RVOL, VWAP, Volatility, Imbalance), and publishes results back to Redis/WebSockets.
*   **Database (TimescaleDB):** Optimized PostgreSQL for time-series data. Stores ticks, aggregates, historical EOD data, user settings, and broker session info.
*   **Cache & Message Broker (Redis):** Handles transient state, session caching, and inter-service messaging (Redis Streams or Pub/Sub).

---

## 2. Database Schema (TimescaleDB)

### Relational Tables

**`broker_sessions`**
*   `id` (UUID, PK)
*   `broker_name` (VARCHAR, e.g., "upstox")
*   `access_token` (TEXT)
*   `refresh_token` (TEXT)
*   `expires_at` (TIMESTAMP)
*   `status` (VARCHAR: CONNECTED, EXPIRED, DISCONNECTED)
*   `created_at`, `updated_at` (TIMESTAMP)

**`instruments` (Master)**
*   `instrument_key` (VARCHAR, PK) - Upstox identifier
*   `symbol` (VARCHAR, Index)
*   `name` (VARCHAR)
*   `exchange` (VARCHAR)
*   `instrument_type` (VARCHAR: EQ, FUT, OPT)
*   `lot_size` (INT)
*   `tick_size` (FLOAT)
*   `last_update` (DATE)

**`universe_config`**
*   `id` (INT, PK)
*   `mode` (VARCHAR: DYNAMIC_TOP100, NIFTY50, etc.)
*   `active_symbols` (JSONB - list of symbols currently tracked)
*   `updated_at` (TIMESTAMP)

### TimescaleDB Hypertables (Time-Series)

**`market_ticks`** (Partitioned by `timestamp`, 90-day retention)
*   `time` (TIMESTAMPTZ, PK)
*   `instrument_key` (VARCHAR, PK, FK to `instruments`)
*   `ltp` (FLOAT)
*   `volume` (INT) - Trade volume
*   `bid_1` to `bid_5` (FLOAT)
*   `ask_1` to `ask_5` (FLOAT)
*   `bid_qty_1` to `bid_qty_5` (INT)
*   `ask_qty_1` to `ask_qty_5` (INT)

**`historical_eod`** (Partitioned by `date`, Unlimited retention)
*   `date` (DATE, PK)
*   `instrument_key` (VARCHAR, PK)
*   `open`, `high`, `low`, `close` (FLOAT)
*   `volume` (BIGINT)
*   `atr_20` (FLOAT)
*   `avg_vol_20` (BIGINT)

**`analytics_1m_aggregates`** (Continuous Aggregate)
*   `bucket_1m` (TIMESTAMPTZ)
*   `instrument_key` (VARCHAR)
*   `vwap` (FLOAT)
*   `rvol` (FLOAT)
*   `opportunity_score` (FLOAT)
*   `delta` (FLOAT)

---

## 3. Service Architecture

*   **`api_server`:** FastAPI process serving REST endpoints.
*   **`ws_server`:** Dedicated FastAPI/Uvicorn process for managing frontend WebSocket connections and broadcasting.
*   **`ingestion_worker`:** Connects to Upstox WS, parses protobuf/JSON, writes to Redis Stream (`stream:ticks`), and batches writes to TimescaleDB.
*   **`analytics_worker`:** Reads from `stream:ticks`. Computes RVOL, Opportunity Score, VWAP. Writes results to Redis Pub/Sub (`channel:analytics`) for the `ws_server`.
*   **`cron_scheduler`:** Nightly jobs (e.g., Celery or APScheduler) to fetch EOD data, recalculate the `DYNAMIC_TOP100` universe, and update the instrument master.

---

## 4. API & WebSocket Contracts

### REST API Contracts (`/api/v1`)

*   `GET /auth/broker/status` -> Returns current broker connection status.
*   `GET /auth/broker/login-url` -> Returns Upstox OAuth URL.
*   `POST /auth/broker/callback` -> Handles OAuth redirect code, exchanges for token.
*   `GET /universe` -> Gets current tracking universe and mode.
*   `POST /universe/mode` -> Sets mode (e.g., `DYNAMIC_TOP100`).
*   `GET /instruments/search?q=HDFC` -> Symbol search.

### WebSocket Contracts (`/ws/v1/terminal`)

**Client to Server:**
```json
{
  "action": "subscribe",
  "topics": ["ticks:all", "analytics:all", "alerts"]
}
```

**Server to Client (Tick Update):**
```json
{
  "topic": "ticks",
  "data": {
    "symbol": "RELIANCE",
    "ltp": 2500.5,
    "volume": 150000,
    "timestamp": 1715000000
  }
}
```

**Server to Client (Analytics Update):**
```json
{
  "topic": "analytics",
  "data": {
    "symbol": "RELIANCE",
    "opportunity_score": 85.5,
    "rvol": 3.2,
    "vwap_dist": 0.5,
    "signal": "LONG"
  }
}
```

---

## 5. Folder Structure

```
scalpx/
├── docker-compose.yml
├── .env.example
├── frontend/                 # Next.js App Router
│   ├── src/
│   │   ├── app/              # Routes (page.tsx, layout.tsx)
│   │   ├── components/       # UI Components (Charts, Tables)
│   │   ├── lib/              # Utils, WS client, API client
│   │   └── store/            # State management (Zustand)
│   ├── package.json
│   └── Dockerfile
├── backend/                  # Python FastAPI & Workers
│   ├── src/
│   │   ├── api/              # REST Endpoints
│   │   ├── core/             # Config, Security
│   │   ├── db/               # SQLAlchemy, TimescaleDB models
│   │   ├── services/         # Business logic (Auth, Universe)
│   │   ├── workers/          # Ingestion, Analytics, Cron
│   │   └── main.py           # Application entrypoint
│   ├── requirements.txt
│   └── Dockerfile
└── db/                       # Database initialization scripts
    └── init.sql
```

---

## 6. Docker Architecture

*   **`db`:** `timescale/timescaledb:latest-pg15` (PostgreSQL with TimescaleDB). Port: 5432.
*   **`redis`:** `redis:alpine`. Port: 6379.
*   **`backend-api`:** FastAPI REST server. Port: 8000.
*   **`backend-ws`:** FastAPI WebSocket server. Port: 8001.
*   **`worker-ingest`:** Python background process for Upstox feed.
*   **`worker-analytics`:** Python background process for math/scoring.
*   **`frontend`:** Next.js development server. Port: 3000.

---

## 7. Milestone Implementation Plan

### Milestone 1: Data + Scanner + Opportunity Score (Current Focus)
1.  **Infrastructure:** Setup Docker, TimescaleDB, Redis, and empty backend/frontend projects.
2.  **Core Backend:** Implement generic Broker Auth service, Upstox OAuth, and Instrument Master sync.
3.  **Data Ingestion:** Build Upstox WS client, Redis Streams publisher, and TimescaleDB persister.
4.  **Analytics Engine (V1):** Calculate RVOL, VWAP, Volatility, and the composite Opportunity Score based on ticks. Implement dynamic universe selection.
5.  **Frontend Terminal:** Build Next.js UI, WebSocket client, Broker Status page, real-time Scanner Table (AG Grid), and Heatmap.

### Milestone 2: Order Flow + Correlation + Alerts (Scaffolding Phase)
*   Add orderbook tracking to Ingestion layer.
*   Add Delta, Bid/Ask imbalance to Analytics worker.
*   Create Alert Engine service and broadcast alerts via WS.

### Milestone 3: AI Ranking + Execution Assistant
*   Integrate Gemini/OpenAI API into Analytics Engine for final scoring.
*   Add Execution Assistant UI component and risk calculation logic.

### Milestone 4: Footprint + Institutional Flow + Auto Trading
*   Advanced chart integrations (Footprint).
*   Add Auto-trading executor service mapping signals to Upstox Order API.
