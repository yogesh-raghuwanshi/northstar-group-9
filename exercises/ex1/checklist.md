# Exercise 1 checklist

Tick each box as you go. The evidence recorder keeps this file up to date on the branch.

## Minutes 0–5 · Read and agree roles

- [ ] Everyone has read `client-message.md` and the project `README.md`
- [ ] Ambiguity we found:
- [ ] Unsafe assumption we found:
- [ ] Roles: driver ____ · test author ____ · reviewer ____ · risk challenger ____ · evidence recorder ____

## Minutes 5–15 · Issue

- [ ] New issue from the template **User story with agent charter**
- [ ] Three acceptance criteria a tester can answer yes or no
- [ ] Two non-goals
- [ ] One open question, with who can answer it
- [ ] The issue says the system **advises only**

## Minutes 15–25 · Charter on a branch

- [ ] `git switch -c ex1/agent-charter`
- [ ] Cursor drafted `docs/agent-charter.md` from the **issue text only** (prompt below)
- [ ] We read the diff and deleted anything the issue does not support
- [ ] Every tool classified: read-only, approval required, or forbidden
- [ ] Escalation conditions listed

Suggested Cursor prompt:

> Using only the text of this issue (pasted below) and `exercises/ex1/agent-charter-template.md`,
> draft `docs/agent-charter.md`. Do not add tools, data sources or goals that the issue does not
> mention. If something is missing, write "OPEN:" and the question instead of guessing.

## Minutes 25–35 · Commit, push, pull request

- [ ] `git add docs/agent-charter.md` then `git commit -m "Add agent charter (#<issue>)"`
- [ ] `git push -u origin ex1/agent-charter`
- [ ] Pull request opened, description says `Closes #<issue>`
- [ ] Board card moved to **In review**

## Minutes 35–45 · Review

- [ ] A reviewer who is **not the driver** challenged one permission or escalation condition
- [ ] The author replied and revised
- [ ] Checks green, approved, merged

## Minutes 45–50 · Submit

- [ ] Issue link and pull request link posted in the group's submission thread
- [ ] One AI suggestion we rejected, and why
- [ ] Each person added a row to `CONTRIBUTIONS.md`
