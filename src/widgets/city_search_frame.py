import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional

from search_manager import SearchManager
from utils import utils


class CitySearchFrame(ttk.LabelFrame):
    """Frame for city search functionality."""

    def __init__(
        self,
        parent,
        search_manager: SearchManager,
        on_response: Callable,
        on_include_features_changed: Optional[Callable[[bool], None]] = None,
        *args,
        **kwargs,
    ):
        super().__init__(parent, text='Search cities', padding='10', *args, **kwargs)
        self._on_response = on_response
        self.search_manager = search_manager
        self._on_include_features_changed = on_include_features_changed
        self._include_features = tk.BooleanVar(value=False)

        self._setup_ui()

    def _setup_ui(self):
        ttk.Label(self, text='City name or coordinates:').grid(
            column=0, row=0, padx=5, pady=5, sticky='E')

        self.search_entry = ttk.Entry(self)
        self.search_entry.grid(column=1, row=0, padx=5, pady=5, sticky='W')
        self.search_entry.bind(
            '<Return>', lambda e: self._handle_search_input())

        self.search_button = ttk.Button(
            self,
            text='Search',
            command=self._handle_search_input
        )
        self.search_button.grid(column=2, row=0, padx=5, pady=5, sticky='EW')

        self.include_features_checkbox = ttk.Checkbutton(
            self,
            text='Include features',
            variable=self._include_features,
            command=self._handle_include_features_toggle
        )
        self.include_features_checkbox.grid(
            column=0, row=1, columnspan=3, padx=5, pady=(0, 5), sticky='W')

    def _handle_search_input(self):
        input_text = self.search_entry.get().strip()
        if not input_text:
            messagebox.showwarning('Empty Search',
                                   'Please enter a city name or coordinates.')
            return

        coordinates = utils.parse_coordinates(input_text)
        if coordinates:
            (lat, long) = coordinates
            self.search_manager.search_cities_by_coordinates(
                lat, long, self.include_details(), self._on_response)
        else:
            self.search_manager.search_cities_by_name(
                input_text, self.include_details(), self._on_response)

    def set_search_state(self, is_enabled: bool):
        """Enable or disable search UI elements."""
        state = tk.NORMAL if is_enabled else tk.DISABLED
        self.search_button.config(state=state)
        self.search_entry.config(state=state)
        self.include_features_checkbox.config(state=state)

    def include_details(self):
        """Return True if details are needed."""
        return self._include_features.get()

    def _handle_include_features_toggle(self):
        if self._on_include_features_changed:
            self._on_include_features_changed(self.include_details())
