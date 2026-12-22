async function showGraph() {
  const container = document.getElementById("graph");
  const versionSelect = document.getElementById("version_select");
  const versionValue = versionSelect.value;

  const depart = document.getElementById("depart_input")
  const arrivee = document.getElementById("arrivee_input")

  try {
    const response = await fetch("/api/graph?version="+versionValue);
    if (!response.ok) {
      throw new Error(`Graph request failed (${response.status})`);
    }

    const graph = await response.json();

    const hasCoordinates =
      graph.nodes.length > 0 &&
      graph.nodes.every(node =>
        Number.isFinite(node.x) && Number.isFinite(node.y)
      );
    const elements = [
      ...graph.nodes.map(node => ({
        data: { id: node.id, label: node.name, line: node.line },
        ...(hasCoordinates
        ? {position: { x: node.x, y: node.y }} : {})
      })),
      ...graph.edges.map(edge => ({
        data: { source: edge.from, target: edge.to, time: edge.time }
      }))
    ];

    cytoscape({
      container,
      elements,
      layout: hasCoordinates ? { name: "preset" } : {name: "cose", animate: false},
      style: [
        { selector: "node", style: {
          "label": "data(label)", "background-color": "#2563eb",
          "font-size": 8, "width": 8, "height": 8
        }},
        { selector: "edge", style: {
          "width": 2, "line-color": "#94a3b8"
        }}
      ]
    });
  } catch (error) {
    console.error("Could not display the metro graph:", error);
    container.textContent = "Could not load the graph. Check the browser console and Flask server.";
  }
}

showGraph();