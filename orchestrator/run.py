"""Incident-to-PR orchestrator (local-first).

Usage:  python orchestrator/run.py incidents/INC-001.json [--model MODEL] [--yes]

Flow: worktree -> fixer (droid exec --auto low) -> tests gate (retry) ->
reviewer (read-only) -> diff-size cap -> human approval -> adapter.
All droid flags used here are from docs.factory.com/droid-cli/cli-reference.
"""
import argparse
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_DIFF_LINES = 60
MAX_ATTEMPTS = 2


def sh(cmd: list[str], cwd: Path, check=False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check)


def droid(prompt: str, cwd: Path, auto: str | None, model: str | None) -> str:
    cmd = ["droid", "exec", "-o", "json", "--cwd", str(cwd)]
    if auto:
        cmd += ["--auto", auto]
    if model:
        cmd += ["-m", model]
    cmd.append(prompt)
    p = sh(cmd, cwd)
    return p.stdout


def tests_pass(wt: Path) -> tuple[bool, str]:
    p = sh([sys.executable, "-m", "pytest", "-q"], wt)
    return p.returncode == 0, (p.stdout + p.stderr)[-3000:]


def diff_stat(wt: Path) -> tuple[int, str]:
    d = sh(["git", "diff", "--numstat"], wt).stdout
    n = sum(int(a) + int(b) for a, b, _ in (l.split("\t") for l in d.splitlines()) if a.isdigit() and b.isdigit())
    return n, sh(["git", "diff"], wt).stdout


def adapter(name: str, branch: str, wt: Path, incident: dict) -> None:
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    patch = out / f"{incident['id']}.patch"
    patch.write_text(sh(["git", "diff"], wt).stdout, encoding="utf-8")
    print(f"[adapter:{name}] patch saved to {patch}")
    # Real adapters are deliberately not implemented yet. Next steps:
    #   github: git push + `gh pr create`   gitlab: `glab mr create`
    #   harness: POST to a pipeline webhook trigger


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("incident")
    ap.add_argument("--model")
    ap.add_argument("--yes", action="store_true", help="skip human approval (CI dry runs only)")
    ap.add_argument("--adapter", default="local")
    a = ap.parse_args()

    incident = json.loads(Path(a.incident).read_text(encoding="utf-8"))
    iid = incident["id"]
    branch = f"fix/{iid}"
    wt = ROOT.parent / "worktrees" / iid
    t0 = time.time()
    metrics = {"incident": iid, "model": a.model or "default", "attempts": 0,
               "tests_green": False, "reviewer_ok": False, "diff_lines": 0,
               "approved": False}

    if wt.exists():
        sh(["git", "worktree", "remove", "--force", str(wt)], ROOT)
    sh(["git", "branch", "-D", branch], ROOT)
    sh(["git", "worktree", "add", "-b", branch, str(wt)], ROOT, check=True)

    prompt = (f"Use the incident-triage skill.\nIncident:\n{json.dumps(incident, indent=2)}\n"
              "Fix the root cause in app/. Do not edit tests.")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        metrics["attempts"] = attempt
        droid(prompt, wt, "low", a.model)
        ok, log = tests_pass(wt)
        if ok:
            metrics["tests_green"] = True
            break
        prompt = f"Tests still fail. Fix production code only.\n{log}"

    lines, diff = diff_stat(wt)
    metrics["diff_lines"] = lines
    if not metrics["tests_green"] or lines == 0 or lines > MAX_DIFF_LINES:
        print("GATE FAILED: tests_green/diff size", metrics)
        write_metrics(metrics, t0)
        return 1

    review = droid("Review this diff for correctness, test weakening, and scope creep. "
                   "Reply with first line APPROVE or REJECT, then reasons.\n\n" + diff,
                   wt, None, a.model)
    metrics["reviewer_ok"] = "APPROVE" in review.upper() and "REJECT" not in review.upper()
    print("--- DIFF ---\n" + diff + "\n--- REVIEW ---\n" + review[:1500])

    if metrics["reviewer_ok"]:
        metrics["approved"] = a.yes or input("Approve and hand to adapter? [y/N] ").lower() == "y"
        if metrics["approved"]:
            adapter(a.adapter, branch, wt, incident)
    write_metrics(metrics, t0)
    return 0


def write_metrics(m: dict, t0: float) -> None:
    m["seconds"] = round(time.time() - t0, 1)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    f = out / "eval.csv"
    new = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(m))
        if new:
            w.writeheader()
        w.writerow(m)
    print("metrics:", m)


if __name__ == "__main__":
    sys.exit(main())
