# UPI Shield starter pack
All data is SIMULATED. Results do not show how a model would do on real payments.

## Run
    pip install pandas numpy scikit-learn sqlalchemy pymysql
    python generate_data.py     # optional, the data is already in data/
    python train_model.py
    # MySQL: run schema.sql in Workbench, then
    python load_mysql.py

## Dashboard
    pip install -r requirements.txt
    streamlit run app.py

## Columns (transactions)
- amount: rupees
- new_device: 1 if paid from a device not used before
- on_call: 1 if the user was on a phone call (an assumed signal for the simulation)
- is_fraud: 1 for a scam payment (the target)
- fraud_type: scam category. Never use it as a model input.

users.usual_amount is the user's typical payment. alerts is filled later by your app.

## Next steps
SHAP explanations, a NetworkX scam-network view, and more dashboard views.
