import tkinter as tk
from tkinter import ttk
from typing import List, Callable


class PlacesFrame(ttk.LabelFrame):
    """Frame for displaying places list."""

    def __init__(self, parent, selection_handler: Callable, *args, **kwargs):
        super().__init__(parent, text='Cities/regions', padding='10', *args, **kwargs)
        self.selection_handler = selection_handler
        self._current_place_id = 0

        self._setup_ui()

    def _setup_ui(self):
        self.places_list = tk.Listbox(self, width=50)
        self.places_scrollbar = ttk.Scrollbar(self, orient='vertical', command=self.places_list.yview)

        self.places_list.pack(side='left', fill='both', expand=True)
        self.places_scrollbar.pack(side='right', fill='y')

        self.places_list.config(yscrollcommand=self.places_scrollbar.set)
        self.places_list.bind('<<ListboxSelect>>', self._on_place_selected)

    def clear(self):
        """Clear the places list."""
        self.places_list.delete(0, tk.END)

    def add_places(self, places: List):
        """Add a places to the list."""
        need_select_firs = self.places_list.size() == 0
        for place in places:
            self.places_list.insert(tk.END, f'{place.name}, {place.country}')

        if need_select_firs:
            if self.places_list.size() > 0:
                self.places_list.select_set(0)
                self.places_list.event_generate('<<ListboxSelect>>')
            else:
                self.places_list.insert(tk.END, 'No cities found', '')

    def _on_place_selected(self, event):
        lb = event.widget
        selection = lb.curselection()

        if not selection:
            return

        self._current_place_id = selection[0]
        self.selection_handler(self._current_place_id)

    def get_current_place_id(self) -> int:
        return self._current_place_id
