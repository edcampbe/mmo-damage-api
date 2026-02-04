from app.domain.rulesets.bdo_v1.calculator import (
    compute_damage,
    PlayerStats,
    TargetStats,
    Technique,
    Proc,
    SkillType,
    SpecialAttackModifier,
    DamageType,
)

SUPPORTED_RULESETS = {"bdo_v1"}

def _map_skill_type(s: str) -> SkillType:
    return SkillType(s)

def _map_special_attack(s: str) -> SpecialAttackModifier:
    return SpecialAttackModifier(s)

def _map_damage_type(s: str) -> DamageType:
    return DamageType(s)

def calculate_damage(req) -> dict:
    if req.ruleset not in SUPPORTED_RULESETS:
        raise ValueError(f"Unsupported ruleset: {req.ruleset}")

    player = PlayerStats(
        sheet_attack_power=req.player.sheet_attack_power,
        sheet_awakening_attack_power=req.player.sheet_awakening_attack_power,
        attack_power=req.player.attack_power,
        awakening_attack_power=req.player.awakening_attack_power,
        adventurer_damage=req.player.adventurer_damage,
        accuracy=req.player.accuracy,
        skill_type=_map_skill_type(req.player.skill_type),
        special_attack_pct=req.player.special_attack_pct,
        crit_damage_pct=req.player.crit_damage_pct,
        back_attack_pct=req.player.back_attack_pct,
        down_attack_pct=req.player.down_attack_pct,
        air_attack_pct=req.player.air_attack_pct,
    )

    target = TargetStats(
        hp=req.target.hp,
        dp=req.target.dp,
        evasion=req.target.evasion,
        dr_rate_pct=req.target.dr_rate_pct,
    )

    procs = [
        Proc(
            damage_pct=p.damage_pct,
            hits=p.hits,
            skill_pvp_damage_pct=p.skill_pvp_damage_pct,
            add_on_damage=p.add_on_damage,
            special_attack=_map_special_attack(p.special_attack),
        )
        for p in req.technique.procs
    ]

    tech = Technique(
        name=req.technique.name,
        damage_type=_map_damage_type(req.technique.damage_type),
        crit_chance_pct=req.technique.crit_chance_pct,
        procs=procs,
    )

    breakdown = compute_damage(
        p=player,
        tech=tech,
        target=target,
        global_multiplier=req.global_multiplier,
        conversion_factor=req.conversion_factor,
    )

    return {
        "ruleset": req.ruleset,
        "final_damage": float(round(breakdown.final, 3)),
        "breakdown": breakdown.to_dict(),
    }
