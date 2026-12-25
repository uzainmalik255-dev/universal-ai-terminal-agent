
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

import httpx
from openai import APIConnectionError, APIStatusError, RateLimitError

import agent


def make_api_error(error_class, status_code):
    request = httpx.Request(
        "POST",
        "https://example.com",
    )
    response = httpx.Response(
        status_code,
        request=request,
    )

    return error_class(
        "Test API error",
        response=response,
        body={"error": "Test error"},
    )


# ==========================================
# PROVIDER DETECTION TESTS
# ==========================================

class TestProviderDetection(unittest.TestCase):

    def test_groq(self):
        self.assertEqual(
            agent.detect_provider("gsk_test"),
            "groq",
        )

    def test_openrouter(self):
        self.assertEqual(
            agent.detect_provider("sk-or-test"),
            "openrouter",
        )

    def test_gemini(self):
        self.assertEqual(
            agent.detect_provider("AIza_test"),
            "gemini",
        )

    def test_gemini_alternative_prefix(self):
        self.assertEqual(
            agent.detect_provider("AQ.test"),
            "gemini",
        )

    def test_openai(self):
        self.assertEqual(
            agent.detect_provider("sk-test"),
            "openai",
        )

    def test_whitespace(self):
        self.assertEqual(
            agent.detect_provider("  gsk_test  "),
            "groq",
        )

    def test_unknown_provider(self):
        self.assertIsNone(
            agent.detect_provider("invalid_key"),
        )

    def test_empty_key(self):
        self.assertIsNone(
            agent.detect_provider(""),
        )


# ==========================================
# PROVIDER CONFIGURATION TESTS
# ==========================================

class TestProviderConfiguration(unittest.TestCase):

    def test_all_providers_exist(self):
        expected = {
            "groq",
            "gemini",
            "openrouter",
            "openai",
        }

        self.assertEqual(
            set(agent.PROVIDERS.keys()),
            expected,
        )

    def test_groq_model(self):
        self.assertEqual(
            agent.PROVIDERS["groq"]["model"],
            "openai/gpt-oss-120b",
        )

    def test_gemini_model(self):
        self.assertEqual(
            agent.PROVIDERS["gemini"]["model"],
            "gemini-2.5-flash",
        )

    def test_openrouter_model(self):
        self.assertEqual(
            agent.PROVIDERS["openrouter"]["model"],
            "openai/gpt-4o-mini",
        )

    def test_openai_model(self):
        self.assertEqual(
            agent.PROVIDERS["openai"]["model"],
            "gpt-4o-mini",
        )


# ==========================================
# CLIENT CREATION TESTS
# ==========================================

class TestClientCreation(unittest.TestCase):

    @patch("agent.OpenAI")
    def test_create_client(self, mock_openai):
        agent.create_client("test_key", "groq")

        mock_openai.assert_called_once_with(
            api_key="test_key",
            base_url=agent.PROVIDERS["groq"]["base_url"],
            timeout=60.0,
            max_retries=0,
        )


# ==========================================
# CHAT HISTORY TESTS
# ==========================================

class TestChatHistory(unittest.TestCase):

    def setUp(self):
        self.history = [
            {
                "role": "system",
                "content": "System prompt",
            }
        ]

    def test_add_user_message(self):
        agent.add_to_history(
            self.history,
            "user",
            "Hello",
        )

        self.assertEqual(
            self.history[-1]["content"],
            "Hello",
        )

    def test_add_assistant_message(self):
        agent.add_to_history(
            self.history,
            "assistant",
            "Hi there",
        )

        self.assertEqual(
            self.history[-1]["role"],
            "assistant",
        )

    def test_history_limit(self):
        for i in range(15):
            agent.add_to_history(
                self.history,
                "user",
                f"Message {i}",
            )

        self.assertEqual(
            len(self.history),
            agent.MAX_HISTORY + 1,
        )

        self.assertEqual(
            self.history[0]["role"],
            "system",
        )

        self.assertEqual(
            self.history[0]["content"],
            "System prompt",
        )

        self.assertEqual(
            self.history[-1]["content"],
            "Message 14",
        )

        self.assertEqual(
            self.history[1]["content"],
            "Message 3",
        )


# ==========================================
# AI RESPONSE TESTS
# ==========================================

class TestGenerateResponse(unittest.TestCase):

    def setUp(self):
        self.client = MagicMock()

        self.history = [
            {
                "role": "system",
                "content": "You are helpful",
            }
        ]

    def test_successful_response(self):
        response = MagicMock()
        response.choices[0].message.content = "  Hello!  "

        self.client.chat.completions.create.return_value = response

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertEqual(result, "Hello!")

    def test_empty_response(self):
        response = MagicMock()
        response.choices[0].message.content = "   "

        self.client.chat.completions.create.return_value = response

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertEqual(
            result,
            "Error: The AI returned an empty response.",
        )

    def test_connection_error(self):
        request = httpx.Request(
            "POST",
            "https://example.com",
        )

        error = APIConnectionError(
            message="Connection failed",
            request=request,
        )

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertIn("Connection error", result)

    def test_authentication_error(self):
        error = make_api_error(
            APIStatusError,
            401,
        )

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertEqual(
            result,
            "Authentication failed. Check your API key.",
        )

    def test_access_denied(self):
        error = make_api_error(
            APIStatusError,
            403,
        )

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertIn("Access denied", result)

    def test_model_not_found(self):
        error = make_api_error(
            APIStatusError,
            404,
        )

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertIn(
            "Model or endpoint not found",
            result,
        )

    def test_rate_limit_retries(self):
        error = make_api_error(
            RateLimitError,
            429,
        )

        self.client.chat.completions.create.side_effect = [
            error,
            error,
            error,
        ]

        with patch("agent.time.sleep") as mock_sleep:
            result = agent.generate_response(
                self.client,
                "test-model",
                self.history,
            )

        self.assertIn("Rate limit reached", result)

        self.assertEqual(
            self.client.chat.completions.create.call_count,
            3,
        )

        self.assertEqual(
            mock_sleep.call_count,
            2,
        )

    def test_server_error_retries(self):
        error = make_api_error(
            APIStatusError,
            500,
        )

        self.client.chat.completions.create.side_effect = [
            error,
            error,
            error,
        ]

        with patch("agent.time.sleep") as mock_sleep:
            result = agent.generate_response(
                self.client,
                "test-model",
                self.history,
            )

        self.assertIn("API Error (500)", result)

        self.assertEqual(
            self.client.chat.completions.create.call_count,
            3,
        )

        self.assertEqual(
            mock_sleep.call_count,
            2,
        )

    def test_server_error_then_success(self):
        error = make_api_error(
            APIStatusError,
            500,
        )

        response = MagicMock()
        response.choices[0].message.content = "Recovered"

        self.client.chat.completions.create.side_effect = [
            error,
            response,
        ]

        with patch("agent.time.sleep"):
            result = agent.generate_response(
                self.client,
                "test-model",
                self.history,
            )

        self.assertEqual(result, "Recovered")

    def test_unexpected_error(self):
        self.client.chat.completions.create.side_effect = (
            RuntimeError("test failure")
        )

        result = agent.generate_response(
            self.client,
            "test-model",
            self.history,
        )

        self.assertIn(
            "Unexpected error",
            result,
        )


# ==========================================
# MAIN APPLICATION TESTS
# ==========================================

class TestMain(unittest.TestCase):

    def run_main(self, api_key, inputs):
        output = io.StringIO()

        with patch.object(
            agent,
            "getpass",
            return_value=api_key,
        ), patch(
            "builtins.input",
            side_effect=inputs,
        ):
            with redirect_stdout(output):
                agent.main()

        return output.getvalue()

    def test_empty_api_key(self):
        output = self.run_main(
            "",
            [],
        )

        self.assertIn(
            "API key cannot be empty",
            output,
        )

    def test_unsupported_api_key(self):
        output = self.run_main(
            "invalid_key",
            [],
        )

        self.assertIn(
            "Unsupported API key format",
            output,
        )

    def test_successful_start_and_exit(self):
        with patch.object(
            agent,
            "create_client",
            return_value=MagicMock(),
        ):
            output = self.run_main(
                "gsk_test",
                ["", "exit"],
            )

        self.assertIn(
            "Provider detected: GROQ",
            output,
        )

        self.assertIn(
            "AI Agent is ready!",
            output,
        )

        self.assertIn(
            "Goodbye!",
            output,
        )

    def test_custom_model(self):
        client = MagicMock()

        with patch.object(
            agent,
            "create_client",
            return_value=client,
        ), patch.object(
            agent,
            "generate_response",
            return_value="Test answer",
        ) as mock_generate:

            self.run_main(
                "gsk_test",
                ["custom-model", "hello", "exit"],
            )

        self.assertEqual(
            mock_generate.call_args[0][1],
            "custom-model",
        )

    def test_clear_command(self):
        output = io.StringIO()
        client = MagicMock()
        captured_histories = []

        def fake_generate_response(client, model, history):
            captured_histories.append(
                [message.copy() for message in history]
            )

            return f"answer{len(captured_histories)}"

        with patch.object(
            agent,
            "getpass",
            return_value="gsk_test",
        ), patch(
            "builtins.input",
            side_effect=[
                "",
                "first",
                "clear",
                "second",
                "exit",
            ],
        ), patch.object(
            agent,
            "create_client",
            return_value=client,
        ), patch.object(
            agent,
            "generate_response",
            side_effect=fake_generate_response,
        ):

            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Conversation memory cleared",
            output.getvalue(),
        )

        self.assertEqual(
            len(captured_histories),
            2,
        )

        second_history = captured_histories[1]

        self.assertEqual(
            len(second_history),
            2,
        )

        self.assertEqual(
            second_history[0]["role"],
            "system",
        )

        self.assertEqual(
            second_history[1]["content"],
            "second",
        )

    def test_client_initialization_failure(self):
        with patch.object(
            agent,
            "getpass",
            return_value="gsk_test",
        ), patch(
            "builtins.input",
            return_value="",
        ), patch.object(
            agent,
            "create_client",
            side_effect=RuntimeError("client failed"),
        ):

            output = io.StringIO()

            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Client initialization failed",
            output.getvalue(),
        )

    def test_eof_exits_application(self):
        with patch.object(
            agent,
            "getpass",
            return_value="gsk_test",
        ), patch(
            "builtins.input",
            side_effect=["", EOFError()],
        ), patch.object(
            agent,
            "create_client",
            return_value=MagicMock(),
        ):

            output = io.StringIO()

            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Input closed. Goodbye!",
            output.getvalue(),
        )

    def test_keyboard_interrupt_exits_application(self):
        with patch.object(
            agent,
            "getpass",
            return_value="gsk_test",
        ), patch(
            "builtins.input",
            side_effect=["", KeyboardInterrupt()],
        ), patch.object(
            agent,
            "create_client",
            return_value=MagicMock(),
        ):

            output = io.StringIO()

            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Session interrupted",
            output.getvalue(),
        )


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    unittest.main()
