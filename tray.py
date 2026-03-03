import pystray
from PIL import Image, ImageDraw


class TrayIcon:
    def __init__(self, show_callback, quit_callback):
        self.icon = pystray.Icon(
            "SnippetApp",
            self.create_image(),
            "Snippet App",
            pystray.Menu(
                pystray.MenuItem("Show", lambda: show_callback()),
                pystray.MenuItem("Quit", lambda: quit_callback())
            )
        )

    def run(self):
        import threading
        threading.Thread(target=self.icon.run, daemon=True).start()

    def create_image(self):
        img = Image.new("RGB", (64, 64), "white")
        draw = ImageDraw.Draw(img)
        draw.rectangle((16, 16, 48, 48), fill="black")
        return img