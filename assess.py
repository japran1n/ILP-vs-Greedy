# assess.py
import time, json, pulp
from typing import Dict, Any
from ilp_core import solve_ilp
from greedy_plus import build_schedule_fast

def assess_instance(idx: int) -> Dict[str, Any]:
    with open(f"instance_{idx}.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    t0 = time.time()
    g_cost, g_sched, g_unfilled = build_schedule_fast(data["employees"], data["shifts"], data["days"])
    g_s = time.time() - t0

    model, p_s = solve_ilp(idx)
    status = pulp.LpStatus[model.status]
    if status == "Optimal":
        p_cost = float(pulp.value(model.objective)); p_cost_str = f"{p_cost:.2f}"
    elif status in ("Infeasible","Unbounded"):
        p_cost = float("inf"); p_cost_str = "Neizvodljivo"
    else:
        val = pulp.value(model.objective)
        p_cost = float("inf") if val is None else float(val)
        p_cost_str = "Nije optimalno" if val is None else f"Najbolje nađeno: {p_cost:.2f}"

    g_cost_str = f"{g_cost:.2f}" if g_cost != float("inf") else "Neizvodljivo"
    gap = None
    if p_cost not in (None,float("inf")) and g_cost not in (None,float("inf")) and p_cost>0:
        gap = 100.0*(g_cost - p_cost)/p_cost

    return {
        "id": idx,
        "rate_range": data["instance_info"]["rate_range"],
        "hours_range": data["instance_info"]["hours_range"],
        "pulp_cost": p_cost,
        "pulp_cost_str": p_cost_str,
        "pulp_time": f"{p_s*1000:.2f} ms / {p_s:.3f} s",
        "greedy_cost": g_cost,
        "greedy_cost_str": g_cost_str,
        "greedy_time": f"{g_s*1000:.2f} ms / {g_s:.3f} s",
        "pulp_status": status,
        "greedy_uncovered": sum(g_unfilled.values()) if g_unfilled else 0
    }

if __name__ == "__main__":
    for i in [1,2,3]:
        print(assess_instance(i))
