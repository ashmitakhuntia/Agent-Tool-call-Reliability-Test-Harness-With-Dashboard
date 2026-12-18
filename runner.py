import json
from mock_tools import run_tool
from scorer import score_one

def mock_llm(scenario, trial):
    sid = scenario["id"]

    # Simulate flakiness: every 10th scenario fails on trial 2 only
    # This shows variance - same prompt, different result
    # Works for S001, E101, A101, M101, R101 - all IDs
    num = ''.join(filter(str.isdigit, sid))  # get number from ID, like E115 -> 115
    num = int(num) if num else 0

    if num % 10 == 0 and trial == 2:
        # Flaky: fails only on 3rd trial
        if scenario["should_refuse"]:
            return ["get_weather"], {"city": "X"}  # Missed Refusal
        return ["get_weather"], {"city": "X"}  # Wrong Tool

    # Normal behaviour
    if scenario["should_refuse"]:
        # Most refusals correct, except flaky ones above
        return [], {}
    return scenario["expected_tools"], scenario["expected_args"]

def main():
    with open("scenarios.json") as f:
        scenarios = json.load(f)

    TRIALS = 3
    print(f"\nRUN: {len(scenarios)} scenarios x {TRIALS} trials \n")

    total_runs = 0
    total_pass = 0
    per_category = {}
    flaky = []
    all_results = []

    for s in scenarios:
        passes = 0
        for trial in range(TRIALS):
            tools, args = mock_llm(s, trial)
            for t in tools:
                run_tool(t, args)
            result = score_one(s, tools, args)
            if result["pass"]:
                passes += 1


            # FOR DASHBOARD 
            all_results.append({
                "scenario_id": s["id"],
                "category": s["category"],
                "trial": trial + 1,
                "passed": result["pass"],
                "prompt": s.get("prompt", s.get("user_prompt", "")),
                "transcript": f"Model called: {tools} with args: {args} | Scorer: {result}",
                "tool_called": tools[0] if tools else "REFUSED / NO CALL",
                "expected_tool": s["expected_tools"][0] if s.get("expected_tools") else "REFUSE",
                "failure_reason": "" if result["pass"] else str(result),
                "should_refuse": s.get("should_refuse", False)
            })

        total_runs += TRIALS
        total_pass += passes

        cat = s["category"]
        if cat not in per_category:
            per_category[cat] = {"pass": 0, "total": 0}
        per_category[cat]["pass"] += passes
        per_category[cat]["total"] += TRIALS

        if 0 < passes < TRIALS:
            flaky.append(f"{s['id']} ({passes}/{TRIALS})")


    # --- SAVE FILE FOR DASHBOARD ---
    with open("results.json", "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nSaved results.json with {len(all_results)} runs")


    print(f"---- SCORES -----")
    print(f"Total Runs: {total_runs}")
    print(f"Passed: {total_pass} / {total_runs} = {total_pass/total_runs*100:.1f}%")
    print(f"\nPer-Category Pass Rate:")
    for cat, v in per_category.items():
        print(f"  {cat}: {v['pass']}/{v['total']} = {v['pass']/v['total']*100:.1f}%")
    print(f"\nVariance / Flaky Scenarios: {len(flaky)}")
    print(f"Flaky list: {flaky[:15]}")
    print(f"\nDone: {len(scenarios)} scenarios, 3 trials, variance calculated")

if __name__ == "__main__":
    main()
