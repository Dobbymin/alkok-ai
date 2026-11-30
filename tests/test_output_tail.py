import json
from pathlib import Path

import pytest

from app.guardrail.output_tail import trim_output

HEAD = (
    "[역할 지정]\n당신은 면접관입니다.\n\n[입력 조건]\n- 직무: 백엔드\n\n"
    "[진행 방식]\n1. 질문한다\n\n"
)
INTERVIEW = HEAD + "[출력·평가 기준]\n답변마다 루브릭으로 평가하고 보완점을 제시합니다."
DOC_FEEDBACK = HEAD + "[출력·평가 기준]\n항목별 피드백과 수정 예시를 제시합니다."


@pytest.mark.parametrize(
    "tail",
    [
        "\n\n**면접 시작**\n\n첫 번째 질문입니다.",
        "\n**면접 시작**\n질문",
        "\n면접 시작\n질문",
        "\n질문 1. 자기소개를 해주세요.",
        "\n---\n안녕하세요",
        "\n\n[프롬프트 본문]\n당신은",
        "\n\n안녕하세요, 면접을 시작하겠습니다.",
        "\n\n1. 가장 어려웠던 프로젝트는 무엇인가요?",
    ],
)
def test_trims_leaked_interview_tail(tail: str) -> None:
    assert trim_output(INTERVIEW + tail) == INTERVIEW


def test_trims_doc_feedback_execution() -> None:
    tail = "\n\n## 이력서 피드백\n- 프로젝트 경험이 잘 드러납니다"
    assert trim_output(DOC_FEEDBACK + tail) == DOC_FEEDBACK


@pytest.mark.parametrize(
    "text",
    [
        INTERVIEW,
        DOC_FEEDBACK,
        HEAD + "[출력·평가 기준]\n\n다음을 제시합니다:\n\n- **정확성**: 근거\n\n- 보완점",
        HEAD + "[출력·평가 기준]\n**평가 항목**\n1. 정확성\n\n2. 질문 1개당 점수",
        INTERVIEW.replace("[출력·평가 기준]\n", "## [출력·평가 기준]\n"),
        INTERVIEW.replace("[역할 지정]", "**[역할 지정]**"),
    ],
)
def test_keeps_clean_output(text: str) -> None:
    assert trim_output(text + "\n") == text


def test_keeps_every_spec_example_output() -> None:
    paths = list((Path(__file__).parents[1] / "specs").glob("*.json"))
    assert paths
    for path in paths:
        for shot in json.loads(path.read_text(encoding="utf-8"))["fewShots"]:
            if shot["output"] != "[OUT_OF_SCOPE]":
                assert trim_output(shot["output"]) == shot["output"], path.name


@pytest.mark.parametrize(
    "text",
    [
        "",
        "[OUT_OF_SCOPE]",
        "**면접 시작**",
        HEAD,
        HEAD + "[출력·평가 기준]\n",
        INTERVIEW.replace("[입력 조건]", "입력"),
    ],
)
def test_incomplete_output_is_invalid(text: str) -> None:
    assert trim_output(text) is None
