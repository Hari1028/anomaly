from dataclasses import dataclass
from typing import Optional

from db.connection import DBClient


@dataclass
class DQCheckResult:
    run_id: str
    layer: str
    source_table: str
    column_name: Optional[str]
    check_type: str
    metric_value: Optional[float]
    expected_min: Optional[float] = None
    expected_max: Optional[float] = None
    threshold_type: Optional[str] = None  # e.g. STATIC, PERCENT_CHANGE
    is_anomaly: int = 0                   # 0 = normal, 1 = anomaly
    severity: Optional[str] = None        # LOW, MEDIUM, HIGH
    status: Optional[str] = None          # OK, ANOMALY, ACKNOWLEDGED
    details_json: Optional[str] = None    # free-form JSON/text


def log_check_result(db: DBClient, result: DQCheckResult) -> None:
    """
    Insert a single DQ check result into dq_check_logs.
    """
    insert_sql = """
        INSERT INTO dq_check_logs (
            run_id,
            layer,
            source_table,
            column_name,
            check_type,
            metric_value,
            expected_min,
            expected_max,
            threshold_type,
            is_anomaly,
            severity,
            status,
            details_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """

    params = (
        result.run_id,
        result.layer,
        result.source_table,
        result.column_name,
        result.check_type,
        result.metric_value,
        result.expected_min,
        result.expected_max,
        result.threshold_type,
        result.is_anomaly,
        result.severity,
        result.status,
        result.details_json,
    )

    db.execute(insert_sql, params, commit=True)
