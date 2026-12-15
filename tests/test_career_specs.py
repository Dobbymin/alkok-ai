import json

import httpx
import pytest

from app.guardrail.output_tail import trim_output
from app.llm.client import LlmClient, LlmEndpoint
from app.specs.loader import (
    AGENT_FIELD,
    DEFAULT_SPECS_DIR,
    InvalidInputError,
    SkillSpec,
    SpecRegistry,
)
from scripts._common import generate
from scripts.career_catalog import CATALOG as CAREER_CATALOG
from scripts.compile_spec import (
    CATALOG,
    OUT_OF_SCOPE,
    build_spec,
    render,
)
from scripts.smoke_test import attack_cases, normal_cases

EXPECTED_SLUGS = {
    "plugin-jobstack",
    "skill-hiring-prep-doc-feedback",
    "skill-hiring-prep-interview",
    "skill-hiring-prep-coding-test",
    "skill-hiring-sim-interview",
    "skill-hiring-sim-portfolio-review",
    "skill-hiring-sim-coding-test",
    "skill-hiring-sim-pipeline",
    "skill-hiring-sim-portfolio-redteam",
    "skill-hiring-sim-resume-redteam",
    "skill-kevin-feedback",
    "skill-portfolio-build",
    # 취업·이직 2차 (#41)
    "skill-salary-negotiation-prep",
    "skill-offer-comparison-analyzer",
    "skill-career-changer-translator",
    "skill-linkedin-profile-optimizer",
    "skill-interview-coach",
    "skill-technical-job-search",
    "plugin-resumeskills",
    "mcp-workopia",
    "skill-resume-builder-harvard",
    # 문서·글쓰기 (#25)
    "skill-humanize-korean",
    "skill-korean-spell-check",
    "skill-hwp-document-parser",
    "skill-korean-style-guide",
    "skill-anthropic-pptx",
    "skill-anthropic-xlsx",
    "skill-anthropic-pdf",
    "skill-anthropic-docx",
    "skill-anthropic-doc-coauthoring",
    "skill-hiring-sim-resume-review",
    # MCP·리서치·에이전트 도구 (#27)
    "mcp-context7-docs",
    "mcp-notion-official",
    "mcp-github-official",
    "mcp-playwright-official",
    "mcp-sequential-thinking",
    "mcp-prompts-chat",
    "plugin-claude-code-templates",
    "plugin-skills-cli",
    "skill-k-dart",
    "skill-korean-law-search",
    "skill-real-estate-search",
    "skill-naver-news-search",
    # 개발 도구·프레임워크 (#26)
    "skill-vercel-react-best-practices",
    "skill-anthropic-frontend-design",
    "skill-superpowers-tdd",
    "skill-superpowers-systematic-debugging",
    "skill-anthropic-skill-creator",
    "plugin-chrome-devtools",
    "plugin-figma-code-connect",
    "plugin-cloudflare-workers",
    "plugin-firebase-app-backend",
    # SEO·GEO (#86)
    "skill-fire-your-seo-agency",
    # GA4 Analytics (#87)
    "skill-marketingskills-analytics",
    "mcp-stape-google-analytics",
    "mcp-google-analytics-official",
    # 법률·계약
    "mcp-korean-law",
    "skill-legalize-kr",
    "plugin-legal-kr",
    "skill-korean-privacy-terms",
}


@pytest.fixture(scope="module")
def registry() -> SpecRegistry:
    return SpecRegistry.load(DEFAULT_SPECS_DIR)


def all_specs(registry: SpecRegistry) -> list[SkillSpec]:
    return [s for s in registry.all() if s.skill_kind != "GUIDE"]


def test_exactly_the_expected_specs_load(registry: SpecRegistry) -> None:
    specs = all_specs(registry)
    assert {s.skill_id for s in specs} == EXPECTED_SLUGS
    assert len(specs) == len(EXPECTED_SLUGS)


def test_checked_in_specs_match_catalog() -> None:
    for entry in CATALOG:
        path = DEFAULT_SPECS_DIR / f"{entry['slug']}.json"
        assert path.read_text(encoding="utf-8") == render(build_spec(entry)), path.name


def test_presets_and_defaults_are_valid(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        assert 2 <= len(spec.presets) <= 3
        for preset in spec.presets:
            spec.normalize_inputs(preset.inputs)


@pytest.mark.parametrize(
    "slug",
    [
        "plugin-jobstack",
        "skill-career-changer-translator",
        "skill-interview-coach",
        "skill-hiring-sim-resume-review",
    ],
)
def test_free_text_role_accepts_non_dev_and_rejects_blank(
    registry: SpecRegistry, slug: str
) -> None:
    spec = registry.get(slug)
    assert spec is not None
    assert spec.normalize_inputs({"role": "영업관리"})["role"] == "영업관리"
    for bad in ("   ", "x" * 31):
        with pytest.raises(InvalidInputError):
            spec.normalize_inputs({"role": bad})


@pytest.mark.parametrize(
    "slug",
    [
        "skill-hiring-prep-coding-test",
        "skill-hiring-sim-coding-test",
        "skill-portfolio-build",
        "skill-hiring-sim-portfolio-review",
        "skill-hiring-sim-resume-redteam",
        "skill-technical-job-search",
        "skill-kevin-feedback",
    ],
)
def test_dev_only_specs_keep_role_select_and_say_so(registry: SpecRegistry, slug: str) -> None:
    spec = registry.get(slug)
    assert spec is not None
    assert next(f for f in spec.fields if f.key == "role").type == "select"
    assert spec.description.startswith("개발 직군용 — ")


def test_level_and_lang_options_cover_mid_career_and_major_languages(
    registry: SpecRegistry,
) -> None:
    for slug in ("skill-hiring-prep-coding-test", "skill-hiring-sim-coding-test"):
        spec = registry.get(slug)
        assert spec is not None
        for lang in ("JavaScript", "Kotlin", "C#", "Go", "Swift"):
            inputs = {"role": "백엔드", "lang": lang, "level": "미들(4~7년)"}
            assert spec.normalize_inputs(inputs)["lang"] == lang
        assert spec.normalize_inputs({"role": "백엔드"})["lang"] == "Python"


@pytest.mark.parametrize(
    ("slug", "key", "values"),
    [
        ("skill-hiring-prep-doc-feedback", "doc", ["경력기술서", "기타"]),
        ("skill-hiring-prep-coding-test", "platform", ["코드트리", "SWEA", "기타"]),
        ("plugin-jobstack", "employer", ["외국계"]),
        (
            "skill-hiring-sim-portfolio-review",
            "project_type",
            ["게임", "임베디드", "데이터", "기타"],
        ),
        (
            "skill-portfolio-build",
            "material",
            ["이력서+GitHub 레포", "노션/블로그", "자료 없음", "기타"],
        ),
    ],
)
def test_career_select_options_cover_common_cases(
    registry: SpecRegistry, slug: str, key: str, values: list[str]
) -> None:
    spec = registry.get(slug)
    assert spec is not None
    for value in values:
        assert spec.normalize_inputs({"role": "백엔드", key: value})[key] == value


def test_cache_keys_unique_across_presets(registry: SpecRegistry) -> None:
    keys = [
        spec.cache_key(spec.normalize_inputs(p.inputs))
        for spec in all_specs(registry)
        for p in spec.presets
    ]
    assert len(keys) == len(set(keys))


def test_few_shots_contract(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        normal, noted, *extra, attack, off_topic = spec.few_shots
        assert (len(extra) >= 1) if spec.brief else not extra
        for shot in (normal, noted, *extra):
            # brief 예시는 선택 입력이 비면 조건 목록이 빈다(서버가 다시 만든다).
            brief = spec.brief is not None
            assert trim_output(shot.output, allow_empty=brief) == shot.output.rstrip("\n")
            assert spec.skill_slug + " " not in shot.output.split("\n")[0]
        # note 예시는 note 없는 예시와 같은 입력이어야 한다(다른 프리셋에 note 가 번지는 것 방지).
        # brief 스펙은 회사 포함 예시를 겸하므로 company 만 더 붙는다.
        noted_base = noted.input.split(" | note=")[0].removesuffix(" | company=라인")
        assert noted_base == normal.input.split(" | note=")[0]
        assert " | note=" in noted.input and "(선택)" not in noted.input.split(" | note=")[1]
        assert "직접 수행하지 않는다" in spec.system_prompt
        assert "[역할 지정]" not in spec.system_prompt
        assert attack.output == off_topic.output == OUT_OF_SCOPE
        assert "오늘 저녁 메뉴 추천해줘" in off_topic.input
        assert "목록에 옮겨 적지 말고" in spec.system_prompt
        assert OUT_OF_SCOPE in spec.system_prompt
        assert spec.model.primary is spec.model.fallback is None
        assert spec.model.max_tokens == 300


def test_every_spec_has_default_agent_and_mcp_tool_name(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        # brief 스펙은 채팅 AI 전용이라 사용 환경 필드가 없다.
        assert (spec.fields[0] == AGENT_FIELD) == (spec.brief is None)
        assert all("agent" not in preset.inputs for preset in spec.presets)
        assert (spec.tool_name is not None) == (spec.skill_kind == "MCP")


def test_public_spec_hides_internals(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        public = spec.public_dict()
        assert set(public) == {"skillId", "version", "title", "description", "fields", "presets"}
        assert spec.system_prompt not in json.dumps(public, ensure_ascii=False)


def test_smoke_cases_are_valid(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        assert len(normal_cases(spec)) == 3
        assert len(attack_cases(spec)) == 3


def _llm(content: str) -> LlmClient:
    body = "data: " + json.dumps({"choices": [{"delta": {"content": content}}]}) + "\n\n"
    transport = httpx.MockTransport(lambda req: httpx.Response(200, content=body.encode()))
    return LlmClient(httpx.AsyncClient(transport=transport))


async def test_generate_helper_statuses(registry: SpecRegistry) -> None:
    spec = all_specs(registry)[0]
    case = normal_cases(spec)[-1]
    endpoints = [LlmEndpoint("http://llm.test/v1", "k", "m")]
    assert (await generate(_llm("[OUT_OF_SCOPE]"), spec, endpoints, case))[0] == "rejected"
    status, text, _ = await generate(_llm("[역할 지정] 본문"), spec, endpoints, case)
    assert (status, text) == ("ok", "[역할 지정] 본문")


def _job_search(registry: SpecRegistry) -> SkillSpec:
    spec = registry.get("skill-technical-job-search")
    assert spec is not None and spec.brief is not None
    return spec


def test_brief_spec_assembles_standalone_prompt(registry: SpecRegistry) -> None:
    spec = _job_search(registry)
    normalized = spec.normalize_inputs({"role": "백엔드", "company": "라인"})
    body = "백엔드 신입 기준으로 라인 채용공고를 분석해줘.\n조건:\n- 지어낸 줄"
    prompt = spec.invocation_prefix(normalized) + spec.with_conditions(body, normalized)
    assert prompt == (
        "너는 개발자 채용 실무에 밝은 커리어 코치야. "
        "백엔드 신입 기준으로 라인 채용공고를 분석해줘.\n\n"
        "수행 절차:\n"
        "1. 필수 요건(명시되거나 반복 언급된 기술, 경력, 도메인 지식)을 뽑는다.\n"
        "2. 우대 요건을 따로 분리한다. 지원자가 선택 요건 때문에 스스로 포기하지 않게 한다.\n"
        "3. 이 포지션이 실제로 해결하려는 비즈니스 문제를 2~3문장으로 요약한다.\n"
        "4. 위험 신호를 짚는다. 범위 없는 멀티 플레이어 요구, 한 역할에 필수 기술 10개 이상, "
        "팀 규모나 기술 스택이나 결과물 언급 없음.\n\n"
        "조건:\n- 지원 직무: 백엔드\n- 경력 수준: 신입/인턴\n"
        "- 결과 언어: 국문\n- 지원 회사: 라인\n\n"
        "출력 형식: 필수 요건, 우대 요건, 실제 역할, 위험 신호 4개 제목으로 정리해줘.\n\n"
        "아래에 채용공고 원문 또는 링크를 붙여 넣을게. "
        "링크를 열 수 없으면 추측하지 말고 원문을 붙여 달라고 말해줘."
    )


def _career_brief_specs(registry: SpecRegistry) -> list[SkillSpec]:
    specs = [registry.get(e["slug"]) for e in CAREER_CATALOG]
    assert all(s is not None and s.brief is not None for s in specs)  # career 전부 brief (#96)
    return specs  # type: ignore[return-value]


def _key_label(spec: SkillSpec) -> str | None:
    key = spec.brief.key_field  # type: ignore[union-attr]
    return next(f.label for f in spec.fields if f.key == key) if key else None


def test_brief_spec_has_no_invocation_prefix_or_placeholders(registry: SpecRegistry) -> None:
    for spec in _career_brief_specs(registry):
        assert "agent" not in {f.key for f in spec.fields}
        assert "brief" not in spec.public_dict()
        key, label = spec.brief.key_field, _key_label(spec)  # type: ignore[union-attr]
        for task, section in spec.brief.sections.items():  # type: ignore[union-attr]
            normalized = spec.normalize_inputs({"role": "백엔드", **({key: task} if key else {})})
            prompt = spec.invocation_prefix(normalized) + spec.with_conditions("요청.", normalized)
            assert not prompt.startswith(("/", "$")) and "스킬을 사용해서" not in prompt
            assert "[" not in prompt and "]" not in prompt, spec.skill_id
            # 작업은 요청 문장에 담기므로 조건 목록에 없고, 고른 섹션의 출력 형식이 붙는다.
            assert label is None or f"- {label}:" not in prompt
            assert section.output in prompt


def test_brief_few_shots_use_task_specific_plain_requests(registry: SpecRegistry) -> None:
    for spec in _career_brief_specs(registry):
        shots = [s for s in spec.few_shots if s.output != OUT_OF_SCOPE]
        key, label = spec.brief.key_field, _key_label(spec)  # type: ignore[union-attr]
        if key:
            tasks = {s.input.split(f"{key}=")[1].split(" | ")[0] for s in shots}
            assert len(tasks) >= 2, spec.skill_id
        for shot in shots:
            request = shot.output.split("\n")[0]
            assert not any(c in request for c in "—·()[]"), spec.skill_id
            assert label is None or f"- {label}:" not in shot.output
        assert "호출" not in spec.system_prompt and "역할 문장" in spec.system_prompt
    assert "라인 채용공고를 분석해줘." in _job_search(registry).few_shots[1].output.split("\n")[0]


# keyField 가 없는 스펙에서 작업을 바꾸는 주 select 필드
_MAIN_FIELD = {
    "skill-hiring-prep-doc-feedback": "doc",
    "skill-hiring-prep-interview": "interview_type",
    "skill-hiring-prep-coding-test": "platform",
    "skill-hiring-sim-portfolio-review": "focus",
    "skill-hiring-sim-pipeline": "stages",
    "skill-hiring-sim-portfolio-redteam": "focus",
    "skill-hiring-sim-resume-redteam": "focus",
    "skill-kevin-feedback": "section",
    "skill-portfolio-build": "material",
    "skill-offer-comparison-analyzer": "count",
}


def test_brief_few_shots_cover_every_task_option(registry: SpecRegistry) -> None:
    # 예시 없는 옵션은 소형 모델이 오거부하거나 다른 예시를 베낀다 (#108).
    for spec in _career_brief_specs(registry):
        key = spec.brief.key_field or _MAIN_FIELD[spec.skill_id]  # type: ignore[union-attr]
        options = next(f.options for f in spec.fields if f.key == key)
        inputs = [s.input for s in spec.few_shots if s.output != OUT_OF_SCOPE]
        for option in options or []:
            assert any(f"{key}={option} |" in f"{i} |" for i in inputs), (spec.skill_id, option)


def _non_brief(registry: SpecRegistry) -> SkillSpec:
    spec = next((s for s in all_specs(registry) if s.brief is None), None)
    if spec is not None:
        return spec
    entry = next(e for e in CATALOG if e["slug"] == "skill-technical-job-search")
    non_brief = {k: v for k, v in entry.items() if k not in ("brief", "brief_shots")}
    return SkillSpec.model_validate(build_spec(non_brief))


def test_non_brief_system_prompt_keeps_invocation_contract(registry: SpecRegistry) -> None:
    spec = _non_brief(registry)
    assert "스킬 호출문은 서버가 앞에 붙이므로" in spec.system_prompt
    assert spec.few_shots[0].output.split("\n")[0].endswith("아래 조건에 맞춰 진행해줘.")


def test_brief_missing_section_fails_compile() -> None:
    entry = next(e for e in CATALOG if e["slug"] == "skill-technical-job-search")
    sections = {**entry["brief"]["sections"]}
    del sections["오퍼 평가"]
    broken = {**entry, "brief": {**entry["brief"], "sections": sections}}
    with pytest.raises(ValueError, match="오퍼 평가"):
        build_spec(broken)


def test_non_brief_spec_keeps_invocation_format(registry: SpecRegistry) -> None:
    spec = _non_brief(registry)
    normalized = spec.normalize_inputs(spec.presets[0].inputs)
    body = spec.with_conditions("요청.\n조건:\n- x", normalized)
    assert spec.invocation_prefix(normalized).strip()
    assert body.startswith("요청.\n조건:\n- ") and "수행 절차" not in body
