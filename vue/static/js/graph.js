let cy;
let currentGraph;
let acpmVisible = false;

async function readJsonResponse(response) {
  try {
    return await response.json();
  } catch {
    throw new Error(
      `Réponse serveur invalide (HTTP ${response.status}). Consulte les logs Flask.`
    );
  }
}

async function showGraph() {
  const container = document.getElementById("graph");
  const status = document.getElementById("graph_status");
  const version = document.getElementById("version_select").value;

  acpmVisible = false;
  document.getElementById("show_acpm").textContent = "Afficher l’ACPM";
  status.textContent = `Chargement de la version ${version}...`;

  try {
    const response = await fetch(`/api/graph?version=${encodeURIComponent(version)}`);
    const graph = await readJsonResponse(response);

    if (!response.ok) {
      throw new Error(graph.error || `Erreur HTTP ${response.status}`);
    }
    if (!Array.isArray(graph.nodes) || !Array.isArray(graph.edges)) {
      throw new Error("Réponse API invalide : les nœuds ou les arêtes sont absents.");
    }

    currentGraph = graph;
    updateStationSuggestions(graph.nodes);
    const hasCoordinates =
      graph.nodes.length > 0 &&
      graph.nodes.every(node =>
        Number.isFinite(node.x) && Number.isFinite(node.y)
      );

    const elements = [
      ...graph.nodes.map(node => ({
        data: { id: node.id, label: node.name, line: node.line },
        ...(hasCoordinates ? { position: { x: node.x, y: node.y } } : {})
      })),
      ...graph.edges.map(edge => ({
        data: {
          id: edge.id || edgeId(edge.from, edge.to),
          source: edge.from,
          target: edge.to,
          time: edge.time
        }
      }))
    ];

    if (cy) cy.destroy();
    container.textContent = "";
    cy = cytoscape({
      container,
      elements,
      layout: hasCoordinates
        ? { name: "preset" }
        : { name: "cose", animate: false },
      style: [
        { selector: "node", style: {
          "label": "data(label)", "background-color": "#2563eb",
          "font-size": 8, "width": 8, "height": 8
        }},
        { selector: "node.route-node", style: {
          "background-color": "#f59e0b", "width": 13, "height": 13,
          "z-index": 10
        }},
        { selector: "node.route-start", style: {
          "background-color": "#16a34a"
        }},
        { selector: "node.route-end", style: {
          "background-color": "#dc2626"
        }},
        { selector: "edge", style: {
          "width": 2, "line-color": "#94a3b8"
        }},
        { selector: "edge.route-edge", style: {
          "width": 5, "line-color": "#f59e0b", "z-index": 10
        }},
        { selector: "edge.acpm-edge", style: {
          "width": 5, "line-color": "#7c3aed", "z-index": 11
        }}
      ]
    });

    status.textContent = hasCoordinates
      ? `${version} — positions de la carte`
      : `${version} — disposition automatique, sans coordonnées de carte`;
    document.getElementById("route_message").textContent = "";
    document.getElementById("route_steps").replaceChildren();
    document.getElementById("acpm_message").textContent = "";
  } catch (error) {
    console.error("Could not display the metro graph:", error);
    currentGraph = undefined;
    if (cy) {
      cy.destroy();
      cy = undefined;
    }
    container.textContent = "";
    status.textContent = error.message;
    updateStationSuggestions([]);
  }
}

function updateStationSuggestions(nodes) {
  const datalist = document.getElementById("stations");
  const names = [...new Set(nodes.map(node => node.name))].sort((a, b) =>
    a.localeCompare(b, "fr")
  );
  datalist.replaceChildren(...names.map(name => {
    const option = document.createElement("option");
    option.value = name;
    return option;
  }));
}

function edgeId(first, second) {
  const [low, high] = [Number(first), Number(second)].sort((a, b) => a - b);
  return `edge-${low}-${high}`;
}

function formatDuration(seconds) {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  if (minutes === 0) return `${remainingSeconds} s`;
  if (remainingSeconds === 0) return `${minutes} min`;
  return `${minutes} min ${remainingSeconds} s`;
}

async function searchRoute(event) {
  event.preventDefault();
  const message = document.getElementById("route_message");
  const steps = document.getElementById("route_steps");
  const button = document.getElementById("recherche_boutton");
  steps.replaceChildren();
  message.textContent = "Recherche de l’itinéraire...";
  button.disabled = true;

  try {
    const response = await fetch("/api/route", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        version: document.getElementById("version_select").value,
        depart: document.getElementById("depart_input").value,
        arrivee: document.getElementById("arrivee_input").value,
        arrivee_souhaitee: document.getElementById("desired_arrival_input").value
      })
    });
    const result = await readJsonResponse(response);

    if (!response.ok) {
      const messages = {
        unknown_station: "Station inconnue : vérifie le nom saisi.",
        no_path: "Aucun itinéraire n’existe entre ces deux stations.",
        data_unavailable: result.error
      };
      throw new Error(
        messages[result.code] || result.error || `Erreur HTTP ${response.status}`
      );
    }

    if (!currentGraph || currentGraph.version !== result.version) {
      throw new Error("La version du graphe a changé. Relance la recherche.");
    }

    cy.elements().removeClass("route-node route-edge route-start route-end");
    result.path.forEach((station, index) => {
      const node = cy.getElementById(station.id);
      node.addClass("route-node");
      if (index === 0) node.addClass("route-start");
      if (index === result.path.length - 1) node.addClass("route-end");

      const item = document.createElement("li");
      item.textContent = `${station.name} (ligne ${station.line})`;
      steps.appendChild(item);
    });
    result.edges.forEach(id => cy.getElementById(id).addClass("route-edge"));

    const durationMessage = `Durée estimée : ${formatDuration(result.time_seconds)}.`;
    if (result.estimated_departure) {
      const departure = new Date(result.estimated_departure);
      const arrival = new Date(result.desired_arrival);
      message.textContent =
        `${durationMessage} Départ estimé : ${departure.toLocaleString("fr-FR")}. ` +
        `Arrivée visée : ${arrival.toLocaleString("fr-FR")}.`;
    } else {
      message.textContent = durationMessage;
    }
  } catch (error) {
    cy?.elements().removeClass("route-node route-edge route-start route-end");
    message.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

async function checkConnectivity() {
  const button = document.getElementById("check_connectivity");
  const message = document.getElementById("connectivity_message");
  button.disabled = true;
  message.textContent = "Vérification de la connexité...";

  try {
    const response = await fetch("/api/connectivity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        version: document.getElementById("version_select").value
      })
    });
    const result = await readJsonResponse(response);

    if (!response.ok) {
      throw new Error(result.error || `Erreur HTTP ${response.status}`);
    }

    message.textContent = result.message;
  } catch (error) {
    message.textContent = `Vérification impossible : ${error.message}`;
  } finally {
    button.disabled = false;
  }
}

async function showAcpm() {
  const button = document.getElementById("show_acpm");
  const message = document.getElementById("acpm_message");

  if (acpmVisible) {
    cy?.edges().removeClass("acpm-edge");
    acpmVisible = false;
    button.textContent = "Afficher l’ACPM";
    message.textContent = "Affichage de l’ACPM désactivé.";
    return;
  }

  button.disabled = true;
  message.textContent = "Calcul de l’ACPM...";

  try {
    const response = await fetch("/api/acpm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        version: document.getElementById("version_select").value
      })
    });
    const result = await readJsonResponse(response);

    if (!response.ok) {
      throw new Error(result.error || `Erreur HTTP ${response.status}`);
    }

    if (!currentGraph || currentGraph.version !== result.version) {
      throw new Error("La version du graphe a changé. Relance le calcul.");
    }

    cy.edges().removeClass("acpm-edge");
    result.edges.forEach(edge => {
      cy.getElementById(edge.id).addClass("acpm-edge");
    });
    acpmVisible = !result.empty;
    button.textContent = acpmVisible ? "Masquer l’ACPM" : "Afficher l’ACPM";

    const total = `Poids total : ${formatDuration(result.total_weight)}.`;
    message.textContent = result.empty
      ? result.message
      : `${result.message} ${result.edge_count} arêtes sur ${result.node_count} sommets. ${total}`;
  } catch (error) {
    cy?.edges().removeClass("acpm-edge");
    acpmVisible = false;
    button.textContent = "Afficher l’ACPM";
    message.textContent = `Calcul de l’ACPM impossible : ${error.message}`;
  } finally {
    button.disabled = false;
  }
}

document.getElementById("version_select").addEventListener("change", () => {
  showGraph();
  document.getElementById("connectivity_message").textContent = "";
  document.getElementById("acpm_message").textContent = "";
});
document.getElementById("route_form").addEventListener("submit", searchRoute);
document.getElementById("check_connectivity").addEventListener("click", checkConnectivity);
document.getElementById("show_acpm").addEventListener("click", showAcpm);
showGraph();
