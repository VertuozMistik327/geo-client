import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable

from grpc_client import GeographicalFeature
from search_manager import SearchManager
from utils import utils

from .integer_spinbox import IntegerSpinbox


class RegionsSearchFrame(ttk.LabelFrame):
    """Frame for regions search functionality."""

    def __init__(self, parent, search_manager: SearchManager, on_response: Callable, *args, **kwargs):
        super().__init__(parent, text='Regions search', padding='10', *args, **kwargs)
        self.search_manager = search_manager
        self._on_response = on_response
        self.mask = 0

        self._setup_ui()

    def _setup_ui(self):
        ttk.Label(self, text='Coordinates (lat long):').pack(anchor=tk.W)
        self.regions_coord_entry = ttk.Entry(self)
        self.regions_coord_entry.pack(anchor=tk.W, pady=10)
        self.regions_coord_entry.bind('<Return>', lambda e: self._search_regions())

        for feature in GeographicalFeature:
            if feature == GeographicalFeature.UNSPECIFIED:
                continue

            var = tk.BooleanVar()
            ttk.Checkbutton(
                self,
                text=feature.display_name,
                variable=var,
                command=lambda f=feature, v=var: self._mask_update_handler(f, v.get())
            ).pack(anchor=tk.W, side='top', pady=2)

        self.min_peak_height_spinbox = IntegerSpinbox(
            self,
            prefix='Min peak height (m): ',
            min_value=1,
            max_value=10000,
            default=1000
        )
        self.min_peak_height_spinbox.pack_forget()

        self.distance_spinbox = IntegerSpinbox(
            self,
            prefix='Distance (km): ',
            min_value=1,
            max_value=1000,
            default=100
        )
        self.distance_spinbox.pack(anchor=tk.W, side='top', pady=5)

        self.search_regions_button = ttk.Button(
            self,
            text='Search Regions',
            command=self._search_regions
        )
        self.search_regions_button.pack(anchor=tk.W, side='bottom', pady=10)

    def _search_regions(self):
        try:
            coordinates = utils.parse_coordinates(self.regions_coord_entry.get().strip())
            if not coordinates:
                raise ValueError('Invalid coordinates input')

            (lat, lon) = coordinates
            distance = self.distance_spinbox.get()
            properties = {}

            if self.mask & GeographicalFeature.PEAKS:
                properties['minPeakHeight'] = str(self.min_peak_height_spinbox.get())

        except ValueError as e:
            messagebox.showwarning('Invalid Input',
                                   f'Please check input values:\n{str(e)}')
            return

        self.search_manager.search_regions(lat, lon, distance, self.mask, properties,
                                           self._on_response)
        # self.search_manager.search_regions_stream(
        #     lat, lon, distance, self.mask, properties, self._on_response)

    def _mask_update_handler(self, feature: GeographicalFeature, enabled: bool):
        """Update the geographical feature mask."""
        if enabled:
            self.mask |= feature
        else:
            self.mask &= ~feature

        if feature == GeographicalFeature.PEAKS:
            self._toggle_peak_height_visibility(enabled)

    def _toggle_peak_height_visibility(self, visible: bool):
        """Show or hide the peak height spinbox."""
        if visible:
            self.min_peak_height_spinbox.pack(anchor=tk.W, side='top', pady=10)
        else:
            self.min_peak_height_spinbox.pack_forget()

    def set_search_state(self, is_enabled: bool):
        """Enable or disable search UI elements."""
        state = tk.NORMAL if is_enabled else tk.DISABLED
        self.search_regions_button.config(state=state)
        self.regions_coord_entry.config(state=state)
