import os
from typing import List
from models.node import Node
from models.edge import Edge
from models.station import Station

# Part A: graph building from V1 data
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
metro_data_path = os.path.join(ROOT_DIR, "Version1/metro.txt")
station_data_path = os.path.join(ROOT_DIR,"Version1/pospoints.txt")

# Loads V1 nodes and edges from metro.txt
def load_metro_data():
    nodes: List[Node] = []
    edges: List[Edge] = []
    with open(metro_data_path, "r", encoding="utf-8") as f:
        # Skip the file description until the first node
        start_data = False
        for line in f.readlines():
            if "V 0000" in line:
                start_data = True

            # Node line
            if 'V' in line[0] and start_data:
                # V 0000 Abbesses ;12 ;False 0

                # {"V 0000 Abbesses ", "12 ", "False 0"}
                split_line = line.split(";")

                # {"V", "0000", "Abbesses"}
                first_part = split_line[0].split(" ")
                num_node = int(first_part[1])

                # Concatenate name (can be strings with space between)
                name_node = ""
                full_name = first_part[2:]
                full_name_len = len(full_name)
                for index, name in enumerate(full_name):
                    name_node += str(name)
                    if index < full_name_len - 2:
                        name_node += " "

                # "12 " -> "12"
                num_line = split_line[1][:-1]

                # "False 0" -> terminus = False
                last_part = split_line[2].split(" ")
                terminus = last_part[0] == "True"

                # The connection can have space
                connection = 0
                for num in last_part[1:]:
                    if num.isdigit():
                        connection = int(num)
                nodes.append(Node(num_node, name_node, num_line, terminus, connection))

            # Edge line: E node1 node2 time
            if 'E' in line[0] and start_data:
                split_line = line.split(" ")
                first_node_num = int(split_line[1])
                second_node_num = int(split_line[2])
                time = int(split_line[3])
                edges.append(Edge(nodes[first_node_num], nodes[second_node_num], time))
                nodes[first_node_num].add_neighbor(nodes[second_node_num])
    return nodes, edges

# Loads the station positions on the map (for display)
def load_stations_data():
    stations: List[Station] = []
    with open(station_data_path, "r", encoding="utf-8") as f:
        for line in f.readlines():
            # 907;682;Château@de@Vincennes
            split_line = line.split(";")
            x = int(split_line[0])
            y = int(split_line[1])
            station_name = split_line[2].strip().replace("@", " ")
            stations.append(Station(x, y, station_name))
    return stations