import tkinter as tk
from tkinter import messagebox
import pyperclip
import pystray
from PIL import Image, ImageDraw
import threading
import keyboard
import json
import os

SNIPPETS_FILE = "snippets.json"


class SnippetApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Snippets")
        self.root.geometry("350x450")
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.snippets = self.load_snippets()

        self.frame = tk.Frame(self.root)
        self.frame.pack(fill="both", expand=True)

        self.build_ui()

        self.icon = pystray.Icon(
            "SnippetApp",
            self.create_image(),
            "Snippet App",
            self.create_menu()
        )

        threading.Thread(target=self.icon.run, daemon=True).start()

        keyboard.add_hotkey("ctrl+alt+s", self.show_window)

    # -------------------------
    # UI
    # -------------------------

    def build_ui(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

        for label, text in self.snippets.items():
            row = tk.Frame(self.frame)
            row.pack(fill="x", padx=5, pady=5)

            copy_btn = tk.Button(row, text=label,
                                 command=lambda t=text: self.copy_snippet(t))
            copy_btn.pack(side="left", fill="x", expand=True)

            edit_btn = tk.Button(row, text="✏", width=3,
                                 command=lambda l=label: self.edit_snippet(l))
            edit_btn.pack(side="left", padx=2)

            delete_btn = tk.Button(row, text="🗑", width=3,
                                   command=lambda l=label: self.delete_snippet(l))
            delete_btn.pack(side="left")

        tk.Button(self.frame, text="➕ New",
                  command=self.add_snippet).pack(fill="x", padx=5, pady=10)

    # -------------------------
    # Smart Window Positioning (Main Window)
    # -------------------------

    def show_window(self):
        self.root.update_idletasks()

        mouse_x = self.root.winfo_pointerx()
        mouse_y = self.root.winfo_pointery()

        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = mouse_x + 10
        y = mouse_y + 10

        if x + window_width > screen_width:
            x = screen_width - window_width
        if y + window_height > screen_height:
            y = screen_height - window_height

        x = max(0, x)
        y = max(0, y)

        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.root.deiconify()
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(100, lambda: self.root.attributes("-topmost", False))

    def hide_window(self):
        self.root.withdraw()

    # -------------------------
    # Dialog Centering Logic
    # -------------------------

    def center_dialog_on_parent(self, dialog, width, height):
        self.root.update_idletasks()

        parent_x = self.root.winfo_x()
        parent_y = self.root.winfo_y()
        parent_width = self.root.winfo_width()
        parent_height = self.root.winfo_height()

        x = parent_x + (parent_width // 2) - (width // 2)
        y = parent_y + (parent_height // 2) - (height // 2)

        dialog.geometry(f"{width}x{height}+{x}+{y}")

    # -------------------------
    # Snippet Dialog
    # -------------------------

    def snippet_dialog(self, title, label_value="", text_value=""):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)

        width = 600
        height = 450

        dialog.transient(self.root)
        dialog.grab_set()
        dialog.minsize(500, 350)

        self.center_dialog_on_parent(dialog, width, height)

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

        scrollbar = tk.Scrollbar(text_frame, command=text_box.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")

        text_box.config(yscrollcommand=scrollbar.set)
        text_box.insert("1.0", text_value)

        button_frame = tk.Frame(dialog)
        button_frame.grid(row=3, column=0, pady=10)

        result = {"label": None, "text": None}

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

    # -------------------------
    # Snippet Actions
    # -------------------------

    def copy_snippet(self, text):
        pyperclip.copy(text)
        self.hide_window()

    def add_snippet(self):
        label, text = self.snippet_dialog("New Snippet")
        if not label or not text:
            return
        self.snippets[label] = text
        self.save_snippets()
        self.build_ui()

    def edit_snippet(self, label):
        current_text = self.snippets[label]

        new_label, new_text = self.snippet_dialog(
            "Edit Snippet",
            label_value=label,
            text_value=current_text
        )

        if not new_label or not new_text:
            return

        if new_label != label:
            del self.snippets[label]

        self.snippets[new_label] = new_text
        self.save_snippets()
        self.build_ui()

    def delete_snippet(self, label):
        confirm = messagebox.askyesno("Delete", f"Delete '{label}'?")
        if confirm:
            del self.snippets[label]
            self.save_snippets()
            self.build_ui()

    # -------------------------
    # Persistence
    # -------------------------

    def load_snippets(self):
        if os.path.exists(SNIPPETS_FILE):
            with open(SNIPPETS_FILE, "r") as f:
                return json.load(f)
        return {"Example": "Hello World!"}

    def save_snippets(self):
        with open(SNIPPETS_FILE, "w") as f:
            json.dump(self.snippets, f, indent=4)

    # -------------------------
    # Tray
    # -------------------------

    def create_image(self):
        img = Image.new("RGB", (64, 64), "white")
        d = ImageDraw.Draw(img)
        d.rectangle((16, 16, 48, 48), fill="black")
        return img

    def create_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Show", lambda: self.show_window()),
            pystray.MenuItem("Quit", lambda: self.quit_app())
        )

    def quit_app(self):
        self.icon.stop()
        self.root.quit()

    # -------------------------

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SnippetApp()
    app.run()