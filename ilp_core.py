# ilp_core.py
import time, json, pulp
from itertools import product
from typing import Tuple

def solve_ilp(instance_id: int, timelimit: int = 120) -> Tuple[pulp.LpProblem, float]:
    t0 = time.time()
    with open(f"instance_{instance_id}.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    staff = data["employees"]; shifts = data["shifts"]; days = data["days"]
    model = pulp.LpProblem("ShiftScheduling_ILP", pulp.LpMinimize)

    feasible = [(e,d,s) for e,d,s in product(staff.keys(), days, shifts.keys()) if s in staff[e]["availability"][d]]
    x = pulp.LpVariable.dicts("x", feasible, lowBound=0, upBound=1, cat="Binary")

    model += pulp.lpSum(x[e,d,s] * staff[e]["rate"] * shifts[s]["duration"] for (e,d,s) in feasible)

    for d in days:
        for s in shifts:
            model += pulp.lpSum(x[e,d,s] for e in staff if (e,d,s) in x) == shifts[s]["required"]
    for e in staff:
        for d in days:
            model += pulp.lpSum(x[e,d,s] for s in shifts if (e,d,s) in x) <= 1
    for e in staff:
        model += pulp.lpSum(x[e,d,s] * shifts[s]["duration"] for d in days for s in shifts if (e,d,s) in x) <= staff[e]["max_hours"]

    solver = pulp.PULP_CBC_CMD(msg=False, timeLimit=timelimit, options=["ratioGap=0.0"])
    model.solve(solver)
    return model, time.time() - t0
