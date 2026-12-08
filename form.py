import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

import logic
from db import STATUSES

FONT = "Segoe UI"


class PlanForm(tk.Toplevel):
    def __init__(self, app, plan_id):
        super().__init__(app, bg="white")
        self.app = app
        self.db = app.db
        self.plan_id = plan_id
        plan = self.db.get_plan(plan_id)

        self.title("Plan: " + plan["name"])
        self.geometry("580x680")
        self.transient(app)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(7, weight=1)

        ttk.Label(self, text="#" + str(plan["position"]) + " – " + plan["name"],
                  font=(FONT, 15, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=10)

        self.status = tk.StringVar(value=plan["status"])
        self.start = tk.StringVar(value=plan["start_date"])
        self.target = tk.StringVar(value=plan["target_date"])
        self.record = tk.StringVar(value=str(plan["record"]))

        ttk.Label(self, text="Status").grid(row=1, column=0, sticky="w", padx=12, pady=4)
        ttk.Combobox(self, textvariable=self.status, values=STATUSES, state="readonly").grid(
            row=1, column=1, sticky="ew", padx=12, pady=4)
        ttk.Label(self, text="Start (RRRR-MM-DD)").grid(row=2, column=0, sticky="w", padx=12, pady=4)
        ttk.Entry(self, textvariable=self.start).grid(row=2, column=1, sticky="ew", padx=12, pady=4)
        ttk.Label(self, text="Planowane ukończenie").grid(row=3, column=0, sticky="w", padx=12, pady=4)
        ttk.Entry(self, textvariable=self.target).grid(row=3, column=1, sticky="ew", padx=12, pady=4)
        ttk.Label(self, text="Rekord (%)").grid(row=4, column=0, sticky="w", padx=12, pady=4)
        ttk.Spinbox(self, from_=0, to=100, textvariable=self.record, width=8).grid(
            row=4, column=1, sticky="ew", padx=12, pady=4)

        ttk.Label(self, text="Najtrudniejsze fragmenty").grid(row=5, column=0, sticky="nw", padx=12, pady=4)
        self.hardest = tk.Text(self, height=3, width=30, wrap="word", font=(FONT, 10))
        self.hardest.insert("1.0", plan["hardest_parts"])
        self.hardest.grid(row=5, column=1, sticky="ew", padx=12, pady=4)

        ttk.Label(self, text="Notatki").grid(row=6, column=0, sticky="nw", padx=12, pady=4)
        self.notes = tk.Text(self, height=3, width=30, wrap="word", font=(FONT, 10))
        self.notes.insert("1.0", plan["notes"])
        self.notes.grid(row=6, column=1, sticky="ew", padx=12, pady=4)

        box = ttk.LabelFrame(self, text="Runy do zrobienia")
        box.grid(row=7, column=0, columnspan=2, sticky="nsew", padx=12, pady=8)
        box.columnconfigure(0, weight=1)
        box.rowconfigure(0, weight=1)
        self.runs = ttk.Treeview(box, columns=("range", "done"), show="headings", height=5, selectmode="browse")
        self.runs.heading("range", text="Run (od-do %)")
        self.runs.heading("done", text="Ukończony")
        self.runs.column("range", width=200)
        self.runs.column("done", width=100, anchor="center")
        self.runs.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=6, pady=6)

        self.run_text = tk.StringVar()
        ttk.Entry(box, textvariable=self.run_text, width=10).grid(row=1, column=0, sticky="w", padx=6, pady=6)
        ttk.Button(box, text="Dodaj run (np. 9-26)", command=self.add_run).grid(row=1, column=1, padx=3)
        ttk.Button(box, text="Ukończony ✔/✘", command=self.toggle_run).grid(row=1, column=2, padx=3)
        ttk.Button(box, text="Usuń run", command=self.delete_run).grid(row=1, column=3, padx=3)
        self.load_runs()

        buttons = ttk.Frame(self)
        buttons.grid(row=8, column=0, columnspan=2, pady=10)
        ttk.Button(buttons, text="Zapisz", command=self.save).pack(side="left", padx=6)
        ttk.Button(buttons, text="Anuluj", command=self.close).pack(side="left", padx=6)

    def load_runs(self):
        self.runs.delete(*self.runs.get_children())
        for run in self.db.get_runs(self.plan_id):
            done = "✔" if run["done"] else "—"
            self.runs.insert("", "end", iid=str(run["id"]),
                             values=(str(run["start_pct"]) + "-" + str(run["end_pct"]), done))

    def selected_run(self):
        selection = self.runs.selection()
        if len(selection) == 0:
            messagebox.showwarning("Wybierz run", "Najpierw zaznacz run na liście.", parent=self)
            return None
        return int(selection[0])

    def add_run(self):
        try:
            start, end = logic.parse_run(self.run_text.get())
        except ValueError as error:
            messagebox.showerror("Niepoprawny run", str(error), parent=self)
            return
        self.db.add_run(self.plan_id, start, end)
        self.run_text.set("")
        self.load_runs()

    def toggle_run(self):
        run_id = self.selected_run()
        if run_id:
            self.db.toggle_run(run_id)
            self.load_runs()

    def delete_run(self):
        run_id = self.selected_run()
        if run_id and messagebox.askyesno("Usuń run", "Na pewno usunąć ten run?", parent=self):
            self.db.delete_run(run_id)
            self.load_runs()

    def save(self):
        try:
            record = logic.validate_plan(self.start.get(), self.target.get(), self.record.get())
            self.db.update_plan(self.plan_id, self.status.get(), self.start.get().strip(),
                                self.target.get().strip(), record,
                                self.hardest.get("1.0", "end").strip(),
                                self.notes.get("1.0", "end").strip())
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Nie można zapisać", str(error), parent=self)
            return
        messagebox.showinfo("Zapisano", "Zmiany zostały zapisane.", parent=self)
        self.close()

    def close(self):
        self.app.views["Planer"].refresh()
        self.destroy()
