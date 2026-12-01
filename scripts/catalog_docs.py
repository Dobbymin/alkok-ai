"""문서·글쓰기 10종 스킬 카탈로그. compile_spec.py 가 career 카탈로그와 합쳐 specs/{slug}.json 을 생성한다.

alkok-be seed(skills-seed.ts, skills-catalog-expansion-seed.ts)의 overview·workflowSteps·useCases 를
요약한 값이므로 seed 가 바뀌면 이 파일도 함께 갱신한다.
"""

from typing import Any

from scripts.career_catalog import level_field, note_field, sel, txt

CATALOG: list[dict[str, Any]] = [
    {
        "slug": "skill-humanize-korean",
        "skill_slug": "humanize-korean",
        "skill_kind": "SKILL",
        "title": "AI 글 사람처럼 윤문하기 프롬프트",
        "description": "AI가 쓴 한국어 초안의 번역투·기계적 대구·뻔한 관용구를 사실과 숫자는 그대로 둔 채 사람이 쓴 글처럼 다듬는 프롬프트를 생성합니다.",
        "task": "AI 작성 한국어 글 윤문(AI 티 제거)",
        "example": "AI로 쓴 블로그·뉴스레터 글을 원문 문체는 유지하면서 보통 강도로 윤문해줘.",
        "forbidden": "윤문과 무관한 요청(일상 질문·잡담 등) 처리, 새 글 대필·사실 왜곡 요청",
        "fields": [
            sel(
                "genre",
                "글 종류",
                [
                    "블로그·뉴스레터",
                    "보고서·공지문",
                    "영상 대본",
                    "자기소개·에세이",
                    "업무 메일",
                    "논문/리포트",
                    "기타",
                ],
                "블로그·뉴스레터",
            ),
            sel("intensity", "윤문 강도", ["가볍게", "보통", "정밀하게"], "보통"),
            sel(
                "register", "문체", ["원문 유지", "합니다체", "해요체", "평어체(~다)"], "원문 유지"
            ),
            note_field("예: 업계 용어는 영어 그대로 둬줘 (선택)"),
        ],
        "presets": [
            (
                "블로그 글 · 보통 윤문",
                {"genre": "블로그·뉴스레터", "intensity": "보통", "register": "원문 유지"},
            ),
            (
                "보고서 · 정밀 윤문 · 합니다체",
                {"genre": "보고서·공지문", "intensity": "정밀하게", "register": "합니다체"},
            ),
        ],
    },
    {
        "slug": "skill-korean-spell-check",
        "skill_slug": "korean-spell-check",
        "skill_kind": "SKILL",
        "title": "한국어 맞춤법·띄어쓰기 검수 프롬프트",
        "description": "문체는 그대로 두고 맞춤법·띄어쓰기·외래어 표기 오류만 찾아 수정 전후 대조표로 정리하는 검수 프롬프트를 생성합니다.",
        "task": "한국어 맞춤법·띄어쓰기 검수",
        "example": "보도자료·공지문의 맞춤법과 띄어쓰기만 검수해서 수정 전후 대조표로 정리해줘.",
        "forbidden": "문장 의역·윤문·대필 등 맞춤법 검수와 무관한 작업 수행",
        "fields": [
            sel(
                "doc",
                "문서 유형",
                [
                    "보도자료·공지문",
                    "업무 메일",
                    "제안서·보고서",
                    "블로그·SNS 글",
                    "자기소개서",
                    "과제/논문",
                    "기타",
                ],
                "보도자료·공지문",
            ),
            sel(
                "scope",
                "검수 범위",
                ["맞춤법·띄어쓰기만", "표준어·외래어 표기까지"],
                "맞춤법·띄어쓰기만",
            ),
            sel("output", "출력 형식", ["수정 전후 대조표", "교정본 + 대조표"], "수정 전후 대조표"),
            txt("terms", "보존할 고유명사", 80, "예: 알콕, Claude Code (선택)"),
            note_field("예: 법률 용어는 그대로 둬줘 (선택)"),
        ],
        "presets": [
            (
                "보도자료 · 대조표만",
                {
                    "doc": "보도자료·공지문",
                    "scope": "맞춤법·띄어쓰기만",
                    "output": "수정 전후 대조표",
                },
            ),
            (
                "업무 메일 · 외래어까지 · 교정본 포함",
                {
                    "doc": "업무 메일",
                    "scope": "표준어·외래어 표기까지",
                    "output": "교정본 + 대조표",
                },
            ),
        ],
    },
    {
        "slug": "skill-hwp-document-parser",
        "skill_slug": "hwp-document-parser",
        "skill_kind": "SKILL",
        "title": "HWP/HWPX 문서 파싱·요약 프롬프트",
        "description": "HWP·HWPX 공공문서의 본문과 표를 Markdown·JSON으로 추출하고 핵심 요구사항을 정리하는 프롬프트를 생성합니다.",
        "task": "HWP/HWPX 한글 문서 파싱·추출",
        "example": "입찰 RFP 한글 문서의 핵심 요구사항을 요약해서 Markdown으로 정리해줘.",
        "forbidden": "문서 파싱·요약과 무관한 작업이나 암호 해제 요청",
        "fields": [
            sel(
                "doc",
                "문서 종류",
                ["입찰 RFP(제안요청서)", "공공기관 공고문", "사내 양식·서식", "기타 한글 문서"],
                "입찰 RFP(제안요청서)",
            ),
            sel(
                "goal",
                "추출 목적",
                ["핵심 요구사항 요약", "표 데이터 추출", "양식 필드 추출", "버전 간 변경점 비교"],
                "핵심 요구사항 요약",
            ),
            sel("format", "출력 형식", ["Markdown", "JSON"], "Markdown"),
            note_field("예: 사업 기간·예산·평가 항목만 표로 (선택)"),
        ],
        "presets": [
            (
                "RFP · 요구사항 요약 · Markdown",
                {"doc": "입찰 RFP(제안요청서)", "goal": "핵심 요구사항 요약", "format": "Markdown"},
            ),
            (
                "공고문 · 표 추출 · JSON",
                {"doc": "공공기관 공고문", "goal": "표 데이터 추출", "format": "JSON"},
            ),
        ],
    },
    {
        "slug": "skill-korean-style-guide",
        "skill_slug": "style-guide",
        "skill_kind": "SKILL",
        "title": "한국어 문서 스타일 통일 프롬프트",
        "description": "어조·용어·숫자·날짜·목록·따옴표 표기가 뒤섞인 문서를 단일 기준으로 통일하는 스타일 일관성 검사 프롬프트를 생성합니다.",
        "task": "한국어 문서 스타일 일관성 검사·통일",
        "example": "사내 위키·매뉴얼의 어조·용어·숫자·날짜·목록·따옴표를 합니다체 기준으로 통일해줘.",
        "forbidden": "내용 대필 등 스타일 통일과 무관한 작업 수행",
        "fields": [
            sel(
                "doc",
                "문서 유형",
                [
                    "사내 위키·매뉴얼",
                    "제품 도움말",
                    "제안서·보고서",
                    "기술 문서(README 등)",
                    "기타",
                ],
                "사내 위키·매뉴얼",
            ),
            sel(
                "tone",
                "기준 어조",
                ["합니다체", "해요체", "개조식(~함)", "평어체(~다)"],
                "합니다체",
            ),
            sel(
                "axes",
                "점검 축",
                ["전체(어조·용어·숫자·날짜·목록·따옴표)", "어조·용어만", "숫자·날짜·기호 표기만"],
                "전체(어조·용어·숫자·날짜·목록·따옴표)",
            ),
            txt("terms", "용어 기준", 80, "예: 유저→사용자, 로그인 (선택)"),
            note_field("예: docs 폴더 전체 기준 (선택)"),
        ],
        "presets": [
            (
                "사내 위키 · 합니다체 · 전체 점검",
                {
                    "doc": "사내 위키·매뉴얼",
                    "tone": "합니다체",
                    "axes": "전체(어조·용어·숫자·날짜·목록·따옴표)",
                },
            ),
            (
                "제품 도움말 · 해요체 · 어조·용어",
                {"doc": "제품 도움말", "tone": "해요체", "axes": "어조·용어만"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-pptx",
        "skill_slug": "pptx",
        "skill_kind": "SKILL",
        "title": "PPTX 발표 자료 생성·편집 프롬프트",
        "description": "PowerPoint 덱을 새로 만들거나 기존 템플릿을 유지한 채 편집·텍스트 추출하는 pptx 스킬 실행 프롬프트를 생성합니다.",
        "task": "PowerPoint(.pptx) 슬라이드 생성·편집·추출",
        "example": "10장 내외의 제안서·피치덱을 새로 만들어줘.",
        "forbidden": "발표 자료 작업과 무관한 작업 수행",
        "fields": [
            sel(
                "mode",
                "작업 유형",
                ["새 덱 생성", "기존 템플릿 내용 교체", "텍스트·노트 추출·요약"],
                "새 덱 생성",
            ),
            sel(
                "purpose",
                "자료 목적",
                ["제안서·피치덱", "내부 보고", "강의·교육", "학회·연구 발표", "마케팅", "기타"],
                "제안서·피치덱",
            ),
            sel("slides", "분량", ["5장 내외", "10장 내외", "20장 이상", "해당 없음"], "10장 내외"),
            note_field("예: 회의 메모 기반, 회사 템플릿 사용 (선택)"),
        ],
        "presets": [
            (
                "피치덱 · 새 덱 10장",
                {"mode": "새 덱 생성", "purpose": "제안서·피치덱", "slides": "10장 내외"},
            ),
            (
                "내부 보고 · 템플릿 내용 교체",
                {"mode": "기존 템플릿 내용 교체", "purpose": "내부 보고", "slides": "5장 내외"},
            ),
            (
                "강의 자료 · 노트 추출·요약",
                {"mode": "텍스트·노트 추출·요약", "purpose": "강의·교육", "slides": "해당 없음"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-xlsx",
        "skill_slug": "xlsx",
        "skill_kind": "SKILL",
        "title": "엑셀·CSV 정제·수식 작업 프롬프트",
        "description": "엑셀·CSV 데이터를 정제하고 수식·서식·차트를 보존한 채 집계 시트를 만드는 xlsx 스킬 실행 프롬프트를 생성합니다.",
        "task": "엑셀(.xlsx)·CSV 데이터 정제·수식·차트 작업",
        "example": "CSV/TSV로 된 매출·재무 데이터를 정제해줘.",
        "forbidden": "스프레드시트 작업과 무관한 작업 수행",
        "fields": [
            sel(
                "task_type",
                "작업 유형",
                ["데이터 정제", "집계·피벗 시트 추가", "기존 수식 오류 수정", "차트 추가"],
                "데이터 정제",
            ),
            sel("source", "원본 형식", ["CSV/TSV", "XLSX/XLSM", "여러 파일 병합"], "CSV/TSV"),
            sel(
                "domain",
                "데이터 성격",
                ["매출·재무", "운영·재고", "설문·고객", "인사", "기타"],
                "매출·재무",
            ),
            note_field("예: 월별 합계 시트 포함한 .xlsx로 저장 (선택)"),
        ],
        "presets": [
            (
                "매출 CSV 정제",
                {"task_type": "데이터 정제", "source": "CSV/TSV", "domain": "매출·재무"},
            ),
            (
                "여러 파일 병합 · 집계 시트",
                {
                    "task_type": "집계·피벗 시트 추가",
                    "source": "여러 파일 병합",
                    "domain": "매출·재무",
                },
            ),
            (
                "기존 엑셀 수식 오류 수정",
                {"task_type": "기존 수식 오류 수정", "source": "XLSX/XLSM", "domain": "운영·재고"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-pdf",
        "skill_slug": "pdf",
        "skill_kind": "SKILL",
        "title": "PDF 추출·병합·양식 작업 프롬프트",
        "description": "PDF에서 텍스트·표를 구조를 보존해 추출하거나 병합·분할·양식 채우기·OCR을 처리하는 pdf 스킬 실행 프롬프트를 생성합니다.",
        "task": "PDF 텍스트·표 추출 및 편집",
        "example": "PDF 12~18쪽의 표를 추출해서 CSV로 만들어줘.",
        "forbidden": "PDF 작업과 무관한 요청(일상 질문·잡담 등) 처리, 암호·보안 해제 요청",
        "fields": [
            sel(
                "task_type",
                "작업 유형",
                ["표 추출", "텍스트 추출·요약", "병합·분할·회전", "양식(Form) 채우기", "스캔 OCR"],
                "표 추출",
            ),
            sel(
                "output", "출력 형식", ["Markdown", "텍스트", "CSV", "XLSX", "PDF 파일"], "Markdown"
            ),
            txt("pages", "대상 페이지", 30, "예: 12~18 (선택)"),
            note_field("예: 재무표만, 단위 표기 유지 (선택)"),
        ],
        "presets": [
            (
                "보고서 표 → CSV",
                {"task_type": "표 추출", "output": "CSV", "pages": "12~18"},
            ),
            (
                "계약서 병합",
                {"task_type": "병합·분할·회전", "output": "PDF 파일"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-docx",
        "skill_slug": "docx",
        "skill_kind": "SKILL",
        "title": "Word 문서 생성·변경추적 편집 프롬프트",
        "description": "Word(.docx) 문서를 목차·머리글·표·변경 내용 추적을 유지한 채 생성·편집하는 docx 스킬 실행 프롬프트를 생성합니다.",
        "task": "Word(.docx) 문서 생성·편집",
        "example": "Markdown 초안을 표지와 목차가 있는 Word 보고서로 변환해줘.",
        "forbidden": "Word 문서 작업과 무관한 작업 수행",
        "fields": [
            sel(
                "mode",
                "작업 유형",
                ["새 문서 작성", "Markdown → Word 변환", "변경 추적 수정(Redline)", "코멘트 검토"],
                "새 문서 작성",
            ),
            sel(
                "doc",
                "문서 종류",
                ["보고서", "계약서·규약", "제안서", "회의록", "이력서", "공문", "매뉴얼", "기타"],
                "보고서",
            ),
            sel(
                "structure",
                "구성 요소",
                [
                    "표지·목차 포함",
                    "본문만",
                    "머리글·쪽번호 포함",
                    "표지·목차 + 머리글·쪽번호",
                ],
                "표지·목차 포함",
            ),
            note_field("예: 5조 지체상금 문구만 수정 (선택)"),
        ],
        "presets": [
            (
                "Markdown 초안 → 공식 보고서",
                {"mode": "Markdown → Word 변환", "doc": "보고서", "structure": "표지·목차 포함"},
            ),
            (
                "계약서 · 변경 추적 수정",
                {"mode": "변경 추적 수정(Redline)", "doc": "계약서·규약", "structure": "본문만"},
            ),
        ],
    },
    {
        "slug": "skill-anthropic-doc-coauthoring",
        "skill_slug": "doc-coauthoring",
        "skill_kind": "SKILL",
        "title": "기획서·PRD 공동 집필 프롬프트",
        "description": "컨텍스트 인터뷰 → 섹션별 초안 → 독자 테스트 3단계로 PRD·설계서·제안서를 함께 쓰는 공동 집필 프롬프트를 생성합니다.",
        "task": "기획서·PRD·제안서 공동 집필",
        "example": "팀 내부용 PRD를 컨텍스트 수집부터 함께 작성해줘.",
        "forbidden": "문서 공동 집필과 무관한 작업 수행",
        "fields": [
            sel(
                "doc",
                "문서 종류",
                [
                    "PRD(제품 요구사항)",
                    "기술 설계서(RFC)",
                    "전략·임원 보고서",
                    "제안서",
                    "사업·서비스 기획서",
                    "기타",
                ],
                "PRD(제품 요구사항)",
            ),
            sel(
                "reader",
                "대상 독자",
                ["팀 내부", "타 부서·이해관계자", "경영진", "외부 고객"],
                "팀 내부",
            ),
            sel(
                "stage",
                "시작 단계",
                ["처음부터(컨텍스트 수집)", "초안 있음(섹션 정교화)", "완성본 독자 테스트"],
                "처음부터(컨텍스트 수집)",
            ),
            note_field("예: B2B 온보딩 개선 PRD (선택)"),
        ],
        "presets": [
            (
                "PRD · 팀 내부 · 처음부터",
                {
                    "doc": "PRD(제품 요구사항)",
                    "reader": "팀 내부",
                    "stage": "처음부터(컨텍스트 수집)",
                },
            ),
            (
                "기술 설계서 · 이해관계자 · 초안 정교화",
                {
                    "doc": "기술 설계서(RFC)",
                    "reader": "타 부서·이해관계자",
                    "stage": "초안 있음(섹션 정교화)",
                },
            ),
            (
                "임원 보고서 · 독자 테스트",
                {"doc": "전략·임원 보고서", "reader": "경영진", "stage": "완성본 독자 테스트"},
            ),
        ],
    },
    {
        "slug": "skill-hiring-sim-resume-review",
        "skill_slug": "hiring-sim-resume-review",
        "skill_kind": "SKILL",
        "title": "채용 담당자 관점 이력서 점검 프롬프트",
        "description": "ATS 스크리닝과 리크루터 검토를 시뮬레이션해 공고 요건과 이력서 근거를 대조하고 우선 수정 항목을 짚는 프롬프트를 생성합니다.",
        "task": "채용 담당자 관점 이력서 점검(ATS·리크루터 시뮬레이션)",
        "example": "신입 백엔드 이력서를 공고 본문과 대조해 채용 담당자 관점에서 점검해줘.",
        "forbidden": "이력서 점검과 무관한 작업이나 없는 경력의 대필",
        "fields": [
            sel(
                "role",
                "지원 직무",
                ["백엔드", "프론트엔드", "AI/데이터", "풀스택", "비개발 직군"],
                "백엔드",
            ),
            level_field(),
            sel(
                "posting",
                "공고 유무",
                ["공고 본문 있음", "공고 없음(직무 일반 기준)"],
                "공고 본문 있음",
            ),
            txt("company", "지원 회사", 40, "예: 카카오, 당근 (선택)"),
            note_field("예: 경력 공백 설명이 괜찮은지 봐줘 (선택)"),
        ],
        "presets": [
            (
                "백엔드 신입 · 공고 대조",
                {"role": "백엔드", "level": "신입/인턴", "posting": "공고 본문 있음"},
            ),
            (
                "프론트엔드 주니어 · 직무 일반 기준",
                {
                    "role": "프론트엔드",
                    "level": "주니어(1~3년)",
                    "posting": "공고 없음(직무 일반 기준)",
                },
            ),
        ],
    },
]
