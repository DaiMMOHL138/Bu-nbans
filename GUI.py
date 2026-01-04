import customtkinter as ctk
from tkinter import messagebox
import time
import threading
from GUI_setting import *
import asyncio

from file_watcher import FileWatcher
from watchdog.observers import Observer

from playwright_reg import *

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self,han_key):
        super().__init__()
        self.worker_thread = None
        self.is_running = False

        self.title("VAP FACE REG NOVERIFY")
        self.geometry("1000x600")
        self.iconbitmap('icon.ico')
        self.settings = None   # để lưu dữ liệu từ SettingWindows

        # --- Grid chủ ---
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --- 1. Top Bar ---
        self.top_frame = ctk.CTkFrame(self, height=50, fg_color="#333333")
        self.top_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        self.top_frame.grid_columnconfigure(0, weight=0)
        self.top_frame.grid_columnconfigure(1, weight=1)
        self.top_frame.grid_columnconfigure(2, weight=0)
        self.top_frame.grid_columnconfigure(3, weight=0)

        self.setting_button = ctk.CTkButton(self.top_frame, text="Cấu hình(Setting)", command=self.setting_action)
        self.setting_button.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.time_label = ctk.CTkLabel(self.top_frame, text="", text_color="white")
        self.time_label.grid(row=0, column=2, padx=10, pady=10)

        self.key_label = ctk.CTkLabel(self.top_frame, text=f"Hạn Key:{han_key}", text_color="white")
        self.key_label.grid(row=0, column=3, padx=10, pady=10, sticky="e")

        # --- 2. Control Panel ---
        self.control_frame = ctk.CTkFrame(self, height=50, fg_color="#444444")
        self.control_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)

        self.start_button = ctk.CTkButton(self.control_frame, text="Chạy(Start)", fg_color="#00FF00",
                                          hover_color="#00CC00", text_color="black", command=self.start_action)
        self.start_button.grid(row=0, column=0, padx=5, pady=5)

        self.stop_button = ctk.CTkButton(self.control_frame, text="Dừng(Stop)", fg_color="#FF0000",
                                         hover_color="#CC0000", text_color="white", command=self.stop_action)
        self.stop_button.grid(row=0, column=1, padx=5, pady=5)

        # --- 3. Header table ---
        self.header_frame = ctk.CTkFrame(self, fg_color="#555555")
        self.header_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=5)

        headers = [("STT", "#00BFFF"), ("Name", "#00FFFF"), ("UID", "#F08080"),
                   ("SDT", "#6A5ACD"), ("Pass", "#FF00FF"), ("STATUS", "#FFFF00")]

        for i, (text, color) in enumerate(headers):
            self.header_frame.grid_columnconfigure(i, weight=1)
            cell = ctk.CTkFrame(self.header_frame, fg_color=color)
            cell.grid(row=0, column=i, sticky="nsew", padx=1)
            ctk.CTkLabel(cell, text=text, text_color="black").pack(expand=True, fill="both")

        # --- 4. Scroll content ---
        self.main_content_frame = ctk.CTkScrollableFrame(self, fg_color="#696969")
        self.main_content_frame.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)

        self.rows = []

        # Update time
        self.update_time()

        # Start File Watcher
        self.start_file_watcher("accounts.txt")
        self.load_from_file("accounts.txt")

    # ---------------- TIME LABEL ----------------
    def update_time(self):
        self.time_label.configure(text=f"Time:{time.strftime('%H:%M:%S')}")
        self.after(1000, self.update_time)

    # ---------------- FILE WATCHER ----------------
    def start_file_watcher(self, filepath):
        event_handler = FileWatcher(filepath, self.reload_file_safe)
        self.observer = Observer()
        self.observer.schedule(event_handler, ".", recursive=False)
        thread = threading.Thread(target=self.observer.start, daemon=True)
        thread.start()

    def reload_file_safe(self):
        """Tránh lỗi GUI khi đang update"""
        self.after(100, lambda: self.load_from_file("accounts.txt"))

    # ---------------- LOAD FILE ----------------
    def load_from_file(self, path):
        try:
            with open(path, "r", encoding="utf-8",errors="replace") as f:
                lines = f.read().strip().splitlines()

            for widget in self.main_content_frame.winfo_children():
                widget.destroy()

            self.rows.clear()

            stt = 1
            for line in lines:
                parts = line.split("|")
                if len(parts) < 4:
                    continue

                uid, name, sdt, passwd = parts[0], parts[1], parts[2], parts[3]

                self.add_row(stt)
                row = self.rows[-1]
                row["name"].insert(0, name)
                row["uid"].insert(0, uid)
                row["sdt"].insert(0, sdt)
                row["pass"].insert(0, passwd)
                row["status"].configure(text="Loaded")

                stt += 1

            print(f">>> Reloaded file: {len(lines)} rows")

        except Exception as e:
            print("Error loading file:", e)

    # ---------------- ADD ROW ----------------
    def add_row(self, stt_value):
        row_frame = ctk.CTkFrame(self.main_content_frame, fg_color="#888888")
        row_frame.pack(fill="x", padx=2, pady=2)

        stt = ctk.CTkLabel(row_frame, text=str(stt_value), width=50)
        stt.pack(side="left", fill="y", padx=1)

        name = ctk.CTkEntry(row_frame)
        name.pack(side="left", expand=True, fill="x", padx=1)

        uid = ctk.CTkEntry(row_frame)
        uid.pack(side="left", expand=True, fill="x", padx=1)

        sdt = ctk.CTkEntry(row_frame)
        sdt.pack(side="left", expand=True, fill="x", padx=1)

        passwd = ctk.CTkEntry(row_frame)
        passwd.pack(side="left", expand=True, fill="x", padx=1)

        status = ctk.CTkLabel(row_frame, text="Ready", fg_color="#AAAAAA")
        status.pack(side="left", expand=True, fill="x", padx=1)

        self.rows.append({
            "stt": stt,
            "name": name,
            "uid": uid,
            "sdt": sdt,
            "pass": passwd,
            "status": status
        })

    # ---------------- BUTTON ACTION ----------------
    def run_thread(self):
        proxy_string = self.get_proxy_string()
        print(">>> Using Proxy:", proxy_string)

        self.tut = Main()

        try:
            asyncio.run(self.tut.loop(proxy=proxy_string))
        except Exception as e:
            print("Thread Error:", e)
        finally:
            self.is_running = False
            self.worker_thread = None
            print(">>> Thread stopped")



    def start_action(self):
        if self.is_running:
            messagebox.showwarning("Thông báo", "Task đang chạy rồi!")
            return

        self.is_running = True
        self.worker_thread = threading.Thread(target=self.run_thread, daemon=True)
        self.worker_thread.start()

        messagebox.showinfo("Thông báo", "Đã chạy bot!")

    def stop_action(self):
        if not self.is_running:
            return
        
        messagebox.showinfo("Thông báo", "Đang dừng bot…")

        try:
            self.tut.stop()
        except:
            pass
        
        self.is_running = False

    
    def setting_action(self):
        if hasattr(self, "setting_window") and self.setting_window.winfo_exists():
            self.setting_window.focus()
            return

        self.setting_window = SettingWindow(self)
        
        # Khi cửa sổ setting đóng → lấy dữ liệu
        def on_close():
            if hasattr(self.setting_window, "saved_data"):
                self.settings = self.setting_window.saved_data
                print(">>> SETTINGS UPDATED:", self.settings)

        self.setting_window.protocol("WM_DELETE_WINDOW", on_close)
        self.setting_window.grab_set()

    def get_proxy_string(self):
        if not self.settings:
            return None
        
        host = self.settings.get("proxy_host", "")
        port = self.settings.get("proxy_port", "")
        user = self.settings.get("proxy_user", "")
        pas  = self.settings.get("proxy_pass", "")
        
        if host == "" or port == "":
            return None

        if user and pas:
            return f"{host}:{port}:{user}:{pas}"
        
        return f"{host}:{port}"


if __name__ == "__main__":
    app = App()
    app.mainloop()
