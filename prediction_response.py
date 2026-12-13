"""Pydantic response model for churn predictions."""

from typing import Literal

from pydantic import BaseModel, Field


class ChurnPrediction(BaseModel):
    """Validated output returned by the prediction endpoint."""

    churn_probability: float = Field(ge=0, le=1)
    predicted_label: Literal["Churn", "No Churn"]
    risk_level: Literal["Low", "Medium", "High"]
    threshold: float = Field(ge=0, le=1)
