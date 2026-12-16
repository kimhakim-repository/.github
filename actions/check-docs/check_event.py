"""Run the document check for the pull request in a GitHub Actions event. Read-only."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    pull = event.get("pull_request")
    if not pull:
        print("pull_request 이벤트에서만 실행할 수 있습니다.", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as temp:
        body = Path(temp) / "body.md"
        body.write_text(pull.get("body") or "", encoding="utf-8")
        return subprocess.run([
            sys.executable, str(Path(__file__).with_name("check_docs.py")), os.environ["GITHUB_WORKSPACE"],
            "--base", pull["base"]["sha"], "--pr-body", str(body)]).returncode


if __name__ == "__main__":
    sys.exit(main())
