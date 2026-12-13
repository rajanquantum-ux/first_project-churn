"""Pulse: company-only Streamlit frontend for the churn prediction API."""
from __future__ import annotations
import os
from html import escape
from pathlib import Path
from urllib.parse import urlparse
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from auth import require_company_user

st.set_page_config(page_title="Pulse | Customer Retention", page_icon="✦", layout="wide")
ROOT=Path(__file__).parent
FEATURES=["gender","SeniorCitizen","Partner","Dependents","tenure","PhoneService","MultipleLines","InternetService","OnlineSecurity","OnlineBackup","DeviceProtection","TechSupport","StreamingTV","StreamingMovies","Contract","PaperlessBilling","PaymentMethod","MonthlyCharges","TotalCharges"]
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Manrope:wght@600;700;800&display=swap');
html,body,[class*=css]{font-family:'DM Sans',sans-serif}.block-container{max-width:1380px;padding-top:1.5rem}
.hero{background:linear-gradient(120deg,#17294b,#264c79 56%,#36a18a);padding:30px 34px;border-radius:24px;color:white;margin-bottom:22px}
.hero h1{font-family:Manrope,sans-serif;color:white;font-size:32px;margin:0 0 8px}.hero p{color:#dbe8f7;margin:0}
.card{background:var(--secondary-background-color);border:1px solid #71809a55;border-radius:18px;padding:20px;margin:12px 0}
.login-wrap{max-width:720px;margin:8vh auto 0;text-align:center}.login-card{padding:42px 36px;border:1px solid #7387a355;border-radius:26px;background:linear-gradient(145deg,#1b293d,#284766);box-shadow:0 24px 70px #142d4b22}.login-card h1{font-family:Manrope,sans-serif;color:#edf3fc;font-size:36px}.login-card p{color:#b6c4d6;line-height:1.6}.login-mark{font-size:40px;color:#46b39a}.eyebrow{letter-spacing:.14em;color:#a9c7e5;font-size:12px;font-weight:700}
</style>""",unsafe_allow_html=True)
user,token=require_company_user()
try: secret_url=st.secrets.get("CHURN_API_URL","")
except Exception: secret_url=""
api=(os.getenv("CHURN_API_URL") or secret_url or "http://127.0.0.1:8000").rstrip("/")
p=urlparse(api)
secure_api=p.scheme=="https" or (p.scheme=="http" and p.hostname in {"localhost","127.0.0.1","::1","api","host.docker.internal"})
headers={"Authorization":f"Bearer {token}"}
with st.sidebar:
    st.markdown("## ✦ PULSE"); st.caption("CUSTOMER RETENTION STUDIO"); st.caption(f"Signed in: {user.get('email',user.get('name','Company user'))}")
    if st.button("Sign out",use_container_width=True): st.logout()
    page=st.radio("Workspace",["Predict & retain","Batch scoring","Portfolio insights","My profile"])
    st.divider(); st.caption(f"FastAPI: {api}"); st.markdown(f"[API overview]({api}/home) · [Swagger docs]({api}/docs)")
    if st.button("Check backend"):
        if not secure_api: st.error("Set CHURN_API_URL to HTTPS before sending sign-in credentials.")
        else:
            try: r=requests.get(f"{api}/health",headers=headers,timeout=6); r.raise_for_status(); st.success("API is online")
            except requests.RequestException as e: st.error(f"API unavailable: {e}")
st.markdown('<div class="hero"><div class="eyebrow">CUSTOMER INTELLIGENCE · RETENTION</div><h1>See risk early. Keep customers longer.</h1><p>Estimate churn risk, review customer signals, and plan thoughtful retention actions.</p></div>',unsafe_allow_html=True)

if page=="My profile":
    name=escape(str(user.get("name") or user.get("given_name") or "Company user")); email=escape(str(user.get("email") or user.get("preferred_username") or "Not supplied"))
    st.subheader("My profile"); st.markdown(f'<div class="card"><div class="eyebrow">SIGNED-IN ACCOUNT</div><h2>{name}</h2><p>{email}</p><p>Microsoft Entra ID · Approved app access</p></div>',unsafe_allow_html=True); st.caption("Your password and sign-in token are never shown here.")
elif page=="Predict & retain":
    st.subheader("Customer profile")
    with st.form("predict"):
        a,b,c=st.columns(3)
        with a:
            gender=st.selectbox("Gender",["Female","Male"]); senior=st.selectbox("Senior citizen",[0,1]); partner=st.selectbox("Partner",["Yes","No"]); dependents=st.selectbox("Dependents",["Yes","No"]); tenure=st.slider("Tenure (months)",0,72,12); phone=st.selectbox("Phone service",["Yes","No"]); lines=st.selectbox("Multiple lines",["No","Yes","No phone service"])
        with b:
            internet=st.selectbox("Internet service",["DSL","Fiber optic","No"]); contract=st.selectbox("Contract",["Month-to-month","One year","Two year"]); paperless=st.selectbox("Paperless billing",["Yes","No"]); monthly=st.number_input("Monthly charges",0.0,200.0,70.0); total=st.number_input("Total charges",0.0,100000.0,840.0); payment=st.selectbox("Payment method",["Electronic check","Mailed check","Bank transfer (automatic)","Credit card (automatic)"])
        with c:
            choices=["Yes","No","No internet service"]; security=st.selectbox("Online security",choices); backup=st.selectbox("Online backup",choices); protection=st.selectbox("Device protection",choices); support=st.selectbox("Tech support",choices); tv=st.selectbox("Streaming TV",choices); movies=st.selectbox("Streaming movies",choices)
        submit=st.form_submit_button("✦ Analyze customer",type="primary",use_container_width=True)
    payload=dict(gender=gender,SeniorCitizen=senior,Partner=partner,Dependents=dependents,tenure=tenure,PhoneService=phone,MultipleLines=lines,InternetService=internet,OnlineSecurity=security,OnlineBackup=backup,DeviceProtection=protection,TechSupport=support,StreamingTV=tv,StreamingMovies=movies,Contract=contract,PaperlessBilling=paperless,PaymentMethod=payment,MonthlyCharges=monthly,TotalCharges=total)
    if submit:
        if not secure_api: st.error("Prediction paused: CHURN_API_URL must use HTTPS before the sign-in token can be sent.")
        else:
            try: r=requests.post(f"{api}/predict",json=payload,headers=headers,timeout=20); r.raise_for_status(); st.session_state.prediction={"input":payload,"result":r.json()}
            except requests.RequestException as e: st.error(f"Could not get prediction: {getattr(e.response,'text',str(e))}")
    saved=st.session_state.get("prediction")
    if saved:
        result=saved["result"]; pct=100*float(result["churn_probability"]); x,y=st.columns(2); x.metric("Churn probability",f"{pct:.1f}%"); x.metric("Model decision",result["predicted_label"]); y.metric("Risk band",result["risk_level"]); y.metric("Saved threshold",f"{float(result['threshold']):.1%}"); st.progress(min(max(pct/100,0),1),text="Churn probability")
        st.subheader("Retention actions to consider"); customer=saved["input"]; actions=[]
        if customer["Contract"]=="Month-to-month": actions.append("Offer a clear contract review and explain any savings without pressure.")
        if customer["tenure"]<=12: actions.append("Check in early, confirm onboarding went well, and resolve friction quickly.")
        if customer["TechSupport"]=="No" and customer["InternetService"]!="No": actions.append("Offer a proactive technical check and make support easy to reach.")
        if customer["MonthlyCharges"]>=80: actions.append("Review plan value against usage and discuss lower-cost options.")
        if not actions: actions=["Ask about satisfaction and confirm the current plan still fits the customer's needs."]
        if result["predicted_label"]=="Churn": actions.insert(0,"Prioritize a respectful human outreach to understand the customer's concerns.")
        for action in actions[:4]: st.markdown(f'<div class="card">↗ {escape(action)}</div>',unsafe_allow_html=True)
elif page=="Batch scoring":
    st.subheader("Batch scoring"); st.caption("Upload a CSV containing exactly the 19 model feature columns; results can be downloaded."); st.info("Upload only customer data you are authorized to process. With an AWS API URL, rows are sent to that deployment.")
    file=st.file_uploader("Customer CSV",type=["csv"])
    if file:
        try:
            df=pd.read_csv(file); missing=[x for x in FEATURES if x not in df]; extra=[x for x in df if x not in FEATURES]
            if missing or extra: st.error(f"Columns mismatch. Missing: {missing}; extra: {extra}")
            elif df.empty: st.warning("CSV has no rows.")
            elif len(df)>250: st.warning("Limit is 250 customers per batch.")
            else:
                st.dataframe(df.head(),use_container_width=True,hide_index=True)
                if st.button("Run batch predictions",type="primary",disabled=not secure_api):
                    out=[]; bar=st.progress(0)
                    for i,(_,row) in enumerate(df.iterrows(),1):
                        data={k:(None if pd.isna(v) else (v.item() if hasattr(v,"item") else v)) for k,v in row[FEATURES].items()}
                        try: response=requests.post(f"{api}/predict",json=data,headers=headers,timeout=20); response.raise_for_status(); out.append(response.json())
                        except requests.RequestException as e: out.append({"error":str(e)})
                        bar.progress(i/len(df))
                    scored=pd.concat([df.reset_index(drop=True),pd.DataFrame(out)],axis=1); st.session_state.batch=scored; st.dataframe(scored,use_container_width=True,hide_index=True); st.download_button("Download results CSV",scored.to_csv(index=False),"churn_predictions.csv","text/csv")
        except Exception as e: st.error(f"Could not read CSV: {e}")
elif page=="Portfolio insights":
    st.subheader("Portfolio insights"); st.caption("Historical associations in the supplied Telco dataset; these are not causal effects.")
    try:
        df=pd.read_csv(ROOT/"data"/"WA_Fn-UseC_-Telco-Customer-Churn.csv"); a,b,c,d=st.columns(4); a.metric("Customers",f"{len(df):,}"); b.metric("Historical churn",f"{(df.Churn=='Yes').mean():.1%}"); c.metric("Median tenure",f"{df.tenure.median():.0f} months"); d.metric("Avg monthly charge",round(df.MonthlyCharges.mean()))
        rates=df.groupby("Contract").Churn.apply(lambda s:(s=="Yes").mean()*100).rename("Churn rate (%)").reset_index(); st.plotly_chart(px.bar(rates,x="Contract",y="Churn rate (%)",color="Contract",title="Churn rate by contract"),use_container_width=True)
    except Exception as e: st.error(f"Dataset unavailable: {e}")
