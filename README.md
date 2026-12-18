# 조직 공통 커뮤니티 파일

이 저장소의 기본 지침과 양식은 GitHub가 자체 파일이 없는 조직 저장소에 표시합니다.

| 파일 | 용도 |
| --- | --- |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 기여 절차 |
| [CHANGELOG.md](CHANGELOG.md) | 이 저장소의 지침·양식·공용 검사 변경 기록 |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | 커뮤니티 행동 기준 |
| [ACCESSIBILITY.md](ACCESSIBILITY.md) | 접근성 안내와 제보 |
| [SECURITY.md](SECURITY.md) | 비공개 취약점 신고 안내 |
| [SUPPORT.md](SUPPORT.md) | 도움과 질문 경로 |
| [이슈 분류와 처리 지침](docs/issue-policy.md) | 결함·위험·진행 문제의 선택 기준, 결함 등급, 처리와 종료 절차 |
| [공용 문서 검사](docs/document-validation.md) | PR에서 프로젝트 문서의 누락을 확인하는 검사 |
| [이슈 작성 양식](.github/ISSUE_TEMPLATE/) | 결함·위험·진행 문제 등록 양식과 선택 화면 설정 |
| [PR 작성 양식](.github/pull_request_template.md) | 변경 설명, 검증 방법, 문서와 점검 기록 |
| [일반 토론 양식](.github/DISCUSSION_TEMPLATE/general.yml) | General 범주가 있는 저장소의 토론 양식 |
| [비공개 취약점 신고 양식](.github/VULNERABILITY_REPORT.yml) | 비공개 신고 기능을 사용하는 저장소의 입력 양식 |
| [FUNDING.yml](.github/FUNDING.yml) | 후원 설정용 파일. 등록된 후원 채널 없음 |

저장소별 지침이나 양식이 있으면 해당 설정이 우선합니다. 자체 이슈 양식이나 이슈 양식 설정을 둔 저장소는 중앙 이슈 양식을 상속하지 않습니다.

[GitHub 공식 가이드](https://docs.github.com/ko/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)

## 병합된 feature 브랜치 자동 정리

자동 정리를 적용할 저장소의 `.github/workflows/`에 아래 호출 워크플로를 추가합니다. 조직의 저장소는 [공통 기여 지침](CONTRIBUTING.md#브랜치-전략)에 따라 `develop`을 통합 브랜치로 사용합니다.

```yaml
name: Clean up merged feature branches
on:
  pull_request_target:
    types: [closed]
    branches: [develop, main]
jobs:
  cleanup:
    permissions:
      contents: write
      pull-requests: read
    uses: kimhakim-repository/.github/.github/workflows/cleanup-merged-feature.yml@main
    with:
      base-branch: develop main
```

`base-branch`에는 정리할 PR의 대상 브랜치를 공백으로 구분해 적고, `branches`에도 같은 브랜치를 적습니다. `main`을 함께 적으면 [운영 중 긴급 수정](CONTRIBUTING.md#운영-중-긴급-수정)처럼 `main`으로 병합한 `feature/*` 브랜치도 정리합니다. `develop` → `main` 반영 PR은 소스가 `feature/*`가 아니므로 건너뜁니다. 공개 저장소에서는 GitHub가 `pull_request_target`을 기본으로 막으므로 `pull_request_target` 대신 `pull_request`를 씁니다. 공개 저장소인 이 저장소도 그렇게 설정해 자기 브랜치를 정리합니다([cleanup-branches.yml](.github/workflows/cleanup-branches.yml)).

공통 워크플로는 같은 저장소의 `feature/*` PR이 지정한 브랜치에 병합된 경우에만 실행합니다. 다른 열린 PR이 해당 브랜치를 사용하거나 병합 당시와 최종 커밋이 다르면 삭제를 건너뜁니다. 장기 운영 브랜치를 소스로 사용하는 PR이 있다면 저장소의 **Automatically delete head branches**를 꺼 둡니다. 호출 저장소에서 GitHub Actions 및 이 재사용 워크플로 사용이 허용돼 있어야 합니다. 공통 저장소가 비공개라면 저장소 관리자가 Actions 접근 범위를 설정해야 합니다.
