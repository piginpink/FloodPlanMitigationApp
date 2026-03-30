import tkinter as tk
from UIFramework import UIFramework

class TkinterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.ui = UIFramework(self)

root = TkinterApp()
root.mainloop()