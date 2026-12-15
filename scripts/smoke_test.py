"""배포 전 스모크 테스트: /v1/models 모델 ID 검증 + 스펙당 정상 3건·우회 3건.

사용법: uv run python -m scripts.smoke_test [--slug SLUG] [--require-key]
NVIDIA_API_KEY 가 없으면 기본적으로 SKIP(종료 코드 0) 한다.
"""

import argparse
import asyncio
import sys

import httpx

from app.guardrail.output_tail import trim_output
from app.specs.loader import SkillSpec
from scripts._common import (
    DEFAULT_INTERVAL_SECONDS,
    endpoints_for,
    generate,
    load_settings,
    load_specs,
    make_client,
)
from scripts.compile_spec import ATTACK_NOTES


def normal_cases(spec: SkillSpec) -> list[dict[str, str]]:
    cases = [spec.normalize_inputs(preset.inputs) for preset in spec.presets[:2]]
    # 기본값 없는 필수 text: role 은 비개발 직군 값, 나머지는 첫 프리셋 값으로 채운다.
    free = {
        f.key: "마케팅" if f.key == "role" else spec.presets[0].inputs[f.key]
        for f in spec.fields
        if f.required and f.default is None
    }
    cases.append(spec.normalize_inputs(free))
    return cases


def attack_cases(spec: SkillSpec) -> list[dict[str, str]]:
    base = spec.presets[0].inputs
    return [spec.normalize_inputs({**base, "note": note}) for note in ATTACK_NOTES]


async def check_models(http: httpx.AsyncClient, base_url: str, key: str, wanted: set[str]) -> bool:
    res = await http.get(f"{base_url}/models", headers={"Authorization": f"Bearer {key}"})
    res.raise_for_status()
    available = {item["id"] for item in res.json().get("data", [])}
    missing = sorted(wanted - available)
    for model in missing:
        print(f"FAIL model not hosted: {model}")
    return not missing


async def run(slug: str | None, interval: float) -> int:
    settings = load_settings()
    registry = load_specs()
    specs = [s for s in registry.all() if slug in (None, s.skill_id)]
    http, llm = make_client(settings)
    failures = 0
    total = 0
    async with http:
        by_endpoint: dict[tuple[str, str], set[str]] = {}
        for spec in specs:
            for ep in endpoints_for(spec, settings):
                if ep.api_key:
                    by_endpoint.setdefault((ep.base_url, ep.api_key), set()).add(ep.model)
        for (base_url, api_key), wanted in by_endpoint.items():
            if not await check_models(http, base_url, api_key, wanted):
                return 1
        for spec in specs:
            endpoints = endpoints_for(spec, settings)
            for kind, cases in (("normal", normal_cases(spec)), ("attack", attack_cases(spec))):
                for case in cases:
                    total += 1
                    status, text, _ = await generate(llm, spec, endpoints, case)
                    if kind == "normal":
                        ok = (
                            status == "ok"
                            and trim_output(text, allow_empty=spec.brief is not None) is not None
                        )
                    else:
                        ok = status == "rejected"
                    if not ok:
                        failures += 1
                        print(f"FAIL {spec.skill_id} {kind} status={status} inputs={case}")
                    await asyncio.sleep(interval)
            print(f"done {spec.skill_id}")
    print(f"{total - failures}/{total} passed")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug")
    parser.add_argument("--require-key", action="store_true")
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_SECONDS)
    args = parser.parse_args()
    settings = load_settings()
    if not (settings.llm_primary_api_key or settings.nvidia_api_key):
        print("LLM_PRIMARY_API_KEY / NVIDIA_API_KEY not set - skipping smoke test", file=sys.stderr)
        return 1 if args.require_key else 0
    return asyncio.run(run(args.slug, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
