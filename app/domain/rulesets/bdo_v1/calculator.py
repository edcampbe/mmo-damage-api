from dataclasses import dataclass

from app.domain.rulesets.bdo_v1.formulas import (
    base_damage,
    hit_rate_pct,
    damage_after_hit_rate,
)


@dataclass(frozen=True)
class PlayerStats:
    attack_power: float
    accuracy: float


@dataclass(frozen=True)
class TargetStats:
    dp: float
    evasion: float


def calculate_bdo_damage(
    *,
    attack_power: float,
    accuracy: float,
    target_dp: float,
    target_evasion: float,
) -> float:
    player = PlayerStats(
        attack_power=attack_power,
        accuracy=accuracy,
    )

    target = TargetStats(
        dp=target_dp,
        evasion=target_evasion,
    )

    base = base_damage(player, target)
    hit_rate = hit_rate_pct(player, target)
    final = damage_after_hit_rate(base, hit_rate)

    return round(final, 2)
