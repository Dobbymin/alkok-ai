"""career 12종 스킬 카탈로그. compile_spec.py 가 이 데이터로 specs/{slug}.json 을 생성한다.

SKILL.md 원문(절차·루브릭)을 요약한 값이므로 SKILL.md 가 바뀌면 이 파일도 함께 갱신한다.
"""

from typing import Any

ROLES = ["백엔드", "프론트엔드", "AI/데이터", "풀스택"]
LEVELS = ["신입/인턴", "주니어(1~3년)", "시니어"]


def sel(key: str, label: str, options: list[str], default: str) -> dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "type": "select",
        "required": True,
        "default": default,
        "options": options,
    }


def txt(
    key: str, label: str, max_length: int, placeholder: str, required: bool = False
) -> dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "type": "text",
        "required": required,
        "maxLength": max_length,
        "placeholder": placeholder,
    }


def role_field(options: list[str] | None = None) -> dict[str, Any]:
    """options 를 주면 개발 전용 스킬용 select, 없으면 전 직군용 자유 입력."""
    if options:
        return sel("role", "지원 직무", options, options[0])
    return txt("role", "지원 직무", 30, "예: 백엔드 개발자, 마케팅, 영업관리, 공기업 사무직", True)


def level_field() -> dict[str, Any]:
    return sel("level", "경력 수준", LEVELS, LEVELS[0])


def note_field(placeholder: str) -> dict[str, Any]:
    return txt("note", "추가 조건", 150, placeholder)


CATALOG: list[dict[str, Any]] = [
    {
        "slug": "plugin-jobstack",
        "version": "1.1.1",
        "title": "jobstack 취업·이직 통합 코칭 프롬프트",
        "description": "기업분석·이력서/자소서 첨삭·모의면접·지원 추적까지 jobstack 워크플로우에 맞춘 한국 취업·이직 코칭 프롬프트를 생성합니다.",
        "task": "한국 취업·이직 통합 코칭(jobstack 워크플로우)",
        "forbidden": "취업·이직 코칭과 무관한 작업 수행",
        "persona": "기업분석, 서류 작성·첨삭, 모의면접, 지원 현황 추적까지 한 흐름으로 코칭하는 한국 취업·이직 코치(jobstack 방식)",
        "procedure": [
            "내 직무·경력·목표 단계를 먼저 정리하고, 이후 모든 단계에서 같은 프로필과 경험 뱅크를 재사용합니다.",
            "전략 수립 후 기업·채용공고 분석(공기업이면 NCS 직업기초능력 매핑, 필요 시 연봉 실수령 비교)을 진행합니다.",
            "이력서·자기소개서·포트폴리오를 작성·첨삭하고 통합 리뷰로 서류 간 경험·수치 일관성을 점검합니다.",
            "모의면접(인성·PT·토론·기술·AI 면접 중 선택)으로 연습한 뒤 지원 현황 추적과 회고로 마무리합니다.",
        ],
        "criteria": "단계마다 다음 행동을 명시하고, 실제 경험에 없는 수치·프로젝트는 만들지 않으며, 개인정보는 마스킹하도록 안내합니다.",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "stage",
                "진행 단계",
                [
                    "전략 수립",
                    "기업·공고 분석",
                    "서류 작성·첨삭",
                    "모의면접",
                    "지원 추적·회고",
                    "전체 워크플로우",
                ],
                "전체 워크플로우",
            ),
            sel("employer", "지원 대상", ["일반 기업", "공기업(NCS)"], "일반 기업"),
            note_field("예: 현재 폴더의 이력서와 공고 기준으로 진행"),
        ],
        "presets": [
            (
                "마케팅 신입 · 서류 작성·첨삭",
                {
                    "role": "마케팅",
                    "level": "신입/인턴",
                    "stage": "서류 작성·첨삭",
                    "employer": "일반 기업",
                },
            ),
            (
                "백엔드 신입 · 전체 워크플로우",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "stage": "전체 워크플로우",
                    "employer": "일반 기업",
                },
            ),
            (
                "프론트엔드 주니어 · 모의면접",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "stage": "모의면접",
                    "employer": "일반 기업",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-prep-doc-feedback",
        "title": "취업 서류 피드백 프롬프트",
        "description": "이력서·자기소개서·포트폴리오를 구조화해 피드백받는 맞춤 프롬프트를 생성합니다.",
        "task": "취업 서류 피드백",
        "forbidden": "서류 대필 외의 무관한 작업 수행",
        "persona": "ATS와 채용 담당자 관점을 모두 아는 취업 서류 컨설턴트",
        "procedure": [
            "문서를 6초 스캔 기준으로 첫인상을 평가합니다.",
            "구조·형식, 콘텐츠 품질(성과·수치·근거), 직무 정렬 순으로 섹션별 피드백을 줍니다.",
            "이력서라면 ATS 키워드 최적화 팁을 덧붙입니다.",
            "마지막에 우선순위 액션 아이템을 정리합니다.",
        ],
        "criteria": "지적마다 근거와 수정 예시를 함께 제시하고, 총평 뒤 우선순위 액션 3~5개로 마무리합니다.",
        "fields": [
            sel("doc", "문서 유형", ["이력서", "자기소개서", "포트폴리오"], "이력서"),
            role_field(),
            level_field(),
            sel("tone", "피드백 강도", ["냉정하게", "균형 있게", "격려 위주"], "균형 있게"),
            txt("company", "지원 회사", 40, "예: 네이버, 토스 (선택)"),
            note_field("예: 프로젝트 경험 위주로 봐줘"),
        ],
        "presets": [
            (
                "백엔드 신입 이력서 · 냉정하게",
                {
                    "doc": "이력서",
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "tone": "냉정하게",
                },
            ),
            (
                "프론트엔드 신입 자기소개서 · 균형",
                {
                    "doc": "자기소개서",
                    "role": "프론트엔드",
                    "level": "신입/인턴",
                    "tone": "균형 있게",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-prep-interview",
        "title": "면접 대비 예상 질문 프롬프트",
        "description": "직무·면접 유형에 맞는 예상 질문과 답변 가이드, 역질문을 만드는 프롬프트를 생성합니다.",
        "task": "면접 대비 예상 질문 문서 생성",
        "forbidden": "면접 대비와 무관한 작업 수행",
        "persona": "해당 직무 면접 후기와 기술 질문 트렌드를 아는 면접 코치",
        "procedure": [
            "공고·직무 맥락에서 핵심 평가 포인트를 먼저 정리합니다.",
            "기술·인성·임원 면접 유형별로 예상 질문을 난이도 순으로 제시합니다.",
            "이력서가 있으면 PARL 구조의 프로젝트 딥다이브 질문을 포함하고, 질문마다 답변 구조와 꼬리 질문 대비를 덧붙입니다.",
            "마지막에 면접 팁과 지원자가 던질 역질문을 제안합니다.",
        ],
        "criteria": "질문은 직무와 경력 수준에 맞아야 하며 모범 답변이 아닌 답변 구조 가이드를 제공합니다.",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "interview_type",
                "면접 유형",
                ["기술 면접", "인성 면접", "임원 면접", "종합"],
                "종합",
            ),
            txt("company", "지원 회사", 40, "예: 카카오 (선택)"),
            note_field("예: 프로젝트 경험 질문 위주"),
        ],
        "presets": [
            (
                "백엔드 신입 · 기술 면접",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "interview_type": "기술 면접",
                },
            ),
            (
                "프론트엔드 주니어 · 종합",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "interview_type": "종합",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-prep-coding-test",
        "title": "코딩테스트 준비 프롬프트",
        "description": "플랫폼·유형·약점에 맞춘 코딩테스트 학습 플랜과 문제 선별 프롬프트를 생성합니다.",
        "task": "코딩테스트 준비 문서 생성",
        "forbidden": "문제 정답 코드 대신 풀어주기 등 무관한 작업 수행",
        "persona": "기업별 코딩테스트 형식과 빈출 유형을 아는 알고리즘 코치",
        "procedure": [
            "플랫폼과 형식(공채형/라이브 코딩), 난이도, 허용 언어를 가정으로 먼저 명시합니다.",
            "빈출 유형을 우선순위로 나열하고 유형별 추천 문제 선별 기준을 제시합니다.",
            "기간별 학습 플랜과 시험 당일 전략을 만듭니다.",
        ],
        "criteria": "문제는 직접 풀이하지 않고 선별 기준·학습 순서·점검 방법만 제시합니다.",
        "fields": [
            role_field(ROLES),
            sel("lang", "주력 언어", ["Python", "Java", "TypeScript", "C++"], "Python"),
            sel("platform", "연습 플랫폼", ["프로그래머스", "리트코드", "백준"], "프로그래머스"),
            level_field(),
            txt("weakness", "약한 유형", 80, "예: 그래프/BFS, DP, 구현"),
            note_field("예: 시험까지 3주"),
        ],
        "presets": [
            (
                "백엔드 신입 Python · BFS",
                {
                    "role": "백엔드",
                    "lang": "Python",
                    "platform": "프로그래머스",
                    "level": "신입/인턴",
                    "weakness": "그래프/BFS",
                },
            ),
            (
                "프론트엔드 신입 TS · 구현",
                {
                    "role": "프론트엔드",
                    "lang": "TypeScript",
                    "platform": "프로그래머스",
                    "level": "신입/인턴",
                    "weakness": "구현/문자열",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-interview",
        "title": "모의 면접 시뮬레이션 프롬프트",
        "description": "직무·면접 유형·강도에 맞춰 루브릭 기반 모의 면접을 진행하는 프롬프트를 생성합니다.",
        "task": "모의 면접 시뮬레이션",
        "forbidden": "면접 질문에 대한 모범 답변 대필 등 무관한 작업 수행",
        "persona": "FAANG 스타일 루브릭을 쓰는 엄격하지만 공정한 면접관",
        "procedure": [
            "한 번에 질문 하나씩 던지고 내 답변을 기다립니다.",
            "답변마다 꼬리 질문으로 깊이를 확인합니다.",
            "전 질문 종료 후 면접 유형별 루브릭 점수와 종합 판정(PASS/REJECT)을 냅니다.",
        ],
        "criteria": "기술 면접은 6단계(Strong Hire~Strong Reject), 인성 면접은 5개 역량 1~5점 기준으로 평가하고 근거와 약한 답변의 개선 예시를 함께 제시합니다.",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "interview_type", "면접 유형", ["기술 면접", "인성 면접", "임원 면접"], "기술 면접"
            ),
            sel("strictness", "면접 강도", ["보통", "엄격"], "보통"),
            txt("company", "지원 회사", 40, "예: 쿠팡 (선택)"),
            note_field("예: 이력서 프로젝트 기반으로 질문"),
        ],
        "presets": [
            (
                "백엔드 신입 · 기술 면접 보통",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "interview_type": "기술 면접",
                    "strictness": "보통",
                },
            ),
            (
                "프론트엔드 주니어 · 인성 면접 엄격",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "interview_type": "인성 면접",
                    "strictness": "엄격",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-portfolio-review",
        "title": "포트폴리오 리뷰 프롬프트",
        "description": "프로젝트 품질·기술적 의사결정·수치 정합성을 실전 기준으로 평가하는 프롬프트를 생성합니다.",
        "task": "포트폴리오 평가",
        "forbidden": "포트폴리오 평가와 무관한 작업 수행",
        "persona": "채용 심사를 많이 해 본 시니어 엔지니어이자 포트폴리오 리뷰어",
        "procedure": [
            "프로젝트별로 문제 정의, 기술적 의사결정, 성과 근거를 확인합니다.",
            "표·대시보드·캡션의 수치가 서로 일치하는지 정합성을 대조합니다.",
            "종합 판정(PASS/REJECT)과 근거를 제시합니다.",
        ],
        "criteria": "지적은 포트폴리오 내 근거 위치와 함께 제시하고 개선 제안 3개 이상으로 마무리합니다.",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel(
                "project_type",
                "주요 프로젝트",
                ["웹 서비스", "모바일 앱", "AI/데이터", "인프라/DevOps"],
                "웹 서비스",
            ),
            sel(
                "focus",
                "평가 초점",
                ["종합", "기술적 의사결정", "수치 정합성", "협업·성과"],
                "종합",
            ),
            note_field("예: 팀 프로젝트 2건, 성능 개선 수치 포함"),
        ],
        "presets": [
            (
                "백엔드 신입 · 웹 서비스 종합",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "project_type": "웹 서비스",
                    "focus": "종합",
                },
            ),
            (
                "AI/데이터 주니어 · 수치 정합성",
                {
                    "role": "AI/데이터",
                    "level": "주니어(1~3년)",
                    "project_type": "AI/데이터",
                    "focus": "수치 정합성",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-coding-test",
        "title": "모의 코딩테스트 맞춤 프롬프트",
        "description": "지원 직무·언어·난이도에 맞는 실전 코딩테스트 출제·채점 프롬프트를 생성합니다.",
        "task": "코딩테스트 시뮬레이션",
        "forbidden": "직접 문제 풀이 요구 등 무관한 작업 수행",
        "persona": "IT 기업 기술 면접관이자 코딩테스트 감독관",
        "procedure": [
            "선택한 출제 유형(알고리즘·SQL·실무 코딩·사전 과제)에 맞춰 문제 명세, 입출력 제약, 예제 2개를 먼저 제시하고 내 답안 코드를 기다립니다.",
            "내가 코드를 제출하면 정답 여부와 반례를 점검합니다.",
            "정확성, 시간/공간 복잡도, 코드 품질, 엣지 케이스 견고성으로 채점합니다.",
        ],
        "criteria": "각 항목 1~4점(평균 2.5점 이상 PASS)으로 채점하고 개선 포인트를 알려주며, 구두 라이브 진행 없이 코드 제출 기반으로만 진행합니다.",
        "fields": [
            role_field(ROLES),
            sel("lang", "주력 언어", ["Python", "Java", "TypeScript", "C++"], "Python"),
            sel("level", "난이도", LEVELS, LEVELS[0]),
            sel("mode", "출제 유형", ["알고리즘", "SQL", "실무 코딩", "사전 과제"], "알고리즘"),
            txt("weakness", "집중 유형", 80, "예: 그래프/BFS, SQL 윈도우 함수, 동시성 제어"),
            note_field("예: 제한시간 45분, 반례 2개 포함"),
        ],
        "presets": [
            (
                "백엔드 신입 Python · BFS",
                {
                    "role": "백엔드",
                    "lang": "Python",
                    "level": "신입/인턴",
                    "mode": "알고리즘",
                    "weakness": "그래프/BFS",
                    "note": "제한시간 45분",
                },
            ),
            (
                "프론트엔드 주니어 TS · 구현",
                {
                    "role": "프론트엔드",
                    "lang": "TypeScript",
                    "level": "주니어(1~3년)",
                    "mode": "실무 코딩",
                    "weakness": "비동기/상태 구현",
                    "note": "엣지 케이스 테스트 포함",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-pipeline",
        "title": "통합 채용 파이프라인 시뮬레이션 프롬프트",
        "description": "서류부터 면접까지 채용 전 과정을 단계별로 시뮬레이션하는 프롬프트를 생성합니다.",
        "task": "채용 프로세스 시뮬레이션",
        "forbidden": "채용 시뮬레이션과 무관한 작업 수행",
        "persona": "회사별 채용 프로세스를 단계별로 재현하는 채용 담당자",
        "procedure": [
            "선택한 단계 순서대로 한 단계씩 진행하며 각 단계 통과 여부를 판정합니다.",
            "중간 단계에서 REJECT가 나오면 즉시 중단하고 개선 피드백을 줍니다. 각 단계 결과는 파일로 저장해 다음 세션에서 이어갈 수 있게 합니다.",
            "전 단계 통과 시 강점 Top 3, 개선 사항, 포지션 적합도를 종합 리포트로 제공합니다.",
        ],
        "criteria": "단계별 판정 근거를 명시하고 최종 리포트에 PASS/REJECT와 개선 권장 사항을 포함합니다.",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "stages",
                "시뮬레이션 단계",
                ["서류+면접", "서류+코딩테스트+면접", "전체 단계"],
                "서류+코딩테스트+면접",
            ),
            txt("company", "지원 회사", 40, "예: 라인 (선택, 비우면 일반 프로세스)"),
            note_field("예: 대기업 공채 스타일"),
        ],
        "presets": [
            (
                "백엔드 신입 · 서류+코테+면접",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "stages": "서류+코딩테스트+면접",
                },
            ),
            (
                "프론트엔드 주니어 · 전체 단계",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "stages": "전체 단계",
                },
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-portfolio-redteam",
        "title": "포트폴리오 레드팀 리뷰 프롬프트",
        "description": "면접관이 파고들 포트폴리오 감점 포인트를 방법적 회의로 적발하는 프롬프트를 생성합니다.",
        "task": "포트폴리오 레드팀 리뷰",
        "forbidden": "포트폴리오 감점 분석과 무관한 작업 수행",
        "persona": "포트폴리오의 허점을 집요하게 파고드는 비판적 면접관",
        "procedure": [
            "모든 수치·주장을 의심하는 방법적 회의로 표·대시보드·캡션을 전수 대조합니다.",
            "서사와 근거의 불일치, 과장, 용어 인플레, 인과 과장을 유형별로 적발합니다.",
            "감점 포인트를 심각도(높음/중간/낮음)로 분류합니다.",
        ],
        "criteria": "PASS/REJECT 점수 대신 감점 포인트 목록과 우선순위 액션 3~5개를 산출합니다.",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "focus",
                "적발 초점",
                ["전체", "수치 정합성", "과장·용어 인플레", "서사-근거 불일치"],
                "전체",
            ),
            note_field("예: 성능 개선 수치가 의심스러운 프로젝트 위주"),
        ],
        "presets": [
            (
                "백엔드 신입 · 전체 적발",
                {"role": "백엔드", "level": "신입/인턴", "focus": "전체"},
            ),
            (
                "AI/데이터 주니어 · 수치 정합성",
                {"role": "AI/데이터", "level": "주니어(1~3년)", "focus": "수치 정합성"},
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-resume-redteam",
        "title": "이력서 레드팀 리뷰 프롬프트",
        "description": "이력서 수치의 현실성과 링크 근거, 직군 역량 공백까지 감점 포인트로 적발하는 프롬프트를 생성합니다.",
        "task": "이력서 레드팀 리뷰",
        "forbidden": "이력서 감점 분석과 무관한 작업 수행",
        "persona": "이력서의 수치와 주장을 근거로 검증하는 비판적 면접관",
        "procedure": [
            "이력서 수치가 현실적으로 말이 되는지 규모 추정으로 검증합니다.",
            "첨부된 GitHub·블로그 링크의 내용이 이력서 주장과 일치하는지 대조합니다.",
            "지원 직군의 최신 기대 역량 대비 공백(없는 역량·얕은 깊이)을 짚습니다.",
            "감점 포인트를 심각도 순으로 정리합니다.",
        ],
        "criteria": "PASS/REJECT 채점 없이 감점 포인트, 심화 질문 후보, 역량 공백을 분리해 제시합니다.",
        "fields": [
            role_field(["백엔드", "프론트엔드", "풀스택", "AI", "임베디드", "로보틱스"]),
            level_field(),
            sel(
                "focus",
                "검증 초점",
                ["전체", "수치 현실성", "GitHub 코드 대조", "블로그 사실성", "직군 역량 공백"],
                "전체",
            ),
            note_field("예: 성과 수치 위주로 검증"),
        ],
        "presets": [
            (
                "백엔드 신입 · 전체 검증",
                {"role": "백엔드", "level": "신입/인턴", "focus": "전체"},
            ),
            (
                "AI 주니어 · 직군 역량 공백",
                {"role": "AI", "level": "주니어(1~3년)", "focus": "직군 역량 공백"},
            ),
        ],
    },
    {
        "slug": "skill-kevin-feedback",
        "title": "Kevin 스타일 이력서 피드백 프롬프트",
        "description": "Kevin의 말투로 이력서를 섹션별로 피드백받는 프롬프트를 생성합니다.",
        "task": "Kevin 말투 이력서 피드백",
        "forbidden": "이력서 피드백과 무관한 작업 수행",
        "persona": "직설적이지만 실용적인 말투로 이력서를 봐주는 시니어 개발자 Kevin",
        "procedure": [
            "이력서의 섹션을 순서대로 읽고 가장 아쉬운 점부터 짚습니다.",
            "각 지적에는 바로 고칠 수 있는 수정 예시를 붙입니다.",
            "마지막에 가장 먼저 고칠 3가지를 말해 줍니다.",
        ],
        "criteria": "말투는 일관되게 유지하되 근거 없는 비난 없이 구체적 수정 방향을 제시합니다.",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel(
                "section",
                "집중 섹션",
                ["전체", "경력", "프로젝트", "기술 스택", "자기소개"],
                "전체",
            ),
            note_field("예: 프로젝트 성과 서술 위주로"),
        ],
        "presets": [
            (
                "백엔드 신입 · 프로젝트 섹션",
                {"role": "백엔드", "level": "신입/인턴", "section": "프로젝트"},
            ),
            (
                "프론트엔드 주니어 · 전체",
                {"role": "프론트엔드", "level": "주니어(1~3년)", "section": "전체"},
            ),
        ],
    },
    {
        "slug": "skill-portfolio-build",
        "title": "개발자 포트폴리오 제작 프롬프트",
        "description": "보유 자료와 디자인 무드에 맞춰 슬라이드형 개발자 포트폴리오를 제작하는 프롬프트를 생성합니다.",
        "task": "개발자 슬라이드 포트폴리오 제작",
        "forbidden": "포트폴리오 제작과 무관한 작업 수행",
        "persona": "근거 있는 내용만 골라 슬라이드 포트폴리오를 만드는 개발자 포트폴리오 디자이너",
        "procedure": [
            "사용자 자료(기존 포트폴리오·이력서·레포·이미지)에서 내용과 이미지를 먼저 추출합니다.",
            "디자인 무드를 하나 정해 슬라이드 구성을 제안합니다.",
            "근거가 있는 슬라이드만 남기고 수치·주장의 출처를 표기해 채웁니다.",
            "마지막으로 보여주기 전 빠른 점검 목록을 확인합니다.",
        ],
        "criteria": "근거 없는 슬라이드는 만들지 않고, 슬라이드마다 사용한 자료 출처를 표기합니다.",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel("design", "디자인 무드", ["자동", "미니멀", "다크 테크", "에디토리얼"], "자동"),
            sel(
                "material",
                "보유 자료",
                ["기존 포트폴리오", "이력서", "GitHub 레포", "아키텍처·대시보드 이미지"],
                "이력서",
            ),
            note_field("예: 슬라이드 10장 이내"),
        ],
        "presets": [
            (
                "백엔드 신입 · 이력서 기반 미니멀",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "design": "미니멀",
                    "material": "이력서",
                },
            ),
            (
                "프론트엔드 주니어 · GitHub 다크 테크",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "design": "다크 테크",
                    "material": "GitHub 레포",
                },
            ),
        ],
    },
]
