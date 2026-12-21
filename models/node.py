from __future__ import annotations

from typing import List

# A node is a station on a given line
class Node:
    def __init__(self, num: int, name: str, num_line: str, terminus: bool, connection: int):
        self.num: int = num # node number (index)
        self.name: str = name # station name
        self.num_line: str = num_line # line name
        self.terminus: bool = terminus # True if the station is a terminus
        self.connection: int = connection # branch number
        self.neighbors: List[Node] = []

    # Undirected graph: the link is added in both directions
    def add_neighbor(self, other: Node):
        self.neighbors.append(other)
        other.neighbors.append(self)

    def print_node(self):
       print(f"{self.num} {self.name} {self.num_line} {self.terminus} {self.connection}")