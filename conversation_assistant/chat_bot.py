"""
Conversational Assistant for Reachy Mini Robot
Uses Ollama + Llama 3.1 for natural conversations
"""

from reachy_mini import ReachyMini
import ollama
import subprocess
import os
import time
import speech_recognition as sr

class ConversationAssistant:
    def __init__(self, mini):
        self.mini = mini
        self.recognizer = sr.Recognizer()
        self.conversation_history = []

        print("Conversation assistant initialized")

    def speak(self, text):
        """Make the robot speak using macOS say command"""
        print(f"\nRobot: {text}")

        # Generate audio file
        temp_file = f"/tmp/reachy_speech_{int(time.time())}.aiff"
        subprocess.run(['say', '-o', temp_file, text], check=True)

        # Play via robot
        self.mini.media.play_sound(temp_file)

        # Wait for playback and cleanup
        time.sleep(len(text.split()) * 0.5 + 1)
        if os.path.exists(temp_file):
            os.remove(temp_file)

    def listen(self, timeout=5):
        """Listen to user via microphone"""
        print("\nListening...")

        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen for speech
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)

            # Recognize speech using Google
            try:
                text = self.recognizer.recognize_google(audio)
                print(f"You: {text}")
                return text
            except sr.UnknownValueError:
                print("Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"Speech recognition error: {e}")
                return None

        except sr.WaitTimeoutError:
            print("Listening timeout")
            return None

    def get_llm_response(self, user_message):
        """Get response from Llama 3.1 via Ollama"""
        # Add user message to history
        self.conversation_history.append({
            'role': 'user',
            'content': user_message
        })

        print("\nThinking...")

        # Get response from Llama
        response = ollama.chat(
            model='llama3.1:8b',
            messages=self.conversation_history
        )

        assistant_message = response['message']['content']

        # Add assistant response to history
        self.conversation_history.append({
            'role': 'assistant',
            'content': assistant_message
        })

        return assistant_message

    def run_voice_mode(self):
        """Voice-based conversation loop"""
        self.speak("Hello! I'm ready to chat. Say something to start a conversation, or say quit to exit.")

        while True:
            # Listen for user input
            user_input = self.listen(timeout=10)

            if user_input is None:
                continue

            # Check for exit command
            if 'quit' in user_input.lower() or 'exit' in user_input.lower() or 'bye' in user_input.lower():
                self.speak("Goodbye! It was nice talking to you.")
                break

            # Get LLM response
            response = self.get_llm_response(user_input)

            # Speak response
            self.speak(response)

    def run_text_mode(self):
        """Text-based conversation loop (for testing)"""
        print("\nText mode - Type your messages (or 'quit' to exit)")
        self.speak("Hello! I'm ready to chat in text mode.")

        while True:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'bye']:
                self.speak("Goodbye! It was nice talking to you.")
                break

            # Get LLM response
            response = self.get_llm_response(user_input)

            # Speak response
            self.speak(response)


def main():
    print("=" * 60)
    print("Reachy Mini Conversation Assistant")
    print("=" * 60)

    print("\nConnecting to robot...")
    with ReachyMini(media_backend='default_no_video') as mini:
        print("Robot connected!")

        # Create assistant
        assistant = ConversationAssistant(mini)

        # Choose mode
        print("\nChoose mode:")
        print("1. Voice mode (speak to the robot)")
        print("2. Text mode (type messages)")

        choice = input("\nEnter choice (1 or 2): ").strip()

        if choice == '1':
            print("\nStarting voice mode...")
            print("Tip: Speak clearly and wait for the robot to finish responding")
            assistant.run_voice_mode()
        else:
            print("\nStarting text mode...")
            assistant.run_text_mode()


if __name__ == "__main__":
    main()
