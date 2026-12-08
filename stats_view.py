import tkinter as tk
from tkinter import ttk

from db import STATUSES
from widgets import GREEN, GREEN_SQUARES, FONT, make_page, clear_cards


class StatsView(tk.Frame):
    def __init__(self, app):
        super().__init__(app.container)
        self.app = app
        self.db = app.db
        make_page(self, GREEN, GREEN_SQUARES, 900)

        ttk.Label(self.bar, text="Statystyki", font=(FONT, 18, "bold")).pack(side="left", padx=6)
        for column in range(4):
            self.cards.columnconfigure(column, weight=1)

    def tile(self, column, value, caption):
        box = tk.Frame(self.cards, bg="#f1f8f4", highlightbackground="#cfe6d8", highlightthickness=2)
        box.grid(row=0, column=column, sticky="nsew", padx=6, pady=(6, 14))
        tk.Label(box, text=value, font=(FONT, 26, "bold"), fg="#1f7a44", bg="#f1f8f4").pack(pady=(14, 0))
        tk.Label(box, text=caption, font=(FONT, 10), fg="#555555", bg="#f1f8f4").pack(pady=(0, 14))

    def progress(self, row, label, value, total, text):
        frame = tk.Frame(self.cards, bg="white")
        frame.grid(row=row, column=0, columnspan=4, sticky="ew", padx=6, pady=3)
        frame.columnconfigure(1, weight=1)
        tk.Label(frame, text=label, width=16, anchor="w", font=(FONT, 10), bg="white").grid(row=0, column=0)
        bar = ttk.Progressbar(frame, maximum=max(total, 1), value=value, style="Green.Horizontal.TProgressbar")
        bar.grid(row=0, column=1, sticky="ew", padx=8)
        tk.Label(frame, text=text, width=12, anchor="e", font=(FONT, 10, "bold"), bg="white").grid(row=0, column=2)

    def heading(self, row, text):
        tk.Label(self.cards, text=text, font=(FONT, 13, "bold"), bg="white", anchor="w").grid(
            row=row, column=0, columnspan=4, sticky="w", padx=6, pady=(16, 4))

    def refresh(self):
        clear_cards(self)
        stats = self.db.stats()
        by_status = stats["by_status"]

        self.tile(0, stats["total"], "poziomów w planerze")
        self.tile(1, str(round(stats["avg_record"])) + "%", "średni rekord")
        self.tile(2, str(stats["runs_done"]) + "/" + str(stats["runs_total"]), "ukończonych runów")
        self.tile(3, by_status.get("Ukończony", 0), "ukończonych poziomów")

        self.heading(1, "Postęp runów")
        if stats["runs_total"] > 0:
            percent = round(100 * stats["runs_done"] / stats["runs_total"])
        else:
            percent = 0
        self.progress(2, "Ukończone runy", stats["runs_done"], stats["runs_total"], str(percent) + "%")

        self.heading(3, "Poziomy według statusu")
        row = 4
        for status in STATUSES:
            count = by_status.get(status, 0)
            self.progress(row, status, count, stats["total"], str(count))
            row += 1

        self.heading(7, "Historia operacji")
        history = ttk.Treeview(self.cards, columns=("ts", "action"), show="headings", height=10)
        history.heading("ts", text="Data")
        history.heading("action", text="Operacja")
        history.column("ts", width=150, stretch=False)
        history.column("action", width=500)
        history.grid(row=8, column=0, columnspan=4, sticky="ew", padx=6, pady=(0, 14))
        for item in self.db.get_history():
            history.insert("", "end", values=(item["ts"], item["action"]))
