"""
speech_engine.py
-----------------
Wraps speech-to-text (SpeechRecognition) and text-to-speech (pyttsx3)
so the rest of the app doesn't need to worry about microphone errors,
missing internet, or missing hardware.

If no microphone is available, or if SpeechRecognition / pyttsx3 are
not installed, the engine gracefully falls back to keyboard input and
printed text so the assistant still works end-to-end.
"""

import sys

# ---- Optional dependency imports (fail gracefully) -----------------
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False


class SpeechEngine:
    """Handles listening (speech-to-text) and speaking (text-to-speech)."""

    def __init__(self, use_voice_input=True, use_voice_output=True, energy_threshold=300):
        self.use_voice_input = use_voice_input and SR_AVAILABLE
        self.use_voice_output = use_voice_output and TTS_AVAILABLE

        self.recognizer = None
        self.microphone = None
        self.tts_engine = None

        # ---- Set up speech recognition -----------------------------
        if self.use_voice_input:
            try:
                self.recognizer = sr.Recognizer()
                self.recognizer.energy_threshold = energy_threshold
                self.microphone = sr.Microphone()
                # Calibrate for ambient noise once at startup.
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
            except Exception as mic_error:
                print(f"[Warning] Microphone unavailable ({mic_error}). "
                      f"Falling back to text input.")
                self.use_voice_input = False

        # ---- Set up text-to-speech ----------------------------------
        if self.use_voice_output:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty("rate", 175)
            except Exception as tts_error:
                print(f"[Warning] Text-to-speech unavailable ({tts_error}). "
                      f"Falling back to printed text.")
                self.use_voice_output = False

        if not self.use_voice_input:
            print("[Info] Voice input is OFF. Type your commands instead.")
        if not self.use_voice_output:
            print("[Info] Voice output is OFF. Responses will be printed only.")

    # ------------------------------------------------------------------
    # Speaking
    # ------------------------------------------------------------------
    def speak(self, text):
        """Speak text aloud (if TTS available) and always print it."""
        print(f"Assistant: {text}")
        if self.use_voice_output:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as speak_error:
                print(f"[Error] Could not speak response: {speak_error}")

    # ------------------------------------------------------------------
    # Listening
    # ------------------------------------------------------------------
    def listen(self):
        """
        Return recognized text (lowercase, stripped) from either the
        microphone or the keyboard. Returns "" if nothing usable was
        captured, so the caller can just loop again.
        """
        if self.use_voice_input:
            return self._listen_from_microphone()
        return self._listen_from_keyboard()

    def _listen_from_microphone(self):
        try:
            with self.microphone as source:
                print("\n[Listening...]")
                audio = self.recognizer.listen(source, timeout=6, phrase_time_limit=8)

            print("[Recognizing...]")
            text = self.recognizer.recognize_google(audio)
            return text.lower().strip()

        except sr.WaitTimeoutError:
            print("[Info] No speech detected in time. Please try again.")
            return ""
        except sr.UnknownValueError:
            self.speak("Sorry, I didn't catch that. Could you repeat it?")
            return ""
        except sr.RequestError as api_error:
            print(f"[Error] Speech recognition service unavailable: {api_error}")
            self.speak("I can't reach the speech recognition service right now. "
                        "Please check your internet connection.")
            return ""
        except Exception as generic_error:
            print(f"[Error] Microphone/listening failure: {generic_error}")
            self.speak("There was a problem with the microphone.")
            return ""

    def _listen_from_keyboard(self):
        try:
            text = input("\nType a command: ")
            return text.lower().strip()
        except (EOFError, KeyboardInterrupt):
            return "exit"
