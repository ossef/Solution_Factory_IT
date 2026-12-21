import heapq
import math
from typing import List

from models.graph import Graph
from models.node import Node
from models.edge import Edge

# Connectivity: True if every node can be reached from starting_node
def depth_first_search(graph: Graph, starting_node: Node) -> bool:
    return dfs_aux(starting_node, set(), len(graph.nodes))

# Recursive depth first search
def dfs_aux(node: Node, visited: set[Node], graph_nodes_len: int) -> bool:
    visited.add(node)
    # Every node visited: the graph is connected
    if graph_nodes_len == len(visited):
        return True
    for n in node.neighbors:
        if n not in visited:
            if dfs_aux(n, visited, graph_nodes_len):
                return True
    return False

# Minimum spanning tree: returns its edges and its total weight
def kruskal(graph: Graph) -> tuple[List[Edge], int]:
    # At first, each node is its own group
    parent: List[int] = []
    for i in range(len(graph.nodes)):
        parent.append(i)
    tree: List[Edge] = []
    total_time: int = 0
    # Edges from shortest to longest
    sorted_edges = sorted(graph.edges, key=lambda edge: edge.time)

    for edge in sorted_edges:
        root1 = find_root(parent, edge.first_node.num)
        root2 = find_root(parent, edge.second_node.num)
        # Different groups: the edge creates no cycle
        if root1 != root2:
            # Merge both groups
            parent[root1] = root2
            tree.append(edge)
            total_time += edge.time

    return tree, total_time

# Goes up to the root of the node's group
def find_root(parent: List[int], num: int) -> int:
    while parent[num] != num:
        num = parent[num]
    return num

# Shortest path between two nodes: returns the total time and the path
def dijkstra_between_nodes(graph: Graph, starting_node: Node, ending_node: Node) -> tuple[float, List[Node]]:
    n = len(graph.nodes)
    # Best known time for each node
    times = [math.inf] * n
    # Previous node on the best path
    previous_nodes: List[int | None] = [None] * n

    times[starting_node.num] = 0
    # Priority queue (time, node
    queue = [(0, starting_node.num)]

    while queue:
        current_time, current_num = heapq.heappop(queue)
        # End node popped
        if current_num == ending_node.num:
            break
        # If a better time was already found
        if current_time > times[current_num]:
            continue
        for neighbor_num, edge_time in graph.adjacency[current_num]:
            new_time = current_time + edge_time
            # Going through current_num is faster for this neighbor
            if new_time < times[neighbor_num]:
                times[neighbor_num] = new_time
                previous_nodes[neighbor_num] = current_num
                heapq.heappush(queue, (new_time, neighbor_num))

    # End node unreachable
    if times[ending_node.num] == math.inf:
        return math.inf, []

    # Rebuild the path by going back from the end to the start
    path: List[Node] = []
    current_num = ending_node.num

    while current_num is not None:
        path.append(graph.nodes[current_num])
        current_num = previous_nodes[current_num]

    path.reverse()
    return times[ending_node.num], path

# Shortest path between two station names
def dijkstra_between_stations(graph: Graph, starting_name: str, ending_name: str) -> tuple[float, List[Node]]:
    best_time = math.inf
    best_path: List[Node] = []

    for starting_node in graph.nodes:
        if starting_node.name != starting_name:
            continue
        for ending_node in graph.nodes:
            if ending_node.name == ending_name:
                time, path = dijkstra_between_nodes(graph, starting_node, ending_node)
                # Keep the fastest route
                if time < best_time:
                    best_time = time
                    best_path = path

    return best_time, best_path

# Direction of a ride: follows the same line up to the terminus and returns its name
def find_direction(previous_node: Node, node: Node) -> str:
    # Going backwards is forbidden
    visited: set[Node] = {previous_node}
    while not node.terminus:
        visited.add(node)
        next_node = None
        # Unvisited neighbor on the same line
        for neighbor in node.neighbors:
            if neighbor.num_line == node.num_line and neighbor not in visited:
                next_node = neighbor
        # End of the line reached without a terminus
        if next_node is None:
            break
        node = next_node
    return node.name