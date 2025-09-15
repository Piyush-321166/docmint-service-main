#!/bin/bash
set -a
[ -f ./docmint-service/.env ] && source ./docmint-service/.env
set +a

uvicorn docmintservice.main:app --host 0.0.0.0 --port ${SERVICE_PORT:-8003} --reload