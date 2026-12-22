# pages that return HTML

from flask import Flask, jsonify, render_template, request
from services.graph_service import load_version_data, apply_dijkstra

app = Flask(__name__)
nodes, edges = ([],[])
stations = []

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/api/graph')
def graph_data():
    version = request.args.get("version", "V1")

    nodes, edges = load_version_data(version)[0]
    stations = load_version_data(version)[1]

    positions = {station.station_name.strip(): station for station in stations}

    return jsonify({
        "nodes": [
            {
                "id": str(node.num),
                "name": node.name,
                "line" : node.num_line,
                "x": positions[node.name.strip()].x
                    if node.name.strip() in positions else None,
                "y": positions[node.name.strip()].y
                    if node.name.strip() in positions else None,
            }
            for node in nodes
        ],
        "edges": [
            {
                "from": str(edge.first_node.num),
                "to": str(edge.second_node.num),
                "time": edge.time,
            }
            for edge in edges
        ],
    })


@app.route('api/route')
def route():
    depart_name = request.args.get("depart")
    arrivee_name = request.args.get("arrivee")

    #todo : valider deux champs depart / arrivee
    try:
        depart_node = list(filter(lambda x: x["name"] == depart_name, nodes))
        arrivee_node = list(filter(lambda x: x["name"] == arrivee_name, nodes))
    except KeyError:
        print("Stations non trouvé")
        return

    return apply_dijkstra(nodes, edges, stations, depart_node, arrivee_node)

    #todo : dijkstra, puis retour/afficher temps total & liste stations

