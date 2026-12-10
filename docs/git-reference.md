# Git reference sheet

Everything you need for the workshop. Run commands in the terminal inside the project folder.

## The loop: branch, change, commit, push, pull request

```bash
git switch main && git pull                 # start from the latest main
git switch -c ex1/agent-charter             # new branch: exercise/short-description
# ... edit files ...
git status                                  # what changed?
git diff                                    # exactly what changed, line by line
git add docs/agent-charter.md               # stage the files you mean to commit
git commit -m "Add agent charter for order-risk story (#1)"
git push -u origin ex1/agent-charter        # first push of a new branch
```

Then open the pull request on GitHub: the repository page shows a **Compare & pull request**
button after a push. Write `Closes #1` in the description to link the issue.

## Good commit messages

- Say what changed and why, in the imperative: "Flag missing inventory as a data gap (#4)".
- One logical change per commit. Reference the issue number.
- Bad: "fix", "updates", "wip".

## Reviewing

- On the pull request, open **Files changed**. Click a line to comment on it.
- **Approve** only if you can explain every changed line. Otherwise **Request changes**.
- The author answers every comment, with a change or a reason.

## Merging

- Merge only when checks are green and a reviewer other than the author approved.
- After merging: `git switch main && git pull`.

## Getting unstuck

| Situation | Command |
|---|---|
| I am on the wrong branch, nothing committed | `git stash`, `git switch right-branch`, `git stash pop` |
| Undo changes to one file (not committed) | `git restore path/to/file` |
| See recent history | `git log --oneline -10` |
| Someone else pushed first | `git pull --rebase`, then push again |
| `git push` asks who you are | `git config --global user.name "Your Name"` and `user.email` |

Never commit `.env`, passwords or tokens. `uv run python scripts/secret_scan.py` checks.
