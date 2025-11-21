import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from db.connection import DBClient

# Source tables from the Olist DB
SOURCE_TO_BRONZE = {
    "orders": "bronze_orders",
    "order_items": "bronze_order_items",
    "customers": "bronze_customers",
    "products": "bronze_products",
    "sellers": "bronze_sellers",
    "order_payments": "bronze_order_payments",
}


def init_bronze_tables() -> None:
    """
    Create simple Bronze tables as copies of the source tables' structure.
    For now, we copy schema via CTAS with no data.
    """
    with DBClient() as db:
        for src_table, bronze_table in SOURCE_TO_BRONZE.items():
            create_sql = f"""
                CREATE TABLE IF NOT EXISTS {bronze_table} AS
                SELECT * FROM {src_table} WHERE 1=0;
            """
            db.execute(create_sql, commit=True)
            print(f"Ensured bronze table exists: {bronze_table}")

    print("All bronze tables are ready.")


def ensure_batch_id_column() -> None:
    """
    Ensure each bronze table has a 'batch_id' TEXT column.
    If it already exists, do nothing.
    """
    with DBClient() as db:
        for bronze_table in SOURCE_TO_BRONZE.values():
            cols = db.fetch_all(f"PRAGMA table_info({bronze_table});")
            col_names = [c["name"] for c in cols]

            if "batch_id" not in col_names:
                alter_sql = f"ALTER TABLE {bronze_table} ADD COLUMN batch_id TEXT;"
                db.execute(alter_sql, commit=True)
                print(f"Added batch_id column to {bronze_table}")
            else:
                print(f"batch_id already exists in {bronze_table}")

    print("All bronze tables have batch_id column.")


if __name__ == "__main__":
    init_bronze_tables()
    ensure_batch_id_column()
