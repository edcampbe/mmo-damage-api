from app.services.damage_service import calculate_damage


def test_damage_basic():
    dmg = calculate_damage(
        attack_power=300,
        accuracy=400,
        target_dp=350,
        target_evasion=350,
    )
    assert dmg >= 0
