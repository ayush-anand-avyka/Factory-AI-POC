# POC: Incident-to-PR with Factory Droid

See ../GUIDE.md section 5 for the architecture.

```powershell
git init; git add -A; git commit -m "baseline: seeded bug"   # worktrees need a commit
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q                      # fails on purpose
droid rules check                        # validate permissionRules
python orchestrator/run.py incidents/INC-001.json
type out\eval.csv; type out\hook.log
```

Add INC-002..005 (new seeded bugs + tests) to build the eval set. Compare `--model` values.
The orchestrator creates worktrees at ../worktrees/<id>; delete with `git worktree remove --force`.
