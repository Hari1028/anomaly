from datetime import datetime
from typing import List
import sys
from pathlib import Path

# Ensure the project root (parent of this package) is on sys.path so
# top-level imports like `from db.connection import DBClient` work when
# running this file as a script (e.g. `python anomaly/run_checks.py`).
root = Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from db.connection import DBClient
from anomaly.metrics import get_row_count
from anomaly.logging import DQCheckResult, log_check_result


def generate_run_id() -> str:
    """
    Simple run_id based on timestamp.
    Later you can replace this with a UUID if you want.
    """
    return datetime.utcnow().strftime("%Y%m%dT%H%M%S")


def run_rowcount_checks(
    tables: List[str],
    layer: str = "bronze",
) -> None:
    """
    Compute row_count for the given tables and log them into dq_check_logs.
    For now, we don't apply anomaly rules, just store metrics.
    """
    run_id = generate_run_id()

    with DBClient() as db:
        for table in tables:
            row_count = get_row_count(db, table)

            result = DQCheckResult(
                run_id=run_id,
                layer=layer,
                source_table=table,
                column_name=None,
                check_type="row_count",
                metric_value=float(row_count) if row_count is not None else None,
                # For now, we don't enforce thresholds in code.
                expected_min=None,
                expected_max=None,
                threshold_type=None,
                is_anomaly=0,
                severity=None,
                status="OK",
                details_json=None,
            )

            log_check_result(db, result)

    print(f"Row count checks completed for tables: {tables}")
    print(f"run_id used: {run_id}")


if __name__ == "__main__":
    # For POC: pick a few core tables from your Olist DB
    TABLES_TO_CHECK = [
        "orders",
        "order_items",
        "customers",
        "products",
        "sellers",
        "order_payments",
    ]

    run_rowcount_checks(TABLES_TO_CHECK, layer="bronze")
