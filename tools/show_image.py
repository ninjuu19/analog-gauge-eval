"""Show one or more images side by side on the right half of the screen, then close.

Used by demo.ps1 so the pictures and the terminal (left half) are both visible on video.

Usage:
    python tools/show_image.py SECONDS IMAGE [IMAGE ...] [--caption TEXT ...]
"""

from __future__ import annotations

import sys
import tkinter as tk

from PIL import Image, ImageTk


def main() -> int:
    args = sys.argv[1:]
    secs = float(args.pop(0))
    captions: list[str] = []
    if "--caption" in args:
        i = args.index("--caption")
        captions = args[i + 1:]
        args = args[:i]
    paths = args

    root = tk.Tk()
    root.title("Gauge")
    root.configure(bg="#0E2A47")
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    w, h = sw // 2, int(sh * 0.9)
    root.geometry(f"{w}x{h}+{sw - w}+0")
    root.attributes("-topmost", True)

    cell = min((w - 40) // len(paths) - 20, h - 140)
    frame = tk.Frame(root, bg="#0E2A47")
    frame.pack(expand=True)
    photos = []
    for k, p in enumerate(paths):
        img = Image.open(p).convert("RGB")
        img.thumbnail((cell, cell))
        ph = ImageTk.PhotoImage(img)
        photos.append(ph)
        col = tk.Frame(frame, bg="#0E2A47")
        col.grid(row=0, column=k, padx=10)
        tk.Label(col, image=ph, bg="#0E2A47").pack()
        if k < len(captions):
            tk.Label(col, text=captions[k], fg="white", bg="#0E2A47", font=("Segoe UI", 16)).pack(pady=8)

    root.after(int(secs * 1000), root.destroy)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
