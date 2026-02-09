from app.domain.rulesets.bdo_v1.calculator import calculate_bdo_damage


def calculate_damage(
    *,
    attack_power: float,
    accuracy: float,
    target_dp: float,
    target_evasion: float,
) -> float:
    return calculate_bdo_damage(
        attack_power=attack_power,
        accuracy=accuracy,
        target_dp=target_dp,
        target_evasion=target_evasion,
    )
