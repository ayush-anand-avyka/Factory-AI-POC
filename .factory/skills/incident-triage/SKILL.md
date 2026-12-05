---
name: incident-triage
description: Use when given an incident JSON or bug report to reproduce, find root cause, and propose a minimal fix with a regression check.
---

# Incident triage

1. Read the incident. Reproduce with the smallest command (usually `python -m pytest -q`).
2. Find the root cause in production code; quote the offending line.
3. Make the smallest fix. Do not modify tests.
4. Re-run tests and lint. Report: root cause, files changed, test output summary.
