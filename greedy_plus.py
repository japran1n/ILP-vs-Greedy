# greedy_plus.py
from typing import Dict, List, Tuple, Any, DefaultDict
from collections import defaultdict

def build_schedule_fast(
    staff: Dict[str, Dict[str, Any]],
    shift_defs: Dict[str, Dict[str, int]],
    weekday_list: List[str],
) -> Tuple[float, Dict[str, List[Tuple[str, str]]], Dict[Tuple[str,str], int]]:
    assign: Dict[str, List[Tuple[str, str]]] = {e: [] for e in staff}
    remaining = {e: staff[e]["max_hours"] for e in staff}
    total_cost = 0.0
    uncovered: Dict[Tuple[str, str], int] = {}

    base_candidates: DefaultDict[str, DefaultDict[str, List[str]]] = defaultdict(lambda: defaultdict(list))
    for d in weekday_list:
        for s in shift_defs:
            cand = [e for e, p in staff.items() if s in p["availability"][d]]
            cand.sort(key=lambda e: (staff[e]["rate"], -staff[e]["max_hours"]))
            base_candidates[d][s] = cand

    def current_candidates(day: str, shift_name: str, worked_today) -> List[str]:
        dur = shift_defs[shift_name]["duration"]
        return [e for e in base_candidates[day][shift_name] if (not worked_today[e] and remaining[e] >= dur)]

    pairs = []
    for d in weekday_list:
        for s in shift_defs:
            need = shift_defs[s]["required"]
            avail_cnt = len(base_candidates[d][s])
            deficit = need - avail_cnt
            pairs.append((deficit, shift_defs[s]["duration"], d, s))
    pairs.sort(key=lambda t: (t[0], t[1]), reverse=True)

    for _, _, day, shift_name in pairs:
        need = shift_defs[shift_name]["required"]
        dur = shift_defs[shift_name]["duration"]
        worked_today = {e: any(dd == day for (dd, _) in assign[e]) for e in staff}

        cand = current_candidates(day, shift_name, worked_today)
        cand.sort(key=lambda e: (staff[e]["rate"], -remaining[e]))

        taken = 0
        for e in cand:
            if taken >= need: break
            assign[e].append((day, shift_name))
            remaining[e] -= dur
            worked_today[e] = True
            total_cost += staff[e]["rate"] * dur
            taken += 1

        if taken < need:
            missing = need - taken
            for e in base_candidates[day][shift_name]:
                if missing == 0: break
                if not worked_today[e] or remaining[e] < dur: continue

                # smjena s2 koju je e već radio tog dana
                s2 = next((ss2 for (dd, ss2) in assign[e] if dd == day), None)
                if s2 is None: continue
                dur2 = shift_defs[s2]["duration"]

                # kandidat koji može preuzeti s2
                repl = [r for r in current_candidates(day, s2, worked_today) if r != e]
                if not repl: continue
                repl.sort(key=lambda r: (staff[r]["rate"], -remaining[r]))
                r = repl[0]

                # SWAP: e sa s2 -> shift_name, r -> s2
                assign[e].remove((day, s2))
                remaining[e] += dur2
                total_cost -= staff[e]["rate"] * dur2     # (ISPRAVKA troška)

                assign[e].append((day, shift_name))
                remaining[e] -= dur
                total_cost += staff[e]["rate"] * dur

                assign[r].append((day, s2))
                remaining[r] -= dur2
                worked_today[r] = True
                total_cost += staff[r]["rate"] * dur2

                missing -= 1
                taken   += 1

            if taken < need:
                uncovered[(day, shift_name)] = need - taken

    return total_cost, assign, uncovered
