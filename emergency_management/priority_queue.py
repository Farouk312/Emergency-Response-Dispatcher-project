from emergency_management.heap import MaxHeap

class PriorityQueue:

    def __init__(self):
        self.heap =MaxHeap()

    def add_incident(self,incident):
        self.heap.insert(incident)

    def get_next_incident(self):
        return(self.heap.extract_max())

    def peek_next_incident(self):
        return(self.heap.peek())

    def is_empty(self):
        if len(self.heap.heap) == 0:
            return True
        return False