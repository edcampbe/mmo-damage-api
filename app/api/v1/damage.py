from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

from app.services.damage_service import calculate_damage

router = APIRouter()

SkillTypeStr = Literal["Awakening", "Succession", "Absolute"]
SpecialAttackModifierStr = Literal["None", "Down Attack", "Back Attack", "Air Attack"]
DamageTypeStr = Literal["Melee", "Magic", "Ranged"]

class ProcModel(BaseModel):
    damage_pct: float
    hits: int
    skill_pvp_damage_pct: float = 100.0
    add_on_damage: float = 0.0
    special_attack: SpecialAttackModifierStr = "None"

class TechniqueModel(BaseModel):
    name: str = "Unnamed"
    damage_type: DamageTypeStr = "Melee"
    crit_chance_pct: float = 0.0
    procs: List[ProcModel] = Field(default_factory=list)

class PlayerStatsModel(BaseModel):
    sheet_attack_power: float
    sheet_awakening_attack_power: float
    attack_power: float
    awakening_attack_power: float
    adventurer_damage: float = 0.0
    accuracy: float = 0.0
    skill_type: SkillTypeStr = "Succession"

    special_attack_pct: float = 0.0
    crit_damage_pct: float = 0.0
    back_attack_pct: float = 0.0
    down_attack_pct: float = 0.0
    air_attack_pct: float = 0.0

class TargetStatsModel(BaseModel):
    hp: float
    dp: float
    evasion: float = 0.0
    dr_rate_pct: float = 0.0

class DamageRequest(BaseModel):
    ruleset: str = Field(..., examples=["bdo_v1"])
    global_multiplier: float = 1.0
    conversion_factor: float = 1.0

    player: PlayerStatsModel
    target: TargetStatsModel
    technique: TechniqueModel

class DamageResponse(BaseModel):
    ruleset: str
    final_damage: float
    breakdown: dict

@router.post("/damage", response_model=DamageResponse)
def damage(req: DamageRequest) -> DamageResponse:
    try:
        result = calculate_damage(req)
        return DamageResponse(
            ruleset=result["ruleset"],
            final_damage=result["final_damage"],
            breakdown=result["breakdown"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
