from django.test import SimpleTestCase

from agents.services.tool_registry import ToolInputError, execute_tool, list_tools


class AgentToolRegistryTests(SimpleTestCase):
    def test_registry_exposes_only_deterministic_allowlisted_tools(self):
        names = {tool["name"] for tool in list_tools()}
        self.assertEqual(names, {"text.word_count", "text.character_count", "json.validate"})

    def test_word_and_character_count(self):
        self.assertEqual(execute_tool("text.word_count", {"text": "one two"}), {"word_count": 2})
        self.assertEqual(execute_tool("text.character_count", {"text": "abc"}), {"character_count": 3})

    def test_json_validation_reports_valid_and_invalid_values(self):
        self.assertTrue(execute_tool("json.validate", {"text": '{"ok":true}'})["valid"])
        self.assertFalse(execute_tool("json.validate", {"text": "not json"})["valid"])

    def test_unknown_tools_and_invalid_inputs_fail_closed(self):
        with self.assertRaises(ToolInputError):
            execute_tool("system.shell", {"command": "echo unsafe"})
        with self.assertRaises(ToolInputError):
            execute_tool("text.word_count", {"text": 123})
