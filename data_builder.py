# data_builder.py
import random, json, math
from typing import Dict, List

REQ_MIN, REQ_MAX = 0.06, 0.18
WEEKDAYS = ["mon","tue","wed","thu","fri","sat","sun"]
SHIFTS = [("morning",4),("afternoon",6),("evening",4)]

def _required_for_shift(workers: Dict[str, dict], shift_name: str) -> int:
    min_avail = min(sum(1 for e in workers.values() if shift_name in e["availability"][d]) for d in WEEKDAYS)
    return max(1, int(min_avail * random.uniform(REQ_MIN, REQ_MAX)))

def build_instance(n_employees: int, seed: int = 42) -> dict:
    random.seed(seed)
    employees: Dict[str, dict] = {}
    low_rate=1e9; high_rate=-1e9; low_hours=1e9; high_hours=-1e9

    for i in range(1, n_employees + 1):
        rate = random.randint(10, 35)
        max_h = random.randint(8, 25)
        employees[f"Worker_{i}"] = {
            "rate": rate,
            "max_hours": max_h,
            "availability": {d: (["morning","afternoon","evening"] if random.random()>0.3 else ["morning","afternoon"]) for d in WEEKDAYS}
        }
        low_rate=min(low_rate,rate); high_rate=max(high_rate,rate)
        low_hours=min(low_hours,max_h); high_hours=max(high_hours,max_h)

    shifts = {name: {"duration": dur, "required": _required_for_shift(employees, name)} for name,dur in SHIFTS}

    daily_req = sum(shifts[s]["required"] for s in shifts)
    if daily_req > len(employees):
        factor = (len(employees) / daily_req) * 0.9
        for s in shifts: shifts[s]["required"] = max(1, math.floor(shifts[s]["required"] * factor))

    weekly_demand = 7 * sum(shifts[s]["required"] * shifts[s]["duration"] for s in shifts)
    weekly_capacity = sum(e["max_hours"] for e in employees.values())
    if weekly_demand > weekly_capacity:
        factor = weekly_capacity / weekly_demand * 0.9
        for s in shifts: shifts[s]["required"] = max(1, math.floor(shifts[s]["required"] * factor))

    return {
        "days": WEEKDAYS,
        "shifts": shifts,
        "employees": employees,
        "instance_info": {
            "rate_range": f"[{int(low_rate)}, {int(high_rate)}]",
            "hours_range": f"[{int(low_hours)}, {int(high_hours)}]",
            "n_employees": n_employees
        }
    }

def save_instance(idx: int, n_employees: int, seed: int = 42) -> None:
    data = build_instance(n_employees, seed + idx)
    with open(f"instance_{idx}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
