import os
import webbrowser
from tkinter import messagebox
import winsound
import google.generativeai as genai
import listen
import speak
from datetime import datetime,timedelta
import re
import threading
from time import sleep
import tkinter as tk
# Configure the Generative AI model
genai.configure(api_key="AIzaSyCuJLbDY2AfIZWfntTRVMQPfGsymI67mrY")
model = genai.GenerativeModel('gemini-1.5-flash')
reminders = []

def get_reminders():
    global reminders
    reminders=[]
    if os.path.exists(".reminders"):
        with open(".reminders", "r") as file:
            reminders_str = file.read().split("\n")
            for reminder in reminders_str:
                match = re.search(r"Task:\s*(?P<task>.*?),\s*Time:\s*(?P<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", reminder,
                                  re.IGNORECASE)
                if match:
                    task, time = match.group("task").strip(), match.group("time").strip()
                    reminders.append((task, time))
        print(reminders)
get_reminders()
def get_api_response(prompt: str) -> str:
    """Fetches response from the AI model."""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print('ERROR:', e)
        return 'Something went wrong...'
def create_prompt(message: str, history: list[str]) -> str:
    """Creates a prompt string from the conversation history."""
    history.append(f'\nHuman: {message}')
    return ''.join(history)
def get_bot_response(message: str, pl: list[str]) -> str:
    prompt: str = create_prompt(message, pl)
    bot_response: str = get_api_response(prompt)

    if bot_response:
        pl.append(bot_response)
    else:
        bot_response = 'Something went wrong...'

    return bot_response
def write_to_file(file_path, content):
    # Check if file exists
    if os.path.exists(file_path):
        # File exists, append content
        mode = 'a'
        print(f"File '{file_path}' already exists. Appending content.")
    else:
        # File does not exist, create and write content
        mode = 'w'
        print(f"File '{file_path}' does not exist. Creating file and writing content.")

    # Open file in the appropriate mode and write content
    with open(file_path, mode) as file:
        file.write(content + '\n')  # Adding newline for better readability

def remove_from_line(file_path,i):
    global reminders
    # Open file in the appropriate mode and write content
    reminders.pop(i)
    print(reminders)
    if len(reminders)==0:
        with open(file_path, "w") as file:
            file.write("")
    for task,time in reminders:
        with open(file_path, "w") as file:
            file.write(f"Task:{task},Time:{time}" + '\n')  # Adding newline for better readability
def set_reminder(task,time):
    patterns = [
        r"in (\d+)\s*(minute|min|hour|hr)",  # "in 15 minutes", "in 2 hours"
        r"at (\d+):?(\d*)\s*(AM|PM|am|pm)?",  # "at 6 PM", "at 10:30 AM"
        r"tomorrow at (\d+):?(\d*)\s*(AM|PM|am|pm|a.m.|p.m.)?"  # "tomorrow at 10 AM"
    ]
    if task=='':
        task="No task"
    for pattern in patterns:
        match = re.search(pattern, time, re.IGNORECASE)
        if match:
            if "in" in pattern:
                # Handle time in minutes/hours
                time_value = int(match.group(1))
                time_unit = match.group(2).lower()

                if 'hour' in time_unit:
                    time_value*= 60  # convert hours to minutes
                time=(datetime.now()+timedelta(minutes=time_value)).strftime("%Y-%m-%d %H:%M:%S")  # return minutes directly

            elif "tomorrow" in pattern:
                # Handle "tomorrow at X time"
                hour = int(match.group(1))
                minute = int(match.group(2) or 0)
                am_pm = match.group(3)

                if am_pm:
                    if 'p.m.' in am_pm.lower() and hour != 12:
                        hour += 12
                    elif 'a.m.' in am_pm.lower() and hour == 12:
                        hour = 0

                tomorrow = datetime.now() + timedelta(days=1)
                alert_time = tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)

                # Return the time difference in minutes
                time =alert_time.strftime("%Y-%m-%d %H:%M:%S")

            elif "at" in pattern:
                # Handle specific time like "6 PM" or "10:30 AM"
                hour = int(match.group(1))
                minute = int(match.group(2) or 0)
                am_pm = match.group(3)

                if am_pm:
                    if 'p.m.' in am_pm.lower() and hour != 12:
                        hour += 12
                    elif 'a.m.' in am_pm.lower() and hour == 12:
                        hour = 0

                now = datetime.now()
                alert_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

                if alert_time < now:
                    alert_time += timedelta(days=1)  # Set for next day if time has passed
                #alert_time=datetime.strptime("2024-09-22 10:00:00","%Y-%m-%d %H:%M:%S")
                # Return the time difference in minutes
                time= alert_time.strftime("%Y-%m-%d %H:%M:%S")
    write_to_file('.reminders',f"Task:{task},Time:{time}")
    get_reminders()
    return f"Reminder for {task} set for time {time}: Done"
def extract_task_and_time(user_input):
    match = re.search(
        r"(remind me|tell me|set a reminder|set reminder)\s*(for|to)?\s*(?P<task>.*?)(?P<time>(in\s*\d+\s*(minutes?|hours?))|(at\s*\d+(:\d+)?\s*(a.m.|p.m.)?)|(tomorrow\s*(at|)\s*\d+(:\d+)?\s*(a.m.|p.m.)?))",
        user_input, flags=re.IGNORECASE)

    if match:
        task = match.group("task").strip()
        time = match.group("time").strip()
        return set_reminder(task,time)
    else:
        return "Some error occucred setting reminder. Sorry!!"
def process_command(user_input: str) -> str:
    """Processes user commands and performs appropriate actions."""
    global search_text
    user_input = user_input.lower()
    if re.search(r"(remind me|tell me|set a reminder|set reminder)", user_input, flags=re.IGNORECASE):
        return extract_task_and_time(user_input)
    if "open link" in user_input:
        link = user_input[9:].replace(" ","")
        webbrowser.open(link)
        return "Website opened"
    if ("current" in user_input or "now" in user_input) and "time" in user_input:
        now = datetime.now()
        return now.strftime("Current time is %I:%M %p")
    if "search" in user_input:
        search_engine = "google"
        if "on youtube" in user_input:
            search_engine = "youtube"
            search_text = user_input.split("search for", 1)[-1].split("on youtube")[0].strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={search_text}")
        elif "on google" in user_input:
            search_text = user_input.split("search for", 1)[-1].split("on google")[0].strip()
            webbrowser.open(f"https://google.com/search?q={search_text}")

        return f"Opening {search_engine.capitalize()} and searching for {search_text}"

    if "open" in user_input:
        apps = {
            "whatsapp web": "https://web.whatsapp.com",
            "whatsapp": "whatsapp://",
            "youtube": "https://youtube.com",
            "google": "https://google.com",
            "my website database": "https://server.srymak.com/admin/",
            "my website": "https://srymak.com"
        }
        for app, url in apps.items():
            if app in user_input:
                if "whatsapp" in user_input:
                    os.system(f"start {url}")
                else:
                    webbrowser.open(url)
                return f"Opening {app.capitalize()}!"
        return "Sorry, not listed"

    return ""


def show_alert(alert_message,msg_title="AI Assistant"):
    # Hide the root window, only show the message box
    print("Debug 1....")
    root = tk.Tk()

    print("Debug 1....")
    if alert_message == "":
        print("Error")
        print("Debug 2....")
    else:
        print("Debug 3....")
        messagebox.showinfo(msg_title, alert_message)
    root.destroy()
def truncate_seconds(dt):
    """Returns a new datetime object with seconds and microseconds set to zero."""
    return dt.replace(second=0, microsecond=0)
def remind_me():
    global reminders
    while True:
        current_time = truncate_seconds(datetime.now())
        for i,(task,time) in enumerate(reminders):
            reminder_time = truncate_seconds(datetime.strptime(time,"%Y-%m-%d %H:%M:%S"))
            if reminder_time==current_time:
                print(f"Reminder triggered: {task}")
                remove_from_line(".reminders",i)
                winsound.Beep(3800, 700)
                speak.speak(f"Reminder for {task}")
                show_alert(f"Reminder: {task}")
        sleep(30)
def main():
    prompt_list = [
        'The following is a conversation with an AI assistant (Atul BOT -- NAME.'
        '). The assistant is helpful, creative, clever, and very friendly. The response should be short until it is said to be long,'
        '\n You should also don\'t have to use emoji'
        '\nHuman: Hello',
        '\nAI: Hi there how can I help'
    ]
    reminder_thread=threading.Thread(target=remind_me)
    reminder_thread.start()
    while True:
        user_input = listen.listen()
        if not user_input:
            continue

        response = process_command(user_input)
        if not response:
            response = get_bot_response(user_input, prompt_list)

        print(f'Bot: {response}')
        speak.speak(response)

#"Remind me to take a break in 15 minutes"
#"Remind me to call mom at 6 PM"
#"Set a reminder for tomorrow at 10 AM"
#"Tell me to study in 2 hours"
if __name__ == '__main__':
    main()
