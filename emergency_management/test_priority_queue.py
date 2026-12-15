from incident import Incident
from priority_queue import PriorityQueue

# Create incidents
inc1 = Incident("INC001", "Benha", 2)
inc2 = Incident("INC002", "Cairo", 5)
inc3 = Incident("INC003", "Qalyub", 3)
inc4 = Incident("INC004", "Giza", 4)

# Create Priority Queue
pq = PriorityQueue()

# Add incidents
pq.add_incident(inc1)
pq.add_incident(inc2)
pq.add_incident(inc3)
pq.add_incident(inc4)

# Test peek
print("===== Peek Next Incident =====")
top = pq.peek_next_incident()
print(top)

# Test extraction
print("\n===== Extraction Order =====")

while not pq.is_empty():
    incident = pq.get_next_incident()
    print(incident)

# Test empty queue
print("\n===== Test Empty Queue =====")
print("Is empty:", pq.is_empty())