import os
import sys
from datetime import datetime
from enum import IntFlag
from typing import Dict

# Add the parent directory to Python path to access the proto module
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import grpc
from google.protobuf.timestamp_pb2 import Timestamp

import proto.geo_pb2 as geo_pb2
import proto.geo_pb2_grpc as geo_pb2_grpc


class GrpcClient:
    def __init__(self, host: str, port: int):
        """Initialize the gRPC client."""
        self.channel = grpc.insecure_channel(f'{host}:{port}')
        self.stub = geo_pb2_grpc.GeoStub(self.channel)

    def __del__(self):
        """Clean up the channel when the object is destroyed."""
        self.channel.close()

    def get_cities_by_name(self, name: str, include_details: bool) -> geo_pb2.CitiesResponse:
        """Search cities by name using gRPC API."""
        request = geo_pb2.CitiesRequest(name=name, include_details=include_details)
        return self.stub.GetCities(request)

    def get_cities_by_coordinates(self, latitude: float, longitude: float,
                                  include_details: bool) -> geo_pb2.CitiesResponse:
        """Search cities by coordinates using gRPC API."""
        position = geo_pb2.Point(latitude=latitude, longitude=longitude)
        request = geo_pb2.CitiesRequest(position=position, include_details=include_details)
        return self.stub.GetCities(request)

    def get_regions(self, latitude: float, longitude: float, distance: int,
                    feature_mask: int, properties: Dict[str, str]) -> geo_pb2.RegionsResponse:
        """Search regions with given parameters using gRPC API."""
        position = geo_pb2.Point(latitude=latitude, longitude=longitude)
        prefs = geo_pb2.RegionsRequest.Preferences(mask=feature_mask, properties=properties)
        request = geo_pb2.RegionsRequest(position=position, distance_km=distance, prefs=prefs)
        return self.stub.GetRegions(request)

    def get_regions_stream(self, latitude: float, longitude: float, distance: int,
                           feature_mask: int, properties: Dict[str, str]) -> geo_pb2.RegionsResponse:
        """Search regions with given parameters using gRPC API (stream version)."""
        position = geo_pb2.Point(latitude=latitude, longitude=longitude)
        prefs = geo_pb2.RegionsRequest.Preferences(mask=feature_mask, properties=properties)
        request = geo_pb2.RegionsRequest(position=position, distance_km=distance, prefs=prefs)
        # Make the streaming call
        try:
            responses = self.stub.GetRegionsStream(request)

            # Yield each response as it comes in
            for response in responses:
                yield response

        except grpc.RpcError as e:
            # Re-raise gRPC errors to be handled by the caller
            raise e
        except Exception as e:
            # Wrap other exceptions
            raise grpc.RpcError(f'Unexpected error in stream: {str(e)}')

    def get_weather(self, points: list[geo_pb2.Point], from_dt: datetime, to_dt: datetime,
                    num_years: int) -> geo_pb2.WeatherResponse:
        """Request aggregated (historical) weather for the given points and date window."""
        ts_from = Timestamp()
        ts_from.FromDatetime(from_dt)
        ts_to = Timestamp()
        ts_to.FromDatetime(to_dt)
        request = geo_pb2.WeatherRequest(locations=points, from_date=ts_from,
                                         to_date=ts_to, num_years=num_years)
        return self.stub.GetWeather(request)


class GeographicalFeature(IntFlag):
    UNSPECIFIED = geo_pb2.RegionsRequest.Preferences.GeographicalFeature.GEOGRAPHICAL_FEATURE_UNSPECIFIED
    INTERNATIONAL_AIRPORTS = geo_pb2.RegionsRequest.Preferences.GeographicalFeature.GEOGRAPHICAL_FEATURE_INTERNATIONAL_AIRPORTS
    PEAKS = geo_pb2.RegionsRequest.Preferences.GeographicalFeature.GEOGRAPHICAL_FEATURE_PEAKS
    SEA_BEACHES = geo_pb2.RegionsRequest.Preferences.GeographicalFeature.GEOGRAPHICAL_FEATURE_SEA_BEACHES
    SALT_LAKES = geo_pb2.RegionsRequest.Preferences.GeographicalFeature.GEOGRAPHICAL_FEATURE_SALT_LAKES

    @property
    def display_name(self):
        names = {
            GeographicalFeature.UNSPECIFIED: 'No Filter',
            GeographicalFeature.INTERNATIONAL_AIRPORTS: 'International Airports',
            GeographicalFeature.PEAKS: 'Mountain Peaks',
            GeographicalFeature.SEA_BEACHES: 'Sea Beaches',
            GeographicalFeature.SALT_LAKES: 'Salt Lakes'
        }

        return names.get(self, 'Unknown')
