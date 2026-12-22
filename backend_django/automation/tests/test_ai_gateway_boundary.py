from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase


class AutomationAIGatewayBoundaryTests(SimpleTestCase):
    def test_anonymous_automation_planning_is_rejected_before_provider_access(self):
        from automation.ai.agent import parse_prompt

        with self.assertRaises(ValueError):
            parse_prompt("Create a workflow", user=SimpleNamespace(is_authenticated=False))

    @patch("ai.services.AIService.chat")
    def test_authenticated_planning_uses_the_central_ai_service(self, chat):
        from automation.ai.agent import parse_prompt

        user = SimpleNamespace(is_authenticated=True)
        chat.return_value = {
            "assistant_message": SimpleNamespace(content='{"actions": [{"action": "delay", "value": "2"}]}')
        }
        result = parse_prompt("Wait two seconds", user=user)

        self.assertEqual(result["actions"][0]["action"], "delay")
        chat.assert_called_once()
        self.assertEqual(chat.call_args.kwargs["task_type"], "workflow_plan")
