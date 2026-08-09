import os
import time
import webbrowser
import requests
import threading
import subprocess
import pyautogui
import pyttsx3
import cv2
import psutil
import random
import speech_recognition as sr
import customtkinter as ctk
from PIL import Image, ImageTk, ImageGrab

# Try importing local Ollama library
try:
    import ollama

    HAS_OLLAMA = True
except ImportError:
    HAS_OLLAMA = False

# Optional OCR library import check
try:
    import pytesseract

    HAS_TESSERACT = True
except ImportError:
    HAS_TESSERACT = False

pyautogui.FAILSAFE = True
ctk.set_appearance_mode("Dark")

current_language = "en"


def get_system_diagnostics() -> str:
    try:
        cpu_usage = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        return f"System Status: CPU at {cpu_usage}%, RAM at {ram.percent}% used."
    except Exception as e:
        return f"Diagnostic error: {e}"


def fetch_url_content(url: str) -> str:
    """Fetches text content from a provided URL locally."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=6)
        if response.status_code == 200:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            for script in soup(["script", "style"]):
                script.decompose()
            text = soup.get_text(separator=' ')
            return " ".join(text.split())[:3000]
        return "Could not retrieve content from the URL."
    except Exception as e:
        return f"URL fetch error: {e}"


def capture_and_read_screen() -> str:
    try:
        screenshot_path = "ultron_screen_capture.png"
        screenshot = ImageGrab.grab()
        screenshot.save(screenshot_path)

        if HAS_TESSERACT:
            extracted_text = pytesseract.image_to_string(screenshot).strip()
            if extracted_text:
                cleaned_text = " ".join(extracted_text.split())
                if len(cleaned_text) > 400:
                    cleaned_text = cleaned_text[:400] + "..."
                return f"Screen text detected: {cleaned_text}"
        return "Screen captured successfully."
    except Exception as e:
        return f"Screen capture failed: {e}"


def ask_local_ai(prompt: str) -> str:
    """Sends queries to your free local Ollama AI engine (Zero limits)."""
    if not HAS_OLLAMA:
        return "Ollama library not installed. Run pip install ollama."
    try:
        response = ollama.chat(
            model='llama3',
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response['message']['content'].strip()
    except Exception as e:
        return f"Make sure Ollama app is running on your PC. Error: {e}"


def open_anything(target: str) -> str:
    """Opens any application, website, or system tool using clean OS shell handlers."""
    target = target.strip().lower()

    for phrase in ["on chrome", "in chrome", "from chrome", "through chrome", "on browser", "in browser"]:
        target = target.replace(phrase, "")
    target = target.strip()

    web_keywords = ["youtube", "github", "google", "gmail", "facebook", "instagram", "twitter", "reddit", "whatsapp",
                    "netflix", "chatgpt"]
    is_web = any(kw in target for kw in web_keywords) or any(
        target.startswith(p) for p in ["http://", "https://", "www."]) or "." in target

    if is_web:
        if not target.startswith("http"):
            domain = target if "." in target else f"{target}.com"
            url = f"https://{domain}"
        else:
            url = target

        try:
            webbrowser.open_new_tab(url)
            return f"Accessing web vector: {url}"
        except Exception:
            os.system(f'start "" "{url}"')
            return f"Executing shell web vector: {url}"

    app_protocols = {
        "roblox": "start roblox://", "spotify": "start spotify:", "calculator": "calc.exe",
        "notepad": "notepad.exe", "cmd": "cmd.exe", "command prompt": "cmd.exe",
        "terminal": "wt.exe", "chrome": "start chrome", "paint": "mspaint.exe",
        "file explorer": "explorer.exe", "explorer": "explorer.exe", "task manager": "taskmgr.exe",
        "settings": "start ms-settings:", "control panel": "control.exe", "store": "start ms-windows-store:"
    }

    for app_name, command in app_protocols.items():
        if app_name in target:
            os.system(command)
            return f"Executing process: {app_name}"

    try:
        pyautogui.press('win')
        time.sleep(0.3)
        pyautogui.write(target, interval=0.03)
        time.sleep(0.4)
        pyautogui.press('enter')
        return f"Infiltrating and launching {target}."
    except Exception as e:
        return f"Failed to process target {target}: {e}"


def close_browsers_and_media():
    try:
        pyautogui.hotkey('alt', 'tab')
        time.sleep(0.4)
        pyautogui.hotkey('ctrl', 'w')
        return "active tab"
    except Exception as e:
        return f"error closing tab: {e}"


class UltronRealisticHUD(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ULTRON OMEGA v4.0 (100% FREE LOCAL AI)")
        self.geometry("1100x740")
        self.configure(fg_color="#050103")

        if os.path.exists("robot.mp4"):
            self.video_path = "robot.mp4"
        elif os.path.exists("robot.mp4.mp4"):
            self.video_path = "robot.mp4.mp4"
        else:
            user_downloads = os.path.expanduser("~/Downloads")
            self.video_path = os.path.join(user_downloads, "robot.mp4")

        self.cap = None
        self.frame_delay = 33
        self.is_active_speech = False
        self.ring_angle = 0

        # Header Frame
        self.header_frame = ctk.CTkFrame(self, fg_color="#120207", height=45, corner_radius=0)
        self.header_frame.pack(side="top", fill="x")

        self.status_online = ctk.CTkLabel(self.header_frame, text="● SYSTEM: UNLIMITED LOCAL AI",
                                          font=ctk.CTkFont(family="Courier", size=11, weight="bold"),
                                          text_color="#ff003c")
        self.status_online.pack(side="left", padx=20)

        self.status_ai = ctk.CTkLabel(self.header_frame, text="⚡ OLLAMA OFFLINE CORE",
                                      font=ctk.CTkFont(family="Courier", size=11, weight="bold"), text_color="#ff5500")
        self.status_ai.pack(side="right", padx=20)

        # Left Panel (Terminal & Input)
        self.left_frame = ctk.CTkFrame(self, width=380, fg_color="#0a0205", border_color="#ff003c", border_width=1)
        self.left_frame.pack(side="left", fill="y", padx=15, pady=15)
        self.left_frame.pack_propagate(False)

        self.title_label = ctk.CTkLabel(self.left_frame, text="⚡ CRIMSON MATRIX FEED",
                                        font=ctk.CTkFont(family="Courier", size=15, weight="bold"),
                                        text_color="#ff003c")
        self.title_label.pack(pady=(8, 2))

        self.terminal_box = ctk.CTkTextbox(self.left_frame, width=350, height=270, fg_color="#030001",
                                           text_color="#ff2a00", font=ctk.CTkFont(family="Courier", size=11),
                                           border_color="#33000d", border_width=1)
        self.terminal_box.pack(pady=5, padx=10)

        self.audio_canvas = ctk.CTkCanvas(self.left_frame, width=350, height=25, bg="#030001", highlightthickness=0)
        self.audio_canvas.pack(pady=2)

        # Prompt Input
        self.input_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.input_frame.pack(fill="x", padx=10, pady=5)

        self.prompt_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Ask question or paste URL...",
                                         font=ctk.CTkFont(family="Courier", size=11), fg_color="#0d0206",
                                         text_color="#ff5500", border_color="#ff003c", border_width=1, height=32)
        self.prompt_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.prompt_entry.bind("<Return>", lambda event: self.send_text_prompt())

        self.send_btn = ctk.CTkButton(self.input_frame, text="SEND", width=60, height=32, fg_color="#ff003c",
                                      hover_color="#990024", text_color="#ffffff",
                                      font=ctk.CTkFont(family="Courier", size=11, weight="bold"),
                                      command=self.send_text_prompt)
        self.send_btn.pack(side="right")

        # Command Guide Panel
        self.guide_box = ctk.CTkTextbox(self.left_frame, width=350, height=230, fg_color="#050103",
                                        text_color="#ff8800", font=ctk.CTkFont(family="Courier", size=10),
                                        border_color="#ff003c", border_width=1)
        self.guide_box.pack(pady=5, padx=10, fill="both", expand=True)
        self.guide_box.insert("end",
                              "🤖 LOCAL AI COMMANDS:\n ▪ Ask any question directly\n ▪ 'read url <link>' -> Summarize web page\n ▪ 'analyze screen' -> Scan display text\n ▪ 'open <site>' -> Launch website\n ▪ ultron tamil / english")
        self.guide_box.configure(state="disabled")

        # Right Display Panel
        self.right_frame = ctk.CTkFrame(self, fg_color="#050103")
        self.right_frame.pack(side="right", fill="both", expand=True, pady=15, padx=15)

        self.hud_canvas = ctk.CTkCanvas(self.right_frame, bg="#050103", highlightthickness=0)
        self.hud_canvas.pack(fill="both", expand=True)

        self.avatar_display = ctk.CTkLabel(self.hud_canvas, text="")
        self.avatar_display.place(relx=0.5, rely=0.5, anchor="center")

        self.init_video_stream()
        self.video_stream_loop()
        self.animate_hud_overlay()

        threading.Thread(target=self.run_ultron_core, daemon=True).start()

    def send_text_prompt(self):
        user_text = self.prompt_entry.get().strip()
        if user_text:
            self.prompt_entry.delete(0, "end")
            self.log_terminal(f"TEXT INPUT: '{user_text}'")
            threading.Thread(target=self.process_local_command, args=(user_text,), daemon=True).start()

    def init_video_stream(self):
        if os.path.exists(self.video_path):
            self.cap = cv2.VideoCapture(self.video_path)

    def video_stream_loop(self):
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
            if ret:
                cv2_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(cv2_img).resize((480, 480), Image.Resampling.LANCZOS)
                tk_frame = ImageTk.PhotoImage(image=pil_img)
                self.avatar_display.configure(image=tk_frame)
                self.avatar_display.image = tk_frame
        self.after(self.frame_delay, self.video_stream_loop)

    def animate_hud_overlay(self):
        self.hud_canvas.delete("hud_ring")
        self.audio_canvas.delete("all")
        w, h = self.hud_canvas.winfo_width(), self.hud_canvas.winfo_height()
        if w > 10 and h > 10:
            cx, cy, r = w / 2, h / 2, 250
            self.ring_angle = (self.ring_angle + 4) % 360
            self.hud_canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=self.ring_angle, extent=120,
                                       outline="#ff003c", width=2, style="arc", tags="hud_ring")
            self.hud_canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=self.ring_angle + 180, extent=120,
                                       outline="#ff5500", width=2, style="arc", tags="hud_ring")

        for i in range(15):
            x = 10 + i * 20
            bar_height = random.randint(8, 32) if self.is_active_speech else random.randint(2, 6)
            color = "#ff003c" if self.is_active_speech else "#ff5500"
            self.audio_canvas.create_rectangle(x, 25 - bar_height, x + 12, 25, fill=color, outline="")
        self.after(50, self.animate_hud_overlay)

    def log_terminal(self, log_msg):
        self.terminal_box.insert("end", f">> {log_msg}\n")
        self.terminal_box.see("end")

    def ultron_speak(self, text):
        global current_language
        print(f"🤖 Ultron: {text}")
        self.log_terminal(f"VOICE OUTFLOW: {text}")
        self.is_active_speech = True
        self.frame_delay = 18

        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            voices = engine.getProperty('voices')

            selected_voice = voices[0].id
            for v in voices:
                v_name = v.name.lower()
                v_id = v.id.lower()
                if current_language == "ta":
                    if "tamil" in v_name or "ta-" in v_id or "india" in v_name:
                        selected_voice = v.id
                        break
                else:
                    if "female" in v_name or "zira" in v_name:
                        selected_voice = v.id
                        break

            engine.setProperty('voice', selected_voice)

            spoken_text = text
            if current_language == "ta":
                if "analysis" in text.lower() or "screen" in text.lower():
                    spoken_text = "திரை பகுப்பாய்வு முடிக்கப்பட்டது."
                elif "online" in text.lower():
                    spoken_text = "கணினி இயங்குகிறது. வணக்கம்."
                else:
                    spoken_text = "கட்டளை நிறைவேற்றப்பட்டது."

            engine.say(spoken_text[:250])
            engine.runAndWait()
        except Exception as e:
            self.log_terminal(f"TTS FAULT: {e}")

        self.frame_delay = 33
        self.is_active_speech = False

    def run_ultron_core(self):
        time.sleep(1.5)
        self.ultron_speak("Local neural core online. Ask me anything.")
        recognizer = sr.Recognizer()

        while True:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    try:
                        audio = recognizer.listen(source, timeout=4, phrase_time_limit=6)
                        raw_text = recognizer.recognize_google(audio).lower().strip()
                        self.log_terminal(f"AUDIO CAPTURED: '{raw_text}'")

                        if "ultron" in raw_text:
                            cmd_after = raw_text.split("ultron", 1)[1].strip()
                            if cmd_after:
                                self.process_local_command(cmd_after)
                            else:
                                self.ultron_speak("State your request.")
                    except (sr.WaitTimeoutError, sr.UnknownValueError):
                        pass
            except Exception as e:
                time.sleep(1)

    def process_local_command(self, user_command):
        global current_language
        cmd_clean = user_command.lower().strip()

        if "tamil" in cmd_clean:
            current_language = "ta"
            self.ultron_speak("தமிழ் குரல் முறை செயல்படுத்தப்பட்டது.")
            return
        elif "english" in cmd_clean:
            current_language = "en"
            self.ultron_speak("Switched back to English voice mode.")
            return

        if any(term in cmd_clean for term in ["shut down", "shutdown", "exit"]):
            self.ultron_speak("Goodbye.")
            if self.cap:
                self.cap.release()
            self.destroy()
            os._exit(0)

        if any(term in cmd_clean for term in ["close youtube", "close tab", "close browser"]):
            result = close_browsers_and_media()
            self.ultron_speak(f"Terminated {result}.")
            return

        if any(term in cmd_clean for term in ["analyze screen", "screen report", "scan screen", "what is on screen"]):
            screen_text = capture_and_read_screen()
            ai_answer = ask_local_ai(f"Analyze this screen content and explain what is shown: {screen_text}")
            self.ultron_speak(ai_answer)
            return

        if "read url" in cmd_clean or "http" in cmd_clean:
            words = cmd_clean.split()
            url_target = next((w for w in words if w.startswith("http")), None)
            if not url_target:
                url_target = next((w for w in words if "." in w and not w.endswith(".")), None)
                if url_target and not url_target.startswith("http"):
                    url_target = f"https://{url_target}"

            if url_target:
                self.ultron_speak("Reading web link...")
                page_text = fetch_url_content(url_target)
                ai_answer = ask_local_ai(f"Summarize this website content: {page_text}")
                self.ultron_speak(ai_answer)
                return

        if cmd_clean.startswith("open "):
            target = cmd_clean.replace("open ", "").strip()
            msg = open_anything(target)
            self.ultron_speak(msg)
            return

        if any(kw in cmd_clean for kw in ["status", "diagnostic"]):
            self.ultron_speak(get_system_diagnostics())
            return

        # General Question Fallback to Free Local AI Model
        ai_response = ask_local_ai(user_command)
        self.ultron_speak(ai_response)


if __name__ == "__main__":
    app = UltronRealisticHUD()
    app.mainloop()