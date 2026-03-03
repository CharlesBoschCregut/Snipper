import tkinter as tk
from tkinter import ttk


def center_window(root, window, width, height):
    root.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() // 2) - (width // 2)
    y = root.winfo_y() + (root.winfo_height() // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def snippet_dialog(root, title, label_value="", text_value=""):
    dialog = tk.Toplevel(root)
    dialog.title(title)
    dialog.transient(root)
    dialog.grab_set()

    width, height = 600, 450
    dialog.minsize(500, 350)
    center_window(root, dialog, width, height)

    dialog.columnconfigure(0, weight=1)
    dialog.rowconfigure(2, weight=1)

    tk.Label(dialog, text="Label:").grid(row=0, column=0, sticky="w", padx=10, pady=(10, 0))
    label_entry = tk.Entry(dialog)
    label_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
    label_entry.insert(0, label_value)

    text_frame = tk.Frame(dialog)
    text_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
    text_frame.columnconfigure(0, weight=1)
    text_frame.rowconfigure(0, weight=1)

    text_box = tk.Text(text_frame, wrap="word")
    text_box.grid(row=0, column=0, sticky="nsew")
    text_box.insert("1.0", text_value)

    scrollbar = tk.Scrollbar(text_frame, command=text_box.yview)
    scrollbar.grid(row=0, column=1, sticky="ns")
    text_box.config(yscrollcommand=scrollbar.set)

    result = {"label": None, "text": None}

    button_frame = tk.Frame(dialog)
    button_frame.grid(row=3, column=0, pady=10)

    def save():
        result["label"] = label_entry.get().strip()
        result["text"] = text_box.get("1.0", "end-1c").strip()
        dialog.destroy()

    def cancel():
        dialog.destroy()

    tk.Button(button_frame, text="Save", width=10, command=save).pack(side="left", padx=5)
    tk.Button(button_frame, text="Cancel", width=10, command=cancel).pack(side="left", padx=5)

    dialog.bind("<Control-Return>", lambda e: save())
    dialog.bind("<Escape>", lambda e: cancel())

    label_entry.focus()
    dialog.wait_window()

    return result["label"], result["text"]