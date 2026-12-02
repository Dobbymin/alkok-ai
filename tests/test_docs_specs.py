import pytest

from app.specs.loader import DEFAULT_SPECS_DIR, SpecRegistry


@pytest.mark.parametrize(
    ("slug", "key", "added"),
    [
        ("skill-korean-spell-check", "doc", ["자기소개서", "과제/논문", "기타"]),
        ("skill-korean-style-guide", "doc", ["기타"]),
        ("skill-humanize-korean", "genre", ["업무 메일", "논문/리포트", "기타"]),
        ("skill-anthropic-docx", "doc", ["이력서", "공문", "매뉴얼", "기타"]),
        ("skill-anthropic-doc-coauthoring", "doc", ["사업·서비스 기획서", "기타"]),
        ("skill-anthropic-pptx", "purpose", ["학회·연구 발표", "마케팅", "기타"]),
        ("skill-anthropic-xlsx", "domain", ["인사", "기타"]),
        ("skill-anthropic-pdf", "output", ["텍스트", "XLSX"]),
    ],
)
def test_docs_select_accepts_added_options(slug: str, key: str, added: list[str]) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    for value in added:
        inputs = {**spec.presets[0].inputs, key: value}
        assert spec.normalize_inputs(inputs)[key] == value


@pytest.mark.parametrize(
    ("slug", "key", "added"),
    [
        ("skill-anthropic-docx", "structure", "표지·목차 + 머리글·쪽번호"),
        ("skill-anthropic-pptx", "slides", "해당 없음"),
        ("skill-hiring-sim-resume-review", "level", "미들(4~7년)"),
        ("skill-hiring-sim-resume-review", "level", "시니어(8년+)"),
    ],
)
def test_docs_select_accepts_low_options(slug: str, key: str, added: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    inputs = {**spec.presets[0].inputs, key: added}
    assert spec.normalize_inputs(inputs)[key] == added


DOCS_SLUGS = [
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
]


@pytest.mark.parametrize("slug", DOCS_SLUGS)
def test_docs_brief_sections_assemble_standalone_prompt(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    assert "agent" not in {f.key for f in spec.fields}
    key = spec.brief.key_field
    key_label = next((f.label for f in spec.fields if f.key == key), None)
    for name, section in spec.brief.sections.items():
        raw = {**spec.presets[0].inputs, **({key: name} if key else {})}
        normalized = spec.normalize_inputs(raw)
        prompt = spec.invocation_prefix(normalized) + spec.with_conditions("요청.", normalized)
        assert prompt.startswith(section.role + " 요청.")
        assert "스킬을 사용해서" not in prompt and not prompt.startswith(("/", "$"))
        assert "[" not in prompt and "]" not in prompt
        assert section.output in prompt and section.materials in prompt
        if key_label:
            assert f"- {key_label}:" not in prompt


@pytest.mark.parametrize("slug", DOCS_SLUGS)
def test_docs_brief_few_shots_use_plain_requests(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    shots = [s for s in spec.few_shots if s.output != "[OUT_OF_SCOPE]"]
    assert len(shots) >= 3
    requests = [s.output.split("\n")[0] for s in shots]
    assert requests[0] != requests[2]
    for request in requests:
        assert not any(c in request for c in "—·()[]")
        assert "진행해줘" not in request
    if spec.brief.key_field:
        assert f"{spec.brief.key_field}=" in shots[0].input
        assert all(
            f"- {f.label}:" not in s.output
            for s in shots
            for f in spec.fields
            if f.key == spec.brief.key_field
        )


@pytest.mark.parametrize("slug", DOCS_SLUGS)
def test_docs_brief_few_shots_cover_every_key_option(slug: str) -> None:
    # 소형 모델은 예시를 흉내 내므로 예시가 없는 작업 옵션은 오거부·베끼기가 난다(#108).
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    key = spec.brief.key_field
    if not key:
        return
    options = next(f.options for f in spec.fields if f.key == key)
    pairs = {
        p for s in spec.few_shots if s.output != "[OUT_OF_SCOPE]" for p in s.input.split(" | ")
    }
    for option in options or []:
        assert f"{key}={option}" in pairs, option
