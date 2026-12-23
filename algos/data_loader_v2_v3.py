import csv
import os
from typing import List
from models.node import Node
from models.edge import Edge

# Project root folder, so files are found whatever the launch folder is
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
routes_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "routes.txt")
trips_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "trips.txt")
stops_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "stops.txt")
stop_times_data_path = os.path.join(ROOT_DIR, "Version2_Version3", "stop_times.txt")

# route_id -> line name ("1", "3B"...), metro only
def load_metro_routes() -> dict[str, str]:
    routes: dict[str, str] = {}
    with open(routes_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            # route_type 1 = metro
            if row["route_type"] == "1":
                routes[row["route_id"]] = row["route_short_name"]
    return routes

# trip_id -> line name, metro trips only
def load_metro_trips(routes: dict[str, str]) -> dict[str, str]:
    trips: dict[str, str] = {}
    with open(trips_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["route_id"] in routes:
                trips[row["trip_id"]] = routes[row["route_id"]]
    return trips

# stop_id (a platform) -> station name
def load_stops() -> dict[str, str]:
    stops: dict[str, str] = {}
    with open(stops_data_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            stops[row["stop_id"]] = row["stop_name"]
    return stops

# "05:38:00" -> 20280 seconds since midnight
def time_to_seconds(text: str) -> int:
    hours, minutes, seconds = text.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)

# Builds V2 nodes and edges from the GTFS files
def load_v2_data() -> tuple[List[Node], List[Edge]]:
    trips = load_metro_trips(load_metro_routes())
    stops = load_stops()

    nodes: List[Node] = []
    edges: List[Edge] = []
    # (name, line) -> node number
    num_by_key: dict[tuple[str, str], int] = {}
    # Node pairs already linked, to avoid duplicate edges
    linked: set[tuple[int, int]] = set()

    # Stop read just before in the file
    previous_trip = ""
    previous_num = 0
    previous_time = 0
    # stop_times.txt is sorted trip by trip, in stop order
    with open(stop_times_data_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            required_fields = ("trip_id", "arrival_time", "stop_id")
            missing_fields = [
                field for field in required_fields
                if not row.get(field)
            ]
            if missing_fields:
                missing = ", ".join(missing_fields)
                raise ValueError(
                    f"{stop_times_data_path}, ligne {reader.line_num}: "
                    f"champ(s) manquant(s) ({missing}); fichier GTFS incomplet ou invalide."
                )

            trip_id = row["trip_id"]
            # Skip everything that is not metro
            if trip_id not in trips:
                continue

            stop_id = row["stop_id"]
            if stop_id not in stops:
                raise ValueError(
                    f"{stop_times_data_path}, ligne {reader.line_num}: "
                    f"stop_id inconnu ({stop_id}). Vérifiez le fichier stops.txt."
                )
            name = stops[stop_id]
            line = trips[trip_id]
            time = time_to_seconds(row["arrival_time"])

            # Create the node if it does not exist yet
            if (name, line) not in num_by_key:
                num_by_key[(name, line)] = len(nodes)
                nodes.append(Node(len(nodes), name, line, False, 0))
            num = num_by_key[(name, line)]

            # Same trip as the previous row: the two stops are consecutive
            if trip_id == previous_trip:
                pair = (min(previous_num, num), max(previous_num, num))
                if pair not in linked:
                    linked.add(pair)
                    # Weight = travel time between the two stops
                    edges.append(Edge(nodes[previous_num], nodes[num], time - previous_time))

            previous_trip = trip_id
            previous_num = num
            previous_time = time

    # Transfers: same name = same station on two lines
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[i].name == nodes[j].name:
                edges.append(Edge(nodes[i], nodes[j], 0))

    # Fill each node's neighbors
    for edge in edges:
        edge.first_node.add_neighbor(edge.second_node)

    return nodes, edges