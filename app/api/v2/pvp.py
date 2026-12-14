from enum import Enum
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.domain.rulesets.bdo_v2.pvp import SPECS, calculate

router = APIRouter(prefix="/api/v2", tags=["PvP"])
Spec = Enum("Spec", {key.replace("-", "_").replace(":", "_"): key for key in SPECS}, type=str)
Stat = Annotated[float, Field(strict=True, ge=0, le=1_000_000)]
Rate = Annotated[float, Field(strict=True, ge=0, le=100)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Attacker(Input):
    spec: Spec
    main_ap: Stat
    awakening_ap: Stat
    gray_main_ap: Stat
    gray_awakening_ap: Stat
    accuracy: Stat
    crit_pct: Rate = 0
    extra_crit_pct: Stat = 0
    extra_back_pct: Stat = 0
    extra_down_pct: Stat = 0
    extra_air_pct: Stat = 0


class Defender(Input):
    spec: Spec
    dr: Stat
    evasion: Stat
    dr_pct: Rate = 0


class SkillRow(Input):
    damage_pct: float = Field(strict=True, gt=0, le=1_000_000)
    hits: int = Field(strict=True, ge=1, le=1000)
    pvp_pct: float = Field(strict=True, gt=0, le=100)


class Duel(Input):
    attacker: Attacker
    defender: Defender
    mode: Literal["mainhand", "succession", "awakening", "ascension"]
    skill_crit_pct: Rate = 0
    rows: list[SkillRow] = Field(min_length=1, max_length=100)


class StateDamage(BaseModel):
    hit: tuple[float, float]
    miss: tuple[float, float]
    critical_hit: tuple[float, float]
    critical_miss: tuple[float, float]
    expected: float


class Estimate(BaseModel):
    effective_ap: tuple[float, float, float]
    hit_pct: float
    crit_pct: float
    class_multiplier: float
    advantage: bool
    states: dict[str, StateDamage]


@router.post("/pvp", response_model=Estimate)
def estimate(request: Duel):
    """Calculate one attack direction. Use a single 100%, 1 hit, 100% row for base damage."""
    return calculate(request)
