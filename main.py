"""FastAPI service for the exported Telco Customer Churn sklearn pipeline."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from models.predict import lifespan, predict_customer
from schema.prediction_response import ChurnPrediction
from schema.user_input import CustomerFeatures, EndpointInfo, HomeResponse

app = FastAPI(
    title="Customer Churn Prediction API",
    description="Predict churn from the 19 original customer fields.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/home", response_model=HomeResponse, summary="Project and API overview")
def home() -> HomeResponse:
    """Describe the churn project, its saved model, and the available routes."""
    return HomeResponse(
        api_name="Customer Churn Prediction API",
        api_description=(
            "A FastAPI service that validates customer details, scores them with the "
            "exported sklearn pipeline, and returns churn probability, label, and risk."
        ),
        project_description=(
            "Telco customer churn project: a trained model is exported from the notebook, "
            "served through this backend, and can be called by a future Streamlit frontend. "
            "This service performs inference only; it does not retrain the model."
        ),
        model_description=(
            "The trusted churn_model.pkl artifact is expected to contain the trained "
            "preprocessing/model pipeline and its optimized classification threshold. "
            "Predicted churn uses that saved threshold. Risk bands use probability: "
            "Low < 0.30, Medium 0.30–0.70, High ≥ 0.70."
        ),
        model_type="Scikit-learn Logistic Regression pipeline (preprocessing included)",
        input_feature_count=19,
        input_features=list(CustomerFeatures.model_fields),
        endpoints=[
            EndpointInfo(method="GET", path="/home", purpose="Project, API, and model overview"),
            EndpointInfo(method="GET", path="/health", purpose="Service and model readiness"),
            EndpointInfo(method="POST", path="/predict", purpose="Validate input and predict churn"),
            EndpointInfo(method="GET", path="/docs", purpose="Interactive Swagger documentation"),
        ],
        documentation_url="/docs",
    )


@app.get("/health")
def health(request: Request) -> dict[str, str]:
    return {"status": "ok", "model": "loaded" if hasattr(request.app.state, "model") else "not loaded"}


@app.post("/predict", response_model=ChurnPrediction)
def predict(customer: CustomerFeatures, request: Request) -> ChurnPrediction:
    try:
        return predict_customer(customer, request.app.state.model, request.app.state.threshold)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc
