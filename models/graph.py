from typing import List, Tuple
from models.node import Node
from models.edge import Edge
from models.station import Station

# A graph is a collection of nodes and edges representing the transportation network
class Graph:
    def __init__(self, nodes: List[Node], edges: List[Edge], stations: List[Station]):
        self.nodes: List[Node] = nodes
        self.edges: List[Edge] = edges
        self.stations: List[Station] = stations
        # adjacency[num] = list of (neighbor number, time) for node num, used by Dijkstra
        self.adjacency: List[List[Tuple[int, int]]] = [[] for _ in nodes]
        for edge in edges:
            # Undirected graph: each edge is added in both directions
            self.adjacency[edge.first_node.num].append((edge.second_node.num, edge.time))
            self.adjacency[edge.second_node.num].append((edge.first_node.num, edge.time))


