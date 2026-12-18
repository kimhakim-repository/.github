# 조직 공용 문서 검사

PR에서 프로젝트 문서가 빠지거나 뒤처졌는지 확인합니다. 저장소의 파일을 바꾸지 않습니다.

- `docs/README.md`의 문서 적용표에 빠진 항목이나 생략 사유가 없는 항목
- 채우지 않은 양식과 템플릿 문구, 저장소 안에 없는 파일로 연결된 링크
- 명세서에는 있지만 추적표에 없는 요구사항, 상태에 맞지 않는 빈칸, 없는 시나리오 ID
- 다른 파일만 바꾸고 문서를 고치지 않은 PR. 고칠 문서가 없으면 PR 본문에 `문서 변경 없음: 이유`를 적습니다.

`templates` 폴더 안의 Markdown 파일은 다른 곳에 복사해 쓰는 빈 양식으로 보고 양식 문구와 링크를 검사하지 않습니다.

외부 URL과 내용의 정확성은 검사하지 않으므로 리뷰에서 확인합니다. 명세서가 저장소 밖에 있으면 요구사항 연결을 확인할 수 없어 실패합니다.

## 적용 방법

문서 적용표를 만든 저장소의 `.github/workflows/document-check.yml`에 추가합니다. `COMMIT_SHA`는 이 저장소 `main`의 커밋으로 바꿉니다.

```yaml
name: Document check

on:
  pull_request:
    types: [opened, synchronize, reopened, edited]

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: kimhakim-repository/.github/actions/check-docs@COMMIT_SHA
```
