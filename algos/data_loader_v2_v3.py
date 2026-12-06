import csv
import os
from typing import List
from models.node import Node
from models.edge import Edge

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
routes_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "routes.txt")
trips_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "trips.txt")
stops_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "stops.txt")
stop_times_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "stop_times.txt")

def load_metro_routes() -> dict[str, str]:
    routes: dict[str, str] = {}
    with open(routes_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["route_type"] == "1":
                routes[row["route_id"]] = row["route_short_name"]
    return routes

def load_metro_trips(routes: dict[str, str]) -> dict[str, str]:
    trips: dict[str, str] = {}
    with open(trips_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["route_id"] in routes:
                trips[row["trip_id"]] = row["route_id"]
    return trips

def load_stops() -> dict[str, tuple[str, str]]:
    stops: dict[str, tuple[str, str]] = {}
    with open(stops_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            stops[row["stop_id"]] = (row["stop_name"], row["parent_station"])
    return stops

def time_to_seconds(text: str) -> int:
    hours, minutes, seconds = text.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)

def load_trips_stops(trips: dict[str, str]) -> dict[str, list]:
    trips_stops: dict[str, list] = {}
    with open(stop_times_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            trip_id = row["trip_id"]
            if trip_id not in trips:
                continue
            if trip_id not in trips_stops:
                trips_stops[trip_id] = []
            trips_stops[trip_id].append((int(row["stop_sequence"]), row["stop_id"], time_to_seconds(row["arrival_time"])))
    for stops in trips_stops.values():
        stops.sort()
    return trips_stops