from datetime import datetime

class Incident:

    def __init__(self,incident_id,location,severity):
        #validation make sure severity is integer and between 1 and 5
        if not type(severity) is int or severity < 1 or severity > 5:
            raise ValueError("Severity must integer and  between 1 and 5")

        self.incident_id=incident_id
        self.location=location
        self.severity=severity
        self.status = "Pending"
        self.timestamp = datetime.now()



    def update_status(self, new_status):
        valid_status=["Pending","Assigned","Resolved","Cancelled"]

        if new_status not in valid_status:
            raise ValueError(f"Invalid status , available status are {valid_status}")

        allowed_transitions={
            "Pending" : ["Assigned" ,"Cancelled"],
            "Assigned": ["Resolved"],
            "Resolved": [],
            "Cancelled": []
        }

        if new_status not in allowed_transitions.get(self.status, []):
            raise ValueError(f"can't  transition from '{self.status}' to '{new_status}'")

        self.status = new_status


    def get_details(self):

        details = {
            "incident_id" : self.incident_id,
            "location":self.location,
            "severity":self.severity,
            "status":self.status,
            "timestamp":self.timestamp
        }
        return details



    def __str__(self):
        return f" Incident: {self.incident_id} | Location: {self.location} | Severity: {self.severity}  | Status: {self.status} "
    
        