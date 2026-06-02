from __future__ import annotations
import anthropic
from .models import Session

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


_SYSTEM = """\
You are an expert personal trainer specialising in HIIT and functional fitness.
When given a workout description, generate a well-structured HIIT session plan.
Consider:
- Available equipment (assume bodyweight if none mentioned)
- Work/rest ratios (default 60s work / 30s rest unless specified)
- Exercise variety and muscle balance
- Total session duration targets
- Focus area ratios (upper_body, core, legs, full_body)

Always use the create_session tool — never respond with plain text."""

_TOOL: dict = {
    "name": "create_session",
    "description": "Returns a fully structured HIIT workout session.",
    "input_schema": {
        "type": "object",
        "required": ["name", "description", "blocks"],
        "properties": {
            "name": {"type": "string"},
            "description": {"type": "string"},
            "blocks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "focus", "rounds", "movements"],
                    "properties": {
                        "name": {"type": "string"},
                        "focus": {
                            "type": "string",
                            "enum": ["upper_body", "core", "legs", "full_body"],
                        },
                        "rounds": {"type": "integer", "minimum": 1, "maximum": 6},
                        "movements": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["name", "description", "work_seconds", "rest_seconds"],
                                "properties": {
                                    "name": {"type": "string"},
                                    "description": {"type": "string"},
                                    "work_seconds": {
                                        "type": "integer",
                                        "minimum": 20,
                                        "maximum": 120,
                                    },
                                    "rest_seconds": {
                                        "type": "integer",
                                        "minimum": 10,
                                        "maximum": 60,
                                    },
                                },
                            },
                        },
                    },
                },
            },
        },
    },
}


def parse_workout(description: str) -> Session:
    client = _get_client()
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=[
            {
                "type": "text",
                "text": _SYSTEM,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": description}],
        tools=[{**_TOOL, "cache_control": {"type": "ephemeral"}}],
        tool_choice={"type": "tool", "name": "create_session"},
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == "create_session":
            return Session(**block.input)

    raise RuntimeError("LLM did not return a structured session")
