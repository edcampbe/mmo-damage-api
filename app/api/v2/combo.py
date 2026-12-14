from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, StrictBool, model_validator

from app.api.v2.pvp import Attacker, Defender, Input, Rate, SkillRow
from app.domain.rulesets.bdo_v2.combo import simulate

router = APIRouter(prefix="/api/v2", tags=["PvP"])
State = Literal["front", "back", "front_sa", "back_sa", "down", "air"]


class Target(Defender):
    hp: float = Field(strict=True, ge=1, le=1_000_000)


class Modifier(Input):
    source: Literal["gear", "crystal"]
    name: str = Field(min_length=1, max_length=100)
    stat: Literal["main_ap", "awakening_ap", "gray_main_ap", "gray_awakening_ap",
                  "accuracy", "crit_pct", "extra_crit_pct", "extra_back_pct",
                  "extra_down_pct", "extra_air_pct", "dr", "dr_pct", "evasion", "hp"]
    amount: float = Field(strict=True, ge=-1_000_000, le=1_000_000)
    exempt: StrictBool = False

    @model_validator(mode="after")
    def check_exemption(self):
        eligible = {"hp", "crit_pct", "extra_crit_pct", "extra_back_pct",
                    "extra_down_pct", "extra_air_pct"}
        if self.exempt and (self.stat not in eligible or self.amount < 0):
            raise ValueError("Only positive HP, critical or special damage bonuses can bypass caps")
        return self


class Skill(Input):
    name: str = Field(min_length=1, max_length=100)
    mode: Literal["mainhand", "succession", "awakening", "ascension"]
    state: State = "front"
    skill_crit_pct: Rate = 0
    rows: list[SkillRow] = Field(min_length=1, max_length=100)


class Combo(Input):
    attacker: Attacker
    defender: Target
    war: Literal["none", "node1", "node2", "conquest1", "conquest2"] = "none"
    modifiers: list[Modifier] = Field(default_factory=list, max_length=200)
    skills: list[Skill] = Field(min_length=1, max_length=100)


class Step(BaseModel):
    name: str
    state: State
    effective_ap: tuple[float, float, float]
    hit_pct: float
    crit_pct: float
    expected: float
    damage_pct_hp: float
    cumulative: float
    remaining_hp: float
    remaining_pct: float


class Report(BaseModel):
    war: str
    caps: dict[str, float]
    stats: dict[str, float]
    steps: list[Step]
    expected: float
    damage_pct_hp: float
    remaining_hp: float
    remaining_pct: float
    overkill: float
    lethal_step: int | None


@router.post("/pvp/combo", response_model=Report)
def combo(request: Combo):
    """Estimate an ordered combo. Lethal step is one-based and uses expected damage."""
    try:
        return simulate(request)
    except ValueError as error:
        raise HTTPException(422, detail=str(error)) from error
