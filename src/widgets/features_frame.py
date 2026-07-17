import tkinter as tk
from tkinter import ttk
from typing import Callable, Iterable, List, Optional

import proto.geo_pb2 as geo_pb2


_IGNORED_TAGS = {'name', 'name:en'}
_ALL_TYPES_LABEL = 'All'


class FeaturesFrame(ttk.LabelFrame):
    """Widget for displaying features of the selected place."""

    def __init__(
        self,
        parent,
        on_feature_selected: Callable[[geo_pb2.Place.TaggedFeature], None],
        *args,
        **kwargs,
    ):
        super().__init__(parent, text='Features', padding='10', *args, **kwargs)
        self._on_feature_selected = on_feature_selected
        self._features: List[geo_pb2.Place.TaggedFeature] = []
        self._features_with_type: List[tuple[geo_pb2.Place.TaggedFeature, Optional[str]]] = [
        ]
        self._visible_features: List[geo_pb2.Place.TaggedFeature] = []
        self._type_var = tk.StringVar()

        self._setup_ui()
        self._set_controls_state(enabled=False)

    def _setup_ui(self):
        ttk.Label(self, text='Feature type:').grid(column=0, row=0, sticky='W')

        self.type_combobox = ttk.Combobox(
            self,
            state='readonly',
            textvariable=self._type_var,
            width=20,
        )
        self.type_combobox.grid(column=1, row=0, padx=5, pady=5, sticky='EW')
        self.type_combobox.bind('<<ComboboxSelected>>',
                                lambda e: self._populate_feature_list())

        self.features_list = tk.Listbox(self, width=45, height=12)
        scrollbar = ttk.Scrollbar(
            self, orient='vertical', command=self.features_list.yview)
        self.features_list.config(yscrollcommand=scrollbar.set)
        self.features_list.grid(
            column=0, row=1, columnspan=2, sticky='NSEW', padx=5, pady=5)
        scrollbar.grid(column=2, row=1, sticky='NS', padx=(0, 5), pady=5)
        self.features_list.bind('<<ListboxSelect>>', self._on_feature_click)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

    def show(self):
        """Make the widget visible."""
        self.grid()

    def hide(self):
        """Hide the widget but keep its grid configuration."""
        self.grid_remove()

    def clear(self):
        """Clear all features and disable controls."""
        self._features.clear()
        self._features_with_type.clear()
        self._visible_features.clear()
        self._type_var.set('')
        self.type_combobox['values'] = []
        self.features_list.delete(0, tk.END)
        self._set_controls_state(enabled=False)

    def set_features(self, features: Iterable[geo_pb2.Place.TaggedFeature]):
        """Populate the widget with features for the selected place."""
        self._features = list(features) if features else []
        self._features_with_type = [
            (feature, self._extract_type(feature)) for feature in self._features]

        types = sorted({t for _, t in self._features_with_type if t})
        if types:
            self.type_combobox['values'] = [_ALL_TYPES_LABEL, *types]
            if self._type_var.get() not in types:
                self._type_var.set(_ALL_TYPES_LABEL)
        else:
            self.type_combobox['values'] = []
            self._type_var.set('')

        self._populate_feature_list()
        self._set_controls_state(enabled=bool(self._features))

    def _populate_feature_list(self):
        """Refresh the listbox according to the currently selected type."""
        self.features_list.delete(0, tk.END)
        self._visible_features.clear()

        selected_type = self._type_var.get()
        for feature, feature_type in self._features_with_type:
            if selected_type and selected_type != _ALL_TYPES_LABEL and feature_type != selected_type:
                continue

            self._visible_features.append(feature)
            label = self._format_label(feature, feature_type)
            self.features_list.insert(tk.END, label)

        if not self._visible_features:
            self.features_list.insert(tk.END, 'No features found')
        else:
            self.features_list.select_set(0)

    def _on_feature_click(self, event):
        if not self._visible_features or self.features_list['state'] == tk.DISABLED:
            return

        selection = event.widget.curselection()
        if not selection:
            return

        index = selection[0]
        if index >= len(self._visible_features):
            return

        feature = self._visible_features[index]
        self._on_feature_selected(feature)

    def _extract_type(self, feature: geo_pb2.Place.TaggedFeature) -> Optional[str]:
        """Return the first non-name tag value as a type."""
        for key, value in feature.tags.items():
            if key in _IGNORED_TAGS:
                continue
            if value:
                return value
            return key
        return None

    def _format_label(self, feature: geo_pb2.Place.TaggedFeature, feature_type: Optional[str]) -> str:
        name = feature.tags.get('name') or feature.tags.get(
            'name:en') or 'Unnamed'
        type_display = feature_type or 'feature'
        return f'{name} ({type_display})'

    def _set_controls_state(self, *, enabled: bool):
        state = 'readonly' if enabled else 'disabled'
        self.type_combobox.config(state=state)
        list_enabled = enabled and bool(self._visible_features)
        self.features_list.config(
            state=tk.NORMAL if list_enabled else tk.DISABLED)
