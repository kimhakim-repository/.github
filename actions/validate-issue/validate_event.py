"""Validate GitHub issue payloads without granting write access to the workflow."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from validate_issue import visible

IDEA_STATES = {"idea", "adopted", "on-hold", "rejected", "graduated"}


def fail(message):
    print(message, file=sys.stderr)
    return 1


def link_args(body):
    links = {
        url.rstrip(".,").split("#", 1)[0]
        for url in re.findall(r'https?://[^\s<>\[\]()"]+', body)
    }
    args = []
    for kind in ("plan", "spec"):
        allowed = os.environ[f"ISSUE_CHECK_{kind.upper()}_URLS"].split()
        if not allowed:
            raise ValueError(f"{kind}-urls are required in task mode")
        selected = next((url for url in allowed if url in links), allowed[0])
        args.extend((f"--{kind}-url", selected))
    return args


def validate(issue):
    mode = os.environ.get("ISSUE_CHECK_MODE", "standard")
    if mode not in {"standard", "idea", "task"}:
        return fail("Unsupported issue validation mode.")
    body = issue.get("body") or ""
    content = visible(body)
    labels = {label["name"].casefold() for label in issue["labels"]}
    states = labels & IDEA_STATES
    if mode == "idea" and not states:
        mode = "standard"

    if not (issue.get("title") or "").strip():
        return fail("이슈 제목이 비었습니다.")
    if not re.sub(r"(?m)^ {0,3}#{1,6}[ \t]+.*$", "", content).strip():
        return fail("이슈 본문에 내용을 입력하세요.")
    if mode == "standard":
        print("이슈 제목과 본문 검사 통과")
        return 0

    command = [sys.executable, str(Path(__file__).with_name("validate_issue.py")), mode]
    errors = []
    if mode == "idea":
        if len(states) != 1:
            return fail("아이디어 상태 라벨은 하나만 지정해야 합니다.")
        labels = (labels - states) | {"idea"}
        command.extend(("--placeholder", "_No response_"))
        for section in os.environ.get("ISSUE_CHECK_SECTIONS", "").splitlines():
            if section.strip():
                command.extend(("--section", section.strip()))
    else:
        command.extend(link_args(content))
        allowed_ids = set(os.environ["ISSUE_CHECK_REQUIREMENTS"].split())
        if not allowed_ids:
            raise ValueError("requirement-ids are required in task mode")
        ids = set(re.findall(r"(?<![A-Za-z0-9_-])F-[0-9]+(?![A-Za-z0-9_-])", content))
        if not ids:
            errors.append("명세에 있는 요구사항 ID를 하나 이상 포함해야 합니다.")
        for unknown in sorted(ids - allowed_ids):
            errors.append(f"명세에 없는 요구사항 ID: {unknown}")
        for known in sorted(ids & allowed_ids):
            command.extend(("--requirement", known))

    result = subprocess.run(
        command, input=json.dumps({"body": body, "labels": sorted(labels)}), text=True,
    )
    for message in errors:
        fail(message)
    return int(bool(result.returncode or errors))


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    sys.exit(validate(event["issue"]))
