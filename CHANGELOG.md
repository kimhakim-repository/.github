# 조직 공통 지침 변경 기록

최근 변경을 위에 기록합니다. 각 항목에 변경 내용, 조직 저장소에 미치는 영향, 관련 PR 링크를 남깁니다.

이 저장소는 버전 번호를 쓰지 않습니다. 배포는 `main`에 반영한 날짜로 묶고, 항목마다 `main` 반영 PR을 연결해 해당 병합 커밋을 찾을 수 있게 합니다. 2026-12-18 이전 항목은 이 파일을 만들 때 `main` 반영 PR과 커밋 이력에서 정리했습니다.

## 다음 버전

- 아직 없습니다.

## 2026-12-18

- **변경 기록**: 이 저장소에도 변경 기록을 두고 README에서 연결합니다. ([#27](https://github.com/kimhakim-repository/.github/pull/27), [#28](https://github.com/kimhakim-repository/.github/pull/28))
- **공용 문서 검사**: `templates` 폴더 안의 Markdown 파일은 다른 곳에 복사해 쓰는 빈 양식으로 보고 양식 문구와 링크를 검사하지 않습니다. 양식을 담은 저장소에도 문서 검사를 연결할 수 있습니다. ([#19](https://github.com/kimhakim-repository/.github/pull/19), [#20](https://github.com/kimhakim-repository/.github/pull/20))
- **병합된 feature 브랜치 자동 정리**: `base-branch`에 대상 브랜치를 공백으로 구분해 여러 개 적을 수 있습니다. `develop main`으로 설정하면 `main`으로 병합한 긴급 수정 브랜치도 정리합니다. 호출 저장소는 설정을 바꿔야 적용됩니다. ([#21](https://github.com/kimhakim-repository/.github/pull/21), [#22](https://github.com/kimhakim-repository/.github/pull/22))
- **이 저장소의 브랜치 정리**: 이 저장소도 병합된 `feature/*` 브랜치를 자동으로 정리합니다. GitHub가 공개 저장소의 `pull_request_target`을 기본으로 막으므로 공개 저장소는 `pull_request` 이벤트로 실행합니다. ([#23](https://github.com/kimhakim-repository/.github/pull/23), [#24](https://github.com/kimhakim-repository/.github/pull/24), [#25](https://github.com/kimhakim-repository/.github/pull/25), [#26](https://github.com/kimhakim-repository/.github/pull/26))

## 2026-12-16

- **공용 문서 검사와 점검 기록**: PR에서 문서 적용표, 남은 양식, 깨진 링크, 추적표, 문서 없이 바뀐 코드를 확인하는 공용 검사와 PR 양식의 점검 기록을 추가했습니다. ([#13](https://github.com/kimhakim-repository/.github/pull/13), [#14](https://github.com/kimhakim-repository/.github/pull/14))
- **develop과 main 운영 규칙**: 운영 반영 조건과 운영 중 긴급 수정 절차를 정했습니다. ([#15](https://github.com/kimhakim-repository/.github/pull/15), [#16](https://github.com/kimhakim-repository/.github/pull/16))
- **이슈 처리 기준**: 결함·위험·진행 문제의 선택 기준, 결함 등급, 처리와 종료 절차, 운영 반영 전 확인을 정하고 이슈 양식을 바꿨습니다. ([#17](https://github.com/kimhakim-repository/.github/pull/17), [#18](https://github.com/kimhakim-repository/.github/pull/18))

## 2026-12-15

- **공용 이슈 검사**: 이슈 생성·수정 때 제목과 본문, 아이디어 상태 라벨, 기획서·명세 링크를 확인하는 공용 검사를 추가했습니다. 모든 프로젝트가 커밋 SHA로 호출합니다. ([#6](https://github.com/kimhakim-repository/.github/pull/6), [#7](https://github.com/kimhakim-repository/.github/pull/7))
- **이슈 양식의 빈 답변 감지**: 양식에서 답하지 않은 항목을 빈 답변으로 판정합니다. ([#9](https://github.com/kimhakim-repository/.github/pull/9), [#10](https://github.com/kimhakim-repository/.github/pull/10))
- **문서 링크 판정 통일**: 공용 이슈 검사기의 기획서·명세 링크 판정을 하나로 맞췄습니다. ([#11](https://github.com/kimhakim-repository/.github/pull/11), [#12](https://github.com/kimhakim-repository/.github/pull/12))

## 2026-12-14

- **변경 기록 지침**: 모든 프로젝트가 루트의 `CHANGELOG.md`에 변경 기록을 관리하도록 하고 공통 양식을 추가했습니다. ([#4](https://github.com/kimhakim-repository/.github/pull/4), [#5](https://github.com/kimhakim-repository/.github/pull/5))

## 2026-12-11

- **브랜치 전략**: `develop`은 개발, `main`은 운영 기준으로 하고 `feature/<slug>` 브랜치와 PR로 변경합니다. ([#2](https://github.com/kimhakim-repository/.github/pull/2), [#3](https://github.com/kimhakim-repository/.github/pull/3))
- **병합된 feature 브랜치 정리**: 저장소가 호출해 쓰는 재사용 워크플로를 추가했습니다. ([#1](https://github.com/kimhakim-repository/.github/pull/1))

## 2026-12-10

- **조직 공통 커뮤니티 파일**: 기여 지침, 행동 강령, 접근성, 보안 정책, 지원 안내, PR·이슈 양식을 처음 등록했습니다. 브랜치 전략을 정하기 전이라 PR 없이 `main`에 커밋했습니다. (커밋 `b2e0a14`~`e07699f`)
