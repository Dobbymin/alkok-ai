"""생성이 끝난 본문(접두부 제외)을 '요청 한 문장 + 조건: 목록' 까지만 남긴다."""

import re

_CONDITIONS_HEADER = re.compile(r"[#* \t]*조건[* \t]*:[* \t]*")
# note 가 없는데 모델이 채워 넣는 빈 줄. '화면 테마: 해당 없음' 같은 선택값은 남긴다.
_EMPTY_NOTE = re.compile(r"[ \t]*- 추가 (?:조건|요청):[ \t]*\(?없음\)?[ \t]*")


def trim_output(text: str) -> str | None:
    """목록 뒤의 꼬리를 잘라낸 본문. 요청 문장·'조건:'·목록 중 하나라도 없으면 None."""
    lines = [line for line in text.strip().splitlines() if not _EMPTY_NOTE.fullmatch(line)]
    request = lines[0].strip() if lines else ""
    if not request or _CONDITIONS_HEADER.fullmatch(request):
        return None
    header = False
    end = 0
    for index, raw in enumerate(lines[1:], start=1):
        line = raw.strip()
        if not line:
            continue
        if not header:
            if not _CONDITIONS_HEADER.fullmatch(line):
                return None
            header = True
        elif line.startswith("- "):
            end = index
        else:
            break
    return "\n".join(lines[: end + 1]) if end else None
