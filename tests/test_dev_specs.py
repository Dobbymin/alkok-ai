import pytest

from app.specs.loader import DEFAULT_SPECS_DIR, InvalidInputError, SpecRegistry


@pytest.mark.parametrize(
    ("slug", "key", "values"),
    [
        ("skill-superpowers-tdd", "language", ["Rust + cargo test", "기타"]),
        ("skill-superpowers-systematic-debugging", "symptom", ["빌드 실패", "크래시", "기타"]),
        ("skill-superpowers-systematic-debugging", "env", ["스테이징"]),
        ("plugin-firebase-app-backend", "platform", ["웹+모바일"]),
        ("plugin-chrome-devtools", "theme", ["해당 없음"]),
        ("skill-anthropic-frontend-design", "stack", ["Vue", "Svelte", "기타"]),
        ("plugin-figma-code-connect", "framework", ["Flutter", "SwiftUI", "기타"]),
        ("plugin-figma-code-connect", "styling", ["순수 CSS", "기타"]),
        ("plugin-firebase-app-backend", "auth", ["익명 로그인", "해당 없음", "기타"]),
        ("plugin-firebase-app-backend", "features", ["Auth + Firestore + Functions", "기타"]),
        ("plugin-cloudflare-workers", "resource", ["D1", "Durable Objects", "기타"]),
    ],
)
def test_added_select_options(slug: str, key: str, values: list[str]) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None
    base = spec.presets[0].inputs
    for value in values:
        assert spec.normalize_inputs({**base, key: value})[key] == value


def test_tdd_feature_is_required() -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get("skill-superpowers-tdd")
    assert spec is not None
    base = {k: v for k, v in spec.presets[0].inputs.items() if k != "feature"}
    for raw in (base, {**base, "feature": "   "}):
        with pytest.raises(InvalidInputError):
            spec.normalize_inputs(raw)
