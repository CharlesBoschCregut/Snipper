import json
import os

SNIPPETS_FILE = "snippets.json"


class SnippetManager:
    def __init__(self):
        self.snippets = self.load_snippets()

    def load_snippets(self):
        if os.path.exists(SNIPPETS_FILE):
            with open(SNIPPETS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"Example": "Hello World!"}

    def save_snippets(self):
        with open(SNIPPETS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.snippets, f, indent=4, ensure_ascii=False)

    def add_snippet(self, label, text):
        self.snippets[label] = text
        self.save_snippets()

    def edit_snippet(self, old_label, new_label, new_text):
        if old_label != new_label:
            self.snippets.pop(old_label, None)
        self.snippets[new_label] = new_text
        self.save_snippets()

    def delete_snippet(self, label):
        if label in self.snippets:
            self.snippets.pop(label)
            self.save_snippets()

    def filter_snippets(self, query=""):
        if not query:
            return list(self.snippets.items())
        query = query.lower()
        return [
            (label, text)
            for label, text in self.snippets.items()
            if query in label.lower() or query in text.lower()
        ]