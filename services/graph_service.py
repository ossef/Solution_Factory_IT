from algos.data_loader import load_metro_data, load_stations_data
from algos.data_loader_v2_v3 import load_v2_data
from algos.algos import dijkstra_between_stations
from models.graph import Graph



def load_version_data(version):
    match(version):
        case "V1":
            return load_metro_data(), load_stations_data()
        case "V2":
            return load_v2_data(), []
        case "V3":
            return [], []

def apply_dijkstra(nodes, edges, stations, depart, arrivee):
    return dijkstra_between_stations(Graph(nodes, edges, stations), depart, arrivee)
