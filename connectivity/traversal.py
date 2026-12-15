class Queue:

    def __init__(self):
        self.queue = []
        self.front = 0 

    def enqueue(self,element):
        self.queue.append(element)

    def dequeue(self):
        if len(self.queue) != 0 and self.front < len(self.queue):  
            temp = self.front    
            self.front +=1         
            return self.queue[temp]     
        return None 
    
    def size(self):
        return len(self.queue) - self.front
    
    def is_empty(self):
        return self.size() == 0

class Stack:

    def __init__(self):
        self.stack =[]
        self.top = -1

    def push(self,element):
        self.stack.append(element)  
        self.top += 1

    def is_empty(self):
        return len(self.stack) == 0 
    
    def peek(self):
        if self.is_empty():
            return None
        return self.stack[self.top]
    
    def pop(self):
        if self.is_empty():
            return None
        temp = self.stack[self.top]
        self.stack.pop(self.top)
        self.top -= 1
        return temp
    
def vertex_exists(graph, vertex_id):
    for vertex in graph.vertices:
        if vertex.vertex_id == vertex_id:
            return True
    return False

def bfs(graph, start):
    if not vertex_exists(graph, start):
        return []
    visited = []
    bfs_result = []
    bfs_queue = Queue()
    visited.append(start)
    bfs_queue.enqueue(start)
    while not bfs_queue.is_empty():
        current = bfs_queue.dequeue()
        bfs_result.append(current)
        neighbors_edges = graph.get_neighbors(current)
        for edge in neighbors_edges:
            neighbor = edge.destination
            if neighbor not in visited:
                visited.append(neighbor)
                bfs_queue.enqueue(neighbor)
    return bfs_result

def dfs(graph, start):
    if not vertex_exists(graph, start):
        return []
    visited = []
    dfs_result = []
    dfs_stack = Stack()
    visited.append(start)
    dfs_stack.push(start)
    while not dfs_stack.is_empty():
        current = dfs_stack.pop()
        dfs_result.append(current)
        neighbors_edges = graph.get_neighbors(current)
        for edge in reversed(neighbors_edges):
            neighbor = edge.destination
            if neighbor not in visited:
                visited.append(neighbor)
                dfs_stack.push(neighbor)
    return dfs_result