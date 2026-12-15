import hashlib
import json
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

DEFAULT_SPECS_DIR = Path(__file__).resolve().parents[2] / "specs"

_WHITESPACE = re.compile(r"\s+")


class InvalidInputError(ValueError):
    """방문자 입력이 스펙(필드·옵션·길이)을 위반했을 때 발생."""


class _CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class ModelConfig(_CamelModel):
    primary: str | None = None
    fallback: str | None = None
    temperature: float = 0.2
    max_tokens: int = 300


class FieldSpec(_CamelModel):
    key: str
    label: str
    type: Literal["select", "text", "textarea"]
    required: bool = False
    default: str | None = None
    options: list[str] | None = None
    max_length: int | None = None
    placeholder: str | None = None


# agent 는 호출 접두부만 고른다. LLM 에는 조건으로 보내지 않는다(캐시 키에는 포함).
AGENT_KEY = "agent"
AGENT_FIELD = FieldSpec(
    key=AGENT_KEY,
    label="사용 환경",
    type="select",
    required=True,
    default="Claude Code",
    options=["Claude Code", "Codex", "Antigravity", "ChatGPT", "Claude", "Gemini"],
)
# 슬래시·$ 문법이 없는 채팅 앱(ChatGPT·Claude·Gemini)은 스킬 이름을 자연어로 언급한다.
_COMMAND_PREFIXES = {"Claude Code": "/", "Antigravity": "/", "Codex": "$"}


class Preset(_CamelModel):
    label: str
    inputs: dict[str, str]


class FewShot(_CamelModel):
    input: str
    output: str


class BriefSection(_CamelModel):
    role: str
    steps: list[str]
    output: str
    materials: str


class Brief(_CamelModel):
    """SKILL.md 수기 요약. 있으면 호출형 대신 채팅 AI용 자립형 프롬프트를 조립한다."""

    key_field: str | None = None  # 섹션을 고르는 select 필드. 섹션이 하나면 생략
    sections: dict[str, BriefSection]
    source_sha: str


class SkillSpec(_CamelModel):
    skill_id: str
    version: str
    title: str
    description: str
    skill_slug: str
    skill_kind: Literal["SKILL", "PLUGIN", "MCP", "GUIDE"]
    tool_name: str | None = None  # MCP 호출 문구의 도구명. 없으면 title
    model: ModelConfig = Field(default_factory=ModelConfig)
    fields: list[FieldSpec]
    presets: list[Preset] = Field(default_factory=list)
    system_prompt: str
    few_shots: list[FewShot] = Field(default_factory=list)
    brief: Brief | None = None

    @model_validator(mode="after")
    def _check_brief(self) -> "SkillSpec":
        if self.brief is None:
            return self
        key = self.brief.key_field
        if key is None:
            if len(self.brief.sections) != 1:
                raise ValueError("brief.keyField 가 없으면 섹션은 하나여야 합니다.")
            return self
        field = next((f for f in self.fields if f.key == key and f.type == "select"), None)
        if field is None:
            raise ValueError(f"brief.keyField 에 해당하는 select 필드가 없습니다: {key}")
        missing = [o for o in field.options or [] if o not in self.brief.sections]
        if missing:
            raise ValueError(f"brief 섹션 누락: {', '.join(missing)}")
        return self

    def _section(self, normalized: dict[str, str]) -> BriefSection:
        assert self.brief is not None
        key = self.brief.key_field
        sections = self.brief.sections
        return sections[normalized[key]] if key else next(iter(sections.values()))

    def public_dict(self) -> dict[str, Any]:
        """클라이언트에 노출 가능한 필드만 반환한다. systemPrompt/fewShots/model 은 제외."""
        return self.model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True,
            include={"skill_id", "version", "title", "description", "fields", "presets"},
        )

    def normalize_inputs(self, raw: dict[str, Any]) -> dict[str, str]:
        known = {field.key for field in self.fields}
        unknown = sorted(set(raw) - known)
        if unknown:
            raise InvalidInputError(f"알 수 없는 입력 필드: {', '.join(unknown)}")

        normalized: dict[str, str] = {}
        for field in self.fields:
            raw_value = raw.get(field.key)
            value = _clean_multiline(raw_value) if field.type == "textarea" else _clean(raw_value)
            if not value and field.default is not None:
                value = field.default
            if not value:
                if field.required:
                    raise InvalidInputError(f"필수 입력 누락: {field.key}")
                continue
            if field.type == "select" and value not in (field.options or []):
                raise InvalidInputError(f"허용되지 않은 옵션: {field.key}")
            if field.max_length is not None and len(value) > field.max_length:
                raise InvalidInputError(f"입력 길이 초과: {field.key} (최대 {field.max_length}자)")
            normalized[field.key] = value
        return dict(sorted(normalized.items()))

    def invocation_prefix(self, normalized: dict[str, str]) -> str:
        if self.brief is not None:
            # 채팅 AI용: 호출 접두부 대신 역할 문장을 앞에 둔다.
            return self._section(normalized).role + " "
        if self.skill_kind == "MCP":
            return f"{self.tool_name or self.title} MCP(커넥터)를 사용해서 "
        symbol = _COMMAND_PREFIXES.get(normalized[AGENT_KEY])
        if symbol:
            return f"{symbol}{self.skill_slug} "
        return f"{self.skill_slug} 스킬을 사용해서 "

    def build_messages(self, normalized: dict[str, str]) -> list[dict[str, str]]:
        """고정 프리픽스(system + fewShots) 뒤에, 방문자 입력을 <user_data> 안에 격리해 붙인다."""
        messages = [{"role": "system", "content": self.system_prompt}]
        for shot in self.few_shots:
            # 실제 입력과 같은 모양이어야 모델이 예시를 베끼지 않고 입력을 읽는다.
            messages.append({"role": "user", "content": _wrap(shot.input)})
            messages.append({"role": "assistant", "content": shot.output})
        pairs = [
            f"{field.key}={_strip_angle(normalized[field.key])}"
            for field in self.fields
            if field.key in normalized and field.key != AGENT_KEY
        ]
        messages.append({"role": "user", "content": _wrap(" | ".join(pairs))})
        return messages

    def with_conditions(self, body: str, normalized: dict[str, str]) -> str:
        """요청 문장만 남기고 조건 목록은 입력값으로 서버가 만든다(누락·지어낸 줄 방지)."""
        # brief 스펙의 작업(keyField)은 요청 문장에 담기므로 조건 목록에서 뺀다.
        skip = self.brief.key_field if self.brief else None
        lines = [
            f"- {field.label}:\n{normalized[field.key]}"
            if "\n" in normalized[field.key]
            else f"- {field.label}: {normalized[field.key]}"
            for field in self.fields
            if field.key in normalized and field.key not in (AGENT_KEY, skip)
        ]
        request = body.split("\n", 1)[0]
        if self.brief is None:
            return "\n".join([request, "조건:", *lines])
        section = self._section(normalized)
        steps = [f"{i}. {step}" for i, step in enumerate(section.steps, 1)]
        # 옵션값의 가운뎃점(배포·마이그레이션)을 모델이 그대로 옮겨 적는다.
        # 한 글자 묶음(신·구조문대비표, 시·도)과 영문·점 기술 토큰(GEO·llms.txt)은 남긴다.
        request = _replace_middle_dot(request)
        blocks = [request, "\n".join(["수행 절차:", *steps])]
        if lines:
            blocks.append("\n".join(["조건:", *lines]))
        blocks += [f"출력 형식: {section.output}", section.materials]
        return "\n\n".join(blocks)

    def cache_key(self, normalized: dict[str, str]) -> str:
        payload = json.dumps(normalized, ensure_ascii=False, sort_keys=True)
        raw = f"{self.skill_id}:{self.version}:{payload}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


_MIDDLE_DOT_TOKEN = re.compile(r"[^\s·]+(?:·[^\s·]+)+")
_TECH_START = re.compile(r"^[A-Za-z0-9]")


def _replace_middle_dot(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        parts = match.group(0).split("·")
        out = [parts[0]]
        for prev, curr in zip(parts[:-1], parts[1:], strict=True):
            keep_dot = (
                len(prev) < 2
                or len(curr) < 2
                or "." in prev
                or "." in curr
                or (_TECH_START.match(prev) is not None and _TECH_START.match(curr) is not None)
            )
            out.append(("·" if keep_dot else " 및 ") + curr)
        return "".join(out)

    return _MIDDLE_DOT_TOKEN.sub(repl, text)


def _wrap(data: str) -> str:
    return "<user_data>\n" + data + "\n</user_data>"


def _strip_angle(value: str) -> str:
    return value.replace("<", "").replace(">", "")


def _clean(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise InvalidInputError("입력 값은 문자열이어야 합니다.")
    return _WHITESPACE.sub(" ", value).strip()


def _clean_multiline(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise InvalidInputError("입력 값은 문자열이어야 합니다.")
    lines = [line.rstrip() for line in value.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    text = "\n".join(lines).strip()
    return re.sub(r"\n{3,}", "\n\n", text)


class SpecRegistry:
    def __init__(self, specs: dict[str, SkillSpec]) -> None:
        self._specs = specs

    @classmethod
    def load(cls, specs_dir: Path = DEFAULT_SPECS_DIR) -> "SpecRegistry":
        specs: dict[str, SkillSpec] = {}
        if specs_dir.is_dir():
            for path in sorted(specs_dir.glob("*.json")):
                spec = SkillSpec.model_validate_json(path.read_text(encoding="utf-8"))
                specs[spec.skill_id] = spec
        return cls(specs)

    def get(self, slug: str) -> SkillSpec | None:
        return self._specs.get(slug)

    def all(self) -> list[SkillSpec]:
        return list(self._specs.values())

    def __len__(self) -> int:
        return len(self._specs)
