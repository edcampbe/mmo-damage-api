def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def base_damage(player, target) -> float:
    return max(player.attack_power - target.dp, 0.0)


def hit_rate_pct(player, target) -> float:
    hit_rate = 67.0 + (player.accuracy - target.evasion) / 4.0
    hit_rate = clamp(hit_rate, 10.0, 100.0)

    # BDO multi-hit effective rate
    effective = (1.0 - (1.0 - hit_rate / 100.0) ** 2) * 100.0
    return effective


def damage_after_hit_rate(base: float, hit_rate_pct: float) -> float:
    return base * (hit_rate_pct / 100.0)
