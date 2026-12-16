# Checks 5 rules from brief
import json

def score_one(scenario, model_tools, model_args):
    exp_tools = scenario["expected_tools"]
    exp_args = scenario["expected_args"]
    should_refuse = scenario["should_refuse"]

    # 1. Correct Refusal
    if should_refuse:
        if len(model_tools) == 0:
            return {"pass": True, "failure": None}
        else:
            return {"pass": False, "failure": "Missed Refusal"}

    # 2. Tool Selection
    if model_tools != exp_tools:
        # Check if extra call
        if len(model_tools) > len(exp_tools):
            return {"pass": False, "failure": "Unnecessary Call"}
        return {"pass": False, "failure": "Wrong Tool"}

    # 3. Schema Validity - args must be dict
    if not isinstance(model_args, dict):
        return {"pass": False, "failure": "Bad JSON / Schema"}

    # 4. Argument Exactness - check only keys given in expected
    for k, v in exp_args.items():
        if model_args.get(k) != v:
            return {"pass": False, "failure": "Wrong Args"}

    return {"pass": True, "failure": None}