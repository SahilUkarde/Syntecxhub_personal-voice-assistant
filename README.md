# 🎙️ Personal Voice Assistant

A simple, extensible Python voice assistant that listens to your voice
(or typed text), understands basic commands, performs an action, and
talks back to you.

Built for **Project 1: Personal Voice Assistant**, covering:
- ✅ Speech-to-text using the `SpeechRecognition` library
- ✅ Rule-based mapping of commands to actions (open app, search web, tell time)
- ✅ Text-to-speech using `pyttsx3`
- ✅ Robust error handling and a built-in sample commands list

---

## Features

| Command example | Action |
|---|---|
| "what time is it" | Speaks the current time |
| "what's the date" / "today" | Speaks today's date |
| "search for cute cats" | Opens a Google search for "cute cats" |
| "open google" / "open youtube" | Opens the site in your default browser |
| "open notepad" / "open calculator" | Opens a local app (Windows / macOS / Linux) |
| "tell me a joke" | Tells a short programmer joke |
| "help" | Prints the full list of sample commands |
| "exit" / "quit" / "stop" | Closes the assistant |

If speech input isn't available (no microphone, or `SpeechRecognition`
isn't installed), the assistant **automatically falls back to typed
input** — and similarly falls back to printed text if `pyttsx3` isn't
available — so it always runs end-to-end, on any machine.

---

## Project structure

```
voice_assistant/
├── main.py            # Entry point / main loop
├── speech_engine.py    # Speech-to-text + text-to-speech wrapper (with fallbacks)
├── commands.py          # Rule-based command → action mapping
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/personal-voice-assistant.git
cd personal-voice-assistant
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note on PyAudio (needed for microphone input):**
> - **Windows:** `pip install pyaudio` usually works directly.
> - **macOS:** install `portaudio` first: `brew install portaudio`, then `pip install pyaudio`.
> - **Linux:** `sudo apt-get install python3-pyaudio portaudio19-dev`, then `pip install pyaudio`.
>
> If PyAudio can't be installed, the assistant will still work — it
> just falls back to typed commands instead of the microphone.

### 4. Run the assistant
```bash
python main.py
```

---

## How it works

1. **`speech_engine.py`** wraps `speech_recognition.Recognizer` +
   `Microphone` for listening, and `pyttsx3` for speaking. All calls
   are wrapped in `try/except` blocks to handle:
   - No microphone found → falls back to keyboard input
   - Unrecognized speech (`UnknownValueError`) → asks the user to repeat
   - No internet / API failure (`RequestError`) → friendly error message
   - Missing TTS engine → falls back to printing text only

2. **`commands.py`** defines a simple **rule table**: a list of
   `(keywords, handler_function)` pairs. The router scans the
   recognized text for keywords and calls the matching handler. This
   keeps the logic transparent and easy to extend — to add a new
   skill, just add a new rule and handler function.

3. **`main.py`** ties it together in a loop: listen → route → speak →
   repeat, until the user says "exit".

---

## Troubleshooting

### PyAudio fails to build / "Microsoft Visual C++ 14.0 or greater is required"

This happens when pip can't find a precompiled wheel for PyAudio for
your Python version and tries to compile it from source, which needs
a C++ compiler you likely don't have installed.

**Cause:** Using a very new Python version (e.g. 3.13/3.14) that
doesn't have a precompiled PyAudio wheel published yet.

**Fix — use Python 3.12 in a dedicated virtual environment:**

1. Install Python 3.12 from
   [python.org](https://www.python.org/downloads/release/python-3120/)
   (check "Add python.exe to PATH" during install), even if you
   already have a newer Python version — both can coexist.
2. Close and reopen your terminal so it picks up the new install.
3. From the project folder, create a venv using 3.12 specifically:
   ```powershell
   py -3.12 -m venv venv
   ```
4. Activate it:
   ```powershell
   venv\Scripts\activate      # Windows PowerShell
   source venv/bin/activate   # macOS / Linux
   ```
   If PowerShell blocks the activation script with a "running
   scripts is disabled on this system" error, run this first, then
   retry activation:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```
5. Confirm the venv is using 3.12:
   ```powershell
   python --version
   ```
6. Install dependencies as normal:
   ```powershell
   pip install -r requirements.txt
   ```

> ⚠️ Avoid `pipwin` as a workaround — it's unmaintained and can fail
> with corrupted downloads / crashes on modern Windows setups.

### No microphone / speech recognition not working

The assistant automatically detects this and falls back to typed
input and printed output — you'll see `[Info] Voice input is OFF` /
`[Info] Voice output is OFF` messages, and the assistant still works
fully via the keyboard.

---

## Extending the assistant

Want to add a new command? In `commands.py`:

1. Add a new keyword list + handler to `self.rules`.
2. Write the handler method (it receives `command_text` and returns
   `True` to keep running, or `False` to exit).

Example — add a "flip a coin" command:
```python
(["flip a coin", "coin toss"], self._handle_coin_flip),
```
```python
def _handle_coin_flip(self, command_text):
    import random
    self.engine.speak(random.choice(["Heads!", "Tails!"]))
    return True
```

---

## License

This project is released under the MIT License — see `LICENSE` for details.
