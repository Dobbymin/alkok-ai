"""MCP·리서치·에이전트 도구 12종 스킬 카탈로그. compile_spec.py 가 career 카탈로그와 합쳐 컴파일한다.

alkok-be seed(overview·workflowSteps·useCases)를 요약한 값이므로 seed 가 바뀌면 함께 갱신한다.
"""

from typing import Any

from scripts.career_catalog import note_field, sel, txt

CATALOG: list[dict[str, Any]] = [
    {
        "slug": "mcp-context7-docs",
        "skill_slug": "context7",
        "skill_kind": "MCP",
        "tool_name": "Context7",
        "title": "Context7 최신 공식 문서 기반 개발 프롬프트",
        "description": "Context7 MCP로 라이브러리 최신 공식 문서를 먼저 조회한 뒤 그 근거로만 코드·가이드를 작성하게 하는 프롬프트를 생성합니다.",
        "task": "Context7 최신 공식 문서 조회·코드 작성",
        "example": "Next.js 최신 공식 문서를 근거로 버전 업그레이드·마이그레이션을 진행해줘.",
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
        "title": "Notion MCP 문서 요약·정리 프롬프트",
        "description": "Notion 공식 MCP로 권한이 허용된 회의록·프로젝트 DB만 읽어 보고서·리마인드 초안을 만드는 프롬프트를 생성합니다.",
        "task": "Notion 페이지·데이터베이스 요약 및 초안 작성",
        "example": "주간 보고서 초안을 Notion 새 페이지로 작성해줘.",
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
        "title": "GitHub MCP 이슈·PR 정리 프롬프트",
        "description": "GitHub 공식 MCP로 이슈·PR·커밋·워크플로 상태를 조회해 릴리스 노트와 우선순위 정리를 만드는 프롬프트를 생성합니다.",
        "task": "GitHub 이슈·PR·워크플로 조회 및 정리",
        "example": "최근 2주간 머지된 PR로 릴리스 노트를 정리해줘.",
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
        "title": "Playwright MCP 브라우저 E2E 점검 프롬프트",
        "description": "Playwright 공식 MCP로 접근성 트리 기반 실제 브라우저 조작·검증을 수행하게 하는 E2E 점검 프롬프트를 생성합니다.",
        "task": "Playwright 웹 사용자 흐름 E2E 점검",
        "example": "스테이징에서 검색부터 상세 페이지 진입까지의 흐름을 점검해줘.",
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
        "title": "Sequential Thinking 단계별 의사결정 프롬프트",
        "description": "Sequential Thinking MCP로 가설·수정·분기를 기록하며 복잡한 설계·선택 문제를 단계별로 추론하는 프롬프트를 생성합니다.",
        "task": "Sequential Thinking 단계별 구조화 추론",
        "example": "기술 선택지 비교를 10단계 내외로 충분히 추론해줘.",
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
        "title": "prompts.chat 프롬프트 검색·현지화 프롬프트",
        "description": "prompts.chat MCP로 검증된 프롬프트·페르소나를 검색해 한국어 실무 맥락에 맞게 현지화하는 프롬프트를 생성합니다.",
        "task": "prompts.chat 프롬프트 검색·현지화",
        "example": "마케팅 카피 프롬프트를 찾아 후보 3개를 비교해줘.",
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
        "title": "Claude Code Templates 구성 추천 프롬프트",
        "description": "aitmpl.com 카탈로그에서 프로젝트 스택에 맞는 에이전트·커맨드·훅·MCP 조합을 고르고 안전하게 설치하는 프롬프트를 생성합니다.",
        "task": "Claude Code Templates 컴포넌트 선정·설치 가이드",
        "example": "Next.js 프론트엔드 프로젝트에 맞는 코드 리뷰 에이전트 구성을 추천해줘.",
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
        "title": "skills.sh CLI 스킬 설치·관리 프롬프트",
        "description": "npx skills로 GitHub의 SKILL.md를 여러 AI 에이전트에 설치·업데이트·정리하는 절차 프롬프트를 생성합니다.",
        "task": "skills.sh CLI(npx skills) 기반 스킬 설치·관리",
        "example": "Claude Code에 쓸 새 스킬을 찾아서 설치해줘.",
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
        "title": "K-DART 기업 공시·재무 요약 프롬프트",
        "description": "DART OpenAPI로 기업개황·재무제표·주요사항보고서를 조회해 핵심 지표와 특이 공시를 요약하는 프롬프트를 생성합니다.",
        "task": "DART 전자공시 기반 기업 공시·재무 요약",
        "example": "삼성전자의 최근 5년 연결 재무제표를 경쟁사 재무 비교 목적으로 요약해줘.",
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
        "title": "한국 법령·판례 근거 조회 프롬프트",
        "description": "현행 법령·조문·판례·해석례 원문을 조회해 실무 요약이나 신·구조문대비표 초안을 만드는 프롬프트를 생성합니다.",
        "task": "한국 법령·판례 원문 조회 및 실무 요약",
        "example": "개인정보 보호법 제15조의 현행 조문 원문을 찾아 해설해줘.",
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
        "title": "국토부 실거래가 시세 비교 프롬프트",
        "description": "국토교통부 실거래가 데이터로 지역·유형·기간별 매매·전월세 거래를 조회해 면적별 시세 비교표를 만드는 프롬프트를 생성합니다.",
        "task": "국토부 실거래가 기반 부동산 시세 조회·비교",
        "example": "서울 마포구 공덕동 오피스텔의 최근 6개월 매매가와 전세가율을 비교해줘.",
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
        "title": "네이버 뉴스 데일리 브리핑 프롬프트",
        "description": "네이버 뉴스 검색 결과를 중복 제거해 제목·발행시각·원문 링크·한 줄 요약의 브리핑 표로 정리하는 프롬프트를 생성합니다.",
        "task": "네이버 뉴스 키워드 수집·브리핑 정리",
        "example": "생성형 AI 서비스 관련 경쟁사 동향 뉴스를 최신순으로 브리핑해줘.",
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
        "title": "GA4 트래킹 설계·감사 프롬프트",
        "description": "MarketingSkills analytics 스킬로 GA4 표준 이벤트 매핑, UTM 규칙, SPA 중복 방지 및 PII 차단 가드를 설계·감사하는 프롬프트를 생성합니다.",
        "task": "GA4 트래킹 플랜 설계·감사 및 PII 점검",
        "forbidden": "GA4 트래킹 설계·감사·UTM 규칙 점검과 무관한 작업 수행",
        "example": "Next.js 서비스의 GA4 트래킹 플랜을 새로 설계해줘.",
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
        "title": "Stape GA4 MCP 실시간 리포트 조회 프롬프트",
        "description": "GCP 설정 없이 OAuth로 연결된 Stape 원격 GA4 MCP에서 페이지뷰·검색·유입 채널·전환 데이터를 조회하고 요약하는 프롬프트를 생성합니다.",
        "task": "Stape GA4 MCP 기반 실시간·기간별 리포트 조회",
        "forbidden": "GA4 데이터 조회·분석과 무관한 작업 수행",
        "example": "Stape GA4 MCP로 최근 7일 인기 페이지 순위를 조회해 요약해줘.",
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
        "title": "Google 공식 GA4 MCP 보안 리포트 분석 프롬프트",
        "description": "로컬 pipx/Docker로 실행되는 Google 공식 GA4 MCP(Admin/Data API)를 통해 기간 대비 트래픽 증감과 이탈·전환 원인을 분석하는 프롬프트를 생성합니다.",
        "task": "Google 공식 GA4 MCP 기반 로컬 보안 리포트 분석",
        "forbidden": "GA4 공식 API 데이터 조회·분석과 무관한 작업 수행",
        "example": "GA4 공식 MCP로 기간 대비 KPI 증감을 비교 분석해줘.",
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
