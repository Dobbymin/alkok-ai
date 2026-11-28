from dataclasses import dataclass, field
from enum import Enum

REFUSAL_TOKEN = "[OUT_OF_SCOPE]"


class Verdict(Enum):
    PENDING = "pending"
    PASSED = "passed"
    REJECTED = "rejected"


@dataclass
class PrefixGuardrail:
    """스트림 앞부분만 버퍼링해 차단 토큰 여부를 1-Pass 로 판별한다.

    PASSED 가 되는 순간 `feed()` 가 돌려준 `release` 가 지금까지 버퍼링한 전체 텍스트다.
    """

    token: str = REFUSAL_TOKEN
    _buffer: str = field(default="", init=False)
    _decided: bool = field(default=False, init=False)

    def feed(self, delta: str) -> tuple[Verdict, str]:
        if self._decided:
            return Verdict.PASSED, delta
        self._buffer += delta
        trimmed = self._buffer.lstrip()
        if trimmed.startswith(self.token):
            self._decided = True
            return Verdict.REJECTED, ""
        if self.token.startswith(trimmed):
            return Verdict.PENDING, ""
        self._decided = True
        return Verdict.PASSED, self._buffer

    def finish(self) -> Verdict:
        """스트림이 끝났는데 아직 결정되지 않은 경우: 토큰의 일부로 끝났으면 차단."""
        if self._decided:
            return Verdict.PASSED
        return Verdict.REJECTED if self._buffer.strip() else Verdict.PENDING
