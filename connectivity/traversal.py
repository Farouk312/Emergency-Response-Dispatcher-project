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

    def bfs(graph,start):       # A >B C                                # B>  D E
        visited = []
        result = []
        q = Queue()
        visited.append(start)
        q.enqueue(start)








