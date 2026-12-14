import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
url = "/api/v2/pvp"


@pytest.fixture
def example():
    return json.loads(Path("docs/v2/example.json").read_text())


def test_reference(example):
    result = client.post(url, json=example)
    assert result.status_code == 200
    data = result.json()
    assert data["effective_ap"] == [1039.9, 1048, 1057.4]
    assert data["hit_pct"] == 10
    for key, value in dict(front=189, back=246, front_sa=121, back_sa=158,
                           down=236, air=321).items():
        assert round(data["states"][key]["expected"]) == value
    assert data["states"]["front"]["expected"] == pytest.approx(188.905, abs=.001)


@pytest.mark.parametrize("mode,ap", [
    ("mainhand", 698), ("succession", 701), ("awakening", 705), ("ascension", 705)
])
def test_modes(example, mode, ap):
    example["mode"] = mode
    example["attacker"].update(main_ap=330, awakening_ap=340, gray_main_ap=700,
                               gray_awakening_ap=710, accuracy=2000)
    example["skill_crit_pct"] = 60
    example["defender"]["spec"] = "warrior:succession"
    data = client.post(url, json=example).json()
    assert data["effective_ap"][1] == ap
    assert data["advantage"]
    assert data["crit_pct"] == data["hit_pct"] == 100


def test_minimum_and_multiple_rows(example):
    example["attacker"].update(gray_awakening_ap=0, crit_pct=0)
    example["rows"] *= 2
    assert client.post(url, json=example).json()["states"]["front"]["expected"] == 8


@pytest.mark.parametrize("patch", [{"rows": []}, {"mode": "unknown"}, {"skill_crit_pct": -1},
                                   {"rows": [{"hits": 1.2, "damage_pct": 100, "pvp_pct": 10}]}])
def test_bad_input(example, patch):
    assert client.post(url, json=example | patch).status_code == 422
