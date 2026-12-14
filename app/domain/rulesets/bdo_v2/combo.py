import json
from pathlib import Path
from types import SimpleNamespace

from .pvp import calculate

CAPS = json.loads(Path(__file__).with_name("caps.json").read_text())


def simulate(request):
    caps = CAPS[request.war]
    stats = {**request.attacker.model_dump(), **request.defender.model_dump()}
    del stats["spec"]
    bonuses = {}
    for change in request.modifiers:
        bucket = bonuses if change.exempt else stats
        bucket[change.stat] = bucket.get(change.stat, 0) + change.amount

    for key, value in stats.items():
        if value < 0:
            raise ValueError(f"Negative adjusted stat: {key}")
        adjusted = min(value, caps.get(key, value)) + bonuses.get(key, 0)
        if key in ("crit_pct", "dr_pct"):
            adjusted = min(100, adjusted)
        if adjusted > 1_000_000:
            raise ValueError(f"Adjusted stat exceeds limit: {key}")
        stats[key] = adjusted

    hp = stats["hp"]
    if hp < 1:
        raise ValueError("Adjusted HP must be at least one")

    def adjusted_character(character):
        return character.model_copy(update={
            key: stats[key] for key in character.model_dump() if key in stats
        })

    attacker = adjusted_character(request.attacker)
    defender = adjusted_character(request.defender)
    total = 0
    lethal = None
    steps = []
    for index, skill in enumerate(request.skills, 1):
        duel = SimpleNamespace(attacker=attacker, defender=defender, mode=skill.mode,
                               rows=skill.rows, skill_crit_pct=skill.skill_crit_pct)
        result = calculate(duel, ap_cap=caps.get("ap"))
        damage = result["states"][skill.state]["expected"]
        total += damage
        remaining = max(0, hp - total)
        if total >= hp and lethal is None:
            lethal = index
        steps.append(dict(name=skill.name, state=skill.state, expected=damage,
                          effective_ap=result["effective_ap"], hit_pct=result["hit_pct"],
                          crit_pct=result["crit_pct"], cumulative=total,
                          damage_pct_hp=100 * damage / hp, remaining_hp=remaining,
                          remaining_pct=100 * remaining / hp))

    return dict(war=request.war, caps=caps, stats=stats, steps=steps, expected=total,
                damage_pct_hp=100 * total / hp, remaining_hp=remaining,
                remaining_pct=100 * remaining / hp, overkill=max(0, total - hp),
                lethal_step=lethal)
