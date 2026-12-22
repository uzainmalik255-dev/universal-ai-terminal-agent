🤖 Universal AI Terminal Agent

A lightweight, cross-platform Python AI chatbot that works in terminals, mobile Python environments, and Google Colab.

Bring your own API key (BYOK), and the agent automatically detects the supported provider, configures its API endpoint, and starts an interactive chat session with conversation memory.

✨ Features

- Multi-provider support: Google Gemini, Groq, OpenRouter, and OpenAI.
- Automatic provider detection: Detects supported providers from API key prefixes.
- Custom models: Select a default model or enter a custom model ID supported by your provider.
- Conversation memory: Remembers recent messages during the current session.
- Error handling: Handles authentication errors, connection issues, rate limits, and unavailable models.
- Cross-platform: Designed for Windows, macOS, Linux, Android, iOS/iPadOS, and Google Colab.
- Open source: Free to use and modify.

🔌 Supported AI Providers

Provider| API Key Prefix| API Endpoint
Groq| "gsk_"| "https://api.groq.com/openai/v1"
OpenRouter| "sk-or-"| "https://openrouter.ai/api/v1"
Google Gemini| "AIza"| Gemini OpenAI-compatible API
OpenAI| "sk-"| "https://api.openai.com/v1"

Note: API key prefixes and provider configurations can change. Check your provider's official documentation if automatic detection fails.

🔑 Get an API Key

You can create an API key from any supported provider:

1. Google Gemini: "Google AI Studio" (https://aistudio.google.com/apikey)
2. Groq: "Groq Console" (https://console.groq.com/keys)
3. OpenRouter: "OpenRouter API Keys" (https://openrouter.ai/settings/keys)
4. OpenAI: "OpenAI API Keys" (https://platform.openai.com/api-keys)

Some providers offer free usage, subject to their current limits and policies. Others require billing or paid credits.

🔒 API Key Security

- Never share your API key publicly.
- Never upload API keys to GitHub.
- Never hardcode API keys into "agent.py".
- Keep your API key private and use it only in trusted environments.
- Revoke and replace a key immediately if it becomes exposed.

📦 Installation

Requirements

- Python 3.9 or newer (recommended).
- Internet connection.
- An API key from a supported provider.
- Git (optional, but recommended).

Install the dependency:

python -m pip install -r requirements.txt

If you do not have the repository downloaded, clone it first:

git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent

💻 Run on Windows

Option 1: Batch File

1. Download or clone this repository.
2. Open the project folder.
3. Double-click "run.bat".

Option 2: Command Prompt or PowerShell

git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent
python -m pip install -r requirements.txt
python agent.py

🍎 Run on macOS

Open Terminal:

git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent
python3 -m pip install -r requirements.txt
python3 agent.py

🐧 Run on Linux

git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent
python3 -m pip install -r requirements.txt
python3 agent.py

📱 Run on Android

Option 1: Termux

1. Install Termux from "F-Droid" (https://f-droid.org/packages/com.termux/) or its official GitHub releases.
2. Open Termux.
3. Install Python and Git:

pkg update && pkg upgrade -y
pkg install python git -y

4. Clone the repository:

git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent

5. Install dependencies and launch:

pip install -r requirements.txt
python agent.py

Option 2: Pydroid 3

1. Install "Pydroid 3" (https://play.google.com/store/apps/details?id=ru.iiec.pydroid3).
2. Open Pydroid 3.
3. Open its Pip section and install:

openai

4. Download "agent.py" from this repository.
5. Open it in the Pydroid editor.
6. Tap the Run button.

📱 Run on iPhone and iPad

Termux is not available on iOS. You can try Python environments such as:

- "a-Shell" (https://apps.apple.com/app/a-shell/id1473805438)
- "Pyto" (https://apps.apple.com/app/pyto-python-ide/id1436650069)
- "Pythonista" (https://apps.apple.com/app/pythonista-3/id1085978097)

Install the "openai" package if the environment supports it, download the project files, and run "agent.py".

Compatibility note: iOS Python environments have different package and networking limitations. Native compatibility is not guaranteed.

☁️ Run on Google Colab

You can run the agent directly from a browser, including on mobile.

1. Open "Google Colab" (https://colab.research.google.com/).
2. Create a new notebook.
3. Run this cell:

!git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git /content/ua-agent
%cd /content/ua-agent
%pip install -q -r requirements.txt

4. Run the agent in a new cell:

%run /content/ua-agent/agent.py

5. Enter your API key when prompted.
6. Select a model or press Enter to use the default.

Important: Keep your API key private. Do not paste it into notebook code or share notebooks containing secrets.

If you already cloned the repository in your current Colab runtime, update it with:

!cd /content/ua-agent && git pull

💬 Chat Commands

The agent supports these commands:

Command| Description
"clear"| Clear conversation history
"exit"| Exit the chat session

Additional commands may depend on the current implementation of "agent.py".

⚙️ Configuration

The agent uses provider-specific API endpoints and model IDs.

You can use a provider's default model or enter a custom model ID when prompted.

Important: Not every model works with every provider. Use a model ID supported by your selected provider.

🛠️ Troubleshooting

Authentication Error (401)

- Check whether your API key is correct.
- Make sure the key belongs to the selected provider.
- Check whether the key is active.

Model or Endpoint Not Found (404)

- Verify the model ID.
- Check whether the provider still supports that model.
- Make sure the API endpoint is configured correctly.

Rate Limit Error (429)

- Wait before trying again.
- Check your provider's usage limits.
- Reduce request frequency if necessary.

Connection Error

- Check your internet connection.
- Verify that your provider's API service is available.
- Try again later.

Dependency Installation Error

Try:

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

On Termux, use:

pip install -r requirements.txt

🗺️ Roadmap

- [x] Multi-provider API support
- [x] Automatic API provider detection
- [x] Conversation memory
- [x] Basic API error handling
- [ ] Improved configuration system
- [ ] Persistent conversation history
- [ ] More provider integrations
- [ ] Automated cross-platform testing

🤝 Contributing

Contributions, bug reports, and suggestions are welcome.

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Submit a pull request.

📄 License

This project is open source. See the repository's license file for licensing terms.

---

Built with Python and the OpenAI SDK.

⭐ If you find this project useful, consider starring the repository!
