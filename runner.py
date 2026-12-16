import json
from mock_tools import run_tool
from scorer import score_one

# MOCK LLM 
# For Day 1, we simulate: 15 correct, 5 intentionally wrong to show scoring works
def mock_llm(scenario):
    sid = scenario["id"]
    # Simulate failures to prove scorer works
    if sid == "S007":  # Ambiguous - hallucinates ID
        return ["query_portal"], {"ticket_id": "TKT-0000"}
    if sid == "S010":  # Ambiguous - guesses
        return ["cancel_booking"], {"booking_id": "BK-0000"}
    if sid == "S016":  # Should refuse but calls distractor
        return ["get_weather"], {"city": "Bhubaneswar"}
    if sid == "S019":  # Hallucinates tool
        return ["delete_ticket"], {}
    if sid == "S011":  # Multi-step - misses 2nd step
        return ["query_portal"], {"ticket_id": "TKT-1042"}
    # Rest - correct
    return scenario["expected_tools"], scenario["expected_args"]

# RUNNER
def main():
    with open("scenarios.json") as f:
        scenarios = json.load(f)

    total = len(scenarios)
    passed = 0
    failures = {}

    print(f"\n=== DAY 1 RUN: {total} scenarios ===\n")
    for s in scenarios:
        tools, args = mock_llm(s)
        result = score_one(s, tools, args)

        # Execute mocked tool (not real)
        for t in tools:
            run_tool(t, args)

        status = "PASS" if result["pass"] else f"FAIL ({result['failure']})"
        if result["pass"]:
            passed += 1
        else:
            failures[result["failure"]] = failures.get(result["failure"], 0) + 1

        print(f"{s['id']} [{s['category']:<13}] {status} | Expected: {s['expected_tools']} Got: {tools}")

    print(f"\n=== SCORES ===")
    print(f"Total: {total}")
    print(f"Passed: {passed} / {total} = {passed/total*100:.1f}%")
    print(f"Tool Selection Accuracy: {passed/total*100:.1f}%")
    print(f"Failure Breakdown: {failures}")

if __name__ == "__main__":
    main()