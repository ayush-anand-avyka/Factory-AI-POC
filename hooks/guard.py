"""PreToolUse guard. Exit code 2 blocks the tool call (per Factory hooks docs).

First run: it logs every payload to out/hook.log so you can learn the real
field names (VERIFY: payload shape). Adjust extract_paths() if needed.
"""
import json
import os
import sys

PROTECTED = (".github", ".gitlab-ci.yml", ".harness", ".factory", "ci", "tests")


def extract_paths(payload: dict) -> list[str]:
    ti = payload.get("tool_input") or {}
    paths = []
    for key in ("file_path", "path", "filePath"):
        if isinstance(ti.get(key), str):
            paths.append(ti[key])
    return paths


def is_protected(path: str) -> bool:
    norm = path.replace("\\", "/").lstrip("./")
    return any(norm == p or norm.startswith(p + "/") or f"/{p}/" in f"/{norm}" for p in PROTECTED)


def main() -> int:
    raw = sys.stdin.read()
    os.makedirs("out", exist_ok=True)
    with open("out/hook.log", "a", encoding="utf-8") as log:
        log.write(raw.strip() + "\n")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    for p in extract_paths(payload):
        if is_protected(p):
            print(f"guard: edit to protected path blocked: {p}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
