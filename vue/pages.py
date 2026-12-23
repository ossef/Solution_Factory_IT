# pages that return HTML

from datetime import datetime, timedelta

from flask import Flask, jsonify, render_template, request
from services.graph_service import load_version_data, apply_dijkstra
from algos.algos import depth_first_search, kruskal
from models.graph import Graph

app = Flask(__name__)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/api/graph')
def graph_data():
    version = request.args.get("version", "V1").strip().upper()
    if version not in {"V1", "V2"}:
        return jsonify({"error": f"Version indisponible : {version}"}), 400

    try:
        (nodes, edges), stations = load_version_data(version)
    except FileNotFoundError as error:
        return jsonify({
            "error": f"Données manquantes pour {version}: {error.filename}",
            "code": "data_unavailable",
        }), 503
    except ValueError as error:
        return jsonify({
            "error": str(error),
            "code": "invalid_data",
        }), 422

    positions = {station.station_name.strip(): station for station in stations}

    return jsonify({
        "version": version,
        "nodes": [
            {
                "id": str(node.num),
                "name": node.name,
                "line": node.num_line,
                "x": positions[node.name.strip()].x
                if node.name.strip() in positions else None,
                "y": positions[node.name.strip()].y
                if node.name.strip() in positions else None,
            }
            for node in nodes
        ],
        "edges": [
            {
                "id": f"edge-{min(edge.first_node.num, edge.second_node.num)}-{max(edge.first_node.num, edge.second_node.num)}",
                "from": str(edge.first_node.num),
                "to": str(edge.second_node.num),
                "time": edge.time,
            }
            for edge in edges
        ],
    })


@app.route('/api/route', methods=['POST'])
def route():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error": "Le corps de la requête doit être un objet JSON.",
            "code": "invalid_request",
        }), 400

    depart_value = data.get("depart")
    arrivee_value = data.get("arrivee")
    if not isinstance(depart_value, str) or not isinstance(arrivee_value, str):
        return jsonify({
            "error": "Les stations de départ et d’arrivée doivent être du texte.",
            "code": "invalid_stations",
        }), 400

    depart_name = depart_value.strip()
    arrivee_name = arrivee_value.strip()
    if not depart_name or not arrivee_name:
        return jsonify({
            "error": "Renseignez une station de départ et une station d’arrivée.",
            "code": "missing_stations",
        }), 400

    desired_arrival_value = data.get("arrivee_souhaitee", "")
    if not isinstance(desired_arrival_value, str):
        return jsonify({
            "error": "La date d’arrivée souhaitée doit être du texte.",
            "code": "invalid_arrival_datetime",
        }), 400

    desired_arrival = None
    if desired_arrival_value.strip():
        try:
            desired_arrival = datetime.fromisoformat(desired_arrival_value)
        except ValueError:
            return jsonify({
                "error": "La date d’arrivée souhaitée est invalide.",
                "code": "invalid_arrival_datetime",
            }), 400

    version = str(data.get("version", "V1")).strip().upper()
    if version not in {"V1", "V2"}:
        return jsonify({
            "error": f"Version indisponible : {version}",
            "code": "version_unavailable",
        }), 400

    try:
        (nodes, edges), stations = load_version_data(version)
    except FileNotFoundError as error:
        return jsonify({
            "error": f"Données manquantes pour {version}: {error.filename}",
            "code": "data_unavailable",
        }), 503
    except ValueError as error:
        return jsonify({
            "error": str(error),
            "code": "invalid_data",
        }), 422

    names_by_key = {node.name.casefold(): node.name for node in nodes}
    depart = names_by_key.get(depart_name.casefold())
    arrivee = names_by_key.get(arrivee_name.casefold())
    if depart is None or arrivee is None:
        missing = []
        if depart is None:
            missing.append(f"la station de départ « {depart_name} »")
        if arrivee is None:
            missing.append(f"la station d’arrivée « {arrivee_name} »")
        return jsonify({
            "error": f"Station inconnue : {' et '.join(missing)}.",
            "code": "unknown_station",
        }), 404

    total_time, path = apply_dijkstra(nodes, edges, stations, depart, arrivee)
    if not path:
        return jsonify({
            "error": f"Aucun itinéraire trouvé entre {depart} et {arrivee}.",
            "code": "no_path",
        }), 404

    route_edges = [
        f"edge-{min(first.num, second.num)}-{max(first.num, second.num)}"
        for first, second in zip(path, path[1:])
    ]
    response = {
        "version": version,
        "time_seconds": total_time,
        "path": [
            {"id": str(node.num), "name": node.name, "line": node.num_line}
            for node in path
        ],
        "edges": route_edges,
    }
    if desired_arrival is not None:
        estimated_departure = desired_arrival - timedelta(seconds=total_time)
        response["desired_arrival"] = desired_arrival.isoformat(timespec="minutes")
        response["estimated_departure"] = estimated_departure.isoformat(timespec="seconds")
    return jsonify(response)


@app.route('/api/connectivity', methods=['POST'])
def connectivity():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error": "Le corps de la requête doit être un objet JSON.",
            "code": "invalid_request",
        }), 400

    version = str(data.get("version", "V1")).strip().upper()
    if version not in {"V1", "V2"}:
        return jsonify({
            "error": f"Version indisponible : {version}",
            "code": "version_unavailable",
        }), 400

    try:
        (nodes, edges), _stations = load_version_data(version)
    except FileNotFoundError as error:
        return jsonify({
            "error": f"Données manquantes pour {version}: {error.filename}",
            "code": "data_unavailable",
        }), 503
    except ValueError as error:
        return jsonify({
            "error": str(error),
            "code": "invalid_data",
        }), 422

    if not nodes:
        return jsonify({
            "version": version,
            "connected": None,
            "empty": True,
            "node_count": 0,
            "message": "Le graphe est vide : sa connexité ne peut pas être vérifiée.",
        })

    connected = depth_first_search(Graph(nodes, edges, []), nodes[0])
    return jsonify({
        "version": version,
        "connected": connected,
        "empty": False,
        "node_count": len(nodes),
        "message": (
            "Le réseau est connexe."
            if connected
            else "Le réseau n’est pas connexe."
        ),
    })


@app.route('/api/acpm', methods=['POST'])
def acpm():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error": "Le corps de la requête doit être un objet JSON.",
            "code": "invalid_request",
        }), 400

    version = str(data.get("version", "V1")).strip().upper()
    if version not in {"V1", "V2"}:
        return jsonify({
            "error": f"Version indisponible : {version}",
            "code": "version_unavailable",
        }), 400

    try:
        (nodes, edges), stations = load_version_data(version)
    except FileNotFoundError as error:
        return jsonify({
            "error": f"Données manquantes pour {version}: {error.filename}",
            "code": "data_unavailable",
        }), 503
    except ValueError as error:
        return jsonify({
            "error": str(error),
            "code": "invalid_data",
        }), 422

    if not nodes:
        return jsonify({
            "version": version,
            "empty": True,
            "spanning_tree": False,
            "node_count": 0,
            "edge_count": 0,
            "total_weight": 0,
            "edges": [],
            "message": "Le graphe est vide : aucun ACPM ne peut être calculé.",
        })

    tree, total_weight = kruskal(Graph(nodes, edges, stations))
    is_spanning_tree = len(tree) == len(nodes) - 1
    return jsonify({
        "version": version,
        "empty": False,
        "spanning_tree": is_spanning_tree,
        "node_count": len(nodes),
        "edge_count": len(tree),
        "total_weight": total_weight,
        "edges": [
            {
                "id": f"edge-{min(edge.first_node.num, edge.second_node.num)}-{max(edge.first_node.num, edge.second_node.num)}",
                "from": str(edge.first_node.num),
                "to": str(edge.second_node.num),
                "weight": edge.time,
            }
            for edge in tree
        ],
        "message": (
            "ACPM complet."
            if is_spanning_tree
            else "Le réseau n’est pas connexe : le résultat est une forêt couvrante."
        ),
    })

