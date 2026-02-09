from fastapi import APIRouter
from pydantic import BaseModel

from app.services.damage_service import calculate_damage

router = APIRouter()


class DamageRequest(BaseModel):
    attack_power: float
    accuracy: float
    target_dp: float
    target_evasion: float


class DamageResponse(BaseModel):
    final_damage: float


@router.post("/damage", response_model=DamageResponse)
def damage_endpoint(req: DamageRequest):
    dmg = calculate_damage(
        attack_power=req.attack_power,
        accuracy=req.accuracy,
        target_dp=req.target_dp,
        target_evasion=req.target_evasion,
    )
    return DamageResponse(final_damage=dmg)
