# MMO Damage API

FastAPI service that exposes versioned MMO damage rulesets.

## Run locally (dev)
1. Install deps
   - python -m pip install -U pip
   - python -m pip install -e .
   - python -m pip install pytest

2. Start API
   - uvicorn app.main:app --reload

3. Open docs
   - http://localhost:8000/docs

## Rulesets
- bdo_v1: Black Desert Online style calculator
