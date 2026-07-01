"""
commands.py
------------
Rule-based command mapping. Takes recognized text from the user and
maps it to an action: open an app, search the web, tell the time/date,
show help, or exit.

Rule-based (keyword) matching is used instead of a full NLP model to
keep the project lightweight, transparent, and easy to extend -- add a
new "if keyword in command" rule and you have a new skill.
"""

import datetime
import platform
import subprocess
import webbrowser


SAMPLE_COMMANDS = """
Here are some things you can ask me:
  - "what time is it"            -> tells the current time
  - "what's the date" / "today"  -> tells today's date
  - "search for <query>"         -> searches Google for <query>
  - "open google"                -> opens google.com in your browser
  - "open youtube"                -> opens youtube.com in your browser
  - "open notepad" / "open calculator" -> opens a local app (Windows/macOS/Linux)
  - "tell me a joke"              -> tells a small joke
  - "help"                        -> shows this list again
  - "exit" / "quit" / "stop"      -> closes the assistant
"""


class CommandRouter:
    """Maps recognized text commands to concrete actions."""

    def __init__(self, engine):
        self.engine = engine

        # Ordered rule table: (keywords, handler function)
        # First matching rule wins, so put more specific rules first.
        self.rules = [
            (["exit", "quit", "stop", "goodbye", "bye"], self._handle_exit),
            (["help", "what can you do", "commands"], self._handle_help),
            (["time"], self._handle_time),
            (["date", "today"], self._handle_date),
            (["search for", "search"], self._handle_search),
            (["open "], self._handle_open),
            (["joke"], self._handle_joke),
            (["hello", "hi there", "hey"], self._handle_greeting),
        ]

    def handle(self, command_text):
        """
        Route command_text to the matching handler.
        Returns False if the assistant should stop, True otherwise.
        """
        if not command_text:
            return True

        for keywords, handler in self.rules:
            for keyword in keywords:
                if keyword in command_text:
                    return handler(command_text)

        # No rule matched.
        self.engine.speak(
            "I'm not sure how to help with that yet. Say 'help' to see what I can do."
        )
        return True

    # ------------------------------------------------------------------
    # Individual command handlers
    # ------------------------------------------------------------------
    def _handle_exit(self, command_text):
        self.engine.speak("Goodbye! Have a great day.")
        return False

    def _handle_help(self, command_text):
        print(SAMPLE_COMMANDS)
        self.engine.speak("I've printed a list of sample commands for you.")
        return True

    def _handle_time(self, command_text):
        try:
            now = datetime.datetime.now().strftime("%I:%M %p")
            self.engine.speak(f"The current time is {now}.")
        except Exception as error:
            print(f"[Error] Could not fetch time: {error}")
            self.engine.speak("Sorry, I couldn't get the time.")
        return True

    def _handle_date(self, command_text):
        try:
            today = datetime.datetime.now().strftime("%A, %B %d, %Y")
            self.engine.speak(f"Today is {today}.")
        except Exception as error:
            print(f"[Error] Could not fetch date: {error}")
            self.engine.speak("Sorry, I couldn't get today's date.")
        return True

    def _handle_search(self, command_text):
        query = command_text
        for trigger in ("search for", "search"):
            if trigger in query:
                query = query.split(trigger, 1)[1].strip()
                break

        if not query:
            self.engine.speak("What would you like me to search for?")
            return True

        try:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            self.engine.speak(f"Searching the web for {query}.")
        except Exception as error:
            print(f"[Error] Could not open browser: {error}")
            self.engine.speak("Sorry, I couldn't open the browser to search.")
        return True

    def _handle_open(self, command_text):
        target = command_text.split("open ", 1)[1].strip()

        websites = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "gmail": "https://mail.google.com",
            "github": "https://www.github.com",
        }

        local_apps = {
            "notepad": {"Windows": ["notepad.exe"], "Darwin": ["open", "-a", "TextEdit"],
                        "Linux": ["gedit"]},
            "calculator": {"Windows": ["calc.exe"], "Darwin": ["open", "-a", "Calculator"],
                           "Linux": ["gnome-calculator"]},
        }

        if target in websites:
            try:
                webbrowser.open(websites[target])
                self.engine.speak(f"Opening {target}.")
            except Exception as error:
                print(f"[Error] Could not open website: {error}")
                self.engine.speak(f"Sorry, I couldn't open {target}.")
            return True

        if target in local_apps:
            os_name = platform.system()
            command = local_apps[target].get(os_name)
            if not command:
                self.engine.speak(f"I don't know how to open {target} on this operating system.")
                return True
            try:
                subprocess.Popen(command)
                self.engine.speak(f"Opening {target}.")
            except FileNotFoundError:
                self.engine.speak(f"I couldn't find {target} installed on this system.")
            except Exception as error:
                print(f"[Error] Could not open app: {error}")
                self.engine.speak(f"Sorry, I couldn't open {target}.")
            return True

        self.engine.speak(
            f"I don't know how to open {target} yet. Try 'google', 'youtube', "
            f"'notepad', or 'calculator'."
        )
        return True

    def _handle_joke(self, command_text):
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "I told my computer I needed a break, and it said no problem, "
            "it'll go to sleep too.",
            "Why did the developer go broke? Because they used up all their cache.",
        ]
        import random
        self.engine.speak(random.choice(jokes))
        return True

    def _handle_greeting(self, command_text):
        self.engine.speak("Hello there! What can I do for you?")
        return True
