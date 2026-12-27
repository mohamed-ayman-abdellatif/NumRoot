import ctypes
import tkinter as tk
from gui import NumRootApp


def enable_high_dpi():
    """Enable crisp high-DPI text and graphics on Windows."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main():
    enable_high_dpi()
    root = tk.Tk()
    NumRootApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
