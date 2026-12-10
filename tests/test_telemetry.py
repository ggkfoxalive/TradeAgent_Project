"""
Unit tests for Audit Logger and Telemetry (`src/utils/logger.py`).
"""

import threading
from pathlib import Path

import pytest

from src.utils.logger import AuditLogger


@pytest.fixture
def temp_audit_log(tmp_path: Path):
    log_file = tmp_path / "logs" / "audit.jsonl"
    logger = AuditLogger(log_file=log_file)
    yield logger
    logger.clear_logs()


def test_audit_logger_initialization(temp_audit_log: AuditLogger):
    assert temp_audit_log.log_file.exists() is False
    records = temp_audit_log.get_logs()
    assert records == []


def test_log_generic_event(temp_audit_log: AuditLogger):
    record = temp_audit_log.log_event(
        event_type="SYSTEM_START",
        severity="INFO",
        data={"version": "1.0.0"},
        message="System started successfully",
    )

    assert record["event_type"] == "SYSTEM_START"
    assert record["severity"] == "INFO"
    assert record["message"] == "System started successfully"
    assert record["data"]["version"] == "1.0.0"
    assert "timestamp" in record
    assert (
        record["timestamp"].endswith("Z")
        or "+00:00" in record["timestamp"]
        or "T" in record["timestamp"]
    )

    logs = temp_audit_log.get_logs()
    assert len(logs) == 1
    assert logs[0] == record


def test_log_risk_event(temp_audit_log: AuditLogger):
    details = {
        "drawdown_pct": 2.5,
        "threshold": 2.0,
        "message": "Daily drawdown brake breached",
    }
    record = temp_audit_log.log_risk_event(
        event_type="DAILY_DRAWDOWN_BREACH",
        details=details,
        severity="WARNING",
    )

    assert record["event_type"] == "RISK_DAILY_DRAWDOWN_BREACH"
    assert record["severity"] == "WARNING"
    assert record["data"]["drawdown_pct"] == 2.5
    assert record["message"] == "Daily drawdown brake breached"

    logs = temp_audit_log.get_logs()
    assert len(logs) == 1


def test_log_kill_switch_activation(temp_audit_log: AuditLogger):
    record = temp_audit_log.log_kill_switch_activation(
        reason="Manual intervention via KILL file",
        source="file",
        severity="CRITICAL",
        details={"operator": "admin"},
    )

    assert record["event_type"] == "KILL_SWITCH_ACTIVATED"
    assert record["severity"] == "CRITICAL"
    assert record["data"]["reason"] == "Manual intervention via KILL file"
    assert record["data"]["source"] == "file"
    assert record["data"]["operator"] == "admin"
    assert "Kill switch activated" in record["message"]

    logs = temp_audit_log.get_logs()
    assert len(logs) == 1


def test_log_order_execution(temp_audit_log: AuditLogger):
    record = temp_audit_log.log_order_execution(
        order_id="ORD-12345",
        symbol="BTCUSDT",
        side="BUY",
        price=95000.0,
        quantity=0.5,
        status="FILLED",
        severity="INFO",
        details={"venue": "simulator", "fee": 1.25},
    )

    assert record["event_type"] == "ORDER_EXECUTION"
    assert record["severity"] == "INFO"
    assert record["data"]["order_id"] == "ORD-12345"
    assert record["data"]["symbol"] == "BTCUSDT"
    assert record["data"]["side"] == "BUY"
    assert record["data"]["price"] == 95000.0
    assert record["data"]["quantity"] == 0.5
    assert record["data"]["status"] == "FILLED"
    assert record["data"]["fee"] == 1.25
    assert "ORD-12345" in record["message"]

    logs = temp_audit_log.get_logs()
    assert len(logs) == 1


def test_concurrent_logging(temp_audit_log: AuditLogger):
    num_threads = 10
    logs_per_thread = 20

    def worker(thread_idx: int):
        for i in range(logs_per_thread):
            temp_audit_log.log_event(
                event_type="CONCURRENT_EVENT",
                severity="INFO",
                data={"thread": thread_idx, "index": i},
            )

    threads = [threading.Thread(target=worker, args=(t,)) for t in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    logs = temp_audit_log.get_logs()
    assert len(logs) == num_threads * logs_per_thread


def test_clear_logs(temp_audit_log: AuditLogger):
    temp_audit_log.log_event("TEST", severity="INFO")
    assert len(temp_audit_log.get_logs()) == 1
    temp_audit_log.clear_logs()
    assert len(temp_audit_log.get_logs()) == 0
