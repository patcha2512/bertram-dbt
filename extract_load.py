import pyodbc
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import logging
from dotenv import load_dotenv
import os


# โหลดค่าจาก .env
load_dotenv()
DWH_SERVER   = os.getenv("DWH_SERVER")
DWH_DATABASE = os.getenv("DWH_DATABASE")
DWH_USER     = os.getenv("DWH_USER")
DWH_PASSWORD = os.getenv("DWH_PASSWORD")

TARGET_SERVER   = os.getenv("TARGET_SERVER")
TARGET_DATABASE = os.getenv("TARGET_DATABASE")
TARGET_USER     = os.getenv("TARGET_USER")
TARGET_PASSWORD = os.getenv("TARGET_PASSWORD")

# Tables ที่ต้องการดึง
TABLES = [
    {"source_table": "dbo.BERTRAM_ITEM", "target_table": "raw.stg_bertram_item"},
    {"source_table": "dbo.BERTRAM_CUSTOMER", "target_table": "raw.stg_bertram_customer"},
]


# ==========================================
# LOGGING
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# ==========================================
# FUNCTIONS
# ==========================================

def get_dwh_connection():
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={DWH_SERVER};"
        f"DATABASE={DWH_DATABASE};"
        f"UID={DWH_USER};"
        f"PWD={DWH_PASSWORD};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
    )
    return pyodbc.connect(conn_str)

def get_target_engine():
    params = quote_plus(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={TARGET_SERVER};"
        f"DATABASE={TARGET_DATABASE};"
        f"UID={TARGET_USER};"
        f"PWD={TARGET_PASSWORD};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
    )
    return create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

def extract_from_dwh(conn, table_name):
    log.info(f"Extracting {table_name} from DWH...")
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    log.info(f"Extracted {len(df):,} rows")
    return df

def load_to_target(engine, df, target_table):
    schema, table = target_table.split(".")
    log.info(f"Loading into {target_table}...")
    df.to_sql(name=table, con=engine, schema=schema,
              if_exists="replace", index=False, chunksize=1000)
    log.info(f"Loaded {target_table} ✅")

# ==========================================
# MAIN
# ==========================================

def main():
    log.info("=== Starting Extract & Load ===")
    dwh_conn      = get_dwh_connection()
    target_engine = get_target_engine()
    for t in TABLES:
        try:
            df = extract_from_dwh(dwh_conn, t["source_table"])
            load_to_target(target_engine, df, t["target_table"])
        except Exception as e:
            log.error(f"Failed: {e}")
    dwh_conn.close()
    log.info("=== Completed ===")

if __name__ == "__main__":
    main()