import pytest

from app.specs.loader import DEFAULT_SPECS_DIR, InvalidInputError, SpecRegistry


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
