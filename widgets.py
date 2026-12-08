import random
import threading
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

import api

BLUE = "#0a84d0"
RED = "#b5303f"
GREEN = "#2e9e5b"
FONT = "Segoe UI"
BLUE_SQUARES = ["#0b6fb8", "#2a9be6", "#47b5ff", "#1c88cf", "#3a8fc0"]
RED_SQUARES = ["#8f2634", "#c4485a", "#d9737f", "#a32b3a", "#7d1f2c"]
GREEN_SQUARES = ["#1f7a44", "#3cb878", "#5fd196", "#2a8f52", "#1a6b3a"]
STATUS_COLORS = {"Planowany": "#555555", "W trakcie": "#b36b00", "Ukończony": "#1a7f37"}

LIST_THUMB = (190, 107)
PLANNER_THUMB = (300, 169)

thumb_cache = {}
blank_cache = {}


def load_thumb(label, url, size):
    if size not in blank_cache:
        blank_cache[size] = ImageTk.PhotoImage(Image.new("RGB", size, "#222222"))
    label.configure(image=blank_cache[size])
    if not url:
        return
    if (url, size) in thumb_cache:
        label.configure(image=thumb_cache[(url, size)])
        return

    def download():
        try:
            image = api.fetch_image(url, size)
        except Exception:
            return
        label.after(0, lambda: show(image))

    def show(image):
        if (url, size) not in thumb_cache:
            thumb_cache[(url, size)] = ImageTk.PhotoImage(image)
        try:
            label.configure(image=thumb_cache[(url, size)])
        except tk.TclError:
            pass

    threading.Thread(target=download, daemon=True).start()


def make_page(view, color, squares, max_width):
    background = tk.Canvas(view, bg=color, highlightthickness=0)
    background.pack(fill="both", expand=True)
    column = tk.Frame(background, bg="white")
    column_window = background.create_window(0, 0, window=column, anchor="n")

    def draw_background(event):
        background.itemconfigure(column_window, width=min(max_width, event.width - 40), height=event.height)
        background.coords(column_window, event.width / 2, 0)
        background.delete("sq")
        rnd = random.Random(7)
        for side in (0, 1):
            for i in range(28):
                size = rnd.randint(40, 100)
                x = rnd.randint(0, int(event.width * 0.17)) + side * int(event.width * 0.83)
                y = rnd.randint(-20, event.height)
                background.create_rectangle(x, y, x + size, y + size, outline="", tags="sq",
                                            fill=rnd.choice(squares))
        background.tag_lower("sq")

    background.bind("<Configure>", draw_background)

    view.bar = tk.Frame(column, bg="white")
    view.bar.pack(fill="x", padx=10, pady=(10, 4))
    view.body = tk.Frame(column, bg="white")
    view.body.pack(fill="both", expand=True)

    view.canvas = tk.Canvas(view.body, bg="white", highlightthickness=0)
    scrollbar = ttk.Scrollbar(view.body, command=view.canvas.yview)
    view.canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    view.canvas.pack(side="left", fill="both", expand=True)

    view.cards = tk.Frame(view.canvas, bg="white")
    window = view.canvas.create_window(0, 0, window=view.cards, anchor="nw")
    view.cards.bind("<Configure>", lambda e: view.canvas.configure(scrollregion=view.canvas.bbox("all")))
    view.canvas.bind("<Configure>", lambda e: view.canvas.itemconfigure(window, width=e.width))

    def scroll(event):
        if view.winfo_ismapped():
            view.canvas.yview_scroll(-1 * (event.delta // 120), "units")
    view.canvas.bind_all("<MouseWheel>", scroll, add="+")


def clear_cards(view):
    for widget in view.cards.winfo_children():
        widget.destroy()
