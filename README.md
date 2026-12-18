# 🚑 Benha Emergency Response & Dispatch Command Center

A Python-based emergency response system with an interactive Streamlit dashboard for Benha, Qalyubia, Egypt. It prioritizes emergency incidents, dispatches the nearest available ambulance, calculates optimal routes over a directed road network, audits connectivity after road closures, and designs a cost-efficient radio communication network.

🔗 **Live Deployment:** [Launch the Benha Emergency Dispatcher App](https://github.com/farouk312/Emergency-Response-Dispatcher-project)

---

## ✨ Key Features

- Prioritize incidents by severity using a Max-Heap Priority Queue.
- Dispatch the nearest available ambulance using Dijkstra's shortest path.
- Animated live ambulance tracker (Leaflet.js) with ETA, speed control, and Follow car mode.
- Close or reopen directed roads, add landmarks and roads, and handle one-way roads.
- Detect disconnected areas and unreachable zones after road closures.
- Build a minimum-cost radio backbone using Prim's MST.
- Benchmark Dijkstra with doubling-ratio analysis.

## 🖥️ Dashboard Tabs

| Tab | What it does |
|---|---|
| 🚨 Live Map & Dispatch | Tactical map with animated ambulance tracking, incident reporting, ambulance registration, dispatch, mission completion, and live Priority Queue / Hash Table views. |
| 🛣️ Road Network & Sorting | Close / reopen roads, expand the network, Graphviz topology, and roads sorted by distance (Selection / Insertion Sort). |
| 🧭 Connectivity (BFS/DFS) | BFS and DFS traversals, connected components, and unreachable-areas audit. |
| 📡 Radio Network (MST & Symbol Table) | Prim's MST radio backbone and station metadata Symbol Table. |
| 📈 Complexity Benchmarks | Live runtime experiment and doubling ratios for Dijkstra (N → 2N → 4N → 8N). |

---

## 👥 Team Members & Responsibilities

**Member 1: Ammar Ibrahim**

Module: Road Network & Shortest Path

Branch: `feature/road-network`

Responsibilities:

- Implement Directed Weighted Graph using Adjacency List.
- Implement Min-Heap from scratch.
- Implement Dijkstra's Shortest Path Algorithm.
- Handle one-way roads, road closures, and road status updates.
- Implement Elementary Sorting Algorithms (Selection Sort & Insertion Sort).
- Write the `ROAD_NETWORK.md` documentation.

**Member 2: Farouk Sameh**

Module: Emergency & Dispatch Management

Branch: `feature/emergency-management`

Responsibilities:

- Implement Incident Management.
- Implement Ambulance Management.
- Build Max-Heap from scratch.
- Implement Priority Queue for emergency prioritization.
- Implement Hash Table from scratch (Separate Chaining).
- Develop the Dispatch Algorithm to assign the nearest available ambulance to each incident.
- Write unit tests and build the interactive Streamlit Command Center (`app.py` / `app2.py`).

**Member 3: Omar Gomaa**

Module: Connectivity & Radio Network

Branch: `feature/connectivity`

Responsibilities:

- Implement Breadth-First Search (BFS).
- Implement Depth-First Search (DFS).
- Implement Connected Components.
- Identify unreachable areas after road closures.
- Implement Minimum Spanning Tree (MST) using Prim's Algorithm.
- Design the minimum-cost radio communication network.
- Implement the Symbol Table for station metadata.

---

## 📁 Project Structure

```text
Emergency-Response-Dispatcher-project/
│
├── road_network/
│   ├── graph.py
│   ├── min_heap.py
│   ├── shortest_path.py
│   ├── sorting.py
│   └── ROAD_NETWORK.md
│
├── emergency_management/
│   ├── ambulance.py
│   ├── incident.py
│   ├── heap.py
│   ├── priority_queue.py
│   ├── hash_table.py
│   ├── dispatch.py
│   ├── test_ambulance.py
│   ├── test_hash_table.py
│   ├── test_heap.py
│   └── test_priority_queue.py
│
├── connectivity/
│   ├── traversal.py
│   ├── components.py
│   ├── mst.py
│   ├── radio_network.py
│   └── symbol_table.py
│
├── app.py            # Initial Streamlit dashboard version
├── app2.py           # Deployed dashboard (animated Leaflet tracker)
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 📚 Data Structures & Algorithms

All required data structures and algorithms are implemented from scratch:

- Graphs (Directed & Weighted, Adjacency List)
- Dijkstra's Algorithm (with Min-Heap and lazy deletion)
- BFS & DFS
- Connected Components & Directed Reachability Audit
- Max-Heap, Min-Heap & Priority Queue
- Hash Table (Separate Chaining)
- Symbol Table
- Elementary Sorting Algorithms (Selection Sort & Insertion Sort)
- Minimum Spanning Tree (Prim's Algorithm)

---

## ▶️ How to Run Locally

1. Clone the repository:

```bash
git clone https://github.com/farouk312/Emergency-Response-Dispatcher-project.git
cd Emergency-Response-Dispatcher-project
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Launch the dashboard:

```bash
python -m streamlit run app2.py
```

Then open `http://localhost:8501`.

> An active internet connection is required to load the map tiles and the Leaflet.js library.

4. Run the unit tests (Emergency Management):

```bash
python -m unittest discover -s emergency_management -p "test_*.py"
```

---

## 🌿 Git Branching Strategy

The project uses separate feature branches to organize development and ensure independent contributions.

| Branch | Responsible Member |
|---|---|
| `main` | Final integrated project |
| `feature/road-network` | Ammar Ibrahim |
| `feature/emergency-management` | Farouk Sameh |
| `feature/connectivity` | Omar Gomaa |

All feature branches are merged into `main` through Pull Requests after testing and review.

---

## 🛠️ Technologies

- Python 3.10+
- Streamlit, Pandas, PyDeck, Graphviz (via Streamlit), Leaflet.js
- Streamlit Community Cloud (deployment)
- Git & GitHub

---

## 🎯 Project Objectives

1. Prioritize emergency incidents based on severity.
2. Assign the nearest available ambulance to each incident.
3. Calculate optimal routes through a city road network.
4. Handle road closures and identify unreachable areas.
5. Design a minimum-cost radio network connecting ambulance stations.
6. Benchmark algorithm performance with doubling-ratio analysis.

---

## ⚙️ Development Guidelines

- All required data structures and algorithms must be implemented from scratch.
- Each team member works on their assigned feature branch.
- Members must commit their own work using their personal GitHub accounts.
- All modules must be tested before integration.
- Code must be understandable and explainable by its author.

---

**Course:** ELE331 – Algorithms and Data Structures
**Academic Year:** 2026–2027
**University:** Benha University – Faculty of Engineering at Shoubra
**Project:** Emergency Response & Dispatch Command Center
