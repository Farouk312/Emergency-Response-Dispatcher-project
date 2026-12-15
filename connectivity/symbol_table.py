class SymbolTable:

    def __init__(self):
        self.items = []

    def key_valid(self, key):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")
        if not key.strip():
            raise ValueError("Key cannot be empty")

    def put(self , key , value ):
        self.key_valid(key)
        if value is None:
          raise ValueError("Value cannot be None")   
        key = key.strip() 
        for item in self.items:
            if item[0] == key :
                if item[1] != value:
                    item[1] = value
                    return "updated successfully"
                return "already exist"
        self.items.append([key , value])
        return "added successfully"

    def get(self,key):
        self.key_valid(key)
        key = key.strip() 
        for item in self.items:
            if item[0] == key :
                return item[1]
        return None
    
    def contains(self,key):
        self.key_valid(key)
        key = key.strip() 
        for item in self.items:
            if item[0] == key :
                return True 
        return False 
    
    def delete(self,key):
        self.key_valid(key)
        key = key.strip() 
        for item in self.items:
            if item[0] == key :
                self.items.remove(item)
                return True
        return False 
    
    def keys(self):
        keys_list = []
        for item in self.items:
            keys_list.append(item[0])
        return keys_list 
        
    def size(self):
        count = 0
        for item in self.items:
            count +=1
        return count
    
    def is_empty(self):
        return self.size() == 0 
    


