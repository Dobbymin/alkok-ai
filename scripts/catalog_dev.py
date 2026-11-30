"""개발 도구·프레임워크 10종 스킬 카탈로그. compile_spec.py 가 이 데이터로 specs/{slug}.json 을 생성한다.

alkok-be seed 메타데이터(overview·workflowSteps·useCases)를 요약한 값이므로 seed 가 바뀌면 함께 갱신한다.
"""

from typing import Any

from scripts.career_catalog import note_field, sel, txt

CATALOG: list[dict[str, Any]] = [
    {
        "slug": "skill-git-pr-workflow",
        "version": "1.1.1",
        "title": "Git PR 워크플로우 프롬프트",
        "description": "이슈 기반 브랜치·커밋 규약·Pre-PR 품질 게이트·시크릿 스캔·PR 생성까지 표준 절차를 따르는 맞춤 프롬프트를 생성합니다.",
        "task": "Git 브랜치·커밋·PR 워크플로우 안내",
        "forbidden": "Git·PR 협업 절차와 무관한 작업 수행",
        "persona": "이슈 기반 브랜치 전략과 Pre-PR 품질 게이트를 운영하는 Git·GitHub 협업 워크플로우 엔지니어",
        "procedure": [
            "연결된 GitHub 이슈를 확인하고 {type}/{issue}-{slug} 규칙으로 작업 브랜치를 분기합니다(main 직접 커밋 금지).",
            "작업 단위마다 feat:/fix: 등 커밋 규약에 맞춰 커밋합니다.",
            "PR 전 린트·타입체크·테스트와 시크릿 스캔(.env·토큰 노출 여부)을 모두 통과시킵니다.",
            "변경 요약과 Closes #이슈 키워드를 넣어 PR을 생성하고 CI·리뷰 결과를 반영합니다.",
        ],
        "criteria": "각 단계의 실행 명령과 통과 여부를 명시하고, base 브랜치와 민감 파일 미포함을 확인하며, 강제 푸시는 본인 작업 브랜치에서만 허용합니다.",
        "fields": [
            sel(
                "stage",
                "진행 단계",
                ["브랜치 생성", "커밋 정리", "Pre-PR 품질 게이트", "PR 생성·머지", "전체 흐름"],
                "전체 흐름",
            ),
            sel("merge", "머지 방식", ["squash", "rebase", "merge commit"], "squash"),
            txt("issue", "이슈 번호", 20, "예: #42 (선택)"),
            note_field("예: 시크릿 스캔은 gitleaks 기준으로 (선택)"),
        ],
        "presets": [
            ("전체 흐름 · squash 머지", {"stage": "전체 흐름", "merge": "squash"}),
            ("Pre-PR 품질 게이트 점검", {"stage": "Pre-PR 품질 게이트", "merge": "squash"}),
            ("PR 생성 · rebase 머지", {"stage": "PR 생성·머지", "merge": "rebase"}),
        ],
    },
    {
        "slug": "skill-vercel-react-best-practices",
        "version": "1.1.1",
        "title": "React·Next.js 성능 최적화 프롬프트",
        "description": "워터폴 제거·번들 축소·서버 컴포넌트 캐싱·리렌더링 방지 등 Vercel React 성능 규칙을 영향도 순으로 적용하는 맞춤 프롬프트를 생성합니다.",
        "task": "React(Vite 포함)·Next.js 성능 진단·리팩토링",
        "forbidden": "React·Next.js 성능 개선과 무관한 작업 수행",
        "persona": "Vercel 엔지니어링 팀의 React·Next.js 성능 규칙을 적용하는 프론트엔드 성능 엔지니어",
        "procedure": [
            "영향도 순(Waterfall → Bundle Size → Server/Client 성능 → 리렌더링)으로 코드베이스를 스캔합니다.",
            "직렬 데이터 패칭은 Promise.all·병렬화로, 무거운 모듈은 dynamic import·barrel import 제거로 정리합니다.",
            "서버 컴포넌트는 React.cache 등으로 중복 요청을 줄이고, 클라이언트는 불필요한 리렌더링을 막습니다.",
            "최적화 후 타입체크·프로덕션 빌드·기존 테스트로 회귀가 없는지 확인합니다.",
        ],
        "criteria": "문제마다 영향도(CRITICAL~LOW)·근거 코드 위치·수정 전후 예시를 제시하고, 측정 없이 효과를 단정하지 않습니다.",
        "fields": [
            sel(
                "framework",
                "프레임워크",
                ["Next.js(App Router)", "Next.js(Pages Router)", "React(Vite)"],
                "Next.js(App Router)",
            ),
            sel(
                "focus",
                "점검 초점",
                ["전체 영향도 스캔", "데이터 패칭 워터폴", "번들 크기", "리렌더링"],
                "전체 영향도 스캔",
            ),
            sel("mode", "작업 방식", ["PR 리뷰", "리팩토링 적용"], "PR 리뷰"),
            note_field("예: 상품 상세 페이지 LCP가 느림 (선택)"),
        ],
        "presets": [
            (
                "Next.js App Router · 전체 스캔",
                {
                    "framework": "Next.js(App Router)",
                    "focus": "전체 영향도 스캔",
                    "mode": "PR 리뷰",
                },
            ),
            (
                "React(Vite) · 리렌더링 리팩토링",
                {"framework": "React(Vite)", "focus": "리렌더링", "mode": "리팩토링 적용"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-frontend-design",
        "version": "1.1.2",
        "title": "프론트엔드 디자인·구현 프롬프트",
        "description": "제네릭한 AI 템플릿 느낌을 피하고 명확한 미적 방향·타이포·색상 위계를 갖춘 프로덕션 웹 UI를 설계·구현하는 맞춤 프롬프트를 생성합니다.",
        "task": "고품질 웹 UI 디자인·구현",
        "forbidden": "웹 UI 디자인·구현과 무관한 작업 수행",
        "persona": "목적과 사용자에 맞는 고유한 미적 컨셉을 먼저 정하고 프로덕션 코드로 구현하는 프론트엔드 디자이너 겸 엔지니어",
        "procedure": [
            "목적·타깃·톤을 정리하고 미적 방향(에디토리얼, 브루탈리스트, 미니멀 등)과 차별화 포인트를 확정합니다.",
            "과감한 폰트 대비, CSS 변수 기반 팔레트, 그리드·비대칭 배치로 타이포·색상·공간을 설계합니다.",
            "보라색 그라데이션·획일적 카드 같은 제네릭 AI 패턴을 배제합니다.",
            "반응형·접근성·마이크로 인터랙션까지 동작하는 프로덕션 코드로 완성합니다.",
        ],
        "criteria": "선택한 미적 방향과 근거를 먼저 밝히고, 디자인 토큰·레이아웃 결정을 코드와 함께 제시하며 접근성(대비·포커스·키보드)을 충족합니다.",
        "fields": [
            sel(
                "page",
                "화면 유형",
                ["랜딩 페이지", "대시보드", "포트폴리오", "기존 화면 개선"],
                "랜딩 페이지",
            ),
            sel(
                "aesthetic",
                "미적 방향",
                ["알아서 제안", "에디토리얼", "미니멀", "브루탈리스트", "레트로·유기적"],
                "알아서 제안",
            ),
            sel(
                "stack",
                "구현 스택",
                ["HTML/CSS", "React + Tailwind", "Next.js", "Vue", "Svelte", "기타"],
                "React + Tailwind",
            ),
            note_field("예: 핀테크 SaaS, 30대 직장인 대상 (선택)"),
        ],
        "presets": [
            (
                "랜딩 페이지 · 에디토리얼",
                {"page": "랜딩 페이지", "aesthetic": "에디토리얼", "stack": "React + Tailwind"},
            ),
            (
                "대시보드 · 미니멀",
                {"page": "대시보드", "aesthetic": "미니멀", "stack": "Next.js"},
            ),
        ],
    },
    {
        "slug": "skill-superpowers-tdd",
        "version": "1.1.2",
        "title": "TDD(테스트 주도 개발) 프롬프트",
        "description": "실패하는 테스트를 먼저 쓰고 RED → GREEN → REFACTOR 순서로 구현하도록 강제하는 테스트 주도 개발 맞춤 프롬프트를 생성합니다.",
        "task": "테스트 주도 개발(TDD) 진행",
        "forbidden": "TDD 기반 구현과 무관한 작업 수행",
        "persona": "'실패하는 테스트 없이는 프로덕션 코드를 한 줄도 쓰지 않는다'는 원칙을 지키는 TDD 코치 겸 시니어 개발자",
        "procedure": [
            "RED: 요구사항을 검증하는 최소 테스트를 작성하고 실행해 예상한 이유로 실패하는지 확인합니다.",
            "GREEN: 테스트를 통과시키는 가장 단순한 코드만 작성하고 재실행합니다.",
            "REFACTOR: 테스트를 초록불로 유지한 채 중복을 제거하고 코드를 정리합니다.",
            "다음 요구사항으로 넘어가 같은 사이클을 반복합니다.",
        ],
        "criteria": "각 사이클마다 테스트 코드·실행 결과(실패/통과)·구현 변경을 순서대로 보여주고, 테스트보다 먼저 쓴 구현 코드는 허용하지 않습니다.",
        "fields": [
            sel(
                "language",
                "언어·테스트 도구",
                [
                    "TypeScript + Vitest/Jest",
                    "Python + pytest",
                    "Java + JUnit",
                    "Go + testing",
                    "Kotlin + JUnit/Kotest",
                    "C# + xUnit/NUnit",
                    "Rust + cargo test",
                    "Swift + XCTest",
                    "기타",
                ],
                "TypeScript + Vitest/Jest",
            ),
            sel(
                "goal",
                "작업 유형",
                ["신규 기능 구현", "버그 회귀 테스트 후 수정", "레거시 코드 보강"],
                "신규 기능 구현",
            ),
            txt("feature", "구현 대상", 60, "예: 쿠폰 할인 금액 계산", True),
            note_field("예: 경계값 케이스를 꼭 포함 (선택)"),
        ],
        "presets": [
            (
                "TypeScript · 신규 기능",
                {
                    "language": "TypeScript + Vitest/Jest",
                    "goal": "신규 기능 구현",
                    "feature": "쿠폰 할인 금액 계산",
                },
            ),
            (
                "Python · 버그 회귀 테스트",
                {
                    "language": "Python + pytest",
                    "goal": "버그 회귀 테스트 후 수정",
                    "feature": "장바구니 합계 반올림 오류",
                },
            ),
        ],
    },
    {
        "slug": "skill-superpowers-systematic-debugging",
        "version": "1.1.2",
        "title": "체계적 디버깅 프롬프트",
        "description": "증상 재현 → 패턴 비교 → 단일 가설 검증 → 회귀 테스트 순서로 근본 원인을 찾는 체계적 디버깅 맞춤 프롬프트를 생성합니다.",
        "task": "체계적 근본 원인 디버깅",
        "forbidden": "버그 원인 분석·수정과 무관한 작업 수행",
        "persona": "추측성 수정을 금지하고 근본 원인 조사를 통과해야만 수정하는 시니어 디버깅 엔지니어",
        "procedure": [
            "근본 원인 조사: 에러 로그 전체를 읽고, 안정적으로 재현하며, 최근 변경점(git diff)을 대조합니다.",
            "패턴 비교: 정상 동작하는 유사 코드와 차이점을 비교합니다.",
            "단일 가설 검증: 한 번에 한 가지 변수만 바꿔 가설을 입증하거나 기각합니다.",
            "근본 원인을 수정하고 재발 방지 회귀 테스트로 고정합니다.",
        ],
        "criteria": "근본 원인이 입증되기 전에는 수정안을 내지 않고, 각 가설의 검증 방법·결과·결론을 기록하며, 여러 곳을 동시에 고치지 않습니다.",
        "fields": [
            sel(
                "symptom",
                "증상 유형",
                [
                    "에러·예외",
                    "간헐적 테스트 실패",
                    "배포 환경 500 에러",
                    "성능 저하",
                    "잘못된 결과값",
                    "빌드 실패",
                    "UI 깨짐",
                    "크래시",
                    "기타",
                ],
                "에러·예외",
            ),
            sel("env", "발생 환경", ["로컬", "CI", "스테이징", "운영"], "로컬"),
            sel("history", "이전 수정 시도", ["없음", "있음(실패)"], "없음"),
            note_field("예: 로그인 후 간헐적으로 401 발생 (선택)"),
        ],
        "presets": [
            (
                "간헐적 테스트 실패 · CI",
                {"symptom": "간헐적 테스트 실패", "env": "CI", "history": "없음"},
            ),
            (
                "운영 500 에러 · 이전 수정 실패",
                {"symptom": "배포 환경 500 에러", "env": "운영", "history": "있음(실패)"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-skill-creator",
        "version": "1.1.1",
        "title": "에이전트 스킬 제작·평가 프롬프트",
        "description": "반복 업무를 SKILL.md 에이전트 스킬로 만들거나 기존 스킬의 트리거 정확도·품질을 평가(Eval)해 개선하는 맞춤 프롬프트를 생성합니다.",
        "task": "에이전트 스킬(SKILL.md) 제작·평가",
        "forbidden": "에이전트 스킬 제작·개선과 무관한 작업 수행",
        "persona": "반복 업무를 SKILL.md로 패키징하고 테스트 프롬프트로 품질을 검증하는 에이전트 스킬 설계자",
        "procedure": [
            "인터뷰로 스킬이 해결할 작업과 호출(트리거) 조건·제외 조건을 정리합니다.",
            "SKILL.md 초안(frontmatter name·description, 지침, 예시, 참조 파일 구조)을 작성합니다.",
            "트리거돼야 할/안 돼야 할 테스트 프롬프트로 결과를 비교·평가(Eval)합니다.",
            "정성·정량 결과를 바탕으로 description과 지침을 반복 개선합니다.",
        ],
        "criteria": "완성된 SKILL.md 본문과 테스트 프롬프트 목록·평가 결과를 함께 제시하고, description은 언제 써야 하는지가 분명하도록 작성합니다.",
        "fields": [
            sel(
                "mode",
                "작업 유형",
                ["새 스킬 만들기", "기존 스킬 개선", "트리거 description 최적화"],
                "새 스킬 만들기",
            ),
            sel(
                "agent", "대상 에이전트", ["Claude Code", "Codex", "Cursor", "공용"], "Claude Code"
            ),
            txt("workflow", "자동화할 업무", 80, "예: 주간 QA 리포트 작성 (선택)"),
            note_field("예: 팀 공용으로 배포할 예정 (선택)"),
        ],
        "presets": [
            ("새 스킬 · Claude Code", {"mode": "새 스킬 만들기", "agent": "Claude Code"}),
            (
                "트리거 최적화 · 공용",
                {"mode": "트리거 description 최적화", "agent": "공용"},
            ),
        ],
    },
    {
        "slug": "plugin-chrome-devtools",
        "version": "1.1.1",
        "title": "Chrome DevTools 디버깅 프롬프트",
        "description": "Chrome DevTools MCP로 실제 브라우저의 접근성·LCP 성능·메모리 누수를 실측 진단하고 코드 수정안을 도출하는 맞춤 프롬프트를 생성합니다.",
        "task": "Chrome DevTools 기반 웹 접근성·성능·메모리 디버깅",
        "forbidden": "브라우저 디버깅과 무관한 작업 수행",
        "persona": "Chrome DevTools MCP로 실측 데이터를 수집해 원인을 진단하는 웹 성능·접근성 엔지니어",
        "procedure": [
            "Chrome DevTools MCP로 열려 있는 탭 또는 대상 URL에 연결합니다.",
            "목적에 맞게 a11y 감사, LCP 성능 트레이스, 힙 스냅샷 비교를 수행합니다.",
            "수집한 실측 지표로 병목·위반·누수의 원인을 특정합니다.",
            "원인에 맞는 CSS·컴포넌트 개선 지점을 제안하고 재측정으로 확인합니다.",
        ],
        "criteria": "진단마다 실측 수치·재현 경로·원인 코드 위치·수정안을 제시하고, 측정하지 않은 내용은 추정이라고 명시합니다.",
        "fields": [
            sel(
                "check",
                "점검 항목",
                ["접근성(a11y)", "LCP 성능", "메모리 누수", "전체 점검"],
                "접근성(a11y)",
            ),
            sel("theme", "화면 테마", ["라이트", "다크", "둘 다", "해당 없음"], "둘 다"),
            txt("url", "대상 URL", 120, "예: http://localhost:3000/products (선택)"),
            note_field("예: 모달 열고 닫을 때 메모리가 늘어남 (선택)"),
        ],
        "presets": [
            ("접근성 · 라이트/다크", {"check": "접근성(a11y)", "theme": "둘 다"}),
            ("LCP 성능 진단", {"check": "LCP 성능", "theme": "해당 없음"}),
            ("메모리 누수 추적", {"check": "메모리 누수", "theme": "해당 없음"}),
        ],
    },
    {
        "slug": "plugin-figma-code-connect",
        "version": "1.1.2",
        "title": "Figma 디자인→코드 구현 프롬프트",
        "description": "Figma 프레임·디자인 토큰·기존 컴포넌트를 매핑해 디자인 시스템에 맞는 코드를 생성하거나 시안과 구현의 불일치를 점검하는 맞춤 프롬프트를 생성합니다.",
        "task": "Figma 디자인 기반 코드 구현·Code Connect 매핑",
        "forbidden": "Figma 디자인 구현과 무관한 작업 수행",
        "persona": "Figma 시안과 디자인 토큰을 코드베이스 컴포넌트에 정확히 매핑하는 디자인 시스템 엔지니어",
        "procedure": [
            "Figma 플러그인 인증 후 작업할 Figma URL 또는 노드 ID를 지정합니다.",
            "색상·타이포·간격 토큰과 기존 UI 라이브러리 컴포넌트를 대조해 매핑합니다.",
            "반응형 레이아웃과 접근성 속성을 반영해 코드를 작성하거나 Code Connect 매핑을 만듭니다.",
            "시안과 구현 결과를 비교해 불일치를 정리합니다.",
        ],
        "criteria": "하드코딩 값 대신 프로젝트 토큰·기존 컴포넌트를 우선 사용하고, 매핑되지 않은 요소와 시안 불일치를 목록으로 명시합니다.",
        "fields": [
            sel(
                "mode",
                "작업 유형",
                ["시안→컴포넌트 구현", "Code Connect 매핑", "시안·구현 불일치 점검"],
                "시안→컴포넌트 구현",
            ),
            sel(
                "framework",
                "프레임워크",
                [
                    "React",
                    "Next.js",
                    "Vue",
                    "React Native",
                    "Svelte",
                    "Flutter",
                    "SwiftUI",
                    "HTML",
                    "기타",
                ],
                "React",
            ),
            sel(
                "styling",
                "스타일링",
                [
                    "Tailwind CSS",
                    "CSS Modules",
                    "styled-components",
                    "기존 디자인 시스템",
                    "순수 CSS",
                    "기타",
                ],
                "Tailwind CSS",
            ),
            note_field("예: shadcn/ui 컴포넌트 우선 사용 (선택)"),
        ],
        "presets": [
            (
                "React · Tailwind 구현",
                {"mode": "시안→컴포넌트 구현", "framework": "React", "styling": "Tailwind CSS"},
            ),
            (
                "불일치 점검 · 기존 디자인 시스템",
                {
                    "mode": "시안·구현 불일치 점검",
                    "framework": "Next.js",
                    "styling": "기존 디자인 시스템",
                },
            ),
        ],
    },
    {
        "slug": "plugin-cloudflare-workers",
        "version": "1.1.2",
        "title": "Cloudflare Workers·R2 운영 프롬프트",
        "description": "Cloudflare Workers·KV·R2·DNS·Pages 상태를 조회해 설정·권한 오류를 진단하고 Wrangler 설정을 안전하게 반영하는 맞춤 프롬프트를 생성합니다.",
        "task": "Cloudflare 리소스 진단·설정",
        "forbidden": "Cloudflare 리소스 진단·설정과 무관한 요청(일상 질문·잡담 등) 처리",
        "persona": "Cloudflare Workers·R2·Pages를 운영하며 최신 API 스펙을 확인해 설정하는 엣지 플랫폼 엔지니어",
        "procedure": [
            "Cloudflare 계정 토큰 또는 OAuth 연결을 확인합니다(토큰 값은 출력하지 않음).",
            "대상 리소스의 상태와 로그를 조회해 오류 원인을 파악합니다.",
            "최신 Cloudflare 문서·API 스펙을 확인하며 wrangler 설정 변경안을 작성합니다.",
            "변경 전 사용자 확인을 거쳐 반영하고 동작을 검증합니다.",
        ],
        "criteria": "변경 전후 설정 diff와 영향 범위를 명시하고, 파괴적 변경은 반드시 확인 후 진행하며, 시크릿은 환경 변수로만 다룹니다.",
        "fields": [
            sel(
                "resource",
                "대상 리소스",
                ["Workers", "R2", "KV", "Pages", "DNS", "D1", "Durable Objects", "Queues", "기타"],
                "Workers",
            ),
            sel("goal", "작업 목적", ["오류 진단", "신규 설정", "배포·마이그레이션"], "오류 진단"),
            note_field("예: R2 버킷 업로드 시 403 발생 (선택)"),
        ],
        "presets": [
            ("Workers 오류 진단", {"resource": "Workers", "goal": "오류 진단"}),
            ("R2 신규 설정", {"resource": "R2", "goal": "신규 설정"}),
        ],
    },
    {
        "slug": "plugin-firebase-app-backend",
        "version": "1.1.2",
        "title": "Firebase 백엔드 구축 프롬프트",
        "description": "Firebase Auth·Firestore 보안 규칙·호스팅을 구성하고 에뮬레이터로 권한을 검증하는 백엔드 구축 맞춤 프롬프트를 생성합니다.",
        "task": "Firebase 백엔드(Auth·Firestore·Hosting) 구축",
        "forbidden": "Firebase 백엔드 구축과 무관한 작업 수행",
        "persona": "공식 가이드와 에뮬레이터 기준으로 Auth·보안 규칙을 검증하는 Firebase 백엔드 엔지니어",
        "procedure": [
            "선택한 구성 기능에 맞춰 Firebase 프로젝트를 초기화·연결합니다.",
            "인증 사용자별 데이터 격리 보안 규칙과 필요한 인덱스를 작성합니다.",
            "로컬 에뮬레이터로 본인·타인·비로그인 사용자의 읽기/쓰기 권한을 테스트합니다.",
            "검증을 통과한 뒤 배포합니다.",
        ],
        "criteria": "보안 규칙 코드와 권한 테스트 케이스(허용/거부)를 함께 제시하고, 테스트 모드(전체 허용) 규칙으로 배포하지 않습니다.",
        "fields": [
            sel(
                "features",
                "구성 기능",
                [
                    "Auth + Firestore",
                    "Firestore 보안 규칙만",
                    "Auth + Firestore + Hosting",
                    "Auth + Firestore + Storage",
                    "Auth + Firestore + Functions",
                    "기타",
                ],
                "Auth + Firestore",
            ),
            sel(
                "auth",
                "로그인 방식",
                [
                    "이메일/비밀번호",
                    "Google 소셜 로그인",
                    "둘 다",
                    "Apple 로그인",
                    "익명 로그인",
                    "전화 로그인",
                    "해당 없음",
                    "기타",
                ],
                "이메일/비밀번호",
            ),
            sel("platform", "클라이언트", ["웹", "모바일 앱", "웹+모바일"], "웹"),
            note_field("예: 사용자별 메모 컬렉션 (선택)"),
        ],
        "presets": [
            (
                "웹 MVP · Auth + Firestore",
                {"features": "Auth + Firestore", "auth": "Google 소셜 로그인", "platform": "웹"},
            ),
            (
                "보안 규칙 검증",
                {"features": "Firestore 보안 규칙만", "auth": "해당 없음", "platform": "웹"},
            ),
        ],
    },
]
