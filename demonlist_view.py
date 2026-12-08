import sqlite3
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox

from form import PlanForm
from widgets import BLUE, BLUE_SQUARES, FONT, LIST_THUMB, make_page, clear_cards, load_thumb


class DemonlistView(tk.Frame):
    def __init__(self, app):
        super().__init__(app.container)
        self.app = app
        self.db = app.db
        make_page(self, BLUE, BLUE_SQUARES, 820)

        self.shown = 25
        self.search = tk.StringVar()
        self.scope = tk.StringVar(value="Wszystkie")
        self.sort = tk.StringVar(value="Pozycja")

        ttk.Label(self.bar, text="Szukaj:").pack(side="left")
        ttk.Entry(self.bar, textvariable=self.search).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Combobox(self.bar, textvariable=self.scope, values=["Wszystkie", "Main List", "Extended List"],
                     state="readonly", width=14).pack(side="left", padx=3)
        ttk.Combobox(self.bar, textvariable=self.sort, values=["Pozycja", "Nazwa"],
                     state="readonly", width=10).pack(side="left")
        for var in (self.search, self.scope, self.sort):
            var.trace_add("write", lambda *args: self.reset())

        self.hint = tk.Label(self.bar.master, bg="#fff3cd", fg="#664d03", font=(FONT, 10, "bold"), pady=6)

    def set_hint(self, text=""):
        if text:
            self.hint.configure(text=text)
            self.hint.pack(fill="x", padx=10, pady=4, before=self.body)
        else:
            self.hint.pack_forget()

    def reset(self):
        self.shown = 25
        self.refresh()

    def more(self):
        self.shown += 25
        self.refresh()

    def refresh(self):
        clear_cards(self)
        levels = self.db.get_levels(self.search.get(), self.scope.get(), self.sort.get())
        planned = self.db.planned_ids()
        if len(levels) == 0:
            tk.Label(self.cards, text="Brak poziomów do wyświetlenia.", bg="white", pady=30).pack()
        for level in levels[:self.shown]:
            self.add_card(level, level["id"] in planned)
        if len(levels) > self.shown:
            ttk.Button(self.cards, text="Pokaż więcej", command=self.more).pack(pady=10)
        self.canvas.yview_moveto(0)

    def add_card(self, level, planned):
        card = tk.Frame(self.cards, bg="white", highlightbackground="#dddddd", highlightthickness=1)
        card.pack(fill="x", padx=10, pady=6)

        picture = tk.Label(card, bd=0, cursor="hand2")
        picture.pack(side="left", padx=10, pady=10)
        picture.bind("<Button-1>", lambda event: self.open_video(level))
        load_thumb(picture, level["thumbnail"], LIST_THUMB)

        info = tk.Frame(card, bg="white")
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text="#" + str(level["position"]) + " – " + level["name"], font=(FONT, 16, "bold"),
                 bg="white", anchor="w").pack(fill="x", pady=(12, 0))
        tk.Label(info, text="published by " + str(level["publisher"]) + "  ·  verified by " + str(level["verifier"]),
                 bg="white", fg="#444444", anchor="w").pack(fill="x")

        if planned:
            button = ttk.Button(info, text="W planerze ✔", state="disabled")
        else:
            button = ttk.Button(info, text="Dodaj do planera", command=lambda: self.add_to_plan(level))
        button.pack(anchor="w", pady=8)

    def open_video(self, level):
        if level["video"]:
            webbrowser.open(level["video"])
        else:
            messagebox.showinfo("Brak filmiku", "Poziom „" + level["name"] + "” nie ma filmiku weryfikacji.")

    def add_to_plan(self, level):
        try:
            plan_id = self.db.add_plan(level["id"])
        except sqlite3.Error as error:
            messagebox.showerror("Błąd bazy danych", str(error))
            return
        messagebox.showinfo("Dodano", "Poziom „" + level["name"] + "” dodany do planera.")
        self.app.show("Planer")
        PlanForm(self.app, plan_id)
