
import unittest
import io

from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

import httpx
from openai import APIConnectionError, APIStatusError, RateLimitError

import agent


# ==========================================
# API ERROR HELPER
# ==========================================

def make_api_error(error_class, status_code):
    request = httpx.Request("POST", "https://example.com")
    response = httpx.Response(status_code, request=request)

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
        self.assertEqual(agent.detect_provider("gsk_test"), "groq")

    def test_openrouter(self):
        self.assertEqual(
            agent.detect_provider("sk-or-test"), "openrouter"
        )

    def test_gemini(self):
        self.assertEqual(agent.detect_provider("AIza_test"), "gemini")

    def test_gemini_alternative_prefix(self):
        self.assertEqual(agent.detect_provider("AQ.test"), "gemini")

    def test_openai(self):
        self.assertEqual(agent.detect_provider("sk-test"), "openai")

    def test_whitespace(self):
        self.assertEqual(
            agent.detect_provider("  gsk_test  "), "groq"
        )

    def test_unknown_provider(self):
        self.assertIsNone(agent.detect_provider("invalid_key"))


# ==========================================
# PROVIDER CONFIGURATION TESTS
# ==========================================

class TestProviderConfiguration(unittest.TestCase):

    def test_gemini_model(self):
        self.assertEqual(
            agent.PROVIDERS["gemini"]["model"],
            "gemini-2.5-flash",
        )

    def test_all_providers_exist(self):
        expected = {"groq", "gemini", "openrouter", "openai"}
        self.assertEqual(set(agent.PROVIDERS.keys()), expected)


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

    def test_history_limit(self):
        history = [
            {"role": "system", "content": "System prompt"}
        ]

        for i in range(15):
            agent.add_to_history(history, "user", f"Message {i}")

        self.assertEqual(len(history), 13)
        self.assertEqual(history[0]["role"], "system")
        self.assertEqual(history[0]["content"], "System prompt")
        self.assertEqual(history[-1]["content"], "Message 14")
        self.assertEqual(history[1]["content"], "Message 3")


# ==========================================
# AI RESPONSE TESTS
# ==========================================

class TestGenerateResponse(unittest.TestCase):

    def setUp(self):
        self.client = MagicMock()
        self.history = [
            {"role": "system", "content": "You are helpful"}
        ]

    def test_successful_response(self):
        response = MagicMock()
        response.choices[0].message.content = "  Hello!  "

        self.client.chat.completions.create.return_value = response

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertEqual(result, "Hello!")

    def test_empty_response(self):
        response = MagicMock()
        response.choices[0].message.content = "   "

        self.client.chat.completions.create.return_value = response

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertEqual(
            result,
            "Error: The AI returned an empty response.",
        )

    def test_connection_error(self):
        request = httpx.Request("POST", "https://example.com")

        error = APIConnectionError(
            message="Connection failed",
            request=request,
        )

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertIn("Connection error", result)

    def test_authentication_error(self):
        error = make_api_error(APIStatusError, 401)

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertEqual(
            result,
            "Authentication failed. Check your API key.",
        )

    def test_access_denied(self):
        error = make_api_error(APIStatusError, 403)

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertIn("Access denied", result)

    def test_model_not_found(self):
        error = make_api_error(APIStatusError, 404)

        self.client.chat.completions.create.side_effect = error

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertIn("Model or endpoint not found", result)

    @patch("agent.time.sleep")
    def test_rate_limit_retries(self, mock_sleep):
        error = make_api_error(RateLimitError, 429)

        self.client.chat.completions.create.side_effect = [
            error, error, error
        ]

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertIn("Rate limit reached", result)

        self.assertEqual(
            self.client.chat.completions.create.call_count, 3
        )

        self.assertEqual(mock_sleep.call_count, 2)

    @patch("agent.time.sleep")
    def test_server_error_retries(self, mock_sleep):
        error = make_api_error(APIStatusError, 500)

        self.client.chat.completions.create.side_effect = [
            error, error, error
        ]

        result = agent.generate_response(
            self.client, "test-model", self.history
        )

        self.assertIn("API Error (500)", result)

        self.assertEqual(
            self.client.chat.completions.create.call_count, 3
        )

        self.assertEqual(mock_sleep.call_count, 2)


# ==========================================
# MAIN APPLICATION TESTS
# ==========================================

class TestMainApplication(unittest.TestCase):

    def test_empty_api_key(self):
        output = io.StringIO()

        with patch.object(agent, "getpass", return_value="   "):
            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "API key cannot be empty",
            output.getvalue(),
        )

    def test_unsupported_api_key(self):
        output = io.StringIO()

        with patch.object(agent, "getpass", return_value="invalid"):
            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Unsupported API key format",
            output.getvalue(),
        )

    def test_cancelled_api_key_input(self):
        output = io.StringIO()

        with patch.object(agent, "getpass", side_effect=EOFError):
            with redirect_stdout(output):
                agent.main()

        self.assertIn("Exiting", output.getvalue())

    def test_client_initialization_failure(self):
        output = io.StringIO()

        with patch.object(
            agent, "getpass", return_value="gsk_test"
        ), patch(
            "builtins.input", return_value=""
        ), patch.object(
            agent,
            "create_client",
            side_effect=RuntimeError("init failed"),
        ):
            with redirect_stdout(output):
                agent.main()

        self.assertIn(
            "Client initialization failed",
            output.getvalue(),
        )

    def test_exit_command(self):
        output = io.StringIO()
        client = MagicMock()

        with patch.object(
            agent, "getpass", return_value="gsk_test"
        ), patch(
            "builtins.input", side_effect=["", "exit"]
        ), patch.object(
            agent, "create_client", return_value=client
        ):
            with redirect_stdout(output):
                agent.main()

        self.assertIn("Goodbye!", output.getvalue())

    def test_clear_command(self):
    output = io.StringIO()
    client = MagicMock()
    captured_histories = []

    def fake_generate_response(client, model, history):
        captured_histories.append(
            [message.copy() for message in history]
        )
        return f"answer{len(captured_histories)}"

    with patch.object(agent, "getpass", return_value="gsk_test"), \
         patch("builtins.input", side_effect=[
             "", "first", "clear", "second", "exit"
         ]), \
         patch.object(agent, "create_client", return_value=client), \
         patch.object(
             agent,
             "generate_response",
             side_effect=fake_generate_response
         ):

        with redirect_stdout(output):
            agent.main()

    self.assertIn(
        "Conversation memory cleared",
        output.getvalue()
    )

    self.assertEqual(len(captured_histories), 2)

    second_history = captured_histories[1]

    self.assertEqual(len(second_history), 2)
    self.assertEqual(second_history[0]["role"], "system")
    self.assertEqual(second_history[1]["content"], "second")
    
    def test_custom_model_selection(self):
        client = MagicMock()

        with patch.object(
            agent, "getpass", return_value="gsk_test"
        ), patch(
            "builtins.input",
            side_effect=["custom-model", "hello", "exit"],
        ), patch.object(
            agent, "create_client", return_value=client
        ), patch.object(
            agent, "generate_response", return_value="Hello"
        ) as mock_response:

            agent.main()

        self.assertEqual(
            mock_response.call_args.args[1],
            "custom-model",
        )


# ==========================================
# TEST ENTRY POINT
# ==========================================

if __name__ == "__main__":
    unittest.main()
