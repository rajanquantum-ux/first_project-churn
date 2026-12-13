"""Illustrated Streamlit dashboard for the FastAPI churn service."""

from __future__ import annotations

import os
from html import escape
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import requests
import streamlit as st
from auth import require_company_user

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
MODEL_INPUTS = [
    "gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
    "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection",
    "TechSupport", "StreamingTV", "StreamingMovies", "Contract", "PaperlessBilling",
    "PaymentMethod", "MonthlyCharges", "TotalCharges",
]
st.set_page_config(page_title="Pulse | Customer Retention", page_icon="✦", layout="wide")

try:
    active_theme = st.context.theme.get("type")
except (AttributeError, RuntimeError):
    active_theme = None
if active_theme not in {"light", "dark"}:
    active_theme = st.get_option("theme.base") or "light"
DARK_MODE = active_theme == "dark"
APP_BACKGROUND = "#101827" if DARK_MODE else "#f6f8fc"
CARD_BACKGROUND = "#1b293d" if DARK_MODE else "#ffffff"
TEXT_COLOR = "#edf3fc" if DARK_MODE else "#203758"
MUTED_COLOR = "#b6c4d6" if DARK_MODE else "#66778e"
TICK_COLOR = "#d7e2f1" if DARK_MODE else "#536780"
pio.templates.default = "plotly_dark" if DARK_MODE else "plotly_white"

st.markdown(
    f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    html, body, [class*="css"] {{font-family:'DM Sans',sans-serif;}}
    .stApp {{background:linear-gradient(180deg,{APP_BACKGROUND} 0%,{APP_BACKGROUND} 50%,{APP_BACKGROUND} 100%);}}
    .stApp, .stApp p, .stApp label, .stApp [data-testid="stMarkdownContainer"] {{color:{TEXT_COLOR};}}
    .block-container {{padding-top:1.5rem;max-width:1440px;}}
    [data-testid="stSidebar"] {{background:#111d35;}}
    [data-testid="stSidebar"] * {{color:#eaf0ff;}}
    .hero {{background:linear-gradient(118deg,#17294b 0%,#264c79 54%,#4774a8 100%);border-radius:24px;padding:30px 34px;color:#fff;position:relative;overflow:hidden;margin:0 0 20px;box-shadow:0 18px 45px #19335722;}}
    .hero:after {{content:'✦';position:absolute;right:5%;top:-55px;font-size:220px;color:#ffffff12;transform:rotate(12deg);}}
    .eyebrow {{text-transform:uppercase;letter-spacing:.14em;font-size:11px;font-weight:700;color:#b9d7ff;margin-bottom:9px;}}
    .hero h1 {{font-family:Manrope,sans-serif;font-size:32px;letter-spacing:-.04em;margin:0 0 8px;color:#fff;}}
    .hero p {{max-width:680px;color:#dbe8f7;font-size:15px;margin:0;line-height:1.55;}}
    .section-title {{font-family:Manrope,sans-serif;font-size:22px;font-weight:800;letter-spacing:-.03em;color:{TEXT_COLOR};margin:14px 0 3px;}}
    .muted {{color:{MUTED_COLOR};font-size:13px;margin-bottom:15px;}}
    .insight-card {{background:{CARD_BACKGROUND};border:1px solid #53627a55;border-radius:18px;padding:18px 20px;box-shadow:0 5px 18px #1a34540a;height:100%;}}
    .insight-card h4 {{margin:0 0 6px;color:{TEXT_COLOR};font-family:Manrope,sans-serif;}}
    .insight-card p {{color:{MUTED_COLOR};font-size:13px;line-height:1.5;margin:0;}}
    .action-card {{background:{CARD_BACKGROUND};border-left:4px solid #55a994;border-radius:12px;padding:14px 17px;margin:9px 0;box-shadow:0 4px 16px #1933570b;}}
    .action-card strong {{color:{TEXT_COLOR};}}
    .small-note {{color:{MUTED_COLOR};font-size:12px;}}
    .login-wrap {{max-width:720px;margin:8vh auto 0;padding:0 12px;}}
    .login-card {{background:linear-gradient(145deg,{CARD_BACKGROUND},rgba(73,119,167,.10));border:1px solid #7387a344;border-radius:26px;padding:36px 40px;box-shadow:0 24px 70px #142d4b20;text-align:center;}}
    .login-card-error {{border-color:#df786e88;}}
    .login-card-warning {{border-color:#e6a94e99;}}
    .login-mark {{width:58px;height:58px;margin:0 auto 18px;border-radius:19px;background:linear-gradient(140deg,#335e91,#36a18a);color:#fff;font-size:32px;line-height:58px;box-shadow:0 9px 24px #335e9138;}}
    .login-eyebrow {{text-transform:uppercase;letter-spacing:.14em;font-size:11px;font-weight:700;color:#7696b9;margin-bottom:10px;}}
    .login-card h1 {{font-family:Manrope,sans-serif;font-size:34px;letter-spacing:-.04em;color:{TEXT_COLOR};margin:0 0 10px;}}
    .login-card p {{max-width:520px;margin:0 auto;color:{MUTED_COLOR};font-size:15px;line-height:1.65;}}
    .login-security {{display:inline-block;margin-top:23px;padding:10px 14px;border:1px solid #6c819744;border-radius:999px;color:{MUTED_COLOR};font-size:12px;}}
    @media (max-width:640px) {{.login-wrap {{margin-top:4vh;padding:0;}} .login-card {{padding:28px 20px;border-radius:20px;}} .login-card h1 {{font-size:28px;}}}}
    div[data-testid="stMetric"] {{background:{CARD_BACKGROUND};border:1px solid #53627a55;padding:16px 18px;border-radius:16px;box-shadow:0 5px 18px #1a345408;}}
    div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] * {{color:{MUTED_COLOR} !important;}}
    div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] * {{color:{TEXT_COLOR} !important;}}
    div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] * {{color:#3b8d7b !important;}}
    .stButton>button[kind="primaryFormSubmit"] {{background:linear-gradient(105deg,#335e91,#36a18a);border:0;border-radius:12px;min-height:48px;font-weight:700;}}
    </style>""",
    unsafe_allow_html=True,
)

company_user, identity_token = require_company_user()
API_HEADERS = {"Authorization": f"Bearer {identity_token}"}

try:
    secret_api_url = st.secrets.get("CHURN_API_URL", "")
except Exception:
    secret_api_url = ""
api_url = (os.getenv("CHURN_API_URL") or secret_api_url or "http://127.0.0.1:8000").rstrip("/")


def safe_api_transport(url: str) -> bool:
    parsed = urlparse(url)
    local_hosts = {"localhost", "127.0.0.1", "::1", "api", "host.docker.internal"}
    return parsed.scheme == "https" or (parsed.scheme == "http" and parsed.hostname in local_hosts)


@st.cache_data
def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    return df


with st.sidebar:
    st.markdown("## ✦ PULSE")
    st.caption("CUSTOMER RETENTION STUDIO")
    st.caption(f"Signed in: {company_user.get('email', company_user.get('name', 'Company user'))}")
    if st.button("Sign out", use_container_width=True):
        st.session_state.pop("last_prediction", None)
        st.session_state.pop("batch_results", None)
        st.logout()
    page = st.radio("Navigate", ["Predict & retain", "Batch scoring", "Portfolio insights", "My profile"], label_visibility="collapsed")
    st.divider()
    st.markdown("**FastAPI connection**")
    st.caption(f"Backend: {api_url}")
    st.markdown(f"[API overview]({api_url}/home) · [Swagger docs]({api_url}/docs)")
    st.caption("Model inference is served by your FastAPI app.")
    check_connection = st.button("Check backend connection", use_container_width=True)

API_TRANSPORT_OK = safe_api_transport(api_url)
if not API_TRANSPORT_OK:
    st.sidebar.error("Secure API access requires HTTPS. Sign-in tokens will not be sent over this HTTP connection.")

if check_connection:
    if not API_TRANSPORT_OK:
        st.session_state["backend_health"] = {
            "ok": False,
            "body": "The API URL must use HTTPS before authenticated requests can be sent.",
        }
    else:
        try:
            health_response = requests.get(f"{api_url}/health", headers=API_HEADERS, timeout=5)
            health_response.raise_for_status()
            st.session_state["backend_health"] = {"ok": True, "body": health_response.json()}
        except (requests.RequestException, ValueError) as exc:
            st.session_state["backend_health"] = {"ok": False, "body": str(exc)}

health_status = st.session_state.get("backend_health")
if health_status:
    if health_status["ok"] and health_status["body"].get("model") == "loaded":
        st.sidebar.success("API online · model loaded")
    elif health_status["ok"]:
        st.sidebar.warning("API online · model status unavailable")
    else:
        st.sidebar.error("API is unreachable")

st.markdown(
    '<div class="hero"><div class="eyebrow">CUSTOMER INTELLIGENCE · RETENTION</div>'
    '<h1>See risk early. Keep customers longer.</h1>'
    '<p>Explore the customer base, understand an individual churn score, and turn the signals into a thoughtful retention plan.</p></div>',
    unsafe_allow_html=True,
)


def yes_no(label: str, default: str = "Yes") -> str:
    return st.selectbox(label, ["Yes", "No"], index=0 if default == "Yes" else 1)


def make_payload() -> dict:
    with st.form("customer_features", border=False):
        st.markdown('<div class="section-title">Customer profile</div>', unsafe_allow_html=True)
        st.markdown('<div class="muted">Enter the account details to get a model-backed estimate.</div>', unsafe_allow_html=True)
        a, b, c = st.columns(3)
        with a:
            gender = st.selectbox("Gender", ["Female", "Male"])
            senior = st.selectbox("Senior citizen", [0, 1], format_func=lambda value: "Yes" if value else "No")
            partner = yes_no("Has a partner?")
            dependents = yes_no("Has dependents?", "No")
            tenure = st.slider("Tenure (months)", 0, 72, 12)
        with b:
            phone = yes_no("Phone service?")
            multiple_lines = st.selectbox("Multiple lines", ["No", "Yes", "No phone service"])
            internet = st.selectbox("Internet service", ["DSL", "Fiber optic", "No"])
            contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
            paperless = yes_no("Paperless billing?")
        with c:
            monthly = st.number_input("Monthly charges ($)", 0.0, 200.0, 70.0, 1.0)
            total = st.number_input("Total charges ($)", 0.0, 100000.0, 840.0, 10.0)
            payment = st.selectbox("Payment method", ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"])
        st.markdown("##### Add-on services")
        x, y, z = st.columns(3)
        choices = ["Yes", "No", "No internet service"]
        with x:
            security = st.selectbox("Online security", choices)
            backup = st.selectbox("Online backup", choices)
        with y:
            protection = st.selectbox("Device protection", choices)
            support = st.selectbox("Tech support", choices)
        with z:
            tv = st.selectbox("Streaming TV", choices)
            movies = st.selectbox("Streaming movies", choices)
        submitted = st.form_submit_button("✦  Analyze customer", type="primary", use_container_width=True)
    return submitted, {
        "gender": gender, "SeniorCitizen": senior, "Partner": partner, "Dependents": dependents,
        "tenure": tenure, "PhoneService": phone, "MultipleLines": multiple_lines,
        "InternetService": internet, "OnlineSecurity": security, "OnlineBackup": backup,
        "DeviceProtection": protection, "TechSupport": support, "StreamingTV": tv,
        "StreamingMovies": movies, "Contract": contract, "PaperlessBilling": paperless,
        "PaymentMethod": payment, "MonthlyCharges": monthly, "TotalCharges": total,
    }


def retention_actions(customer: dict, probability: float) -> list[tuple[str, str]]:
    actions = []
    if customer["Contract"] == "Month-to-month":
        actions.append(("Offer a contract review", "Explain a flexible annual plan and any savings clearly; let the customer choose without pressure."))
    if customer["tenure"] <= 12:
        actions.append(("Give an early-tenure check-in", "Contact the customer after setup, confirm service quality, and resolve friction before renewal."))
    if customer["TechSupport"] == "No" and customer["InternetService"] != "No":
        actions.append(("Offer proactive technical help", "Check for unresolved connectivity issues and make support options easy to reach."))
    if customer["OnlineSecurity"] == "No" and customer["InternetService"] != "No":
        actions.append(("Review protection needs", "Explain available security options and pricing so the customer can decide whether they add value."))
    if customer["PaymentMethod"] == "Electronic check":
        actions.append(("Make payments easier", "Offer an optional automatic payment method and explain the steps and terms."))
    if customer["MonthlyCharges"] >= 80:
        actions.append(("Review plan value", "Compare current usage with lower-cost plans and remove services the customer does not use."))
    if not actions:
        actions.append(("Keep the relationship healthy", "Ask about satisfaction, confirm the plan still fits, and share relevant support or loyalty options."))
    if probability >= 0.7:
        actions.insert(0, ("Prioritize a human outreach", "Use a respectful service check-in to understand the customer's concern before making an offer."))
    return actions[:4]


if page == "My profile":
    full_name = str(company_user.get("name") or company_user.get("given_name") or "Company user").strip()
    email = str(company_user.get("email") or company_user.get("preferred_username") or "Not supplied").strip()
    username = str(company_user.get("preferred_username") or email).strip()
    raw_verification = company_user.get("email_verified")
    verification_value = str(raw_verification).strip().lower() if raw_verification is not None else ""
    email_verified = True if verification_value in {"true", "1", "yes"} else False if verification_value in {"false", "0", "no"} else None
    verified_text = "Verified email" if email_verified is True else "Not separately reported by Microsoft" if email_verified is None else "Not verified"
    safe_full_name = escape(full_name)
    safe_email = escape(email)

    st.markdown('<div class="section-title">My profile</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Your account details from the Microsoft sign-in session.</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="hero"><div class="eyebrow">SIGNED-IN ACCOUNT</div>'
        f'<h1>{safe_full_name}</h1><p>{safe_email}</p></div>',
        unsafe_allow_html=True,
    )
    profile_columns = st.columns(3)
    profile_columns[0].metric("Sign-in provider", "Microsoft")
    profile_columns[1].metric("App access", "Approved")
    profile_columns[2].metric("Email status", verified_text)
    st.markdown("##### Account details")
    st.dataframe(
        pd.DataFrame(
            [
                {"Detail": "Full name", "Value": full_name},
                {"Detail": "Email", "Value": email},
                {"Detail": "Sign-in name", "Value": username},
                {"Detail": "Identity provider", "Value": "Microsoft Entra ID (OpenID Connect)"},
                {"Detail": "Access status", "Value": "Approved by the app's company allowlist"},
                {"Detail": "Email verification", "Value": verified_text},
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )
    st.caption("Your password and sign-in token are never displayed in this profile.")

elif page == "Predict & retain":
    submitted, customer = make_payload()
    if submitted:
        if not API_TRANSPORT_OK:
            st.error("Prediction is paused because the configured API URL does not use HTTPS. The sign-in token was not sent.")
        else:
            try:
                with st.spinner("Reading the model signal…"):
                    response = requests.post(f"{api_url}/predict", json=customer, headers=API_HEADERS, timeout=20)
                response.raise_for_status()
                st.session_state["last_prediction"] = {"customer": customer, "result": response.json()}
            except requests.RequestException as exc:
                details = getattr(exc.response, "text", "") if getattr(exc, "response", None) else str(exc)
                st.error(f"Could not get a prediction from FastAPI. Check the backend and model file. {details}")

    saved = st.session_state.get("last_prediction")
    if saved:
        customer = saved["customer"]
        result = saved["result"]
        probability = float(result["churn_probability"])
        churn = result["predicted_label"] == "Churn"
        st.markdown('<div class="section-title">Customer outlook</div>', unsafe_allow_html=True)
        st.markdown('<div class="muted">Probability is the model score. The label follows your saved optimized threshold.</div>', unsafe_allow_html=True)
        score_col, detail_col = st.columns([1, 1.5], gap="large")
        with score_col:
            fig = go.Figure(go.Indicator(
                mode="gauge+number", value=probability * 100,
                number={"suffix": "%", "font": {"size": 42, "color": TEXT_COLOR}},
                title={"text": "CHURN PROBABILITY", "font": {"size": 13, "color": MUTED_COLOR}},
                gauge={"axis": {"range": [0, 100], "tickmode": "array", "tickvals": [20, 40, 60, 80], "ticktext": ["20%", "40%", "60%", "80%"], "tickfont": {"color": TICK_COLOR, "size": 14}, "tickcolor": "#8292a6", "ticklen": 7, "tickwidth": 2, "ticks": "outside"},
                       "bar": {"color": "#e36d64" if probability >= .7 else "#e6a94e" if probability >= .3 else "#45a58f", "thickness": .25},
                       "bgcolor": CARD_BACKGROUND, "borderwidth": 0,
                       "steps": [{"range": [0, 30], "color": "#e8f5f1"}, {"range": [30, 70], "color": "#fff5df"}, {"range": [70, 100], "color": "#fdebea"}],
                       "threshold": {"line": {"color": "#304a69", "width": 4}, "thickness": .8, "value": float(result["threshold"]) * 100}},
            ))
            fig.update_layout(height=320, margin=dict(l=26, r=26, t=48, b=20), paper_bgcolor="rgba(0,0,0,0)", font={"color": TEXT_COLOR})
            fig.update_traces(domain={"x": [0.18, 0.82], "y": [0.08, 0.94]})
            fig.add_annotation(x=0.145, y=0.045, xref="paper", yref="paper", text="0%", showarrow=False, font={"color": TICK_COLOR, "size": 14})
            fig.add_annotation(x=0.855, y=0.045, xref="paper", yref="paper", text="100%", showarrow=False, font={"color": TICK_COLOR, "size": 14})
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        with detail_col:
            label_color = "#b6423b" if churn else "#237a68"
            st.markdown(f'<div class="insight-card"><div class="eyebrow" style="color:#7890ac">MODEL DECISION</div><h2 style="color:{label_color};margin:0">{result["predicted_label"]}</h2><p>Risk band: <b>{result["risk_level"]}</b> &nbsp;·&nbsp; Decision threshold: <b>{float(result["threshold"]):.1%}</b></p><hr><p>The gauge marker shows the saved decision threshold. The colored bands are descriptive probability ranges.</p></div>', unsafe_allow_html=True)
            st.markdown("##### Customer signals to review")
            signals = []
            if customer["Contract"] == "Month-to-month": signals.append("Month-to-month contract")
            if customer["tenure"] <= 12: signals.append("Early customer tenure")
            if customer["TechSupport"] == "No" and customer["InternetService"] != "No": signals.append("No tech-support add-on")
            if customer["PaymentMethod"] == "Electronic check": signals.append("Electronic check payment")
            if customer["MonthlyCharges"] >= 80: signals.append("Higher monthly bill")
            st.write(" · ".join(signals) if signals else "No rule-based watch-outs found in the entered profile.")
            st.caption("These are profile observations, not feature-level explanations from the model.")

        st.markdown('<div class="section-title">A thoughtful retention plan</div>', unsafe_allow_html=True)
        st.markdown('<div class="muted">Use the score to prioritize a helpful conversation—not to make an automatic decision.</div>', unsafe_allow_html=True)
        for title, advice in retention_actions(customer, probability):
            st.markdown(f'<div class="action-card"><strong>↗ {title}</strong><br><span>{advice}</span></div>', unsafe_allow_html=True)

elif page == "Batch scoring":
    st.markdown('<div class="section-title">Batch scoring</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Upload a CSV with the same 19 model input columns to score multiple customers and download a results file.</div>', unsafe_allow_html=True)
    st.info("For privacy and cost control, only upload data you are authorized to process. If your API URL points to AWS, these rows will be sent to that deployment.")
    uploaded = st.file_uploader("Choose a customer CSV", type=["csv"], help="CSV must contain the 19 feature columns. Do not include a Churn target column or unrelated ID columns.")
    if uploaded:
        try:
            batch = pd.read_csv(uploaded)
            missing = [column for column in MODEL_INPUTS if column not in batch.columns]
            extra = [column for column in batch.columns if column not in MODEL_INPUTS]
            if missing or extra:
                st.error(f"CSV columns must match the 19 model inputs. Missing: {missing or 'none'}. Extra: {extra or 'none'}.")
            elif batch.empty:
                st.warning("This CSV has no customer rows.")
            elif len(batch) > 250:
                st.warning("For this demo, upload up to 250 customers per batch. Split larger files into smaller CSVs.")
            else:
                st.success(f"Ready to score {len(batch):,} customers.")
                st.dataframe(batch.head(5), use_container_width=True, hide_index=True)
                if st.button("Run batch predictions", type="primary", use_container_width=True):
                    if not API_TRANSPORT_OK:
                        st.error("Batch scoring is paused because the configured API URL does not use HTTPS. The sign-in token was not sent.")
                    else:
                        progress = st.progress(0, text="Scoring customers…")
                        outputs = []
                        for index, (_, row) in enumerate(batch.iterrows(), start=1):
                            values = row[MODEL_INPUTS].to_dict()
                            payload = {
                                key: None if pd.isna(value) else (value.item() if hasattr(value, "item") else value)
                                for key, value in values.items()
                            }
                            try:
                                item_response = requests.post(f"{api_url}/predict", json=payload, headers=API_HEADERS, timeout=20)
                                if item_response.ok:
                                    outputs.append(item_response.json())
                                else:
                                    try:
                                        message = item_response.json().get("detail", item_response.text)
                                    except ValueError:
                                        message = item_response.text
                                    outputs.append({"error": f"HTTP {item_response.status_code}: {message}"})
                            except requests.RequestException as exc:
                                outputs.append({"error": str(exc)})
                            progress.progress(index / len(batch), text=f"Scored {index} of {len(batch)}")
                        progress.empty()
                        scored = pd.concat([batch.reset_index(drop=True), pd.DataFrame(outputs)], axis=1)
                        successes = scored.get("churn_probability", pd.Series(dtype=float)).notna().sum()
                        st.session_state["batch_results"] = scored
                        st.success(f"Finished: {successes} succeeded, {len(scored) - successes} need review.")

        except Exception as exc:
            st.error(f"Could not read this CSV: {exc}")

    scored = st.session_state.get("batch_results")
    if scored is not None:
        st.markdown("##### Batch results")
        st.dataframe(scored, use_container_width=True, hide_index=True)
        st.download_button(
            "Download predictions as CSV",
            data=scored.to_csv(index=False).encode("utf-8"),
            file_name="churn_predictions.csv",
            mime="text/csv",
            use_container_width=True,
        )

elif page == "Portfolio insights":
    st.markdown('<div class="section-title">Portfolio insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Descriptive statistics from the supplied Telco Customer Churn dataset. These are historical associations, not causal effects.</div>', unsafe_allow_html=True)
    try:
        data = load_dataset()
        churn_rate = (data["Churn"] == "Yes").mean()
        metrics = st.columns(4)
        metrics[0].metric("Customers in dataset", f"{len(data):,}")
        metrics[1].metric("Historical churn rate", f"{churn_rate:.1%}")
        metrics[2].metric("Median tenure", f"{data['tenure'].median():.0f} months")
        metrics[3].metric("Avg. monthly charge", f"${data['MonthlyCharges'].mean():,.0f}")

        contract_stats = data.groupby("Contract", as_index=False).agg(churn_rate=("Churn", lambda s: (s == "Yes").mean()), customers=("Churn", "size"))
        contract_stats["churn_rate_pct"] = contract_stats["churn_rate"] * 100
        tenure_data = data.assign(ChurnLabel=data["Churn"].map({"Yes": "Churned", "No": "Stayed"}))
        payment_stats = data.groupby("PaymentMethod", as_index=False).agg(churn_rate=("Churn", lambda s: (s == "Yes").mean()), customers=("Churn", "size"))
        payment_stats["churn_rate_pct"] = payment_stats["churn_rate"] * 100
        charge_stats = data.groupby("Churn", as_index=False).agg(avg_monthly=("MonthlyCharges", "mean"), avg_total=("TotalCharges", "mean"))
        charge_stats["Status"] = charge_stats["Churn"].map({"Yes": "Churned", "No": "Stayed"})
        color = {"Churned": "#e27469", "Stayed": "#5aa995"}
        left, right = st.columns(2, gap="large")
        with left:
            fig = px.bar(contract_stats, x="Contract", y="churn_rate_pct", text=contract_stats["churn_rate"].map(lambda x: f"{x:.1%}"), color="Contract", color_discrete_sequence=["#3c6998", "#55a994", "#9ab3cb"], labels={"churn_rate_pct": "Customers churned (%)", "Contract": "Contract type"}, title="Churn rate by contract")
            fig.update_layout(showlegend=False, yaxis_ticksuffix="%", yaxis_range=[0, 100], height=340, margin=dict(l=8,r=8,t=50,b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=CARD_BACKGROUND)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        with right:
            fig = px.histogram(tenure_data, x="tenure", color="ChurnLabel", nbins=24, barmode="overlay", opacity=.78, color_discrete_map=color, labels={"tenure": "Tenure (months)", "count": "Customers"}, title="Tenure profile: churned vs stayed")
            fig.update_layout(height=340, margin=dict(l=8,r=8,t=50,b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=CARD_BACKGROUND, legend_title_text="")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        left, right = st.columns(2, gap="large")
        with left:
            fig = px.bar(payment_stats.sort_values("churn_rate"), x="churn_rate_pct", y="PaymentMethod", orientation="h", text=payment_stats.sort_values("churn_rate")["churn_rate"].map(lambda x: f"{x:.1%}"), color="churn_rate_pct", color_continuous_scale=["#a8d8ca", "#e9bb72", "#df786e"], labels={"churn_rate_pct": "Churned customers (%)", "PaymentMethod": "Payment method"}, title="Churn rate by payment method")
            fig.update_layout(coloraxis_showscale=False, xaxis_ticksuffix="%", xaxis_range=[0,100], height=340, margin=dict(l=8,r=8,t=50,b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=CARD_BACKGROUND)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        with right:
            fig = px.bar(charge_stats, x="Status", y="avg_monthly", color="Status", color_discrete_map=color, text=charge_stats["avg_monthly"].map(lambda x: f"${x:.2f}"), labels={"avg_monthly": "Average monthly charge ($)"}, title="Average monthly charges by outcome")
            fig.update_layout(showlegend=False, height=340, margin=dict(l=8,r=8,t=50,b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=CARD_BACKGROUND)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        top_contract = contract_stats.sort_values("churn_rate", ascending=False).iloc[0]
        top_payment = payment_stats.sort_values("churn_rate", ascending=False).iloc[0]
        st.markdown('<div class="section-title">What the historical data suggests</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight-card"><p>In this dataset, <b>{top_contract["Contract"]}</b> contracts have the highest observed churn rate ({top_contract["churn_rate"]:.1%}). <b>{top_payment["PaymentMethod"]}</b> has the highest rate among payment methods ({top_payment["churn_rate"]:.1%}). These patterns can help prioritize investigation, but do not prove that changing a contract or payment method will prevent churn.</p></div>', unsafe_allow_html=True)
    except Exception as exc:
        st.error(f"Could not load portfolio dataset: {exc}")
