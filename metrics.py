from typing import Optional
from db.connection import DBClient


def get_row_count(db: DBClient, table_name: str) -> Optional[int]:
    """
    Return the total number of rows in a given table.
    """
    # NOTE: table_name is interpolated directly here, so in a real system
    # you should validate it against a whitelist. For POC, we trust our list.
    sql = f"SELECT COUNT(*) AS cnt FROM {table_name};"
    row = db.fetch_one(sql)
    if row is None:
        return None
    return row["cnt"]
