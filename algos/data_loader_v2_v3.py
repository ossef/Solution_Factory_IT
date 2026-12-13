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
                trips[row["trip_id"]] = routes[row["route_id"]]
    return trips

def load_stops() -> dict[str, str]:
    stops: dict[str, str] = {}
    with open(stops_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            stops[row["stop_id"]] = row["stop_name"]
    return stops

def time_to_seconds(text: str) -> int:
    hours, minutes, seconds = text.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)

def load_v2_data() -> tuple[List[Node], List[Edge]]:
    trips = load_metro_trips(load_metro_routes())
    stops = load_stops()

    nodes: List[Node] = []
    edges: List[Edge] = []
    num_by_key: dict[tuple[str, str], int] = {}
    linked: set[tuple[int, int]] = set()

    previous_trip = ""
    previous_num = 0
    previous_time = 0
    with open(stop_times_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            trip_id = row["trip_id"]
            if trip_id not in trips:
                continue
            name = stops[row["stop_id"]]
            line = trips[trip_id]
            time = time_to_seconds(row["arrival_time"])

            if (name, line) not in num_by_key:
                num_by_key[(name, line)] = len(nodes)
                nodes.append(Node(len(nodes), name, line, False, 0))
            num = num_by_key[(name, line)]

            if trip_id == previous_trip:
                pair = (min(previous_num, num), max(previous_num, num))
                if pair not in linked:
                    linked.add(pair)
                    edges.append(Edge(nodes[previous_num], nodes[num], time - previous_time))

            previous_trip = trip_id
            previous_num = num
            previous_time = time

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[i].name == nodes[j].name:
                edges.append(Edge(nodes[i], nodes[j], 0))

    for edge in edges:
        edge.first_node.add_neighbor(edge.second_node)

    return nodes, edges