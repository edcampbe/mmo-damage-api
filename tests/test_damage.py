from app.domain.rulesets.bdo_v1.calculator import (
    PlayerStats, TargetStats, Technique, Proc,
    SkillType, DamageType, SpecialAttackModifier,
    compute_damage,
)

def test_compute_damage_returns_breakdown_with_final():
    player = PlayerStats(
        sheet_attack_power=384,
        sheet_awakening_attack_power=382,
        attack_power=827,
        awakening_attack_power=825,
        adventurer_damage=0.0,
        accuracy=820,
        skill_type=SkillType.SUCCESSION,
        crit_damage_pct=46,
        back_attack_pct=44,
        down_attack_pct=43,
        air_attack_pct=39,
        special_attack_pct=65,
    )

    target = TargetStats(
        hp=11000,
        dp=610,
        evasion=1200,
        dr_rate_pct=30,
    )

    tech = Technique(
        name="Test Skill",
        damage_type=DamageType.MELEE,
        crit_chance_pct=50,
        procs=[
            Proc(damage_pct=100, hits=1, skill_pvp_damage_pct=100, add_on_damage=0.0, special_attack=SpecialAttackModifier.NONE)
        ],
    )

    bd = compute_damage(player, tech, target, global_multiplier=1.0, conversion_factor=1.0)
    assert bd.final > 0
    assert bd.base > 0
    assert 20.0 <= bd.hit_rate_pct <= 100.0
