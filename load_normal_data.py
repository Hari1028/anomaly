import sys
from pathlib import Path
from datetime import datetime

root = Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from db.connection import DBClient
from etl.init_bronze_schema import SOURCE_TO_BRONZE, init_bronze_tables, ensure_batch_id_column


def generate_batch_id(label: str = "baseline") -> str:
    """
    Create a simple batch_id like: baseline_20251121T210530
    """
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    return f"{label}_{ts}"


def load_normal_data_to_bronze() -> str:
    """
    Baseline ETL:
    - Ensures bronze tables & batch_id column exist
    - Appends a 'normal' batch of data from source tables into bronze tables
      with a new batch_id.
    Returns the batch_id used.
    """
    init_bronze_tables()
    ensure_batch_id_column()

    batch_id = generate_batch_id(label="baseline")

    with DBClient() as db:
        for src_table, bronze_table in SOURCE_TO_BRONZE.items():
            # Get the list of columns from the SOURCE table
            cols = db.fetch_all(f"PRAGMA table_info({src_table});")
            src_columns = [c["name"] for c in cols]

            # We'll insert all source columns + batch_id into Bronze
            column_list = ", ".join(src_columns)

            insert_sql = f"""
                INSERT INTO {bronze_table} ({column_list}, batch_id)
                SELECT {column_list}, ? AS batch_id
                FROM {src_table};
            """

            db.execute(insert_sql, (batch_id,), commit=True)
            print(f"Loaded normal batch into {bronze_table} with batch_id={batch_id}")

    print(f"Normal baseline load into Bronze completed with batch_id={batch_id}")
    return batch_id


if __name__ == "__main__":
    load_normal_data_to_bronze()
