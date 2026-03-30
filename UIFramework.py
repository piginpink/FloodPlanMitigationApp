import tkinter as tk
from config import *

class UIFramework():
    def __init__(self, root):
        root.geometry("1100x700")
        root.resizable(0, 0)
        root.title('Flood Plan Mitigation App')
        root.config(background=selectionbar_color)

        icon = tk.PhotoImage(file='/Users/jessicahou/Documents/ARC-374/Final Project/princetonLogo.png')
        root.iconphoto(True, icon)

        # ---------------- HEADER ------------------------
        self.header = tk.Frame(root, bg=header_color)
        self.header.place(relx=0.3, rely=0, relwidth=0.7, relheight=0.1)

        # Add a title label in the header
        self.header_title = tk.Label(
            self.header, 
            text="Flood Plan Mitigation Application", 
            bg=header_color, 
            fg="white",  # make text visible
            font=("Helvetica", 35, "bold")
        )
        # center the title in the header frame
        self.header_title.place(relx=0.5, rely=0.5, anchor="center")

        # ---------------- SIDEBAR -----------------------
        self.sidebar = tk.Frame(root, bg=sidebar_color)
        self.sidebar.place(relx=0, rely=0, relwidth=0.3, relheight=1)

        # BRANDING FRAME (UNIVERSITY LOGO AND NAME)
        self.brand_frame = tk.Frame(self.sidebar, bg=sidebar_color)
        self.brand_frame.place(relx=0, rely=0, relwidth=1, relheight=0.15)
        self.uni_logo = icon.subsample(3)
        logo = tk.Label(self.brand_frame, image=self.uni_logo, bg=sidebar_color)
        logo.place(x=50, y=5)
        
        # SUBMENU FRAME (FOR PLACING SUBMENUS)
        self.submenu_frame = tk.Frame(self.sidebar, bg=sidebar_color)
        self.submenu_frame.place(relx=0, rely=0.2, relwidth=1, relheight=0.85)

        