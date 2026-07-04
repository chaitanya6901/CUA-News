# CUA NEWS

A **Computer User Agent** (CUA) that automates browsing BBC News, fetching headlines, generating detailed summaries, and saving them via Notepad — all through UI automation.

## Overview

This project uses the **Microsoft Agent Framework** with the **Groq API** to control a Windows desktop. The agent:

1. Fetches real headlines from BBC News
2. Opens the browser and takes screenshots
3. Writes detailed 5+ sentence summaries for each headline
4. Saves summaries to a text file
5. Opens Notepad, pastes the content, and closes it

## Features

- **Automated web browsing** — opens BBC News and captures screenshots
- **Headline extraction** — scrapes top headlines using BeautifulSoup
- **AI-powered summaries** — generates detailed summaries via Groq LLM
- **UI automation** — controls Notepad (launch, type, save, close) via pywinauto
- **Keyboard/mouse control** — clicks, types, scrolls, and uses hotkeys via pyautogui

## Requirements

- Windows OS
- Python 3.10+
- A Groq API key (free at [console.groq.com](https://console.groq.com))

## Installation

```bash
pip install pyautogui pywinauto pyperclip requests beautifulsoup4 python-dotenv pydantic agent-framework openai
```

## Configuration

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_api_key_here
```

## Usage

```bash
python news_cua.py
```

The agent will:
- Try multiple Groq models (llama-3.1-8b-instant, llama-3.3-70b-versatile, openai/gpt-oss-120b)
- Fetch BBC News headlines
- Open the browser and take a screenshot
- Write summaries to `news_summary.txt` on the Desktop
- Open Notepad with the same content and close it

## Project Structure

```
CUA NEWS/
├── cua-project/
│   ├── news_cua.py          # Main agent script
│   ├── .env                 # API keys (git-ignored)
│   ├── common/
│   │   ├── __init__.py
│   │   └── tools.py         # Notepad automation utilities
│   └── screenshots/         # Captured screenshots
├── README.md
└── .gitignore
```

## Tools Available to the Agent

| Tool | Description |
|------|-------------|
| `take_screenshot()` | Capture screen and save as PNG |
| `click_at(x, y)` | Click at screen coordinates |
| `type_text(text)` | Paste text at cursor |
| `press_key(key)` | Press a keyboard key |
| `hotkey(keys)` | Press key combination (e.g., `ctrl+c`) |
| `scroll(amount)` | Scroll mouse wheel |
| `open_url(url)` | Open URL in default browser |
| `close_browser()` | Kill browser processes |
| `launch_notepad()` | Open Notepad |
| `set_notepad_text(text)` | Replace Notepad content |
| `save_notepad(filename)` | Save via Save As dialog |
| `close_notepad()` | Close Notepad |
| `write_file(filename, content)` | Write directly to disk |
| `fetch_headlines(url)` | Scrape top 5 headlines from a URL |

## License

MIT
