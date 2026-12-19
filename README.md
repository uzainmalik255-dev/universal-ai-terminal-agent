# 🤖 Universal AI Terminal Agent

A lightweight, zero-config Python AI agent that runs in **any terminal or mobile environment**. Paste **any API key from any supported provider**, and the script automatically detects the service, configures the endpoint, and launches an interactive chat session with conversation memory.

## ✨ Key Features
- **Bring Your Own Key (BYOK):** Works with **Google Gemini**, **Groq**, **OpenRouter**, and **OpenAI**.
- **Any Model Support:** Use the auto-selected default model or type in any custom model ID (e.g., `gemini-2.5-pro`, `deepseek/deepseek-r1:free`, `llama-3.3-70b-versatile`).
- **Cross-Platform:** Runs on Windows, macOS, Linux, Android, iOS/iPadOS, and Google Colab.

---

## 🔑 Where to Get a Free API Key

You do not need a paid subscription to use this agent. Generate a free API key from any of these platforms:

1. **Google Gemini (Free Tier):** Get a key at [Google AI Studio](https://google.com) *(Starts with `AIza...` or `AQ.`)*
2. **Groq Cloud (Free & Ultra-Fast):** Get a key at [Groq Console](https://groq.com) *(Starts with `gsk_...`)*
3. **OpenRouter (100+ Free & Paid Models):** Get a key at [OpenRouter Keys](https://openrouter.ai) *(Starts with `sk-or-...`)*
4. **OpenAI (Pay-as-you-go):** Get a key at [OpenAI Platform](https://openai.com) *(Starts with `sk-...`)*

---

## 💻 How to Run on PC & Mac

### 1. Windows PC (Command Prompt / PowerShell / Batch)
**Option A: One-Click Batch File**
1. Download or clone this repository.
2. Double-click `run.bat`.

**Option B: Windows Terminal**
```cmd
git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent
pip install -r requirements.txt
python agent.py
```

### 2. Mac Terminal & Linux
Open the built-in **Terminal** app and run:
```bash
git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
cd universal-ai-terminal-agent
python3 -m pip install -r requirements.txt
python3 agent.py
```

---

## 📱 How to Run on Mobile (Android & iPhone)

### 1. Android (Termux)
1. Install **Termux** (from F-Droid or GitHub Releases).
2. Update packages and install Python + Git:
   ```bash
   pkg update && pkg upgrade -y
   pkg install python git -y
   ```
3. Clone and run the agent:
   ```bash
   git clone https://github.com/uzainmalik255-dev/universal-ai-terminal-agent.git
   cd universal-ai-terminal-agent
   pip install -r requirements.txt
   python agent.py
   ```

### 2. Android (Without Termux — Pydroid 3)
1. Download **Pydroid 3** from the Google Play Store.
2. Open the left menu → **Pip** → install `openai`.
3. Copy the code from `agent.py`, paste it into the Pydroid 3 editor, and tap the yellow **Play** button.

### 3. iPhone & iPad (Termux Alternatives: a-Shell or iSH)
Since Termux is not available on iOS, use **a-Shell** (recommended, free on the App Store) or **iSH Shell**:
1. Download **a-Shell** from the Apple App Store.
2. Open the app and install the required library and script:
   ```bash
   pip install openai
   curl -O https://githubusercontent.com
   python3 agent.py
   ```
*(Alternative iOS apps: **Pyto** or **Pythonista** also run `agent.py` natively).*

---

## ☁️ How to Run in Google Colab (Any Browser)

Run this directly in your phone or PC web browser without installing anything:
1. Open [Google Colab](https://google.com) and start a **New Notebook**.
2. Paste and run this single cell:
   ```python
   !pip install -q openai
   !wget -q https://githubusercontent.com
   %run agent.py
   ```
