# alkok-ai

알콕(`alkok.dobbymin.cloud`) 스킬 상세 페이지의 **맞춤 프롬프트 생성기**를 담당하는 경량 AI BFF 서비스(`https://ai.dobbymin.cloud`)입니다.

## 기술 스택

- **Runtime:** Python 3.12+ / `uv`
- **Web / Streaming:** FastAPI + `httpx` (Async SSE)
- **Storage:** SQLite (WAL 모드, 정규화 SHA-256 해시 캐시 및 요청 로그)
- **Upstream LLM:** NVIDIA NIM OpenAI 호환 API (2단계 모델 폴백 + 1-Pass 16바이트 가드레일)

## 설계 문서

- 중앙 아키텍처 설계서: `wiki/workspace/project/alkok/docs/skill-prompt-architecture-plan.md`
