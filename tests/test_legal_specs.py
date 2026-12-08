import pytest

from app.specs.loader import DEFAULT_SPECS_DIR, SpecRegistry

LEGAL_SLUGS = [
    "skill-korean-law-search",
    "mcp-korean-law",
    "skill-legalize-kr",
    "plugin-legal-kr",
    "skill-korean-privacy-terms",
]


@pytest.mark.parametrize("slug", LEGAL_SLUGS)
def test_legal_brief_sections_assemble_standalone_prompt(slug: str) -> None:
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
        assert section.output in prompt and section.materials in prompt
        if key_label:
            assert f"- {key_label}:" not in prompt


@pytest.mark.parametrize("slug", LEGAL_SLUGS)
def test_legal_few_shots_use_plain_requests_and_out_of_scope(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    valid_shots = [s for s in spec.few_shots if s.output != "[OUT_OF_SCOPE]"]
    oos_shots = [s for s in spec.few_shots if s.output == "[OUT_OF_SCOPE]"]
    assert len(valid_shots) >= 3
    assert len(oos_shots) >= 2
    requests = [s.output.split("\n")[0] for s in valid_shots]
    for request in requests:
        assert not any(c in request for c in "—·()[]")
        assert "진행해줘" not in request
    if spec.brief.key_field:
        assert f"{spec.brief.key_field}=" in valid_shots[0].input
        for f in spec.fields:
            if f.key == spec.brief.key_field:
                assert all(f"- {f.label}:" not in s.output for s in valid_shots)
