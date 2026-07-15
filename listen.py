import speech_recognition as sr
r=sr.Recognizer()


def listen() -> str:
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        print("Listening...")
        try:
            # Listen for audio with a timeout of 3 seconds
            audio = r.listen(source, timeout=3)
            print("Recognizing...")
            # Attempt to recognize speech
            try:
                recognized = r.recognize_google(audio)
                print(recognized)
                return recognized
            except sr.UnknownValueError:
                print("Google Speech Recognition could not understand audio")
            except sr.RequestError as e:
                print(f"Could not request results from Google Speech Recognition service; {e}")

        except sr.WaitTimeoutError:
            print("No speech detected within timeout period.")

        # Return empty string if no speech was recognized or timeout occurred
        return ""
if __name__=="__main__":
    listen()