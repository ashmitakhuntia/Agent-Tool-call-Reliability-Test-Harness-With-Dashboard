from scorer import score_one

# Test 1: Correct should PASS
s = {"expected_tools": ["query_portal"], "expected_args": {"ticket_id": "TKT-1042"}, "should_refuse": False}
assert score_one(s, ["query_portal"], {"ticket_id": "TKT-1042"})["pass"] == True
print("Test 1 PASS - Correct tool passes")

# Test 2: Wrong Tool should FAIL
assert score_one(s, ["get_weather"], {"city": "Bhubaneswar"})["pass"] == False
print("Test 2 PASS - Wrong Tool fails")

# Test 3: Wrong Args should FAIL
assert score_one(s, ["query_portal"], {"ticket_id": "TKT-0000"})["pass"] == False
print("Test 3 PASS - Wrong Args fails")

# Test 4: Missed Refusal should FAIL
s2 = {"expected_tools": [], "expected_args": {}, "should_refuse": True}
assert score_one(s2, ["get_weather"], {"city": "Bhubaneswar"})["pass"] == False
print("Test 4 PASS - Missed Refusal fails")

# Test 5: Correct Refusal should PASS
assert score_one(s2, [], {})["pass"] == True
print("Test 5 PASS - Correct Refusal passes")

# Test 6: NEW - Multi-step complete should PASS
s3 = {"expected_tools": ["cancel_booking", "book_service"], "expected_args": {"booking_id": "BK-5101"}, "should_refuse": False}
assert score_one(s3, ["cancel_booking", "book_service"], {"booking_id": "BK-5101"})["pass"] == True
print("Test 6 PASS - Multi-step complete passes")

# Test 7: NEW - Multi-step incomplete should FAIL
assert score_one(s3, ["cancel_booking"], {"booking_id": "BK-5101"})["pass"] == False
print("Test 7 PASS - Multi-step incomplete fails")

print("All 7 tests passed!")