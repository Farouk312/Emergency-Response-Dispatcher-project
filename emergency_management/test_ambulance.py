
from incident import Incident
from ambulance import Ambulance


# 1. Create objects
incident1 = Incident("INC001", "Benha", 5)
ambulance1 = Ambulance("AMB001", "Benha")

print("===== Initial Ambulance =====")
print(ambulance1.get_details())


# 2. Assign incident
print("\n===== Assign Incident =====")
ambulance1.assign_incident(incident1)

print(ambulance1.get_details())
print("Incident Status:", incident1.status)


# 3. Update location
print("\n===== Update Location =====")
ambulance1.update_location("Qalyub")

print(ambulance1.get_details())


# 4. Complete incident
print("\n===== Complete Incident =====")
ambulance1.complete_incident()

print(ambulance1.get_details())
print("Incident Status:", incident1.status)


# 5. Test assigning to a busy ambulance
print("\n===== Test Busy Ambulance =====")

incident2 = Incident("INC002", "Cairo", 4)

try:
    ambulance1.assign_incident(incident2)
except ValueError as error:
    print("Expected Error:", error)


# 6. Test completing an available ambulance
print("\n===== Test Available Ambulance =====")

try:
    ambulance1.complete_incident()
except ValueError as error:
    print("Expected Error:", error)


# 7. Test successful new assignment
print("\n===== Test New Assignment =====")

incident2 = Incident("INC002", "Cairo", 4)

ambulance1.assign_incident(incident2)

print(ambulance1.get_details())
print("Incident Status:", incident2.status)


# 8. Complete second incident
print("\n===== Complete Second Incident =====")

ambulance1.complete_incident()

print(ambulance1.get_details())
print("Incident Status:", incident2.status)
