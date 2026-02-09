# GitHub Copilot / Agent instructions for mmo-damage-api 🔧

Brief, action-oriented guidance to get an AI coding agent productive in this repo.

## Big picture ✅
- This is a small FastAPI microservice that exposes versioned damage rulesets at `/api/v1/damage`.
- Layers:
  - `app.api` — HTTP surface using Pydantic models (`app/api/v1/damage.py`).
  - `app.services` — translation between API models and domain logic (`app/services/damage_service.py`).
  - `app.domain.rulesets/*` — pure ruleset implementations (dataclasses and `compute_damage` functions). Example: `bdo_v1` in `app/domain/rulesets/bdo_v1/calculator.py`.
  - `app.observability` — structured logging (structlog) and OpenTelemetry tracing (OTLP exporter).
- Rulesets are selected by `req.ruleset` (string). Current supported set is `{"bdo_v1"}` in `damage_service.py`.

## What to change and how ✍️
- Add a new ruleset:
  1. Create `app/domain/rulesets/<your_name>/calculator.py` following the `bdo_v1` pattern: types (dataclasses/enums), `compute_damage(...) -> DamageBreakdown` and `to_dict()` on breakdown for API-friendly output.
  2. Add the ruleset key to `SUPPORTED_RULESETS` in `app/services/damage_service.py`.
  3. Ensure the API model fields (see `app/api/v1/damage.py`) map to your domain types; follow the enum string values (e.g. "Awakening").
- Expand API shape: update `DamageRequest`/models in `app/api/v1/damage.py` and add tests under `tests/`.

## Conventions & patterns 🔍
- Domain models use frozen `@dataclass` and `Enum` types — aim for pure, deterministic functions (no side effects) in `compute_damage`.
- Mapping from Pydantic to domain types is explicit in `damage_service.py` using Enum(value) constructors; invalid enum values will raise `ValueError` and return HTTP 400.
- Final damage returned by the API is rounded to 3 decimals in `calculate_damage`.
- Tests expect `compute_damage` to return a `DamageBreakdown` with numeric fields (`final > 0`, `20 <= hit_rate_pct <= 100` is asserted in tests).

## Local development & tests ⚙️
- Install: `python -m pip install -e .`
- Run dev server: `uvicorn app.main:app --reload` (Swagger at `http://localhost:8000/docs`).
- Run tests: `pytest` (tests located in `tests/`, configured in `pyproject.toml`).
- Python requirement: `>=3.12` (see `pyproject.toml`).

## Observability & env vars 📡
- Logging: `app.observability.logging.configure_logging()` uses `structlog` with JSON output.
- Tracing: `app.observability.tracing.configure_tracing(service_name)` uses OTLP exporter; set `OTEL_EXPORTER_OTLP_ENDPOINT` to point to collector (defaults to `http://localhost:4318`).

## Quick example payload (use in tests or HTTP Client) 🧪
{
  "ruleset": "bdo_v1",
  "global_multiplier": 1.0,
  "conversion_factor": 1.0,
  "player": { "sheet_attack_power":384, "sheet_awakening_attack_power":382, "attack_power":827, "awakening_attack_power":825, "adventurer_damage":0.0, "accuracy":820, "skill_type":"Succession" },
  "target": { "hp":11000, "dp":610, "evasion":1200, "dr_rate_pct":30 },
  "technique": { "name":"Test Skill", "damage_type":"Melee", "crit_chance_pct":50, "procs":[{"damage_pct":100, "hits":1}] }
}

---
Please review: is there any internal policy, external service, or workflow I missed (CI steps, deployment, db migrations, or desired code ownership notes)? I can iterate the file based on your feedback.