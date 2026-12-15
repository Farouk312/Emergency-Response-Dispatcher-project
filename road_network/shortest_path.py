from road_network.min_heap import MinHeap

def dijkstra(graph,start,end):
    distances = {} 
    previous  = {} 
    for vertex in graph.vertices:
        distances[vertex.vertex_id]=float("inf")
        previous[vertex.vertex_id]=None
    distances[start]=0 
    min_heap = MinHeap() 
    min_heap.insert(0,start) 

    while not min_heap.is_empty():
        current_min_heap_vertex = min_heap.extract_min()              
        current_min_heap_vertex_distance = current_min_heap_vertex[0] 
        current_min_heap_vertex_name     = current_min_heap_vertex[1] 
        if current_min_heap_vertex_distance > distances[current_min_heap_vertex_name]:
            continue 
        if current_min_heap_vertex_name == end:
            break
        neighbors =graph.get_neighbors(current_min_heap_vertex_name) 
        for edge in neighbors:
            new_distance=current_min_heap_vertex_distance + edge.weight
            if new_distance >= distances[edge.destination]: 
                continue
            else:
                distances[edge.destination]=new_distance 
                previous[edge.destination]=current_min_heap_vertex_name  
                min_heap.insert(new_distance, edge.destination) 
    if distances[end] == float("inf"):
        return {
            "distance": float("inf"),
            "path": []}
    
    path=[]
    i=end
    while i != start:
        path.append(i)
        previous_item=previous[i]
        i=previous_item
    path.append(start)
    path.reverse()

    return{
        "distance": distances[end],
        "path": path}
    