# Customer Churn Prediction API

This service wraps the existing sklearn preprocessing/model pipeline. It does not train or modify the model.

## Model artifact

Place the existing `churn_model.pkl` at `models/churn_model.pkl`. It must be the trusted pickle dictionary exported by the notebook, with keys `model` and `threshold`; the model must implement `predict_proba`. To keep the source artifact unchanged, copy it into this directory. Alternatively set `CHURN_MODEL_PATH` to its existing path.

Pickle loading can execute code. Only load a pickle you created or otherwise trust. Keep the scikit-learn version compatible with the one used to export it.

## Run locally

```bash
cd customer-churn-api
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open interactive Swagger docs at <http://127.0.0.1:8000/docs>. The project overview is at <http://127.0.0.1:8000/home>; health check: <http://127.0.0.1:8000/health>.

In Swagger, open `POST /predict`, choose **Try it out**, paste `sample_request.json`, then select **Execute**. The response includes churn probability (0–1), the label selected using the saved threshold, the threshold itself, and a probability-based risk band (Low < 0.30, Medium 0.30–0.70, High ≥ 0.70).

The request schema requires the 19 original model columns. Categorical choices match the Telco Customer Churn values; numeric inputs are validated for sensible ranges. Extra or misspelled fields are rejected. Both `/home` and `/predict` declare Pydantic response models, so returned data is checked against the documented output schema too.
