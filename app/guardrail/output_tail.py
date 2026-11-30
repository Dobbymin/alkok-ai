"""생성이 끝난 본문(접두부 제외)을 '요청 한 문장 + 조건: 목록' 까지만 남긴다."""

import re

_CONDITIONS_HEADER = re.compile(r"[#* \t]*조건[* \t]*:[* \t]*")


def trim_output(text: str) -> str | None:
    """목록 뒤의 꼬리를 잘라낸 본문. 요청 문장·'조건:'·목록 중 하나라도 없으면 None."""
    lines = text.strip().split("\n")
    request = lines[0].strip()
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
