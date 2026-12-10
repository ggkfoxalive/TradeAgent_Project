"""
Binance Real-Time WebSocket Data Streaming Client.
Connects to Binance public WebSocket streams (e.g., klines/trades),
handles automatic reconnection, heartbeats, and normalizes incoming frames into OHLCVBar.
"""

import asyncio
import inspect
import json
import logging
from collections.abc import Callable
from typing import Any

import websockets
import websockets.exceptions

from src.data.normalizer import DataNormalizer, OHLCVBar

logger = logging.getLogger(__name__)


class BinanceWebSocketClient:
    def __init__(
        self,
        symbol: str = "btcusdt",
        interval: str = "1h",
        uri: str | None = None,
        on_message: Callable[[OHLCVBar], Any] | None = None,
        reconnect_interval: float = 1.0,
        ping_interval: float = 20.0,
        ping_timeout: float = 20.0,
    ):
        self.symbol = symbol.lower()
        self.interval = interval
        self.uri = (
            uri
            or f"wss://stream.binance.com:9443/ws/{self.symbol}@kline_{self.interval}"
        )
        self.on_message = on_message
        self.reconnect_interval = reconnect_interval
        self.ping_interval = ping_interval
        self.ping_timeout = ping_timeout
        self._running = False
        self._task: asyncio.Task | None = None
        self._websocket: Any | None = None

    async def connect(self) -> None:
        """
        Connects to the Binance WebSocket stream with automatic reconnection and heartbeat handling.
        """
        self._running = True
        while self._running:
            try:
                logger.info(f"Connecting to Binance WebSocket: {self.uri}")
                async with websockets.connect(
                    self.uri,
                    ping_interval=self.ping_interval,
                    ping_timeout=self.ping_timeout,
                ) as websocket:
                    self._websocket = websocket
                    logger.info("Connected to Binance WebSocket stream.")
                    async for message in websocket:
                        if not self._running:
                            break
                        await self._handle_message(message)
            except (websockets.exceptions.ConnectionClosed, OSError, Exception) as e:
                if not self._running:
                    break
                logger.warning(
                    f"WebSocket connection lost: {e}. Reconnecting in {self.reconnect_interval}s..."
                )
                await asyncio.sleep(self.reconnect_interval)
            finally:
                self._websocket = None

    async def _handle_message(self, message: str) -> None:
        """
        Parses incoming raw JSON message and normalizes it into OHLCVBar.
        """
        try:
            data = json.loads(message)
            if isinstance(data, dict):
                if "k" in data or "o" in data or "c" in data:
                    bar = DataNormalizer.normalize_binance_kline(data)
                    if self.on_message:
                        if inspect.iscoroutinefunction(self.on_message):
                            await self.on_message(bar)
                        else:
                            self.on_message(bar)
        except Exception as e:
            logger.error(f"Error handling WebSocket message: {e} | Message: {message}")

    async def start(self) -> asyncio.Task:
        """
        Starts the WebSocket client as a background asyncio task.
        """
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self.connect())
        return self._task

    async def stop(self) -> None:
        """
        Stops the WebSocket client and closes the active connection.
        """
        self._running = False
        if self._websocket:
            await self._websocket.close()
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._task = None
        logger.info("BinanceWebSocketClient stopped.")
