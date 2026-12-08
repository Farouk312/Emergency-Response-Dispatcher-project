class MaxHeap:

    def __init__(self):
        self.heap = []

    def insert(self, element):
        self.heap.append(element)
        element_index = len(self.heap) - 1
        self.swim(element_index)

    def swim(self, index):
        #root
        while index > 0:
            parent = (index - 1) // 2
            
            if self.heap[index].severity > self.heap[parent].severity:
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def sink(self, index):
        size = len(self.heap)
        
        while True:
            largest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size and self.heap[left].severity > self.heap[largest].severity:
                largest = left

            if right < size and self.heap[right].severity > self.heap[largest].severity:
                largest = right

            #exch
            if largest != index:
                self.heap[index], self.heap[largest] = self.heap[largest], self.heap[index]
                index = largest
            else:
                break

    def extract_max(self):
        if not self.heap:
            raise IndexError("extract_max from an empty MaxHeap")

        max_val = self.heap[0]

        last_val = self.heap.pop()

        if len(self.heap) > 0:
            self.heap[0] = last_val
            self.sink(0)

        return max_val

    def peek(self):
        if not self.heap:
            raise IndexError("MaxHeap is empty")
        return self.heap[0]


# #test
# h = MaxHeap()
# h.insert(40)
# h.insert(70)
# h.insert(20)
# h.insert(90)
# h.insert(50)

# print(h.heap)

# print("Extracted:", h.extract_max())
# print("After extraction:", h.heap)

