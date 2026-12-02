import json
from pathlib import Path

import pytest

from app.guardrail.output_tail import trim_output

CLEAN = "모의 면접을 진행해줘.\n조건:\n- 직무: 백엔드\n- 수준: 신입"


@pytest.mark.parametrize(
    "tail",
    [
        "\n\n**면접 시작**\n\n첫 번째 질문입니다.",
        "\n면접 시작\n질문",
        "\n질문 1. 자기소개를 해주세요.",
        "\n---\n안녕하세요",
        "\n\n## 이력서 피드백\n- 프로젝트 경험이 잘 드러납니다",
        "\n\n1. 가장 어려웠던 프로젝트는 무엇인가요?",
    ],
)
def test_trims_leaked_tail(tail: str) -> None:
    assert trim_output(CLEAN + tail) == CLEAN


@pytest.mark.parametrize(
    "text",
    [
        CLEAN,
        CLEAN.replace("조건:", "\n**조건:**\n"),
        CLEAN.replace("\n- 수준", "\n\n- 수준"),
    ],
)
def test_keeps_clean_output(text: str) -> None:
    assert trim_output(text + "\n") == text


@pytest.mark.parametrize("empty", ["- 추가 조건: 없음", "- 추가 조건: (없음)", "- 추가 요청: 없음"])
def test_drops_invented_empty_note(empty: str) -> None:
    assert trim_output(f"{CLEAN}\n{empty}") == CLEAN
    kept = f"{CLEAN}\n- 화면 테마: 해당 없음"
    assert trim_output(kept) == kept


def test_handles_crlf() -> None:
    text = f"{CLEAN}\n- 추가 조건: 없음\n\n**면접 시작**".replace("\n", "\r\n")
    assert trim_output(text) == CLEAN


def test_keeps_every_spec_example_output() -> None:
    paths = list((Path(__file__).parents[1] / "specs").glob("*.json"))
    assert paths
    for path in paths:
        spec = json.loads(path.read_text(encoding="utf-8"))
        for shot in spec["fewShots"]:
            if shot["output"] != "[OUT_OF_SCOPE]":
                kept = trim_output(shot["output"], allow_empty="brief" in spec)
                assert kept == shot["output"].rstrip("\n"), path.name


@pytest.mark.parametrize(
    "text",
    [
        "",
        "[OUT_OF_SCOPE]",
        "**면접 시작**",
        "조건:\n- 직무: 백엔드",
        "해줘.\n조건:\n",
        "해줘.\n- 직무: 백엔드",
        "해줘.\n안녕하세요\n조건:\n- 직무: 백엔드",
    ],
)
def test_incomplete_output_is_invalid(text: str) -> None:
    assert trim_output(text) is None


def test_allow_empty_keeps_request_with_empty_conditions() -> None:
    # brief 스펙은 서버가 조건 목록을 다시 만들므로 빈 목록도 통과한다.
    assert (
        trim_output("사이트를 점검해줘.\n조건:\n", allow_empty=True) == "사이트를 점검해줘.\n조건:"
    )
    assert trim_output("대상 사이트가 없습니다.", allow_empty=True) is None
