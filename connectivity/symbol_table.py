class SymbolTable:

    def __init__(self):
        self.items = []

    def put(self , key , value ):
        for item in self.items:
            if item[0] == key :
                item[1] = value
                return"updated successfully"
            
        self.items.append([key , value])
        return"added successfully"

