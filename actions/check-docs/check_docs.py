"""Check a development repository's documents against its document table. Read-only."""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

INDEX = "docs/README.md"
DOCS = ("기획서", "명세서", "설계서", "결정 기록", "테스트 시나리오", "요구사항 추적표", "운영 문서", "변경 기록")
TEMPLATE_DIR = "templates"
TRACE = ("요구사항", "상태", "설계", "이슈·PR", "테스트", "실측")
NEEDED = {"예정": (), "구현": TRACE[2:5], "완료": TRACE[2:]}
# Sentences that older copies of project-template ship with.
TEMPLATE_TEXT = (
    "의 기획서 링크)", "의 아이디어 이슈 링크)", "의 명세서 링크)",
    "프로젝트가 해결하려는 문제와 이번 버전의 범위를 적습니다.",
    "코드가 추가되면 실제 디렉터리, 각 구성 요소가 하는 일과 서로 의존하는 방향을 적습니다.",
    "# 프로젝트 이름 변경 기록", "https://github.com/ORG/REPO/",
)
REQUIREMENT = r"(?:NF|F)-\d+"
SCENARIO = r"(?:T|M)-\d+"
LINK = re.compile(r"\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)")
NO_CHANGE = re.compile(r"^\s*(?:[-*]\s+)?문서 변경 없음\s*:\s*\S", re.M)


def blank(match):
    return "\n" * match[0].count("\n")


def prose(text):
    """Drop comments and code while keeping line numbers."""
    text = re.sub(r"^ {0,3}(`{3,}|~{3,}).*?(?:^ {0,3}\1[`~]*\s*$|\Z)", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?(?:-->|\Z)", blank, text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def visible(text):
    return re.sub(r"<!--.*?(?:-->|\Z)", blank, text, flags=re.S)


def table(text, first):
    """Read rows of every table whose first header cell matches."""
    rows, header = [], None
    for line in visible(text).splitlines():
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip())[1:]]
        if cells and not cells[-1]:
            cells.pop()
        if header is None:
            header = cells
        elif header[0] == first and not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            rows.append(dict(zip(header, cells + [""] * (len(header) - len(cells)))))
    return rows


def filled(cell):
    """A dash is blank; '해당 없음' needs a reason."""
    if re.fullmatch(r"[-–—\s]*", cell):
        return False
    return not re.fullmatch(r"해당 없음\s*:?\s*", cell)


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Git 조회 실패: {result.stderr.strip()}")
    return result.stdout


def files(root):
    names = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    return sorted(name for name in names if name and (root / name).is_file())


def target(root, page, link):
    """Return the local path of a link, or None for external links and anchors."""
    link = link.strip("<>")
    if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//|#", link):
        return None
    name = unquote(re.split(r"[?#]", link)[0])
    return root / name.lstrip("/") if name.startswith("/") else (root / page).parent / name


def check_pages(root, names):
    errors = []
    for name in names:
        # Blank forms kept for copying elsewhere are unfinished on purpose.
        if not name.lower().endswith(".md") or TEMPLATE_DIR in Path(name).parts[:-1]:
            continue
        raw = (root / name).read_text(encoding="utf-8")
        text = prose(raw)
        for number, line in enumerate(text.splitlines(), 1):
            if "{{" in line:
                errors.append(f"{name}:{number}: 채우지 않은 양식 항목이 있습니다.")
            for link in LINK.findall(line):
                path = target(root, name, link)
                if path is not None and not path.exists():
                    errors.append(f"{name}:{number}: 연결된 파일이 없습니다: {link}")
        for phrase in TEMPLATE_TEXT:
            if phrase in raw:
                errors.append(f"{name}: 템플릿 문구가 남아 있습니다: {phrase}")
    return errors


def check_index(root):
    """Return errors and the location of each document in use."""
    errors, places = [], {}
    if not (root / INDEX).is_file():
        return [f"문서 적용표가 없습니다: {INDEX}"], places
    rows = table((root / INDEX).read_text(encoding="utf-8"), "문서")
    names = [row["문서"] for row in rows]
    for name in DOCS:
        if names.count(name) != 1:
            errors.append(f"문서 적용표에 {name} 항목이 {names.count(name)}개입니다. 1개여야 합니다.")
    for row in rows:
        name, use, note = row["문서"], row.get("적용", ""), row.get("위치 또는 생략 사유", "")
        if use == "생략":
            if not filled(note):
                errors.append(f"문서 적용표: {name}의 생략 사유가 없습니다.")
        elif use == "작성":
            link = LINK.search(note)
            if link:
                places[name] = link[1]
            else:
                errors.append(f"문서 적용표: {name}의 위치 링크가 없습니다.")
        else:
            errors.append(f"문서 적용표: {name}의 적용 값은 작성 또는 생략이어야 합니다: {use or '빈칸'}")
    if "명세서" in places and "요구사항 추적표" not in places:
        errors.append("명세서를 쓰면 요구사항 추적표도 작성해야 합니다.")
    return errors, places


def check_trace(root, places):
    """Return errors and checks that could not be completed."""
    if "명세서" not in places or "요구사항 추적표" not in places:
        return [], []
    texts = {}
    for name in ("명세서", "요구사항 추적표", "테스트 시나리오"):
        if name in places:
            path = target(root, INDEX, places[name])
            if path is None:
                return [], [f"{name}가 이 저장소 밖에 있어 요구사항 연결을 검사하지 못했습니다: {places[name]}"]
            if not path.is_file():
                return [], []  # Already reported as a broken link.
            texts[name] = path.read_text(encoding="utf-8")
    errors = []
    # The change history may mention retired IDs, so read only definitions.
    defined = re.findall(rf"^(?:#{{2,6}}\s+|\s*[-*]\s+\*\*)({REQUIREMENT})\b", prose(texts["명세서"]), re.M)
    if not defined:
        errors.append("명세서에서 요구사항 ID(F-01, NF-01)를 찾지 못했습니다.")
    for name in sorted({name for name in defined if defined.count(name) > 1}):
        errors.append(f"명세서에 같은 요구사항 ID가 여러 번 정의됐습니다: {name}")
    scenarios = None
    if "테스트 시나리오" in texts:
        scenarios = set(re.findall(rf"^\s*\|\s*({SCENARIO})\s*\|", visible(texts["테스트 시나리오"]), re.M))
    rows = table(texts["요구사항 추적표"], "요구사항")
    ids = [(re.match(REQUIREMENT, row["요구사항"]) or [row["요구사항"]])[0] for row in rows]
    for name in sorted(set(defined) - set(ids)):
        errors.append(f"추적표에 요구사항이 없습니다: {name}")
    for name in sorted(set(ids) - set(defined)):
        errors.append(f"추적표의 요구사항이 명세서에 없습니다: {name or '빈칸'}")
    for name in sorted({name for name in ids if ids.count(name) > 1}):
        errors.append(f"추적표에 같은 요구사항이 여러 줄입니다: {name}")
    for name, row in zip(ids, rows):
        state = row.get("상태", "")
        if state not in NEEDED:
            errors.append(f"추적표 {name}: 상태는 예정, 구현, 완료 중 하나여야 합니다: {state or '빈칸'}")
            continue
        for column in NEEDED[state]:
            if not filled(row.get(column, "")):
                errors.append(f"추적표 {name}: {state} 상태인데 {column} 칸이 비었습니다.")
        for scenario in re.findall(rf"\b{SCENARIO}\b", row.get("테스트", "")):
            if scenarios is not None and scenario not in scenarios:
                errors.append(f"추적표 {name}: 테스트 시나리오에 없는 ID입니다: {scenario}")
    return errors, []


def check_change(root, base, pr_body):
    """Require a document change, or a stated reason, when other files change."""
    start = git(root, "merge-base", base, "HEAD").strip()
    changed = set(git(root, "diff", "--name-only", "-z", start).split("\0"))
    changed |= set(git(root, "ls-files", "-z", "--others", "--exclude-standard").split("\0"))
    changed.discard("")
    documents = {name for name in changed if name.lower().endswith(".md") or name.startswith("docs/")}
    if not changed - documents or documents:
        return []
    body = visible(pr_body.read_text(encoding="utf-8")) if pr_body else ""
    if NO_CHANGE.search(body):
        return []
    return ["문서를 고치지 않았습니다. 관련 문서를 고치거나 PR 본문에 '문서 변경 없음: 이유'를 적으세요."]


def check(root, base=None, pr_body=None):
    names = files(root)
    errors, places = check_index(root)
    errors += check_pages(root, names)
    trace_errors, unknown = check_trace(root, places)
    errors += trace_errors
    if base:
        errors += check_change(root, base, pr_body)
    return errors, unknown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path("."), help="개발 저장소 경로")
    parser.add_argument("--base", help="문서 변경 여부를 비교할 기준 브랜치나 커밋")
    parser.add_argument("--pr-body", type=Path, help="'문서 변경 없음: 이유'를 확인할 PR 본문 파일")
    args = parser.parse_args()
    if args.pr_body and not args.base:
        parser.error("--pr-body는 --base와 함께 사용합니다.")
    try:
        root = Path(git(args.root, "rev-parse", "--show-toplevel").strip())
        errors, unknown = check(root, args.base, args.pr_body)
    except (RuntimeError, OSError, ValueError) as exc:
        print(f"문서 검사 불가: {exc}", file=sys.stderr)
        return 2
    for message in errors:
        print(message, file=sys.stderr)
    for message in unknown:
        print(f"확인 불가: {message}", file=sys.stderr)
    if not errors and not unknown:
        print("문서 검사 통과")
    return 2 if unknown else int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
