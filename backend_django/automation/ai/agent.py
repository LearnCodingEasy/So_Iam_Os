"""AI planning adapter for Automation.

Automation owns workflow execution. AI is used only to propose a validated plan,
and every provider request must pass through the central AI Gateway.
"""
import json
from typing import List
from pydantic import BaseModel


class Action(BaseModel):
    action: str
    value: str | None = None


class AgentResponse(BaseModel):
    actions: List[Action]


SYSTEM_PROMPT = """You are the SO_IAM_OS automation planning layer. Convert user instructions into a JSON object with an 'actions' array. Only choose actions that the existing automation engine can validate. Never execute actions. Supported examples: open_program, hotkey, type_text, press, delay, notification, http, condition. If an action would require shell, filesystem, network, database or credentials, mark it as requiring permission instead of bypassing the permission system."""


def parse_prompt(prompt: str, user=None):
    """Generate an automation plan through AIService; anonymous bypass is forbidden."""
    if user is None or not getattr(user, "is_authenticated", False):
        raise ValueError("An authenticated user is required for AI automation planning.")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("A non-empty automation prompt is required.")

    from ai.services import AIService

    result = AIService(user).chat(
        prompt.strip(),
        system_prompt=SYSTEM_PROMPT + "\nReturn JSON only.",
        task_type="workflow_plan",
        metadata={"source_app": "automation", "source_action": "workflow_plan"},
    )
    raw = result["assistant_message"].content
    data = json.loads(raw)
    return AgentResponse(**data).model_dump()
