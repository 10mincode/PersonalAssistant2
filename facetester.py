import os
import random
import threading
import time

import cv2
import face_recognition
import pickle
import google.generativeai as genai
import listen
import speak
lock=threading.Lock()
video=cv2.VideoCapture(0)
uuidarray = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890')
genai.configure(api_key="AIzaSyCuJLbDY2AfIZWfntTRVMQPfGsymI67mrY")

model = genai.GenerativeModel('gemini-1.5-flash')
prev_response_time=time.time()
def getuuid(nchar=10):
    random.shuffle(uuidarray)
    uuid = ''.join(uuidarray[:10])
    return uuid
known_encoding=[]
known_names=[]
not_doing=True
def get_knowns():
    for file in os.listdir("face_encodings"):
        with open(f"face_encodings/{file}",'rb') as content:
            loaded_data=pickle.load(content)
            encoding=loaded_data['face_encoding']
            name=loaded_data['name']
            known_encoding.append(list(encoding))
            known_names.append(name)
    print(type(known_encoding[0])) #result 5
known_encoding.clear()
known_names.clear()
get_knowns()
def create_prompt(message: str, pl: list[str]) -> str:
    p_message: str = f'\nHuman: {message}'
    pl.append(message)
    prompt: str = ''.join(pl)
    return prompt
def get_name():
    name = listen.listen()
    times=0
    while name=='' and times<=2:
        if name == '':
            speak.speak("PLease tell your name")
            name = listen.listen()
            if name=='':
                return 'NONAME'
        times+=1
    prompt_list: list[str] = [
        'You are given with some sentences or name if in that names are present then you have to respond the name as `Name: {name}` else respond `NO NAME`']
    prompt = create_prompt(name, prompt_list)
    response = model.generate_content(prompt)
    print(response.text)
    if response.text.startswith("Name:"):
        return response.text.split(":")[1].strip()
    if ("no" in response.text.lower()) & ("name" in response.text.lower()):
        return "NONAME"
    return ''
def recognize_faces(frame):
    global prev_response_time,not_doing
    small_frame=cv2.resize(frame,(0,0),fx=0.5,fy=0.5)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_small)

    if face_locations and not_doing:
        not_doing=False
        # Encode detected face(s)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
        current_time=time.time()
        if current_time-prev_response_time>=5:
            prev_response_time=current_time
            # Compare each detected face encoding with known encodings
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(known_encoding, face_encoding)
                print(matches)
                lock.acquire()
                if True in matches:
                    speak.speak(f"Hi {known_names[matches.index(True)]} How are you.")
                elif False in matches:
                    speak.speak(f"Hey what's your name")
                    name=get_name()
                    if name and name!='NONAME':
                        speak.speak(f"Hi {name}")
                        data={'face_encoding':face_encoding,'name':name}
                        with open(f"face_encodings/{name}_{getuuid()}.fe", 'wb') as newfile:
                            print("Came2")
                            pickle.dump(data, newfile)
                    else:
                        speak.speak("No problem if you dont wanna tell your name")
                lock.release()
                known_encoding.clear()
                known_names.clear()
                get_knowns()
        not_doing=True
exit_requested=False
while not exit_requested:
    _,frame=video.read()
    mythread=threading.Thread(target=recognize_faces,args=(frame.copy(),))
    mythread.start()
    cv2.imshow("Video Capture",frame)

    if (cv2.waitKey(1) & 0xFF) == ord('q'):
        exit_requested=True

video.release()
cv2.destroyAllWindows()
