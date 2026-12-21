import argparse
import subprocess
import sys

parser = argparse.ArgumentParser(description="Cehpoint Eval Harness")
parser.add_argument("command", choices=["run", "dashboard"])
parser.add_argument("--trials", type=int, default=3)
parser.add_argument("--style", type=str, default="few_shot",
                    choices=["zero_shot", "few_shot", "cot_guardrails"])
args = parser.parse_args()

if args.command == "run":
    print(f"Running eval | style={args.style} trials={args.trials}")
    subprocess.run([sys.executable, "runner.py", args.style])
elif args.command == "dashboard":
    subprocess.run(["streamlit", "run", "dashboard.py"])