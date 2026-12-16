## Design:
**Scenario** = id, category, user_turn, expected_tool, expected_args, should_refuse
**Tools** = book_service, file_complaint, query_portal, cancel_booking + 2 distractors
**Run** = One full pass over 20 scenarios
**Trial** = One run with one temperature
**Score** = PASS if tool + args + refusal all correct, else failure type