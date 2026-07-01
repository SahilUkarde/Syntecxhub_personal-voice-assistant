"""
Personal Voice Assistant
-------------------------
Entry point for the assistant. Listens for a voice command (or accepts
typed input as a fallback), routes it to the right action, and replies
using text-to-speech.

Run:
    python main.py

Type "help" (or say "help") at any time to see the list of sample
commands. Say / type "exit", "quit", or "stop" to close the assistant.
"""

from speech_engine import SpeechEngine
from commands import CommandRouter


def run_assistant():
    engine = SpeechEngine()
    router = CommandRouter(engine)

    engine.speak("Hello! I'm your personal voice assistant. How can I help you today?")
    print("=" * 60)
    print(" PERSONAL VOICE ASSISTANT")
    print(" Say or type 'help' for a list of commands.")
    print(" Say or type 'exit' to quit.")
    print("=" * 60)

    while True:
        try:
            command_text = engine.listen()

            if not command_text:
                # Nothing understood -> already handled inside listen()
                # with a friendly error message, just loop again.
                continue

            print(f"You said: {command_text}")

            should_continue = router.handle(command_text)
            if not should_continue:
                break

        except KeyboardInterrupt:
            engine.speak("Goodbye!")
            print("\n[Interrupted] Shutting down assistant.")
            break
        except Exception as unexpected_error:
            # Catch-all so a single bad command never crashes the app.
            print(f"[Unexpected error] {unexpected_error}")
            engine.speak("Sorry, something went wrong on my end. Let's try again.")


if __name__ == "__main__":
    run_assistant()
