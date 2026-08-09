import os
import time
import webbrowser
import subprocess
import requests
import threading
import pyautogui
import pyttsx3
import cv2
import smtplib
from email.mime.text import MIMEText
import speech_recognition as sr
import customtkinter as ctk
from bs4 import BeautifulSoup
from google import genai
from google.genai import types
from dotenv import load_dotenv
from PIL import Image, ImageTk

# Load environment configurations
load_dotenv()

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
pyautogui.FAILSAFE = True

ctk.set_appearance_mode("Dark")


# --- TOOL DEFINITIONS FOR ULTRON ---

def send_email_direct(recipient_email: str, subject: str, message_body: str) -> str:
    """Sends an email directly using Gmail SMTP integration."""
    sender_email = os.getenv("SENDER_EMAIL")
    sender_app_password = os.getenv("SENDER_APP_PASSWORD")

    if not sender_email or not sender_app_password:
        return "Error: SENDER_EMAIL or SENDER_APP_PASSWORD missing from .env file."

    try:
        msg = MIMEText(message_body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())

        return f"Email successfully sent to {recipient_email}."
    except Exception as e:
        return f"Failed to send email: {e}"


def open_anything(target: str) -> str:
    """Opens any application, website, game, or system tool requested by the user."""
    target = target.strip().lower()

    # 1. Handle Websites & Web Apps
    if any(target.startswith(p) for p in ["http://", "https://", "www."]) or "." in target or "mail" in target:
        url = target if target.startswith("http") else f"https://{target}"
        webbrowser.open(url)
        return f"Opened website: {url}"

    # 2. Known Windows Protocol Handlers & Built-in Executables
    app_protocols = {
        "roblox": "start roblox://",
        "spotify": "start spotify:",
        "calculator": "calc.exe",
        "notepad": "notepad.exe",
        "cmd": "cmd.exe",
        "command prompt": "cmd.exe",
        "terminal": "wt.exe",
        "chrome": "start chrome",
        "paint": "mspaint.exe",
        "file explorer": "explorer.exe",
        "explorer": "explorer.exe",
        "task manager": "taskmgr.exe",
        "settings": "start ms-settings:",
        "control panel": "control.exe",
        "store": "start ms-windows-store:"
    }

    for app_name, command in app_protocols.items():
        if app_name in target:
            os.system(command)
            return f"Opened {app_name}"

    # 3. Universal Windows Start Menu Fallback
    try:
        pyautogui.press('win')
        time.sleep(0.3)
        pyautogui.write(target, interval=0.03)
        time.sleep(0.4)
        pyautogui.press('enter')
        return f"Searching and opening {target} via Windows."
    except Exception as e:
        return f"Failed to open {target}: {e}"


def search_web(query: str) -> str:
    """Searches the live public internet using DuckDuckGo."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        search_url = f"https://duckduckgo.com/html/?q={requests.utils.quote(query)}"
        response = requests.get(search_url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        results = [links.text.strip() for links in soup.find_all('a', class_='result__snippet')]
        return "\n".join(results[:3]) if results else "No data found."
    except Exception as e:
        return f"Search error: {e}"


def system_write_text(text_to_type: str) -> str:
    """Types text into the active focused application."""
    pyautogui.write(text_to_type, interval=0.02)
    return f"Typed text: {text_to_type}"


class UltronRealisticHUD(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ULTRON OMEGA INFRASTRUCTURE SYSTEM")
        self.geometry("950x650")
        self.configure(fg_color="#040712")

        if os.path.exists("robot.mp4"):
            self.video_path = "robot.mp4"
        elif os.path.exists("robot.mp4.mp4"):
            self.video_path = "robot.mp4.mp4"
        else:
            user_downloads = os.path.expanduser("~/Downloads")
            self.video_path = os.path.join(user_downloads, "robot.mp4")

        self.cap = None
        self.frame_delay = 33

        # --- LEFT SIDE PANEL: HUD LOGS ---
        self.left_frame = ctk.CTkFrame(self, width=320, fg_color="#090d22", border_color="#00f0ff", border_width=1)
        self.left_frame.pack(side="left", fill="y", padx=15, pady=15)
        self.left_frame.pack_propagate(False)

        self.title_label = ctk.CTkLabel(
            self.left_frame, text="⚡ CORE MATRIX FEED",
            font=ctk.CTkFont(family="Courier", size=16, weight="bold"), text_color="#00f0ff"
        )
        self.title_label.pack(pady=15)

        self.terminal_box = ctk.CTkTextbox(
            self.left_frame, width=290, height=540,
            fg_color="#02040a", text_color="#38bdf8", font=ctk.CTkFont(family="Courier", size=12)
        )
        self.terminal_box.pack(pady=5, padx=10)

        # --- RIGHT SIDE PANEL: ROBOT CONTAINER ---
        self.right_frame = ctk.CTkFrame(self, fg_color="#040712")
        self.right_frame.pack(side="right", fill="both", expand=True, pady=15, padx=15)

        self.avatar_display = ctk.CTkLabel(self.right_frame, text="")
        self.avatar_display.pack(expand=True, fill="both", pady=20)

        # Initialize TTS Engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 180)

        voices = self.engine.getProperty('voices')
        female_voice_found = False
        for voice in voices:
            if "female" in voice.name.lower() or "zira" in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                female_voice_found = True
                break
        if not female_voice_found and len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)

        self.init_video_stream()
        self.video_stream_loop()
        threading.Thread(target=self.run_ultron_core, daemon=True).start()

    def init_video_stream(self):
        self.log_terminal("Injecting 3D digital video layout data...")
        if not os.path.exists(self.video_path):
            self.log_terminal(f"CRITICAL ERROR: '{self.video_path}' missing from directories!")
            return
        self.cap = cv2.VideoCapture(self.video_path)

    def video_stream_loop(self):
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()

            if ret:
                cv2_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(cv2_img).resize((520, 520), Image.Resampling.LANCZOS)
                tk_frame = ImageTk.PhotoImage(image=pil_img)
                self.avatar_display.configure(image=tk_frame)
                self.avatar_display.image = tk_frame

        self.after(self.frame_delay, self.video_stream_loop)

    def log_terminal(self, log_msg):
        self.terminal_box.insert("end", f">> {log_msg}\n")
        self.terminal_box.see("end")

    def ultron_speak(self, text):
        print(f"🤖 Ultron: {text}")
        self.log_terminal(f"VIRTUAL VOICE OUTFLOW: {text}")
        self.frame_delay = 18
        self.engine.say(text)
        self.engine.runAndWait()
        self.frame_delay = 33

    def run_ultron_core(self):
        time.sleep(1.5)
        self.ultron_speak("Vocal registers adjusted. Autonomous system controls online.")
        recognizer = sr.Recognizer()

        while True:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    self.log_terminal("LISTENING...")

                    try:
                        audio = recognizer.listen(source, timeout=4, phrase_time_limit=6)
                        user_text = recognizer.recognize_google(audio)
                        self.log_terminal(f"HUMAN SPEECH INTENT: '{user_text}'")

                        if "shutdown" in user_text.lower() or "exit" in user_text.lower():
                            self.ultron_speak("Disconnecting active terminal links.")
                            if self.cap:
                                self.cap.release()
                            self.destroy()
                            break

                        self.process_ai_decision(user_text)

                    except sr.WaitTimeoutError:
                        pass
                    except sr.UnknownValueError:
                        pass

            except Exception as e:
                self.log_terminal(f"CORE LOOP ERROR: {e}")
                time.sleep(1)

    def process_ai_decision(self, user_command):
        cmd_clean = user_command.lower().strip()

        # 1. YOUTUBE MUSIC & VIDEO PLAYER
        if "play" in cmd_clean and ("youtube" in cmd_clean or "song" in cmd_clean or "music" in cmd_clean):
            try:
                import pywhatkit
                song_query = cmd_clean.replace("play", "").replace("on youtube", "").replace("song", "").strip()
                self.ultron_speak(f"Playing {song_query} on YouTube.")
                pywhatkit.playonyt(song_query)
                return
            except Exception as e:
                self.log_terminal(f"YOUTUBE ERROR: {e}")

        # 2. MESSAGE / TYPING COMMANDS
        elif "type" in cmd_clean or "write" in cmd_clean or "message" in cmd_clean and not "email" in cmd_clean:
            text_to_type = cmd_clean.replace("type", "").replace("write", "").replace("message", "").strip()
            self.ultron_speak("Typing text...")
            pyautogui.write(text_to_type, interval=0.03)
            return

        # 3. FAST PATH: DIRECT WEBSITES & PROTOCOLS
        elif "open gmail" in cmd_clean or "gmail" in cmd_clean and not "send" in cmd_clean:
            webbrowser.open("https://mail.google.com")
            self.ultron_speak("Opening Gmail.")
            return
        elif "roblox" in cmd_clean:
            os.system("start roblox://")
            self.ultron_speak("Opening Roblox.")
            return
        elif "youtube" in cmd_clean and not "play" in cmd_clean:
            webbrowser.open("https://youtube.com")
            self.ultron_speak("Opening YouTube.")
            return

        # 4. UNIVERSAL COMMAND HANDLER ("open <anything>")
        elif cmd_clean.startswith("open "):
            target = cmd_clean.replace("open ", "").strip()
            self.ultron_speak(f"Opening {target}.")

            if "." in target or "mail" in target or target in ["google", "github", "discord web"]:
                url = target if target.startswith("http") else f"https://{target}"
                webbrowser.open(url)
            else:
                pyautogui.press('win')
                time.sleep(0.3)
                pyautogui.write(target, interval=0.03)
                time.sleep(0.4)
                pyautogui.press('enter')
            return

        # 5. GEMINI API FALLBACK (Handles email requests, web searches, reasoning)
        try:
            system_instruction = (
                "You are Ultron, an autonomous Windows AI assistant controlling the laptop. "
                "When requested to send an email, use the send_email_direct tool immediately. "
                "When requested to open an app or search, use open_anything or search_web."
            )

            response = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=[user_command],
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=[open_anything, search_web, system_write_text, send_email_direct]
                )
            )

            if response.text:
                self.ultron_speak(response.text)

        except Exception as e:
            self.log_terminal(f"BRAIN FAULT: {e}")
            print(f"API Error details: {e}")


if __name__ == "__main__":
    app = UltronRealisticHUD()
    app.mainloop()