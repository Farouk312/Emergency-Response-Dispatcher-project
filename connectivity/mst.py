def prim_mst(stations,connections,start):
    if start not in stations or len(stations) == 0 :
        return None
    checking_list = []
    for station in stations:
        if station in checking_list:
            return None
        checking_list.append(station)
    for source, destination, cost in connections:
        if source not in stations or destination not in stations:
            return None
        if isinstance(cost, bool) or not isinstance(cost, (int, float)) or cost < 0:
            return None
    visited = []
    mst_edges = []
    total_cost = 0
    visited.append(start)
    while len(visited) < len(stations) :
        mini_edge = None 
        for source,destination,cost in connections:
            if source in visited and destination not in visited:
                if mini_edge is None or cost < mini_edge[2]:
                    mini_edge = (source,destination,cost)
            elif destination in visited and source not in visited:
                if mini_edge is None or cost < mini_edge[2]:
                    mini_edge = (destination,source,cost)
        if mini_edge is None:
            return None
        visited.append(mini_edge[1])
        mst_edges.append(mini_edge)
        total_cost += mini_edge[2]
    return mst_edges , total_cost 