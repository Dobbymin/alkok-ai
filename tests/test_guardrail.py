from app.guardrail.prefix_filter import PrefixGuardrail, Verdict


def test_rejects_full_token_in_one_chunk() -> None:
    assert PrefixGuardrail().feed("[OUT_OF_SCOPE]")[0] is Verdict.REJECTED


def test_rejects_token_split_across_chunks_with_leading_space() -> None:
    g = PrefixGuardrail()
    assert g.feed("  [OUT")[0] is Verdict.PENDING
    assert g.feed("_OF_SC")[0] is Verdict.PENDING
    assert g.feed("OPE]")[0] is Verdict.REJECTED


def test_passes_normal_text_and_releases_buffer() -> None:
    g = PrefixGuardrail()
    assert g.feed("[")[0] is Verdict.PENDING
    verdict, release = g.feed("역할 지정]")
    assert verdict is Verdict.PASSED
    assert release == "[역할 지정]"
    assert g.feed(" 다음") == (Verdict.PASSED, " 다음")


def test_finish_with_partial_token_is_rejected() -> None:
    g = PrefixGuardrail()
    g.feed("[OUT_OF")
    assert g.finish() is Verdict.REJECTED
