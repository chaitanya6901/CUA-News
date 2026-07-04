import asyncio
import os
import time
import threading
import pyperclip
import pyautogui
import requests
from bs4 import BeautifulSoup
from typing import Annotated
from pydantic import Field
from dotenv import load_dotenv
from agent_framework import Agent, tool
from agent_framework.openai import OpenAIChatCompletionClient

load_dotenv()

pyautogui.FAILSAFE = False

_LOCK = threading.Lock()
_screenshot_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(_screenshot_dir, exist_ok=True)

NP_HANDLE = None


def _clean_notepad_session():
    pk = "%LOCALAPPDATA%\\Packages\\Microsoft.WindowsNotepad_8wekyb3d8bbwe\\LocalState"
    for sub in ("TabState", "WindowState"):
        d = os.path.expandvars(f"{pk}\\{sub}")
        if os.path.isdir(d):
            for f in os.listdir(d):
                try:
                    os.remove(os.path.join(d, f))
                except Exception:
                    pass


def _ensure_notepad():
    global NP_HANDLE
    from pywinauto import Desktop
    from pywinauto.findwindows import find_elements

    if NP_HANDLE is not None:
        try:
            w = Desktop(backend="uia").window(handle=NP_HANDLE)
            if w.exists():
                return w
        except Exception:
            pass

    elems = find_elements(class_name="Notepad", top_level_only=True, backend="uia")
    if not elems:
        os.system("taskkill /f /im notepad.exe >nul 2>&1")
        _clean_notepad_session()
        import subprocess
        subprocess.Popen("notepad.exe")
        time.sleep(2)
        elems = find_elements(class_name="Notepad", top_level_only=True, backend="uia")
        if not elems:
            raise RuntimeError("Notepad not found")

    NP_HANDLE = elems[0].handle
    return Desktop(backend="uia").window(handle=NP_HANDLE)


@tool
def take_screenshot() -> str:
    """Take a screenshot and return the file path."""
    with _LOCK:
        try:
            timestamp = int(time.time())
            filepath = os.path.join(_screenshot_dir, f"screenshot_{timestamp}.png")
            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)
            return f"SUCCESS: Screenshot saved to {filepath}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def click_at(
    x: Annotated[int, Field(description="X coordinate on screen")],
    y: Annotated[int, Field(description="Y coordinate on screen")],
) -> str:
    """Click at the specified screen coordinates."""
    with _LOCK:
        try:
            pyautogui.click(x, y)
            time.sleep(0.5)
            return f"SUCCESS: Clicked at ({x}, {y})"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def type_text(
    text: Annotated[str, Field(description="Text to type")],
) -> str:
    """Type text at cursor position."""
    with _LOCK:
        try:
            pyperclip.copy(text)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.3)
            return "SUCCESS: Typed text"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def press_key(
    key: Annotated[str, Field(description="Key name like enter, tab, escape")],
) -> str:
    """Press a keyboard key."""
    with _LOCK:
        try:
            pyautogui.press(key)
            time.sleep(0.3)
            return f"SUCCESS: Pressed {key}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def hotkey(
    keys: Annotated[str, Field(description="Keys separated by + like ctrl+c")],
) -> str:
    """Press hotkey combination."""
    with _LOCK:
        try:
            key_list = [k.strip() for k in keys.split("+")]
            pyautogui.hotkey(*key_list)
            time.sleep(0.3)
            return f"SUCCESS: Pressed {keys}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def scroll(
    amount: Annotated[int, Field(description="Scroll amount, negative=down")],
) -> str:
    """Scroll mouse wheel."""
    with _LOCK:
        try:
            pyautogui.scroll(amount)
            time.sleep(0.3)
            return f"SUCCESS: Scrolled {amount}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def open_url(
    url: Annotated[str, Field(description="URL to open in browser")],
) -> str:
    """Open URL in default browser."""
    with _LOCK:
        try:
            os.startfile(url)
            time.sleep(5)
            return f"SUCCESS: Opened {url}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def close_browser() -> str:
    """Close all browser windows."""
    with _LOCK:
        try:
            os.system("taskkill /f /im chrome.exe >nul 2>&1")
            os.system("taskkill /f /im msedge.exe >nul 2>&1")
            os.system("taskkill /f /im firefox.exe >nul 2>&1")
            time.sleep(1)
            return "SUCCESS: Closed browser"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def launch_notepad() -> str:
    """Launch Notepad application."""
    with _LOCK:
        try:
            _ensure_notepad()
            return "SUCCESS: Notepad launched"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def set_notepad_text(
    text: Annotated[str, Field(description="Text to paste into Notepad")],
) -> str:
    """Replace Notepad content with text."""
    with _LOCK:
        try:
            w = _ensure_notepad()
            w.set_focus()
            time.sleep(0.2)
            from pywinauto.keyboard import send_keys
            send_keys("^a{BS}")
            pyperclip.copy(text)
            send_keys("^v")
            return "SUCCESS: Set text in Notepad"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def save_notepad(
    filename: Annotated[str, Field(description="Full path to save file")],
) -> str:
    """Save Notepad file via Save As dialog."""
    with _LOCK:
        try:
            w = _ensure_notepad()
            w.set_focus()
            time.sleep(0.2)
            from pywinauto.keyboard import send_keys
            from pywinauto import Desktop

            send_keys("^+s")
            time.sleep(1)

            for _ in range(10):
                for win in Desktop(backend="uia").windows():
                    try:
                        if win.class_name() == "#32770" and "Save" in win.window_text():
                            time.sleep(0.3)
                            send_keys("^a{BS}")
                            pyperclip.copy(filename)
                            send_keys("^v")
                            time.sleep(0.3)
                            save_btn = win.child_window(title="Save", control_type="Button")
                            save_btn.click_input()
                            time.sleep(1)
                            return f"SUCCESS: Saved as {filename}"
                    except Exception:
                        pass
                time.sleep(0.3)
            return "FAILED: Save dialog not found"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def close_notepad() -> str:
    """Close Notepad."""
    with _LOCK:
        try:
            os.system("taskkill /f /im notepad.exe >nul 2>&1")
            global NP_HANDLE
            NP_HANDLE = None
            return "SUCCESS: Closed Notepad"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def write_file(
    filename: Annotated[str, Field(description="File path to save")],
    content: Annotated[str, Field(description="Content to write")],
) -> str:
    """Write content to a file on disk."""
    with _LOCK:
        try:
            content = content.replace("\\n", "\n")
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
            return f"SUCCESS: Wrote to {filename}"
        except Exception as e:
            return f"FAILED: {e}"


@tool
def fetch_headlines(
    url: Annotated[str, Field(description="News website URL to fetch headlines from")],
) -> str:
    """Fetch headlines from a news website. Returns the top 5 headlines as text."""
    with _LOCK:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")

            headlines = []

            for tag in soup.find_all(["h1", "h2", "h3"]):
                text = tag.get_text(strip=True)
                if len(text) > 20 and text not in headlines:
                    headlines.append(text)
                if len(headlines) >= 5:
                    break

            if not headlines:
                for tag in soup.find_all(["a", "span", "div"]):
                    text = tag.get_text(strip=True)
                    if len(text) > 30 and text not in headlines:
                        headlines.append(text)
                    if len(headlines) >= 5:
                        break

            result = "HEADLINES FOUND:\n"
            for i, h in enumerate(headlines[:5], 1):
                result += f"{i}. {h}\n"

            return f"SUCCESS: {result}"
        except Exception as e:
            return f"FAILED: {e}"


CUA_TOOLS = [
    take_screenshot,
    click_at,
    type_text,
    press_key,
    hotkey,
    scroll,
    open_url,
    close_browser,
    launch_notepad,
    set_notepad_text,
    save_notepad,
    close_notepad,
    write_file,
    fetch_headlines,
]

CUA_INSTRUCTIONS = """You are a Computer User Agent. You control the computer by calling tools.

RULES:
- You MUST call tools. Never just describe actions.
- Call take_screenshot() to see the screen.
- Call open_url(url) to open websites.
- Call click_at(x,y) to click.
- Call type_text(text) to type.
- Call press_key(key) to press keys.
- Call hotkey(keys) for shortcuts.
- Call scroll(amount) to scroll.
- Call close_browser() to close browser.
- Call launch_notepad() to open Notepad.
- Call set_notepad_text(text) to paste content.
- Call save_notepad(filename) to save.
- Call close_notepad() to close Notepad.
- Call write_file(filename, content) to save directly."""

NEWS_TASK = """Open BBC News, get real headlines, write DETAILED summaries (5+ lines each), save to file, close everything.

Call tools in this EXACT order:

1. Call fetch_headlines(url="https://www.bbc.com/news")
2. Read the headlines returned by the tool
3. Call open_url(url="https://www.bbc.com/news")
4. Call take_screenshot()
5. Call write_file(filename="C:/Users/PC2/OneDrive/Desktop/news_summary.txt", content="HEADLINE: [first headline]\\n\\nSUMMARY: [write 5-6 detailed sentences about this headline - include what happened, who is involved, when it happened, where it took place, why it matters, and any reactions or consequences]\\n\\nHEADLINE: [second headline]\\n\\nSUMMARY: [write 5-6 detailed sentences about this headline - include what happened, who is involved, when it happened, where it took place, why it matters, and any reactions or consequences]\\n\\nHEADLINE: [third headline]\\n\\nSUMMARY: [write 5-6 detailed sentences about this headline - include what happened, who is involved, when it happened, where it took place, why it matters, and any reactions or consequences]")
6. Call close_browser()
7. Call launch_notepad()
8. Call set_notepad_text(text="[same content you wrote to file]")
9. Call close_notepad()
10. Say DONE

IMPORTANT: Each summary MUST be at least 5 sentences long. Include details like what, who, when, where, why, and consequences.

Call fetch_headlines NOW to get real headlines from BBC News."""


async def run_with_retry(api_key, model, task, max_attempts=5):
    for attempt in range(max_attempts):
        try:
            agent = Agent(
                client=OpenAIChatCompletionClient(
                    api_key=api_key,
                    base_url="https://api.groq.com/openai/v1",
                    model=model,
                ),
                name="NewsCUA",
                instructions=CUA_INSTRUCTIONS,
                tools=CUA_TOOLS,
            )
            result = await agent.run(task)
            return result
        except Exception as e:
            print(f"  Attempt {attempt + 1} failed: {type(e).__name__}")
            if attempt < max_attempts - 1:
                await asyncio.sleep(2)
    return None


async def main():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("ERROR: GROQ_API_KEY not set. Add it to .env file.")
        return

    models = [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
    ]

    print("\n" + "=" * 60)
    print("NEWS COMPUTER USER AGENT (Microsoft Agent Framework)")
    print("=" * 60)
    print("Task: BBC News -> Top 3 headlines -> Summarize")
    print("      -> Close browser -> Open Notepad -> Save -> Close")
    print("=" * 60 + "\n")

    for model in models:
        print(f"Trying model: {model}")
        result = await run_with_retry(api_key, model, NEWS_TASK)
        if result:
            print(f"\n{'=' * 60}")
            print(f"SUCCESS with {model}")
            print(f"RESULT: {result}")
            print(f"{'=' * 60}")
            return

    print("\nAll models failed.")


if __name__ == "__main__":
    asyncio.run(main())
