"""개발 도구·프레임워크 10종 스킬 카탈로그. compile_spec.py 가 이 데이터로 specs/{slug}.json 을 생성한다.

alkok-be seed 메타데이터(overview·workflowSteps·useCases)를 요약한 값이므로 seed 가 바뀌면 함께 갱신한다.
"""

from typing import Any

from scripts.career_catalog import note_field, sel, txt

CATALOG: list[dict[str, Any]] = [
    {
        "slug": "skill-git-pr-workflow",
        "skill_slug": "git-pr-workflow",
        "skill_kind": "SKILL",
        "title": "Git PR 워크플로우 프롬프트",
        "description": "이슈 기반 브랜치·커밋 규약·Pre-PR 품질 게이트·시크릿 스캔·PR 생성까지 표준 절차를 따르는 맞춤 프롬프트를 생성합니다.",
        "task": "Git 브랜치·커밋·PR 워크플로우 안내",
        "example": "브랜치 생성부터 squash 머지까지 전체 PR 흐름을 진행해줘.",
        "forbidden": "Git·PR 협업 절차와 무관한 작업 수행",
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
        "skill_slug": "react-best-practices",
        "skill_kind": "SKILL",
        "title": "React·Next.js 성능 최적화 프롬프트",
        "description": "워터폴 제거·번들 축소·서버 컴포넌트 캐싱·리렌더링 방지 등 Vercel React 성능 규칙을 영향도 순으로 적용하는 맞춤 프롬프트를 생성합니다.",
        "task": "React(Vite 포함)·Next.js 성능 진단·리팩토링",
        "example": "Next.js App Router 코드를 PR 리뷰 방식으로 성능 영향도 전체를 스캔해줘.",
        "forbidden": "React·Next.js 성능 개선과 무관한 작업 수행",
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
        "skill_slug": "frontend-design",
        "skill_kind": "SKILL",
        "title": "프론트엔드 디자인·구현 프롬프트",
        "description": "제네릭한 AI 템플릿 느낌을 피하고 명확한 미적 방향·타이포·색상 위계를 갖춘 프로덕션 웹 UI를 설계·구현하는 맞춤 프롬프트를 생성합니다.",
        "task": "고품질 웹 UI 디자인·구현",
        "example": "에디토리얼 분위기의 랜딩 페이지를 React와 Tailwind로 구현해줘.",
        "forbidden": "웹 UI 디자인·구현과 무관한 작업 수행",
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
        "skill_slug": "test-driven-development",
        "skill_kind": "SKILL",
        "title": "TDD(테스트 주도 개발) 프롬프트",
        "description": "실패하는 테스트를 먼저 쓰고 RED → GREEN → REFACTOR 순서로 구현하도록 강제하는 테스트 주도 개발 맞춤 프롬프트를 생성합니다.",
        "task": "테스트 주도 개발(TDD) 진행",
        "example": "쿠폰 할인 금액 계산을 TDD로 구현해줘.",
        "forbidden": "TDD 기반 구현과 무관한 작업 수행",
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
        "skill_slug": "systematic-debugging",
        "skill_kind": "SKILL",
        "title": "체계적 디버깅 프롬프트",
        "description": "증상 재현 → 패턴 비교 → 단일 가설 검증 → 회귀 테스트 순서로 근본 원인을 찾는 체계적 디버깅 맞춤 프롬프트를 생성합니다.",
        "task": "체계적 근본 원인 디버깅",
        "example": "CI에서 간헐적으로 실패하는 테스트의 근본 원인을 찾아줘.",
        "forbidden": "버그 원인 분석·수정과 무관한 작업 수행",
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
        "skill_slug": "skill-creator",
        "skill_kind": "SKILL",
        "title": "에이전트 스킬 제작·평가 프롬프트",
        "description": "반복 업무를 SKILL.md 에이전트 스킬로 만들거나 기존 스킬의 트리거 정확도·품질을 평가(Eval)해 개선하는 맞춤 프롬프트를 생성합니다.",
        "task": "에이전트 스킬(SKILL.md) 제작·평가",
        "example": "Claude Code에서 쓸 새 에이전트 스킬을 만들어줘.",
        "forbidden": "에이전트 스킬 제작·개선과 무관한 작업 수행",
        "fields": [
            sel(
                "mode",
                "작업 유형",
                ["새 스킬 만들기", "기존 스킬 개선", "트리거 description 최적화"],
                "새 스킬 만들기",
            ),
            sel(
                "target_agent",
                "대상 에이전트",
                ["Claude Code", "Codex", "Cursor", "공용"],
                "Claude Code",
            ),
            txt("workflow", "자동화할 업무", 80, "예: 주간 QA 리포트 작성 (선택)"),
            note_field("예: 팀 공용으로 배포할 예정 (선택)"),
        ],
        "presets": [
            ("새 스킬 · Claude Code", {"mode": "새 스킬 만들기", "target_agent": "Claude Code"}),
            (
                "트리거 최적화 · 공용",
                {"mode": "트리거 description 최적화", "target_agent": "공용"},
            ),
        ],
    },
    {
        "slug": "plugin-chrome-devtools",
        "skill_slug": "chrome-devtools-plugin",
        "skill_kind": "PLUGIN",
        "title": "Chrome DevTools 디버깅 프롬프트",
        "description": "Chrome DevTools MCP로 실제 브라우저의 접근성·LCP 성능·메모리 누수를 실측 진단하고 코드 수정안을 도출하는 맞춤 프롬프트를 생성합니다.",
        "task": "Chrome DevTools 기반 웹 접근성·성능·메모리 디버깅",
        "example": "라이트와 다크 테마 모두에서 접근성을 점검해줘.",
        "forbidden": "브라우저 디버깅과 무관한 작업 수행",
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
        "skill_slug": "figma",
        "skill_kind": "PLUGIN",
        "title": "Figma 디자인→코드 구현 프롬프트",
        "description": "Figma 프레임·디자인 토큰·기존 컴포넌트를 매핑해 디자인 시스템에 맞는 코드를 생성하거나 시안과 구현의 불일치를 점검하는 맞춤 프롬프트를 생성합니다.",
        "task": "Figma 디자인 기반 코드 구현·Code Connect 매핑",
        "example": "Figma 시안을 Tailwind CSS를 쓰는 React 컴포넌트로 구현해줘.",
        "forbidden": "Figma 디자인 구현과 무관한 작업 수행",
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
        "skill_slug": "cloudflare",
        "skill_kind": "PLUGIN",
        "title": "Cloudflare Workers·R2 운영 프롬프트",
        "description": "Cloudflare Workers·KV·R2·DNS·Pages 상태를 조회해 설정·권한 오류를 진단하고 Wrangler 설정을 안전하게 반영하는 맞춤 프롬프트를 생성합니다.",
        "task": "Cloudflare 리소스 진단·설정",
        "example": "Cloudflare Workers에서 나는 오류를 진단해줘.",
        "forbidden": "Cloudflare 리소스 진단·설정과 무관한 요청(일상 질문·잡담 등) 처리",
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
        "skill_slug": "firebase",
        "skill_kind": "PLUGIN",
        "title": "Firebase 백엔드 구축 프롬프트",
        "description": "Firebase Auth·Firestore 보안 규칙·호스팅을 구성하고 에뮬레이터로 권한을 검증하는 백엔드 구축 맞춤 프롬프트를 생성합니다.",
        "task": "Firebase 백엔드(Auth·Firestore·Hosting) 구축",
        "example": "Google 소셜 로그인과 Firestore를 갖춘 웹 백엔드를 Firebase로 구축해줘.",
        "forbidden": "Firebase 백엔드 구축과 무관한 작업 수행",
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
    {
        "slug": "skill-fire-your-seo-agency",
        "skill_slug": "fire-your-seo-agency",
        "skill_kind": "SKILL",
        "title": "SEO·GEO 5레인 최적화 프롬프트",
        "description": "SEO·AEO·GEO·LLMO·NEO(네이버) 5레인을 크롤러 눈(curl)으로 진단·구현하고 14일 재측정 루프까지 실행하는 맞춤 프롬프트를 생성합니다.",
        "task": "SEO·AEO·GEO·LLMO·NEO(네이버) 진단·구현 및 측정 루프 실행",
        "forbidden": "웹사이트 검색·AI 인용 최적화(SEO·AEO·GEO·LLMO·NEO)와 무관한 작업 수행",
        "example": "사이트의 SEO·AEO·GEO·LLMO·NEO 5레인을 진단해줘.",
        "fields": [
            sel(
                "lane",
                "작업 범위",
                [
                    "5레인 전체 진단",
                    "SEO 기술 기반",
                    "GEO·llms.txt",
                    "AEO·구조화 데이터",
                    "NEO(네이버)",
                    "콘텐츠 엔진",
                ],
                "5레인 전체 진단",
            ),
            txt("site", "대상 도메인·URL", 120, "예: https://alkok.dobbymin.cloud (선택)"),
            note_field("예: Next.js App Router 기준, AI 봇 전면 허용 (선택)"),
        ],
        "presets": [
            (
                "5레인 전체 진단",
                {"lane": "5레인 전체 진단", "site": "https://alkok.dobbymin.cloud"},
            ),
            (
                "GEO · llms.txt 구축",
                {"lane": "GEO·llms.txt"},
            ),
            (
                "NEO(네이버) · AI 브리핑 대응",
                {"lane": "NEO(네이버)"},
            ),
        ],
    },
]
