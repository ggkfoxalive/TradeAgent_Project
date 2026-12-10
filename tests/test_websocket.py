"""
Unit and mock tests for Binance WebSocket Client and Data Normalizer WebSocket integration.
"""

import asyncio
import json
from datetime import UTC, datetime

from websockets.asyncio.server import serve

from src.data.normalizer import DataNormalizer, OHLCVBar
from src.data.websocket import BinanceWebSocketClient


def test_normalize_binance_websocket_kline_dict():
    # Simulated Binance WebSocket kline message format
    raw_ws_msg = {
        "e": "kline",
        "E": 1672531190000,
        "s": "BTCUSDT",
        "k": {
            "t": 1704067200000,
            "T": 1704070799999,
            "s": "BTCUSDT",
            "i": "1h",
            "o": "42000.50",
            "h": "42500.00",
            "l": "41800.00",
            "c": "42300.25",
            "v": "123.456",
        },
    }
    bar = DataNormalizer.normalize_binance_kline(raw_ws_msg)
    assert isinstance(bar, OHLCVBar)
    assert bar.open == 42000.50
    assert bar.high == 42500.00
    assert bar.low == 41800.00
    assert bar.close == 42300.25
    assert bar.volume == 123.456
    assert bar.source == "binance"
    assert bar.timestamp == datetime(2024, 1, 1, 0, 0, tzinfo=UTC)


def test_websocket_client_connection_and_messages():
    received_bars = []

    async def mock_handler(websocket):
        msg = {
            "e": "kline",
            "k": {
                "t": 1704067200000,
                "o": "42000.0",
                "h": "42500.0",
                "l": "41800.0",
                "c": "42300.0",
                "v": "10.5",
            },
        }
        await websocket.send(json.dumps(msg))
        await asyncio.sleep(0.2)

    async def run_test():
        async with serve(mock_handler, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            uri = f"ws://127.0.0.1:{port}"

            def on_msg(bar: OHLCVBar):
                received_bars.append(bar)

            client = BinanceWebSocketClient(
                symbol="btcusdt",
                interval="1h",
                uri=uri,
                on_message=on_msg,
                reconnect_interval=0.1,
            )

            await client.start()
            await asyncio.sleep(0.3)
            await client.stop()

        assert len(received_bars) >= 1
        bar = received_bars[0]
        assert bar.open == 42000.0
        assert bar.close == 42300.0
        assert bar.source == "binance"

    asyncio.run(run_test())


def test_websocket_client_reconnection():
    connection_attempts = []

    async def handler_drops_connection(websocket):
        connection_attempts.append(1)
        await websocket.close()

    async def run_test():
        async with serve(handler_drops_connection, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            uri = f"ws://127.0.0.1:{port}"

            client = BinanceWebSocketClient(
                symbol="btcusdt",
                interval="1h",
                uri=uri,
                reconnect_interval=0.05,
            )

            await client.start()
            await asyncio.sleep(0.2)
            await client.stop()

        assert len(connection_attempts) >= 1

    asyncio.run(run_test())
