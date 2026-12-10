"""
Structured JSON audit and telemetry logger for TradeAgent.
Records risk events, kill-switch activations, and order executions with UTC timestamps and severity levels.
"""

import json
import logging
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class AuditLogger:
    """
    Thread-safe structured JSON file logger for audit and telemetry events.
    """

    def __init__(self, log_file: str | Path = "logs/audit.jsonl"):
        self.log_file = Path(log_file)
        self._lock = threading.Lock()
        self._ensure_log_dir()

    def _ensure_log_dir(self) -> None:
        try:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error("Failed to create log directory for %s: %s", self.log_file, e)

    def log_event(
        self,
        event_type: str,
        severity: str = "INFO",
        data: dict[str, Any] | None = None,
        message: str | None = None,
    ) -> dict[str, Any]:
        """
        Log a structured event in JSON format to the log file.
        """
        timestamp = datetime.now(UTC).isoformat()
        sev = severity.upper()
        payload = data or {}
        msg = message or f"{event_type} event recorded"

        record = {
            "timestamp": timestamp,
            "severity": sev,
            "event_type": event_type,
            "message": msg,
            "data": payload,
        }

        with self._lock:
            try:
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record, default=str) + "\n")
            except Exception as e:
                logger.error(
                    "Failed to write audit log entry to %s: %s", self.log_file, e
                )

        return record

    def log_risk_event(
        self,
        event_type: str,
        details: dict[str, Any],
        severity: str = "WARNING",
    ) -> dict[str, Any]:
        """
        Record a risk management event (e.g. drawdown breach, position cap violation).
        """
        msg = details.get("message", f"Risk event: {event_type}")
        return self.log_event(
            event_type=f"RISK_{event_type.upper()}",
            severity=severity,
            data=details,
            message=msg,
        )

    def log_kill_switch_activation(
        self,
        reason: str,
        source: str = "file",
        severity: str = "CRITICAL",
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Record a kill-switch activation event.
        """
        payload = {"reason": reason, "source": source, **(details or {})}
        msg = f"Kill switch activated via {source}: {reason}"
        return self.log_event(
            event_type="KILL_SWITCH_ACTIVATED",
            severity=severity,
            data=payload,
            message=msg,
        )

    def log_order_execution(
        self,
        order_id: str,
        symbol: str,
        side: str,
        price: float,
        quantity: float,
        status: str,
        severity: str = "INFO",
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Record an order execution event.
        """
        payload = {
            "order_id": order_id,
            "symbol": symbol,
            "side": side,
            "price": price,
            "quantity": quantity,
            "status": status,
            **(details or {}),
        }
        msg = f"Order {order_id} {side.upper()} {quantity} {symbol.upper()} @ {price} - {status}"
        return self.log_event(
            event_type="ORDER_EXECUTION",
            severity=severity,
            data=payload,
            message=msg,
        )

    def get_logs(self) -> list[dict[str, Any]]:
        """
        Read and parse all logged entries from the audit log file.
        Useful for auditing, monitoring, and unit testing.
        """
        records = []
        with self._lock:
            if not self.log_file.exists():
                return records
            try:
                with open(self.log_file, encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                records.append(json.loads(line))
                            except json.JSONDecodeError:
                                continue
            except Exception as e:
                logger.error("Failed to read audit logs from %s: %s", self.log_file, e)
        return records

    def clear_logs(self) -> None:
        """
        Clear/delete the log file (primarily for unit testing).
        """
        with self._lock:
            if self.log_file.exists():
                try:
                    self.log_file.unlink()
                except Exception as e:
                    logger.error(
                        "Failed to clear audit logs at %s: %s", self.log_file, e
                    )
