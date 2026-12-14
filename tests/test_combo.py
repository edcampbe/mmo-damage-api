import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
url = "/api/v2/pvp/combo"


@pytest.fixture
def sample():
    return json.loads(Path("docs/v2/combo.json").read_text())


@pytest.mark.parametrize("war,ap,hp,dr,accuracy,evasion,rate", [
    ("none", 716, 12650, 900, 1000, 1500, 50),
    ("node1", 393, 6650, 335, 650, 738, 20),
    ("node2", 678, 11150, 530, 820, 908, 30),
    ("conquest1", 558, 12650, 410, 680, 768, 20),
    ("conquest2", 678, 12650, 480, 820, 908, 30),
])
def test_limits(sample, war, ap, hp, dr, accuracy, evasion, rate):
    sample["war"] = war
    sample["attacker"]["accuracy"] = 1000
    sample["defender"].update(dr=900, evasion=1500, dr_pct=50)
    result = client.post(url, json=sample).json()
    stats = result["stats"]
    assert result["steps"][0]["effective_ap"][1] == ap
    assert [stats[k] for k in ("hp", "dr", "accuracy", "evasion", "dr_pct")] == [
        hp, dr, accuracy, evasion, rate]
    assert stats["crit_pct"] == (20 if war == "node1" else 30)


def test_individual_skill_and_total(sample):
    sample.update(war="none", modifiers=[])
    target = sample["defender"].copy()
    hp = target.pop("hp")
    total = 0
    report = client.post(url, json=sample).json()
    for action, step in zip(sample["skills"], report["steps"], strict=True):
        action.pop("name")
        state = action.pop("state")
        duel = dict(attacker=sample["attacker"], defender=target, **action)
        total += client.post("/api/v2/pvp", json=duel).json()["states"][state]["expected"]
        assert step["cumulative"] == pytest.approx(total)
        assert step["remaining_hp"] == pytest.approx(hp - total)
    assert report["lethal_step"] is None
    assert report["damage_pct_hp"] == pytest.approx(100 * total / hp)


def test_exact_kill_and_overkill(sample):
    sample.update(war="none", modifiers=[])
    sample["defender"]["hp"] = 8
    sample["attacker"].update(gray_main_ap=0, gray_awakening_ap=0, crit_pct=0, main_ap=0, awakening_ap=0)
    sample["skills"] = [dict(name="Strike", mode="mainhand", rows=[
        dict(hits=4, damage_pct=100, pvp_pct=100)])] * 3
    result = client.post(url, json=sample).json()
    assert result["lethal_step"] == 2
    assert result["overkill"] == 4
    assert result["remaining_hp"] == result["remaining_pct"] == 0
    assert result["damage_pct_hp"] == 150


@pytest.mark.parametrize("patch", [
    {"skills": []}, {"war": "other"}, {"skills": [{}]},
    {"modifiers": [dict(source="gear", name="bad", stat="hp", amount=-12500)]},
    {"modifiers": [dict(source="crystal", name="bad", stat="dr", amount=1, exempt=True)]},
])
def test_invalid(sample, patch):
    assert client.post(url, json=sample | patch).status_code == 422
