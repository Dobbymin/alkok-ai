"""인기 프리셋 조합을 40 RPM 이하 속도로 호출해 SQLite 캐시에 선적재한다.

사용법: uv run python -m scripts.prewarm_cache [--slug SLUG] [--require-key]
"""

import argparse
import asyncio
import sys

from app.cache.sqlite_store import CACHE_TTL_SECONDS, SqliteStore
from app.guardrail.output_tail import trim_output
from scripts._common import (
    DEFAULT_INTERVAL_SECONDS,
    endpoints_for,
    generate,
    load_settings,
    load_specs,
    make_client,
)


async def run(slug: str | None, interval: float) -> int:
    settings = load_settings()
    store = SqliteStore(settings.sqlite_db_path)
    http, llm = make_client(settings)
    warmed = skipped = failed = 0
    try:
        async with http:
            for spec in load_specs().all():
                if slug not in (None, spec.skill_id):
                    continue
                endpoints = endpoints_for(spec, settings)
                for preset in spec.presets:
                    normalized = spec.normalize_inputs(preset.inputs)
                    key = spec.cache_key(normalized)
                    if await store.get(key) is not None:
                        skipped += 1
                        continue
                    status, text, model = await generate(llm, spec, endpoints, normalized)
                    body = (
                        trim_output(text, allow_empty=spec.brief is not None)
                        if status == "ok"
                        else None
                    )
                    if body is not None:
                        prompt = spec.invocation_prefix(normalized) + spec.with_conditions(
                            body, normalized
                        )
                        await store.set(
                            key, spec.skill_id, spec.version, prompt, model, CACHE_TTL_SECONDS
                        )
                        warmed += 1
                    else:
                        failed += 1
                        print(f"FAIL {spec.skill_id} '{preset.label}' status={status}")
                    await asyncio.sleep(interval)
    finally:
        store.close()
    print(f"warmed={warmed} skipped={skipped} failed={failed}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug")
    parser.add_argument("--require-key", action="store_true")
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_SECONDS)
    args = parser.parse_args()
    settings = load_settings()
    if not (settings.llm_primary_api_key or settings.nvidia_api_key):
        print("LLM_PRIMARY_API_KEY / NVIDIA_API_KEY not set - skipping prewarm", file=sys.stderr)
        return 1 if args.require_key else 0
    return asyncio.run(run(args.slug, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
