import tkinter as tk
from tkinter import messagebox
import pyperclip
import keyboard

from snippet_manager import SnippetManager
from dialogs import snippet_dialog
from tray import TrayIcon


class SnippetApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Snippets")
        self.root.geometry("400x500")
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.manager = SnippetManager()
        self.filtered_snippets = list(self.manager.snippets.items())
        self.selected_index = 0

        self.frame = tk.Frame(self.root)
        self.frame.pack(fill="both", expand=True)

        self.build_ui()

        self.tray = TrayIcon(self.show_window, self.quit_app)
        self.tray.run()

        keyboard.add_hotkey("ctrl+alt+q", self.show_window)

        self.root.withdraw()  # hide on startup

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
        self.search_entry = search_entry

        search_entry.bind("<Down>", self.move_down)
        search_entry.bind("<Up>", self.move_up)
        search_entry.bind("<Return>", self.copy_selected)
        search_entry.bind("<Escape>", lambda e: self.hide_window())

        # Snippets container
        self.list_frame = tk.Frame(self.frame)
        self.list_frame.pack(fill="both", expand=True)

        tk.Button(self.frame, text="➕ New", command=self.add_snippet).pack(fill="x", padx=5, pady=5)

        self.render_snippets()

    # -------------------------
    # Rendering
    # -------------------------
    def render_snippets(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for index, (label, text) in enumerate(self.filtered_snippets):
            selected = index == self.selected_index
            bg_color = "#d0e0ff" if selected else "SystemButtonFace"

            row = tk.Frame(self.list_frame, bg=bg_color)
            row.pack(fill="x", padx=5, pady=2)

            copy_btn = tk.Button(row, text=label, anchor="w", bg=bg_color, relief="raised",
                                 command=lambda t=text: self.copy_snippet(t))
            copy_btn.pack(side="left", fill="x", expand=True)
            copy_btn.bind("<Button-1>", lambda e: self.search_entry.focus_set())

            tk.Button(row, text="✏", width=3, command=lambda l=label: self.edit_snippet(l)).pack(side="left", padx=2)
            tk.Button(row, text="🗑", width=3, command=lambda l=label: self.delete_snippet(l)).pack(side="left")

    # -------------------------
    # Keyboard Navigation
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
    # Filtering
    # -------------------------
    def update_filter(self, *args):
        query = self.search_var.get()
        self.filtered_snippets = self.manager.filter_snippets(query)
        self.selected_index = 0
        self.render_snippets()

    # -------------------------
    # Snippet Actions
    # -------------------------
    def copy_snippet(self, text):
        """
        Copy the snippet text to clipboard.
        If Ctrl is held, also simulate paste.
        """
        pyperclip.copy(text)
        ctrl_held = keyboard.is_pressed("ctrl")

        self.hide_window()

        if ctrl_held:
            # Wait a short delay (100 ms) to let the previous window regain focus
            self.root.after(100, lambda: keyboard.send("ctrl+v"))

    def add_snippet(self):
        label, text = snippet_dialog(self.root, "New Snippet")
        if label and text:
            self.manager.add_snippet(label, text)
            self.update_filter()

    def edit_snippet(self, label):
        current_text = self.manager.snippets[label]
        new_label, new_text = snippet_dialog(self.root, "Edit Snippet", label, current_text)
        if new_label and new_text:
            self.manager.edit_snippet(label, new_label, new_text)
            self.update_filter()

    def delete_snippet(self, label):
        if messagebox.askyesno("Delete", f"Delete '{label}'?"):
            self.manager.delete_snippet(label)
            self.update_filter()

    # -------------------------
    # Window
    # -------------------------
    def show_window(self):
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
    # Quit
    # -------------------------
    def quit_app(self):
        self.root.quit()

    # -------------------------
    # Run
    # -------------------------
    def run(self):
        self.root.mainloop()