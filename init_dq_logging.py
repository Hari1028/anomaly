import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from db.connection import DBClient

CREATE_DQ_CHECK_LOGS_TABLE = """
CREATE TABLE IF NOT EXISTS dq_check_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT,
    layer TEXT NOT NULL,
    source_table TEXT NOT NULL,
    column_name TEXT,
    check_type TEXT NOT NULL,
    metric_value REAL,
    expected_min REAL,
    expected_max REAL,
    threshold_type TEXT,
    is_anomaly INTEGER NOT NULL DEFAULT 0,
    severity TEXT,
    status TEXT,
    details_json TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

CREATE_INDEXES = [
    """
    CREATE INDEX IF NOT EXISTS idx_dq_logs_run_id
    ON dq_check_logs (run_id);
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_dq_logs_source_table
    ON dq_check_logs (source_table);
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_dq_logs_is_anomaly
    ON dq_check_logs (is_anomaly);
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_dq_logs_created_at
    ON dq_check_logs (created_at);
    """
]


def init_dq_logging_schema() -> None:
    """Create dq_check_logs table and indexes if they don't exist."""
    with DBClient() as db:
        db.execute(CREATE_DQ_CHECK_LOGS_TABLE, commit=True)
        for idx_sql in CREATE_INDEXES:
            db.execute(idx_sql, commit=True)
    print("dq_check_logs table and indexes are ready.")


if __name__ == "__main__":
    init_dq_logging_schema()
