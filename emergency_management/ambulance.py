class Ambulance:

    def __init__(self,ambulance_id,location):

        self.ambulance_id=ambulance_id
        self.location=location
        self.status = "Available"
        self.current_incident = None
        self.base_location=location


    def assign_incident(self,incident):
        if self.status != "Available":
            raise ValueError("Ambulance is not available")

        #we will store obj from incident class 
        self.current_incident = incident
        self.current_incident.update_status("Assigned")
        self.status = "Busy"

    def complete_incident(self):
        if self.status != "Busy":
            raise ValueError("Ambulance is not busy")

        self.current_incident.update_status("Resolved")
        self.status="Available"
        self.current_incident = None


    def update_location(self,new_location):
        self.location=new_location


    def get_details(self):
    
        details = {
            "ambulance_id" : self.ambulance_id,
            "location":self.location,
            "status":self.status,
            "base_location":self.base_location,


            # value_if_true if condition else value_if_false
            "current_incident": (
                self.current_incident.get_details()
                if self.current_incident is not None
                else None)
            }
        
        return details