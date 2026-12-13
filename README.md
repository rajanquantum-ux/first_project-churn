# Pulse — Customer Churn Prediction

Pulse is a company-focused customer retention workspace. It combines a trained scikit-learn pipeline, a FastAPI prediction service, and a Streamlit dashboard. The model is loaded from the existing pickle artifact; this repository does not retrain or modify it.

## Features

- Microsoft Entra ID sign-in with an approved email/domain allowlist
- Customer-level churn probability, the model's saved decision threshold, predicted label, and risk band
- Retention suggestions based on the entered customer profile
- Batch scoring for CSV files with exactly the 19 model input columns
- Portfolio statistics from the supplied Telco Customer Churn dataset
- FastAPI health endpoint, project overview, and Swagger documentation

The prediction is a prioritization signal, not a guarantee or an automatic customer decision.

## Streamlit Cloud deployment

In Streamlit Community Cloud, select this repository and set the **Main file path** to:

```text
streamlit_app.py
```

Add the Microsoft OIDC configuration in App settings → Secrets. Start from the example below and replace every placeholder with your own values. Keep the real client secret and cookie secret private; never commit them to GitHub.

```toml
CHURN_API_URL = "https://YOUR_HTTPS_API_HOST"

[auth]
redirect_uri = "https://YOUR-APP-NAME.streamlit.app/oauth2callback"
cookie_secret = "USE_A_LONG_RANDOM_SECRET"
client_id = "YOUR_ENTRA_APP_CLIENT_ID"
client_secret = "YOUR_ENTRA_APP_CLIENT_SECRET"
server_metadata_url = "https://login.microsoftonline.com/YOUR_TENANT_ID/v2.0/.well-known/openid-configuration"
expose_tokens = ["id"]

[access]
allowed_emails = ["approved.person@company.com"]
allowed_domains = ["company.com"]
```

Use an exact email allowlist where possible. Only add a domain if every account in that domain should have access. After changing the redirect URI, add that exact URI to the Entra application registration.

## FastAPI deployment

The API independently verifies the Microsoft ID token and checks the same company allowlist. Configure these environment variables on the API host from the tenant's OpenID configuration document:

```env
OIDC_ISSUER=https://login.microsoftonline.com/YOUR_TENANT_ID/v2.0
OIDC_AUDIENCE=YOUR_ENTRA_APP_CLIENT_ID
OIDC_JWKS_URL=https://login.microsoftonline.com/YOUR_TENANT_ID/discovery/v2.0/keys
ALLOWED_EMAILS=approved.person@company.com
ALLOWED_EMAIL_DOMAINS=company.com
CHURN_MODEL_PATH=/app/models/churn_model.pkl
```

Do not put real secrets in source files or public commits. Configure the API URL with HTTPS before using Microsoft sign-in against the deployed backend; the frontend refuses to send the ID token to a remote HTTP URL.

The API expects the trusted exported pickle at `models/churn_model.pkl` by default, or at the path set in `CHURN_MODEL_PATH`. Pickle files can execute code when loaded; deploy only the artifact you trust and keep its scikit-learn version compatible with the exporting environment.

## Run locally

Create and activate a virtual environment, then install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Start the API in one terminal:

```bash
uvicorn main:app --reload
```

Start the dashboard in another terminal from the repository root:

```bash
streamlit run streamlit_app.py
```

Open the local dashboard at http://localhost:8501. For local sign-in, use a private `.streamlit/secrets.toml` with a Microsoft app registration redirect URI for `http://localhost:8501/oauth2callback`. The API must also have the matching OIDC environment settings and allowlist. Do not commit that secrets file.

## API endpoints

- `GET /` — service status
- `GET /home` — API and model overview
- `GET /health` — service and model readiness
- `POST /predict` — validated customer prediction (requires a valid approved Microsoft bearer token)
- `GET /docs` — interactive Swagger UI

Interactive API docs are at http://127.0.0.1:8000/docs when the service is running locally. The request schema accepts the 19 original model features and rejects extra fields. Responses include the churn probability, threshold-based prediction, and probability risk band.

## Repository entry points

- `streamlit_app.py` — Streamlit Cloud entry point
- `auth.py` — Microsoft sign-in UI and frontend allowlist checks
- `main.py` — FastAPI service and server-side token validation
- `user_input.py`, `prediction_response.py` — Pydantic API schemas
- `requirements.txt` — Python dependencies
- `churn_model.pkl` — exported model artifact currently in the repository root; copy it into `models/` for the default API path, or configure `CHURN_MODEL_PATH`
