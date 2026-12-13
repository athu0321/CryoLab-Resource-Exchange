"""Two-stage mixed-integer allocator: maximize priority, then fairness."""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix


def solve_milp(data, time_limit=30):
    slots, requests, groups = data["slots"], data["requests"], data["groups"]
    if len(set(slots)) != len(slots) or len(set(r["id"] for r in requests)) != len(requests):
        raise ValueError("Slots and request IDs must be unique")
    if any(r["group"] not in groups or r["value"] < 0 or not set(r["available"]) <= set(slots) for r in requests):
        raise ValueError("Invalid request")
    if not slots or not groups or any(cap < 0 for cap in groups.values()):
        raise ValueError("Need slots and nonnegative group caps")
    options = [(i, slot) for i, r in enumerate(requests) for slot in slots if slot in r["available"]]
    if not options:
        return {"total_value": 0, "group_counts": {g: 0 for g in groups}, "allocations": [], "rejected": [r["id"] for r in requests], "status": "optimal"}
    n = len(options)
    group_names = list(groups)
    rows = len(slots) + len(requests) + len(groups)
    a = lil_matrix((rows, n + 2))
    for col, (i, slot) in enumerate(options):
        a[slots.index(slot), col] = 1
        a[len(slots) + i, col] = 1
        a[len(slots) + len(requests) + group_names.index(requests[i]["group"]), col] = 1
    upper = np.array([1] * (len(slots) + len(requests)) + list(groups.values()), dtype=float)
    values = np.array([requests[i]["value"] for i, _ in options] + [0, 0], dtype=float)
    bounds = Bounds(np.zeros(n + 2), np.array([1] * n + [len(slots)] * 2))
    integral = np.array([1] * n + [0, 0])
    first = milp(-values, integrality=integral, bounds=bounds,
                 constraints=LinearConstraint(a.tocsr(), -np.inf, upper),
                 options={"time_limit": time_limit})
    if first.x is None:
        raise RuntimeError(f"No feasible allocation: {first.message}")
    priority = round(values @ first.x)
    if not first.success:
        chosen = first.x
        status = "time_limit_priority"
    else:
        # For every group, low <= count <= high. Minimize high-low at fixed optimal priority.
        b = lil_matrix((2 * len(groups), n + 2))
        for g_index, group in enumerate(group_names):
            for col, (i, _) in enumerate(options):
                if requests[i]["group"] == group:
                    b[2 * g_index, col] = 1
                    b[2 * g_index + 1, col] = -1
            b[2 * g_index, n + 1] = -1
            b[2 * g_index + 1, n] = 1
        objective = np.zeros(n + 2)
        objective[n] = -1
        objective[n + 1] = 1
        second = milp(objective, integrality=integral, bounds=bounds,
                      constraints=[LinearConstraint(a.tocsr(), -np.inf, upper),
                                   LinearConstraint(values.reshape(1, -1), priority, priority),
                                   LinearConstraint(b.tocsr(), -np.inf, 0)],
                      options={"time_limit": time_limit})
        chosen = second.x if second.x is not None else first.x
        status = "optimal" if second.success else "time_limit_fairness"
    selected = [(i, slot) for (i, slot), x in zip(options, chosen[:n]) if x > 0.5]
    ids = {i for i, _ in selected}
    return {"total_value": sum(requests[i]["value"] for i in ids),
            "group_counts": {g: sum(requests[i]["group"] == g for i in ids) for g in groups},
            "allocations": [{"request": requests[i]["id"], "group": requests[i]["group"], "slot": slot} for i, slot in selected],
            "rejected": [r["id"] for i, r in enumerate(requests) if i not in ids], "status": status}
