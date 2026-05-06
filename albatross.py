import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import pyttsx3
import speech_recognition as sr
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API key
load_dotenv()
client = OpenAI(api_key=os.getenv("Enter Your API Key"))

# Voice engine
engine = pyttsx3.init()
engine.setProperty('rate', 160)
engine.setProperty('volume', 1.0)

def speak(text):
    print("Albatross:", text)
    engine.say(text)
    engine.runAndWait()

# Listen function (NO PyAudio)
def listen():
    fs = 44100
    seconds = 5

    print("Listening...")
    recording = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()

    # Convert to PCM (VERY IMPORTANT)
    recording = (recording * 32767).astype(np.int16)
    write("voice.wav", fs, recording)

    r = sr.Recognizer()
    with sr.AudioFile("voice.wav") as source:
        audio = r.record(source)

    try:
        command = r.recognize_google(audio, language='en-IN').lower()
        print("You:", command)
        return command
    except:
        print("Sorry, couldn't understand")
        return ""

# AI Function
def ask_ai(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        print("Error:", e)
        return "AI_ERROR"

# Main logic
def run_albatross():
    command = listen()

    if command == "":
        speak("Please speak clearly, I'm still learning.")
        return True

    if "exit" in command or "stop" in command:
        speak("Goodbye! Have a great day.")
        return False

    response = ask_ai(command)

    # Fallback if AI fails
    if response == "AI_ERROR":
        if "how are you" in command:
            response = "I am doing great! Thanks for asking. How can I help you?"
        elif "ipl" in command:
            response = "I cannot fetch live IPL data right now, but you can check it online."
        else:
            response = "I am currently offline, but I am still here to assist you."

    speak(response)
    return True

# Start assistant
speak("Hello, I am Albatross, your AI assistant.")

running = True
while running:
    running = run_albatross()