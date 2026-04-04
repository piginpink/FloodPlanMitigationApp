import tkinter as tk
from UIFramework import UIFramework

class TkinterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.ui = UIFramework(self)

def main():
    root = TkinterApp()
    root.mainloop()

if __name__ == "__main__":
    main()

