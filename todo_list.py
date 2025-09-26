#!/usr/bin/env python3
"""Simple, clean To-Do List GUI application using Tkinter.

Features:
- Add, edit, delete tasks
- Mark tasks complete/incomplete (toggle)
- Filter: All / Active / Completed
- Save and Load tasks to a local JSON file (tasks.json)
- Clear completed tasks
- Keyboard shortcuts:
    Enter -> Add task
    Ctrl+E -> Edit selected
    Delete -> Delete selected
    Ctrl+S -> Save
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json
import os
from datetime import datetime

APP_TITLE = "To-Do List — Clear GUI"
DATA_FILE = "tasks.json"

class Task:
    def __init__(self, text, completed=False, created=None):
        self.text = text
        self.completed = completed
        self.created = created or datetime.utcnow().isoformat()

    def to_dict(self):
        return {"text": self.text, "completed": self.completed, "created": self.created}

    @staticmethod
    def from_dict(d):
        return Task(d["text"], d.get("completed", False), d.get("created"))

class TodoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("600x450")
        self.minsize(480, 380)
        self.configure(padx=10, pady=10)

        self.tasks = []  # list[Task]
        self.filter_mode = tk.StringVar(value="all")  # all, active, completed

        self._build_ui()
        self._bind_shortcuts()
        self.load_tasks_on_startup()

    def _build_ui(self):
        # Header
        header = ttk.Label(self, text=APP_TITLE, font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0,8))

        # Input frame
        input_frame = ttk.Frame(self)
        input_frame.pack(fill="x", pady=(0,8))

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(input_frame, textvariable=self.entry_var)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.focus()

        add_btn = ttk.Button(input_frame, text="Add", command=self.add_task)
        add_btn.pack(side="left", padx=(8,0))

        # Middle frame: list and controls
        mid = ttk.Frame(self)
        mid.pack(fill="both", expand=True)

        # Listbox with scrollbar
        list_frame = ttk.Frame(mid)
        list_frame.pack(side="left", fill="both", expand=True)

        self.tasks_var = tk.Variable(value=[])
        self.listbox = tk.Listbox(list_frame, listvariable=self.tasks_var, selectmode="single", activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        self.listbox.bind("<Double-1>", lambda e: self.toggle_complete())

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="left", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        # Controls on the right
        control_frame = ttk.Frame(mid, width=140)
        control_frame.pack(side="right", fill="y", padx=(8,0))

        ttk.Label(control_frame, text="Actions", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0,6))

        ttk.Button(control_frame, text="Edit", command=self.edit_task).pack(fill="x", pady=2)
        ttk.Button(control_frame, text="Delete", command=self.delete_task).pack(fill="x", pady=2)
        ttk.Button(control_frame, text="Toggle Complete", command=self.toggle_complete).pack(fill="x", pady=2)
        ttk.Separator(control_frame).pack(fill="x", pady=6)
        ttk.Button(control_frame, text="Clear Completed", command=self.clear_completed).pack(fill="x", pady=2)
        ttk.Button(control_frame, text="Save", command=self.save_tasks).pack(fill="x", pady=2)
        ttk.Button(control_frame, text="Load", command=self.load_tasks_dialog).pack(fill="x", pady=2)

        ttk.Separator(control_frame).pack(fill="x", pady=6)
        ttk.Label(control_frame, text="Filter").pack(anchor="w")
        ttk.Radiobutton(control_frame, text="All", variable=self.filter_mode, value="all", command=self.refresh_list).pack(anchor="w")
        ttk.Radiobutton(control_frame, text="Active", variable=self.filter_mode, value="active", command=self.refresh_list).pack(anchor="w")
        ttk.Radiobutton(control_frame, text="Completed", variable=self.filter_mode, value="completed", command=self.refresh_list).pack(anchor="w")

        # Footer status bar
        footer = ttk.Frame(self)
        footer.pack(fill="x", pady=(8,0))
        self.status = ttk.Label(footer, text="Welcome — add your first task!", anchor="w")
        self.status.pack(fill="x")

    # ------------------- Task Operations -------------------
    def add_task(self, _event=None):
        text = self.entry_var.get().strip()
        if not text:
            self._set_status("Cannot add empty task.", error=True)
            return
        self.tasks.append(Task(text))
        self.entry_var.set("")
        self.refresh_list()
        self._set_status(f"Added: {text}")

    def edit_task(self, _event=None):
        idx = self._get_selected_index()
        if idx is None:
            self._set_status("No task selected to edit.", error=True)
            return
        task = self._filtered_tasks()[idx]
        new_text = simpledialog.askstring("Edit Task", "Update the task text:", initialvalue=task.text, parent=self)
        if new_text is None:
            self._set_status("Edit cancelled.")
            return
        new_text = new_text.strip()
        if not new_text:
            self._set_status("Task cannot be empty.", error=True)
            return
        real_idx = self._task_index_in_master(task)
        if real_idx is not None:
            self.tasks[real_idx].text = new_text
            self.refresh_list()
            self._set_status("Task updated.")

    def delete_task(self, _event=None):
        idx = self._get_selected_index()
        if idx is None:
            self._set_status("No task selected to delete.", error=True)
            return
        task = self._filtered_tasks()[idx]
        if messagebox.askyesno("Delete Task", f"Delete: {task.text}?", parent=self):
            real_idx = self._task_index_in_master(task)
            if real_idx is not None:
                del self.tasks[real_idx]
                self.refresh_list()
                self._set_status("Task deleted.")

    def toggle_complete(self, _event=None):
        idx = self._get_selected_index()
        if idx is None:
            self._set_status("No task selected to toggle.", error=True)
            return
        task = self._filtered_tasks()[idx]
        real_idx = self._task_index_in_master(task)
        if real_idx is not None:
            self.tasks[real_idx].completed = not self.tasks[real_idx].completed
            self.refresh_list()
            state = "completed" if self.tasks[real_idx].completed else "active"
            self._set_status(f"Marked {state}: {self.tasks[real_idx].text}")

    def clear_completed(self):
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if not t.completed]
        removed = before - len(self.tasks)
        self.refresh_list()
        self._set_status(f"Cleared {removed} completed task(s).")

    # ------------------- Persistence -------------------
    def save_tasks(self):
        try:
            data = [t.to_dict() for t in self.tasks]
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump({"saved": datetime.utcnow().isoformat(), "tasks": data}, f, indent=2)
            self._set_status(f"Saved {len(self.tasks)} tasks to {DATA_FILE}.")
        except Exception as e:
            self._set_status(f"Error saving: {e}", error=True)

    def load_tasks_dialog(self):
        path = filedialog.askopenfilename(title="Load tasks JSON", filetypes=[("JSON files","*.json"), ("All files","*.*")])
        if not path:
            self._set_status("Load cancelled.")
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                obj = json.load(f)
            tasks = [Task.from_dict(d) for d in obj.get("tasks", [])]
            self.tasks = tasks
            self.refresh_list()
            self._set_status(f"Loaded {len(self.tasks)} tasks from {os.path.basename(path)}")
        except Exception as e:
            self._set_status(f"Error loading file: {e}", error=True)

    def load_tasks_on_startup(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    obj = json.load(f)
                tasks = [Task.from_dict(d) for d in obj.get("tasks", [])]
                self.tasks = tasks
                self.refresh_list()
                self._set_status(f"Loaded {len(self.tasks)} tasks from {DATA_FILE}.")
            except Exception as e:
                self._set_status(f"Could not load saved tasks: {e}", error=True)

    # ------------------- Helpers & UI -------------------
    def _filtered_tasks(self):
        if self.filter_mode.get() == "active":
            return [t for t in self.tasks if not t.completed]
        elif self.filter_mode.get() == "completed":
            return [t for t in self.tasks if t.completed]
        return list(self.tasks)

    def _task_index_in_master(self, task):
        for i, t in enumerate(self.tasks):
            if t.created == task.created and t.text == task.text:
                return i
        return None

    def _get_selected_index(self):
        sel = self.listbox.curselection()
        if not sel:
            return None
        return sel[0]

    def refresh_list(self):
        display = []
        for t in self._filtered_tasks():
            prefix = "✓ " if t.completed else "○ "
            display.append(prefix + t.text)
        self.tasks_var.set(display)
        self._update_status_count()

    def _update_status_count(self):
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.completed)
        self.status.config(text=f"{total} tasks — {completed} completed")

    def _set_status(self, text, error=False):
        self.status.config(text=text)
        if error:
            self.after(4000, lambda: self._update_status_count())

    def _bind_shortcuts(self):
        self.bind("<Return>", self.add_task)
        self.bind("<Control-s>", lambda e: self.save_tasks())
        self.bind("<Control-e>", self.edit_task)
        self.bind("<Delete>", self.delete_task)

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()
