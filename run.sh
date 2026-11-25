#!/bin/bash

set -m
ls

echo "Starting Redis..."
redis-server --port 6380 --daemonize yes
wait

# Start the Celery worker
echo "Starting Celery worker..."
celery -A backend.app.celery_worker worker -n seaworker --beat -s /tmp/sea-celerybeat-schedule --loglevel=info --concurrency=20  --max-tasks-per-child=30 &

# Start one Boltz worker per GPU (BOLTZ_NUM_GPUS controls how many).
# Each worker owns one queue pair with concurrency=1 so all GPUs run concurrently.
echo "Starting Boltz workers..."
_N=${BOLTZ_NUM_GPUS:-4}
for _I in $(seq 0 $((_N-1))); do
    celery -A backend.app.celery_worker worker -n boltzworker${_I}@%h \
        -Q boltz-gpu${_I},boltz-gpu${_I}-auto --concurrency=1 --loglevel=info &
done

# Start the FastAPI backend
echo "Starting backend..."
uvicorn backend.app.api:app --host 0.0.0.0 --port 5050 --reload &

fg %1
