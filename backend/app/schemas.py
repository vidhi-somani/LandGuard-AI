from typing import Optional
from pydantic import BaseModel, Field, model_validator

import json
from pathlib import Path
# Allowed categories come from the training metadata so validation always matches the model.
_CAT = json.loads((Path(__file__).resolve().parent.parent / "saved_models" / "metrics.json").read_text())["categories"]
STATES, TYPES = _CAT["state"], _CAT["project_type"]
MODELS, STAGES = _CAT["acquisition_model"], _CAT["current_stage"]
COMPLEXITY = ['Low', 'Medium', 'High']

class ProjectInputs(BaseModel):
    """The 25 model input fields. Leakage columns are deliberately absent."""
    state: str; project_type: str; acquisition_model: str; current_stage: str
    right_of_way_complexity: str
    total_parcels: int = Field(gt=0)
    completed_parcels: int = Field(ge=0)
    pending_parcels: int = Field(ge=0)
    total_land_area_ha: float = Field(gt=0)
    landowners_count_est: int = Field(ge=0)
    ownership_verification_pending_pct: float = Field(ge=0, le=100)
    unresolved_objections_count: int = Field(ge=0)
    compensation_pending_pct: float = Field(ge=0, le=100)
    approval_delay_days: int = Field(ge=0)
    resettlement_required: int = Field(ge=0, le=1)
    environmental_clearance_pending: int = Field(ge=0, le=1)
    days_since_project_start: int = Field(ge=0)
    planned_duration_days: int = Field(gt=0)
    schedule_buffer_days: int = Field(ge=0)
    historical_delay_rate_region_pct: float = Field(ge=0, le=100)
    weather_disruption_days: int = Field(ge=0)
    policy_or_regulatory_change: int = Field(ge=0, le=1)
    survey_rework_required: int = Field(ge=0, le=1)
    funding_or_payment_bottleneck: int = Field(ge=0, le=1)
    project_progress_pct: float = Field(ge=0, le=100)

    @model_validator(mode="after")
    def check(self):
        for name, val, allowed in [("state", self.state, STATES), ("project_type", self.project_type, TYPES),
                ("acquisition_model", self.acquisition_model, MODELS), ("current_stage", self.current_stage, STAGES),
                ("right_of_way_complexity", self.right_of_way_complexity, COMPLEXITY)]:
            if val not in allowed: raise ValueError(f"{name}: '{val}' is not supported. Use one of {allowed}")
        if self.completed_parcels > self.total_parcels:
            raise ValueError("completed_parcels cannot exceed total_parcels")
        if self.completed_parcels + self.pending_parcels != self.total_parcels:
            raise ValueError("completed_parcels + pending_parcels must equal total_parcels")
        return self

class ProjectCreate(BaseModel):
    project_code: str = Field(min_length=1)
    project_name: str = Field(min_length=1)
    planned_deadline: Optional[str] = None
    inputs: ProjectInputs

class ActionCreate(BaseModel):
    project_id: int
    description: str = Field(min_length=1)
    assigned_to: Optional[str] = None
    due_date: Optional[str] = None
    status: str = "Pending"

class ActionUpdate(BaseModel):
    status: str
