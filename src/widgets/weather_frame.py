import tkinter as tk
from tkinter import ttk
from typing import Optional


class WeatherFrame(ttk.LabelFrame):
    """Frame for displaying weather."""

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, text='Weather', padding='10', *args, **kwargs)
        self._setup_ui()

    def _setup_ui(self):
        # Header / status
        self._place_var = tk.StringVar(value='No place selected')
        self._status_var = tk.StringVar(value='—')
        ttk.Label(self, textvariable=self._place_var, font=('TkDefaultFont', 10, 'bold')).grid(
            column=0, row=0, columnspan=2, sticky='W'
        )
        ttk.Label(self, textvariable=self._status_var).grid(
            column=0, row=1, columnspan=2, sticky='W', pady=(2, 8)
        )

        # Temperature rows
        self._min_var = tk.StringVar(value='—')
        self._avg_var = tk.StringVar(value='—')
        self._max_var = tk.StringVar(value='—')

        ttk.Label(self, text='Min (°C):').grid(column=0, row=2, sticky='E', padx=5, pady=2)
        ttk.Label(self, textvariable=self._min_var).grid(column=1, row=2, sticky='W', padx=5, pady=2)

        ttk.Label(self, text='Avg (°C):').grid(column=0, row=3, sticky='E', padx=5, pady=2)
        ttk.Label(self, textvariable=self._avg_var).grid(column=1, row=3, sticky='W', padx=5, pady=2)

        ttk.Label(self, text='Max (°C):').grid(column=0, row=4, sticky='E', padx=5, pady=2)
        ttk.Label(self, textvariable=self._max_var).grid(column=1, row=4, sticky='W', padx=5, pady=2)

        for i in range(2):
            self.grid_columnconfigure(i, weight=1)

    def show_loading(self, place_display: str) -> None:
        self._place_var.set(place_display)
        self._status_var.set('Loading weather…')
        self._min_var.set('—')
        self._avg_var.set('—')
        self._max_var.set('—')

    def show_weather(self, weather, place_display: Optional[str] = None) -> None:
        if place_display:
            self._place_var.set(place_display)
        self._status_var.set('Latest historical averages')
        self._min_var.set(f'{weather.min_temperature:.1f}' if weather is not None else '—')
        self._avg_var.set(f'{weather.average_temperature:.1f}' if weather is not None else '—')
        self._max_var.set(f'{weather.max_temperature:.1f}' if weather is not None else '—')

    def clear(self) -> None:
        self._place_var.set('No place selected')
        self._status_var.set('—')
        self._min_var.set('—')
        self._avg_var.set('—')
        self._max_var.set('—')
