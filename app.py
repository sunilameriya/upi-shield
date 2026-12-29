import pandas as pd, plotly.express as px, streamlit as st
from sklearn.ensemble import RandomForestClassifier

st.set_page_config(page_title="UPI Shield", layout="wide")
FEATURES = ["amount","amount_ratio","hour","payee_age_days","first_time_payee",
            "payee_past_payments","new_device","on_call"]

@st.cache_data
def load_and_score():
    tx = pd.read_csv("data/transactions.csv", parse_dates=["txn_time"])
    users = pd.read_csv("data/users.csv")
    payees = pd.read_csv("data/payees.csv", parse_dates=["created_date"])
    df = tx.merge(users, on="user_id").merge(payees, on="payee_id").sort_values("txn_time")
    df["amount_ratio"] = df.amount / df.usual_amount
    df["hour"] = df.txn_time.dt.hour
    df["payee_age_days"] = (df.txn_time - df.created_date).dt.days
    df["first_time_payee"] = (df.groupby(["user_id","payee_id"]).cumcount()==0).astype(int)
    df["payee_past_payments"] = df.groupby("payee_id").cumcount()
    cut = int(len(df)*0.75)
    train, test = df.iloc[:cut], df.iloc[cut:].copy()
    model = RandomForestClassifier(n_estimators=100, min_samples_leaf=5,
                                   class_weight="balanced", random_state=42)
    model.fit(train[FEATURES], train.is_fraud)
    test["risk"] = model.predict_proba(test[FEATURES])[:,1]
    return test

def signs(r):
    out = []
    if r.first_time_payee: out.append("first payment to this payee")
    if r.amount_ratio > 3: out.append(f"{r.amount_ratio:.0f}x the usual amount")
    if r.new_device: out.append("new device")
    if r.on_call: out.append("user on a call")
    if r.hour < 6: out.append("late night")
    return ", ".join(out) or "no simple warning sign"

st.title("UPI Shield")
st.caption("Educational demo on SIMULATED data. Not a real fraud detector.")
df = load_and_score()

st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df.city.unique()))
ages = st.sidebar.multiselect("Age group", sorted(df.age_group.unique()))
limit = st.sidebar.slider("Alert when risk is at least", 0.05, 0.95, 0.50, 0.05)
if cities: df = df[df.city.isin(cities)]
if ages: df = df[df.age_group.isin(ages)]

alerts = df[df.risk >= limit].sort_values("risk", ascending=False)
caught, fraud = int(alerts.is_fraud.sum()), int(df.is_fraud.sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Payments", f"{len(df):,}")
c2.metric("Alerts", f"{len(alerts):,}")
c3.metric("Fraud caught", f"{caught/fraud:.0%}" if fraud else "-")
c4.metric("Alerts correct", f"{caught/len(alerts):.0%}" if len(alerts) else "-")

if alerts.empty:
    st.info("No alerts for these filters.")
else:
    st.plotly_chart(px.histogram(alerts, x="hour", nbins=24, title="Alerts by hour of day"))
    table = alerts[["txn_id","txn_time","city","upi_id","amount","risk"]].copy()
    table["warning_signs"] = alerts.apply(signs, axis=1)
    st.subheader("Riskiest payments")
    st.dataframe(table.head(200), hide_index=True)
    st.download_button("Download alert report", table.to_csv(index=False), "alerts.csv", "text/csv")
