from emergency_management.hash_table import HashTable
from emergency_management.priority_queue import PriorityQueue
from road_network.shortest_path import dijkstra


class Dispatcher:
    def __init__(self, graph):
        self.graph = graph
        self.ambulances = HashTable()
        self.ambulance_ids = []
        self.incidents = HashTable()
        self.incident_queue = PriorityQueue()

    def _is_valid_location(self, location):
        for vertex in self.graph.vertices:
            if vertex.vertex_id == location:
                return True
        return False

    def register_ambulance(self, ambulance):
        if self.ambulances.contains(ambulance.ambulance_id):
            raise ValueError("Ambulance already registered")
        if not self._is_valid_location(ambulance.location):
            raise ValueError("Ambulance location not in graph")
        self.ambulances.put(ambulance.ambulance_id, ambulance)
        self.ambulance_ids.append(ambulance.ambulance_id)

    def report_incident(self, incident):
        if self.incidents.contains(incident.incident_id):
            raise ValueError("Incident already registered")
        if not self._is_valid_location(incident.location):
            raise ValueError("Incident location not in graph")
        self.incidents.put(incident.incident_id, incident)
        self.incident_queue.add_incident(incident)

    def dispatch_next_incident(self):
        # Skip cancelled incidents still sitting in the queue
        incident = None
        while not self.incident_queue.is_empty():
            candidate = self.incident_queue.get_next_incident()
            if candidate.status == "Pending":
                incident = candidate
                break

        if incident is None:
            return None

        nearest_ambulance = None
        shortest_distance = float("inf")
        best_path = []

        for amb_id in self.ambulance_ids:
            amb = self.ambulances.get(amb_id)
            if amb.status == "Available":
                result = dijkstra(self.graph, amb.location, incident.location)
                if result and result["distance"] < shortest_distance:
                    shortest_distance = result["distance"]
                    nearest_ambulance = amb
                    best_path = result["path"]

        if nearest_ambulance is None:
            # No available ambulance or no open road: put it back in the queue
            self.incident_queue.add_incident(incident)
            return None

        nearest_ambulance.assign_incident(incident)
        return {
            "incident": incident,
            "nearest_ambulance": nearest_ambulance,
            "shortest_distance": shortest_distance,
            "best_path": best_path,
        }

    def complete_incident(self, ambulance_id):
        amb = self.ambulances.get(ambulance_id)
        if amb is None or amb.status != "Busy":
            raise ValueError("Ambulance not found or not busy")

        new_location = amb.current_incident.location
        amb.complete_incident()  # sets the incident status to "Resolved" internally
        amb.update_location(new_location)