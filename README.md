# Floodplain Mitigation Prediction

A desktop application for exploring floodplain mitigation scenarios from map imagery and storm parameters. Built with Python and Tkinter as a project for **ARC374** at Princeton University.

> **Authors:** Ava Daniel, Jessica Hou, Rafael Knispel-Heyworth

Video Demo: https://youtu.be/ZinYf3426yw

## Overview

The app provides a simple graphical interface where a user can:

- Upload a map image (PNG, JPG, GIF, BMP, TIFF)
- Enter two storm parameters — **Wave Height (ft)** and **Rainfall (ft)**
- Submit the inputs to display the map alongside a text summary of the scenario

The interface is organized into a sidebar of controls (upload, prediction prompt, parameter inputs, submit) and a main display area with a **Map Output** canvas and a **Text Output** bar.

## Project Status

This is a course prototype. The user interface is functional, but the flood-prediction model is not yet wired in:

- **Submit** loads and displays the selected image and echoes the entered parameters.
- **Prompt Prediction** is a placeholder — it currently just prints a message where prediction logic is meant to be connected.

## Repository Contents

| File | Description |
| --- | --- |
| `TkinterApp.py` | Application entry point; creates the window and loads the UI. |
| `UIFramework.py` | Defines `UIFramework`, which builds and manages all UI elements and event handlers. |
| `princetonLogo.png` | Logo displayed in the sidebar. |

## Requirements

- Python 3.x
- [Pillow](https://pypi.org/project/Pillow/) (`PIL`)
- Tkinter (bundled with most Python installations)

Install Pillow with:

```bash
pip install Pillow
```

## Running the App

```bash
python TkinterApp.py
```

### Setup notes

A few things in the current source will need attention before it runs cleanly:

1. **Missing `config` module.** `UIFramework.py` starts with `from config import *`, but no `config.py` is included in the repo. Add a `config.py` (even an empty one) or remove that import.

2. **Hardcoded logo path.** The logo is loaded from an absolute path specific to one developer's machine:

   ```python
   icon = tk.PhotoImage(file='/Users/jessicahou/Documents/ARC-374/Final Project/princetonLogo.png')
   ```

   Change this to a relative path so the bundled `princetonLogo.png` loads on any machine:

   ```python
   icon = tk.PhotoImage(file='princetonLogo.png')
   ```

   (The logo failing to load is handled gracefully — the app still runs, just without it.)

3. **Duplicate launch code.** The bottom of `UIFramework.py` also creates a window and calls `mainloop()`. Because `TkinterApp.py` imports this module, that block runs on import and can open a second window. Consider guarding it under `if __name__ == "__main__":` or removing it so `TkinterApp.py` is the single entry point.

## How It Works

`TkinterApp` subclasses `tk.Tk` and instantiates `UIFramework`, which lays out a fixed **1245 × 771** window. The UI is arranged into three regions: a header bar, a sidebar of controls, and the main display area.

- **Map Upload** opens a file dialog; selecting an image enables the **Submit** button.
- **Submit** opens the chosen image, scales it to fit the Map Output area (max 920 × 470), displays it, and writes a summary of the filename and entered parameters to the Text Output bar.
- **Prompt Prediction** is reserved for connecting the prediction model.

## License

No license is currently specified. This is a Princeton ARC374 coursework project; contact the authors before reuse.
