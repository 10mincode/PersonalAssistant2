import pyttsx3
import threading


engine=pyttsx3.init()
def speak(text:str):
    engine.setProperty("rate",170)
    engine.say(text)
    engine.runAndWait()
