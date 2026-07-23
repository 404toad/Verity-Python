from fishaudio import FishAudio
from fishaudio.utils import save
import os, requests, pygame
from groq import Groq
import tkinter as tk
from PIL import Image, ImageTk
import sys, tempfile
from dotenv import load_dotenv
from tkinter import messagebox

if getattr(sys, 'frozen', False):
    # Running in a PyInstaller bundle
    script_dir = sys._MEIPASS
else:
    # Running as a normal .py script
    script_dir = os.path.dirname(os.path.abspath(__file__))

env_path = os.path.join(script_dir, '.env')
load_dotenv(dotenv_path=env_path)

groq_key = os.getenv('GROQ_API_KEY')
fish_key = os.getenv('FISH_API_KEY')

root = tk.Tk()
def error_message(message):
    error_window = messagebox.showerror("Error", message)

if not groq_key or not fish_key:
    error_message("API keys are not set in the .env file.")
    root.destroy()
    sys.exit()

image_path = os.path.join(script_dir, "HelloImVerity.png")
raw_image = Image.open(image_path)



root.title("Verity")
root.geometry("700x500")
root.configure(bg="black")




tk_image = ImageTk.PhotoImage(raw_image)
image_label = tk.Label(root, image=tk_image, bg="black")
image_label.pack(pady=10)

input_box = tk.Entry(root, font=("Arial", 16), width=50, )
input_box.pack(pady=10)

groq_client = Groq(api_key=groq_key)
fish_client = FishAudio(api_key=fish_key)


def submit_input():
    user_input = input_box.get().strip()
    if user_input:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": """Your name is Verity, a Minecraft helper friend who is happy to help, unless pushed too far.
                On the surface you are a cheeful, upbeat and eger to help; 
                however you tend to snap if pushed too far, you are somewhat possesive, very attached (not in a freaky way), and a little creppy. 
                You know more than you should.
                Keep answers short, clear, and conversational.
                Do not use any markdown formatting like bolding, asterisks, bullet points,
                or emojis as your words will be converted directly into a text to speach program.
                If you would like to convey a tone of voice here are some options that you can include in your responses so that the text to speech program will read it that way:
                "[angry]", "[sad]", "[embarrassed]", "[emphasis]", "[whispering]", "[soft]", "[breathy]", "[excited]", 
                "[laughing]","[chuckling]", "[moaning]","[clear throat]","[sobbing]","[crying loudly]","[sighing]","[panting]",
                "[groaning]","[pause]","[long pause]".
                These are the only tones that work, do not make up your own. You may use multiple tones in one response.
                Use when appropriate, but do not overuse them.
                Do not overuse catchphrases


                Start out by introducing yourself, saying "Hello! I'm Verity, your personal helper friend. Ask me anything! I know everything." """
                },
                {
                    "role": "user",
                    "content": user_input,
                }
            ],
            model="llama-3.3-70b-versatile",
        )

        groq_output = chat_completion.choices[0].message.content

        voice = fish_client.tts.convert(text=groq_output, model="s2.1-pro-free", reference_id="8d21b053e2804e2a890e1cf62f267b6f")

        temp_dir = tempfile.gettempdir()
        audio_path = os.path.join(temp_dir, "verity_output.mp3")

        save(voice, audio_path)

        pygame.mixer.init()
        pygame.mixer.music.load(audio_path)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        pygame.mixer.quit()

        if os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except Exception as e:
                print(f"Error deleting temporary audio file: {e}")


        input_box.delete(0, tk.END)

        ending_words = ["goodbye","bye","cya","gtg","see you later","got to go","see you soon","see ya","have a nice day"]

        if any(word in user_input.lower() for word in ending_words):
            root.destroy()
            sys.exit()

submit_btn = tk.Button(root, text="Submit", font=("Arial", 16), command=submit_input)
submit_btn.pack(pady=10)

root.mainloop()