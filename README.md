# CryoLab Resource Exchange

A transparent allocator for scarce cryostat time. Requests have a group, scientific priority and available slots. A slot goes to at most one request, and each group has an allocation cap. The exact solver maximizes total priority, then minimizes the difference between group allocation counts when priorities tie.

```bash
python3 allocate.py example.json
python3 -m pip install -r requirements.txt
python3 -c 'import json; from milp import solve_milp; print(solve_milp(json.load(open("example.json"))))'
python3 -m unittest discover -s tests
```

The sample and priorities are synthetic. This is a policy prototype, not an automatic decision-maker for an actual lab. Priority-first scoring can still produce unequal outcomes: publish group counts and rejected requests so users can review that consequence. The exact search is capped at 15 requests; `milp.py` solves larger instances in two stages, first maximizing value and then minimizing the group count difference without reducing optimal value. It reports when either stage hits its time limit.

Next milestone: experiment with lexicographic fairness-first and weighted fairness policies, build a QUBO encoding for the same rules, and compare against this exact oracle. Report constraint violations, runtime and objective separately.

Collaboration: Athulya can research allocation policy and explain tradeoffs in a dashboard; Athul can verify scientific constraints and optimization models. Credit actual contributions.

License: MIT (see LICENSE).
