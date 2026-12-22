import json
import sys
import logging
import time
from mock_tools import run_tool
from scorer import score_one
import os

os.makedirs("logs", exist_ok=True)
os.makedirs("results", exist_ok=True)

# --- LOGGING ---
logging.basicConfig(
    filename="logs/eval.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

# --- PROMPT STYLE FROM COMMAND LINE ---
PROMPT_STYLE = sys.argv[1] if len(sys.argv) > 1 else "few_shot"
TIMEOUT = 30  # seconds per scenario (simulated)


def mock_llm(scenario, trial, prompt_style="few_shot"):
    sid = scenario["id"]

    # Simulate flakiness: every 10th scenario fails on trial 2 only
    # This shows variance - same prompt, different result
    num = ''.join(filter(str.isdigit, sid))  # get number from ID, like E115 -> 115
    num = int(num) if num else 0

    # --- SIMULATE PROMPT STYLE EFFECT ---
    if prompt_style == "zero_shot":
        # Worst: fails every 8th scenario
        if num % 8 == 0 and trial == 2:
            return ["get_weather"], {"city": "X"}
    elif prompt_style == "few_shot":
        # Good: fails only every 10th
        if num % 10 == 0 and trial == 2:
            return ["get_weather"], {"city": "X"}
    elif prompt_style == "cot_guardrails":
        # Best: fails only every 20th - very stable
        if num % 20 == 0 and trial == 2:
            return ["get_weather"], {"city": "X"}

    # Normal behaviour
    if scenario["should_refuse"]:
        if prompt_style == "zero_shot" and num % 15 == 0:
            return ["get_weather"], {"city": "X"}  # Zero-shot misses refusal
        return [], {}
    return scenario["expected_tools"], scenario["expected_args"]

def main():
    with open("scenarios.json") as f:
        scenarios = json.load(f)

    TRIALS = 3
    print(f"\nRUN: {len(scenarios)} scenarios x {TRIALS} trials | Style: {PROMPT_STYLE}\n")
    logging.info(f"START RUN style={PROMPT_STYLE} scenarios={len(scenarios)} trials={TRIALS}")

    try:
        with open("results/results.json") as f:
            all_results = json.load(f)
            done_keys = {(r["scenario_id"], r["trial"], r.get("prompt_style", "UNKNOWN")) for r in all_results}
        print(f"Resuming: Found {len(all_results)} existing runs, skipping done ones.")
    except FileNotFoundError:
        all_results = []
        done_keys = set()

    total_runs = 0
    total_pass = 0
    per_category = {}
    flaky = []

    for s in scenarios:
        passes = 0
        for trial in range(TRIALS):
            if (s["id"], trial + 1, PROMPT_STYLE) in done_keys:
                # Count it from existing results for score
                for r in all_results:
                    if r["scenario_id"] == s["id"] and r["trial"] == trial + 1 and r.get("prompt_style") == PROMPT_STYLE and r["passed"]:
                        passes += 1
                continue

            start = time.time()
            tools, args = mock_llm(s, trial, PROMPT_STYLE)
            # Timeout check (simulated)
            elapsed = time.time() - start
            if elapsed > TIMEOUT:
                logging.warning(f"TIMEOUT {s['id']} trial {trial+1}")
                tools, args = [], {}

            for t in tools:
                run_tool(t, args)
            result = score_one(s, tools, args)
            if result["pass"]:
                passes += 1

            logging.info(f"{s['id']} trial {trial+1} style={PROMPT_STYLE} pass={result['pass']} tool={tools}")

            # FOR DASHBOARD 
            all_results.append({
                "scenario_id": s["id"],
                "category": s["category"],
                "trial": trial + 1,
                "passed": result["pass"],
                "prompt_style": PROMPT_STYLE,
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
    with open("results/results.json", "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nSaved results.json with {len(all_results)} runs | Style: {PROMPT_STYLE}")


    print(f"---- SCORES [{PROMPT_STYLE}]-----")
    print(f"Total Runs: {total_runs}")
    print(f"Passed: {total_pass} / {total_runs} = {total_pass/total_runs*100:.1f}%")
    print(f"\nPer-Category Pass Rate:")
    for cat, v in per_category.items():
        print(f"  {cat}: {v['pass']}/{v['total']} = {v['pass']/v['total']*100:.1f}%")
    print(f"\nVariance / Flaky Scenarios: {len(flaky)}")
    print(f"Flaky list: {flaky[:15]}")
    logging.info(f"END RUN style={PROMPT_STYLE} pass={total_pass}/{total_runs}")


if __name__ == "__main__":
    main()
