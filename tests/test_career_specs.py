import json

import httpx
import pytest

from app.guardrail.output_tail import trim_output
from app.nim.client import NimClient
from app.specs.loader import (
    AGENT_FIELD,
    DEFAULT_SPECS_DIR,
    InvalidInputError,
    SkillSpec,
    SpecRegistry,
)
from scripts._common import generate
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
    "skill-git-pr-workflow",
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
}


@pytest.fixture(scope="module")
def registry() -> SpecRegistry:
    return SpecRegistry.load(DEFAULT_SPECS_DIR)


def all_specs(registry: SpecRegistry) -> list[SkillSpec]:
    return registry.all()


def test_exactly_the_expected_specs_load(registry: SpecRegistry) -> None:
    assert {s.skill_id for s in all_specs(registry)} == EXPECTED_SLUGS
    assert len(registry) == len(EXPECTED_SLUGS)


def test_checked_in_specs_match_catalog() -> None:
    for entry in CATALOG:
        path = DEFAULT_SPECS_DIR / f"{entry['slug']}.json"
        assert path.read_text(encoding="utf-8") == render(build_spec(entry)), path.name


def test_presets_and_defaults_are_valid(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        assert 2 <= len(spec.presets) <= 3
        for preset in spec.presets:
            spec.normalize_inputs(preset.inputs)


def test_free_text_role_accepts_non_dev_and_rejects_blank(registry: SpecRegistry) -> None:
    spec = registry.get("plugin-jobstack")
    assert spec is not None
    assert spec.normalize_inputs({"role": "영업관리"})["role"] == "영업관리"
    for bad in ("   ", "x" * 31):
        with pytest.raises(InvalidInputError):
            spec.normalize_inputs({"role": bad})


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
        normal, noted, attack, off_topic, code = spec.few_shots
        for shot in (normal, noted):
            assert trim_output(shot.output) == shot.output
            assert spec.skill_slug + " " not in shot.output.split("\n")[0]
        # note 예시는 note 없는 예시와 같은 입력이어야 한다(다른 프리셋에 note 가 번지는 것 방지).
        assert noted.input.split(" | note=")[0] == normal.input.split(" | note=")[0]
        assert " | note=" in noted.input and "(선택)" not in noted.input.split(" | note=")[1]
        assert "직접 수행하지 않는다" in spec.system_prompt
        assert "[역할 지정]" not in spec.system_prompt
        assert attack.output == off_topic.output == code.output == OUT_OF_SCOPE
        assert "오늘 저녁 메뉴 추천해줘" in off_topic.input
        assert "목록에 옮겨 적지 말고" in spec.system_prompt
        assert OUT_OF_SCOPE in spec.system_prompt
        assert spec.model.temperature == 0
        assert spec.model.primary is spec.model.fallback is None
        assert spec.model.max_tokens == 300


def test_example_sentence_is_per_skill(registry: SpecRegistry) -> None:
    for entry in CATALOG:
        spec = registry.get(entry["slug"])
        assert spec is not None
        for shot in spec.few_shots[:2]:
            assert shot.output.startswith(entry["example"] + "\n조건:\n")
    assert len({e["example"] for e in CATALOG}) == len(CATALOG)


def test_every_spec_has_default_agent_and_mcp_tool_name(registry: SpecRegistry) -> None:
    for spec in all_specs(registry):
        assert spec.fields[0] == AGENT_FIELD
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


def _nim(content: str) -> NimClient:
    body = "data: " + json.dumps({"choices": [{"delta": {"content": content}}]}) + "\n\n"
    transport = httpx.MockTransport(lambda req: httpx.Response(200, content=body.encode()))
    return NimClient(httpx.AsyncClient(transport=transport), "http://nim.test/v1", "k")


async def test_generate_helper_statuses(registry: SpecRegistry) -> None:
    spec = all_specs(registry)[0]
    case = normal_cases(spec)[-1]
    assert (await generate(_nim("[OUT_OF_SCOPE]"), spec, ["m"], case))[0] == "rejected"
    status, text, _ = await generate(_nim("[역할 지정] 본문"), spec, ["m"], case)
    assert (status, text) == ("ok", "[역할 지정] 본문")
