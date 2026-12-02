import pytest

from app.specs.loader import DEFAULT_SPECS_DIR, InvalidInputError, SpecRegistry
from scripts.catalog_tools import CATALOG as TOOLS_CATALOG
from scripts.compile_spec import OUT_OF_SCOPE


@pytest.mark.parametrize(
    ("slug", "key", "value", "max_length"),
    [
        ("mcp-context7-docs", "library", "Spring Boot", 40),
        ("mcp-playwright-official", "flow", "회원가입→이메일 인증", 100),
        ("mcp-prompts-chat", "category", "영어 회화 튜터", 60),
        ("skill-k-dart", "company", "삼성전자", 40),
        ("skill-naver-news-search", "keyword", "생성형 AI 규제", 60),
        ("skill-real-estate-search", "region", "서울 마포구 아현동", 60),
        ("skill-korean-law-search", "law", "근로기준법", 60),
    ],
)
def test_required_free_text_field(slug: str, key: str, value: str, max_length: int) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    assert spec.normalize_inputs({key: value})[key] == value
    for raw in ({}, {key: "   "}, {key: "x" * (max_length + 1)}):
        with pytest.raises(InvalidInputError):
            spec.normalize_inputs(raw)


@pytest.mark.parametrize(
    ("slug", "key", "value"),
    [
        ("plugin-skills-cli", "target_agent", "기타 에이전트"),
        ("plugin-skills-cli", "action", "스킬 삭제·정리"),
        ("skill-korean-law-search", "target", "행정규칙"),
    ],
)
def test_added_select_option(slug: str, key: str, value: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    inputs = {**spec.presets[0].inputs, key: value}
    assert spec.normalize_inputs(inputs)[key] == value


TOOLS_SLUGS = [entry["slug"] for entry in TOOLS_CATALOG]


@pytest.mark.parametrize("slug", TOOLS_SLUGS)
def test_tools_spec_assembles_standalone_brief(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None and spec.brief.source_sha
    assert "agent" not in {f.key for f in spec.fields}
    key = spec.brief.key_field
    for name, section in spec.brief.sections.items():
        inputs = {**spec.presets[0].inputs, **({key: name} if key else {})}
        normalized = spec.normalize_inputs(inputs)
        prompt = spec.invocation_prefix(normalized) + spec.with_conditions("요청.", normalized)
        # brief 는 MCP 호출 접두부 대신 역할 문장으로 시작한다. MCP 는 커넥터 연결을 전제한다.
        assert prompt.startswith(section.role) and "MCP(커넥터)를 사용해서" not in prompt
        if spec.skill_kind == "MCP":
            assert "커넥터(MCP)를 연결한 상태에서" in section.role
        assert "[" not in prompt and "]" not in prompt
        assert section.output in prompt


@pytest.mark.parametrize("slug", TOOLS_SLUGS)
def test_tools_brief_few_shots_use_plain_requests(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    shots = [s for s in spec.few_shots if s.output != OUT_OF_SCOPE]
    assert len(shots) >= 3
    key_label = next((f.label for f in spec.fields if f.key == spec.brief.key_field), None)
    for shot in shots:
        request = shot.output.split("\n")[0]
        assert not any(c in request for c in "—·()") and request.endswith("줘.")
        if key_label:
            assert f"- {key_label}:" not in shot.output
    assert shots[0].output.split("\n")[0] != shots[2].output.split("\n")[0]


@pytest.mark.parametrize("slug", TOOLS_SLUGS)
def test_tools_brief_few_shots_cover_every_main_option(slug: str) -> None:
    """옵션별 예시가 없으면 소형 모델이 오거부하거나 다른 예시 값을 베낀다(#108)."""
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    # keyField 가 없으면 첫 select 필드가 작업을 바꾸는 주 필드다.
    key = spec.brief.key_field or next(f.key for f in spec.fields if f.type == "select")
    options = next(f.options for f in spec.fields if f.key == key)
    shown = {
        part for s in spec.few_shots if s.output != OUT_OF_SCOPE for part in s.input.split(" | ")
    }
    assert options and all(f"{key}={option}" in shown for option in options)
