"""Tests for ai_client — OpenAI client creation, chat, and async wrapper."""
import os
import pytest
from unittest.mock import patch, MagicMock


class TestGetClient:
    def test_no_api_key_returns_none(self):
        with patch.dict(os.environ, {"DASHSCOPE_API_KEY": ""}, clear=True):
            from app.services.ai_client import get_client, _client
            import app.services.ai_client as mod
            mod._client = None  # Reset cached client
            client = get_client()
            assert client is None

    def test_with_api_key_creates_client(self):
        with patch.dict(os.environ, {"DASHSCOPE_API_KEY": "test-key-123"}, clear=True):
            from app.services.ai_client import get_client, _client
            import app.services.ai_client as mod
            mod._client = None
            client = get_client()
            assert client is not None


class TestChat:
    def test_no_client_returns_none(self):
        with patch("app.services.ai_client.get_client", return_value=None):
            from app.services.ai_client import chat
            result = chat("test prompt")
            assert result is None

    def test_successful_chat(self):
        mock_client = MagicMock()
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = "AI response"
        mock_client.chat.completions.create.return_value = mock_completion

        with patch("app.services.ai_client.get_client", return_value=mock_client):
            from app.services.ai_client import chat
            result = chat("test prompt", system="You are helpful")
            assert result == "AI response"

    def test_chat_exception_returns_none(self):
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("API error")

        with patch("app.services.ai_client.get_client", return_value=mock_client):
            from app.services.ai_client import chat
            result = chat("test")
            assert result is None


class TestAskAI:
    @pytest.mark.anyio
    async def test_ask_ai_delegates_to_chat(self):
        with patch("app.services.ai_client.chat", return_value="async response"):
            from app.services.ai_client import ask_ai
            result = await ask_ai("test")
            assert result == "async response"
