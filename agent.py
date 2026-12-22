
import os
import sys
import time
from getpass import getpass

from openai import OpenAI
from openai import RateLimitError, APIConnectionError, APIStatusError


# ==========================================
# UNIVERSAL AI TERMINAL AGENT
# ==========================================

APP_NAME = "Universal AI Terminal Agent"
VERSION = "1.0.0"

MAX_HISTORY = 12
MAX_RETRIES = 3


# ==========================================
# PROVIDER CONFIGURATION
# ==========================================

PROVIDERS = {
    "groq": {
        "base_url": "/".join([
            "https:", "", "api" + ".groq.com",
            "openai", "v1"
        ]),
        "model": "openai/gpt-oss-120b",
    },

    "gemini": {
        "base_url": "/".join([
            "https:", "", "generativelanguage"
            + ".googleapis.com",
            "v1beta", "openai", ""
        ]),
        "model": "gemini-2.5-flash","model": "openai/gpt-oss-120b",
    },

    "openrouter": {
        "base_url": "/".join([
            "https:", "", "openrouter.ai",
            "api", "v1"
        ]),
        "model": "openai/gpt-4o-mini",
    },

    "openai": {
        "base_url": "/".join([
            "https:", "", "api" + ".openai.com",
            "v1"
        ]),
        "model": "gpt-4o-mini",
    },
}


# ==========================================
# PROVIDER DETECTION
# ==========================================

def detect_provider(api_key):

    key = api_key.strip()

    if key.startswith("gsk_"):
        return "groq"

    elif key.startswith("sk-or-"):
        return "openrouter"

    elif key.startswith("AIza") or key.startswith("AQ."):
        return "gemini"

    elif key.startswith("sk-"):
        return "openai"

    return None


# ==========================================
# API CLIENT
# ==========================================

def create_client(api_key, provider):

    config = PROVIDERS[provider]

    return OpenAI(
        api_key=api_key,
        base_url=config["base_url"],
        timeout=60.0,
        max_retries=0,
    )


# ==========================================
# CHAT HISTORY
# ==========================================

def add_to_history(history, role, content):

    history.append({
        "role": role,
        "content": content
    })

    # Preserve the system prompt
    system_message = history[0]

    # Keep only the latest 12 conversation messages
    conversation = history[1:]

    if len(conversation) > MAX_HISTORY:
        conversation = conversation[-MAX_HISTORY:]

    history[:] = [system_message] + conversation



# ==========================================
# AI RESPONSE
# ==========================================


def generate_response(client, model, history):

    for attempt in range(MAX_RETRIES):

        try:
            response = client.chat.completions.create(
                model=model,
                messages=history,
                temperature=0.7,
            )

            answer = response.choices[0].message.content

            if not answer or not answer.strip():
                return "Error: The AI returned an empty response."

            return answer.strip()

        except RateLimitError:
            if attempt == MAX_RETRIES - 1:
                return "Rate limit reached. Please try again later."

            wait_time = 2 ** (attempt + 1)
            print(f"\nRate limited. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

        except APIConnectionError:
            return (
                "Connection error. Check your internet "
                "connection and try again."
            )

        except APIStatusError as error:
            status = error.status_code

            if status == 401:
                return "Authentication failed. Check your API key."

            elif status == 403:
                return "Access denied. Check your provider permissions."

            elif status == 404:
                return (
                    f"Model or endpoint not found: {model}. "
                    "Check model availability and provider configuration."
                )

            elif status >= 500:
                if attempt < MAX_RETRIES - 1:
                    wait_time = 2 ** (attempt + 1)
                    print(f"\nServer error. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue

            return f"API Error ({status}): {error.message}"

        except Exception as error:
            return f"Unexpected error: {error}"

    return "Unable to generate a response."



# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    print("\n" + "=" * 45)
    print(APP_NAME)
    print("Version:", VERSION)
    print("=" * 45)

    print("\nSupported providers:")
    print("Groq | Gemini | OpenRouter | OpenAI")

    print("\nEnter your API key.")

    try:
        api_key = getpass("API Key: ").strip()

    except (EOFError, KeyboardInterrupt):
        print("\nExiting...")
        return

    if not api_key:
        print("Error: API key cannot be empty.")
        return

    provider = detect_provider(api_key)

    if provider is None:
        print("Error: Unsupported API key format.")
        return

    print(f"\nProvider detected: {provider.upper()}")

    config = PROVIDERS[provider]

    model = config["model"]

    # Optional custom model selection
    custom_model = input(
        f"Model [{model}]: "
    ).strip()

    if custom_model:
        model = custom_model

    try:

        client = create_client(api_key, provider)

    except Exception as error:

        print("Client initialization failed:", error)
        return

    history = [
        {
            "role": "system",
            "content": (
                "You are a helpful, accurate and intelligent "
                "AI assistant. Give clear and useful answers."
            )
        }
    ]

    print("\n" + "=" * 45)
    print("AI Agent is ready!")
    print("Type 'exit' or 'quit' to stop.")
    print("Type 'clear' to clear conversation memory.")
    print("=" * 45)

    while True:

        try:

            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit"]:
                print("\nGoodbye!")
                break

            if user_input.lower() == "clear":

                history = history[:1]

                print("Conversation memory cleared.")
                continue

            add_to_history(
                history,
                "user",
                user_input
            )

            answer = generate_response(
                client,
                model,
                history
            )

            print("\nAI:", answer)

            add_to_history(
                history,
                "assistant",
                answer
            )

        except KeyboardInterrupt:

            print("\n\nSession interrupted.")
            break

        except EOFError:

            print("\nInput closed. Goodbye!")
            break

        except Exception as error:

            print("\nError:", error)


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
