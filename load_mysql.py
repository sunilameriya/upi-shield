"""Run schema.sql in MySQL Workbench first, then this script once."""
import pandas as pd
from getpass import getpass
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create("mysql+pymysql", username=input("MySQL user: "),
                 password=getpass("MySQL password: "), host="localhost", database="upi_shield")
engine = create_engine(url)
for table in ["users", "payees", "transactions"]:      # this order satisfies foreign keys
    df = pd.read_csv(f"data/{table}.csv")
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=5000)
    print(table, len(df), "rows loaded")
