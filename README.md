🚑 Emergency Response Dispatcher

A Python-based emergency response system designed to manage emergency incidents, dispatch available ambulances, calculate optimal routes, and design cost-efficient radio communication networks.

👥 Team Members & Responsibilities

Member 1: Ammar Ibrahim

Module: Road Network & Shortest Path

Branch: "feature/road-network"

Responsibilities:

- Implement Directed Weighted Graph using Adjacency List.
- Implement Dijkstra's Shortest Path Algorithm.
- Handle one-way roads.
- Implement road closures and road status updates.
- Implement Elementary Sorting Algorithms.
- Implement Merge Sort.

Member 2: Farouk Sameh

Module: Emergency & Dispatch Management

Branch: "feature/emergency-management"

Responsibilities:

- Implement Incident Management.
- Implement Ambulance Management.
- Build Heap from scratch.
- Implement Priority Queue for emergency prioritization.
- Implement Hash Table from scratch.
- Implement Symbol Table.
- Develop the Dispatch Algorithm to assign the nearest available ambulance to each incident.

Member 3: Omar Gomaa

Module: Connectivity & Radio Network

Branch: "feature/connectivity"

Responsibilities:

- Implement Breadth-First Search (BFS).
- Implement Depth-First Search (DFS).
- Implement Connected Components.
- Identify unreachable areas after road closures.
- Implement Minimum Spanning Tree (MST) using Prim's or Kruskal's Algorithm.
- Design the minimum-cost radio communication network connecting ambulance stations.

---

📁 Project Structure

Emergency-Response-Dispatcher/
│
├── road_network/
│   ├── __init__.py
│   ├── graph.py
│   ├── shortest_path.py
│   └── sorting.py
│
├── emergency_management/
│   ├── __init__.py
│   ├── incident.py
│   ├── ambulance.py
│   ├── heap.py
│   ├── priority_queue.py
│   ├── dispatch.py
│   ├── hash_table.py
│   └── symbol_table.py
│
├── connectivity/
│   ├── __init__.py
│   ├── traversal.py
│   ├── components.py
│   ├── mst.py
│   └── radio_network.py
│
├── tests/
│   ├── test_graph.py
│   ├── test_emergency.py
│   └── test_connectivity.py
│
├── main.py
├── README.md
└── .gitignore

🌿 Git Branching Strategy

The project uses separate feature branches to organize development and ensure independent contributions.

Branch| Responsible Member
"main"| Final integrated project
"feature/road-network"| Ammar Ibrahim
"feature/emergency-management"| Farouk Sameh
"feature/connectivity"| Omar Gomaa

All feature branches will be merged into "main" through Pull Requests after testing and review.

🛠️ Technologies

- Python
- Git & GitHub

📚 Data Structures & Algorithms

The project focuses on implementing course concepts from scratch, including:

- Graphs (Directed & Weighted)
- Dijkstra's Algorithm
- BFS & DFS
- Connected Components
- Priority Queues & Heaps
- Hash Tables
- Symbol Tables
- Elementary Sorting Algorithms
- Merge Sort
- Minimum Spanning Trees (MST)

🎯 Project Objectives

1. Prioritize emergency incidents based on severity.
2. Assign the nearest available ambulance to each incident.
3. Calculate optimal routes through a city road network.
4. Handle road closures and identify unreachable areas.
5. Design a minimum-cost radio network connecting ambulance stations.

⚙️ Development Guidelines

- All required data structures and algorithms must be implemented from scratch.
- Each team member works on their assigned feature branch.
- Members must commit their own work using their personal GitHub accounts.
- All modules must be tested before integration.
- Code must be understandable and explainable by its author.

---

Course: ELE331 – Algorithms and Data Structures
Academic Year: 2026–2027
University: Benha University – Faculty of Engineering at Shoubra
Project: Emergency Response Dispatcher