import pytest

from app.config import Settings
from app.specs.loader import InvalidInputError, SpecRegistry


def _spec(registry: SpecRegistry):  # type: ignore[no-untyped-def]
    spec = registry.get("skill-demo")
    assert spec is not None
    return spec


def test_normalize_collapses_whitespace_and_sorts_keys(registry: SpecRegistry) -> None:
    result = _spec(registry).normalize_inputs({"note": "  a   b ", "role": " 프론트엔드 "})
    assert result == {"agent": "Claude Code", "note": "a b", "role": "프론트엔드"}
    assert list(result) == sorted(result)


def test_normalize_applies_default_and_drops_empty_optional(registry: SpecRegistry) -> None:
    assert _spec(registry).normalize_inputs({"note": "   "}) == {
        "agent": "Claude Code",
        "role": "백엔드",
    }


def test_normalize_rejects_invalid_option(registry: SpecRegistry) -> None:
    with pytest.raises(InvalidInputError):
        _spec(registry).normalize_inputs({"role": "해커"})


def test_normalize_rejects_unknown_field_and_long_text(registry: SpecRegistry) -> None:
    spec = _spec(registry)
    with pytest.raises(InvalidInputError):
        spec.normalize_inputs({"evil": "x"})
    with pytest.raises(InvalidInputError):
        spec.normalize_inputs({"note": "x" * 11})
    with pytest.raises(InvalidInputError):
        spec.normalize_inputs({"note": 5})


def test_cache_key_is_stable_and_version_sensitive(registry: SpecRegistry) -> None:
    spec = _spec(registry)
    a = spec.cache_key(spec.normalize_inputs({"role": "백엔드", "note": "a  b"}))
    b = spec.cache_key(spec.normalize_inputs({"note": "a b", "role": "백엔드"}))
    assert a == b and len(a) == 64
    bumped = spec.model_copy(update={"version": "1.0.1"})
    assert bumped.cache_key({"role": "백엔드"}) != spec.cache_key({"role": "백엔드"})


@pytest.mark.parametrize(
    ("agent", "kind", "prefix"),
    [
        ("Claude Code", "SKILL", "/demo "),
        ("Antigravity", "PLUGIN", "/demo "),
        ("Codex", "SKILL", "$demo "),
        ("ChatGPT", "SKILL", "demo 스킬을 사용해서 "),
        ("Claude", "SKILL", "demo 스킬을 사용해서 "),
        ("Gemini", "SKILL", "demo 스킬을 사용해서 "),
        ("Codex", "MCP", "데모 MCP(커넥터)를 사용해서 "),
    ],
)
def test_invocation_prefix(registry: SpecRegistry, agent: str, kind: str, prefix: str) -> None:
    spec = _spec(registry).model_copy(update={"skill_kind": kind})
    assert spec.invocation_prefix({"agent": agent}) == prefix


def test_agent_selects_cache_key_but_is_not_sent_to_llm(registry: SpecRegistry) -> None:
    spec = _spec(registry)
    claude = spec.normalize_inputs({})
    codex = spec.normalize_inputs({"agent": "Codex"})
    assert spec.cache_key(claude) != spec.cache_key(codex)
    assert spec.build_messages(codex)[-1]["content"] == "<user_data>\nrole=백엔드\n</user_data>"


def test_registry_missing_dir_is_empty(tmp_path) -> None:  # type: ignore[no-untyped-def]
    assert len(SpecRegistry.load(tmp_path / "nope")) == 0


def test_settings_parses_comma_separated_origins() -> None:
    s = Settings(ip_hash_salt="12345678", cors_origins="http://a, http://b", _env_file=None)  # type: ignore[call-arg,arg-type]
    assert s.cors_origins == ["http://a", "http://b"]


def test_settings_requires_salt_and_valid_port() -> None:
    with pytest.raises(ValueError):
        Settings(ip_hash_salt="short", _env_file=None)  # type: ignore[call-arg]
    with pytest.raises(ValueError):
        Settings(ip_hash_salt="12345678", port=0, _env_file=None)  # type: ignore[call-arg]


def test_few_shot_inputs_are_wrapped_like_live_input(registry: SpecRegistry) -> None:
    spec = _spec(registry)
    users = [
        m["content"]
        for m in spec.build_messages(spec.normalize_inputs({}))[1:]
        if m["role"] == "user"
    ]
    assert all(u.startswith("<user_data>\n") and u.endswith("\n</user_data>") for u in users)


def test_brief_drops_empty_conditions_and_middle_dot(registry: SpecRegistry) -> None:
    spec = SpecRegistry.load().get("skill-fire-your-seo-agency")
    assert spec is not None
    prompt = spec.with_conditions(
        "사이트의 AEO·구조화 데이터를 점검해줘.\n조건:",
        spec.normalize_inputs({"lane": "AEO·구조화 데이터"}),
    )
    assert prompt.startswith("사이트의 AEO 및 구조화 데이터를 점검해줘.")
    assert "조건:" not in prompt


def test_middle_dot_keeps_one_syllable_terms() -> None:
    spec = SpecRegistry.load().get("skill-korean-law-search")
    assert spec is not None
    normalized = spec.normalize_inputs(spec.presets[0].inputs)
    body = spec.with_conditions(
        "개인정보 보호법의 신·구조문대비표와 배포·마이그레이션을 정리해줘.\n조건:", normalized
    )
    assert body.startswith("개인정보 보호법의 신·구조문대비표와 배포 및 마이그레이션을 정리해줘.")


def test_compiled_few_shots_have_no_trailing_newline() -> None:
    for spec in SpecRegistry.load().all():
        for shot in spec.few_shots:
            assert not shot.output.endswith("\n"), spec.skill_id


def test_middle_dot_preserves_tech_tokens() -> None:
    spec = SpecRegistry.load().get("skill-fire-your-seo-agency")
    assert spec is not None
    normalized = spec.normalize_inputs({"lane": "GEO·llms.txt"})
    body = spec.with_conditions(
        "사이트의 SEO·GEO와 GEO·llms.txt를 점검하고 배포·마이그레이션을 진행해줘.\n조건:",
        normalized,
    )
    assert body.startswith(
        "사이트의 SEO·GEO와 GEO·llms.txt를 점검하고 배포 및 마이그레이션을 진행해줘."
    )
