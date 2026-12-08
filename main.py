import tkinter as tk
from tkinter import ttk, messagebox

import api
from db import Database
from demonlist_view import DemonlistView
from planner_view import PlannerView
from stats_view import StatsView
from widgets import BLUE, FONT


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GD Planner")
        self.geometry("1100x720")
        self.minsize(800, 500)
        self.configure(bg="white")

        self.db = Database()
        self.load_demonlist()
        self.set_style()

        nav = tk.Frame(self, bg="white")
        nav.pack(fill="x")
        tk.Label(nav, text="GD PLANNER", font=(FONT, 16, "bold"), bg="white").pack(side="left", padx=20, pady=12)

        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.columnconfigure(0, weight=1)
        self.container.rowconfigure(0, weight=1)

        self.views = {}
        self.buttons = {}
        for name, view_class in [("Demonlist", DemonlistView), ("Planer", PlannerView), ("Statystyki", StatsView)]:
            self.views[name] = view_class(self)
            self.views[name].grid(row=0, column=0, sticky="nsew")
            self.buttons[name] = tk.Button(nav, text=name.upper(), font=(FONT, 11, "bold"), relief="flat",
                                           padx=14, pady=6, cursor="hand2", command=lambda n=name: self.show(n))
            self.buttons[name].pack(side="left", padx=4)
        self.show("Planer")

    def set_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        for widget in ["TFrame", "TLabel", "TLabelframe", "TLabelframe.Label"]:
            style.configure(widget, background="white", font=(FONT, 10))
        style.configure("TButton", font=(FONT, 10), padding=6)
        style.configure("Treeview", rowheight=28, font=(FONT, 10))
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"))
        style.configure("Green.Horizontal.TProgressbar", troughcolor="#e3e3e3", background="#2e9e5b", thickness=16)

    def load_demonlist(self):
        try:
            self.db.save_levels(api.fetch_demons())
        except Exception as error:
            if not self.db.has_levels():
                self.db.save_levels(api.FALLBACK)
            messagebox.showwarning("Tryb offline", "Nie udało się pobrać listy z Pointercrate.\n"
                                                   "Używam danych zapisanych lokalnie.\n\n" + str(error))
        self.db.add_demo_plan()

    def show(self, name):
        self.views["Demonlist"].set_hint()
        for view_name in self.views:
            view = self.views[view_name]
            button = self.buttons[view_name]
            if view_name == name:
                view.grid()
                view.refresh()
                button.configure(bg=BLUE, fg="white", activebackground=BLUE)
            else:
                view.grid_remove()
                button.configure(bg="white", fg="black", activebackground="#e8f4fc")

    def choose_level(self):
        self.show("Demonlist")
        self.views["Demonlist"].set_hint("Wybierz poziom z listy i kliknij „Dodaj do planera”")


if __name__ == "__main__":
    App().mainloop()
