# alkok-ai

알콕(`alkok.dobbymin.cloud`) 스킬 상세 페이지의 **맞춤 프롬프트 생성기**를 담당하는 경량 AI BFF 서비스(`https://ai.dobbymin.cloud`)입니다.

## 기술 스택

- **Runtime:** Python 3.12+ / `uv`
- **Web / Streaming:** FastAPI + `httpx` (Async SSE)
- **Storage:** SQLite (WAL 모드, 정규화 SHA-256 해시 캐시 및 요청 로그)
- **Upstream LLM:** OpenAI 호환 추론 API (2단계 모델 폴백 + 1-Pass 16바이트 가드레일)

## 설계 문서

- 중앙 아키텍처 설계서: `wiki/workspace/project/alkok/docs/skill-prompt-architecture-plan.md`

## 스펙·운영 스크립트

```bash
uv run python -m scripts.compile_spec          # scripts/career_catalog.py → specs/*.json 생성 (--check: 일치 검증)
uv run python -m scripts.smoke_test            # /v1/models + 스펙당 정상 3·우회 3 검증 (NVIDIA_API_KEY 필요, 없으면 SKIP)
uv run python -m scripts.prewarm_cache         # 프리셋 조합 캐시 선적재 (35 RPM 이하 속도)
```

서버 실행: `uv run uvicorn app.main:create_app --factory --port 8000` (`.env` 필요, `.env.example` 참고)
