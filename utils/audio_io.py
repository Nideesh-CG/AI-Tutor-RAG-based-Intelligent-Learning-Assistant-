import pyttsx3

def speak_text_to_file(text, out_path="response.mp3"):
    try:
        engine = pyttsx3.init()
        engine.save_to_file(text, out_path)
        engine.runAndWait()
        return out_path
    except Exception as e:
        print("TTS error:", e)
        return None
