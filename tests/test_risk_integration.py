"""
Integration tests for Risk Rules, Kill Switch, and Execution Simulator combined.
"""

import pytest

from src.execution.simulator import PaperExecutionSimulator
from src.portfolio.manager import PortfolioManager
from src.risk.kill_switch import KillSwitch, KillSwitchActiveError
from src.risk.manager import RiskManager


def test_paper_execution_with_kill_switch_and_risk(tmp_path):
    kill_file = tmp_path / "KILL"
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0, hard_halt_pct=0.10)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)
    simulator.kill_switch = KillSwitch(kill_file_path=kill_file)

    # Execute trade successfully when operational
    trade = simulator.execute_order(
        "BTCUSDT", "BUY", 0.1, 50000.0, stop_loss_price=48000.0
    )
    assert trade["symbol"] == "BTCUSDT"

    # Trigger kill switch via file
    kill_file.write_text("HALT")
    with pytest.raises(KillSwitchActiveError):
        simulator.execute_order("BTCUSDT", "SELL", 0.02, 52000.0)
