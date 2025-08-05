from typing import Optional, Tuple, Union

import proto.geo_pb2 as geo_pb2


def parse_coordinates(text: str) -> Optional[Tuple[float, float]]:
    """Parse coordinates from text input ('lat lon')."""
    try:
        parts = text.strip().split()
        if len(parts) == 2:
            return float(parts[0]), float(parts[1])
    except (ValueError, IndexError):
        pass
    return None


LocationKey = tuple[float, float]  # Rounded (lat, lon)


def key_for_location(obj: Union[geo_pb2.Place, geo_pb2.Point]) -> LocationKey:
    """Return a cache key (rounded lat, lon) for a Place or a Point."""
    if isinstance(obj, geo_pb2.Place):
        lat = obj.center.latitude
        lon = obj.center.longitude
    else:
        lat = obj.latitude
        lon = obj.longitude
    return (round(lat, 6), round(lon, 6))
