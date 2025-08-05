from tkintermapview import TkinterMapView


class MapWidget(TkinterMapView):
    """Wrapper for the map widget functionality."""

    def __init__(self, parent):
        super().__init__(parent)

    def set_marker(self, latitude: float, longitude: float, name: str):
        """Set marker and position."""
        self.delete_all_marker()
        self.set_position(latitude, longitude)
        super().set_marker(latitude, longitude, text=name)
