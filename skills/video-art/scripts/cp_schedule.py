"""Optional OR-Tools worker. No project module imports, network or rendering."""

import json
import sys

from ortools.sat.python import cp_model


def solve(spec):
    model = cp_model.CpModel()
    workers = range(spec["workers"])
    groups = {}
    choices = {}
    fees = []
    loads = [[] for _ in workers]
    ram = [model.new_int_var(0, spec["mb"], f"ram_{w}") for w in workers]
    for i, job in enumerate(spec["jobs"]):
        g = job["group"]
        if g not in groups:
            groups[g] = [model.new_bool_var(f"g_{i}_{w}") for w in workers]
            model.add_exactly_one(groups[g])
        for w in workers:
            flags = []
            for j, opt in enumerate(job["options"]):
                flag = choices[i, j, w] = model.new_bool_var(f"x_{i}_{j}_{w}")
                flags.append(flag)
                loads[w].append(opt["time"] * flag)
                fees.append(opt["credits"] * flag)
                model.add(ram[w] >= opt["mb"]).only_enforce_if(flag)
            model.add(sum(flags) == groups[g][w])
    cost = sum(fees)
    end = model.new_int_var(0, spec["deadline"], "end")
    for load in loads:
        model.add(sum(load) <= end)
    model.add(sum(ram) <= spec["mb"])
    model.add(cost <= spec["credits"])
    # Lowest fee within the deadline, then shortest longest queue.
    model.minimize(cost * (spec["deadline"] + 1) + end)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 3
    state = solver.solve(model)
    result = {"status": solver.status_name(state)}
    if state in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result["picks"] = [
            [i, j, w] for (i, j, w), flag in choices.items() if solver.value(flag)
        ]
    return result


if __name__ == "__main__":
    print(json.dumps(solve(json.load(sys.stdin))))
