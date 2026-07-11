import tkinter as tk
from tkinter import simpledialog

_root = tk.Tk()
_root.withdraw()


def show_dialog() -> str | None:
    try:
        code = simpledialog.askstring("Введите код", "Введите код:")
    except RuntimeError:
        return None
    if not code:
        return None
    return code
