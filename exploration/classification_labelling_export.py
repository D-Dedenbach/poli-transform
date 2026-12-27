import duckdb
import csv
import os

db_path = os.environ.get("POLI_DB_PATH")
if not db_path:
    raise RuntimeError("POLI_DB_PATH is required")
if not os.path.isfile(db_path):
    raise RuntimeError(f"POLI_DB_PATH does not exist: {db_path}")

fetch_qry = """
SELECT case_id, case_type, case_title, case_reasoning, case_status, now() as extract_time
       FROM dev.app_par_session_polls
       GROUP BY 1, 2, 3, 4, 5
       ORDER BY random()
       LIMIT 100;
"""
conn = duckdb.connect(database=db_path, read_only=True)
df = conn.execute(fetch_qry).fetchdf()

df.to_csv("labelling_extract_20260419.csv",sep=",",quotechar='"',index=False,
            quoting=csv.QUOTE_ALL)

