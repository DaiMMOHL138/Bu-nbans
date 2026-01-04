import customtkinter as ctk
from tkinter import messagebox

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class SettingWindow(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        self.title("Cài đặt")
        self.geometry("400x450")
        self.resizable(False, False)
        self.iconbitmap('icon.ico')

        # --- Frame chính ---
        main_frame = ctk.CTkFrame(self, fg_color="#505050")
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # --- LABEL Device ---
        device_label = ctk.CTkLabel(main_frame, text="Device:", text_color="white", font=("Arial", 16))
        device_label.pack(anchor="w", pady=(10, 5))

        # --- Combobox chọn device ---
        self.device_box = ctk.CTkComboBox(
            main_frame,
            values=["Iphone 12"],
            width=160
        )
        self.device_box.set("Iphone 12")
        self.device_box.pack(anchor="w")

        # ---- Proxy Section ----
        proxy_title = ctk.CTkLabel(main_frame, text="Proxy:", text_color="white", font=("Arial", 16))
        proxy_title.pack(anchor="w", pady=(20, 5))

        # Proxy host
        self.proxy_host = ctk.CTkEntry(main_frame, placeholder_text="IP / Host Proxy")
        self.proxy_host.pack(fill="x", pady=5)

        # Proxy port
        self.proxy_port = ctk.CTkEntry(main_frame, placeholder_text="Port")
        self.proxy_port.pack(fill="x", pady=5)

        # Proxy username
        self.proxy_user = ctk.CTkEntry(main_frame, placeholder_text="Username (nếu có)")
        self.proxy_user.pack(fill="x", pady=5)

        # Proxy password
        self.proxy_pass = ctk.CTkEntry(main_frame, placeholder_text="Password (nếu có)", show="•")
        self.proxy_pass.pack(fill="x", pady=5)

        # --- Spacer ---
        ctk.CTkLabel(main_frame, text="").pack(expand=True)

        # --- Nút Lưu ---
        save_button = ctk.CTkButton(
            main_frame,
            text="Lưu",
            fg_color="#66FFCC",
            text_color="black",
            width=150,
            height=35,
            command=self.save_action
        )
        save_button.pack(pady=10)

        try:
            with open("proxy.txt","r",encoding='utf-8') as f:
                data = f.read()
                end_data = data.split(':')
                self.proxy_host.insert(0,end_data[0])
                self.proxy_port.insert(0,end_data[1])
                self.proxy_user.insert(0,end_data[2])
                self.proxy_pass.insert(0,end_data[3])
        except:
            pass

    def save_action(self):
        self.saved_data = {
            "device": self.device_box.get(),
            "proxy_host": self.proxy_host.get().strip(),
            "proxy_port": self.proxy_port.get().strip(),
            "proxy_user": self.proxy_user.get().strip(),
            "proxy_pass": self.proxy_pass.get().strip(),
        }
        with open("proxy.txt",'w',encoding = "utf-8") as f:
            f.write(f"{self.saved_data.get('proxy_host','')}:{self.saved_data.get('proxy_port','')}:{self.saved_data.get('proxy_user','')}:{self.saved_data.get('proxy_pass','')}")

        messagebox.showinfo("Đã lưu", "Đã lưu cấu hình!")

        if hasattr(self.master, "settings"):
            self.master.settings = self.saved_data
            print(">>> SETTINGS UPDATED:", self.master.settings)

        self.destroy()


# Test chạy riêng
if __name__ == "__main__":
    root = ctk.CTk()
    root.withdraw()
    SettingWindow(root)
    root.mainloop()
