"""Agent run lifecycle and execution through the central AI gateway.

State machine::

    awaiting_approval --approve--> pending --execute--> running --> succeeded | failed
    awaiting_approval | pending | running --cancel--> cancelled

``execute_run`` calls ``ai.services.agent_executor.AgentExecutor`` (the same
validated boundary used by the AI app). Nothing is simulated: if no AI provider is
configured for the user the run is marked ``failed`` with the provider error.
"""
import json
import re
import time

from django.db import transaction
from django.utils import timezone

from agents.models import Agent, AgentExecution, AgentRun
from agents.services.agent_service import get_active_configuration


class AgentRunError(Exception):
    """Raised for an operation that is not allowed in the run's current state."""


def _default_executor(user):
    from ai.services.agent_executor import AgentExecutor

    return AgentExecutor(user=user)


def create_run(*, user, agent, goal, input_data=None):
    if agent.user_id != user.pk:
        raise AgentRunError("Agent not found.")
    if agent.status != Agent.STATUS_ACTIVE:
        raise AgentRunError("Only active agents can start runs.")
    status = AgentRun.STATUS_AWAITING_APPROVAL if agent.requires_approval else AgentRun.STATUS_PENDING
    return AgentRun.objects.create(
        user=user,
        agent=agent,
        configuration=get_active_configuration(agent),
        goal=goal,
        input_data=input_data or {},
        status=status,
        approved_at=None if agent.requires_approval else timezone.now(),
    )


@transaction.atomic
def _locked(run):
    return AgentRun.objects.select_for_update().get(pk=run.pk)


def approve_run(run):
    with transaction.atomic():
        run = _locked(run)
        if run.status != AgentRun.STATUS_AWAITING_APPROVAL:
            raise AgentRunError("Only runs awaiting approval can be approved.")
        run.status = AgentRun.STATUS_PENDING
        run.approved_at = timezone.now()
        run.save(update_fields=["status", "approved_at"])
    return run


def cancel_run(run):
    with transaction.atomic():
        run = _locked(run)
        if run.status in AgentRun.TERMINAL_STATUSES:
            raise AgentRunError("A finished run cannot be cancelled.")
        run.status = AgentRun.STATUS_CANCELLED
        run.finished_at = timezone.now()
        run.save(update_fields=["status", "finished_at"])
    return run


def _build_messages(run):
    messages = []
    prompt = (run.agent.system_prompt or "").strip()
    if prompt:
        messages.append({"role": "system", "content": prompt})
    content = run.goal.strip()
    if run.input_data:
        content += "\n\nContext (JSON): %s" % run.input_data
    messages.append({"role": "user", "content": content})
    return messages




def _parse_tool_plan(content):
    """Parse a strict JSON tool plan; prose and malformed plans fail closed."""
    raw = str(content or "").strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", raw, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        raw = fenced.group(1).strip()
    try:
        plan = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError("Agent returned an invalid tool plan.") from exc
    if not isinstance(plan, dict) or not isinstance(plan.get("tool_calls"), list):
        raise ValueError("Agent tool plan must contain a tool_calls list.")
    return plan["tool_calls"]


def _execute_configured_tools(*, run, executor, messages, configuration):
    """Plan and execute only configured, deterministic in-process tools."""
    from agents.services.tool_registry import TOOLS, execute_tool

    configured = list(configuration.tools or [])
    if not configured:
        return None, 1
    if int(configuration.max_steps) < 2:
        raise ValueError("Tool-enabled agents require at least 2 configured steps.")
    if any(name not in TOOLS for name in configured):
        raise ValueError("Agent configuration contains an unsupported tool.")

    descriptions = [
        {"name": name, "description": TOOLS[name]["description"],
         "parameters": TOOLS[name]["parameters"]}
        for name in configured
    ]
    planner_instruction = (
        "You are planning calls to a restricted set of deterministic tools. "
        "Return JSON only with this shape: {\"tool_calls\":[{\"name\":\"tool.name\",\"arguments\":{...}}]}. "
        "Use only the tools listed below. Do not invent tools. If no tool is needed, return an empty list.\n"
        + json.dumps(descriptions, ensure_ascii=False)
    )
    planning_messages = list(messages)
    planning_messages.insert(0, {"role": "system", "content": planner_instruction})
    plan_result = executor.execute(
        provider=None,
        messages=planning_messages,
        model=run.agent.model_name or None,
        temperature=configuration.temperature,
    )
    calls = _parse_tool_plan(plan_result.get("content"))
    max_tool_calls = max(0, min(99, int(configuration.max_steps) - 1))
    if len(calls) > max_tool_calls:
        raise ValueError("Agent tool plan exceeds the configured max_steps limit.")

    tool_results = []
    step_index = 1
    for call in calls:
        if not isinstance(call, dict):
            raise ValueError("Each tool call must be an object.")
        name = call.get("name")
        arguments = call.get("arguments", {})
        if name not in configured or name not in TOOLS:
            raise ValueError("Agent requested a tool that is not enabled in its configuration.")
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object.")
        started = time.monotonic()
        try:
            output = execute_tool(name, arguments)
            status_value, error_value = AgentExecution.STATUS_SUCCEEDED, ""
        except Exception as exc:
            output = {}
            status_value = AgentExecution.STATUS_FAILED
            error_value = str(exc)[:1000]
            AgentExecution.objects.create(
                run=run, step_index=step_index, action=f"tool:{name}",
                status=status_value, input_data={"arguments": arguments},
                output_data=output, error=error_value,
                duration_ms=max(0, int((time.monotonic() - started) * 1000)),
            )
            try:
                exc.agent_step_index = step_index + 1
            except Exception:
                pass
            raise
        AgentExecution.objects.create(
            run=run, step_index=step_index, action=f"tool:{name}",
            status=status_value, input_data={"arguments": arguments},
            output_data=output,
            duration_ms=max(0, int((time.monotonic() - started) * 1000)),
        )
        tool_results.append({"name": name, "result": output})
        step_index += 1

    final_messages = list(messages)
    final_messages.append({
        "role": "assistant",
        "content": "Tool calls were planned and executed by the application.",
    })
    final_messages.append({
        "role": "user",
        "content": "Tool results (JSON): " + json.dumps(tool_results, ensure_ascii=False),
    })
    return (executor.execute(
        provider=None,
        messages=final_messages,
        model=run.agent.model_name or None,
        temperature=configuration.temperature,
    ), step_index)


def execute_run(run, executor=None):
    """Execute a pending run once and persist the outcome and its step record."""
    with transaction.atomic():
        run = _locked(run)
        if run.status != AgentRun.STATUS_PENDING:
            raise AgentRunError("Only approved, pending runs can be executed.")
        run.status = AgentRun.STATUS_RUNNING
        run.started_at = timezone.now()
        run.save(update_fields=["status", "started_at"])

    configuration = run.configuration
    executor = executor or _default_executor(run.user)
    messages = _build_messages(run)
    step_input = {"messages": len(messages), "model": run.agent.model_name or None}
    began = time.monotonic()
    step_index = 1
    try:
        if configuration and configuration.tools:
            result, step_index = _execute_configured_tools(
                run=run, executor=executor, messages=messages, configuration=configuration
            )
        else:
            result = executor.execute(
                provider=None,
                messages=messages,
                model=run.agent.model_name or None,
                temperature=configuration.temperature if configuration else None,
            )
            step_index = 1
        output = {"content": str(result.get("content", "")), "provider": result.get("provider"),
                  "model": result.get("model")}
        step_status, error = AgentExecution.STATUS_SUCCEEDED, ""
    except Exception as exc:  # AIError, ValueError or provider failure: report, never fake success
        step_index = getattr(exc, "agent_step_index", step_index)
        output, step_status = {}, AgentExecution.STATUS_FAILED
        error = "%s: %s" % (getattr(exc, "category", type(exc).__name__), exc)
    duration = int((time.monotonic() - began) * 1000)

    with transaction.atomic():
        run = _locked(run)
        AgentExecution.objects.create(
            run=run, step_index=step_index, action="llm_completion", status=step_status,
            input_data=step_input, output_data=output, error=error, duration_ms=duration,
        )
        if run.status == AgentRun.STATUS_CANCELLED:  # cancelled while the provider was busy
            return run
        run.finished_at = timezone.now()
        if step_status == AgentExecution.STATUS_SUCCEEDED:
            run.status, run.result = AgentRun.STATUS_SUCCEEDED, output
        else:
            run.status, run.error = AgentRun.STATUS_FAILED, error
        run.save(update_fields=["status", "result", "error", "finished_at"])
    return run
