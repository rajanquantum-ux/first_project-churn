"""Pydantic request and response models for the churn API."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class CustomerFeatures(BaseModel):
    """The 19 raw columns used by the notebook's sklearn preprocessing pipeline."""

    model_config = ConfigDict(extra="forbid")

    gender: Literal["Female", "Male"]
    SeniorCitizen: Literal[0, 1]
    Partner: Literal["Yes", "No"]
    Dependents: Literal["Yes", "No"]
    tenure: Annotated[int, Field(ge=0, le=72)]
    PhoneService: Literal["Yes", "No"]
    MultipleLines: Literal["Yes", "No", "No phone service"]
    InternetService: Literal["DSL", "Fiber optic", "No"]
    OnlineSecurity: Literal["Yes", "No", "No internet service"]
    OnlineBackup: Literal["Yes", "No", "No internet service"]
    DeviceProtection: Literal["Yes", "No", "No internet service"]
    TechSupport: Literal["Yes", "No", "No internet service"]
    StreamingTV: Literal["Yes", "No", "No internet service"]
    StreamingMovies: Literal["Yes", "No", "No internet service"]
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: Literal["Yes", "No"]
    PaymentMethod: Literal[
        "Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"
    ]
    MonthlyCharges: Annotated[float, Field(ge=0, le=200)]
    TotalCharges: Annotated[float, Field(ge=0, le=100000)]


class EndpointInfo(BaseModel):
    method: Literal["GET", "POST"]
    path: str
    purpose: str


class HomeResponse(BaseModel):
    api_name: str
    api_description: str
    project_description: str
    model_description: str
    model_type: str
    input_feature_count: int = Field(ge=1)
    input_features: list[str]
    endpoints: list[EndpointInfo]
    documentation_url: str
