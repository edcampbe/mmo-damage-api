from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List


# --- Enums
class SkillType(Enum):
    AWAKENING = "Awakening"
    SUCCESSION = "Succession"
    ABSOLUTE = "Absolute"


class SpecialAttackModifier(Enum):
    NONE = "None"
    DOWN_ATTACK = "Down Attack"
    BACK_ATTACK = "Back Attack"
    AIR_ATTACK = "Air Attack"


class DamageType(Enum):
    MELEE = "Melee"
    MAGIC = "Magic"
    RANGED = "Ranged"


# --- Data Models
@dataclass(frozen=True)
class Proc:
    damage_pct: float
    hits: int
    skill_pvp_damage_pct: float = 100.0
    add_on_damage: float = 0.0
    special_attack: SpecialAttackModifier = SpecialAttackModifier.NONE


@dataclass(frozen=True)
class Technique:
    name: str
    damage_type: DamageType
    crit_chance_pct: float
    procs: List[Proc] = field(default_factory=list)


@dataclass(frozen=True)
class PlayerStats:
    sheet_attack_power: float
    sheet_awakening_attack_power: float
    attack_power: float
    awakening_attack_power: float
    adventurer_damage: float
    accuracy: float
    skill_type: SkillType

    special_attack_pct: float = 0.0
    crit_damage_pct: float = 0.0
    back_attack_pct: float = 0.0
    down_attack_pct: float = 0.0
    air_attack_pct: float = 0.0


@dataclass(frozen=True)
class TargetStats:
    hp: float
    dp: float
    evasion: float
    dr_rate_pct: float


# --- Output model (principal signal)
@dataclass(frozen=True)
class DamageBreakdown:
    base: float
    hit_rate_pct: float
    after_hit_rate: float
    after_min_check: float
    after_dr: float
    special_attack_mult: float
    after_special_attack: float
    after_crit_avg: float
    proc_mult: float
    global_mult: float
    raw: float
    final: float

    def to_dict(self) -> dict:
        return asdict(self)


# --- Helpers
def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def effective_ap(p: PlayerStats) -> float:
    if p.skill_type == SkillType.AWAKENING:
        return p.awakening_attack_power
    return p.attack_power


def base_damage(p: PlayerStats, target: TargetStats) -> float:
    ap = effective_ap(p)
    # basic placeholder: AP vs DP scale
    return max(0.0, ap - (target.dp * 0.35)) + p.adventurer_damage


def hit_rate_pct(p: PlayerStats, target: TargetStats) -> float:
    # simple model: accuracy vs evasion
    if target.evasion <= 0:
        return 100.0
    ratio = p.accuracy / target.evasion
    return clamp(ratio * 100.0, 20.0, 100.0)


def damage_after_hit_rate(base: float, hit_rate_pct_val: float) -> float:
    return base * (hit_rate_pct_val / 100.0)


def min_damage_checked(p: PlayerStats, dmg: float) -> float:
    # minimum damage floor example
    return max(dmg, dmg * 0.15)


def after_damage_reduction(dmg: float, dr_rate_pct: float) -> float:
    return dmg * (1.0 - clamp(dr_rate_pct / 100.0, 0.0, 0.9))


def special_attack_multiplier(p: PlayerStats, tech: Technique) -> float:
    # if no proc special attacks, return neutral
    # real multiplier is applied per proc; for breakdown we use a neutral baseline here
    return 1.0


def after_special_attack(dmg: float, mult: float) -> float:
    return dmg * mult


def crit_average_damage(dmg: float, crit_chance_pct: float, crit_damage_pct: float, special_attack_pct: float) -> float:
    crit_chance = clamp(crit_chance_pct / 100.0, 0.0, 1.0)
    crit_mult = 2.0 * (1.0 + crit_damage_pct / 100.0)
    # expected value blend
    return dmg * ((1.0 - crit_chance) + crit_chance * crit_mult)


def proc_multiplier(proc: Proc, p: PlayerStats) -> float:
    # base proc scaling
    dmg = proc.damage_pct / 100.0
    pvp = proc.skill_pvp_damage_pct / 100.0

    special = 1.0
    if proc.special_attack == SpecialAttackModifier.BACK_ATTACK:
        special *= 1.0 + (p.back_attack_pct / 100.0)
    elif proc.special_attack == SpecialAttackModifier.DOWN_ATTACK:
        special *= 1.0 + (p.down_attack_pct / 100.0)
    elif proc.special_attack == SpecialAttackModifier.AIR_ATTACK:
        special *= 1.0 + (p.air_attack_pct / 100.0)

    return dmg * pvp * special


def sum_proc_block(tech: Technique, p: PlayerStats) -> float:
    # sum of per proc contributions, multiplied by hits
    total = 0.0
    for proc in tech.procs:
        total += proc_multiplier(proc, p) * max(proc.hits, 0)
        total += proc.add_on_damage
    return total


def final_multiplier_block(dmg: float, global_multiplier: float, proc_block: float) -> float:
    # This is intentionally explicit and simple for v1.
    # Replace with your real multiplier chain once you verify parity.
    return dmg * global_multiplier * (1.0 + proc_block)


def final_damage_to_hp(raw: float, conversion_factor: float) -> float:
    return raw * conversion_factor


def compute_damage(
    p: PlayerStats,
    tech: Technique,
    target: TargetStats,
    global_multiplier: float,
    conversion_factor: float,
) -> DamageBreakdown:
    base = base_damage(p, target)
    eff_hit_rate_pct = hit_rate_pct(p, target)
    d1 = damage_after_hit_rate(base, eff_hit_rate_pct)
    d2 = min_damage_checked(p, d1)
    d3 = after_damage_reduction(d2, target.dr_rate_pct)

    special_mult = special_attack_multiplier(p, tech)
    d4 = after_special_attack(d3, special_mult)

    d5 = crit_average_damage(d4, tech.crit_chance_pct, p.crit_damage_pct, p.special_attack_pct)

    proc_block = sum_proc_block(tech, p)
    raw = final_multiplier_block(d5, global_multiplier, proc_block)
    final = final_damage_to_hp(raw, conversion_factor)

    return DamageBreakdown(
        base=base,
        hit_rate_pct=eff_hit_rate_pct,
        after_hit_rate=d1,
        after_min_check=d2,
        after_dr=d3,
        special_attack_mult=special_mult,
        after_special_attack=d4,
        after_crit_avg=d5,
        proc_mult=proc_block,
        global_mult=global_multiplier,
        raw=raw,
        final=final,
    )
