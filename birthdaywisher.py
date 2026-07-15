import time
import pygame
pygame.mixer.init()
pygame.mixer.music.load("wishme.mp3")
from datetime import datetime

#current_hour = datetime.now().strftime("%H")
#print(current_hour)
while True:
    c_time=datetime.now().strftime("%H")
    if c_time=="11":
        pygame.mixer.music.play()
        break
    time.sleep(1)
    
    
