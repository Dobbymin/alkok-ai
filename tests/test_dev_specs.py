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


DEV_SLUGS = [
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
    "skill-fire-your-seo-agency",
    "plugin-github-convention",
    "plugin-dev-principles",
]


@pytest.mark.parametrize("slug", DEV_SLUGS)
def test_dev_spec_is_standalone_brief(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    assert "agent" not in {f.key for f in spec.fields}
    key = spec.brief.key_field
    tasks = list(spec.brief.sections) if key else [None]
    for task in tasks:
        base = spec.presets[0].inputs
        normalized = spec.normalize_inputs({**base, key: task} if key else base)
        prompt = spec.invocation_prefix(normalized) + spec.with_conditions("요청.", normalized)
        assert not prompt.startswith(("/", "$")) and "스킬을 사용해서" not in prompt
        assert "[" not in prompt and "]" not in prompt
        section = spec.brief.sections[task] if task else next(iter(spec.brief.sections.values()))
        assert prompt.startswith(section.role + " 요청.")
        assert section.output in prompt
        if key:
            # 작업은 요청 문장에 담기므로 조건 목록에 없다.
            label = next(f.label for f in spec.fields if f.key == key)
            assert f"- {label}:" not in prompt


@pytest.mark.parametrize("slug", DEV_SLUGS)
def test_dev_brief_few_shots_are_plain_requests(slug: str) -> None:
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    shots = [s for s in spec.few_shots if s.output != "[OUT_OF_SCOPE]"]
    assert len(shots) >= 3
    # 세 번째 예시는 다른 작업(또는 다른 프리셋)이라 요청 문장도 달라야 한다.
    assert shots[0].output.split("\n")[0] != shots[2].output.split("\n")[0]
    for shot in shots:
        request = shot.output.split("\n")[0]
        assert not any(c in request for c in "—·()")
        assert request.endswith("줘.")
    assert "역할 문장" in spec.system_prompt and "호출" not in spec.system_prompt


# keyField 가 없는 스펙은 작업을 바꾸는 주 select 필드
MAIN_FIELDS = {
    "skill-anthropic-frontend-design": "page",
    "skill-superpowers-tdd": "goal",
    "skill-superpowers-systematic-debugging": "symptom",
    "plugin-firebase-app-backend": "features",
}


@pytest.mark.parametrize("slug", DEV_SLUGS)
def test_dev_few_shots_cover_every_task_option(slug: str) -> None:
    # 예시가 없는 옵션은 소형 모델이 오거부하거나 다른 예시를 베낀다(#108).
    spec = SpecRegistry.load(DEFAULT_SPECS_DIR).get(slug)
    assert spec is not None and spec.brief is not None
    key = spec.brief.key_field or MAIN_FIELDS[slug]
    field = next(f for f in spec.fields if f.key == key)
    inputs = [s.input.split(" | ") for s in spec.few_shots if s.output != "[OUT_OF_SCOPE]"]
    for option in field.options or []:
        assert any(f"{key}={option}" in pairs for pairs in inputs), option
