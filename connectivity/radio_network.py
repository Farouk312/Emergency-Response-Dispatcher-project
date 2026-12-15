from .mst import prim_mst
class RadioNetwork:

    def __init__(self):
        self.stations = []
        self.connections = []

    def add_station(self, station):
        if not isinstance(station, str):
            raise TypeError("Station must be a string")
        station = station.strip()
        if not station:
            raise ValueError("station cannot be empty")
        if station in self.stations:
            return "This Station already exists"
        self.stations.append(station)
        return "Added successfully"
    
    def add_connection(self, source, destination, cost):
        if not isinstance(source, str) or not isinstance(destination, str):
            raise TypeError("Source and destination must be strings")
        source = source.strip()
        destination = destination.strip()
        if not source or not destination:
            raise ValueError("Source and destination cannot be empty") 
        if source not in self.stations or destination not in self.stations:
            return "Both stations must exist in the network"
        if source == destination:
            return "Cannot connect a station to itself"
        if isinstance(cost, bool) or not isinstance(cost, (int, float)) or cost < 0:
            return "Invalid cost"
        for src, dest, connection_cost in self.connections:
            if (src == source and dest == destination) or (src == destination and dest == source):
                if connection_cost == cost:
                    return "Connection already exists"
                else:
                    self.connections.remove((src, dest, connection_cost))
                    self.connections.append((src, dest, cost))
                    return "Updated successfully"
        self.connections.append((source, destination, cost))
        return "Added successfully"
    
    def get_neighbors(self, station):
        if not isinstance(station, str):
            raise TypeError("Station must be a string")
        station = station.strip()
        if not station:
            raise ValueError("station cannot be empty")
        if station not in self.stations:
            return []
        neighbors = []
        for source, destination, cost in self.connections:
            if source == station:
                neighbors.append(destination)
            elif destination == station:
                neighbors.append(source)
        return neighbors

    def display_network(self):
        if  len(self.stations) == 0:
            print("No stations")
        else:
            print("stations:")
            for station in self.stations:
                print(station)
        if len(self.connections) == 0:
            print("No connections")
        else:
            print("\nConnections:")
            for source, destination, cost in self.connections:
                print(f"{source}-{destination} with Cost: {cost}")

    def design_network(self, start_station):
        if len(self.stations) == 0:
            return None
        if not isinstance(start_station, str):
            raise TypeError("start station must be string")
        start_station = start_station.strip()
        if not start_station:
            raise ValueError("start station cannot be empty")
        if start_station not in self.stations:
            return None
        return prim_mst(self.stations, self.connections, start_station)