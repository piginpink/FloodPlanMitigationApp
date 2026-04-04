import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
from config import *


class UIFramework():
    def __init__(self, root):
        root.geometry("1245x771")
        root.resizable(0, 0)
        root.title('Floodplain Mitigation Prediction')
        root.config(background="#D9D9D9")

        self.selected_filepath = None

        # loading logo
        try:
            icon = tk.PhotoImage(file='/Users/jessicahou/Documents/ARC-374/Final Project/princetonLogo.png')
            root.iconphoto(True, icon)
            self.uni_logo = icon.subsample(3)
        except Exception:
            icon = None
            self.uni_logo = None

        # ---------------- HEADER (green bar) ------------------------
        self.header = tk.Frame(root, bg="#156415")
        self.header.place(x=239, y=0, width=1006, height=110)

        self.header_title = tk.Label(
            self.header,
            text="Floodplain Mitigation Prediction",
            bg="#156415",
            fg="white",
            font=("Arial", 28, "bold"),
            anchor="w"
        )
        self.header_title.place(x=44, y=18)

        self.header_subtitle = tk.Label(
            self.header,
            text="An ARC374 Assignment by Ava Daniel, Jessica Hou, Rafael Knispel-Heyworth",
            bg="#156415",
            fg="white",
            font=("Arial", 12),
            anchor="w"
        )
        self.header_subtitle.place(x=44, y=62)

        # ---------------- SIDEBAR (olive/green) -----------------------
        self.sidebar = tk.Frame(root, bg="#7B8873")
        self.sidebar.place(x=0, y=0, width=239, height=771)

        # Logo area
        if self.uni_logo:
            logo_label = tk.Label(self.sidebar, image=self.uni_logo, bg="#7B8873")
            logo_label.place(x=23, y=5)

        # --- Map Upload button ---
        self.upload_button = tk.Button(
            self.sidebar,
            text="Map Upload",
            command=self.upload_action,
            bg="black",
            fg="white",
            font=("Arial", 14),
            relief="flat",
            cursor="hand2",
            bd=0,
            highlightthickness=0
        )
        self.upload_button.place(x=24, y=358, width=191, height=38)
        self._make_rounded(self.upload_button, "black")

        # --- Prompt Prediction button ---
        self.prompt_button = tk.Button(
            self.sidebar,
            text="Prompt Prediction",
            command=self.prompt_action,
            bg="black",
            fg="white",
            font=("Arial", 12),
            relief="flat",
            cursor="hand2",
            bd=0,
            highlightthickness=0
        )
        self.prompt_button.place(x=24, y=431, width=191, height=38)
        self._make_rounded(self.prompt_button, "black")

        # File label
        self.file_label = tk.Label(
            self.sidebar,
            text="No file selected",
            bg="#7B8873",
            fg="white",
            font=("Arial", 9),
            wraplength=200,
            justify="left"
        )
        self.file_label.place(x=24, y=395, width=191)

        # --- Wave Height input ---
        self.wave_label = tk.Label(
            self.sidebar,
            text="Wave Height (ft)",
            bg="#022900",
            fg="white",
            font=("Arial", 14),
            anchor="center"
        )
        self.wave_label.place(x=24, y=504, width=191, height=38)

        self.wave_entry = tk.Entry(
            self.sidebar,
            bg="white",
            fg="black",
            font=("Arial", 12),
            relief="flat"
        )
        self.wave_entry.place(x=24, y=546, width=191, height=28)

        # --- Rainfall input ---
        self.rain_label = tk.Label(
            self.sidebar,
            text="Rainfall (ft)",
            bg="#022900",
            fg="white",
            font=("Arial", 14),
            anchor="center"
        )
        self.rain_label.place(x=24, y=577, width=191, height=38)

        self.rain_entry = tk.Entry(
            self.sidebar,
            bg="white",
            fg="black",
            font=("Arial", 12),
            relief="flat"
        )
        self.rain_entry.place(x=24, y=619, width=191, height=28)

        # --- Submit button ---
        self.submit_button = tk.Button(
            self.sidebar,
            text="✔  Submit",
            command=self.submit_action,
            bg="#27ae60",
            fg="white",
            font=("Arial", 13, "bold"),
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.submit_button.place(x=24, y=660, width=191, height=38)

        # ---------------- MAIN DISPLAY AREA (white canvas) -------------
        self.main_frame = tk.Frame(root, bg="#D9D9D9")
        self.main_frame.place(x=239, y=110, width=1006, height=684)

        self.map_output_frame = tk.Frame(self.main_frame, bg="white")
        self.map_output_frame.place(x=28, y=28, width=952, height=520)

        self.map_tag_bg = tk.Frame(self.map_output_frame, bg="black")
        self.map_tag_bg.place(x=10, y=8, width=102, height=20)
        self.map_tag = tk.Label(
            self.map_tag_bg,
            text="Map Output",
            bg="black",
            fg="white",
            font=("Arial", 11, "italic")
        )
        self.map_tag.place(x=0, y=0, width=102, height=20)

        # Placeholder and image label inside map output
        self.placeholder_label = tk.Label(
            self.map_output_frame,
            text="Upload an image and click Submit to display it here.",
            bg="white",
            fg="#888888",
            font=("Arial", 13)
        )
        self.placeholder_label.place(relx=0.5, rely=0.55, anchor="center")

        self.image_label = tk.Label(self.map_output_frame, bg="white")
        self.image_label.place(relx=0.5, rely=0.55, anchor="center")

        self.text_output_bar = tk.Frame(self.main_frame, bg="#ABABAB")
        self.text_output_bar.place(x=0, y=594, width=1006, height=89)

        self.text_tag_bg = tk.Frame(self.text_output_bar, bg="black")
        self.text_tag_bg.place(x=18, y=10, width=102, height=20)
        self.text_tag = tk.Label(
            self.text_tag_bg,
            text="Text Output",
            bg="black",
            fg="white",
            font=("Arial", 11, "italic")
        )
        self.text_tag.place(x=0, y=0, width=102, height=20)

        self.text_output_label = tk.Label(
            self.text_output_bar,
            text="",
            bg="#ABABAB",
            fg="black",
            font=("Arial", 11),
            anchor="w",
            justify="left",
            wraplength=950
        )
        self.text_output_label.place(x=18, y=36, width=970)

    def _make_rounded(self, widget, color):
        """Tkinter doesn't natively support rounded corners; this is a no-op placeholder."""
        pass

    def upload_action(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"), ("All files", "*.*")]
        )
        if filename:
            self.selected_filepath = filename
            short_name = filename.split("/")[-1]
            self.file_label.config(text=f"✔ {short_name}")
            self.submit_button.config(state="normal")
        else:
            self.file_label.config(text="No file selected")
            self.submit_button.config(state="disabled")

    def prompt_action(self):
        """Placeholder for Prompt Prediction action."""
        self.text_output_label.config(text="Prompt Prediction clicked — connect your prediction logic here.")

    def submit_action(self):
        if not self.selected_filepath:
            return

        img = Image.open(self.selected_filepath)
        max_w, max_h = 920, 470
        img.thumbnail((max_w, max_h), Image.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(img)

        self.placeholder_label.place_forget()
        self.image_label.config(image=self.tk_image)

        wave = self.wave_entry.get().strip()
        rain = self.rain_entry.get().strip()
        parts = []
        if wave:
            parts.append(f"Wave Height: {wave} ft")
        if rain:
            parts.append(f"Rainfall: {rain} ft")
        summary = "  |  ".join(parts) if parts else "No parameters entered."
        self.text_output_label.config(text=f"Submitted: {self.selected_filepath.split('/')[-1]}   {summary}")


root = tk.Tk()
app = UIFramework(root)
root.mainloop()