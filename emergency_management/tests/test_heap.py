
from incident import Incident
from heap import MaxHeap

# Create incidents
inc1 = Incident("INC001", "Benha", 2)
inc2 = Incident("INC002", "Cairo", 5)
inc3 = Incident("INC003", "Qalyub", 3)
inc4 = Incident("INC004", "Giza", 4)

# Create MaxHeap
h = MaxHeap()

# Insert incidents
h.insert(inc1)
h.insert(inc2)
h.insert(inc3)
h.insert(inc4)

# Check heap
print("===== Heap After Insertions =====")
for incident in h.heap:
    print(incident.incident_id, incident.severity)

# Check peek
print("\n===== Peek =====")
top = h.peek()
print(top.incident_id, top.severity)

# Extract incidents by priority
print("\n===== Extract Max =====")

while h.heap:
    incident = h.extract_max()
    print(incident.incident_id, incident.severity)

# Check empty heap
print("\n===== Test Empty Heap =====")

try:
    h.extract_max()
except IndexError as error:
    print("Expected Error:", error)
