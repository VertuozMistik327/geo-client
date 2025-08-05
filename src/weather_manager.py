from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock
from tkinter import messagebox
from typing import Callable, Dict, Iterable, List, Optional

import proto.geo_pb2 as geo_pb2
from grpc_client import GrpcClient
from utils import utils


@dataclass(frozen=True)
class DateRange:
    from_dt: datetime
    to_dt: datetime
    num_years: int


class WeatherManager:
    """Background weather fetcher with in-memory cache."""

    def __init__(
            self,
            client: GrpcClient,
            on_update: Callable[[utils.LocationKey, geo_pb2.Weather], None] = None,
            *,
            default_days: int = 2,
            num_years: int = 10,
            ui_dispatch: Callable[[Callable[[], None]], None],
    ) -> None:
        self._client = client
        self._on_update = on_update
        # Dispatch function to marshal any UI code onto the Tk main thread.
        self._ui_dispatch = ui_dispatch
        self._batch_size = 20
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix='weather')
        self._cache: Dict[utils.LocationKey, geo_pb2.Weather] = {}
        self._lock = Lock()
        now = datetime.now(timezone.utc)
        self._range = DateRange(
            from_dt=now,
            to_dt=now + timedelta(days=max(1, default_days)),
            num_years=max(1, num_years),
        )

    def get_weather(self, place: geo_pb2.Place) -> Optional[geo_pb2.Weather]:
        """Get weather for given places."""
        key = utils.key_for_location(place)
        with self._lock:
            weather = self._cache.get(key)
            if weather:
                copy = geo_pb2.Weather()
                copy.CopyFrom(weather)
                return copy

            return weather

    def fetch_weather(self, places: Iterable) -> None:
        """Deduplicate and schedule background batches for given places."""
        points: List[geo_pb2.Point] = []
        keys: List[utils.LocationKey] = []

        with self._lock:
            for place in places:
                key = utils.key_for_location(place)
                if key in self._cache:
                    continue
                keys.append(key)
                points.append(geo_pb2.Point(latitude=key[0], longitude=key[1]))

        if not points:
            return

        # Batch submit
        for i in range(0, len(points), self._batch_size):
            batch = points[i: i + self._batch_size]
            self._executor.submit(self._fetch_batch, batch)

    def _fetch_batch(self, points: List[geo_pb2.Point]) -> None:
        try:
            resp = self._client.get_weather(points, self._range.from_dt, self._range.to_dt, self._range.num_years)
        except Exception as e:
            self._ui_dispatch(lambda e=e: self._handle_error(e))
            return

        # The server returns weather aligned with the request order.
        if not resp or len(resp.historical_weather) != len(points):
            return

        for point, weather in zip(points, resp.historical_weather):
            key = utils.key_for_location(point)
            with self._lock:
                self._cache[key] = weather

            self._ui_dispatch(lambda: self._on_update(key, weather))

    def _handle_error(self, error):
        details = error.details() if hasattr(error, 'details') else str(error)
        code = error.code() if hasattr(error, 'code') else 'UNKNOWN'
        messagebox.showerror('gRPC Error', f'Error ({code}): {details}')
