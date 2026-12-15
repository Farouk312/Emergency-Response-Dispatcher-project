from incident import Incident
from hash_table import HashTable

# Create incidents
inc1 = Incident("INC001", "Benha", 2)
inc2 = Incident("INC002", "Cairo", 5)
inc3 = Incident("INC003", "Giza", 3)

# Capacity = 1 to force collisions
ht = HashTable(capacity=1)

# Test PUT
print("===== Test PUT =====")
ht.put("INC001", inc1)
ht.put("INC002", inc2)
ht.put("INC003", inc3)

print("All incidents added")

# Test COLLISION
print("\n===== Test Collision =====")
print("Bucket:", len(ht.table[0]))

# Test GET
print("\n===== Test GET =====")
result = ht.get("INC002")
print(result)

# Test UPDATE
print("\n===== Test UPDATE =====")
updated_incident = Incident("INC002", "Alexandria", 4)
ht.put("INC002", updated_incident)

print(ht.get("INC002"))

# Test CONTAINS
print("\n===== Test CONTAINS =====")
print("INC001 exists:", ht.contains("INC001"))
print("INC999 exists:", ht.contains("INC999"))

# Test REMOVE
print("\n===== Test REMOVE =====")
print("Removed:", ht.remove("INC001"))
print("INC001 exists:", ht.contains("INC001"))

# Test missing key
print("\n===== Test Missing Key =====")
print("Missing key:", ht.get("INC999"))