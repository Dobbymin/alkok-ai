"""생성이 끝난 프롬프트를 [출력·평가 기준] 섹션까지만 남긴다."""

import re

SECTIONS = ("[역할 지정]", "[입력 조건]", "[진행 방식]", "[출력·평가 기준]")

# 헤더는 줄 첫머리에서만 인정한다(markdown 장식 허용).
_HEADERS = [re.compile(rf"^[ \t#*]*{re.escape(s)}[ \t*:]*", re.MULTILINE) for s in SECTIONS]
# 빈 줄 없이 붙어도 작업 수행 꼬리로 보는 줄: 제목, 구분선, [머리말], 한 줄 전체 굵게, 시작 표지.
_TAIL_MARKER = re.compile(
    r"#{1,6}\s|(?:-{3,}|\*{3,})$|\[[^\]]+\]$|\*\*[^*]+\*\*:?$"
    r"|(?:면접\s*시작|(?:첫\s*(?:번째\s*)?)?질문\s*1)\b"
)
_LIST_ITEMS = (re.compile(r"[-*•]\s"), re.compile(r"\d+[.)]\s"))


def _continues(previous: str, line: str) -> bool:
    """빈 줄 뒤의 줄이 같은 기준 목록의 연속인지."""
    if previous.endswith(":"):
        return any(item.match(line) for item in _LIST_ITEMS)
    return any(item.match(previous) and item.match(line) for item in _LIST_ITEMS)


def trim_output(text: str) -> str | None:
    """꼬리를 잘라낸 프롬프트. 섹션 헤더가 빠졌거나 기준 본문이 비면 None.

    shortcut: 기준을 빈 줄로 나눈 산문 문단은 잘린다. 실측에서 보이면 fewShot 형식과 함께 조정.
    """
    matches = [header.search(text) for header in _HEADERS]
    if not all(matches):
        return None
    criteria = matches[-1]
    assert criteria is not None
    kept: list[str] = []
    previous = ""
    blank = False
    for raw in text[criteria.end() :].split("\n"):
        line = raw.strip()
        if not line:
            blank = True
        elif previous and (_TAIL_MARKER.match(line) or (blank and not _continues(previous, line))):
            break
        else:
            previous, blank = line, False
        kept.append(raw)
    if not previous:
        return None
    return (text[: criteria.end()] + "\n".join(kept)).strip()
