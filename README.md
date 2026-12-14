# MMO Damage API

[Browser Swagger demo](https://edcampbe.github.io/mmo-damage-api/swagger/) · [React integration](https://edcampbe.github.io/mmo-damage-api/)

## Local API

Use Python 3.12+ in a virtual environment.

```sh
python -m pip install -e ".[test]"
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs or POST JSON to /api/v1/damage.
The old /api/api/v1/damage path remains available for compatibility.

```json
{"attack_power":300,"accuracy":400,"target_dp":200,"target_evasion":400}
```

Returns `{"final_damage":89.11}`. Supply four finite numbers. Invalid inputs return 422.

## Rules and tests

Base damage is attack minus defense, floored at zero. Hit chance is 67% plus one percentage point per four points of accuracy over evasion, limited to 10–100%. Apply the probability of at least one hit in two independent attempts and round damage to two decimal places. This is a simplified model.

Run `python -m pytest` and `node tests/browser.mjs` (Node 22.18+).
Keep app/domain/rulesets/bdo_v1 and docs/v1/damage.js aligned using tests/cases.json.
GitHub Pages serves static files from docs. Its Swagger demo computes locally, while FastAPI handles real HTTP requests.

## PvP v2

See [unrestricted PvP](docs/v2/index.md). Run `python -m tests.parity` and `node tests/pvp.mjs` alongside the v1 checks. Keep docs/v2/openapi.json in sync with app.openapi().

## War and combo simulator

[Combo request and caps](docs/v2/combos.md) · [Example](docs/v2/combo.json). Run `python -m tests.combo_parity` to check the browser implementation against Python. Update both caps.json and the presets in combo.js when revising war limits.
