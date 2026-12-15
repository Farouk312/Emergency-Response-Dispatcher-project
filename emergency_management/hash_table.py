class HashTable:

    def __init__(self, capacity=10):
        self.capacity = capacity
        #List Comprehension as Bucket 
        self.table = [[] for _ in range(self.capacity)]

    def hash_function(self,key):
        index=hash(key)%self.capacity
        return index

    def put(self,key,val):
        index=self.hash_function(key)
        bucket=self.table[index]

        for i, (existing_key, existing_value) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, val)
                return #stop method 

        bucket.append((key, val))

    def get(self,key):
        index=self.hash_function(key)
        bucket=self.table[index]
        
        for i, (existing_key, existing_value) in enumerate(bucket):
            if existing_key == key:
                return existing_value 
        return None

    def remove(self,key):
        index=self.hash_function(key)
        bucket=self.table[index]
        
        for i, (existing_key, existing_value) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                return True
        
        return False

    def contains(self,key):
        if self.get(key)!= None:
            return True
        return False
