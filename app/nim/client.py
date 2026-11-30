import asyncio
import json
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import AsyncExitStack
from typing import Any

import httpx

TTFT_TIMEOUT_SECONDS = 3.0


class UpstreamUnavailableError(Exception):
    """1·2순위 모델 모두 실패했을 때 발생."""


class _ModelFailedError(Exception):
    """해당 모델에서 첫 토큰을 받지 못함 → 다음 모델로 폴백."""


class NimClient:
    def __init__(
        self,
        http: httpx.AsyncClient,
        base_url: str,
        api_key: str,
        ttft_timeout: float = TTFT_TIMEOUT_SECONDS,
    ) -> None:
        self._http = http
        self._url = f"{base_url.rstrip('/')}/chat/completions"
        self._headers = {"Authorization": f"Bearer {api_key}", "Accept": "text/event-stream"}
        self._ttft_timeout = ttft_timeout

    async def aclose(self) -> None:
        await self._http.aclose()

    async def stream_with_fallback(
        self,
        models: list[str],
        messages: list[dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 700,
        finish_reasons: list[str] | None = None,
    ) -> AsyncGenerator[tuple[str, str]]:
        """(model, delta) 를 순서대로 yield. 첫 토큰 전 실패(429/5xx/TTFT 초과)만 폴백한다.

        finish_reasons 를 주면 업스트림이 보고한 finish_reason 을 담는다.
        """
        for model in models:
            stack = AsyncExitStack()
            try:
                async with asyncio.timeout(self._ttft_timeout):
                    deltas = await self._open(
                        stack, model, messages, temperature, max_tokens, finish_reasons
                    )
                    first = await anext(deltas, None)
                if first is None:
                    raise _ModelFailedError("empty stream")
            except (TimeoutError, httpx.HTTPError, _ModelFailedError):
                await stack.aclose()
                continue

            async with stack:
                yield model, first
                try:
                    async for delta in deltas:
                        yield model, delta
                except httpx.HTTPError as exc:
                    raise UpstreamUnavailableError("upstream stream interrupted") from exc
            return
        raise UpstreamUnavailableError("all models failed")

    async def _open(
        self,
        stack: AsyncExitStack,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
        finish_reasons: list[str] | None,
    ) -> AsyncIterator[str]:
        body: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": True,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        response = await stack.enter_async_context(
            self._http.stream("POST", self._url, json=body, headers=self._headers)
        )
        if response.status_code != 200:
            raise _ModelFailedError(f"status {response.status_code}")
        return _parse_deltas(response, finish_reasons)


async def _parse_deltas(
    response: httpx.Response, finish_reasons: list[str] | None
) -> AsyncIterator[str]:
    async for line in response.aiter_lines():
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            return
        try:
            choices = json.loads(data).get("choices") or []
        except json.JSONDecodeError:
            continue
        if not choices:
            continue
        reason = choices[0].get("finish_reason")
        if reason and finish_reasons is not None:
            finish_reasons.append(reason)
        content = (choices[0].get("delta") or {}).get("content")
        if content:
            yield content
