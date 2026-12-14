from road_network.graph import Graph
from emergency_management.ambulance import Ambulance
from emergency_management.incident import Incident
from emergency_management.dispatch import Dispatcher


def run_all_tests():
    # 1. Build Road Network
    g = Graph()
    for loc in ["Hospital", "Station", "Downtown", "Suburb"]:
        g.add_vertex(loc)

    g.add_edge("Hospital", "Downtown", 3)   # Direct short road
    g.add_edge("Hospital", "Station", 4)    # Alternative path leg 1
    g.add_edge("Station", "Downtown", 5)    # Alternative path leg 2 (total = 9)
    g.add_edge("Suburb", "Downtown", 6)     # Road from Suburb

    d = Dispatcher(g)

    # Case 1: Empty queue returns None
    assert d.dispatch_next_incident() is None, "Case 1 Failed: Expected None on empty queue"
    print("Case 1 Passed: Empty queue handled.")

    # Register Ambulances
    amb1 = Ambulance("AMB01", "Hospital")
    amb2 = Ambulance("AMB02", "Suburb")
    d.register_ambulance(amb1)
    d.register_ambulance(amb2)

    # Case 2: Duplicate IDs & invalid locations raise ValueError
    for invalid_call in [
        lambda: d.register_ambulance(Ambulance("AMB01", "Hospital")),
        lambda: d.register_ambulance(Ambulance("AMB99", "UnknownCity")),
        lambda: d.report_incident(Incident("INC99", "UnknownCity", 3)),
    ]:
        try:
            invalid_call()
            assert False, "Case 2 Failed: Expected ValueError"
        except ValueError:
            pass
    print("Case 2 Passed: Validation errors handled.")

    # Case 3: Priority (higher severity first) & Shortest Path
    inc1 = Incident("INC01", "Downtown", 2)
    inc2 = Incident("INC02", "Downtown", 5)
    d.report_incident(inc1)
    d.report_incident(inc2)

    res1 = d.dispatch_next_incident()
    assert res1["incident"].incident_id == "INC02", "Case 3 Failed: Wrong incident priority"
    assert res1["nearest_ambulance"].ambulance_id == "AMB01", "Case 3 Failed: Wrong nearest ambulance"
    assert res1["shortest_distance"] == 3, "Case 3 Failed: Wrong shortest distance"
    assert res1["best_path"] == ["Hospital", "Downtown"], "Case 3 Failed: Wrong path"
    assert amb1.status == "Busy" and inc2.status == "Assigned"
    print("Case 3 Passed: Priority and shortest path dispatch works.")

    # Case 4: Complete incident updates statuses and relocates ambulance
    d.complete_incident("AMB01")
    assert amb1.status == "Available", "Case 4 Failed: Ambulance should be Available"
    assert amb1.location == "Downtown", "Case 4 Failed: Ambulance location not updated"
    assert inc2.status == "Resolved", "Case 4 Failed: Incident should be Resolved"
    print("Case 4 Passed: Incident completion and relocation works.")

    # Case 5: Cancelled incidents in queue are skipped
    inc1.update_status("Cancelled")
    inc3 = Incident("INC03", "Downtown", 4)
    d.report_incident(inc3)
    amb1.update_location("Hospital")

    res2 = d.dispatch_next_incident()
    assert res2["incident"].incident_id == "INC03", "Case 5 Failed: Cancelled incident was not skipped"
    d.complete_incident("AMB01")
    amb1.update_location("Hospital")
    print("Case 5 Passed: Cancelled incidents skipped.")

    # Case 6: Road closure switches to next nearest ambulance
    g.close_road("Hospital", "Downtown")  # Now AMB01 route is 9, AMB02 route is 6
    inc4 = Incident("INC04", "Downtown", 3)
    d.report_incident(inc4)

    res3 = d.dispatch_next_incident()
    assert res3["nearest_ambulance"].ambulance_id == "AMB02", "Case 6 Failed: Did not account for closed road"
    assert res3["shortest_distance"] == 6
    assert res3["best_path"] == ["Suburb", "Downtown"]
    print("Case 6 Passed: Road closure rerouting works.")

    # Case 7: All ambulances busy -> returns None and re-queues incident
    inc5 = Incident("INC05", "Downtown", 5)
    d.report_incident(inc5)
    res4 = d.dispatch_next_incident()  # Takes AMB01 via alternative route (distance 9)
    assert res4["nearest_ambulance"].ambulance_id == "AMB01"
    assert res4["shortest_distance"] == 9

    inc6 = Incident("INC06", "Downtown", 4)
    d.report_incident(inc6)
    assert d.dispatch_next_incident() is None, "Case 7 Failed: Should return None when all busy"
    assert not d.incident_queue.is_empty(), "Case 7 Failed: Incident was lost instead of re-queued"
    print("Case 7 Passed: Re-queueing when no ambulance is available works.")

    # Case 8: Completing an Available or non-existent ambulance raises ValueError
    d.complete_incident("AMB01")
    for invalid_complete in [
        lambda: d.complete_incident("AMB01"),
        lambda: d.complete_incident("NON_EXISTENT"),
    ]:
        try:
            invalid_complete()
            assert False, "Case 8 Failed: Expected ValueError"
        except ValueError:
            pass
    print("Case 8 Passed: Invalid complete_incident calls rejected.")

    print("\nALL 8 DISPATCH INTEGRATION TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_all_tests()