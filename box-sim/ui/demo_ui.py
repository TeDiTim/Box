import tkinter as tk
from PIL import Image, ImageTk  # Pillow
import pathlib


class DemoUI:
    def __init__(self, bus, window_title="Audiobox (Demo)"):
        self.bus = bus
        self.root = tk.Tk()
        self.root.title(window_title)

        # Health-Anzeige
        self.health_var = tk.StringVar(value="🔴 Server: offline")
        tk.Label(self.root, textvariable=self.health_var, font=("Arial", 11)).pack(
            pady=(4, 8)
        )

        # Top: Cover
        self.cover_lbl = tk.Label(self.root)
        self.cover_lbl.pack(padx=12, pady=(12, 6))

        # Titel + Volume
        self.title_var = tk.StringVar(value="—")
        self.vol_var = tk.StringVar(value="Vol: --%")
        tk.Label(self.root, textvariable=self.title_var, font=("Arial", 14)).pack()
        tk.Label(self.root, textvariable=self.vol_var, font=("Arial", 11)).pack(
            pady=(0, 8)
        )

        # Buttons
        row1 = tk.Frame(self.root)
        row1.pack(pady=4)
        tk.Button(
            row1, text="◄ Prev", width=10, command=lambda: bus.emit("track:prev")
        ).pack(side=tk.LEFT, padx=3)
        tk.Button(
            row1, text="⏯ Press", width=10, command=lambda: bus.emit("btn:press")
        ).pack(side=tk.LEFT, padx=3)
        tk.Button(
            row1, text="Hold ⏹", width=10, command=lambda: bus.emit("btn:hold")
        ).pack(side=tk.LEFT, padx=3)
        tk.Button(
            row1, text="Next ►", width=10, command=lambda: bus.emit("track:next")
        ).pack(side=tk.LEFT, padx=3)

        row2 = tk.Frame(self.root)
        row2.pack(pady=4)
        tk.Button(
            row2, text="Vol +", width=10, command=lambda: bus.emit("vol:+1")
        ).pack(side=tk.LEFT, padx=3)
        tk.Button(
            row2, text="Vol −", width=10, command=lambda: bus.emit("vol:-1")
        ).pack(side=tk.LEFT, padx=3)

        # Event-Listener
        bus.on("track:changed", self._on_track)
        bus.on("vol:changed", self._on_vol)
        bus.on("health:update", self._on_health)

        # Image-Cache verhindern, dass GC das Bild killt
        self._tk_img = None

        # ... bestehendes UI ...
        self.auth_var = tk.StringVar(value="🔑 Auth: unknown")
        self.health_var = tk.StringVar(value="🔴 Server: offline")
        tk.Label(self.root, textvariable=self.auth_var).pack()
        tk.Label(self.root, textvariable=self.health_var).pack()

        bus.on("auth:updated", lambda d: self.auth_var.set("🟢 Auth: ok"))
        bus.on("auth:error", lambda e: self.auth_var.set("🔴 Auth: error"))
        bus.on(
            "health:update",
            lambda ok: self.health_var.set(
                "🟢 Server: online" if ok else "🔴 Server: offline"
            ),
        )

    def _on_health(self, ok):
        self.health_var.set("🟢 Server: online" if ok else "🔴 Server: offline")

    def _on_vol(self, level):
        self.vol_var.set(f"Vol: {level}%")

    def _on_track(self, meta):
        self.title_var.set(meta.get("title", "—"))
        cover_path = meta.get("cover")
        self._set_cover(cover_path)

    def _set_cover(self, path):
        p = pathlib.Path(path) if path else None
        if p and p.exists():
            img = Image.open(p).resize((300, 300))
        else:
            # Placeholder (einfarbig)
            img = Image.new("RGB", (300, 300), (40, 40, 40))
        self._tk_img = ImageTk.PhotoImage(img)
        self.cover_lbl.configure(image=self._tk_img)

    def run(self):
        self.root.mainloop()
