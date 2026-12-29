"""Creates SIMULATED UPI-style data. No real people, accounts or payments."""
import numpy as np, pandas as pd, os
rng = np.random.default_rng(42)
os.makedirs("data", exist_ok=True)

N_USERS, N_PAYEES, N_MULES, N_NORMAL, N_SCAMS = 2000, 3000, 60, 49000, 1000
cities = ["Delhi","Mumbai","Bengaluru","Hyderabad","Chennai","Kolkata","Pune","Jaipur","Lucknow","Indore"]
start = pd.Timestamp("2026-01-01")

users = pd.DataFrame({
    "user_id": np.arange(1, N_USERS+1),
    "city": rng.choice(cities, N_USERS),
    "age_group": rng.choice(["18-25","26-40","41-60","60+"], N_USERS, p=[.25,.40,.25,.10]),
    "usual_amount": np.round(rng.lognormal(6.0, 0.7, N_USERS), 2)})

payees = pd.DataFrame({
    "payee_id": np.arange(1, N_PAYEES+1),
    "upi_id": [f"payee{i}@demo" for i in range(1, N_PAYEES+1)],
    "payee_type": rng.choice(["person","merchant"], N_PAYEES, p=[.55,.45]),
    "created_date": start - pd.to_timedelta(rng.integers(30, 1500, N_PAYEES), unit="D")})
mules = payees.payee_id.values[-N_MULES:]          # accounts that collect scam money
m = payees.payee_id.isin(mules)
payees.loc[m, "payee_type"] = "person"
# some mule accounts are new, some old: age alone should not give them away
payees.loc[m, "created_date"] = start + pd.to_timedelta(rng.integers(-400, 200, N_MULES), unit="D")

usual = users.usual_amount.values
contacts = {u: rng.choice(N_PAYEES-N_MULES, 12, replace=False)+1 for u in users.user_id}
def when(hour_p):
    return (start + pd.Timedelta(days=int(rng.integers(0,364)),
            hours=int(rng.choice(24, p=hour_p)), seconds=int(rng.integers(0,3600))))
day = np.r_[np.full(6,.5), np.full(17,5.0), 2.0];  day /= day.sum()
odd = np.r_[np.full(6,3.0), np.full(17,3.5), 4.0]; odd /= odd.sum()

rows = []
for _ in range(N_NORMAL):
    u = int(rng.integers(1, N_USERS+1))
    new = rng.random() < .12                        # genuine payments to new payees
    p = int(rng.integers(1, N_PAYEES-N_MULES+1)) if new else int(rng.choice(contacts[u]))
    amt = usual[u-1] * rng.lognormal(0, .6)
    if rng.random() < .03: amt *= rng.uniform(4, 15)   # rent, fees, big purchases
    rows.append((u, p, when(day), amt, int(rng.random()<.02), int(rng.random()<.03), 0, "none"))

types = ["fake_investment","digital_arrest","fake_refund","phishing_app"]
mult  = {"fake_investment":(2,10),"digital_arrest":(8,30),"fake_refund":(.5,3),"phishing_app":(1,8)}
for _ in range(N_SCAMS):
    u = int(rng.integers(1, N_USERS+1)); s = str(rng.choice(types, p=[.35,.15,.30,.20]))
    p = int(rng.choice(mules)); t = when(odd)
    t = max(t, payees.created_date.iat[p-1] + pd.Timedelta(days=1, hours=int(rng.integers(8,22))))
    amt = usual[u-1] * rng.uniform(*mult[s])
    new_dev = int(rng.random() < (.45 if s=="phishing_app" else .05))
    on_call = int(rng.random() < (.80 if s=="digital_arrest" else .20))
    rows.append((u, p, t, amt, new_dev, on_call, 1, s))

tx = pd.DataFrame(rows, columns=["user_id","payee_id","txn_time","amount",
     "new_device","on_call","is_fraud","fraud_type"])
tx = tx.sort_values("txn_time").reset_index(drop=True)
tx["amount"] = tx.amount.clip(1, 100000).round(2)
tx.insert(0, "txn_id", tx.index+1)
users.to_csv("data/users.csv", index=False)
payees.to_csv("data/payees.csv", index=False)
tx.to_csv("data/transactions.csv", index=False)
print(len(users), len(payees), len(tx), tx.is_fraud.sum())
