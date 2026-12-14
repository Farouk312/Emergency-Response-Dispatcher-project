class Edge:
    def __init__(self, destination, weight): # Constructor function
        self.destination = destination       # The place that directed Edge leads to
        self.weight = weight                 # distance of the Edge
        self.is_open = True                  # new Edge added is OPEN by default

class Vertex:
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id  #
        self.edges = []  # List of (Edges) from each Vertex

class Graph:
    def __init__(self):
        self.vertices = []
    
    def add_vertex(self, vertex_id):
        for i in self.vertices:
            if i.vertex_id == vertex_id:
                return "This Vertex Already Exists"
        self.vertices.append(Vertex(vertex_id))
        return "Vertex Added"
    
    def add_edge(self, source, destination, weight):
        if not isinstance(weight, (int, float)):
            return "Distance Must Be Numeric"
        if weight < 0:
            return "Not Accept negative Distance"
        is_found_source = False
        is_found_destination = False
        for i in self.vertices:
            if i.vertex_id == source:
                is_found_source = True
                source_vertex = i
            if i.vertex_id == destination:
                is_found_destination = True
        if is_found_source and is_found_destination:
            for i in source_vertex.edges:
                if i.destination == destination:
                    return "Already There Is a Road "
            edge = Edge(destination, weight)
            source_vertex.edges.append(edge)
            return "The Edge Added Succecfully"
        if not is_found_source and is_found_destination:
            return "The Source not Exist"
        if is_found_source and not is_found_destination:
            return "The Destination not Exist"
        else:
            return "The Source and Destination not Exist"
    
    def open_road(self,source,destination):
        source_found = False
        destination_found = False
        for i in self.vertices:
            if i.vertex_id == source:
                source_found=True
                for j in i.edges:
                    if j.destination == destination:
                        destination_found=True
                        if j.is_open:
                            return "Road Already Open" 
                        else:
                            j.is_open=True
                            return "Road Opened Successfully"
        if not source_found:
            return "Source Not Existed"
        if source_found and not destination_found:
            return "Road Not Existed"
    
    def close_road(self, source, destination):
        source_found = False
        destination_found = False
        for i in self.vertices:
            if i.vertex_id == source:
                source_found = True
                for j in i.edges:
                    if j.destination == destination:
                        destination_found=True
                        if j.is_open==False:
                            return "Road Already Closed"
                        else:
                            j.is_open=False
                            return "Road Closed Successfully"
        if not(source_found):
            return "Source Not Found"
        if source_found and not(destination_found):
            return "Road Not Existed" 
    
    def get_neighbors(self,vertex_id):
        vertex_found=False
        neighbors=[]
        for i in self.vertices:
            if i.vertex_id == vertex_id:
                current_vertex = i
                vertex_found=True
                break
        if not vertex_found:
            return neighbors
        for j in current_vertex.edges:
            if j.is_open:
                neighbors.append(j)
        return neighbors
    
    def display(self):
        for i in self.vertices:
            print(f"Vertex ({i.vertex_id}) ")
            if i.edges:
                for j in i.edges:
                    if j.is_open:
                        status="Open"
                    else:
                        status="Closed"
                    print(f" - Destination >> {j.destination}")
                    print(f" - Weight      >> {j.weight}")
                    print(f" - Status      >> {status}")
                    print("--------------------------------")
            else:
                print("No roads")
    
    def remove_vertex(self,vertex_id):
        vertex_found=False
        for i in self.vertices:
            if i.vertex_id == vertex_id:
                vertex_to_remove=i
                vertex_found=True
                break        
        if not vertex_found:
            return "Vertex Not Found"
        for i in self.vertices:         # loop on vertex of graph
            j=0 
            while j < len(i.edges):     # loop on every edge in the vertex
                if i.edges[j].destination == vertex_id:
                    del i.edges[j]
                else:
                    j=j+1
        self.vertices.remove(vertex_to_remove)
        return "Vertex Deleted Successfully" 