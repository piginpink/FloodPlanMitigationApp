import tkinter as tk
from config import *

class UIFramework():
    def __init__(self, root):

        root.geometry("1100x700")
        root.resizable(0, 0)
        root.title('Flood Plan Mitigation App')
        root.config(background=selectionbar_color)

        # icon = tk.PhotoImage(file='images\\WU_logo.png')
        # root.iconphoto(True, icon)

        # ---------------- HEADER ------------------------
        self.header = tk.Frame(root, bg=header_color)
        self.header.place(relx=0.3, rely=0, relwidth=0.7, relheight=0.1)

        # ---------------- SIDEBAR -----------------------
        self.sidebar = tk.Frame(root, bg=sidebar_color)
        self.sidebar.place(relx=0, rely=0, relwidth=0.3, relheight=1)

        # # BRANDING FRAME (UNIVERSITY LOGO AND NAME)
        # self.brand_frame = tk.Frame(self.sidebar, bg=sidebar_color)
        # self.brand_frame.place(relx=0, rely=0, relwidth=1, relheight=0.15)
        # self.uni_logo = icon.subsample(9)
        # logo = tk.Label(self.brand_frame, image=self.uni_logo, bg=sidebar_color)
        # logo.place(x=5, y=20)

        # uni_name = tk.Label(self.brand_frame,
        #                     text='ABC',
        #                     bg=sidebar_color,
        #                     font=("", 15, "bold")
        #                     )
        # uni_name.place(x=55, y=27, anchor="w")

        # uni_name = tk.Label(self.brand_frame,
        #                     text='University',
        #                     bg=sidebar_color,
        #                     font=("", 15, "bold")
        #                     )
        # uni_name.place(x=55, y=60, anchor="w")
        
        # # SUBMENU FRAME (FOR PLACING SUBMENUS)
        # self.submenu_frame = tk.Frame(self.sidebar, bg=sidebar_color)
        # self.submenu_frame.place(relx=0, rely=0.2, relwidth=1, relheight=0.85)