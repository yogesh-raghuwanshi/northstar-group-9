# Northstar order-risk agent

A planner at Northstar Components (a fictional manufacturer) needs a clear, evidence-backed
explanation of why a customer order is at risk. This project is a small supervisor agent that
calls tools for orders, inventory and shipments, then explains what it found.

**The solution is read-only.** It cannot change orders, contact suppliers or buy stock.
All data is synthetic. No real customer, supplier or credential is used anywhere.

## Run it

```bash
uv run python -m northstar_agent ORD-2001          # investigate one order
uv run python -m northstar_agent.trace             # read the trace of the last run
uv run python scripts/check.py                     # tests, lint and secret scan (same as CI)
uv run northstar-kit guide                         # the exercise cards
```

No model key is needed. A repeatable stand-in model (`northstar_agent/standin_model.py`)
chooses tools and writes the explanation, so every run gives the same answer.

## How it works

```
order ID -> supervisor -> model picks a tool -> tool reads data/ -> trace step
                 ^                                                    |
                 +---------------------- repeat ----------------------+
          -> answer.py computes the numbers (calc.py) -> model writes the explanation
```

| File | What it does |
|---|---|
| `northstar_agent/supervisor.py` | The loop. Enforces step, time and cost limits; a run that hits a limit stops and escalates. |
| `northstar_agent/tools.py` | Every tool with its contract, permission level, owner, timeout and retries. |
| `northstar_agent/answer.py` | Builds the answer contract from the evidence. |
| `northstar_agent/calc.py` | Arithmetic. Code computes; the model only explains. |
| `northstar_agent/standin_model.py` | The stand-in model and its system prompt. |
| `northstar_agent/trace.py` | Writes `traces/<run>.jsonl` and prints a readable view. |
| `data/` | Synthetic orders, inventory, shipments and suppliers. See `docs/data-dictionary.md`. |
| `tests/` | Baseline tests. CI runs them on every pull request. |

## Answer contract

Input: an order ID. Output: `status` (at_risk, on_track, unknown, not_found, escalated),
`available`, `shortage`, `evidence_ids`, `data_gaps`, `conflicts`, `escalate`, `explanation`,
the tools called, and the run's steps, latency and cost.

## Working agreement

- Every change goes through a branch, a pull request and a review. Nobody pushes to `main`.
- Every pull request links an issue and passes `scripts/check.py`.
- Supplied material from the facilitators is committed as `SUPPLIED: ...` and listed in
  `SUPPORT-LOG.md`, so it stays separate from the group's own work.
- Each person records their own links in `CONTRIBUTIONS.md`.
