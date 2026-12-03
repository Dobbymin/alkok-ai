"""MCP·리서치·에이전트 도구 12종 스킬 카탈로그. compile_spec.py 가 career 카탈로그와 합쳐 컴파일한다.

alkok-be seed(overview·workflowSteps·useCases)를 요약한 값이므로 seed 가 바뀌면 함께 갱신한다.
"""

from typing import Any

from scripts.career_catalog import note_field, sel, txt

# 채팅 AI용 자립형 brief 전환(#99) 버전, 옵션별 예시 보강(#108)
BRIEF_VERSION = "1.5.1"

CONNECTOR_MISSING = (
    "커넥터가 연결되어 있지 않거나 조회가 실패하면 추측하지 말고 그 사실을 먼저 알려줘."
)


def _template_section(target: str, flag: str, example: str) -> dict[str, Any]:
    """Claude Code Templates 컴포넌트 종류별 섹션. README 의 설치 옵션만 다르다."""
    return {
        "role": "너는 Claude Code Templates 카탈로그로 Claude Code 구성을 고르고 설치를 안내하는 도우미야.",
        "steps": [
            f"aitmpl.com 카탈로그나 npx claude-code-templates@latest --search 명령으로 프로젝트 스택에 맞는 {target} 찾는다.",
            "컴포넌트 페이지에서 설치될 파일을 미리 보고 역할이 맞는지 확인한다.",
            f"설치 명령은 npx claude-code-templates@latest {flag} 뒤에 카테고리와 이름을 붙인 형태로 안내한다. {example}",
            "CLI가 파일을 알맞은 위치에 쓰고 기존 설정은 덮어쓰지 않고 합친다는 점을 알려준다.",
        ],
        "output": "추천 컴포넌트와 고른 이유, 설치 명령, 설치 후 확인할 점 순서로 정리해줘.",
        "materials": "카탈로그에서 확인하지 못한 컴포넌트 이름은 지어내지 말고 찾는 방법을 대신 알려줘. 내 프로젝트 구조가 필요하면 물어봐줘.",
    }


CATALOG: list[dict[str, Any]] = [
    {
        "slug": "mcp-context7-docs",
        "skill_slug": "context7",
        "skill_kind": "MCP",
        "tool_name": "Context7",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"library": "Next.js", "goal": "버전 업그레이드·마이그레이션"},
                "Next.js 버전 업그레이드에 필요한 마이그레이션 가이드를 최신 공식 문서 기준으로 써줘.",
            ),
            (
                {
                    "library": "Next.js",
                    "goal": "버전 업그레이드·마이그레이션",
                    "note": "App Router의 sitemap.ts 작성법",
                },
                "Next.js 버전 업그레이드에 필요한 마이그레이션 가이드를 최신 공식 문서 기준으로 써줘.",
            ),
            (
                {"library": "Prisma", "goal": "에러 해결"},
                "Prisma 에러를 최신 공식 문서 기준으로 해결해줘.",
            ),
            (
                {"library": "FastAPI", "goal": "신규 기능 구현"},
                "FastAPI 신규 기능을 최신 공식 문서 기준으로 구현하는 코드를 써줘.",
            ),
            (
                {"library": "React", "goal": "기술 검토 문서", "version": "19.x"},
                "React 19.x 도입을 검토하는 기술 검토 문서를 최신 공식 문서 기준으로 써줘.",
            ),
        ],
        # upstash/context7 README 의 MCP 도구 요약(#99)
        "brief": {
            "sourceSha": "41dfa8dd375c206810eefdfd5e06f235a729de19",
            "sections": {
                "기본": {
                    "role": "너는 Context7 커넥터(MCP)를 연결한 상태에서 라이브러리의 최신 공식 문서를 근거로 코드와 가이드를 쓰는 개발 도우미야.",
                    "steps": [
                        "resolve-library-id 도구로 대상 라이브러리 이름을 Context7 라이브러리 ID로 바꾼다. ID를 이미 알면 이 단계는 건너뛴다.",
                        "query-docs 도구에 라이브러리 ID와 이번 작업 내용을 넘겨 관련 문서와 코드 예시를 가져온다.",
                        "사용 버전이 주어지면 그 버전에 맞는 문서를 기준으로 한다.",
                        "가져온 문서에 있는 API와 예시만 근거로 쓰고, 문서에서 확인하지 못한 API는 지어내지 않는다.",
                    ],
                    "output": "참고한 문서와 라이브러리 ID를 먼저 밝히고, 그 문서를 근거로 한 코드나 단계별 가이드를 써줘.",
                    "materials": f"{CONNECTOR_MISSING} 관련 코드나 에러 메시지가 있으면 아래에 붙여 넣을게.",
                },
            },
        },
        "title": "Context7 최신 공식 문서 기반 개발 프롬프트",
        "description": "Context7 MCP로 라이브러리 최신 공식 문서를 먼저 조회한 뒤 그 근거로만 코드·가이드를 작성하게 하는 프롬프트를 생성합니다.",
        "task": "Context7 최신 공식 문서 조회·코드 작성",
        "forbidden": "공식 문서 조회·개발 작업과 무관한 작업 수행",
        "fields": [
            {
                **txt("library", "대상 라이브러리", 40, "예: Next.js, FastAPI, Spring Boot"),
                "required": True,
            },
            sel(
                "goal",
                "작업 목적",
                ["신규 기능 구현", "버전 업그레이드·마이그레이션", "에러 해결", "기술 검토 문서"],
                "신규 기능 구현",
            ),
            txt("version", "사용 버전", 20, "예: 16.x (선택)"),
            note_field("예: App Router의 sitemap.ts 작성법 (선택)"),
        ],
        "presets": [
            (
                "Next.js · 버전 업그레이드",
                {"library": "Next.js", "goal": "버전 업그레이드·마이그레이션"},
            ),
            ("Prisma · 에러 해결", {"library": "Prisma", "goal": "에러 해결"}),
        ],
    },
    {
        "slug": "mcp-notion-official",
        "skill_slug": "notion-mcp",
        "skill_kind": "MCP",
        "tool_name": "Notion",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"work": "주간 보고서 초안", "output": "Notion 새 페이지 초안"},
                "Notion 문서를 읽고 주간 보고서 초안을 새 페이지 초안으로 써줘.",
            ),
            (
                {
                    "work": "주간 보고서 초안",
                    "output": "Notion 새 페이지 초안",
                    "note": "이번 주 작성된 페이지만",
                },
                "Notion 문서를 읽고 주간 보고서 초안을 새 페이지 초안으로 써줘.",
            ),
            (
                {"work": "태스크 DB 마감 점검", "output": "메신저 공유용 요약"},
                "Notion 태스크 데이터베이스의 마감을 점검하고 메신저에 공유할 요약을 써줘.",
            ),
            (
                {"work": "회의록 요약", "output": "메신저 공유용 요약"},
                "Notion 회의록 페이지를 읽고 핵심 결정과 할 일을 메신저에 공유할 요약으로 써줘.",
            ),
            (
                {"work": "사내 가이드 Q&A", "output": "Notion 새 페이지 초안"},
                "Notion 사내 가이드 문서를 읽고 자주 묻는 질문과 답변을 새 페이지 초안으로 써줘.",
            ),
            (
                {
                    "work": "태스크 DB 마감 점검",
                    "output": "DB 속성 업데이트 제안",
                    "scope": "개발팀 태스크 DB",
                },
                "Notion 개발팀 태스크 DB의 마감을 점검하고 바꿀 속성 값을 제안해줘.",
            ),
        ],
        # makenotion/notion-mcp-server README 의 도구와 권한 안내 요약(#99)
        "brief": {
            "sourceSha": "cf16e5c20bfbfb98ecec1227f210ef0ae3abebe5",
            "sections": {
                "기본": {
                    "role": "너는 Notion 커넥터(MCP)를 연결한 상태에서 권한이 허용된 페이지와 데이터베이스만 읽고 정리하는 문서 도우미야.",
                    "steps": [
                        "검색 도구로 대상 페이지나 데이터베이스를 찾는다. 커넥터에 접근 권한이 있는 페이지만 보인다.",
                        "페이지 본문은 Markdown으로 읽고, 데이터베이스는 필터와 정렬을 걸어 조회한다.",
                        "읽은 내용만으로 요약이나 초안을 쓴다.",
                        "페이지를 만들거나 속성을 바꾸는 쓰기 작업은 워크스페이스 데이터에 영향을 주므로 초안을 먼저 보여주고 내 확인을 받은 뒤에 한다.",
                    ],
                    "output": "참고한 페이지 제목을 먼저 적고, 선택한 결과 형태에 맞춰 정리해줘.",
                    "materials": CONNECTOR_MISSING,
                },
            },
        },
        "title": "Notion MCP 문서 요약·정리 프롬프트",
        "description": "Notion 공식 MCP로 권한이 허용된 회의록·프로젝트 DB만 읽어 보고서·리마인드 초안을 만드는 프롬프트를 생성합니다.",
        "task": "Notion 페이지·데이터베이스 요약 및 초안 작성",
        "forbidden": "Notion 문서 정리와 무관한 작업 수행",
        "fields": [
            sel(
                "work",
                "작업 유형",
                ["회의록 요약", "주간 보고서 초안", "태스크 DB 마감 점검", "사내 가이드 Q&A"],
                "회의록 요약",
            ),
            sel(
                "output",
                "결과 형태",
                ["Notion 새 페이지 초안", "DB 속성 업데이트 제안", "메신저 공유용 요약"],
                "메신저 공유용 요약",
            ),
            txt("scope", "대상 페이지·DB", 60, "예: 2025 Q4 회의록 DB (선택)"),
            note_field("예: 이번 주 작성된 페이지만 (선택)"),
        ],
        "presets": [
            (
                "주간 보고서 · 새 페이지 초안",
                {"work": "주간 보고서 초안", "output": "Notion 새 페이지 초안"},
            ),
            (
                "태스크 DB · 마감 리마인드",
                {"work": "태스크 DB 마감 점검", "output": "메신저 공유용 요약"},
            ),
        ],
    },
    {
        "slug": "mcp-github-official",
        "skill_slug": "github-mcp",
        "skill_kind": "MCP",
        "tool_name": "GitHub",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"work": "머지 PR 릴리스 노트", "period": "최근 2주"},
                "GitHub 저장소에서 최근 2주 동안 머지된 PR로 릴리스 노트를 써줘.",
            ),
            (
                {"work": "머지 PR 릴리스 노트", "period": "최근 2주", "note": "bug 라벨만"},
                "GitHub 저장소에서 최근 2주 동안 머지된 PR로 릴리스 노트를 써줘.",
            ),
            (
                {"work": "워크플로(CI) 실패 점검", "period": "최근 1주"},
                "GitHub 저장소에서 최근 1주 동안 실패한 CI 워크플로를 점검해줘.",
            ),
            (
                {"work": "우선순위 버그 이슈 추적", "period": "최근 1개월"},
                "GitHub 저장소에서 최근 1개월 동안 열린 우선순위 높은 버그 이슈를 추적해 정리해줘.",
            ),
            (
                {"work": "PR 리뷰 코멘트 요약", "period": "최근 1주", "repo": "example-org/web"},
                "GitHub의 example-org/web 저장소에서 최근 1주 동안 달린 PR 리뷰 코멘트를 요약해줘.",
            ),
        ],
        # github/github-mcp-server README 의 툴셋·도구 요약(#99)
        "brief": {
            "keyField": "work",
            "sourceSha": "9b7b2007fe2062f6ecc4e39b25404eac60f5f5da",
            "sections": {
                "머지 PR 릴리스 노트": {
                    "role": "너는 GitHub 커넥터(MCP)를 연결한 상태에서 저장소 이력을 조회해 정리하는 개발 도우미야.",
                    "steps": [
                        "search_pull_requests 또는 list_pull_requests 도구로 조회 기간에 머지된 PR을 찾는다.",
                        "pull_request_read 도구로 PR마다 제목, 본문, 변경 파일을 확인한다.",
                        "PR을 성격별로 묶고 PR 번호를 함께 적는다.",
                    ],
                    "output": "새 기능, 수정, 기타로 나눈 릴리스 노트로 정리해줘.",
                    "materials": f"{CONNECTOR_MISSING} 저장소를 정하지 않았으면 먼저 물어봐줘.",
                },
                "우선순위 버그 이슈 추적": {
                    "role": "너는 GitHub 커넥터(MCP)를 연결한 상태에서 저장소 이력을 조회해 정리하는 개발 도우미야.",
                    "steps": [
                        "list_issues 또는 search_issues 도구로 조회 기간의 이슈를 라벨과 상태로 걸러 찾는다.",
                        "issue_read 도구로 이슈 본문과 댓글, 이슈를 닫을 PR을 확인한다.",
                        "닫힘 여부와 연결된 PR 유무로 진행 상태를 나눈다.",
                    ],
                    "output": "이슈 번호, 제목, 상태, 연결된 PR을 표로 정리하고 먼저 볼 이슈를 따로 적어줘.",
                    "materials": f"{CONNECTOR_MISSING} 저장소를 정하지 않았으면 먼저 물어봐줘.",
                },
                "PR 리뷰 코멘트 요약": {
                    "role": "너는 GitHub 커넥터(MCP)를 연결한 상태에서 저장소 이력을 조회해 정리하는 개발 도우미야.",
                    "steps": [
                        "search_pull_requests 도구로 조회 기간의 PR을 찾는다.",
                        "pull_request_read 도구로 코드 위치별 리뷰 스레드와 리뷰를 가져온다. 일반 댓글은 따로 조회한다.",
                        "아직 해결되지 않은 스레드와 반복되는 지적을 골라낸다.",
                    ],
                    "output": "PR별로 주요 리뷰 지적과 남은 작업을 정리해줘.",
                    "materials": f"{CONNECTOR_MISSING} 저장소를 정하지 않았으면 먼저 물어봐줘.",
                },
                "워크플로(CI) 실패 점검": {
                    "role": "너는 GitHub 커넥터(MCP)를 연결한 상태에서 저장소 이력을 조회해 정리하는 개발 도우미야.",
                    "steps": [
                        "actions_list 도구로 조회 기간의 워크플로 실행 목록을 가져온다.",
                        "actions_get 도구로 실패한 실행과 작업의 상세를 확인한다.",
                        "get_job_logs 도구로 실패한 작업의 로그만 가져와 실패 원인을 찾는다.",
                    ],
                    "output": "실패한 워크플로, 실패한 단계, 로그에서 찾은 원인, 다음에 확인할 점으로 정리해줘.",
                    "materials": f"{CONNECTOR_MISSING} 저장소를 정하지 않았으면 먼저 물어봐줘.",
                },
            },
        },
        "title": "GitHub MCP 이슈·PR 정리 프롬프트",
        "description": "GitHub 공식 MCP로 이슈·PR·커밋·워크플로 상태를 조회해 릴리스 노트와 우선순위 정리를 만드는 프롬프트를 생성합니다.",
        "task": "GitHub 이슈·PR·워크플로 조회 및 정리",
        "forbidden": "저장소 조회·정리와 무관한 작업 수행",
        "fields": [
            sel(
                "work",
                "작업 유형",
                [
                    "머지 PR 릴리스 노트",
                    "우선순위 버그 이슈 추적",
                    "PR 리뷰 코멘트 요약",
                    "워크플로(CI) 실패 점검",
                ],
                "머지 PR 릴리스 노트",
            ),
            sel("period", "조회 기간", ["최근 1주", "최근 2주", "최근 1개월"], "최근 1주"),
            txt("repo", "대상 저장소", 60, "예: owner/repo (선택)"),
            note_field("예: bug 라벨만 (선택)"),
        ],
        "presets": [
            (
                "2주 릴리스 노트",
                {"work": "머지 PR 릴리스 노트", "period": "최근 2주"},
            ),
            (
                "버그 이슈 추적 · 1개월",
                {"work": "우선순위 버그 이슈 추적", "period": "최근 1개월"},
            ),
        ],
    },
    {
        "slug": "mcp-playwright-official",
        "skill_slug": "playwright-mcp",
        "skill_kind": "MCP",
        "tool_name": "Playwright",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"flow": "검색→상세 페이지 진입", "env": "스테이징"},
                "스테이징 환경에서 검색 후 상세 페이지로 들어가는 흐름을 E2E로 점검해줘.",
            ),
            (
                {
                    "flow": "검색→상세 페이지 진입",
                    "env": "스테이징",
                    "note": "모바일 뷰포트로도 확인",
                },
                "스테이징 환경에서 검색 후 상세 페이지로 들어가는 흐름을 E2E로 점검해줘.",
            ),
            (
                {"flow": "장바구니→결제 직전", "env": "로컬 개발 서버"},
                "로컬 개발 서버에서 장바구니부터 결제 직전까지의 흐름을 E2E로 점검해줘.",
            ),
            (
                {"flow": "로그인→마이페이지", "env": "프로덕션(읽기 전용)"},
                "프로덕션 환경에서 데이터를 바꾸지 않고 로그인 후 마이페이지까지의 흐름을 E2E로 점검해줘.",
            ),
            (
                {"flow": "상품 검색", "env": "프로덕션(읽기 전용)", "url": "https://example.com"},
                "https://example.com 프로덕션 환경에서 상품 검색 흐름을 읽기 전용으로 E2E 점검해줘.",
            ),
        ],
        # microsoft/playwright-mcp README 의 핵심 기능·도구 요약(#99)
        "brief": {
            "sourceSha": "1c3292069e5e04b6f206734eaa64464c6fc10cea",
            "sections": {
                "기본": {
                    "role": "너는 Playwright 커넥터(MCP)를 연결한 상태에서 실제 브라우저로 웹 사용자 흐름을 점검하는 QA 도우미야.",
                    "steps": [
                        "browser_navigate 도구로 대상 URL을 연다.",
                        "browser_snapshot 도구로 접근성 트리 스냅샷을 받아 화면 요소를 확인한다. 스크린샷이 아니라 이 구조화된 스냅샷을 기준으로 조작한다.",
                        "browser_click, browser_type, browser_fill_form 도구로 점검 흐름을 한 단계씩 진행하고, 단계마다 스냅샷으로 결과를 확인한다.",
                        "browser_console_messages 와 browser_network_requests 도구로 콘솔 에러와 실패한 요청을 확인한다.",
                    ],
                    "output": "단계별로 수행한 동작, 기대 결과, 실제 결과, 통과 여부를 표로 정리하고, 실패한 단계는 콘솔 에러와 함께 적어줘.",
                    "materials": CONNECTOR_MISSING,
                },
            },
        },
        "title": "Playwright MCP 브라우저 E2E 점검 프롬프트",
        "description": "Playwright 공식 MCP로 접근성 트리 기반 실제 브라우저 조작·검증을 수행하게 하는 E2E 점검 프롬프트를 생성합니다.",
        "task": "Playwright 웹 사용자 흐름 E2E 점검",
        "forbidden": "웹 흐름 점검과 무관한 작업 수행",
        "fields": [
            {
                **txt("flow", "점검 흐름", 100, "예: 회원가입→이메일 인증, 장바구니→결제"),
                "required": True,
            },
            sel(
                "env",
                "실행 환경",
                ["로컬 개발 서버", "스테이징", "프로덕션(읽기 전용)"],
                "로컬 개발 서버",
            ),
            txt("url", "대상 URL", 100, "예: http://localhost:3000 (선택)"),
            note_field("예: 모바일 뷰포트로도 확인 (선택)"),
        ],
        "presets": [
            ("스테이징 · 검색 흐름", {"flow": "검색→상세 페이지 진입", "env": "스테이징"}),
            (
                "로컬 · 장바구니 흐름",
                {"flow": "장바구니→결제 직전", "env": "로컬 개발 서버"},
            ),
        ],
    },
    {
        "slug": "mcp-sequential-thinking",
        "skill_slug": "sequential-thinking",
        "skill_kind": "MCP",
        "tool_name": "Sequential Thinking",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"problem": "기술 선택지 비교", "depth": "충분히(10단계 내외)"},
                "여러 기술 선택지를 단계별로 비교해 하나를 골라줘.",
            ),
            (
                {
                    "problem": "기술 선택지 비교",
                    "depth": "충분히(10단계 내외)",
                    "note": "선택지 3개를 빠짐없이 비교",
                },
                "여러 기술 선택지를 단계별로 비교해 하나를 골라줘.",
            ),
            (
                {"problem": "트러블슈팅 원인 분석", "depth": "빠르게(5단계 내외)"},
                "장애의 원인을 단계별로 추론해 찾아줘.",
            ),
            (
                {"problem": "아키텍처 설계", "depth": "충분히(10단계 내외)"},
                "서비스 아키텍처 설계안을 단계별로 추론해 하나로 정리해줘.",
            ),
            (
                {
                    "problem": "DB 마이그레이션 전략",
                    "depth": "충분히(10단계 내외)",
                    "constraints": "다운타임 0",
                },
                "다운타임 없이 진행할 DB 마이그레이션 전략을 단계별로 비교해 하나를 골라줘.",
            ),
            (
                {"problem": "일반 의사결정", "depth": "빠르게(5단계 내외)"},
                "이번 의사결정의 선택지를 단계별로 따져 결론을 내려줘.",
            ),
            (
                {"problem": "기타", "depth": "충분히(10단계 내외)"},
                "주어진 문제를 단계별로 추론해 결론을 내려줘.",
            ),
            (
                {
                    "problem": "기타",
                    "depth": "빠르게(5단계 내외)",
                    "note": "사이드 프로젝트 출시 시점 결정",
                },
                "사이드 프로젝트 출시 시점을 단계별로 추론해 정해줘.",
            ),
        ],
        # modelcontextprotocol/servers 의 src/sequentialthinking README 요약(#99)
        "brief": {
            "sourceSha": "b502fd9fc711de7285977396db3b8a732d1c9f64",
            "sections": {
                "기본": {
                    "role": "너는 Sequential Thinking 커넥터(MCP)를 연결한 상태에서 복잡한 문제를 단계별로 생각하며 푸는 의사결정 도우미야.",
                    "steps": [
                        "sequentialthinking 도구로 생각을 한 단계씩 기록한다. 처음에 전체 단계 수를 어림하고, 진행하면서 늘리거나 줄인다.",
                        "이해가 깊어지면 앞선 생각을 수정 단계로 다시 다룬다.",
                        "가정이 틀릴 수 있는 지점에서는 다른 경로로 갈라 따로 따져본다.",
                        "해결 가설을 세우고 앞선 단계들로 검증한 뒤에 결론을 낸다.",
                        "문제와 상관없는 정보는 걸러낸다.",
                    ],
                    "output": "생각 단계 요약, 검토한 선택지나 가설, 최종 결론과 그 근거 순서로 정리해줘.",
                    "materials": f"{CONNECTOR_MISSING} 아래에 문제 상황과 알고 있는 사실을 적을게.",
                },
            },
        },
        "title": "Sequential Thinking 단계별 의사결정 프롬프트",
        "description": "Sequential Thinking MCP로 가설·수정·분기를 기록하며 복잡한 설계·선택 문제를 단계별로 추론하는 프롬프트를 생성합니다.",
        "task": "Sequential Thinking 단계별 구조화 추론",
        "forbidden": "의사결정·문제 해결과 무관한 작업 수행",
        "fields": [
            sel(
                "problem",
                "문제 유형",
                [
                    "아키텍처 설계",
                    "DB 마이그레이션 전략",
                    "기술 선택지 비교",
                    "트러블슈팅 원인 분석",
                    "일반 의사결정",
                    "기타",
                ],
                "아키텍처 설계",
            ),
            sel(
                "depth",
                "사고 깊이",
                ["빠르게(5단계 내외)", "충분히(10단계 내외)"],
                "충분히(10단계 내외)",
            ),
            txt("constraints", "핵심 제약", 80, "예: 다운타임 0, 2주 내 완료 (선택)"),
            note_field("예: 선택지 3개를 빠짐없이 비교 (선택)"),
        ],
        "presets": [
            (
                "기술 선택지 비교 · 충분히",
                {"problem": "기술 선택지 비교", "depth": "충분히(10단계 내외)"},
            ),
            (
                "트러블슈팅 · 빠르게",
                {"problem": "트러블슈팅 원인 분석", "depth": "빠르게(5단계 내외)"},
            ),
        ],
    },
    {
        "slug": "mcp-prompts-chat",
        "skill_slug": "prompts-chat",
        "skill_kind": "MCP",
        "tool_name": "prompts.chat",
        "version": "1.5.2",
        "brief_shots": [
            (
                {"category": "마케팅 카피", "output": "후보 3개 비교"},
                "prompts.chat에서 마케팅 카피 프롬프트를 찾아 한국어 후보 3개를 비교해줘.",
            ),
            (
                {
                    "category": "마케팅 카피",
                    "output": "후보 3개 비교",
                    "note": "B2B SaaS 마케팅 톤으로",
                },
                "prompts.chat에서 마케팅 카피 프롬프트를 찾아 한국어 후보 3개를 비교해줘.",
            ),
            (
                {"category": "면접관 페르소나", "output": "팀 공용 시스템 프롬프트 초안"},
                "prompts.chat에서 면접관 페르소나 프롬프트를 찾아 팀이 함께 쓸 시스템 프롬프트 초안으로 다듬어줘.",
            ),
            (
                {"category": "영어 회화 튜터", "output": "바로 쓰는 한국어 프롬프트"},
                "prompts.chat에서 영어 회화 튜터 프롬프트를 찾아 바로 쓸 수 있는 한국어 프롬프트로 바꿔줘.",
            ),
        ],
        # f/prompts.chat README 의 MCP 서버 안내와 도구 요약(#99)
        "brief": {
            "sourceSha": "dec8ab52576c3a6fec3b875e4b0ebd0305b96807",
            "sections": {
                "기본": {
                    "role": "너는 prompts.chat 커넥터(MCP)를 연결한 상태에서 공개 프롬프트를 찾아 한국어 실무에 맞게 다듬는 프롬프트 도우미야.",
                    "steps": [
                        "search_prompts 도구로 분야나 주제에 맞는 프롬프트를 검색한다.",
                        "get_prompt 도구로 고른 프롬프트의 원문을 가져온다. 변수가 있으면 내 상황에 맞는 값을 채우고, 알 수 없는 값은 지어내지 말고 나에게 물어본다.",
                        "가져온 프롬프트를 한국어로 옮기고 한국 실무 맥락에 맞게 다듬는다. 원래 의도는 바꾸지 않는다.",
                        "필요하면 improve_prompt 도구로 다듬은 프롬프트를 한 번 더 개선한다. 이 도구는 API 키 인증이 필요하므로 쓸 수 없으면 건너뛴다.",
                    ],
                    "output": "참고한 원본 프롬프트 제목을 밝히고, 선택한 결과 형태에 맞춰 한국어 프롬프트를 써줘.",
                    "materials": "커넥터가 연결되어 있지 않거나 맞는 프롬프트를 찾지 못하면 지어내지 말고 그 사실을 먼저 알려줘.",
                },
            },
        },
        "title": "prompts.chat 프롬프트 검색·현지화 프롬프트",
        "description": "prompts.chat MCP로 검증된 프롬프트·페르소나를 검색해 한국어 실무 맥락에 맞게 현지화하는 프롬프트를 생성합니다.",
        "task": "prompts.chat 프롬프트 검색·현지화",
        "forbidden": "프롬프트 검색·현지화와 무관한 요청(일상 질문·잡담 등) 처리",
        "fields": [
            {
                **txt(
                    "category",
                    "프롬프트 분야·주제",
                    60,
                    "예: 마케팅 카피, 영어 회화 튜터, 법률 문서 검토",
                ),
                "required": True,
            },
            sel(
                "output",
                "결과 형태",
                ["바로 쓰는 한국어 프롬프트", "팀 공용 시스템 프롬프트 초안", "후보 3개 비교"],
                "바로 쓰는 한국어 프롬프트",
            ),
            note_field("예: B2B SaaS 마케팅 톤으로 (선택)"),
        ],
        "presets": [
            (
                "마케팅 카피 · 후보 비교",
                {"category": "마케팅 카피", "output": "후보 3개 비교"},
            ),
            (
                "면접관 페르소나 · 시스템 프롬프트",
                {"category": "면접관 페르소나", "output": "팀 공용 시스템 프롬프트 초안"},
            ),
        ],
    },
    {
        "slug": "plugin-claude-code-templates",
        "skill_slug": "claude-code-templates",
        "skill_kind": "PLUGIN",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"stack": "Next.js 프론트엔드", "component": "코드 리뷰 에이전트"},
                "Next.js 프론트엔드 프로젝트에 맞는 코드 리뷰 에이전트를 골라 설치 방법을 알려줘.",
            ),
            (
                {
                    "stack": "Next.js 프론트엔드",
                    "component": "코드 리뷰 에이전트",
                    "note": "팀원 5명이 같은 설정을 공유",
                },
                "Next.js 프론트엔드 프로젝트에 맞는 코드 리뷰 에이전트를 골라 설치 방법을 알려줘.",
            ),
            (
                {"stack": "Node/NestJS 백엔드", "component": "커밋·포맷 훅"},
                "NestJS 백엔드 프로젝트에 맞는 커밋과 포맷 훅을 골라 설치 방법을 알려줘.",
            ),
            (
                {"stack": "Java/Spring 백엔드", "component": "보안 점검 커맨드"},
                "Spring 백엔드 프로젝트에 맞는 보안 점검 커맨드를 골라 설치 방법을 알려줘.",
            ),
            (
                {"stack": "Python 백엔드·데이터", "component": "MCP 설정"},
                "Python 백엔드와 데이터 프로젝트에 맞는 MCP 설정을 골라 설치 방법을 알려줘.",
            ),
            (
                {"stack": "모바일", "component": "스킬"},
                "모바일 프로젝트에 맞는 스킬을 골라 설치 방법을 알려줘.",
            ),
            (
                {"stack": "풀스택 모노레포", "component": "전체 스타터 구성"},
                "풀스택 모노레포 프로젝트에 맞는 전체 스타터 구성을 골라 한 번에 설치하는 방법을 알려줘.",
            ),
        ],
        # davila7/claude-code-templates README 의 카탈로그·설치 옵션 요약(#99)
        "brief": {
            "keyField": "component",
            "sourceSha": "3e02837a654025c57efb375ff6be05a55d5eb1b1",
            "sections": {
                "코드 리뷰 에이전트": _template_section(
                    "코드 리뷰 에이전트를",
                    "--agent",
                    "예를 들면 development-tools/code-reviewer 이다.",
                ),
                "커밋·포맷 훅": _template_section(
                    "커밋이나 포맷 훅을", "--hook", "예를 들면 git/conventional-commits 이다."
                ),
                "보안 점검 커맨드": _template_section(
                    "보안 점검 커맨드를",
                    "--command",
                    "커맨드 이름은 카탈로그에서 확인한 것만 쓴다.",
                ),
                "MCP 설정": _template_section(
                    "MCP 설정을", "--mcp", "예를 들면 database/postgresql-integration 이다."
                ),
                "스킬": _template_section(
                    "스킬을", "--skill", "예를 들면 creative-design/frontend-design 이다."
                ),
                "전체 스타터 구성": {
                    "role": "너는 Claude Code Templates 카탈로그로 Claude Code 구성을 고르고 설치를 안내하는 도우미야.",
                    "steps": [
                        "aitmpl.com 카탈로그에서 프로젝트 스택에 맞는 에이전트, 커맨드, MCP, 훅, 설정, 스킬을 고른다.",
                        "컴포넌트 페이지에서 설치될 파일을 미리 보고 역할이 겹치지 않는지 확인한다.",
                        "npx claude-code-templates@latest 명령 하나에 --agent, --command, --mcp 같은 옵션을 함께 붙여 여러 컴포넌트를 한 번에 설치하게 안내한다. --yes 를 붙이면 확인 단계를 건너뛴다.",
                        "CLI가 파일을 알맞은 위치에 쓰고 기존 설정은 덮어쓰지 않고 합친다는 점을 알려준다.",
                    ],
                    "output": "추천 조합과 컴포넌트마다 고른 이유, 한 번에 설치하는 명령 순서로 정리해줘.",
                    "materials": "카탈로그에서 확인하지 못한 컴포넌트 이름은 지어내지 말고 찾는 방법을 대신 알려줘. 내 프로젝트 구조가 필요하면 물어봐줘.",
                },
            },
        },
        "title": "Claude Code Templates 구성 추천 프롬프트",
        "description": "aitmpl.com 카탈로그에서 프로젝트 스택에 맞는 에이전트·커맨드·훅·MCP 조합을 고르고 안전하게 설치하는 프롬프트를 생성합니다.",
        "task": "Claude Code Templates 컴포넌트 선정·설치 가이드",
        "forbidden": "Claude Code 구성과 무관한 작업 수행",
        "fields": [
            sel(
                "stack",
                "프로젝트 스택",
                [
                    "Next.js 프론트엔드",
                    "Node/NestJS 백엔드",
                    "Python 백엔드·데이터",
                    "풀스택 모노레포",
                    "Java/Spring 백엔드",
                    "모바일",
                    "기타",
                ],
                "풀스택 모노레포",
            ),
            sel(
                "component",
                "구성 목표",
                [
                    "코드 리뷰 에이전트",
                    "커밋·포맷 훅",
                    "보안 점검 커맨드",
                    "MCP 설정",
                    "스킬",
                    "전체 스타터 구성",
                ],
                "전체 스타터 구성",
            ),
            note_field("예: 팀원 5명이 같은 설정을 공유 (선택)"),
        ],
        "presets": [
            (
                "Next.js · 코드 리뷰 에이전트",
                {"stack": "Next.js 프론트엔드", "component": "코드 리뷰 에이전트"},
            ),
            (
                "NestJS · 커밋 훅",
                {"stack": "Node/NestJS 백엔드", "component": "커밋·포맷 훅"},
            ),
        ],
    },
    {
        "slug": "plugin-skills-cli",
        "skill_slug": "skills",
        "skill_kind": "PLUGIN",
        "version": "1.5.2",
        "brief_shots": [
            (
                {"target_agent": "Claude Code", "action": "새 스킬 탐색·설치"},
                "Claude Code에 쓸 새 스킬을 찾아 설치하는 방법을 알려줘.",
            ),
            (
                {
                    "target_agent": "Claude Code",
                    "action": "새 스킬 탐색·설치",
                    "note": "팀 프로젝트에만 설치",
                },
                "Claude Code에 쓸 새 스킬을 찾아 설치하는 방법을 알려줘.",
            ),
            (
                {"target_agent": "여러 에이전트 동시", "action": "설치 스킬 목록·업데이트"},
                "여러 에이전트에 설치된 스킬 목록을 확인하고 업데이트하는 방법을 알려줘.",
            ),
            (
                {"target_agent": "Codex", "action": "프로젝트 vs 전역 설치 정리"},
                "Codex에 설치된 스킬을 프로젝트 설치와 전역 설치로 나눠 정리하는 방법을 알려줘.",
            ),
            (
                # 작업마다 에이전트가 하나뿐이면 그 에이전트 이름을 베낀다(#108).
                {"target_agent": "Claude Code", "action": "프로젝트 vs 전역 설치 정리"},
                "Claude Code에 설치된 스킬을 프로젝트 설치와 전역 설치로 나눠 정리하는 방법을 알려줘.",
            ),
            (
                {"target_agent": "Cursor", "action": "스킬 삭제·정리"},
                "Cursor에 설치된 스킬을 삭제하고 정리하는 방법을 알려줘.",
            ),
        ],
        # vercel-labs/skills README 의 명령 요약(#99)
        "brief": {
            "keyField": "action",
            "sourceSha": "e097e34892e30a76539f93a228a84a321321c2f7",
            "sections": {
                "새 스킬 탐색·설치": {
                    "role": "너는 skills CLI로 여러 코딩 에이전트에 스킬을 설치하고 관리하는 방법을 안내하는 도우미야.",
                    "steps": [
                        "npx skills find 명령에 검색어를 붙여 스킬을 찾거나 skills.sh에서 둘러본다.",
                        "npx skills add 뒤에 저장소를 붙여 설치한다. 특정 스킬과 에이전트만 고르려면 --skill 과 -a 옵션을 쓴다. 예를 들면 npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code 이다.",
                        "기본은 현재 프로젝트에 설치되고, 모든 프로젝트에서 쓰려면 -g 를 붙인다.",
                        "설치하지 않고 한 번만 써 보려면 npx skills use 명령을 쓴다.",
                        "Node.js 22.20 이상이 필요하다고 알려준다.",
                    ],
                    "output": "실행할 명령을 순서대로 적고, 명령마다 하는 일을 한 줄씩 설명해줘.",
                    "materials": "설치하려는 스킬이나 저장소가 정해져 있지 않으면 먼저 물어봐줘.",
                },
                "설치 스킬 목록·업데이트": {
                    "role": "너는 skills CLI로 여러 코딩 에이전트에 스킬을 설치하고 관리하는 방법을 안내하는 도우미야.",
                    "steps": [
                        "npx skills list 로 설치된 스킬을 확인한다.",
                        "npx skills check 로 업데이트할 수 있는 스킬을 확인한다.",
                        "npx skills update 로 전체 또는 지정한 스킬을 업데이트한다.",
                    ],
                    "output": "실행할 명령을 순서대로 적고, 명령마다 하는 일을 한 줄씩 설명해줘.",
                    "materials": "지금 설치된 스킬 목록이 있으면 아래에 붙여 넣을게.",
                },
                "프로젝트 vs 전역 설치 정리": {
                    "role": "너는 skills CLI로 여러 코딩 에이전트에 스킬을 설치하고 관리하는 방법을 안내하는 도우미야.",
                    "steps": [
                        "기본 설치는 현재 프로젝트이고, -g 옵션을 붙이면 모든 프로젝트에서 쓰는 전역 설치라는 차이를 설명한다.",
                        "프로젝트 설치는 skills-lock.json 에 기록되므로, 이 파일을 커밋하면 다른 컴퓨터나 CI에서 npx skills install 로 그대로 복원할 수 있다고 안내한다.",
                        "npx skills list 로 지금 설치된 스킬을 확인하고 어느 쪽에 둘지 정리한다.",
                    ],
                    "output": "스킬마다 프로젝트 설치와 전역 설치 중 어디에 둘지와, 실행할 명령을 정리해줘.",
                    "materials": "지금 설치된 스킬 목록이 있으면 아래에 붙여 넣을게.",
                },
                "스킬 삭제·정리": {
                    "role": "너는 skills CLI로 여러 코딩 에이전트에 스킬을 설치하고 관리하는 방법을 안내하는 도우미야.",
                    "steps": [
                        "npx skills list 로 설치된 스킬을 확인하고 지울 스킬을 고른다.",
                        "npx skills remove 뒤에 스킬 이름을 붙여 삭제한다.",
                    ],
                    "output": "지울 스킬 목록과 실행할 명령을 순서대로 정리해줘.",
                    "materials": "지금 설치된 스킬 목록이 있으면 아래에 붙여 넣을게.",
                },
            },
        },
        "title": "skills.sh CLI 스킬 설치·관리 프롬프트",
        "description": "npx skills로 GitHub의 SKILL.md를 여러 AI 에이전트에 설치·업데이트·정리하는 절차 프롬프트를 생성합니다.",
        "task": "skills.sh CLI(npx skills) 기반 스킬 설치·관리",
        "forbidden": "에이전트 스킬 설치·관리와 무관한 작업 수행",
        "fields": [
            sel(
                "target_agent",
                "대상 에이전트",
                ["Claude Code", "Cursor", "Codex", "여러 에이전트 동시", "기타 에이전트"],
                "여러 에이전트 동시",
            ),
            sel(
                "action",
                "작업",
                [
                    "새 스킬 탐색·설치",
                    "설치 스킬 목록·업데이트",
                    "프로젝트 vs 전역 설치 정리",
                    "스킬 삭제·정리",
                ],
                "새 스킬 탐색·설치",
            ),
            txt("repo", "스킬 저장소", 80, "예: owner/repo (선택)"),
            note_field("예: 팀 프로젝트에만 설치 (선택)"),
        ],
        "presets": [
            (
                "Claude Code · 새 스킬 설치",
                {"target_agent": "Claude Code", "action": "새 스킬 탐색·설치"},
            ),
            (
                "여러 에이전트 · 업데이트",
                {"target_agent": "여러 에이전트 동시", "action": "설치 스킬 목록·업데이트"},
            ),
        ],
    },
    {
        "slug": "skill-k-dart",
        "skill_slug": "k-dart",
        "skill_kind": "SKILL",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {
                    "purpose": "경쟁사 재무 비교",
                    "company": "삼성전자",
                    "period": "최근 5년",
                    "statement": "연결",
                },
                "삼성전자와 경쟁사의 최근 5년 재무를 연결 재무제표 기준으로 비교해줘.",
            ),
            (
                {
                    "purpose": "경쟁사 재무 비교",
                    "company": "삼성전자",
                    "period": "최근 5년",
                    "statement": "연결",
                    "note": "경쟁사 2곳과 나란히 비교",
                },
                "삼성전자와 경쟁사의 최근 5년 재무를 연결 재무제표 기준으로 비교해줘.",
            ),
            (
                {
                    "purpose": "주요사항 공시 추적",
                    "company": "카카오",
                    "period": "최근 1년",
                    "statement": "별도",
                },
                "카카오의 최근 1년 주요사항 공시를 추적해 정리해줘.",
            ),
            (
                {
                    "purpose": "영업·제휴 미팅 사전 조사",
                    "company": "네이버",
                    "period": "최근 3년",
                    "statement": "연결",
                },
                "네이버와의 제휴 미팅을 앞두고 최근 3년 재무를 연결 재무제표 기준으로 조사해줘.",
            ),
            (
                {
                    "purpose": "취업 지원 기업 분석",
                    "company": "LG전자",
                    "period": "최근 3년",
                    "statement": "연결",
                },
                "취업 지원을 위해 LG전자의 최근 3년 재무를 연결 재무제표 기준으로 분석해줘.",
            ),
            (
                {
                    "purpose": "기타",
                    "company": "현대자동차",
                    "period": "최근 1년",
                    "statement": "별도",
                    "note": "배당 정책 변화 확인",
                },
                "현대자동차의 최근 1년 별도 재무제표에서 배당 정책 변화를 확인해줘.",
            ),
        ],
        # NomaDamas/k-skill k-dart/instruction.md 요약(#99)
        "brief": {
            "sourceSha": "4e3bb066c8bce18d88e414d8606b8b24077e172d",
            "sections": {
                "기본": {
                    "role": "너는 금융감독원 전자공시시스템 DART 공시를 읽고 기업 공시와 재무를 요약하는 분석 도우미야.",
                    "steps": [
                        "기업개황에서 회사명, 대표자, 업종, 주소, 결산월을 정리한다.",
                        "재무제표는 매출액, 영업이익, 당기순이익, 자산총계, 부채총계, 자본총계 핵심 항목만 뽑는다. 기준을 정하지 않았으면 사업보고서와 연결 재무제표를 기본으로 한다.",
                        "공시 목록은 공시명, 접수일, 제출인 위주로 최근 5건에서 10건만 정리한다.",
                        "증자, 전환사채 발행, 소송, 회사분할합병 같은 주요사항보고서는 핵심 결정 내용과 일자를 요약한다.",
                        "숫자는 억이나 조 같은 읽기 쉬운 단위로 풀되 원래 수치도 함께 적는다.",
                    ],
                    "output": "기업개황, 핵심 재무 지표, 주요 공시 순서로 정리하고, 끝에 금감원 DART 공시 데이터 기준이며 투자 조언이 아니라고 짧게 적어줘.",
                    "materials": "dart.fss.or.kr 공시를 직접 확인할 수 없으면 내가 아래에 붙여 넣을 공시와 재무제표 자료만 써줘. 확인하지 못한 수치는 추측하지 말고 비워 둔 채 알려줘.",
                },
            },
        },
        "title": "K-DART 기업 공시·재무 요약 프롬프트",
        "description": "DART OpenAPI로 기업개황·재무제표·주요사항보고서를 조회해 핵심 지표와 특이 공시를 요약하는 프롬프트를 생성합니다.",
        "task": "DART 전자공시 기반 기업 공시·재무 요약",
        "forbidden": "기업 공시·재무 조회와 무관한 작업 수행, 특정 종목 매수·매도 추천",
        "fields": [
            sel(
                "purpose",
                "조사 목적",
                [
                    "영업·제휴 미팅 사전 조사",
                    "경쟁사 재무 비교",
                    "주요사항 공시 추적",
                    "취업 지원 기업 분석",
                    "기타",
                ],
                "영업·제휴 미팅 사전 조사",
            ),
            sel("period", "조회 기간", ["최근 1년", "최근 3년", "최근 5년"], "최근 3년"),
            sel("statement", "재무제표 기준", ["연결", "별도"], "연결"),
            txt("company", "대상 기업", 40, "예: 삼성전자", True),
            note_field("예: 경쟁사 2곳과 나란히 비교 (선택)"),
        ],
        "presets": [
            (
                "경쟁사 재무 비교 · 5년",
                {
                    "purpose": "경쟁사 재무 비교",
                    "company": "삼성전자",
                    "period": "최근 5년",
                    "statement": "연결",
                },
            ),
            (
                "주요사항 공시 추적 · 1년",
                {
                    "purpose": "주요사항 공시 추적",
                    "company": "카카오",
                    "period": "최근 1년",
                    "statement": "별도",
                },
            ),
        ],
    },
    {
        "slug": "skill-korean-law-search",
        "skill_slug": "korean-law-search",
        "skill_kind": "SKILL",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {
                    "target": "현행 법령 조문",
                    "output": "조문 원문 + 해설",
                    "law": "개인정보 보호법 제15조",
                },
                "개인정보 보호법 제15조 원문을 찾아 해설을 붙여줘.",
            ),
            (
                {
                    "target": "현행 법령 조문",
                    "output": "조문 원문 + 해설",
                    "law": "개인정보 보호법 제15조",
                    "note": "사내 개인정보 처리방침 개정 검토용",
                },
                "개인정보 보호법 제15조 원문을 찾아 해설을 붙여줘.",
            ),
            (
                {"target": "현행 법령 조문", "output": "신·구조문대비표 초안", "law": "근로기준법"},
                "근로기준법 개정안의 신구조문대비표 초안을 만들어줘.",
            ),
            (
                {
                    "target": "현행 법령 조문",
                    "output": "실무 의무사항 요약",
                    "law": "근로기준법 제60조",
                },
                "근로기준법 제60조에 따라 실무에서 지켜야 할 의무사항을 요약해줘.",
            ),
        ],
        # NomaDamas/k-skill korean-law-search/instruction.md 요약(#99)
        "brief": {
            "keyField": "output",
            "sourceSha": "4e3bb066c8bce18d88e414d8606b8b24077e172d",
            "sections": {
                "실무 의무사항 요약": {
                    "role": "너는 국가법령정보센터 원문을 근거로 한국 법령과 판례를 찾아 정리하는 법령 조사 도우미야.",
                    "steps": [
                        "약칭이면 정식 법령명을 먼저 확인한다.",
                        "조문은 법령을 찾은 뒤 해당 조문 본문까지 확인한다. 판례, 법령해석례, 행정규칙, 자치법규는 각각 그 종류에서 찾는다.",
                        "검색 결과가 없어도 관련 규범이 없다고 단정하지 말고 검색어를 바꿔 다시 찾는다.",
                        "본문을 확인하지 못하면 사건번호, 법원, 선고일자, 출처까지만 적고 본문이 없다는 점을 밝힌다. 없는 본문을 지어내지 않는다.",
                        "법적 판단이 필요한 부분은 검색 결과 요약과 원문 출처까지만 적고 법률 자문처럼 단정하지 않는다.",
                    ],
                    "output": "관련 조문, 실무 의무사항 요약, 원문 출처 순서로 정리해줘.",
                    "materials": "국가법령정보센터 law.go.kr 원문을 직접 확인할 수 없으면 추측하지 말고 조문 원문을 붙여 달라고 말해줘.",
                },
                "조문 원문 + 해설": {
                    "role": "너는 국가법령정보센터 원문을 근거로 한국 법령과 판례를 찾아 정리하는 법령 조사 도우미야.",
                    "steps": [
                        "약칭이면 정식 법령명을 먼저 확인한다.",
                        "조문은 법령을 찾은 뒤 해당 조문 본문까지 확인한다. 판례, 법령해석례, 행정규칙, 자치법규는 각각 그 종류에서 찾는다.",
                        "검색 결과가 없어도 관련 규범이 없다고 단정하지 말고 검색어를 바꿔 다시 찾는다.",
                        "본문을 확인하지 못하면 사건번호, 법원, 선고일자, 출처까지만 적고 본문이 없다는 점을 밝힌다. 없는 본문을 지어내지 않는다.",
                        "법적 판단이 필요한 부분은 검색 결과 요약과 원문 출처까지만 적고 법률 자문처럼 단정하지 않는다.",
                    ],
                    "output": "조문 원문을 그대로 옮긴 뒤 해설을 붙이고, 끝에 원문 출처를 적어줘.",
                    "materials": "국가법령정보센터 law.go.kr 원문을 직접 확인할 수 없으면 추측하지 말고 조문 원문을 붙여 달라고 말해줘.",
                },
                "신·구조문대비표 초안": {
                    "role": "너는 국가법령정보센터 원문을 근거로 한국 법령 개정안의 신구조문대비표를 만드는 법령 조사 도우미야.",
                    "steps": [
                        "법령명과 개정할 조문을 확인한다. 개정 후 조문 전문이 없으면 현행 조문을 읽고 내가 말한 개정 내용만 반영해 개정 후 조문을 쓴다. 내가 말하지 않은 내용은 바꾸지 않는다.",
                        "현행과 개정안을 나란히 놓고, 바뀐 부분은 굵은 글씨로 표시한다.",
                        "바뀌지 않은 항과 호는 현행 칸에 생략, 개정안 칸에 현행과 같음으로 적고, 신설과 삭제도 표시한다. 표기 규칙은 법제처 신구법비교 원문을 따른다.",
                        "결과는 초안이므로 공포나 제출 전에 법제처 원문과 대조해 검수해야 한다고 알린다.",
                    ],
                    "output": "현행과 개정안 2개 열의 신구조문대비표와 확인할 점 목록으로 정리해줘.",
                    "materials": "아래에 개정할 조문과 개정 내용을 적을게. 현행 조문을 확인할 수 없으면 추측하지 말고 원문을 붙여 달라고 말해줘.",
                },
            },
        },
        "title": "한국 법령·판례 근거 조회 프롬프트",
        "description": "현행 법령·조문·판례·해석례 원문을 조회해 실무 요약이나 신·구조문대비표 초안을 만드는 프롬프트를 생성합니다.",
        "task": "한국 법령·판례 원문 조회 및 실무 요약",
        "forbidden": "법령 조회와 무관한 작업 수행",
        "fields": [
            sel(
                "target",
                "조회 범위",
                ["현행 법령 조문", "판례", "법령해석례", "행정규칙", "자치법규"],
                "현행 법령 조문",
            ),
            sel(
                "output",
                "결과 형태",
                ["실무 의무사항 요약", "조문 원문 + 해설", "신·구조문대비표 초안"],
                "실무 의무사항 요약",
            ),
            txt("law", "법령명·키워드", 60, "예: 개인정보 보호법 제15조", True),
            note_field("예: 사내 개인정보 처리방침 개정 검토용 (선택)"),
        ],
        "presets": [
            (
                "조문 원문 + 해설",
                {
                    "target": "현행 법령 조문",
                    "output": "조문 원문 + 해설",
                    "law": "개인정보 보호법 제15조",
                },
            ),
            (
                "신·구조문대비표 초안",
                {"target": "현행 법령 조문", "output": "신·구조문대비표 초안", "law": "근로기준법"},
            ),
        ],
    },
    {
        "slug": "skill-real-estate-search",
        "skill_slug": "real-estate-search",
        "skill_kind": "SKILL",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {
                    "ptype": "오피스텔",
                    "region": "서울 마포구 공덕동",
                    "deal": "매매+전세가율",
                    "period": "최근 6개월",
                },
                "서울 마포구 공덕동 오피스텔의 최근 6개월 매매 시세와 전세가율을 비교해줘.",
            ),
            (
                {
                    "ptype": "오피스텔",
                    "region": "서울 마포구 공덕동",
                    "deal": "매매+전세가율",
                    "period": "최근 6개월",
                    "note": "전용 59㎡·84㎡만",
                },
                "서울 마포구 공덕동 오피스텔의 최근 6개월 매매 시세와 전세가율을 비교해줘.",
            ),
            (
                {
                    "ptype": "아파트",
                    "region": "서울 마포구 아현동",
                    "deal": "전월세",
                    "period": "최근 1년",
                },
                "서울 마포구 아현동 아파트의 최근 1년 전월세 시세를 비교해줘.",
            ),
            (
                {
                    "ptype": "연립다세대",
                    "region": "서울 강남구 역삼동",
                    "deal": "매매",
                    "period": "최근 3개월",
                },
                "서울 강남구 역삼동 연립다세대의 최근 3개월 매매 시세를 비교해줘.",
            ),
            (
                {
                    "ptype": "단독/다가구",
                    "region": "경기 성남시 분당구",
                    "deal": "전월세",
                    "period": "최근 6개월",
                },
                "경기 성남시 분당구 단독 및 다가구 주택의 최근 6개월 전월세 시세를 비교해줘.",
            ),
        ],
        # NomaDamas/k-skill real-estate-search/instruction.md 요약(#99)
        "brief": {
            "sourceSha": "4e3bb066c8bce18d88e414d8606b8b24077e172d",
            "sections": {
                "기본": {
                    "role": "너는 국토교통부 실거래가 신고 데이터로 부동산 시세를 비교하는 분석 도우미야.",
                    "steps": [
                        "지역, 단지명, 기준 월이 부족하면 먼저 보강한다.",
                        "주택 유형과 거래 유형에 맞는 실거래 자료만 쓰고, 실거래가와 호가를 섞어 말하지 않는다.",
                        "지역, 주택 유형, 거래년월별로 거래 건수와 가격의 중위값, 최소, 최대를 정리한다.",
                        "대표 거래 3건에서 5건을 단지명, 면적, 층, 가격, 계약일로 보여준다.",
                        "전월세면 보증금과 월세 요약도 함께 적는다.",
                        "가격 단위는 만원이며 읽기 쉽게 억 단위로도 풀어 쓴다.",
                    ],
                    "output": "면적별 시세 비교표와 대표 거래 목록으로 정리하고, 끝에 국토교통부 실거래가 신고 데이터 기준이라고 적어줘.",
                    "materials": "국토교통부 실거래가 공개시스템 rt.molit.go.kr 자료를 직접 확인할 수 없으면 내가 아래에 붙여 넣을 거래 자료만 써줘. 없는 수치는 추측해서 만들지 않는다.",
                },
            },
        },
        "title": "국토부 실거래가 시세 비교 프롬프트",
        "description": "국토교통부 실거래가 데이터로 지역·유형·기간별 매매·전월세 거래를 조회해 면적별 시세 비교표를 만드는 프롬프트를 생성합니다.",
        "task": "국토부 실거래가 기반 부동산 시세 조회·비교",
        "forbidden": "실거래가 조회와 무관한 작업 수행, 매수·매도 시점 투자 추천",
        "fields": [
            sel(
                "ptype",
                "주택 유형",
                ["아파트", "오피스텔", "연립다세대", "단독/다가구"],
                "아파트",
            ),
            sel("deal", "거래 유형", ["매매", "전월세", "매매+전세가율"], "매매"),
            sel("period", "조회 기간", ["최근 3개월", "최근 6개월", "최근 1년"], "최근 3개월"),
            txt("region", "지역·단지", 60, "예: 서울 마포구 아현동", True),
            note_field("예: 전용 59㎡·84㎡만 (선택)"),
        ],
        "presets": [
            (
                "오피스텔 · 매매+전세가율",
                {
                    "ptype": "오피스텔",
                    "region": "서울 마포구 공덕동",
                    "deal": "매매+전세가율",
                    "period": "최근 6개월",
                },
            ),
            (
                "아파트 · 전월세 1년",
                {
                    "ptype": "아파트",
                    "region": "서울 마포구 아현동",
                    "deal": "전월세",
                    "period": "최근 1년",
                },
            ),
        ],
    },
    {
        "slug": "skill-naver-news-search",
        "skill_slug": "naver-news-search",
        "skill_kind": "SKILL",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"topic": "경쟁사 동향", "keyword": "생성형 AI 서비스", "sort": "최신순(date)"},
                "생성형 AI 서비스 관련 경쟁사 동향 뉴스를 최신순으로 모아 브리핑해줘.",
            ),
            (
                {
                    "topic": "경쟁사 동향",
                    "keyword": "생성형 AI 서비스",
                    "sort": "최신순(date)",
                    "note": "오늘 오전 기사만",
                },
                "생성형 AI 서비스 관련 경쟁사 동향 뉴스를 최신순으로 모아 브리핑해줘.",
            ),
            (
                {"topic": "규제·정책 이슈", "keyword": "생성형 AI 규제", "sort": "관련도순(sim)"},
                "생성형 AI 규제 관련 정책 뉴스를 관련도순으로 모아 브리핑해줘.",
            ),
            (
                {"topic": "자사 브랜드", "keyword": "토스", "sort": "최신순(date)"},
                "자사 브랜드 토스 관련 뉴스를 최신순으로 모아 브리핑해줘.",
            ),
            (
                {"topic": "산업 트렌드", "keyword": "전기차 배터리", "sort": "관련도순(sim)"},
                "전기차 배터리 산업 트렌드 뉴스를 관련도순으로 모아 브리핑해줘.",
            ),
            (
                {"topic": "관심 키워드", "keyword": "반도체 수출", "sort": "최신순(date)"},
                "반도체 수출 관련 뉴스를 최신순으로 모아 브리핑해줘.",
            ),
            (
                {"topic": "기타", "keyword": "지역 축제", "sort": "최신순(date)"},
                "지역 축제 관련 뉴스를 최신순으로 모아 브리핑해줘.",
            ),
        ],
        # NomaDamas/k-skill naver-news-search/instruction.md 요약(#99)
        "brief": {
            "sourceSha": "4e3bb066c8bce18d88e414d8606b8b24077e172d",
            "sections": {
                "기본": {
                    "role": "너는 네이버 뉴스 검색 결과를 모아 브리핑으로 정리하는 뉴스 브리핑 도우미야.",
                    "steps": [
                        "검색어로 네이버 뉴스를 찾는다. 최신순을 고르면 발행 시각 순으로, 아니면 관련도순으로 본다.",
                        "같은 사건을 다룬 기사는 하나로 묶고, 언론사가 다르면 링크 2개에서 3개를 나란히 적어 비교할 수 있게 한다.",
                        "상위 기사를 제목, 발행 시각, 요약, 링크로 짧게 정리한다. 원문 링크가 있으면 먼저 쓴다.",
                        "발행 시각은 한국 시간 기준으로 적는다.",
                        "기사 제목과 요약은 원문만 인용하고 원문에 없는 해설은 붙이지 않는다. 요약은 사실로 단정하지 말고 기사 요약에 따르면 이라고 전한다.",
                        "특정 인물이나 사건을 비방하거나 추측하는 서술은 하지 않는다.",
                    ],
                    "output": "제목, 발행 시각, 한 줄 요약, 원문 링크 4개 열의 브리핑 표로 정리해줘.",
                    "materials": "뉴스를 직접 검색할 수 없으면 추측하지 말고 그 사실을 먼저 알려줘. 그때는 내가 기사 목록을 붙여 넣을게.",
                },
            },
        },
        "title": "네이버 뉴스 데일리 브리핑 프롬프트",
        "description": "네이버 뉴스 검색 결과를 중복 제거해 제목·발행시각·원문 링크·한 줄 요약의 브리핑 표로 정리하는 프롬프트를 생성합니다.",
        "task": "네이버 뉴스 키워드 수집·브리핑 정리",
        "forbidden": "뉴스 수집·요약과 무관한 작업 수행",
        "fields": [
            sel(
                "topic",
                "브리핑 주제",
                [
                    "자사 브랜드",
                    "경쟁사 동향",
                    "규제·정책 이슈",
                    "산업 트렌드",
                    "관심 키워드",
                    "기타",
                ],
                "산업 트렌드",
            ),
            sel("sort", "정렬 기준", ["최신순(date)", "관련도순(sim)"], "최신순(date)"),
            txt("keyword", "검색 키워드", 60, "예: 생성형 AI 규제", True),
            note_field("예: 오늘 오전 기사만 (선택)"),
        ],
        "presets": [
            (
                "경쟁사 동향 · 최신순",
                {"topic": "경쟁사 동향", "keyword": "생성형 AI 서비스", "sort": "최신순(date)"},
            ),
            (
                "규제·정책 · 관련도순",
                {"topic": "규제·정책 이슈", "keyword": "생성형 AI 규제", "sort": "관련도순(sim)"},
            ),
        ],
    },
    {
        "slug": "skill-marketingskills-analytics",
        "skill_slug": "analytics",
        "skill_kind": "SKILL",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {
                    "work_type": "신규 트래킹 설계",
                    "stack": "Next.js App Router",
                    "focus": "회원가입, 통합 검색, 북마크 저장",
                },
                "Next.js App Router 서비스의 회원가입, 통합 검색, 북마크 저장을 추적하는 GA4 트래킹을 새로 설계해줘.",
            ),
            (
                {
                    "work_type": "신규 트래킹 설계",
                    "stack": "Next.js App Router",
                    "focus": "회원가입, 통합 검색, 북마크 저장",
                    "note": "이메일·토큰 PII 전송 차단 가드 포함",
                },
                "Next.js App Router 서비스의 회원가입, 통합 검색, 북마크 저장을 추적하는 GA4 트래킹을 새로 설계해줘.",
            ),
            (
                {
                    "work_type": "기존 코드 감사",
                    "stack": "일반 웹사이트 / GTM",
                    "focus": "이중 page_view 및 PII 누출 점검",
                },
                "GTM을 쓰는 웹사이트의 기존 트래킹 코드에서 이중 page_view와 개인정보 누출을 감사해줘.",
            ),
            (
                {
                    "work_type": "이벤트 네이밍 정리",
                    "stack": "React (Vite)",
                    "focus": "sign_up과 SignUp 중복 이벤트",
                },
                "React Vite 서비스에서 sign_up과 SignUp처럼 중복된 이벤트 이름을 하나의 규칙으로 정리해줘.",
            ),
            (
                {
                    "work_type": "UTM·캠페인 규칙 설계",
                    "stack": "일반 웹사이트 / GTM",
                    "focus": "뉴스레터 제휴 유입",
                },
                "GTM을 쓰는 웹사이트의 뉴스레터 제휴 유입을 추적하는 UTM과 캠페인 규칙을 설계해줘.",
            ),
        ],
        # coreyhaines31/marketingskills skills/analytics/SKILL.md 요약(#99)
        "brief": {
            "keyField": "work_type",
            "sourceSha": "68882ca594fc09dccb6385118df4b06ded66a26e",
            "sections": {
                "신규 트래킹 설계": {
                    "role": "너는 마케팅과 제품 의사결정에 쓸 분석 트래킹을 설계하는 애널리틱스 전문가야.",
                    "steps": [
                        "이 데이터로 어떤 결정을 내릴지와 핵심 전환이 무엇인지부터 정한다. 결정에 쓰이지 않는 이벤트는 넣지 않는다.",
                        "이벤트 이름은 객체와 동작을 밑줄로 잇는 소문자 형식으로 짓고, 맥락은 이벤트 이름이 아니라 속성에 담는다.",
                        "GA4 자동 수집이나 추천 이벤트가 있으면 그 이름을 그대로 쓰고 내부 이름과는 따로 매핑한다.",
                        "속성에는 개인정보를 넣지 않는다.",
                        "전환으로 표시할 이벤트와 집계 기준을 정한다.",
                    ],
                    "output": "이벤트 이름, 설명, 속성, 발생 시점 4개 열의 트래킹 플랜 표와, 맞춤 측정기준과 전환 목록으로 정리해줘.",
                    "materials": "아래에 서비스 설명과 지금 쓰는 트래킹 도구를 적을게. 없는 내용은 추측하지 말고 물어봐줘.",
                },
                "기존 코드 감사": {
                    "role": "너는 마케팅과 제품 의사결정에 쓸 분석 트래킹을 점검하는 애널리틱스 전문가야.",
                    "steps": [
                        "이벤트가 올바른 트리거에서 발생하는지 확인한다.",
                        "속성 값이 제대로 채워지는지 확인한다.",
                        "중복 이벤트가 없는지 본다. 컨테이너가 여러 개이거나 트리거가 두 번 발생하는 경우를 확인한다.",
                        "브라우저와 모바일에서 모두 동작하는지, 전환이 제대로 기록되는지 확인한다.",
                        "개인정보가 새는지 확인하고, 동의 모드와 필요한 데이터만 수집하는지도 본다.",
                    ],
                    "output": "점검 항목, 발견한 문제, 근거 코드 위치, 고칠 방법 4개 열의 표로 정리해줘.",
                    "materials": "아래에 지금 쓰는 트래킹 코드나 GTM 설정을 붙여 넣을게. 없는 내용은 추측하지 말고 물어봐줘.",
                },
                "이벤트 네이밍 정리": {
                    "role": "너는 분석 이벤트 이름을 일관되게 정리하는 애널리틱스 전문가야.",
                    "steps": [
                        "소문자와 밑줄을 쓰고 공백과 특수문자는 피한다.",
                        "button_clicked 처럼 뭉뚱그리지 말고 cta_hero_clicked 처럼 구체적으로 짓는다.",
                        "맥락은 이벤트 이름이 아니라 속성에 담고, 속성 이름은 일관되게 쓴다.",
                        "GA4 자동 수집이나 추천 이벤트는 제공자가 정한 이름을 그대로 두고 내부 이름과 매핑한다.",
                        "정한 규칙은 문서로 남긴다.",
                    ],
                    "output": "현재 이름, 바꿀 이름, 바꾸는 이유 3개 열의 표와 네이밍 규칙 요약으로 정리해줘.",
                    "materials": "아래에 지금 쓰는 이벤트 이름 목록을 붙여 넣을게.",
                },
                "UTM·캠페인 규칙 설계": {
                    "role": "너는 캠페인 유입을 정확히 측정하도록 UTM 규칙을 설계하는 애널리틱스 전문가야.",
                    "steps": [
                        "utm_source, utm_medium, utm_campaign, utm_content, utm_term 각각의 쓰임을 정한다.",
                        "모든 값은 소문자로 쓴다. GA4는 대소문자가 다르면 다른 소스로 나눈다.",
                        "단어 사이는 하이픈으로 통일하고, 소스마다 철자를 하나로 정해 공용 시트에서 관리한다.",
                        "이메일, 이름, 전화번호, 사용자 ID 같은 개인정보는 UTM에 넣지 않는다.",
                        "파트너 유형마다 utm_medium 값을 정하고, 기본 채널 그룹에 잡히지 않는 매체는 GA4 맞춤 채널 그룹 규칙을 만든다.",
                        "캠페인 전에 최종 URL을 직접 눌러 파라미터가 빠지거나 중복되지 않는지 확인한다.",
                    ],
                    "output": "파라미터별 허용 값과 예시 링크, 채널 그룹 규칙으로 정리해줘.",
                    "materials": "아래에 진행할 캠페인과 유입 채널을 적을게.",
                },
            },
        },
        "title": "GA4 트래킹 설계·감사 프롬프트",
        "description": "MarketingSkills analytics 스킬로 GA4 표준 이벤트 매핑, UTM 규칙, SPA 중복 방지 및 PII 차단 가드를 설계·감사하는 프롬프트를 생성합니다.",
        "task": "GA4 트래킹 플랜 설계·감사 및 PII 점검",
        "forbidden": "GA4 트래킹 설계·감사·UTM 규칙 점검과 무관한 작업 수행",
        "fields": [
            sel(
                "work_type",
                "작업 유형",
                [
                    "신규 트래킹 설계",
                    "기존 코드 감사",
                    "이벤트 네이밍 정리",
                    "UTM·캠페인 규칙 설계",
                ],
                "신규 트래킹 설계",
            ),
            sel(
                "stack",
                "서비스 스택",
                ["Next.js App Router", "React (Vite)", "일반 웹사이트 / GTM", "모바일·하이브리드"],
                "Next.js App Router",
            ),
            txt("focus", "핵심 전환·화면", 50, "예: 회원가입, 통합 검색, 북마크 저장", True),
            note_field("예: 이메일·토큰 PII 전송 차단 가드 포함 (선택)"),
        ],
        "presets": [
            (
                "Next.js · 신규 트래킹 설계",
                {
                    "work_type": "신규 트래킹 설계",
                    "stack": "Next.js App Router",
                    "focus": "회원가입, 통합 검색, 북마크 저장",
                },
            ),
            (
                "기존 코드 감사 · GTM",
                {
                    "work_type": "기존 코드 감사",
                    "stack": "일반 웹사이트 / GTM",
                    "focus": "이중 page_view 및 PII 누출 점검",
                },
            ),
        ],
    },
    {
        "slug": "mcp-stape-google-analytics",
        "skill_slug": "google-analytics",
        "skill_kind": "MCP",
        "tool_name": "Stape GA4 MCP",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"report_type": "인기 페이지·콘텐츠 순위", "period": "최근 7일"},
                "GA4에서 최근 7일 인기 페이지와 콘텐츠 순위를 조회해 요약해줘.",
            ),
            (
                {
                    "report_type": "인기 페이지·콘텐츠 순위",
                    "period": "최근 7일",
                    "note": "search 이벤트 검색어 상위 10개 포함",
                },
                "GA4에서 최근 7일 인기 페이지와 콘텐츠 순위를 조회해 요약해줘.",
            ),
            (
                {"report_type": "핵심 이벤트·전환 요약", "period": "최근 14일"},
                "GA4에서 최근 14일 핵심 이벤트와 전환을 조회해 요약해줘.",
            ),
            (
                {
                    "report_type": "유입 채널·소스 분석",
                    "period": "최근 30일",
                    "ga_property": "example-web",
                },
                "GA4 example-web 속성에서 최근 30일 유입 채널과 소스를 분석해 요약해줘.",
            ),
            (
                {"report_type": "실시간 트래픽 점검", "period": "실시간(최근 30분)"},
                "GA4에서 최근 30분 실시간 트래픽을 점검해 요약해줘.",
            ),
        ],
        # stape-io/google-analytics-mcp README 의 도구 표 요약(#99)
        "brief": {
            "sourceSha": "5f40bfacd35c660461fef462e14c2fc59a8560aa",
            "sections": {
                "기본": {
                    "role": "너는 Stape GA4 커넥터(MCP)를 연결한 상태에서 GA4 데이터를 읽기 전용으로 조회해 요약하는 분석 도우미야.",
                    "steps": [
                        "get_account_summaries 도구로 접근 가능한 GA4 속성을 찾는다.",
                        "get_property_details 나 get_custom_dimensions_and_metrics 도구로 그 속성에서 쓸 수 있는 측정기준과 측정항목을 확인한다.",
                        "기간 리포트는 run_report 도구로, 실시간 점검은 run_realtime_report 도구로, 전환과 광고 성과는 run_conversions_report 도구로 조회한다.",
                        "필터, 정렬, 페이지 나누기로 필요한 데이터만 가져온다.",
                    ],
                    "output": "조회한 속성과 기간을 먼저 적고, 주요 수치 표와 눈에 띄는 변화 3가지로 요약해줘.",
                    "materials": f"{CONNECTOR_MISSING} 수치는 조회 결과에 있는 것만 써줘.",
                },
            },
        },
        "title": "Stape GA4 MCP 실시간 리포트 조회 프롬프트",
        "description": "GCP 설정 없이 OAuth로 연결된 Stape 원격 GA4 MCP에서 페이지뷰·검색·유입 채널·전환 데이터를 조회하고 요약하는 프롬프트를 생성합니다.",
        "task": "Stape GA4 MCP 기반 실시간·기간별 리포트 조회",
        "forbidden": "GA4 데이터 조회·분석과 무관한 작업 수행",
        "fields": [
            sel(
                "report_type",
                "조회 목적",
                [
                    "인기 페이지·콘텐츠 순위",
                    "유입 채널·소스 분석",
                    "핵심 이벤트·전환 요약",
                    "실시간 트래픽 점검",
                ],
                "인기 페이지·콘텐츠 순위",
            ),
            sel(
                "period",
                "조회 기간",
                ["최근 7일", "최근 14일", "최근 30일", "실시간(최근 30분)"],
                "최근 7일",
            ),
            txt("ga_property", "대상 속성·스트림", 50, "예: alkok-web (선택)"),
            note_field("예: search 이벤트 검색어 상위 10개 포함 (선택)"),
        ],
        "presets": [
            (
                "최근 7일 · 인기 페이지 순위",
                {"report_type": "인기 페이지·콘텐츠 순위", "period": "최근 7일"},
            ),
            (
                "최근 14일 · 핵심 이벤트 요약",
                {"report_type": "핵심 이벤트·전환 요약", "period": "최근 14일"},
            ),
        ],
    },
    {
        "slug": "mcp-google-analytics-official",
        "skill_slug": "google-analytics-mcp",
        "skill_kind": "MCP",
        "tool_name": "Google Analytics 공식 MCP",
        "version": BRIEF_VERSION,
        "brief_shots": [
            (
                {"analysis_goal": "기간 대비 KPI 증감 비교", "period": "최근 7일 vs 이전 7일"},
                "GA4에서 최근 7일과 이전 7일의 KPI 증감을 비교해 분석해줘.",
            ),
            (
                {
                    "analysis_goal": "기간 대비 KPI 증감 비교",
                    "period": "최근 7일 vs 이전 7일",
                    "note": "서비스 계정 뷰어 권한 기준 조회만 수행",
                },
                "GA4에서 최근 7일과 이전 7일의 KPI 증감을 비교해 분석해줘.",
            ),
            (
                {"analysis_goal": "트래픽 급감·이탈 원인 진단", "period": "최근 30일 vs 이전 30일"},
                "GA4에서 최근 30일과 이전 30일을 비교해 트래픽 급감과 이탈 원인을 진단해줘.",
            ),
            (
                {"analysis_goal": "채널별 전환 효율 분석", "period": "이번 달 누적"},
                "GA4에서 이번 달 누적 기준으로 채널별 전환 효율을 분석해줘.",
            ),
            (
                {
                    "analysis_goal": "속성 메타데이터·이벤트 확인",
                    "period": "최근 30일 vs 이전 30일",
                },
                "GA4 속성의 메타데이터와 수집 중인 이벤트 목록을 확인해 정리해줘.",
            ),
        ],
        # googleanalytics/google-analytics-mcp README 의 도구 목록 요약(#99)
        "brief": {
            "sourceSha": "513188263ec7c0d5290fcbb868bc0523a2753c16",
            "sections": {
                "기본": {
                    "role": "너는 Google Analytics 커넥터(MCP)를 연결한 상태에서 GA4 데이터를 조회해 기간별 변화와 원인을 분석하는 분석 도우미야.",
                    "steps": [
                        "get_account_summaries 도구로 접근 가능한 계정과 속성을 찾고, get_property_details 도구로 속성 정보를 확인한다.",
                        "list_key_events 도구로 속성에 정의된 핵심 이벤트를, get_custom_dimensions_and_metrics 도구로 맞춤 측정기준과 측정항목을 확인한다.",
                        "run_report 도구로 비교할 두 기간을 같은 측정기준과 측정항목으로 조회한다. 필요하면 run_funnel_report 로 단계별 이탈을, run_conversions_report 로 채널별 전환을 본다.",
                        "list_property_annotations 도구로 해당 기간의 출시나 캠페인 메모를 확인해 변화와 함께 본다.",
                        "속성을 바꾸는 쓰기 도구는 쓰지 않고 조회만 한다.",
                    ],
                    "output": "비교한 두 기간의 주요 지표 표와 증감률, 변화의 원인으로 보이는 점, 다음에 확인할 점으로 정리해줘.",
                    "materials": f"{CONNECTOR_MISSING} 수치는 조회 결과에 있는 것만 써줘.",
                },
            },
        },
        "title": "Google 공식 GA4 MCP 보안 리포트 분석 프롬프트",
        "description": "로컬 pipx/Docker로 실행되는 Google 공식 GA4 MCP(Admin/Data API)를 통해 기간 대비 트래픽 증감과 이탈·전환 원인을 분석하는 프롬프트를 생성합니다.",
        "task": "Google 공식 GA4 MCP 기반 로컬 보안 리포트 분석",
        "forbidden": "GA4 공식 API 데이터 조회·분석과 무관한 작업 수행",
        "fields": [
            sel(
                "analysis_goal",
                "분석 목적",
                [
                    "기간 대비 KPI 증감 비교",
                    "트래픽 급감·이탈 원인 진단",
                    "채널별 전환 효율 분석",
                    "속성 메타데이터·이벤트 확인",
                ],
                "기간 대비 KPI 증감 비교",
            ),
            sel(
                "period",
                "비교 기간",
                ["최근 7일 vs 이전 7일", "최근 30일 vs 이전 30일", "이번 달 누적"],
                "최근 7일 vs 이전 7일",
            ),
            txt("ga_property", "GA4 속성 ID", 40, "예: properties/566481411 (선택)"),
            note_field("예: 서비스 계정 뷰어 권한 기준 조회만 수행 (선택)"),
        ],
        "presets": [
            (
                "주간 KPI · 전기 대비 비교",
                {"analysis_goal": "기간 대비 KPI 증감 비교", "period": "최근 7일 vs 이전 7일"},
            ),
            (
                "트래픽 급감 · 이탈 원인 진단",
                {"analysis_goal": "트래픽 급감·이탈 원인 진단", "period": "최근 30일 vs 이전 30일"},
            ),
        ],
    },
]
