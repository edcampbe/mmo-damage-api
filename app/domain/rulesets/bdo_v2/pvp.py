"""Uncapped PvP estimates. See docs/v2 for provenance and units."""
import json
from pathlib import Path

SPECS = json.loads(Path(__file__).with_name("classes.json").read_text())
BEATS = {"vanguard": "pulverizer", "pulverizer": "skirmisher", "skirmisher": "vanguard"}
SPREAD = {
    "mainhand": (-6, 8), "succession": (-6.9, 8.6),
    "awakening": (-8.1, 9.4), "ascension": (-8.1, 9.4),
}


def calculate(request, *, ap_cap=None):
    a, d = request.attacker, request.defender
    delta = (a.awakening_ap - a.main_ap) * 0.3
    power = {
        "mainhand": a.gray_main_ap,
        "succession": a.gray_main_ap + delta,
        "awakening": a.gray_awakening_ap - delta,
        "ascension": 0.7 * a.gray_awakening_ap + 0.3 * a.gray_main_ap,
    }[request.mode] - 2
    if ap_cap is not None:
        power = min(power, ap_cap - 2)
    low, high = SPREAD[request.mode]
    ap = [max(0, power + offset) for offset in (low, 0, high)]
    hit = min(1, max(0.1, 0.67 + (a.accuracy - d.evasion) * 0.0025))
    crit = min(1, (a.crit_pct + request.skill_crit_pct) / 100)
    critical = 2 + a.extra_crit_pct / 100
    enemy, armor = SPECS[d.spec]
    advantage = BEATS[SPECS[a.spec][0]] == enemy
    matchup = 0.8929 * (1.05 if advantage else 1)
    back = 1.2 + a.extra_back_pct / 100
    states = {
        "front": (1, 0), "back": (back, 0),
        "front_sa": (1, armor), "back_sa": (back, armor),
        "down": (1.2 + a.extra_down_pct / 100, 0),
        "air": (1.7 + a.extra_air_pct / 100, 0),
    }

    def totals(multiplier, sa):
        mitigation = min(0.95, (d.dr_pct + sa) / 100)
        scale = multiplier * (1 - mitigation) * matchup / 18.55460457

        def damage(value, probability):
            raw = max(value * 0.07, (value - d.dr) * probability)
            # Apply the one-damage minimum per strike, before summing rows.
            return sum(row.hits * max(1, raw * scale * (row.damage_pct / 100)
                                      * (row.pvp_pct / 100)) for row in request.rows)

        full = [damage(x, 1) for x in ap]
        partial = [damage(x, hit) for x in ap]
        mean = hit * full[1] + (1 - hit) * partial[1]
        return {
            "hit": [full[0], full[2]], "miss": [partial[0], partial[2]],
            "critical_hit": [full[0] * critical, full[2] * critical],
            "critical_miss": [partial[0] * critical, partial[2] * critical],
            "expected": mean * (1 + crit * (critical - 1)),
        }

    return dict(effective_ap=ap, hit_pct=hit * 100, crit_pct=crit * 100,
                class_multiplier=matchup, advantage=advantage,
                states={key: totals(*args) for key, args in states.items()})
