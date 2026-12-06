"""PreToolUse guard. Exit code 2 blocks the tool call (per Factory hooks docs).

First run: it logs every payload to out/hook.log so you can learn the real
field names (VERIFY: payload shape). Adjust extract_paths() if needed.
"""
import json
import os
import re
import sys

PROTECTED = (".github", ".gitlab-ci.yml", ".harness", ".factory", "ci", "tests")
WRITE_HINT = re.compile(
    r"tools\.(Edit|Create|Write|ApplyPatch)|\b(rm|del|mv|move|sed -i|Set-Content|Out-File|Remove-Item|git checkout|git restore)\b|>>?\s*\S",
    re.I,
)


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
    read_only = payload.get("tool_name") in ("Read", "LS", "Grep", "Glob")
    for p in ([] if read_only else extract_paths(payload)):
        if is_protected(p):
            print(f"guard: edit to protected path blocked: {p}", file=sys.stderr)
            return 2
    # Script/Execute tools carry paths inside text. Heuristic: a protected path
    # plus a write-like verb in the same text. Reads (e.g. `pytest tests/`) pass.
    ti = payload.get("tool_input") or {}
    text = " ".join(str(ti.get(k, "")) for k in ("script", "command"))
    if text.strip():
        norm = text.replace("\\", "/")
        hit = next((p for p in PROTECTED if re.search(rf"(^|[\s'\"/]){re.escape(p)}(/|\b)", norm)), None)
        if hit and WRITE_HINT.search(norm):
            print(f"guard: write-like command touching protected path blocked: {hit}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
