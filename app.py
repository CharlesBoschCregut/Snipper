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
        self.root.geometry("400x500")
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.snippets = self.load_snippets()
        self.filtered_snippets = list(self.snippets.items())
        self.selected_index = 0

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
        keyboard.add_hotkey("ctrl+alt+q", self.show_window)

        self.root.withdraw() #hide window on startup

    # -------------------------
    # UI
    # -------------------------

    def build_ui(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

        # Search bar
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.update_filter)

        search_entry = tk.Entry(self.frame, textvariable=self.search_var)
        search_entry.pack(fill="x", padx=5, pady=5)

        search_entry.bind("<Down>", self.move_down)
        search_entry.bind("<Up>", self.move_up)
        search_entry.bind("<Return>", self.copy_selected)
        search_entry.bind("<Escape>", lambda e: self.hide_window())

        self.search_entry = search_entry

        # Snippet list frame
        self.list_frame = tk.Frame(self.frame)
        self.list_frame.pack(fill="both", expand=True)

        tk.Button(self.frame, text="➕ New",
                  command=self.add_snippet).pack(fill="x", padx=5, pady=5)

        self.render_snippets()

    # -------------------------
    # Rendering
    # -------------------------

    def render_snippets(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for index, (label, text) in enumerate(self.filtered_snippets):
            selected = (index == self.selected_index)
            bg_color = "#d0e0ff" if selected else "SystemButtonFace"

            row = tk.Frame(self.list_frame, bg=bg_color)
            row.pack(fill="x", padx=5, pady=2)

            copy_btn = tk.Button(
                row,
                text=label,
                anchor="w",
                bg=bg_color,
                relief="raised",
                command=lambda t=text: self.copy_snippet(t)
            )
            copy_btn.pack(side="left", fill="x", expand=True)
            # Keep focus on search entry when clicking
            copy_btn.bind("<Button-1>", lambda e: self.search_entry.focus_set())

            tk.Button(row, text="✏", width=3,
                      command=lambda l=label: self.edit_snippet(l)).pack(side="left", padx=2)
            tk.Button(row, text="🗑", width=3,
                      command=lambda l=label: self.delete_snippet(l)).pack(side="left")

    # -------------------------
    # Arrow Key Navigation
    # -------------------------

    def move_down(self, event=None):
        if self.filtered_snippets:
            self.selected_index = min(self.selected_index + 1, len(self.filtered_snippets) - 1)
            self.render_snippets()
        return "break"

    def move_up(self, event=None):
        if self.filtered_snippets:
            self.selected_index = max(self.selected_index - 1, 0)
            self.render_snippets()
        return "break"

    def copy_selected(self, event=None):
        if self.filtered_snippets:
            _, text = self.filtered_snippets[self.selected_index]
            self.copy_snippet(text)

    # -------------------------
    # Instant Search
    # -------------------------

    def update_filter(self, *args):
        query = self.search_var.get().lower()

        if not query:
            self.filtered_snippets = list(self.snippets.items())
        else:
            self.filtered_snippets = [
                (label, text)
                for label, text in self.snippets.items()
                if query in label.lower() or query in text.lower()
            ]

        self.selected_index = 0
        self.render_snippets()

    # -------------------------
    # Smart Window Positioning
    # -------------------------

    def show_window(self):
        self.root.update_idletasks()

        mouse_x = self.root.winfo_pointerx()
        mouse_y = self.root.winfo_pointery()

        w = self.root.winfo_width()
        h = self.root.winfo_height()

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        x = mouse_x + 10
        y = mouse_y + 10

        if x + w > screen_w:
            x = screen_w - w
        if y + h > screen_h:
            y = screen_h - h

        x = max(0, x)
        y = max(0, y)

        self.root.geometry(f"{w}x{h}+{x}+{y}")

        self.root.deiconify()
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(100, lambda: self.root.attributes("-topmost", False))

        self.search_var.set("")
        self.selected_index = 0
        self.search_entry.focus_set()

    def hide_window(self):
        self.root.withdraw()

    # -------------------------
    # Snippet Dialog (Centered)
    # -------------------------

    def center_dialog(self, dialog, width, height):
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (width // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")

    def snippet_dialog(self, title, label_value="", text_value=""):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.grab_set()

        width, height = 600, 450
        dialog.minsize(500, 350)
        self.center_dialog(dialog, width, height)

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
        self.update_filter()

    def edit_snippet(self, label):
        current_text = self.snippets[label]
        new_label, new_text = self.snippet_dialog("Edit Snippet", label, current_text)

        if not new_label or not new_text:
            return

        if new_label != label:
            del self.snippets[label]

        self.snippets[new_label] = new_text
        self.save_snippets()
        self.update_filter()

    def delete_snippet(self, label):
        confirm = messagebox.askyesno("Delete", f"Delete '{label}'?")
        if confirm:
            del self.snippets[label]
            self.save_snippets()
            self.update_filter()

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