from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, FiniteFloat

from app.services.damage_service import calculate_damage

router = APIRouter()


class DamageRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    attack_power: FiniteFloat
    accuracy: FiniteFloat
    target_dp: FiniteFloat
    target_evasion: FiniteFloat


class DamageResponse(BaseModel):
    final_damage: FiniteFloat


@router.post("/damage", response_model=DamageResponse)
def damage_endpoint(req: DamageRequest):
    dmg = calculate_damage(
        attack_power=req.attack_power,
        accuracy=req.accuracy,
        target_dp=req.target_dp,
        target_evasion=req.target_evasion,
    )
    if dmg == float('inf'):
        raise HTTPException(422, detail='Damage overflow')
    return DamageResponse(final_damage=dmg)

