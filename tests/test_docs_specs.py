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
