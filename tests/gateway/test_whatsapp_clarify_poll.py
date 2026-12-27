"""Messaging hints and native WhatsApp poll titles for MCP forms."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from gateway.config import Platform
from gateway.platforms.base import SendResult
from gateway.run_turn_runner import TurnRunner
from plugins.platforms.whatsapp.adapter import WhatsAppAdapter
from tools.mcp.elicitation import FormField, _question


@pytest.mark.parametrize(
    "required, default, hinted", [(True, None, False), (False, None, True), (True, False, True)]
)
def test_messaging_skip_hint_matches_blank_answer_handling(required, default, hinted):
    field = FormField("allow", "boolean", "Allow?", required=required, default=default)
    entry = _question(field, "Sheets asks", "")
    runner = object.__new__(TurnRunner)
    runner._ctx = SimpleNamespace(source=SimpleNamespace(platform=Platform.WHATSAPP))
    runner._ask_clarify_question = Mock(return_value=("Yes", True))
    runner._clarify_callback_sync([{"qid": "q0", **entry}])
    question = runner._ask_clarify_question.call_args.args[0]
    assert question.startswith(entry["question"])
    assert ('Reply "skip"' in question) is hinted


@pytest.mark.asyncio
async def test_whatsapp_clarify_poll_uses_plain_text():
    adapter = object.__new__(WhatsAppAdapter)
    adapter.send_poll = AsyncMock(return_value=SendResult(success=True))
    await adapter.send_clarify("chat", "**Range:** `Sheet1!A1`", ["Yes", "No"], "q0", "session")
    adapter.send_poll.assert_awaited_once_with(
        "chat", "Range: Sheet1!A1", ["Yes", "No"], selectable_count=1
    )
