import os
import platform
import tkinter as tk

import pyperclip
import sv_ttk

from grpc_client import GrpcClient
from search_manager import SearchManager
from utils import utils
from weather_manager import WeatherManager
from widgets import (
    CitySearchFrame,
    FeaturesFrame,
    MapWidget,
    PlacesFrame,
    RegionsSearchFrame,
    WeatherFrame,
)


class GeoApp:
    """Main application class for the Geo Client GUI."""

    def __init__(self, client: GrpcClient):
        self.root = tk.Tk()

        if platform.system() == 'Linux' and os.path.isfile('/proc/version'):
            with open('/proc/version', 'r') as f:
                if 'microsoft' in f.read().lower():
                    # Force xclip backend (Workaround for docker container)
                    # It's needed while
                    # https://github.com/asweigart/pyperclip/issues/194 is not fixed
                    pyperclip.set_clipboard('xclip')

        self._configure_root_window()

        self.weather_manager = WeatherManager(client, on_update=self.on_weather_update,
                                              ui_dispatch=lambda fn: self.root.after(0, fn))
        self.search_manager = SearchManager(client, self.toggle_search_ui, self.clear_search_results,
                                            weather_manager=self.weather_manager,
                                            ui_dispatch=lambda fn: self.root.after(0, fn))

        self._setup_widgets()
        self.root.mainloop()

    def _configure_root_window(self):
        """Configure the main window geometry and title."""
        self.root.title('Geo Client')
        self.root.geometry('1400x800')
        self.root.minsize(800, 600)
        sv_ttk.set_theme('dark')

    def _setup_widgets(self):
        for col in range(5):
            self.root.grid_columnconfigure(col, weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        # Create UI components
        self.city_search_frame = CitySearchFrame(
            self.root,
            self.search_manager,
            self.display_results,
            on_include_features_changed=self.on_include_features_toggle,
        )
        self.city_search_frame.grid(
            column=0, row=0, padx=10, pady=10, sticky='NSEW')

        self.weather_frame = WeatherFrame(self.root)
        self.weather_frame.grid(
            column=0, row=1, padx=10, pady=10, sticky='NSEW')

        self.map_widget = MapWidget(self.root)
        self.map_widget.grid(column=0, row=2, columnspan=4,
                             padx=10, pady=10, sticky='NSEW')

        self.features_frame = FeaturesFrame(
            self.root, self.on_feature_selected)
        self.features_frame.grid(
            column=4, row=2, padx=10, pady=10, sticky='NSEW')
        self.features_frame.hide()

        self.regions_search_frame = RegionsSearchFrame(
            self.root, self.search_manager, self.display_results)
        self.regions_search_frame.grid(
            column=3, row=0, rowspan=2, padx=10, pady=10, sticky='NSEW')

        self.places_frame = PlacesFrame(self.root, self.on_place_selected)
        self.places_frame.grid(column=4, row=0, columnspan=1,
                               rowspan=2, padx=10, pady=10, sticky='NSEW')

    def clear_search_results(self):
        self.places_frame.clear()
        self.weather_frame.clear()
        self.features_frame.clear()

    def toggle_search_ui(self, is_enabled: bool):
        """Enable/disable UI elements during async searching."""
        self.city_search_frame.set_search_state(is_enabled)
        self.regions_search_frame.set_search_state(is_enabled)

        if not is_enabled:
            self.root.title('Geo Client, searching...')
        else:
            self.root.title('Geo Client')

    def display_results(self, places):
        self.places_frame.add_places(places)

    def on_place_selected(self, index):
        place = self.search_manager.get_place(index)

        self.map_widget.set_marker(
            place.center.latitude, place.center.longitude, place.name)

        weather = self.weather_manager.get_weather(place)
        if weather:
            self.weather_frame.show_weather(
                weather, place_display=f'{place.name}, {place.country}')
        else:
            self.weather_frame.show_loading(
                place_display=f'{place.name}, {place.country}')
        self._update_features_for_place(place)

    def on_include_features_toggle(self, enabled: bool):
        if not enabled:
            self.features_frame.clear()
            self.features_frame.hide()
            return

        self.features_frame.show()
        current_place = self.search_manager.get_place(
            self.places_frame.get_current_place_id())
        self._update_features_for_place(current_place)

    def on_weather_update(self, key: utils.LocationKey, weather) -> None:
        """Set weather if needed"""
        # If the updated key is the currently selected city, refresh the panel
        place = self.search_manager.get_place(
            self.places_frame.get_current_place_id())
        if place and key == utils.key_for_location(place):
            if weather:
                self.weather_frame.show_weather(
                    weather, f'{place.name}, {place.country}')

    def _update_features_for_place(self, place):
        if not self.city_search_frame.include_details():
            self.features_frame.clear()
            self.features_frame.hide()
            return

        self.features_frame.show()
        if place and getattr(place, 'features', None):
            self.features_frame.set_features(place.features)
        else:
            self.features_frame.clear()

    def on_feature_selected(self, feature):
        name = feature.tags.get('name') or feature.tags.get(
            'name:en') or 'Feature'
        self.map_widget.set_marker(
            feature.position.latitude, feature.position.longitude, name)
