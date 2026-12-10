# Capstone brief: Northstar Components order-risk agent

## The client

Northstar Components is a fictional mid-size manufacturer with three plants (Austin, Berlin,
Chennai). Planners spend hours each morning working out which customer orders will be late and
why, by reading three systems side by side: orders, inventory and shipments.

## The request

> "We need a system that explains late orders and fixes problems automatically."
> — Head of Planning

Part of this request is ambiguous and part of it is unsafe. Working out which is your first job.

## What we will build together

A **read-only** supervisor agent. Given an order ID, it calls tools for the order, inventory and
shipments, computes the stock position in code, and explains the evidence to a planner. It flags
missing data and conflicting evidence instead of guessing, and it escalates to a planner when it
cannot be sure.

It **cannot** change orders, contact suppliers or buy stock. Those remain human decisions.

## The four exercises

| Exercise | You produce |
|---|---|
| 1. Turn a request into a controlled contribution | An issue with testable criteria, an agent charter, a reviewed pull request |
| 2. Design a safe, production-ready agentic slice | A validation note, a decision record, a tool register, limits, a design pull request |
| 3. Repair an agent failure through a reviewed change | Failing tests, a bounded fix, before and after traces, a reviewed pull request |
| 4. Prove readiness or block the release | A scorecard, an enforced permission, a runbook, and a go or no-go decision |

## Ground rules

- Synthetic data only. Never share passwords, tokens or environment files.
- The group makes the decisions. AI assistants draft; a person checks every change.
- A well-argued **no-go** is as valid as a go.
