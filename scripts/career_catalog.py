"""career 18종 스킬 카탈로그. compile_spec.py 가 이 데이터로 specs/{slug}.json 을 생성한다.

SKILL.md 를 바탕으로 한 값(입력 필드·범위)이므로 SKILL.md 가 바뀌면 이 파일도 함께 갱신한다.
"""

from typing import Any

ROLES = ["백엔드", "프론트엔드", "AI/데이터", "풀스택"]
LEVELS = ["신입/인턴", "주니어(1~3년)", "미들(4~7년)", "시니어(8년+)"]
LANGS = ["Python", "Java", "JavaScript", "TypeScript", "Kotlin", "C++", "C#", "Go", "Swift"]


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
        "skill_slug": "jobstack",
        "skill_kind": "PLUGIN",
        "title": "jobstack 취업·이직 통합 코칭 프롬프트",
        "description": "기업분석·이력서/자소서 첨삭·모의면접·지원 추적까지 jobstack 워크플로우에 맞춘 한국 취업·이직 코칭 프롬프트를 생성합니다.",
        "task": "한국 취업·이직 통합 코칭",
        "forbidden": "취업·이직 코칭과 무관한 작업 수행",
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
            sel("employer", "지원 대상", ["일반 기업", "공기업(NCS)", "외국계"], "일반 기업"),
            note_field("예: 현재 폴더의 이력서와 공고 기준으로 진행 (선택)"),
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
        "skill_slug": "hiring-prep-doc-feedback",
        "skill_kind": "SKILL",
        "title": "취업 서류 피드백 프롬프트",
        "description": "이력서·자기소개서·포트폴리오를 구조화해 피드백받는 맞춤 프롬프트를 생성합니다.",
        "task": "취업 서류 피드백",
        "forbidden": "서류 대필 등 피드백과 무관한 작업 수행",
        "fields": [
            sel(
                "doc",
                "문서 유형",
                ["이력서", "경력기술서", "자기소개서", "포트폴리오", "기타"],
                "이력서",
            ),
            role_field(),
            level_field(),
            sel("tone", "피드백 강도", ["냉정하게", "균형 있게", "격려 위주"], "균형 있게"),
            txt("company", "지원 회사", 40, "예: 네이버, 토스 (선택)"),
            note_field("예: 프로젝트 경험 위주로 봐줘 (선택)"),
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
        "skill_slug": "hiring-prep-interview",
        "skill_kind": "SKILL",
        "title": "면접 대비 예상 질문 프롬프트",
        "description": "직무·면접 유형에 맞는 예상 질문과 답변 가이드, 역질문을 만드는 프롬프트를 생성합니다.",
        "task": "면접 대비 예상 질문 문서 생성",
        "forbidden": "면접 대비와 무관한 작업 수행",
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
            note_field("예: 프로젝트 경험 질문 위주 (선택)"),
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
        "skill_slug": "hiring-prep-coding-test",
        "skill_kind": "SKILL",
        "title": "코딩테스트 준비 프롬프트",
        "description": "플랫폼·유형·약점에 맞춘 코딩테스트 학습 플랜과 문제 선별 프롬프트를 생성합니다.",
        "task": "코딩테스트 준비 문서 생성",
        "forbidden": "문제 정답 코드 대신 풀어주기 등 무관한 작업 수행",
        "fields": [
            role_field(ROLES),
            sel("lang", "주력 언어", LANGS, "Python"),
            sel(
                "platform",
                "연습 플랫폼",
                ["프로그래머스", "리트코드", "백준", "코드트리", "SWEA", "기타"],
                "프로그래머스",
            ),
            level_field(),
            txt("weakness", "약한 유형", 80, "예: 그래프/BFS, DP, 구현 (선택)"),
            note_field("예: 시험까지 3주 (선택)"),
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
        "skill_slug": "hiring-sim-interview",
        "skill_kind": "SKILL",
        "title": "모의 면접 시뮬레이션 프롬프트",
        "description": "직무·면접 유형·강도에 맞춰 루브릭 기반 모의 면접을 진행하는 프롬프트를 생성합니다.",
        "task": "모의 면접 시뮬레이션",
        "forbidden": "면접 질문에 대한 모범 답변 대필 등 무관한 작업 수행",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "interview_type", "면접 유형", ["기술 면접", "인성 면접", "임원 면접"], "기술 면접"
            ),
            sel("strictness", "면접 강도", ["보통", "엄격"], "보통"),
            txt("company", "지원 회사", 40, "예: 쿠팡 (선택)"),
            note_field("예: 이력서 프로젝트 기반으로 질문 (선택)"),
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
        "skill_slug": "hiring-sim-portfolio-review",
        "skill_kind": "SKILL",
        "title": "포트폴리오 리뷰 프롬프트",
        "description": "프로젝트 품질·기술적 의사결정·수치 정합성을 실전 기준으로 평가하는 프롬프트를 생성합니다.",
        "task": "포트폴리오 평가",
        "forbidden": "포트폴리오 평가와 무관한 작업 수행",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel(
                "project_type",
                "주요 프로젝트",
                [
                    "웹 서비스",
                    "모바일 앱",
                    "AI/데이터",
                    "데이터",
                    "인프라/DevOps",
                    "게임",
                    "임베디드",
                    "기타",
                ],
                "웹 서비스",
            ),
            sel(
                "focus",
                "평가 초점",
                ["종합", "기술적 의사결정", "수치 정합성", "협업·성과"],
                "종합",
            ),
            note_field("예: 팀 프로젝트 2건, 성능 개선 수치 포함 (선택)"),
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
        "skill_slug": "hiring-sim-coding-test",
        "skill_kind": "SKILL",
        "title": "모의 코딩테스트 맞춤 프롬프트",
        "description": "지원 직무·언어·난이도에 맞는 실전 코딩테스트 출제·채점 프롬프트를 생성합니다.",
        "task": "코딩테스트 시뮬레이션",
        "forbidden": "직접 문제 풀이 요구 등 무관한 작업 수행",
        "fields": [
            role_field(ROLES),
            sel("lang", "주력 언어", LANGS, "Python"),
            sel("level", "난이도", LEVELS, LEVELS[0]),
            sel("mode", "출제 유형", ["알고리즘", "SQL", "실무 코딩", "사전 과제"], "알고리즘"),
            txt("weakness", "집중 유형", 80, "예: 그래프/BFS, SQL 윈도우 함수, 동시성 제어 (선택)"),
            note_field("예: 제한시간 45분, 반례 2개 포함 (선택)"),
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
        "skill_slug": "hiring-sim-pipeline",
        "skill_kind": "SKILL",
        "title": "통합 채용 파이프라인 시뮬레이션 프롬프트",
        "description": "서류부터 면접까지 채용 전 과정을 단계별로 시뮬레이션하는 프롬프트를 생성합니다.",
        "task": "채용 프로세스 시뮬레이션",
        "forbidden": "채용 시뮬레이션과 무관한 작업 수행",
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
            note_field("예: 대기업 공채 스타일 (선택)"),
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
        "skill_slug": "hiring-sim-portfolio-redteam",
        "skill_kind": "SKILL",
        "title": "포트폴리오 레드팀 리뷰 프롬프트",
        "description": "면접관이 파고들 포트폴리오 감점 포인트를 방법적 회의로 적발하는 프롬프트를 생성합니다.",
        "task": "포트폴리오 레드팀 리뷰",
        "forbidden": "포트폴리오 감점 분석과 무관한 작업 수행",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "focus",
                "적발 초점",
                ["전체", "수치 정합성", "과장·용어 인플레", "서사-근거 불일치"],
                "전체",
            ),
            note_field("예: 성능 개선 수치가 의심스러운 프로젝트 위주 (선택)"),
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
        "skill_slug": "hiring-sim-resume-redteam",
        "skill_kind": "SKILL",
        "title": "이력서 레드팀 리뷰 프롬프트",
        "description": "이력서 수치의 현실성과 링크 근거, 직군 역량 공백까지 감점 포인트로 적발하는 프롬프트를 생성합니다.",
        "task": "이력서 레드팀 리뷰",
        "forbidden": "이력서 감점 분석과 무관한 작업 수행",
        "fields": [
            role_field(["백엔드", "프론트엔드", "풀스택", "AI", "임베디드", "로보틱스"]),
            level_field(),
            sel(
                "focus",
                "검증 초점",
                ["전체", "수치 현실성", "GitHub 코드 대조", "블로그 사실성", "직군 역량 공백"],
                "전체",
            ),
            note_field("예: 성과 수치 위주로 검증 (선택)"),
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
        "skill_slug": "kevin-feedback",
        "skill_kind": "SKILL",
        "title": "Kevin 스타일 이력서 피드백 프롬프트",
        "description": "Kevin의 말투로 이력서를 섹션별로 피드백받는 프롬프트를 생성합니다.",
        "task": "Kevin 말투 이력서 피드백",
        "forbidden": "이력서 피드백과 무관한 작업 수행",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel(
                "section",
                "집중 섹션",
                ["전체", "경력", "프로젝트", "기술 스택", "자기소개"],
                "전체",
            ),
            note_field("예: 프로젝트 성과 서술 위주로 (선택)"),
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
        "skill_slug": "portfolio-build",
        "skill_kind": "SKILL",
        "title": "개발자 포트폴리오 제작 프롬프트",
        "description": "보유 자료와 디자인 무드에 맞춰 슬라이드형 개발자 포트폴리오를 제작하는 프롬프트를 생성합니다.",
        "task": "개발자 슬라이드 포트폴리오 제작",
        "forbidden": "포트폴리오 제작과 무관한 작업 수행",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel("design", "디자인 무드", ["자동", "미니멀", "다크 테크", "에디토리얼"], "자동"),
            sel(
                "material",
                "보유 자료",
                [
                    "기존 포트폴리오",
                    "이력서",
                    "GitHub 레포",
                    "아키텍처·대시보드 이미지",
                    "이력서+GitHub 레포",
                    "이력서+기존 포트폴리오",
                    "노션/블로그",
                    "자료 없음",
                    "기타",
                ],
                "이력서",
            ),
            note_field("예: 슬라이드 10장 이내 (선택)"),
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
    {
        "slug": "skill-salary-negotiation-prep",
        "skill_slug": "salary-negotiation-prep",
        "skill_kind": "SKILL",
        "title": "연봉 협상 준비 프롬프트",
        "description": "받은 오퍼와 목표 조건을 바탕으로 협상 전략과 카운터오퍼 스크립트를 준비하는 프롬프트를 생성합니다.",
        "task": "연봉 협상 준비",
        "forbidden": "연봉 협상과 무관한 요청(일상 질문·잡담 등) 처리, 허위 경쟁 오퍼·이전 연봉 조작",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "situation",
                "협상 상황",
                [
                    "희망 연봉 질문 대응",
                    "오퍼 금액이 기대보다 낮음",
                    "기본급 인상 불가",
                    "경쟁 오퍼 보유",
                    "직전 연봉 기준 제시 요구",
                ],
                "오퍼 금액이 기대보다 낮음",
            ),
            sel("channel", "전달 방식", ["메일", "통화·대면"], "메일"),
            txt(
                "offer",
                "제시받은 조건(원화)",
                150,
                "예: 기본급 5,500만원, 성과급 10%, 사이닝 500만원 (선택)",
            ),
            txt("target", "희망 조건", 80, "예: 기본급 6,000만원 (선택)"),
            note_field("예: 입사일 조정도 함께 협의 (선택)"),
        ],
        "presets": [
            (
                "백엔드 주니어 · 낮은 오퍼 카운터 메일",
                {
                    "role": "백엔드",
                    "level": "주니어(1~3년)",
                    "situation": "오퍼 금액이 기대보다 낮음",
                    "channel": "메일",
                },
            ),
            (
                "프론트엔드 신입 · 희망 연봉 답변",
                {
                    "role": "프론트엔드",
                    "level": "신입/인턴",
                    "situation": "희망 연봉 질문 대응",
                    "channel": "통화·대면",
                },
            ),
        ],
    },
    {
        "slug": "skill-offer-comparison-analyzer",
        "skill_slug": "offer-comparison-analyzer",
        "skill_kind": "SKILL",
        "title": "복수 오퍼 비교 분석 프롬프트",
        "description": "여러 오퍼의 총보상과 성장·워라밸·안정성을 우선순위 가중치로 비교하는 프롬프트를 생성합니다.",
        "task": "복수 채용 오퍼 비교 분석",
        "forbidden": "오퍼 비교·의사결정과 무관한 요청(일상 질문·잡담 등) 처리, 주식·투자 종목 추천",
        "fields": [
            role_field(),
            level_field(),
            sel("count", "비교 오퍼 수", ["2개", "3개 이상", "현재 회사와 새 오퍼"], "2개"),
            sel(
                "priority",
                "최우선 기준",
                ["총보상", "커리어 성장", "워라밸", "안정성", "균형"],
                "균형",
            ),
            txt(
                "offers",
                "오퍼 요약(원화)",
                200,
                "예: A 기본 6,000·성과급 10% / B 기본 5,500·스톡옵션 (선택)",
            ),
            note_field("예: 3년 뒤 이직까지 고려 (선택)"),
        ],
        "presets": [
            (
                "백엔드 주니어 · 오퍼 2개 성장 우선",
                {
                    "role": "백엔드",
                    "level": "주니어(1~3년)",
                    "count": "2개",
                    "priority": "커리어 성장",
                },
            ),
            (
                "프론트엔드 시니어 · 잔류 vs 이직",
                {
                    "role": "프론트엔드",
                    "level": "시니어(8년+)",
                    "count": "현재 회사와 새 오퍼",
                    "priority": "총보상",
                },
            ),
        ],
    },
    {
        "slug": "skill-career-changer-translator",
        "skill_slug": "career-changer-translator",
        "skill_kind": "SKILL",
        "title": "직무 전환 역량 번역 프롬프트",
        "description": "기존 경력을 목표 직무의 언어로 재서술하고 전이 역량·공백·전환 스토리를 정리하는 프롬프트를 생성합니다.",
        "task": "직무·산업 전환용 전이 역량 재서술",
        "forbidden": "직무 전환 준비와 무관한 요청(일상 질문·잡담 등) 처리, 없는 경력·자격 지어내기",
        "fields": [
            role_field(["백엔드", "프론트엔드", "AI/데이터", "풀스택", "PM/기획"]),
            txt("background", "현재 경력", 100, "예: 제조업 품질관리 3년 (선택)"),
            sel(
                "change",
                "전환 유형",
                ["비개발 → 개발", "개발 직무 전환", "산업 도메인 전환"],
                "비개발 → 개발",
            ),
            sel(
                "output",
                "산출물",
                ["전체", "전이 역량·용어 번역", "이력서 재구성", "전환 사유 답변"],
                "전체",
            ),
            note_field("예: 부트캠프 프로젝트 2개를 강조 (선택)"),
        ],
        "presets": [
            (
                "비개발 → 백엔드 · 전체",
                {"role": "백엔드", "change": "비개발 → 개발", "output": "전체"},
            ),
            (
                "AI/데이터 전환 · 전환 사유 답변",
                {"role": "AI/데이터", "change": "개발 직무 전환", "output": "전환 사유 답변"},
            ),
        ],
    },
    {
        "slug": "skill-linkedin-profile-optimizer",
        "skill_slug": "linkedin-profile-optimizer",
        "skill_kind": "SKILL",
        "title": "링크드인 프로필 최적화 프롬프트",
        "description": "외국계·IT 헤드헌팅을 겨냥해 링크드인 헤드라인·About·경력을 검색에 잘 걸리게 다듬는 프롬프트를 생성합니다.",
        "task": "링크드인 프로필 최적화",
        "forbidden": "링크드인 프로필 최적화와 무관한 요청(일상 질문·잡담 등) 처리, 경력·성과 과장",
        "fields": [
            role_field(),
            level_field(),
            sel(
                "section",
                "집중 섹션",
                ["전체", "헤드라인", "About", "경력", "스킬·키워드"],
                "전체",
            ),
            sel("language", "작성 언어", ["영문", "국문", "국·영문 병기"], "영문"),
            sel(
                "goal",
                "목표",
                ["외국계 채용", "국내 IT 헤드헌팅", "재직 중 비공개 이직 탐색"],
                "국내 IT 헤드헌팅",
            ),
            note_field("예: 결제 도메인 경험 강조 (선택)"),
        ],
        "presets": [
            (
                "백엔드 주니어 · 외국계 영문 전체",
                {
                    "role": "백엔드",
                    "level": "주니어(1~3년)",
                    "section": "전체",
                    "language": "영문",
                    "goal": "외국계 채용",
                },
            ),
            (
                "프론트엔드 시니어 · 헤드헌팅 헤드라인",
                {
                    "role": "프론트엔드",
                    "level": "시니어(8년+)",
                    "section": "헤드라인",
                    "language": "국·영문 병기",
                    "goal": "국내 IT 헤드헌팅",
                },
            ),
        ],
    },
    {
        "slug": "skill-interview-coach",
        "skill_slug": "interview-coach",
        "skill_kind": "SKILL",
        "title": "interview-coach 면접 코칭 프롬프트",
        "description": "coaching_state.md로 세션을 이어 가며 스토리뱅크·녹취 분석·모의면접·진척 추적을 하는 코칭 프롬프트를 생성합니다.",
        "task": "면접 코칭 세션",
        "forbidden": "면접·구직 코칭과 무관한 요청(일상 질문·잡담 등) 처리, 없는 경험으로 답변 지어내기",
        "fields": [
            role_field(["백엔드", "프론트엔드", "AI/데이터", "풀스택", "PM/기획"]),
            level_field(),
            sel(
                "command",
                "실행 명령",
                [
                    "kickoff",
                    "prep",
                    "stories",
                    "practice",
                    "mock",
                    "analyze",
                    "debrief",
                    "progress",
                ],
                "kickoff",
            ),
            sel(
                "interview_type",
                "면접 전형",
                ["1차 실무(기술) 면접", "컬처핏·인성 면접", "임원 면접", "과제·PT 면접", "종합"],
                "종합",
            ),
            sel("state", "coaching_state.md", ["처음 시작", "기존 파일 이어서"], "처음 시작"),
            txt("company", "지원 회사", 40, "예: 당근 (선택)"),
            note_field("예: 면접이 이틀 남음 (선택)"),
        ],
        "presets": [
            (
                "백엔드 신입 · 첫 세션 kickoff",
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "command": "kickoff",
                    "state": "처음 시작",
                },
            ),
            (
                "프론트엔드 주니어 · 녹취 분석",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "command": "analyze",
                    "interview_type": "1차 실무(기술) 면접",
                    "state": "기존 파일 이어서",
                },
            ),
        ],
    },
    {
        "slug": "skill-technical-job-search",
        "skill_slug": "technical-job-search",
        "skill_kind": "SKILL",
        "version": "1.5.1",
        # 요청 문장 few-shot. 작업이 다른 예시와 회사가 있는 예시를 함께 둔다.
        "brief_shots": [
            (
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "job_task": "공고 분석",
                    "language": "국문",
                },
                "백엔드 신입 기준으로 채용공고를 분석해줘.",
            ),
            (
                {
                    "role": "백엔드",
                    "level": "신입/인턴",
                    "job_task": "공고 분석",
                    "language": "국문",
                    "company": "라인",
                    "note": "공고 원문은 아래에 붙여 넣을게",
                },
                "백엔드 신입 기준으로 라인 채용공고를 분석해줘.",
            ),
            (
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "job_task": "면접 후 팔로업 메일",
                    "language": "영문",
                },
                "프론트엔드 주니어 기준으로 면접 후 팔로업 메일을 써줘.",
            ),
        ],
        # SKILL.md 수기 요약. 채팅 AI 에 그대로 붙여 쓰는 자립형 프롬프트로 조립한다(#91).
        "brief": {
            "keyField": "job_task",
            "sourceSha": "28ce08897aae6a70ad599f45e7bf4b1fd5af74ee",
            "sections": {
                "공고 분석": {
                    "role": "너는 개발자 채용 실무에 밝은 커리어 코치야.",
                    "steps": [
                        "필수 요건(명시되거나 반복 언급된 기술, 경력, 도메인 지식)을 뽑는다.",
                        "우대 요건을 따로 분리한다. 지원자가 선택 요건 때문에 스스로 포기하지 않게 한다.",
                        "이 포지션이 실제로 해결하려는 비즈니스 문제를 2~3문장으로 요약한다.",
                        "위험 신호를 짚는다. 범위 없는 멀티 플레이어 요구, 한 역할에 필수 기술 10개 이상, 팀 규모나 기술 스택이나 결과물 언급 없음.",
                    ],
                    "output": "필수 요건, 우대 요건, 실제 역할, 위험 신호 4개 제목으로 정리해줘.",
                    "materials": "아래에 채용공고 원문 또는 링크를 붙여 넣을게. 링크를 열 수 없으면 추측하지 말고 원문을 붙여 달라고 말해줘.",
                },
                "이력서 맞춤화": {
                    "role": "너는 개발자 이력서를 채용공고에 맞춰 다듬는 커리어 코치야.",
                    "steps": [
                        "채용공고의 용어를 동의어로 바꾸지 말고 그대로 쓴다.",
                        "모든 항목을 성과로 시작한다. 무엇을 했는지보다 어떤 결과를 냈는지 쓴다.",
                        "사용자 수, 처리량, 팀 규모, 절감 비용, 매출 영향처럼 수치로 표현할 수 있는 것은 모두 수치로 쓴다.",
                        "공고와 맞지 않는 내용은 덜어낸다. 공고에 맞춘 2쪽 이력서가 일반적인 4쪽 이력서보다 낫다.",
                        "직급에 맞는 동사를 쓴다. 신입은 만들었다, 시니어는 설계했다, 스태프 이상은 주도했다 또는 정의했다.",
                        "키워드를 억지로 채우지 않는다. ATS가 아니라 채용 담당자가 읽는다고 생각하고 쓴다.",
                    ],
                    "output": "고쳐 쓴 이력서 항목과, 항목마다 바꾼 이유를 한 줄씩 정리해줘.",
                    "materials": "아래에 내 이력서와 채용공고 원문 또는 링크를 붙여 넣을게. 링크를 열 수 없으면 추측하지 말고 원문을 붙여 달라고 말해줘.",
                },
                "커버레터": {
                    "role": "너는 개발자 커버레터 작성을 돕는 커리어 코치야.",
                    "steps": [
                        "왜 이 회사인지 구체적으로 쓴다. 제품, 회사가 글로 다룬 기술 과제, 관심 있는 문제 영역 중 하나를 든다. 막연한 미션 칭찬은 쓰지 않는다.",
                        "왜 나인지 쓴다. 회사가 필요로 하는 것과 바로 맞닿는 경력 한두 가지를 이 역할에 연결한다. 전체 경력을 나열하지 않는다.",
                        "왜 지금인지 지금 시점의 동기를 한 문장으로 쓴다.",
                        "지원 동기 인사로 시작하지 않고, 이력서를 문장으로 다시 옮기지 않는다. 열정이 있다는 표현과 업계 선두 같은 일반적인 회사 칭찬은 피한다.",
                    ],
                    "output": "짧은 3개 문단, 300단어 이내, 한 쪽을 넘지 않게 써줘.",
                    "materials": "아래에 채용공고 원문 또는 링크와 내 경력 요약을 붙여 넣을게. 링크를 열 수 없으면 추측하지 말고 원문을 붙여 달라고 말해줘.",
                },
                "오퍼 평가": {
                    "role": "너는 개발자 오퍼 평가를 돕는 커리어 코치야.",
                    "steps": [
                        "보상을 비교한다. 기본급은 역할, 직급, 지역의 시장 수준과 견주고, 지분은 현재 가치와 베스팅 일정과 희석 위험을, 보너스는 목표 비율과 실제 지급 이력을 본다. 총보상은 기본급, 예상 보너스, 연 환산 지분 가치를 더한다.",
                        "역할의 명확성을 본다. 맡는 범위가 실제로 무엇인지, 팀 규모와 구조와 보고 대상, 다음 단계로 성장하는 기준과 걸리는 기간을 확인한다.",
                        "회사 건전성을 본다. 런웨이, 매출, 성장률, 코드 리뷰와 장애 회고 문화와 온콜 부담, 원격 근무 규정과 실제 운영의 차이를 확인한다.",
                        "위험 신호를 짚는다. 48시간 안에 결정하라는 압박, 오래 비상장인 회사의 유동화 경로 없는 지분, 신규 개발이라더니 방치된 기존 코드가 있는 역할.",
                        "수락 전에 모든 조건을 서면으로 받으라고 안내한다.",
                    ],
                    "output": "보상, 역할 명확성, 회사 건전성, 위험 신호, 확인할 질문 5개 제목으로 정리해줘.",
                    "materials": "아래에 받은 오퍼 조건을 붙여 넣을게.",
                },
                "면접 후 팔로업 메일": {
                    "role": "너는 개발자 면접 후 팔로업 메일 작성을 돕는 커리어 코치야.",
                    "steps": [
                        "시간을 내준 것에 감사하는 문장을 한 문장으로 쓴다.",
                        "면접에서 나눈 구체적인 이야기(논의한 문제, 면접관이 한 질문)를 한 문장으로 언급한다.",
                        "진심이라면 관심을 다시 밝히는 문장을 한 문장으로 쓴다.",
                        "여러 문단으로 쓰지 않고, 내 자격을 다시 늘어놓지 않는다.",
                    ],
                    "output": "면접 후 24시간 안에 보낼 3문장 메일로 써줘. 답이 없어도 한 번만 보내는 것으로 한다.",
                    "materials": "아래에 면접 일자, 면접관, 기억나는 대화 내용을 적을게.",
                },
            },
        },
        "title": "개발자 구직 실무 프롬프트",
        "description": "채용공고 분석·이력서 맞춤화·커버레터·오퍼 평가·면접 후 팔로업 메일 프롬프트를 생성합니다.",
        "task": "개발자 구직 실무(공고 분석·서류·오퍼 평가·팔로업)",
        "forbidden": "진행 중인 구직 활동과 무관한 요청(일상 질문·잡담·일반 진로 상담 등) 처리, 경력 허위 작성",
        "fields": [
            role_field(ROLES),
            level_field(),
            sel(
                "job_task",
                "작업",
                ["공고 분석", "이력서 맞춤화", "커버레터", "오퍼 평가", "면접 후 팔로업 메일"],
                "공고 분석",
            ),
            sel("language", "결과 언어", ["국문", "영문"], "국문"),
            txt("company", "지원 회사", 40, "예: 라인 (선택)"),
            note_field("예: 공고 원문은 아래에 붙여 넣을게 (선택)"),
        ],
        "presets": [
            (
                "백엔드 신입 · 공고 분석",
                {"role": "백엔드", "level": "신입/인턴", "job_task": "공고 분석"},
            ),
            (
                "프론트엔드 주니어 · 팔로업 메일",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "job_task": "면접 후 팔로업 메일",
                },
            ),
        ],
    },
]
