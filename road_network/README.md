# Road Network

## Overview

The Road Network module manages the city's roads using a **Directed Weighted Graph** implemented with an **Adjacency List**.

It consists of three classes:

- **Graph:** Manages the network and its locations.
- **Vertex:** Represents a location.
- **Edge:** Represents a directed road between two locations.

## Data Structure

The relationship between the classes:

```text
Graph
 └── vertices
      ├── Vertex A
      │    └── edges
      │         ├── Edge(B, 5)
      │         └── Edge(C, 2)
      │
      ├── Vertex B
      │    └── edges
      │         └── Edge(D, 4)
      │
      └── Vertex C
           └── edges
                └── Edge(D, 3)
```

Each class has the following structure:

| Class | Description |
|---|---|
| `Graph` | Contains a list of Vertex objects. |
| `Vertex` | Contains a list of outgoing Edge objects. |
| `Edge` | Stores the destination, weight, and road status. |

Each Edge contains:

- `destination`: Destination vertex ID.
- `weight`: Road distance or cost.
- `is_open`: Road status (`True` = Open, `False` = Closed).

### Graph Properties

- **Directed:** A road from A to B does not automatically create a road from B to A.
- **Weighted:** Each road has a weight.
- Duplicate directed edges are not allowed.
- Negative weights are rejected; zero weights are allowed.
- Self-loops are supported.
- New roads are open by default.

## Available Methods

| Method | Description |
|---|---|
| `add_vertex()` | Adds a new location. |
| `add_edge()` | Adds a directed road between two locations. |
| `remove_vertex()` | Removes a location and its connected roads. |
| `close_road()` | Closes an existing road. |
| `open_road()` | Reopens a closed road. |
| `get_neighbors()` | Returns the open outgoing edges of a location. |
| `display()` | Displays the network and road information. |

## Important Methods

### `get_neighbors(vertex_id)`

Returns a list of **Edge objects** representing the open outgoing roads of a vertex.

Each Edge provides:

- `edge.destination`
- `edge.weight`
- `edge.is_open`

Returns an empty list if the vertex does not exist.

This method is used by graph algorithms such as **Dijkstra's Shortest Path Algorithm**.

### Road Management

- `close_road()`: Sets `is_open` to `False`. The edge remains in the graph.
- `open_road()`: Sets `is_open` to `True`.
- `remove_vertex()`: Removes the vertex and all incoming edges pointing to it. Its outgoing edges are removed with it.

## Error Handling

The module handles invalid operations, including:

- Duplicate vertices or directed edges.
- Negative road weights.
- Non-existent source or destination vertices.
- Non-existent roads.
- Opening an already open road or closing an already closed road.
- Removing a non-existent vertex.

## Usage Guidelines

For team members using this module:

1. Create a `Graph` object to manage the network.
2. Use `add_vertex()` to register locations.
3. Use `add_edge()` to connect locations.
4. Use `get_neighbors()` to retrieve available outgoing roads.
5. Access `destination` and `weight` from returned Edge objects.
6. Avoid modifying internal `vertices` and `edges` lists directly.

The Graph class should be the main interface for interacting with the road network.