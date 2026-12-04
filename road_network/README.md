# Road Network

## 1. Overview

The Road Network module manages the city's road network using a Directed Weighted Graph.

It is implemented using an Adjacency List.

The graph consists of three main classes:

- **Graph:** Manages all vertices and provides methods to manage roads.
- **Vertex:** Represents a location in the city.
- **Edge:** Represents a directed road between two locations.

## 2. Data Structure

The relationship between the classes is:

- Graph contains a list of Vertex objects.
- Each Vertex contains a list of outgoing Edge objects.
- Each Edge stores:
  - `destination`: ID of the destination vertex.
  - `weight`: Distance or cost of the road.
  - `is_open`: Road status (True = Open, False = Closed).

### Important Notes

- The graph is directed. A road from A to B does not automatically create a road from B to A.
- Each directed source-destination pair can have only one edge.
- Negative road weights are not accepted.
- Zero-weight roads are allowed.
- Self-loops are currently supported.
- New roads are open by default.

## 3. Importing the Graph

The Graph class is available from the `road_network.graph` module.

Create a Graph object before adding locations or roads.

## 4. Available Methods

| Method | Purpose |
| --- | --- |
| `add_vertex(vertex_id)` | Adds a new location to the graph. |
| `add_edge(source, destination, weight)` | Adds a directed road between two existing locations. |
| `remove_vertex(vertex_id)` | Removes a location and all roads connected to it. |
| `close_road(source, destination)` | Changes an existing road status to closed. |
| `open_road(source, destination)` | Changes an existing road status to open. |
| `get_neighbors(vertex_id)` | Returns the open outgoing edges of a location. |
| `display()` | Prints the graph and its road information. |

## 5. Understanding get_neighbors()

This method is especially important for graph algorithms such as Dijkstra's shortest path.

It returns a list of Edge objects, not just destination IDs.

Each returned Edge provides:

- `edge.destination`
- `edge.weight`
- `edge.is_open`

Only open roads are returned.

If the requested vertex does not exist, the method returns an empty list.

## 6. Road Management

### Closing a Road

Closing a road changes its `is_open` attribute to False.

The edge remains in the graph.

### Opening a Road

Opening a road changes its `is_open` attribute to True.

### Removing a Vertex

Removing a vertex also removes all incoming edges that point to it.

Its outgoing edges disappear with the vertex itself.

This keeps the graph consistent and prevents dangling edges.

## 7. Error Handling

The module handles common invalid operations, including:

- Adding a duplicate directed road.
- Adding a road with a negative weight.
- Adding a road when the source or destination does not exist.
- Closing or opening a road that does not exist.
- Removing a vertex that does not exist.
- Opening an already open road.
- Closing an already closed road.

## 8. Usage Contract for Team Members

Team members using this module should:

1. Create and use the Graph object rather than accessing its internal lists directly.
2. Use `add_vertex()` to register locations.
3. Use `add_edge()` to create roads.
4. Use `get_neighbors()` to retrieve available outgoing roads.
5. Read `destination` and `weight` from each returned Edge object.
6. Avoid modifying the internal `vertices` and `edges` lists directly.
