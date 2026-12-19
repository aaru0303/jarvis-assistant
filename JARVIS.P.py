import threading
import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import time
import os
import logging
from flask import Flask, jsonify, send_from_directory
import google.generativeai as genai

API_KEY = os.environ.get("GEMINI_API_KEY", "")

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

state = "STARTING"
FOLDER = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
logging.getLogger("werkzeug").setLevel(logging.ERROR)

@app.route("/")
def home():
    return send_from_directory(FOLDER, "index.html")

@app.route("/state")
def get_state():
    return jsonify({"state": state})

def pick_female_voice(engine):
    voices = engine.getProperty("voices")
    for v in voices:
        name = v.name.lower()
        if "zira" in name or "female" in name or "hazel" in name or "heera" in name:
            engine.setProperty("voice", v.id)
            return
    if len(voices) > 1:
        engine.setProperty("voice", voices[1].id)

def speak(text):
    global state
    print("Jarvis:", text)
    state = "SPEAKING"
    try:
        engine = pyttsx3.init()
        pick_female_voice(engine)
        engine.setProperty("rate", 170)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        del engine
    except Exception as e:
        print("Voice error:", e)
    state = "LISTENING"
    time.sleep(0.3)

def listen():
    global state
    r = sr.Recognizer()
    with sr.Microphone() as source:
        state = "LISTENING"
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source)
    state = "THINKING"
    try:
        return r.recognize_google(audio).lower()
    except Exception:
        return ""

def ask_ai(question):
    try:
        prompt = "Answer in two short sentences, in simple spoken English: " + question
        response = model.generate_content(prompt)
        return response.text.replace("*", "")
    except Exception as e:
        print("AI error:", e)
        return "Sorry, I could not reach the AI right now."

def jarvis_brain():
    time.sleep(3)
    speak("Hello Arya, I am Jarvis. How can I help?")
    while True:
        command = listen()
        print("You said:", command)

        if command == "":
            continue

        if "stop" in command or "bye" in command:
            speak("Goodbye Arya!")
            break

        elif "time" in command:
            now = datetime.datetime.now().strftime("%I:%M %p")
            speak("The time is " + now)

        elif "date" in command:
            today = datetime.datetime.now().strftime("%A, %d %B %Y")
            speak("Today is " + today)

        elif "open youtube" in command:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")

        elif "open google" in command:
            speak("Opening Google")
            webbrowser.open("https://www.google.com")

        else:
            speak(ask_ai(command))

    os._exit(0)

threading.Thread(target=jarvis_brain, daemon=True).start()
webbrowser.open("http://127.0.0.1:5000")
app.run(port=5000)