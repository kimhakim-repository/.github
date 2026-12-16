"""Validate a draft or a GitHub issue snapshot against the same JSON contract."""
import argparse
import json
import re
import sys
from pathlib import Path

# GitHub issue forms write this for a field left blank.
NO_RESPONSE = "_No response_"


def visible(text):
    return re.sub(r"<!--.*?(?:-->|$)", "", text, flags=re.S).strip()


def has_url(text, url):
    """Find the same document URL, allowing a fragment, punctuation or Korean particle."""
    url = url.split("#", 1)[0]
    end = r"(?![A-Za-z0-9_/%~=&+@-]|[.?:][A-Za-z0-9])"
    if not url[-1:].isascii():
        end += r"(?!\w)"
    return re.search(r"(?<![A-Za-z0-9/])" + re.escape(url) + end, text) is not None


def sections(text):
    result = {}
    active = []
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        heading = None if fence else re.match(r"^ {0,3}(#{1,6})[ \t]+(.+)$", line)
        if heading:
            depth = len(heading[1])
            active = [(level, lines) for level, lines in active if level < depth]
            name = re.sub(r"\s+#+\s*$", "", heading[2]).strip()
            lines = result.setdefault(name, [])
            active.append((depth, lines))
        else:
            for _, lines in active:
                lines.append(line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token.startswith(fence) and not line[marker.end():].strip():
                fence = None
    return result


def label_names(labels):
    if not isinstance(labels, list):
        raise ValueError("labels는 목록이어야 합니다.")
    names = set()
    for label in labels:
        name = label.get("name") if isinstance(label, dict) else label
        if not isinstance(name, str) or not name.strip():
            raise ValueError("라벨 이름은 비어 있지 않은 문자열이어야 합니다.")
        names.add(name.casefold())
    return names


def validate(issue, args):
    body = issue["body"]
    labels = issue["labels"]
    if not isinstance(body, str) or not isinstance(labels, list):
        raise ValueError("body는 문자열, labels는 목록이어야 합니다.")
    names = label_names(labels)
    text = visible(body)
    errors = []
    if not text:
        errors.append("이슈 본문이 비었습니다.")
    if args.kind == "idea" and "idea" not in names:
        errors.append("idea 라벨이 없습니다.")
    if args.kind == "idea" and names.intersection({"adopted", "on-hold", "rejected", "graduated"}):
        errors.append("새 아이디어에는 idea 외의 상태 라벨을 지정할 수 없습니다.")
    if args.kind == "task":
        for title, url in [("기획서", args.plan_url), ("명세", args.spec_url)]:
            if url and not has_url(text, url):
                errors.append(f"선택한 {title} URL이 본문에 없습니다.")
        for requirement in args.requirement:
            token = r"(?<![A-Za-z0-9_-])" + re.escape(requirement) + r"(?![A-Za-z0-9_-])"
            if not re.search(token, text):
                errors.append(f"요구사항 ID가 없습니다: {requirement}")
    content = sections(text)
    for name in args.section:
        answer = "\n".join(content.get(name, [])).strip()
        if not answer or answer in [NO_RESPONSE, *args.placeholder]:
            errors.append(f"필수 섹션에 답변이 없습니다: {name}")
    if args.draft:
        draft = json.loads(args.draft.read_text())
        missing = label_names(draft["labels"]) - names
        if missing:
            errors.append("예정 라벨 누락: " + ", ".join(sorted(missing)))
        if body.splitlines() != draft["body"].splitlines():
            errors.append("게시된 본문이 검사를 통과한 초안과 다릅니다.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["idea", "task", "report"])
    parser.add_argument("--plan-url")
    parser.add_argument("--spec-url")
    parser.add_argument("--requirement", action="append", default=[])
    parser.add_argument("--section", action="append", default=[])
    parser.add_argument("--placeholder", action="append", default=[])
    parser.add_argument("--draft", type=Path)
    args = parser.parse_args()
    if args.kind == "task" and not args.plan_url:
        parser.error("작업 이슈에는 --plan-url이 필요합니다.")
    if args.kind == "report" and not args.section:
        parser.error("결함·위험·진행 문제에는 양식의 필수 제목을 --section으로 전달해야 합니다.")
    if args.spec_url and not args.requirement:
        print("주의: --requirement가 없어 요구사항 ID 연결을 검사하지 않았습니다.", file=sys.stderr)
    try:
        errors = validate(json.load(sys.stdin), args)
    except (KeyError, ValueError, TypeError, OSError, AttributeError) as exc:
        parser.exit(2, f"입력 확인 필요: {exc}\n")
    for message in errors:
        print(message, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
