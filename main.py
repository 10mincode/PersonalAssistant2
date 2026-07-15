import pyttsx3
import time#6006293481
import speech_recognition as sr
from datetime import datetime
import tkinter as tk
from tkinter import simpledialog
import webbrowser
import wikipedia
import os
from playsound import playsound

class assistant:
    name = ''
    engine = pyttsx3.init()
    engine.setProperty('rate',150)
    is_assistant=True
    wakedup=False
    def __init__(self, name="JARVIS"):
        self.name = name
        self.speak(f"{self.greet()} , {name} Here! What's your name:- ")
        root = tk.Tk()
        root.withdraw()
        uname=simpledialog.askstring("Input","What's your name")
        root.destroy()
        self.speak(f"Hii, {uname}. How can i help?")
        self.manageassistant()
        print("Done")
    def speak(self,text):
        self.engine.say(text)
        self.engine.runAndWait()
    def greet(self):
        hour=datetime.now().hour
        if hour<12:
            return 'Good Morning'
        elif 12<hour<16:
            return 'Good Afternoon'
        elif hour>16:
            return 'Good Evening'
    def listen(self):
        r=sr.Recognizer()
        r.energy_threshold=750
        with sr.Microphone() as source:
            print('Listening...')
            audio=r.listen(source, timeout=3)
            print('Recognizing...')
            try:
                query=r.recognize_google(audio)
                print(query)
                return query
            except:
                return "Some Unknown error occured"
    def manageassistant(self):
        while self.is_assistant:
            query=self.listen().lower()
            if query=="Some Unknown error occured":
                continue
            elif query=="wake up" or query=="wakeup":
                self.wakedup=True
            elif query=="sleep":
                self.wakedup=False
            elif self.wakedup==False:
                continue
            elif self.check_if_in(('current','time'),query,1):
                now=datetime.now()
                time_str = now.strftime("Current time is %I:%M %p")
                self.speak(time_str)
            elif self.check_if_in(('search','google'),query,1):
                self.search_google(query)
            elif self.check_if_in(('search','youtube'),query,1):
                query = ''.join(query.split("youtube")[1:])
                webbrowser.open(f"https://youtube.com/results?search_query={query}")
            elif self.check_if_in(('search','wikipedia'),query,1):
                query = ''.join(query.split("wikipedia")[1:])
                result=wikipedia.summary(query,sentences=2)
                print(result)
                self.speak(result)
            elif query=='open calculator':
                os.system("calc")
                continue
            elif self.check_if_in(("play","songs"),query,1) or self.check_if_in(("play","songs"),query,1):
                playsound('tph.mp3')
                self.speak("SOng played")
    def check_if_in(self,a,s,t):
        if t:
            r=True
            for i in a:
                if i not in s:
                    r=False
        else:
            r=False
            for i in a:
                if i in s:
                    r=True
        return r

    def search_google(self,query):
        query=''.join(query.split("google")[1:])
        webbrowser.open(f"https://google.com/search?q={query}")

if __name__=='__main__':
    jarvis=assistant("Your Assistant")
