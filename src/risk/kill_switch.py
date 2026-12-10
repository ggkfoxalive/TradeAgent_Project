"""
Software Kill Switch for Trading Agent Execution Safety.
Implements the second layer of safety per docs/risk/STOP_PROCEDURE.md section 4:
Checks for a manual kill flag (file presence or environment variable) before any order placement.
"""

import os
from pathlib import Path


class KillSwitchActiveError(RuntimeError):
    """Raised when the software kill switch is active and order execution is blocked."""

    pass


class KillSwitch:
    def __init__(self, kill_file_path: str | Path = "KILL"):
        self.kill_file_path = Path(kill_file_path)

    def is_triggered(self) -> bool:
        """
        Returns True if either:
        1. The kill file exists.
        2. The environment variable TRADEAGENT_KILL is set to '1' or 'true'.
        """
        env_kill = os.getenv("TRADEAGENT_KILL", "").lower() in ("1", "true", "yes")
        file_kill = self.kill_file_path.exists()
        return env_kill or file_kill

    def verify_operational(self) -> None:
        """
        Verifies that the kill switch is NOT triggered.
        Raises KillSwitchActiveError if triggered.
        """
        if self.is_triggered():
            raise KillSwitchActiveError(
                "CRITICAL: Software kill switch is active (KILL file or TRADEAGENT_KILL env var detected). "
                "All execution is halted per docs/risk/STOP_PROCEDURE.md."
            )
