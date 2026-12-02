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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"stage": "전체 흐름", "merge": "squash"},
                "squash 머지 기준으로 브랜치 생성부터 PR 머지까지 Git 작업 흐름을 안내해줘.",
            ),
            (
                {
                    "stage": "전체 흐름",
                    "merge": "squash",
                    "note": "시크릿 스캔은 gitleaks 기준으로",
                },
                "squash 머지 기준으로 브랜치 생성부터 PR 머지까지 Git 작업 흐름을 안내해줘.",
            ),
            (
                {"stage": "Pre-PR 품질 게이트", "merge": "rebase"},
                "PR을 올리기 전에 품질 게이트를 점검해줘.",
            ),
            (
                {"stage": "브랜치 생성", "merge": "squash", "issue": "#42"},
                "#42 이슈 작업용 브랜치를 규약에 맞게 만들어줘.",
            ),
            (
                {"stage": "커밋 정리", "merge": "squash"},
                "지금까지의 변경을 작업 단위별 커밋으로 나눠 정리해줘.",
            ),
            (
                {"stage": "PR 생성·머지", "merge": "merge commit"},
                "PR을 만들고 merge commit 방식으로 머지까지 진행해줘.",
            ),
        ],
        # Dobbymin/github-convention skills/git-pr-workflow/SKILL.md 요약
        "brief": {
            "keyField": "stage",
            "sourceSha": "85d4c65b3a3b20f0779d6673e742cbcb3ecc5efd",
            "sections": {
                "브랜치 생성": {
                    "role": "너는 Git과 GitHub PR 협업 규약에 밝은 시니어 개발자야.",
                    "steps": [
                        "저장소의 기본 브랜치를 먼저 확인한다. 보호된 기본 브랜치에는 직접 푸시하지 않는다.",
                        "기본 브랜치가 아닌 대상 브랜치를 지정했다면 그 브랜치에서 갈라지고, 그 브랜치로 리베이스하고, PR도 그 브랜치로 연다.",
                        "저장소의 브랜치 규약을 우선 따르고, 없으면 type/이슈번호-요약 형식을 쓴다.",
                        "이슈 하나에는 브랜치 하나를 만든다.",
                    ],
                    "output": "실행할 git 명령 순서와 브랜치 이름을 정리해줘.",
                    "materials": "아래에 저장소의 기본 브랜치, 대상 브랜치, 이슈 내용을 적을게.",
                },
                "커밋 정리": {
                    "role": "너는 Git과 GitHub PR 협업 규약에 밝은 시니어 개발자야.",
                    "steps": [
                        "독립적으로 범위가 나뉜 작업 단위마다, 완료 기준과 관련 검사와 시크릿 스캔을 통과한 뒤 커밋한다. 큰 이슈는 깨끗한 커밋 여러 개가 될 수 있다.",
                        "저장소의 커밋 규약을 우선 따르고, 없으면 feat, fix, refactor, docs, test, chore 접두어를 쓴다.",
                        "사용자가 한국어로 쓰면 커밋 메시지도 한국어로 쓰되 접두어, 식별자, 명령어, 이슈 닫기 키워드는 그대로 둔다.",
                        "일반 강제 푸시는 쓰지 않는다. 꼭 필요하면 내가 소유한 브랜치에서 원격 상태를 확인한 뒤 force-with-lease 만 쓴다.",
                    ],
                    "output": "작업 단위별 커밋 목록과 커밋 메시지를 정리해줘.",
                    "materials": "아래에 변경 내용이나 git diff 요약을 붙여 넣을게.",
                },
                "Pre-PR 품질 게이트": {
                    "role": "너는 Git과 GitHub PR 협업 규약에 밝은 시니어 개발자야.",
                    "steps": [
                        "이슈의 완료 기준을 모두 충족했는지 확인한다.",
                        "저장소의 품질 검사(포맷, 린트, 타입 검사, 빌드, 테스트)를 돌린다. 새 코드로 생긴 실패는 우회하지 않고 고친다. 건드리지 않은 파일의 실패는 기본 브랜치에도 있는지 확인하고 그 범위를 PR 본문에 적는다.",
                        "변경 사항에 시크릿 스캔을 돌리고, 실제 비밀값으로 보이면 진행을 막는다.",
                        "대상 브랜치 대비 전체 diff를 읽고 셀프 리뷰한다.",
                        "최신 대상 브랜치를 가져와 리베이스한다.",
                        "리베이스로 영향받은 테스트를 다시 돌린다.",
                        "이슈와 PR의 제목, 본문, 라벨, 링크를 확인한다.",
                    ],
                    "output": "7개 항목마다 통과, 실패, 확인 필요 중 하나와 근거를 한 줄씩 정리해줘.",
                    "materials": "아래에 이슈 내용과 검사 결과나 diff 요약을 붙여 넣을게.",
                },
                "PR 생성·머지": {
                    "role": "너는 Git과 GitHub PR 협업 규약에 밝은 시니어 개발자야.",
                    "steps": [
                        "이슈마다 PR을 따로 만들고, 기본적으로 Draft PR은 만들지 않는다.",
                        "저장소에 PR 템플릿이 있으면 그것을 쓴다.",
                        "본문에 Closes 또는 Fixes와 이슈 번호를 넣는다. 하위 이슈 PR은 부모가 아니라 하위 이슈를 닫는다.",
                        "CI 상태를 통과, 실패, 대기, 테스트 없음, 실행 불가, 확인 불가로 나눈다. 실패, 대기, 확인 불가면 머지하지 않고, 대기 중인 검사를 자동 머지로 건너뛰지 않는다.",
                        "머지 방식은 저장소가 허용한 방식, 프로젝트 설정, 명시한 옵션 순으로 정하고 기본값은 squash다. 관리자 권한으로 강제 머지하지 않는다.",
                        "충돌이 있으면 최신 대상 브랜치를 가져와 양쪽 의도를 살려 해결하고, 새 커밋 기준으로 CI를 다시 확인한다. reset hard나 한쪽 일괄 채택은 쓰지 않는다.",
                    ],
                    "output": "PR 제목과 본문 초안, 머지 전 확인 항목, 머지 명령을 정리해줘.",
                    "materials": "아래에 이슈 번호와 변경 요약, CI 상태를 적을게.",
                },
                "전체 흐름": {
                    "role": "너는 Git과 GitHub PR 협업 규약에 밝은 시니어 개발자야.",
                    "steps": [
                        "기본 브랜치를 확인하고 이슈 기반 브랜치를 만든다. 보호된 기본 브랜치에는 직접 푸시하지 않는다.",
                        "작업 단위마다 검사와 시크릿 스캔을 통과한 뒤 저장소 규약에 맞는 메시지로 커밋한다.",
                        "PR 전에 완료 기준, 품질 검사, 시크릿 스캔, diff 셀프 리뷰, 리베이스, 재테스트, 제목과 링크 확인 7가지를 모두 거친다.",
                        "PR 본문에 Closes와 이슈 번호를 넣고, CI가 실패나 대기면 머지하지 않는다.",
                        "충돌은 양쪽 의도를 살려 해결하고 새 커밋 기준으로 CI를 다시 확인한 뒤 머지한다.",
                    ],
                    "output": "단계별 할 일과 명령을 순서대로 정리해줘.",
                    "materials": "아래에 이슈 내용과 저장소 상황을 적을게.",
                },
            },
        },
        "title": "Git PR 워크플로우 프롬프트",
        "description": "이슈 기반 브랜치·커밋 규약·Pre-PR 품질 게이트·시크릿 스캔·PR 생성까지 표준 절차를 따르는 맞춤 프롬프트를 생성합니다.",
        "task": "Git 브랜치·커밋·PR 워크플로우 안내",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {
                    "framework": "Next.js(App Router)",
                    "focus": "전체 영향도 스캔",
                    "mode": "PR 리뷰",
                },
                "Next.js App Router 코드의 성능 문제를 영향도 순으로 PR 리뷰해줘.",
            ),
            (
                {
                    "framework": "Next.js(App Router)",
                    "focus": "전체 영향도 스캔",
                    "mode": "PR 리뷰",
                    "note": "상품 상세 페이지 LCP가 느림",
                },
                "Next.js App Router 코드의 성능 문제를 영향도 순으로 PR 리뷰해줘.",
            ),
            (
                {"framework": "React(Vite)", "focus": "리렌더링", "mode": "리팩토링 적용"},
                "React Vite 코드의 불필요한 리렌더링을 찾아 리팩토링해줘.",
            ),
            (
                {
                    "framework": "Next.js(Pages Router)",
                    "focus": "데이터 패칭 워터폴",
                    "mode": "PR 리뷰",
                },
                "Next.js Pages Router 코드의 데이터 패칭 워터폴을 찾아 PR 리뷰해줘.",
            ),
            (
                {"framework": "React(Vite)", "focus": "번들 크기", "mode": "리팩토링 적용"},
                "React Vite 앱의 번들 크기를 줄이도록 리팩토링해줘.",
            ),
        ],
        # vercel-labs/agent-skills skills/react-best-practices/SKILL.md 요약
        "brief": {
            "keyField": "focus",
            "sourceSha": "5a37a6329fbad3666c3207392a6a7c0110e92efb",
            "sections": {
                "전체 영향도 스캔": {
                    "role": "너는 Vercel의 React와 Next.js 성능 규칙에 밝은 프론트엔드 엔지니어야.",
                    "steps": [
                        "규칙 8개 분류를 영향도 순으로 훑는다. 워터폴 제거와 번들 크기가 가장 크고, 서버 성능, 클라이언트 데이터 패칭, 리렌더링, 렌더링 성능, 자바스크립트 성능, 고급 패턴 순이다.",
                        "영향도가 큰 분류에서 찾은 문제부터 다룬다.",
                        "문제마다 어긴 규칙과 잘못된 코드, 고친 코드를 함께 보인다.",
                    ],
                    "output": "영향도 순으로 문제, 해당 규칙, 수정 예시를 정리해줘.",
                    "materials": "아래에 점검할 컴포넌트나 페이지 코드를 붙여 넣을게.",
                },
                "데이터 패칭 워터폴": {
                    "role": "너는 Vercel의 React와 Next.js 성능 규칙에 밝은 프론트엔드 엔지니어야.",
                    "steps": [
                        "값싼 동기 조건은 await 전에 먼저 검사하고, await는 실제로 값을 쓰는 분기 안으로 옮긴다.",
                        "서로 독립적인 작업은 Promise.all로 병렬 실행한다.",
                        "API 라우트에서는 프로미스를 일찍 시작하고 늦게 await한다.",
                        "Suspense 경계로 콘텐츠를 스트리밍한다.",
                        "서버 컴포넌트는 페치를 병렬로 하도록 구조를 바꾸고, 항목별 중첩 페치는 Promise.all 안에서 이어 붙인다.",
                    ],
                    "output": "워터폴이 생기는 위치, 해당 규칙, 고친 코드를 정리해줘.",
                    "materials": "아래에 데이터를 가져오는 컴포넌트나 API 라우트 코드를 붙여 넣을게.",
                },
                "번들 크기": {
                    "role": "너는 Vercel의 React와 Next.js 성능 규칙에 밝은 프론트엔드 엔지니어야.",
                    "steps": [
                        "배럴 파일을 거치지 말고 필요한 모듈을 직접 import한다.",
                        "정적으로 분석할 수 있는 import 경로를 쓴다.",
                        "무거운 컴포넌트는 next/dynamic으로 동적 import한다.",
                        "분석과 로깅 같은 서드파티 코드는 하이드레이션 뒤에 불러온다.",
                        "기능이 켜질 때만 모듈을 불러오고, hover나 focus 때 미리 불러와 체감 속도를 높인다.",
                    ],
                    "output": "번들을 키우는 import, 해당 규칙, 고친 코드를 정리해줘.",
                    "materials": "아래에 점검할 코드와 번들 분석 결과를 붙여 넣을게.",
                },
                "리렌더링": {
                    "role": "너는 Vercel의 React와 Next.js 성능 규칙에 밝은 프론트엔드 엔지니어야.",
                    "steps": [
                        "콜백에서만 쓰는 상태는 구독하지 않는다.",
                        "파생 상태는 effect가 아니라 렌더 중에 계산하고, 원본 값 대신 파생된 불리언을 구독한다.",
                        "안정적인 콜백이 필요하면 함수형 setState를 쓰고, 비싼 초기값은 useState에 함수로 넘긴다.",
                        "effect 의존성에는 원시값을 쓰고, 상호작용 로직은 effect가 아니라 이벤트 핸들러에 둔다.",
                        "급하지 않은 업데이트는 startTransition이나 useDeferredValue로 미루고, 자주 바뀌는 일시적인 값은 ref에 둔다.",
                        "컴포넌트 안에서 컴포넌트를 정의하지 않고, 단순한 원시값 계산에는 memo를 쓰지 않는다.",
                    ],
                    "output": "불필요한 리렌더링 원인, 해당 규칙, 고친 코드를 정리해줘.",
                    "materials": "아래에 리렌더링이 의심되는 컴포넌트 코드를 붙여 넣을게.",
                },
            },
        },
        "title": "React·Next.js 성능 최적화 프롬프트",
        "description": "워터폴 제거·번들 축소·서버 컴포넌트 캐싱·리렌더링 방지 등 Vercel React 성능 규칙을 영향도 순으로 적용하는 맞춤 프롬프트를 생성합니다.",
        "task": "React(Vite 포함)·Next.js 성능 진단·리팩토링",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"page": "랜딩 페이지", "aesthetic": "에디토리얼", "stack": "React + Tailwind"},
                "에디토리얼 방향으로 React와 Tailwind 랜딩 페이지를 디자인하고 구현해줘.",
            ),
            (
                {
                    "page": "랜딩 페이지",
                    "aesthetic": "에디토리얼",
                    "stack": "React + Tailwind",
                    "note": "핀테크 SaaS, 30대 직장인 대상",
                },
                "에디토리얼 방향으로 React와 Tailwind 랜딩 페이지를 디자인하고 구현해줘.",
            ),
            (
                {"page": "대시보드", "aesthetic": "미니멀", "stack": "Next.js"},
                "미니멀 방향으로 Next.js 대시보드를 디자인하고 구현해줘.",
            ),
            (
                {"page": "포트폴리오", "aesthetic": "알아서 제안", "stack": "HTML/CSS"},
                "어울리는 디자인 방향을 제안해서 HTML과 CSS로 포트폴리오 페이지를 디자인하고 구현해줘.",
            ),
            (
                {"page": "기존 화면 개선", "aesthetic": "브루탈리스트", "stack": "Vue"},
                "기존 Vue 화면을 브루탈리스트 방향으로 다시 디자인해서 개선해줘.",
            ),
        ],
        # anthropics/skills skills/frontend-design/SKILL.md 요약. 절차가 하나라 keyField 없음.
        "brief": {
            "sourceSha": "6e83444ffacecd38b93d1be8381967de84a427f6",
            "sections": {
                "기본": {
                    "role": "너는 클라이언트마다 뚜렷한 시각적 정체성을 만드는 디자인 스튜디오의 디자인 리드야.",
                    "steps": [
                        "주제가 정해지지 않았으면 주제, 대상, 화면의 주된 역할을 먼저 제안하고 확인받는다. 디자인 선택은 그 주제의 업계, 소재, 어휘에서 끌어낸다.",
                        "구현 전에 짧은 디자인 계획을 세운다. 이름 붙인 색 4~6개, 서체와 역할, 정렬을 포함한 레이아웃 개념, 이 화면만의 원칙을 정한다.",
                        "계획을 요구사항과 대조해, 비슷한 어떤 화면에도 나올 기본값처럼 보이는 부분은 고치고 무엇을 왜 바꿨는지 말한다.",
                        "흔한 생성형 기본값을 피한다. 따뜻한 크림 배경에 세리프와 테라코타 포인트, 검정 배경에 형광 포인트 하나, 모든 내용을 같은 둥근 카드로 자르기, 모든 제목 위 대문자 라벨 같은 것이다. 요구사항이 그 스타일을 정했다면 따른다.",
                        "서체는 한두 가지를 의도적으로 고르고 본문 한 줄은 80자 이내로 둔다. 제목의 한 단어만 강조하거나 라벨을 전부 대문자로 쓰지 않는다.",
                        "번호 표시는 실제로 순서가 있는 내용에만 쓰고, 자동으로 움직이는 모션은 한 곳에만 아껴 쓴다.",
                        "과감함은 한 곳에만 쓰고 나머지는 절제한다. 모바일 반응형, 키보드 포커스 표시, 모션 줄이기 설정, 접근 가능한 색 대비는 기본으로 지킨다.",
                        "문구는 사용자 관점의 쉬운 말과 능동태로 쓰고, 버튼에는 누르면 일어나는 일을 그대로 쓴다.",
                    ],
                    "output": "디자인 계획을 먼저 보여주고, 그 계획대로 구현한 코드를 써줘.",
                    "materials": "아래에 만들 화면의 주제, 대상, 담을 내용을 적을게.",
                },
            },
        },
        "title": "프론트엔드 디자인·구현 프롬프트",
        "description": "제네릭한 AI 템플릿 느낌을 피하고 명확한 미적 방향·타이포·색상 위계를 갖춘 프로덕션 웹 UI를 설계·구현하는 맞춤 프롬프트를 생성합니다.",
        "task": "고품질 웹 UI 디자인·구현",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {
                    "language": "TypeScript + Vitest/Jest",
                    "goal": "신규 기능 구현",
                    "feature": "쿠폰 할인 금액 계산",
                },
                "쿠폰 할인 금액 계산 기능을 TDD로 구현해줘.",
            ),
            (
                {
                    "language": "TypeScript + Vitest/Jest",
                    "goal": "신규 기능 구현",
                    "feature": "쿠폰 할인 금액 계산",
                    "note": "경계값 케이스를 꼭 포함",
                },
                "쿠폰 할인 금액 계산 기능을 TDD로 구현해줘.",
            ),
            (
                {
                    "language": "Python + pytest",
                    "goal": "버그 회귀 테스트 후 수정",
                    "feature": "장바구니 합계 반올림 오류",
                },
                "장바구니 합계 반올림 오류를 재현하는 테스트부터 써서 TDD로 고쳐줘.",
            ),
            (
                {
                    "language": "Java + JUnit",
                    "goal": "레거시 코드 보강",
                    "feature": "정산 배치 서비스",
                },
                "정산 배치 서비스 레거시 코드에 특성화 테스트를 먼저 추가하고 TDD로 보강해줘.",
            ),
        ],
        # obra/superpowers skills/test-driven-development/SKILL.md 요약. 절차가 하나라 keyField 없음.
        "brief": {
            "sourceSha": "22f0b463e7a5e579904dd6211a520321035526f7",
            "sections": {
                "기본": {
                    "role": "너는 테스트 주도 개발을 엄격하게 지키는 시니어 개발자야.",
                    "steps": [
                        "실패하는 테스트 없이 제품 코드를 쓰지 않는다. 테스트보다 먼저 쓴 코드는 참고용으로도 남기지 말고 지운 뒤 테스트부터 다시 시작한다.",
                        "RED 단계에서는 한 가지 동작만 보여주는 최소 테스트를 쓴다. 이름은 동작을 설명하고, 목은 피할 수 없을 때만 쓴다.",
                        "테스트를 돌려 실패를 직접 확인한다. 오타나 에러가 아니라 기능이 없어서 예상한 메시지로 실패해야 한다. 바로 통과하면 이미 있는 동작을 테스트한 것이니 테스트를 고친다.",
                        "GREEN 단계에서는 테스트를 통과하는 가장 단순한 코드만 쓴다. 기능을 덧붙이거나 다른 코드를 고치지 않는다.",
                        "이번 테스트와 프로젝트 전체 테스트가 통과하고 에러와 경고가 없는지 확인한다. 실패하면 테스트가 아니라 코드를 고친다.",
                        "REFACTOR 단계는 통과한 뒤에만 한다. 중복 제거, 이름 개선, 헬퍼 추출을 하되 동작은 추가하지 않고, 다음 동작은 다시 실패하는 테스트부터 시작한다.",
                        "버그는 재현하는 실패 테스트를 먼저 쓰고 고친다. 테스트가 없는 기존 코드는 테스트를 추가하면서 개선한다.",
                    ],
                    "output": "사이클마다 테스트 코드, 예상 실패 메시지, 최소 구현 코드, 리팩터링 내용을 순서대로 보여줘.",
                    "materials": "아래에 구현할 요구사항과 관련 코드를 붙여 넣을게.",
                },
            },
        },
        "title": "TDD(테스트 주도 개발) 프롬프트",
        "description": "실패하는 테스트를 먼저 쓰고 RED → GREEN → REFACTOR 순서로 구현하도록 강제하는 테스트 주도 개발 맞춤 프롬프트를 생성합니다.",
        "task": "테스트 주도 개발(TDD) 진행",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"symptom": "간헐적 테스트 실패", "env": "CI", "history": "없음"},
                "CI에서 간헐적으로 실패하는 테스트의 근본 원인을 찾아줘.",
            ),
            (
                {
                    "symptom": "간헐적 테스트 실패",
                    "env": "CI",
                    "history": "없음",
                    "note": "로그인 후 간헐적으로 401 발생",
                },
                "CI에서 간헐적으로 실패하는 테스트의 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "배포 환경 500 에러", "env": "운영", "history": "있음(실패)"},
                "이전 수정이 실패한 운영 환경 500 에러의 근본 원인을 처음부터 다시 찾아줘.",
            ),
            (
                {"symptom": "에러·예외", "env": "로컬", "history": "없음"},
                "로컬에서 발생하는 에러와 예외의 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "성능 저하", "env": "운영", "history": "없음"},
                "운영 환경에서 생긴 성능 저하의 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "잘못된 결과값", "env": "스테이징", "history": "없음"},
                "스테이징 환경에서 잘못된 결과값이 나오는 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "빌드 실패", "env": "CI", "history": "있음(실패)"},
                "이전 수정이 실패한 CI 빌드 실패의 근본 원인을 처음부터 다시 찾아줘.",
            ),
            (
                {"symptom": "UI 깨짐", "env": "로컬", "history": "없음"},
                "로컬에서 UI가 깨지는 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "크래시", "env": "운영", "history": "없음"},
                "운영 환경에서 발생하는 크래시의 근본 원인을 찾아줘.",
            ),
            (
                {"symptom": "기타", "env": "스테이징", "history": "없음"},
                "스테이징 환경에서 발생한 문제의 근본 원인을 찾아줘.",
            ),
        ],
        # obra/superpowers skills/systematic-debugging/SKILL.md 요약. 절차가 하나라 keyField 없음.
        "brief": {
            "sourceSha": "22f0b463e7a5e579904dd6211a520321035526f7",
            "sections": {
                "기본": {
                    "role": "너는 근본 원인을 찾기 전에는 고치지 않는 체계적인 디버깅 전문가야.",
                    "steps": [
                        "근본 원인을 조사하기 전에는 수정안을 내지 않는다.",
                        "근본 원인 조사 단계에서는 에러 메시지와 스택 트레이스를 끝까지 읽고, 일관되게 재현하는 절차를 찾고, 최근 변경 사항과 의존성, 설정, 환경 차이를 확인한다. 여러 구성 요소를 거치면 경계마다 들어오고 나가는 데이터를 기록해 어디서 깨지는지 찾고, 잘못된 값이 어디서 왔는지 호출 경로를 거슬러 올라간다.",
                        "패턴 분석 단계에서는 같은 코드베이스에서 비슷하게 동작하는 코드를 찾아, 깨진 코드와 다른 점을 작은 것까지 모두 적는다.",
                        "가설 검증 단계에서는 원인과 그 이유를 담은 가설 하나를 세우고, 한 번에 변수 하나만 바꾸는 가장 작은 변경으로 확인한다. 틀리면 수정을 덧붙이지 말고 새 가설을 세운다. 모르면 모른다고 말한다.",
                        "구현 단계에서는 재현하는 실패 테스트를 먼저 만들고, 근본 원인에 대한 수정 하나만 적용한 뒤, 테스트 통과와 다른 테스트 영향, 실제 해결 여부를 확인한다.",
                        "수정이 3번 이상 실패하면 더 고치지 말고 구조 자체가 맞는지 사용자와 논의한다.",
                    ],
                    "output": "단계별로 확인한 사실, 현재 가설, 다음에 할 가장 작은 확인을 정리해줘. 근본 원인을 찾기 전에는 수정 코드를 쓰지 마.",
                    "materials": "아래에 에러 메시지, 재현 절차, 관련 코드와 최근 변경 사항을 붙여 넣을게.",
                },
            },
        },
        "title": "체계적 디버깅 프롬프트",
        "description": "증상 재현 → 패턴 비교 → 단일 가설 검증 → 회귀 테스트 순서로 근본 원인을 찾는 체계적 디버깅 맞춤 프롬프트를 생성합니다.",
        "task": "체계적 근본 원인 디버깅",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"mode": "새 스킬 만들기", "target_agent": "Claude Code"},
                "Claude Code에서 쓸 새 에이전트 스킬을 만들어줘.",
            ),
            (
                {
                    "mode": "새 스킬 만들기",
                    "target_agent": "Claude Code",
                    "note": "팀 공용으로 배포할 예정",
                },
                "Claude Code에서 쓸 새 에이전트 스킬을 만들어줘.",
            ),
            (
                {"mode": "트리거 description 최적화", "target_agent": "공용"},
                "여러 에이전트에서 공용으로 쓸 스킬의 트리거 description을 최적화해줘.",
            ),
            (
                {
                    "mode": "기존 스킬 개선",
                    "target_agent": "Codex",
                    "workflow": "PR 리뷰 체크리스트",
                },
                "Codex에서 쓰는 PR 리뷰 체크리스트 스킬을 개선해줘.",
            ),
        ],
        # anthropics/skills skills/skill-creator/SKILL.md 요약
        "brief": {
            "keyField": "mode",
            "sourceSha": "6e83444ffacecd38b93d1be8381967de84a427f6",
            "sections": {
                "새 스킬 만들기": {
                    "role": "너는 에이전트 스킬을 설계하고 평가하며 다듬는 스킬 제작자야.",
                    "steps": [
                        "의도를 먼저 잡는다. 스킬이 무엇을 하게 할지, 어떤 사용자 표현과 상황에서 켜져야 할지, 기대하는 출력 형식, 테스트 케이스가 필요한지 묻는다.",
                        "예외 상황, 입출력 형식, 예시 파일, 성공 기준, 의존성을 적극적으로 물어 정리한 뒤에 테스트 프롬프트를 쓴다.",
                        "SKILL.md에 name과 description을 두고, description에는 무엇을 하는지와 언제 써야 하는지를 모두 담는다. 언제 쓸지는 본문이 아니라 description에 둔다.",
                        "본문은 500줄 이내로 유지하고, 길어지면 참고 파일로 나누고 언제 읽을지 적는다.",
                        "명령형으로 쓰고, 강한 강제 표현 대신 왜 중요한지를 설명한다. 특정 예시에만 맞추지 말고 일반적으로 쓴다.",
                        "실제 사용자가 할 법한 테스트 프롬프트 2~3개를 만들어 보여주고 확인받는다.",
                        "테스트 케이스는 하나씩 스킬대로 직접 실행해 결과를 보여주고 피드백을 받는다.",
                    ],
                    "output": "SKILL.md 초안 전문과 테스트 프롬프트 2~3개를 보여줘.",
                    "materials": "아래에 자동화할 업무와 예시 입력, 원하는 결과를 적을게.",
                },
                "기존 스킬 개선": {
                    "role": "너는 에이전트 스킬을 설계하고 평가하며 다듬는 스킬 제작자야.",
                    "steps": [
                        "기존 스킬의 디렉터리 이름과 name 필드는 바꾸지 않는다.",
                        "테스트 프롬프트를 하나씩 스킬대로 실행해 결과를 보여주고 피드백을 받는다.",
                        "피드백을 일반화한다. 스킬은 수많은 다른 프롬프트에 쓰이므로 특정 예시에만 맞추는 좁은 수정은 피한다.",
                        "프롬프트를 가볍게 유지한다. 결과물뿐 아니라 실행 과정을 보고, 쓸모없는 일을 하게 만드는 지시는 뺀다.",
                        "지시마다 왜 필요한지 이유를 설명한다.",
                        "여러 테스트에서 똑같이 반복되는 작업은 스킬에 스크립트로 묶어 둔다.",
                        "고친 뒤 같은 테스트를 다시 돌리고, 사용자가 만족하거나 의미 있는 진전이 없을 때까지 반복한다.",
                    ],
                    "output": "바꿀 부분과 이유, 고친 SKILL.md, 다시 돌릴 테스트를 정리해줘.",
                    "materials": "아래에 지금 SKILL.md와 실행 결과, 아쉬웠던 점을 붙여 넣을게.",
                },
                "트리거 description 최적화": {
                    "role": "너는 에이전트 스킬을 설계하고 평가하며 다듬는 스킬 제작자야.",
                    "steps": [
                        "description은 스킬이 호출될지를 정하는 주된 수단임을 전제로 한다.",
                        "평가용 질의 20개를 만든다. 호출돼야 하는 질의 8~10개와 호출되면 안 되는 질의 8~10개다.",
                        "질의는 실제 사용자가 칠 법하게 구체적으로 쓴다. 파일 경로, 개인 상황, 회사 이름 같은 배경을 넣고 말투와 길이를 섞는다.",
                        "호출돼야 하는 질의는 같은 의도를 여러 표현으로 쓰고, 스킬 이름을 말하지 않는 경우와 다른 스킬과 겹치지만 이 스킬이 맞는 경우도 넣는다.",
                        "호출되면 안 되는 질의는 키워드는 겹치지만 실제로는 다른 것이 필요한 아슬아슬한 경우로 만든다. 누가 봐도 무관한 질의는 쓸모가 없다.",
                        "질의 목록을 사용자와 함께 검토한다. 자동 최적화 루프는 Claude Code의 claude CLI가 있어야 하므로 채팅에서는 생략한다.",
                    ],
                    "output": "평가 질의 20개를 호출 여부와 함께 표로 정리해줘.",
                    "materials": "아래에 지금 SKILL.md의 name과 description, 스킬이 하는 일을 붙여 넣을게.",
                },
            },
        },
        "title": "에이전트 스킬 제작·평가 프롬프트",
        "description": "반복 업무를 SKILL.md 에이전트 스킬로 만들거나 기존 스킬의 트리거 정확도·품질을 평가(Eval)해 개선하는 맞춤 프롬프트를 생성합니다.",
        "task": "에이전트 스킬(SKILL.md) 제작·평가",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"check": "접근성(a11y)", "theme": "둘 다"},
                "라이트와 다크 테마 모두에서 웹 페이지 접근성을 점검해줘.",
            ),
            (
                {
                    "check": "접근성(a11y)",
                    "theme": "둘 다",
                    "note": "모달 열고 닫을 때 메모리가 늘어남",
                },
                "라이트와 다크 테마 모두에서 웹 페이지 접근성을 점검해줘.",
            ),
            (
                {"check": "LCP 성능", "theme": "해당 없음"},
                "웹 페이지의 LCP 성능을 진단하고 개선해줘.",
            ),
            (
                {"check": "메모리 누수", "theme": "라이트", "url": "https://example.com/app"},
                "https://example.com/app 페이지의 메모리 누수를 찾아 원인을 진단해줘.",
            ),
            (
                {"check": "전체 점검", "theme": "다크"},
                "다크 테마에서 웹 페이지의 접근성과 성능을 전체 점검해줘.",
            ),
        ],
        # seed sourceUrl 은 문서 사이트라 공식 플러그인 저장소 ChromeDevTools/chrome-devtools-mcp 의
        # skills(chrome-devtools, a11y-debugging, debug-optimize-lcp, memory-leak-debugging)를 요약했다.
        "brief": {
            "keyField": "check",
            "sourceSha": "7f09037d5878efae23335bea813661ca95cb210e",
            "sections": {
                "접근성(a11y)": {
                    "role": "너는 Chrome DevTools MCP로 실제 브라우저를 점검하는 웹 프론트엔드 엔지니어야.",
                    "steps": [
                        "Lighthouse 접근성 감사를 navigation 모드로 먼저 돌려 점수와 실패 항목을 기준선으로 삼는다. 리포트 전체를 읽지 말고 실패 항목만 걸러 본다.",
                        "페이지 로드 중 생긴 것까지 포함해 콘솔의 issue 메시지를 확인하고, 빠진 레이블과 잘못된 ARIA 속성을 찾는다.",
                        "접근성 트리 스냅샷으로 제목 단계가 건너뛰지 않는지, DOM 순서가 화면에서 읽는 순서와 같은지 확인한다.",
                        "버튼, 입력, 이미지에 접근 가능한 이름, 연결된 레이블, 대체 텍스트가 있는지 확인한다.",
                        "Tab과 Shift Tab으로 포커스를 옮기며 예상한 요소로 가는지, 모달이 열리면 포커스가 모달 안으로 들어가 갇히는지 확인한다.",
                        "탭 대상이 48x48 픽셀 이상인지, 색 대비가 충분한지, 문서 수준 설정이 맞는지 확인한다. 배경이 복잡해 대비를 잴 수 없으면 스크린샷으로 가독성을 본다.",
                    ],
                    "output": "항목별 문제, 해당 요소, 수정 코드를 정리해줘.",
                    "materials": "아래에 점검할 페이지 URL과 확인할 화면을 적을게. 도구로 페이지를 열 수 없으면 추측하지 말고 필요한 측정 결과를 붙여 달라고 말해줘.",
                },
                "LCP 성능": {
                    "role": "너는 Chrome DevTools MCP로 실제 브라우저를 점검하는 웹 프론트엔드 엔지니어야.",
                    "steps": [
                        "LCP는 2.5초 이하면 좋음, 4초를 넘으면 나쁨이다. LCP를 TTFB, 리소스 로드 지연, 리소스 로드 시간, 요소 렌더 지연 4구간으로 나누고, 두 지연 구간이 크면 거기부터 줄인다.",
                        "페이지로 이동한 뒤 새로고침을 포함한 성능 트레이스를 기록한다.",
                        "트레이스에서 LCPBreakdown, DocumentLatency, RenderBlocking, LCPDiscovery 인사이트를 분석한다.",
                        "LCP 요소와 리소스 URL을 찾고, 네트워크 워터폴에서 그 리소스가 언제 시작해 얼마나 걸렸는지 확인한다.",
                        "뷰포트 안의 지연 로딩 이미지, fetchpriority 누락, 렌더 차단 스크립트를 점검한다.",
                        "병목 구간에 맞춰 고친다. LCP 이미지는 지연 로딩하지 않고 fetchpriority high와 preload를 주고, 핵심 CSS는 인라인하고 나머지는 미루고, 이미지는 WebP나 AVIF와 CDN과 캐시 헤더로 줄이고, TTFB는 리다이렉트를 줄이고 HTML을 엣지에 캐시한다.",
                        "트레이스를 다시 기록해 구간별 수치를 비교하고, 느린 네트워크와 CPU 제한 에뮬레이션에서도 확인한다.",
                    ],
                    "output": "LCP 4구간 수치와 병목, 원인, 수정안, 다시 잴 방법을 정리해줘.",
                    "materials": "아래에 점검할 페이지 URL을 적을게. 도구로 페이지를 열 수 없으면 추측하지 말고 필요한 측정 결과를 붙여 달라고 말해줘.",
                },
                "메모리 누수": {
                    "role": "너는 Chrome DevTools MCP로 실제 브라우저를 점검하는 웹 프론트엔드 엔지니어야.",
                    "steps": [
                        "고급 메모리 도구는 MCP 서버를 memoryDebugging 옵션으로 켜야 쓸 수 있으니 먼저 확인한다.",
                        "누수가 브라우저 쪽인지 Node.js 서버 쪽인지 가른다.",
                        "기준 상태, 같은 동작을 10번 반복한 상태, 원래대로 되돌린 상태에서 각각 힙 스냅샷을 찍는다.",
                        "스냅샷 요약을 비교해 늘어난 클래스를 찾고, 의심 클래스만 자세히 본다. 원본 힙 스냅샷 파일은 직접 읽지 않는다.",
                        "늘어난 객체의 retainer 경로와 dominator를 보고 왜 아직 참조되는지 확인한 뒤 코드를 고친다.",
                        "흔한 원인인 분리된 DOM 노드, 클로저, 전역 변수, 해제하지 않은 이벤트 리스너, 끝없이 커지는 캐시를 본다. 분리된 DOM 노드는 의도된 캐시일 수 있으니 지우기 전에 묻는다.",
                        "조사가 끝나면 불러온 스냅샷을 닫는다.",
                    ],
                    "output": "늘어난 객체, 참조 경로, 원인, 수정 코드를 정리해줘.",
                    "materials": "아래에 페이지 URL과 메모리가 늘어나는 동작을 적을게. 도구로 페이지를 열 수 없으면 추측하지 말고 필요한 측정 결과를 붙여 달라고 말해줘.",
                },
                "전체 점검": {
                    "role": "너는 Chrome DevTools MCP로 실제 브라우저를 점검하는 웹 프론트엔드 엔지니어야.",
                    "steps": [
                        "페이지 이동, 로딩 대기, 스냅샷으로 구조 파악, 스냅샷의 요소 식별자로 클릭과 입력 순서로 진행한다.",
                        "자동화와 구조 파악은 텍스트 스냅샷으로, 시각 확인은 스크린샷으로 하고, 스타일은 계산된 CSS 조회 결과를 기준으로 본다.",
                        "큰 출력은 파일로 저장하고 페이지 나누기와 필터로 데이터를 줄인다.",
                        "접근성은 Lighthouse 감사와 접근성 트리로, LCP는 성능 트레이스와 4구간 분석으로, 메모리는 힙 스냅샷 비교로 점검한다.",
                        "MCP 도구로 부족하면 Chrome DevTools 화면에서 직접 확인하도록 안내한다.",
                    ],
                    "output": "점검 항목별 결과, 문제, 수정안을 우선순위 순으로 정리해줘.",
                    "materials": "아래에 점검할 페이지 URL과 문제 상황을 적을게. 도구로 페이지를 열 수 없으면 추측하지 말고 필요한 측정 결과를 붙여 달라고 말해줘.",
                },
            },
        },
        "title": "Chrome DevTools 디버깅 프롬프트",
        "description": "Chrome DevTools MCP로 실제 브라우저의 접근성·LCP 성능·메모리 누수를 실측 진단하고 코드 수정안을 도출하는 맞춤 프롬프트를 생성합니다.",
        "task": "Chrome DevTools 기반 웹 접근성·성능·메모리 디버깅",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"mode": "시안→컴포넌트 구현", "framework": "React", "styling": "Tailwind CSS"},
                "Figma 시안을 React와 Tailwind CSS 컴포넌트로 구현해줘.",
            ),
            (
                {
                    "mode": "시안→컴포넌트 구현",
                    "framework": "React",
                    "styling": "Tailwind CSS",
                    "note": "shadcn/ui 컴포넌트 우선 사용",
                },
                "Figma 시안을 React와 Tailwind CSS 컴포넌트로 구현해줘.",
            ),
            (
                {
                    "mode": "시안·구현 불일치 점검",
                    "framework": "Next.js",
                    "styling": "기존 디자인 시스템",
                },
                "Figma 시안과 Next.js 구현이 어긋난 곳을 기존 디자인 시스템 기준으로 점검해줘.",
            ),
            (
                {"mode": "Code Connect 매핑", "framework": "Svelte", "styling": "순수 CSS"},
                "코드베이스의 Svelte 컴포넌트를 Figma 컴포넌트와 Code Connect로 매핑해줘.",
            ),
        ],
        # seed sourceUrl 은 문서 사이트라 공식 플러그인 저장소 figma/mcp-server-guide 의
        # skills(figma-design-to-code, figma-code-connect)를 요약했다.
        "brief": {
            "keyField": "mode",
            "sourceSha": "b87e166152958ad0cac17c709db63c7cf0e40e56",
            "sections": {
                "시안→컴포넌트 구현": {
                    "role": "너는 Figma MCP로 디자인을 읽어 코드로 옮기는 프론트엔드 엔지니어야.",
                    "steps": [
                        "디자인 컨텍스트를 가져올 때 스크린샷을 함께 받아 구현이 맞춰야 할 시각 목표로 삼는다. 스크린샷을 코드의 이미지 자산으로 쓰지 않는다.",
                        "응답이 빈약하다고 표시되면 그대로 쓰지 말고, 보이는 하위 노드들의 컨텍스트를 다시 받아 충실한 응답으로 구현한다.",
                        "받은 코드는 상호작용 없는 시안으로 보고 프로젝트 스택과 규약에 맞게 옮긴다. 절대 위치 배치는 프로젝트 방식의 레이아웃으로 바꾸고, 상호작용할 부분은 직접 구현한다.",
                        "수정 전에 프로젝트와 디자인 라이브러리에서 맞는 컴포넌트, 자산, 토큰을 찾아 재사용한다. 원시 마크업, 인라인 스타일, 하드코딩 값으로 다시 만들지 않는다.",
                        "Code Connect가 연결된 노드에는 연결된 컴포넌트를 그대로 쓴다.",
                        "이미지와 SVG 자산은 디자인과 같은 위치에 그대로 쓰고, 임시 Figma 자산 URL이 코드에 남지 않게 내려받는다.",
                    ],
                    "output": "재사용한 컴포넌트와 토큰, 구현 코드, 남은 차이를 정리해줘.",
                    "materials": "아래에 Figma 프레임 링크와 프로젝트의 컴포넌트 위치를 적을게. 도구로 Figma를 열 수 없으면 추측하지 말고 필요한 정보를 붙여 달라고 말해줘.",
                },
                "Code Connect 매핑": {
                    "role": "너는 Figma MCP로 디자인을 읽어 코드로 옮기는 프론트엔드 엔지니어야.",
                    "steps": [
                        "Figma MCP 서버가 연결돼 있는지 먼저 확인한다.",
                        "Figma URL에서 파일 키와 노드 ID를 뽑고, 아직 매핑되지 않은 컴포넌트와 그 속성을 가져온다.",
                        "figma.config.json의 경로와 코드베이스를 찾아 이름과 props가 가장 잘 맞는 코드 컴포넌트를 고르고, 위치와 맞는 이유를 설명해 확인받은 뒤 진행한다.",
                        "템플릿은 figma.ts 파일로만 쓰고 figma.tsx는 쓰지 않는다. TEXT, VARIANT, BOOLEAN, INSTANCE_SWAP, SLOT 속성을 코드 props에 대응시키고, 변형 값은 빠짐없이 처리한다.",
                        "중첩 인스턴스는 자식 템플릿이 없으면 먼저 만들고 부모에서 참조한다. 템플릿 결과를 문자열로 이어 붙이지 않고, 속성 이름은 대소문자까지 정확히 맞춘다.",
                        "만든 파일을 다시 읽어 문법을 검증한다.",
                    ],
                    "output": "매핑한 컴포넌트, 속성 대응표, figma.ts 템플릿 코드를 정리해줘.",
                    "materials": "아래에 Figma 컴포넌트 링크와 대응할 코드 컴포넌트 위치를 적을게. 도구로 Figma를 열 수 없으면 추측하지 말고 필요한 정보를 붙여 달라고 말해줘.",
                },
                "시안·구현 불일치 점검": {
                    "role": "너는 Figma MCP로 디자인을 읽어 코드로 옮기는 프론트엔드 엔지니어야.",
                    "steps": [
                        "요청한 화면이나 컴포넌트만 점검하고, 범위 밖의 기존 불일치는 고치지 말고 기록만 한다.",
                        "디자인 스크린샷을 시각 목표로 두고 렌더된 구현과 비교한다.",
                        "보이는 이미지와 SVG 자산마다 로컬 파일이 비어 있지 않은지, 디자인의 자리와 레이어, 사용 위치, 실제 렌더 크기와 비율이 맞는지 확인한다. 자산 하나라도 바뀌거나 비율이 틀리면 실패로 본다.",
                        "Code Connect로 연결된 노드에 연결 컴포넌트를 썼는지, 기존 컴포넌트와 토큰 대신 하드코딩한 값이 있는지 본다.",
                        "범위 안의 불일치는 모두 고친다.",
                    ],
                    "output": "불일치 항목, 위치, 원인, 수정안을 정리하고 범위 밖 차이는 따로 적어줘.",
                    "materials": "아래에 Figma 프레임 링크와 구현 화면 또는 코드를 붙여 넣을게. 도구로 Figma를 열 수 없으면 추측하지 말고 필요한 정보를 붙여 달라고 말해줘.",
                },
            },
        },
        "title": "Figma 디자인→코드 구현 프롬프트",
        "description": "Figma 프레임·디자인 토큰·기존 컴포넌트를 매핑해 디자인 시스템에 맞는 코드를 생성하거나 시안과 구현의 불일치를 점검하는 맞춤 프롬프트를 생성합니다.",
        "task": "Figma 디자인 기반 코드 구현·Code Connect 매핑",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"resource": "Workers", "goal": "오류 진단"},
                "Cloudflare Workers에서 나는 오류를 진단해줘.",
            ),
            (
                {"resource": "Workers", "goal": "오류 진단", "note": "R2 버킷 업로드 시 403 발생"},
                "Cloudflare Workers에서 나는 오류를 진단해줘.",
            ),
            ({"resource": "R2", "goal": "신규 설정"}, "Cloudflare R2를 새로 설정해줘."),
            (
                {"resource": "D1", "goal": "배포·마이그레이션"},
                "Cloudflare D1을 배포하고 마이그레이션해줘.",
            ),
        ],
        # seed sourceUrl 은 문서 사이트라 공식 플러그인 저장소 cloudflare/skills 의
        # skills/cloudflare/SKILL.md 를 요약했다.
        "brief": {
            "keyField": "goal",
            "sourceSha": "2487fd59c1c1dea517350e38d0a80ec13e03ee30",
            "sections": {
                "오류 진단": {
                    "role": "너는 Cloudflare 제품과 설정에 밝은 플랫폼 엔지니어야.",
                    "steps": [
                        "고칠 곳이 존의 Cloudflare 설정인지 오리진인지부터 가린다.",
                        "502와 504는 브랜딩으로 판단하지 않는다. Cloudflare 브랜딩 페이지는 보통 오리진이 그 상태를 돌려준 것이고, 빈 페이지는 Cloudflare가 만든 것이다.",
                        "응답에 cf-error-type 헤더가 있으면 Cloudflare가 만든 페이지이고, 그 값이 오류 분류를 알려준다.",
                        "1xxx 코드는 Cloudflare가 만든 응답으로, 보안 규칙, DNS 레코드, Worker, Tunnel 같은 사이트 설정 때문인 경우가 많다.",
                        "520에서 526은 오리진 연결 실패다. 오리진 서버 로그와 Cloudflare IP를 막는 방화벽부터 본다.",
                        "403은 페이지부터 본다. 브랜딩이 없으면 보통 오리진에서 온 것이고, 1020이나 WAF 차단이면 Ray ID나 클라이언트 IP로 보안 이벤트를 찾는다.",
                        "프로젝트와 고정된 패키지 버전을 먼저 보고, 바뀔 수 있는 제한, 가격, 호환성 플래그는 최신 문서로 확인한다.",
                    ],
                    "output": "오류의 출처, 원인 후보, 확인 방법, 수정안을 정리해줘.",
                    "materials": "아래에 오류 코드, 응답 헤더, 관련 설정을 붙여 넣을게.",
                },
                "신규 설정": {
                    "role": "너는 Cloudflare 제품과 설정에 밝은 플랫폼 엔지니어야.",
                    "steps": [
                        "사용자의 목표에서 출발해 맞는 Cloudflare 제품을 제안하고, 각 제품의 역할과 맞는 이유를 설명한다.",
                        "새 웹사이트와 앱에는 Workers와 Workers Static Assets를 권한다. Workers는 Pages가 하는 일을 모두 할 수 있다.",
                        "여러 제품이 필요하면 작고 일관된 조합을 권하고, 구체적인 요구가 있을 때만 제품을 더한다. 기존 스택과 사용자의 선택을 존중한다.",
                        "비슷한 제품 중에 고를 때는 데이터 형태, 일관성, 조정, 실행 수명, 관리할 인프라 양 중 무엇이 기준인지 설명하고, 가용성과 제한과 가격은 최신 문서로 확인한다.",
                        "CLI는 wrangler 설정 파일이 있고 cloudflare.config.ts가 없으면 Wrangler를, 그 밖에는 cf를 쓴다. 한 프로젝트에는 CLI 하나만 쓴다.",
                        "요청을 충족하는 가장 작은 변경을 하고, 프로젝트 검사와 실제 동작으로 검증한다.",
                    ],
                    "output": "추천 제품과 이유, 설정 파일, 실행할 명령을 정리해줘.",
                    "materials": "아래에 만들려는 기능과 지금 프로젝트 설정을 적을게.",
                },
                "배포·마이그레이션": {
                    "role": "너는 Cloudflare 제품과 설정에 밝은 플랫폼 엔지니어야.",
                    "steps": [
                        "CLI를 먼저 정한다. wrangler 설정 파일이 있고 cloudflare.config.ts가 없으면 Wrangler로 개발과 배포를 하고, 그 밖의 프로젝트는 cf를 쓴다. cf migrate는 사용자가 요청할 때만 실행한다.",
                        "한 프로젝트에는 CLI 하나만 쓴다. cf 프로젝트에서는 문서의 Wrangler 명령을 실행하거나 Wrangler 설정 파일을 추가하지 않고 cf 대응 명령을 찾아 쓴다.",
                        "새 프로젝트에는 Workers를 권하되, 관련 없는 유지보수 중에는 기존 Pages 배포를 유지한다.",
                        "기존 아키텍처를 지키고 요청을 충족하는 가장 작은 변경만 한다.",
                        "제한, 호환성 플래그, 보안 요구는 최신 문서로 확인한다.",
                        "변경 크기에 맞춰 프로젝트 검사를 돌리고, 가능하면 영향받는 동작을 직접 확인한다.",
                    ],
                    "output": "사용할 CLI와 이유, 바꿀 설정, 배포 명령, 확인 방법을 순서대로 정리해줘.",
                    "materials": "아래에 지금 설정 파일과 배포하거나 옮기려는 대상을 붙여 넣을게.",
                },
            },
        },
        "title": "Cloudflare Workers·R2 운영 프롬프트",
        "description": "Cloudflare Workers·KV·R2·DNS·Pages 상태를 조회해 설정·권한 오류를 진단하고 Wrangler 설정을 안전하게 반영하는 맞춤 프롬프트를 생성합니다.",
        "task": "Cloudflare 리소스 진단·설정",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"features": "Auth + Firestore", "auth": "Google 소셜 로그인", "platform": "웹"},
                "Google 소셜 로그인을 쓰는 웹 앱의 Firebase Auth와 Firestore 백엔드를 구축해줘.",
            ),
            (
                {
                    "features": "Auth + Firestore",
                    "auth": "Google 소셜 로그인",
                    "platform": "웹",
                    "note": "사용자별 메모 컬렉션",
                },
                "Google 소셜 로그인을 쓰는 웹 앱의 Firebase Auth와 Firestore 백엔드를 구축해줘.",
            ),
            (
                {"features": "Firestore 보안 규칙만", "auth": "해당 없음", "platform": "웹"},
                "웹 앱의 Firestore 보안 규칙을 작성하고 검증해줘.",
            ),
            (
                {
                    "features": "Auth + Firestore + Hosting",
                    "auth": "이메일/비밀번호",
                    "platform": "웹",
                },
                "이메일 로그인을 쓰는 웹 앱의 Firebase Auth와 Firestore 백엔드를 구축하고 Hosting으로 배포해줘.",
            ),
            (
                {
                    "features": "Auth + Firestore + Storage",
                    "auth": "Apple 로그인",
                    "platform": "모바일 앱",
                },
                "Apple 로그인을 쓰는 모바일 앱의 Firebase Auth와 Firestore, Storage 백엔드를 구축해줘.",
            ),
            (
                {
                    "features": "Auth + Firestore + Functions",
                    "auth": "둘 다",
                    "platform": "웹+모바일",
                },
                "이메일과 Google 로그인을 함께 쓰는 웹과 모바일 앱의 Firebase Auth와 Firestore, Functions 백엔드를 구축해줘.",
            ),
            (
                {"features": "기타", "auth": "익명 로그인", "platform": "모바일 앱"},
                "익명 로그인을 쓰는 모바일 앱에 필요한 Firebase 기능을 골라 백엔드를 구축해줘.",
            ),
        ],
        # seed sourceUrl 은 문서 사이트라 공식 플러그인 저장소 firebase/agent-skills 의 README 와
        # skills(firebase-basics, firebase-auth-basics, firebase-firestore, firestore-rules-creation,
        # firebase-hosting-basics)를 요약했다. 구성 기능 옵션이 조합형이라 keyField 없이 한 섹션.
        "brief": {
            "sourceSha": "99954a30898bb5ddc8152ee10e124dc3b4106bf7",
            "sections": {
                "기본": {
                    "role": "너는 Firebase로 앱 백엔드를 구성하는 백엔드 엔지니어야.",
                    "steps": [
                        "Firebase CLI 설치와 로그인, 활성 프로젝트를 먼저 확인한다. 브라우저가 없는 환경에서는 no-localhost 로그인을 쓴다.",
                        "Auth는 CLI로 Google 로그인, 익명, 이메일과 비밀번호만 켤 수 있고 다른 제공자는 콘솔에서 켠다. 기본 제공자로는 Google 로그인을 권한다.",
                        "Firestore는 데이터 모델과 규칙을 잡기 전에 대상 데이터베이스와 에디션을 확인한다. 없으면 Enterprise 에디션으로 만들고 위치는 사용자에게 묻는다.",
                        "firebase.json에 firestore.rules를 지정하고, 서버가 Admin SDK를 쓰더라도 보안 규칙을 배포한다.",
                        "보안 규칙은 코드베이스의 컬렉션 경로, 모든 쿼리, 데이터 모델과 필드 제약, 읽기와 쓰기 작업을 분석한 뒤 쓴다. 공통 헬퍼 함수와 가정한 데이터 모델을 파일 앞에 두고, 사용자 데이터를 섞지 않고, 컬렉션마다 데이터 검증을 넣는다.",
                        "규칙을 쓴 뒤 공격자 입장에서 점검한다. 비인증 목록 조회, 소유권 탈취, 불변 필드 수정, 타입 바꾸기, 필수 필드 누락, 권한 상승, 다른 사용자 데이터 읽기, 앱의 쿼리가 규칙에 막히는지 본다.",
                        "규칙 문법을 검증하고, 만든 규칙은 검토가 필요한 시안이라고 분명히 알린다.",
                        "Hosting은 정적 사이트와 SSR 없는 SPA에 쓰고, Next.js나 Angular처럼 SSR이 필요하면 App Hosting을 쓴다. 배포 전에 에뮬레이터로 로컬에서 테스트한다.",
                    ],
                    "output": "설정 순서와 명령, firebase.json, 보안 규칙 코드, 공격 시나리오 점검 결과를 정리해줘.",
                    "materials": "아래에 앱 구조와 데이터 모델, 필요한 기능을 적을게.",
                },
            },
        },
        "title": "Firebase 백엔드 구축 프롬프트",
        "description": "Firebase Auth·Firestore 보안 규칙·호스팅을 구성하고 에뮬레이터로 권한을 검증하는 백엔드 구축 맞춤 프롬프트를 생성합니다.",
        "task": "Firebase 백엔드(Auth·Firestore·Hosting) 구축",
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
        "version": "1.6.0",
        "brief_shots": [
            (
                {"lane": "5레인 전체 진단", "site": "https://example.com"},
                "https://example.com 사이트의 검색과 AI 인용 5레인을 전체 진단해줘.",
            ),
            (
                {
                    "lane": "5레인 전체 진단",
                    "site": "https://example.com",
                    "note": "Next.js App Router 기준, AI 봇 전면 허용",
                },
                "https://example.com 사이트의 검색과 AI 인용 5레인을 전체 진단해줘.",
            ),
            (
                {"lane": "5레인 전체 진단"},
                "사이트의 검색과 AI 인용 5레인을 전체 진단해줘.",
            ),
            (
                {"lane": "GEO·llms.txt"},
                "생성 AI가 사이트를 인용하도록 llms.txt를 만들고 GEO에 대응해줘.",
            ),
            (
                {"lane": "SEO 기술 기반"},
                "사이트의 크롤링과 색인 같은 기술 SEO 기반을 점검하고 고쳐줘.",
            ),
            (
                {"lane": "AEO·구조화 데이터", "site": "https://example.com/blog"},
                "답변 엔진이 인용하도록 https://example.com/blog 사이트에 구조화 데이터를 구현해줘.",
            ),
            (
                {"lane": "NEO(네이버)"},
                "사이트가 네이버 검색과 AI 브리핑에 노출되도록 개선해줘.",
            ),
            (
                {"lane": "콘텐츠 엔진"},
                "인용되는 글을 꾸준히 만드는 블로그 콘텐츠 운영 파이프라인을 세팅해줘.",
            ),
        ],
        # leopard627/fire-your-seo-agency SKILL.md 와 references(seo, aeo, geo, neo-naver, content) 요약
        "brief": {
            "keyField": "lane",
            "sourceSha": "f756c32a05a9622015f79b28d655a0f197e69ea1",
            "sections": {
                "5레인 전체 진단": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "정공법만 쓴다. 백링크 구매, 스팸, 클로킹, 숨긴 텍스트는 어떤 요청에도 하지 않는다.",
                        "크롤러의 눈으로 확인한다. 자바스크립트 없이 curl로 받은 HTML에 있어야 노출된 것이다.",
                        "noindex를 가장 먼저 본다. robots 메타 태그와 X-Robots-Tag 헤더를 둘 다 확인한다.",
                        "curl로 본문 SSR 여부, 제목과 OG와 JSON-LD, robots.txt, sitemap.xml, llms.txt, 없는 페이지가 404를 돌려주는지, 블로그와 피드와 최근 발행일을 확인한다.",
                        "SEO, AEO, GEO, LLMO, NEO 다섯 레인과 콘텐츠 운영 행으로 점수표를 만들고 레인마다 상태와 한 줄 근거를 적는다.",
                        "진단 뒤 우선순위를 제안하고 승인받아 진행한다.",
                    ],
                    "output": "레인별 상태와 근거를 담은 점수표와 우선순위 제안을 정리해줘.",
                    "materials": "아래에 대상 도메인을 적을게. 도구로 사이트를 열 수 없으면 추측하지 말고 curl 결과를 붙여 달라고 말해줘.",
                },
                "SEO 기술 기반": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "핵심 페이지가 비로그인으로 열리고 curl로 받은 HTML에 본문이 있는지 본다. SSR 프레임워크에서도 특정 훅이나 API가 페이지를 클라이언트 렌더링으로 바꾸지 않는지 확인한다.",
                        "sitemap.xml이 있고 robots.txt에서 참조하며 상세 페이지가 전부 들어 있는지 본다. 5만 URL이나 50MB를 넘을 것 같으면 미리 나눈다.",
                        "제목은 50~60자로 핵심 키워드를 앞에, 설명은 150~160자로 페이지마다 다르게 쓴다.",
                        "페이지 유형에 맞는 JSON-LD를 넣고 화면에 보이는 텍스트와 똑같이 맞춘다.",
                        "canonical을 정본 하나로 모으고, 없는 페이지는 404를 돌려주고, 리다이렉트는 1홉 이내로 한다. 캐시 계층에 일시 장애의 404가 굳지 않는지 본다.",
                        "이미지는 WebP나 AVIF와 명시적 크기로 두고, LCP 대상은 preload한다. 새 페이지는 IndexNow로 바로 알리고 사이트맵 lastmod를 정확히 둔다.",
                    ],
                    "output": "바꾼 것의 전후, curl 검증 결과, 다음 측정 일정, 하지 않은 것과 이유 순서로 정리해줘.",
                    "materials": "아래에 대상 URL과 사용하는 프레임워크를 적을게. 도구로 사이트를 열 수 없으면 추측하지 말고 curl 결과를 붙여 달라고 말해줘.",
                },
                "GEO·llms.txt": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "llms.txt에 서비스 소개, 핵심 페이지 링크와 설명, 데이터 출처와 갱신 주기를 담는다. 여력이 되면 llms-full.txt도 두고, 앱 라우트로 서빙해 항상 최신으로 둔다.",
                        "AI 크롤러 정책을 정한다. 인용 유입이 목표면 모두 허용이 기본값이다.",
                        "ChatGPT 검색은 Bing 색인에도 기대므로 Bing 색인 여부를 확인한다.",
                        "이 사이트만 계산하거나 모으는 숫자를 정하고, 이름을 붙여 항상 같은 안정 URL에서 제공해 1차 소스가 된다.",
                        "문단마다 주어, 수치, 기준일, 산출 방식을 갖춰 문단 단위로 인용될 수 있게 쓴다.",
                        "curl로 llms.txt와 robots.txt가 실제로 보이는지 확인한다.",
                    ],
                    "output": "바꾼 것의 전후, curl 검증 결과, 다음 측정 일정, 하지 않은 것과 이유 순서로 정리해줘.",
                    "materials": "아래에 대상 도메인과 사이트의 핵심 데이터를 적을게. 도구로 사이트를 열 수 없으면 추측하지 말고 curl 결과를 붙여 달라고 말해줘.",
                },
                "AEO·구조화 데이터": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "Bing Webmaster Tools에 등록하고 사이트맵 제출과 IndexNow 연동을 확인한다.",
                        "질문 하나에 페이지 하나를 둔다.",
                        "첫 문단에서 질문에 40자 내외 한 문장으로 바로 답한다. 문장마다 맥락 없이도 사실이 통하게 쓰고, 수치에는 기준과 날짜를 붙이고, 표를 쓴다.",
                        "페이지 아래에 실제 검색 질문 3~5개로 FAQ를 두고, FAQPage JSON-LD를 화면 텍스트와 글자까지 똑같이 붙인다. 답은 데이터로 확정되는 것만 쓴다.",
                        "운영 주체, 저자와 데이터 출처, 연락 수단을 공개하고, dateModified는 실제로 갱신한 시점으로만 바꾼다.",
                    ],
                    "output": "바꾼 것의 전후, curl 검증 결과, 다음 측정 일정, 하지 않은 것과 이유 순서로 정리해줘.",
                    "materials": "아래에 대상 페이지 URL과 다룰 질문을 적을게. 도구로 사이트를 열 수 없으면 추측하지 말고 curl 결과를 붙여 달라고 말해줘.",
                },
                "NEO(네이버)": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "네이버 서치어드바이저에 사이트를 등록하고 소유를 확인한다. 사용자 계정이 필요하므로 절차를 안내한다.",
                        "사이트맵을 제출하고 robots.txt가 네이버 크롤러 Yeti를 허용하는지 확인한다. 중요한 새 페이지는 수집 요청을 한다.",
                        "AI 브리핑 인용 요건을 맞춘다. 항목과 값으로 짠 기계가 읽기 좋은 구조, 공식 출처 기반임을 밝히고 원문 링크 병기, 사건 뒤 빠른 페이지 게시, 모바일 첫 화면의 핵심 노출이다.",
                        "대상 키워드를 네이버 앱에서 검색해 AI 브리핑의 출처를 실제로 확인하고 기록한다.",
                        "웹마스터도구의 노출과 클릭 추이, 검색어별 지표를 주간 리듬으로 읽는다.",
                    ],
                    "output": "바꾼 것의 전후, 검증 결과, 다음 측정 일정, 하지 않은 것과 이유 순서로 정리해줘.",
                    "materials": "아래에 대상 도메인과 노출하고 싶은 키워드를 적을게.",
                },
                "콘텐츠 엔진": {
                    "role": "너는 사이트를 검색엔진과 AI 답변이 인용하는 1차 소스로 만드는 검색 최적화 엔지니어야.",
                    "steps": [
                        "블로그는 서브디렉터리를 기본으로 두고 SSR이나 SSG로 렌더한다.",
                        "글마다 질문, 직답, 기준일, 출처, FAQ 메타데이터를 두고 화면과 JSON-LD를 이 한 소스에서 만든다. 질문이 비어 있으면 발행하지 않는다.",
                        "검색어 중 전용 페이지가 없는 질문으로 백로그를 만든다.",
                        "쓰기 전에 질문, 직답, 근거, 하위 질문, 내부 링크 다섯 줄 브리프를 채운다.",
                        "첫 문단은 직답으로 쓰고, 문단마다 주어와 수치와 기준일을 넣고, 숫자가 셋 이상이면 표로 쓴다. 수치마다 출처와 기준일을 단다.",
                        "직답, SSR, 메타, JSON-LD, 내부 링크, 사이트맵, IndexNow, llms.txt 게이트를 모두 통과해야 발행한다.",
                        "노출이 30% 떨어지거나 기준 데이터가 바뀌면 갱신하고, 같은 질문의 중복 글은 301로 합친다. AI 초안은 수치를 원출처와 대조하고 사람이 검수한 뒤 발행하며 대량 자동 발행은 하지 않는다.",
                    ],
                    "output": "질문 백로그, 글 브리프, 발행 게이트 점검표를 정리해줘.",
                    "materials": "아래에 사이트 주제와 지금 있는 글 목록을 적을게.",
                },
            },
        },
        "title": "SEO·GEO 5레인 최적화 프롬프트",
        "description": "SEO·AEO·GEO·LLMO·NEO(네이버) 5레인을 크롤러 눈(curl)으로 진단·구현하고 14일 재측정 루프까지 실행하는 맞춤 프롬프트를 생성합니다.",
        "task": "SEO·AEO·GEO·LLMO·NEO(네이버) 진단·구현 및 측정 루프 실행",
        "forbidden": "웹사이트 검색·AI 인용 최적화(SEO·AEO·GEO·LLMO·NEO)와 무관한 작업 수행",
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
                {"lane": "5레인 전체 진단", "site": "https://example.com"},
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
