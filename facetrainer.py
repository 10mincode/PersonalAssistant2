import pickle

import cv2
import face_recognition
import os
import random

uuidarray = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890')


def getuuid(nchar=10):
    random.shuffle(uuidarray)
    uuid = ''.join(uuidarray[:10])
    return uuid


for file in os.listdir("preknown_faces"):
    filen=f'preknown_faces/{file}'
    print(f"Came0 {filen} {os.path.isfile(filen)}")
    if os.path.isfile(filen) and file.endswith(".jpeg"):
        print("Came1")
        img = cv2.cvtColor(cv2.imread(filen), cv2.COLOR_BGR2RGB)
        encoding = face_recognition.face_encodings(img)[0]
        data = {"face_encoding": encoding, "name": file[:-5]}

        with open(f"face_encodings/{file[:-5]}_{getuuid()}.fe", 'wb') as newfile:
            print("Came2")
            pickle.dump(data,newfile)