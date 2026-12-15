class MinHeap:
    def __init__(self):
        self.heap=[]
    
    def insert(self,priority,value):
        self.heap.append((priority,value))
        last_added_index=len(self.heap)-1
        self.swim(last_added_index)    
    
    def swim(self,last_added_index):
        while last_added_index>0:
            parent=(last_added_index-1)//2 # to return integr instead of float
            if self.heap[last_added_index][0] < self.heap[parent][0]:
                temp=self.heap[last_added_index]
                self.heap[last_added_index]=self.heap[parent]
                self.heap[parent]=temp
                last_added_index = parent # We will test the new Parent in the next cycle.
            else:
                break
    
    def sink(self,index):
        heap_length=len(self.heap)
        while True:
            min_val_index=index
            left_child_index=(2 * index) + 1
            righ_child_index=(2 * index) + 2
            if left_child_index<heap_length and self.heap[left_child_index][0]<self.heap[min_val_index][0] :
                min_val_index=left_child_index 
            if righ_child_index<heap_length and self.heap[righ_child_index][0]<self.heap[min_val_index][0] :
                min_val_index=righ_child_index

            if min_val_index==index:
                break
            else:
                temp=self.heap[min_val_index]
                self.heap[min_val_index]=self.heap[index]
                self.heap[index]=temp
                index=min_val_index

    # Return the minium and remove from the heap
    def extract_min(self):
        if len(self.heap)>0 :
            min_val = self.heap[0]
            last_val=self.heap.pop()
            if len(self.heap)>0:
                self.heap[0]=last_val
                self.sink(0)
            return min_val
        else:
            raise IndexError("Empty Heap")
    
    # return the minium value (not rwmove it)
    def peek(self):
        if self.is_empty():
            raise IndexError("peek from an empty MinHeap")
        return self.heap[0]
    
    # Return True if the heap is empty
    def is_empty(self):
        return len(self.heap)==0







