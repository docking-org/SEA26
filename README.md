# SEA Web Server

A web application for running [Similarity Ensemble Approach (SEA)](https://sea.bkslab.org/) searches and viewing results. SEA relates proteins based on the set-wise chemical similarity among their ligands and can be used to rapidly search large compound databases and build cross-target similarity maps.

Provided by the [Shoichet Laboratory](https://bkslab.org) in the Department of Pharmaceutical Chemistry at the University of California, San Francisco (UCSF).


## Architecture

| Service | Description |
|---|---|
| **web** | FastAPI backend serving the API and (in production) the built React frontend |
| **redis** | Message broker and result backend for Celery |
| **redisworker** | Celery worker processing SEA scoring tasks across 4 priority queues (`sea-slot-0` through `sea-slot-3`) |
| **redisbeat** | Celery beat scheduler for periodic tasks: hourly job cleanup and 15-minute stuck job resubmission |
| **boltzworker-gpu{0-3}** | Per-GPU Celery workers running Boltz2 structure predictions; each listens on `boltz-gpu{n}` (manual) and `boltz-gpu{n}-auto` (auto-queued from SEA results) queues |
| **frontend** | Vite dev server with HMR (development only) |

## Prerequisites

- Docker and Docker Compose
- NVIDIA GPUs with Docker GPU support for Boltz2 structure prediction
- One or more prepared ChEMBL datasets (see [Dataset Setup](#dataset-setup))

## Dataset Setup

Datasets are auto-discovered from subdirectories of `SEA_DATASETS_BASE`. Any subdirectory containing a `gev_params_tc*.tsv` file is treated as a valid dataset, keyed by its directory name (e.g. `36`, `37`).

```
SEA_DATASETS_BASE/
├── 36/  
│   ├── gev_params_tc0.29_bw0.25.tsv
│   ├── HUMAN/
│   │   └── *.tsv
│   └── ...
└── 37/
    ├── gev_params_tc0.29_bw0.25.tsv
    └── ...
```

To add a new ChEMBL version, copy a prepared dataset directory into `SEA_DATASETS_BASE` — no config changes needed.

The highest numeric version is used as the default. Override with `CHEMBL_DEFAULT_VERSION`.

To bypass auto-discovery and specify datasets explicitly, set `CHEMBL_DATASETS`:
```env
CHEMBL_DATASETS=36:/path/to/chembl36,37:/path/to/chembl37
```

## Environment Setup

Create a `.env` file in the project root:

```env
REDIS_HOST=redis
REDIS_PORT=6380

CELERY_BROKER_URL="redis://redis:6380/0"
CELERY_RESULT_BACKEND="redis://redis:6380/1"
MAX_QUEUE_SIZE=50

# Parent directory containing versioned dataset subdirectories (auto-discovered)
SEA_DATASETS_BASE="/path/to/sea_data/datasets"
CHEMBL_DEFAULT_VERSION=36

# Explicit dataset override (optional — takes priority over SEA_DATASETS_BASE)
# CHEMBL_DATASETS=36:/path/to/chembl36,37:/path/to/chembl37

SEA_JOB_DIR="/path/to/sea_jobs"

# SEA parameters
MEAN_PARA=4.24 * 10 ** -4
STD_COEF=4.49 * 10 ** -3
STD_EXP=0.665
RADIUS=2
FP_SIZE=2048
USE_FEATUREs=False

P_THRESHOLD=0.01
HIGH_TC_THRESHOLD=0.5

# Boltz2 structure prediction
BOLTZ_NUM_GPUS=4
BOLTZ_MAX_QUEUED=10
BOLTZ_BIN=/opt/conda/envs/sea25/bin/boltz
BOLTZ_CACHE_DIR=/scratch/sea_boltz

# ALTCHA captcha HMAC secret (generate your own; omit to disable CAPTCHA)
# ALTCHA_HMAC_SECRET="your-secret-here"

SEA_API_KEY="your-api-key"
JWT_SECRET="your-jwt-secret"
JWT_EXPIRE_MINUTES=1440

SITE_URL=https://your-domain.example.com
```

## Running with Docker

### Development

Uses `Dockerfile.dev` with a separate Vite dev server for frontend HMR, source-mounted backend for live reload, and lower worker concurrency.

```bash
docker compose -f compose.dev.yml up --build
```

- Frontend (Vite HMR): http://localhost:5173
- Backend API: http://localhost:5055

### Production

Uses `Dockerfile.prod` with a multi-stage build that compiles the React frontend and bundles it into the backend image.

```bash
docker compose -f compose.prod.yml up --build -d
```

- Application: http://localhost:5050

## Running without Docker

### 1. Set up the Conda environment

```bash
conda env create -f environment.yml
conda activate sea25
pip install -r requirements.txt
```

### 2. Start Redis

```bash
redis-server --port 6380 --daemonize yes
```

### 3. Start the backend and workers (in separate terminals)

```bash
uvicorn backend.app.api:app --host 0.0.0.0 --port 5050 --reload
```

```bash
celery -A backend.app.celery_worker worker -Q celery,sea-slot-0,sea-slot-1,sea-slot-2,sea-slot-3 \
  --loglevel=info --concurrency=32 --max-tasks-per-child=100 --prefetch-multiplier=1
```

Run the beat scheduler separately:

```bash
celery -A backend.app.celery_worker beat -l info -s /tmp/sea-celerybeat-schedule
```

Start one Boltz2 worker per GPU:

```bash
# Repeat for each GPU, substituting the GPU index
CUDA_VISIBLE_DEVICES=0 celery -A backend.app.celery_worker worker \
  -Q boltz-gpu0-auto,boltz-gpu0 --concurrency=1 --pool solo --loglevel=info
```

### 4. Start the frontend dev server

```bash
cd frontend
npm install
npm run dev
```
