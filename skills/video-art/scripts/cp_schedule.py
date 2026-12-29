"""Optional OR-Tools worker. No project module imports, network or rendering."""

import json
import sys
import time

from ortools.sat.python import cp_model


def solve(spec):
    model = cp_model.CpModel()
    workers = range(spec["workers"])
    groups = {}
    choices = {}
    fees = []
    disk = []
    weakest = model.new_int_var(0, 5, "lowest_rating")
    floors = []
    totals = []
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
                disk.append(opt.get("disk_mb", 0) * flag)
                if "quality" in opt:
                    scores = opt["quality"].values()
                    model.add(weakest <= min(scores)).only_enforce_if(flag)
                    floors.append(min(scores) * flag)
                    totals.append(sum(scores) * flag)
                model.add(ram[w] >= opt["mb"]).only_enforce_if(flag)
            model.add(sum(flags) == groups[g][w])
    cost = sum(fees)
    end = model.new_int_var(0, spec["deadline"], "end")
    for load in loads:
        model.add(sum(load) <= end)
    model.add(sum(ram) <= spec["mb"])
    model.add(cost <= spec["credits"])
    model.add(sum(disk) <= spec.get("disk_mb", 0))
    # Lock each optimum before moving on. A shorter queue cannot buy a worse shot.
    goals = [-weakest, -sum(floors), -sum(totals)] if floors else []
    goals.extend([cost, end])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    deadline = time.monotonic() + 3
    result = {"status": "UNKNOWN"}
    for objective in goals:
        model.minimize(objective)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return result
        solver.parameters.max_time_in_seconds = remaining
        state = solver.solve(model)
        if state == cp_model.UNKNOWN:
            return result
        if state not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return {"status": solver.status_name(state)}
        result = {
            "status": "FEASIBLE",
            "picks": [
                [i, j, w] for (i, j, w), flag in choices.items() if solver.value(flag)
            ],
        }
        if state != cp_model.OPTIMAL:
            return result
        model.add(objective == solver.value(objective))
    result["status"] = "OPTIMAL"
    return result


if __name__ == "__main__":
    print(json.dumps(solve(json.load(sys.stdin))))
