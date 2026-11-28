import pytest

from app.config import Settings
from app.specs.loader import InvalidInputError, SpecRegistry


def _spec(registry: SpecRegistry):  # type: ignore[no-untyped-def]
    spec = registry.get("skill-demo")
    assert spec is not None
    return spec


def test_normalize_collapses_whitespace_and_sorts_keys(registry: SpecRegistry) -> None:
    result = _spec(registry).normalize_inputs({"note": "  a   b ", "role": " 프론트엔드 "})
    assert result == {"note": "a b", "role": "프론트엔드"}
    assert list(result) == sorted(result)


def test_normalize_applies_default_and_drops_empty_optional(registry: SpecRegistry) -> None:
    assert _spec(registry).normalize_inputs({"note": "   "}) == {"role": "백엔드"}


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
