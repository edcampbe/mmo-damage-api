import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
cases = json.loads(Path(__file__).with_name("cases.json").read_text())


@pytest.mark.parametrize("ap,accuracy,dp,evasion,expected", cases)
@pytest.mark.parametrize("url", ["/api/v1/damage", "/api/api/v1/damage"])
def test_damage(url, ap, accuracy, dp, evasion, expected):
    response = client.post(url, json=dict(
        attack_power=ap, accuracy=accuracy, target_dp=dp, target_evasion=evasion
    ))
    assert response.status_code == 200
    assert response.json() == {"final_damage": expected}


def test_schema():
    assert set(app.openapi()["paths"]) == {"/api/v1/damage", "/api/v2/pvp", "/api/v2/pvp/combo"}


@pytest.mark.parametrize("value", [None, "NaN", True, "300"])
def test_invalid(value):
    response = client.post("/api/v1/damage", json=dict(
        attack_power=value, accuracy=400, target_dp=200, target_evasion=400
    ))
    assert response.status_code == 422
