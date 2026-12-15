from .traversal import bfs,Stack
def get_weak_neighbors(graph, vertex_id): 
    neighbors = []
    for vertex in graph.vertices:
        for edge in vertex.edges:
            if edge.is_open:
                if vertex.vertex_id == vertex_id:
                    neighbor = edge.destination
                elif edge.destination == vertex_id:
                    neighbor = vertex.vertex_id
                else:
                    continue
                if neighbor not in neighbors:
                    neighbors.append(neighbor)
    return neighbors

def connected_components(graph): # A> B ,C || B>D>E || G
    visited = []
    component_lists = []
    for vertex in graph.vertices: #A B C D E G
        start = vertex.vertex_id
        if start in visited:
            continue
        current_component = []
        componant_stack = Stack()
        componant_stack.push(start) # 
        visited.append(start) #A B C D E G
        while not componant_stack.is_empty():
            current = componant_stack.pop()
            current_component.append(current) # G
            for neighbor in get_weak_neighbors(graph, current):
                if neighbor not in visited:
                    visited.append(neighbor)
                    componant_stack.push(neighbor)
        component_lists.append(current_component) #[ [A,C,B,D,E] , [G] ]
    return component_lists 

def find_unreachable_areas(graph, stations): # A> B ,C || B>D>E || G
    reachable = [] # [ C , D , E ]
    vertex_ids = [v.vertex_id for v in graph.vertices] # A B C D E G
    for station in stations: # [ C , D  ]
        if station not in vertex_ids:
            continue
        bfs_result = bfs(graph, station) # [ D , E ]
        for node in bfs_result:
            if node not in reachable:
                reachable.append(node)
    unreachable = []
    for vertex in graph.vertices:
        if vertex.vertex_id not in reachable:
            unreachable.append(vertex.vertex_id)
    return unreachable