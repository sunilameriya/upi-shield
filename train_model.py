import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, average_precision_score

tx = pd.read_csv("data/transactions.csv", parse_dates=["txn_time"]).sort_values("txn_time")
users = pd.read_csv("data/users.csv")
payees = pd.read_csv("data/payees.csv", parse_dates=["created_date"])
df = tx.merge(users, on="user_id").merge(payees, on="payee_id").sort_values("txn_time")

# features use only what was known before each payment
df["amount_ratio"] = df.amount / df.usual_amount
df["hour"] = df.txn_time.dt.hour
df["payee_age_days"] = (df.txn_time - df.created_date).dt.days
df["first_time_payee"] = (df.groupby(["user_id","payee_id"]).cumcount() == 0).astype(int)
df["payee_past_payments"] = df.groupby("payee_id").cumcount()
features = ["amount","amount_ratio","hour","payee_age_days","first_time_payee",
            "payee_past_payments","new_device","on_call"]

cut = int(len(df)*0.75)                 # train on earlier payments, test on later ones
train, test = df.iloc[:cut], df.iloc[cut:]
model = RandomForestClassifier(n_estimators=200, min_samples_leaf=5,
                               class_weight="balanced", random_state=42, n_jobs=-1)
model.fit(train[features], train.is_fraud)
score = model.predict_proba(test[features])[:,1]
flag = score >= 0.5
print(f"Fraud caught (recall):      {recall_score(test.is_fraud, flag):.1%}")
print(f"Alerts correct (precision): {precision_score(test.is_fraud, flag):.1%}")
print(f"Average precision:          {average_precision_score(test.is_fraud, score):.3f}")
