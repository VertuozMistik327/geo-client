import threading
from tkinter import messagebox
from typing import Dict, List, Callable, Optional

import grpc

from proto import geo_pb2
from grpc_client import GrpcClient
from weather_manager import WeatherManager


class SearchManager:
    """
    Manages search operations, state, and background execution.

    - Encapsulates places and per-place features mapping.
    - Ensures thread-safe state updates.
    - Calls UI callbacks on the UI thread (via `ui_dispatch`).
    """

    def __init__(
            self,
            client: GrpcClient,
            toggle_search_ui: Callable[[bool], None],
            clear_results: Callable[[], None],
            weather_manager: WeatherManager,
            *,
            ui_dispatch: Callable[[Callable[[], None]], None],
    ):
        self.client = client
        self._searching_event = threading.Event()
        self._toggle_search_ui = toggle_search_ui
        self._clear_results = clear_results
        self._weather = weather_manager

        # Dispatch function to marshal any UI code onto the Tk main thread.
        self._ui_dispatch = ui_dispatch

        # Encapsulated state
        self._state_lock = threading.RLock()
        self._places: List[geo_pb2.Place] = []

    def is_searching(self) -> bool:
        """Return True and show a message if a search is in progress."""
        if self._searching_event.is_set():
            messagebox.showwarning('Search in Progress', 'Please wait for the current search to complete.')
            return True
        return False

    def get_place(self, index: int) -> Optional[geo_pb2.Place]:
        """Return a place."""
        with self._state_lock:
            if index is None or index >= len(self._places):
                return None

            # shallow copy is enough for UI reads
            copy = geo_pb2.Place()
            copy.CopyFrom(self._places[index])
            return copy

    def search_cities_by_name(self, city_name: str, need_details: bool, on_response: Callable):
        self._perform_search(lambda: self.client.get_cities_by_name(city_name, need_details), on_response)

    def search_cities_by_coordinates(self, lat: float, lon: float, need_details: bool,
                                     on_response: Callable):
        self._perform_search(lambda: self.client.get_cities_by_coordinates(lat, lon, need_details), on_response)

    def search_regions(self, lat: float, lon: float, distance: int, mask: int,
                       properties: Dict[str, str], on_response: Callable):
        self._perform_search(lambda: self.client.get_regions(lat, lon, distance, mask, properties), on_response)

    def search_regions_stream(self, lat: float, lon: float, distance: int, mask: int,
                              properties: Dict[str, str], on_response: Callable):
        self._perform_search(lambda: self.client.get_regions_stream(
            lat, lon, distance, mask, properties), on_response, is_stream=True)

    def _perform_search(self, task: Callable, on_response: Callable, is_stream: bool = False):
        """Run search tasks asynchronously with proper UI marshalling."""
        if self.is_searching():
            return

        self._searching_event.set()

        # Clear previous state and disable search UI on the UI thread
        def _prep_ui():
            self._toggle_search_ui(False)
            self._clear_results()

        self._ui_dispatch(_prep_ui)

        with self._state_lock:
            self._places.clear()

        def wrapped_task():
            try:
                if is_stream:
                    for response in task():
                        self._process_response(response, on_response)
                else:
                    response = task()
                    self._process_response(response, on_response)
            except Exception as e:
                self._ui_dispatch(lambda e=e: self._handle_search_error(e))
            finally:
                self._searching_event.clear()
                self._ui_dispatch(lambda: self._toggle_search_ui(True))

        threading.Thread(target=wrapped_task, daemon=True).start()

    def _process_response(self, response, on_response: Callable) -> None:
        """Update internal state (thread-safe) and fetch weather."""
        if response is None:
            return

        # Determine which field is present and extract places
        if hasattr(response, 'cities'):
            new_places = list(response.cities)
        else:
            new_places = list(response.regions)

        with self._state_lock:
            self._places.extend(new_places)

        self._ui_dispatch(lambda r=response: on_response(new_places))
        # Uncomment to get weather
        # self._weather.fetch_weather(new_places)

    def _handle_search_error(self, error):
        if isinstance(error, grpc.RpcError):
            details = error.details() if hasattr(error, 'details') else str(error)
            code = error.code() if hasattr(error, 'code') else 'UNKNOWN'
            messagebox.showerror('gRPC Error', f'Error ({code}): {details}')
        else:
            messagebox.showerror('Search Error', f'An error occurred: {str(error)}')
