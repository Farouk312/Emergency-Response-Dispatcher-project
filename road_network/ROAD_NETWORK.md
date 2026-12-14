# Road Network

## 1. Graph (`graph.py`)

### Overview

The Road Network module manages the city's roads using a **Directed Weighted Graph** implemented with an **Adjacency List**.

It consists of three classes:

- **Graph:** Manages the network and its locations.
- **Vertex:** Represents a location.
- **Edge:** Represents a directed road between two locations.

### Data Structure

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

### Available Methods

| Method | Description |
|---|---|
| `add_vertex()` | Adds a new location. |
| `add_edge()` | Adds a directed road between two locations. |
| `remove_vertex()` | Removes a location and its connected roads. |
| `close_road()` | Closes an existing road. |
| `open_road()` | Reopens a closed road. |
| `get_neighbors()` | Returns the open outgoing edges of a location. |
| `display()` | Displays the network and road information. |

### Important Methods

#### `get_neighbors(vertex_id)`

Returns a list of **Edge objects** representing the open outgoing roads of a vertex.

Each Edge provides:

- `edge.destination`
- `edge.weight`
- `edge.is_open`

Returns an empty list if the vertex does not exist.

This method is used by graph algorithms such as **Dijkstra's Shortest Path Algorithm**.

#### Road Management

- `close_road()`: Sets `is_open` to `False`. The edge remains in the graph.
- `open_road()`: Sets `is_open` to `True`.
- `remove_vertex()`: Removes the vertex and all incoming edges pointing to it. Its outgoing edges are removed with it.

### Error Handling

The module handles invalid operations, including:

- Duplicate vertices or directed edges.
- Negative road weights.
- Non-existent source or destination vertices.
- Non-existent roads.
- Opening an already open road or closing an already closed road.
- Removing a non-existent vertex.

### Usage Guidelines

For team members using this module:

1. Create a `Graph` object to manage the network.
2. Use `add_vertex()` to register locations.
3. Use `add_edge()` to connect locations.
4. Use `get_neighbors()` to retrieve available outgoing roads.
5. Access `destination` and `weight` from returned Edge objects.
6. Avoid modifying internal `vertices` and `edges` lists directly.

The Graph class should be the main interface for interacting with the road network.

---

## 2. MinHeap (`min_heap.py`)

### Overview

Implements a **Min Heap** using a Python list.

The element with the lowest priority is always stored at the root.

### Available Methods

| Method | Description |
|---|---|
| `insert(priority, value)` | Inserts an element and restores the heap property. |
| `extract_min()` | Removes and returns the element with the lowest priority. |
| `peek()` | Returns the minimum element without removing it. |
| `is_empty()` | Checks whether the heap is empty. |

### Important Details

- Elements are stored as `(priority, value)` tuples.
- `swim()` moves an element upward to restore the heap property.
- `sink()` moves an element downward to restore the heap property.
- Both operations maintain the Min Heap structure.
- `extract_min()` and `peek()` raise `IndexError` if the heap is empty.

### Usage

```python
from road_network.min_heap import MinHeap

heap = MinHeap()

heap.insert(5, "A")
heap.insert(2, "B")
heap.insert(8, "C")

minimum = heap.extract_min()

# Returns (2, "B")
```

**Note:** The priority determines the extraction order, while the value stores the associated data.

---

## 3. Shortest Path (`shortest_path.py`)

### Overview

Implements **Dijkstra's Shortest Path Algorithm** to find the minimum-distance route between two vertices.

It uses:

- `Graph` to access the road network.
- `MinHeap` to select the vertex with the smallest known distance.

### Main Features

- Calculates the shortest distance between two locations.
- Reconstructs the shortest path.
- Ignores closed roads.
- Handles unreachable destinations.
- Supports directed and weighted roads.

### Function

```python
dijkstra(graph, start, end)
```

| Parameter | Description |
|---|---|
| `graph` | Graph object containing the road network. |
| `start` | Starting vertex ID. |
| `end` | Destination vertex ID. |

### Return Format

Returns a dictionary containing:

- `distance`: Shortest distance.
- `path`: List of vertex IDs representing the route.

Example:

```python
{
    "distance": 6,
    "path": ["A", "C", "D"]
}
```

If the destination is unreachable:

```python
{
    "distance": float("inf"),
    "path": []
}
```

### Usage

```python
from road_network.graph import Graph
from road_network.shortest_path import dijkstra

graph = Graph()

# Build the graph before running Dijkstra
graph.add_vertex("A")
graph.add_vertex("B")
graph.add_edge("A", "B", 5)

result = dijkstra(graph, "A", "B")

print(result["distance"])
print(result["path"])
```

### Important Notes

- Only open roads are considered during route calculation.
- Negative edge weights are not supported.
- The algorithm uses lazy deletion to handle updated distances in the MinHeap.

---

## 4. Sorting (`sorting.py`)

This module implements sorting algorithms from scratch to sort lists of comparable elements in ascending order.

### 4.1 Selection Sort

Selection Sort repeatedly finds the minimum element from the unsorted portion of the list and places it at the beginning.

**Time Complexity:**

- Best Case: O(N²)
- Average Case: O(N²)
- Worst Case: O(N²)

**Space Complexity:** O(N) because a copy of the input list is created.

### 4.2 Insertion Sort

Insertion Sort builds the sorted portion of the list one element at a time. Each element is inserted into its correct position among the previously sorted elements.

**Time Complexity:**

- Best Case: O(N)
- Average Case: O(N²)
- Worst Case: O(N²)

**Space Complexity:** O(N) because a copy of the input list is created.

**Note:** Both algorithms return a new sorted list without modifying the original input list.