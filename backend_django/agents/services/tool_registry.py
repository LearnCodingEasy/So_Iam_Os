"""Small allow-listed tool set for Agent runs.

These deterministic tools operate only on supplied in-memory values. They do
not access the filesystem, network, shell, database, or other user accounts.
"""
import json


class ToolInputError(ValueError):
    pass


def _text_arguments(arguments):
    if not isinstance(arguments, dict) or not isinstance(arguments.get("text"), str):
        raise ToolInputError("The tool requires a string 'text' argument.")
    if len(arguments["text"]) > 100_000:
        raise ToolInputError("Tool text input exceeds the 100000 character limit.")
    return arguments["text"]


def _word_count(arguments):
    text = _text_arguments(arguments)
    return {"word_count": len(text.split())}


def _character_count(arguments):
    text = _text_arguments(arguments)
    return {"character_count": len(text)}


def _json_validate(arguments):
    text = _text_arguments(arguments)
    try:
        parsed = json.loads(text)
    except (TypeError, ValueError):
        return {"valid": False}
    return {"valid": True, "type": type(parsed).__name__}


TOOLS = {
    "text.word_count": {
        "description": "Count whitespace-separated words in supplied text.",
        "parameters": {"text": "string"},
        "handler": _word_count,
    },
    "text.character_count": {
        "description": "Count characters in supplied text.",
        "parameters": {"text": "string"},
        "handler": _character_count,
    },
    "json.validate": {
        "description": "Check whether supplied text contains valid JSON.",
        "parameters": {"text": "string"},
        "handler": _json_validate,
    },
}


def list_tools():
    return [
        {"name": name, "description": item["description"], "parameters": item["parameters"]}
        for name, item in TOOLS.items()
    ]


def execute_tool(name, arguments):
    tool = TOOLS.get(name)
    if tool is None:
        raise ToolInputError("The requested tool is not registered.")
    return tool["handler"](arguments)
