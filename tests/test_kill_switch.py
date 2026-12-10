"""
Unit tests for Software Kill Switch and Paper Execution Integration.
"""

import os

import pytest

from src.execution.simulator import PaperExecutionSimulator
from src.portfolio.manager import PortfolioManager
from src.risk.kill_switch import KillSwitch, KillSwitchActiveError
from src.risk.manager import RiskManager


def test_kill_switch_inactive(tmp_path):
    kill_file = tmp_path / "KILL"
    ks = KillSwitch(kill_file_path=kill_file)
    assert ks.is_triggered() is False
    ks.verify_operational()  # Should not raise


def test_kill_switch_triggered_by_file(tmp_path):
    kill_file = tmp_path / "KILL"
    kill_file.write_text("STOP")
    ks = KillSwitch(kill_file_path=kill_file)
    assert ks.is_triggered() is True
    with pytest.raises(KillSwitchActiveError):
        ks.verify_operational()


def test_kill_switch_triggered_by_env(tmp_path):
    kill_file = tmp_path / "KILL"
    ks = KillSwitch(kill_file_path=kill_file)

    os.environ["TRADEAGENT_KILL"] = "1"
    try:
        assert ks.is_triggered() is True
        with pytest.raises(KillSwitchActiveError):
            ks.verify_operational()
    finally:
        os.environ.pop("TRADEAGENT_KILL", None)


def test_simulator_blocks_on_kill_switch(tmp_path):
    kill_file = tmp_path / "KILL"
    kill_file.write_text("STOP")

    portfolio = PortfolioManager(initial_cash=10000.0)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio=portfolio, risk_manager=risk_manager)
    simulator.kill_switch = KillSwitch(kill_file_path=kill_file)

    with pytest.raises(KillSwitchActiveError):
        simulator.execute_order("BTCUSDT", "BUY", 0.1, 40000.0)
