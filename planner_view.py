import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import logic
from db import STATUSES
from form import PlanForm
from widgets import RED, RED_SQUARES, FONT, PLANNER_THUMB, STATUS_COLORS, make_page, clear_cards, load_thumb


class PlannerView(tk.Frame):
    def __init__(self, app):
        super().__init__(app.container)
        self.app = app
        self.db = app.db
        make_page(self, RED, RED_SQUARES, 1100)

        self.cols = 2
        self.selected = None
        self.card_widgets = {}
        self.search = tk.StringVar()
        self.status = tk.StringVar(value="Wszystkie")
        self.sort = tk.StringVar(value="Pozycja")

        ttk.Button(self.bar, text="+ Dodaj poziom", command=app.choose_level).pack(side="left")
        ttk.Button(self.bar, text="Szczegóły / edycja", command=self.edit).pack(side="left", padx=6)
        ttk.Button(self.bar, text="Usuń", command=self.delete).pack(side="left")
        ttk.Button(self.bar, text="Eksport CSV", command=self.export).pack(side="left", padx=6)
        ttk.Combobox(self.bar, textvariable=self.sort, values=["Pozycja", "Nazwa", "Termin", "Rekord"],
                     state="readonly", width=9).pack(side="right")
        ttk.Label(self.bar, text="Sortuj:").pack(side="right", padx=4)
        ttk.Combobox(self.bar, textvariable=self.status, values=["Wszystkie"] + STATUSES,
                     state="readonly", width=11).pack(side="right")
        ttk.Entry(self.bar, textvariable=self.search, width=18).pack(side="right", padx=6)
        ttk.Label(self.bar, text="Szukaj:").pack(side="right")
        for var in (self.search, self.status, self.sort):
            var.trace_add("write", lambda *args: self.refresh())

        self.canvas.bind("<Configure>", self.on_resize, add="+")

    def on_resize(self, event):
        cols = event.width // 345
        cols = max(1, min(4, cols))
        if cols != self.cols:
            self.cols = cols
            self.refresh()

    def refresh(self):
        clear_cards(self)
        self.card_widgets = {}
        plans = self.db.get_plans(self.search.get(), self.status.get(), self.sort.get())
        if len(plans) == 0:
            tk.Label(self.cards, text="Brak poziomów w planerze. Kliknij „+ Dodaj poziom”.",
                     bg="white", pady=30).grid(row=0, column=0)
        index = 0
        for plan in plans:
            card = self.add_card(plan)
            card.grid(row=index // self.cols, column=index % self.cols, padx=8, pady=8, sticky="nsew")
            index += 1
        for column in range(4):
            self.cards.columnconfigure(column, weight=1 if column < self.cols else 0)
        self.select(self.selected)

    def add_card(self, plan):
        card = tk.Frame(self.cards, bg="white", highlightbackground="#dddddd", highlightthickness=3, cursor="hand2")
        picture = tk.Label(card, bd=0)
        picture.pack(padx=10, pady=(10, 6))
        load_thumb(picture, plan["thumbnail"], PLANNER_THUMB)

        info = tk.Frame(card, bg="white")
        info.pack(fill="x", padx=12, pady=(0, 10))

        days = logic.days_left(plan["target_date"])
        if days is None or plan["status"] == "Ukończony":
            days_text = "-"
        else:
            days_text = str(days) + " dni"
        if plan["runs_total"] > 0:
            runs_text = str(plan["runs_done"]) + "/" + str(plan["runs_total"])
        else:
            runs_text = "-"

        lines = [
            ("#" + str(plan["position"] or "-") + " – " + plan["name"], (FONT, 14, "bold"), "black"),
            ("Status: " + plan["status"], (FONT, 10, "bold"), STATUS_COLORS[plan["status"]]),
            ("Start: " + (plan["start_date"] or "-") + "    Cel: " + (plan["target_date"] or "-"), (FONT, 10), "#333333"),
            ("Do celu: " + days_text + "    Rekord: " + str(plan["record"]) + "%    Runy: " + runs_text,
             (FONT, 10), "#333333"),
        ]
        for text, font, color in lines:
            tk.Label(info, text=text, font=font, fg=color, bg="white", anchor="w", justify="left",
                     wraplength=300).pack(fill="x", pady=1)

        plan_id = plan["id"]
        for widget in [card, picture, info] + info.winfo_children():
            widget.bind("<Button-1>", lambda event: self.select(plan_id))
            widget.bind("<Double-1>", lambda event: self.edit())
        self.card_widgets[plan_id] = card
        return card

    def select(self, plan_id):
        for card_id in self.card_widgets:
            if card_id == plan_id:
                self.card_widgets[card_id].configure(highlightbackground=RED)
            else:
                self.card_widgets[card_id].configure(highlightbackground="#dddddd")
        if plan_id in self.card_widgets:
            self.selected = plan_id
        else:
            self.selected = None

    def edit(self):
        if self.selected is None:
            messagebox.showwarning("Wybierz poziom", "Najpierw kliknij kartę poziomu.")
            return
        PlanForm(self.app, self.selected)

    def delete(self):
        if self.selected is None:
            messagebox.showwarning("Wybierz poziom", "Najpierw kliknij kartę poziomu.")
            return
        if messagebox.askyesno("Usuń z planera", "Usunąć poziom wraz z jego runami? Tej operacji nie można cofnąć."):
            try:
                self.db.delete_plan(self.selected)
            except sqlite3.Error as error:
                messagebox.showerror("Błąd bazy danych", str(error))
                return
            self.selected = None
            self.refresh()
            messagebox.showinfo("Usunięto", "Poziom został usunięty z planera.")

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="planer.csv")
        if not path:
            return
        try:
            self.db.export_csv(path)
        except (OSError, sqlite3.Error) as error:
            messagebox.showerror("Błąd eksportu", str(error))
            return
        messagebox.showinfo("Eksport", "Zapisano plik:\n" + path)
